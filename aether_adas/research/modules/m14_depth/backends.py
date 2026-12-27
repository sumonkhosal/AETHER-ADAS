"""
AETHER ADAS 2.0 — M14 Depth Backends, Provenance Registration & F00 Module Wrapper.

Operational CPU-only backends (Phase 2):
- `m14_cpu_synthetic_depth`: Deterministic CPU test backend producing controlled metric/relative depth.
- `m14_cpu_anchored_depth`: CPU robust RANSAC + Huber IRLS scale-and-shift metric anchoring backend.
- `m14_cpu_stereo_sgbm`: CPU OpenCV StereoSGBM + L-R consistency backend.

Documented future neural backend interfaces (EXPLICITLY NON-OPERATIONAL on core-cpu):
- `m14_depth_anything_v2`: Preserved interface + ModelRegistry provenance hook; GPU/torch deferred;
  documents legacy CUDA FP16/FP32 incompatibility (`DepthEngine.infer(..., use_fp16=False)` vs FP16 HF weights).
- `m14_metric3d_v2`: Preserved interface; GPU/torch deferred; explicitly UNAVAILABLE without approved weights + GPU.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Protocol, Tuple, runtime_checkable

import cv2
import numpy as np

from ...core.contracts import Envelope, HealthReport
from ...core.health import HealthMonitor, HealthRule
from ...core.model_registry import ModelFormat, ModelRecord, ModelRegistry, ModelValidationStatus
from ...core.types import (
    DepthKind,
    EvaluationTier,
    ExecutionMode,
    HealthState,
    MessageKey,
    MessageType,
    Provenance,
    ReasonCode,
)
from ...runtime.protocol import (
    CapabilityDeclaration,
    InputBatch,
    LifecycleGuard,
    ModuleConfig,
    ResourceBudget,
    RuntimeContext,
)
from ...runtime.registry import BackendRegistry, BackendUnavailableError
from ..m07_calibration.models import CalibratedCamera
from .anchoring import AnchorFitConfig, AnchorFitResult, estimate_scale_shift_anchored_depth
from .geometry import disparity_to_metric_depth
from .representations import DepthEstimate, build_depth_estimate, validate_depth_camera

LEGACY_CUDA_FP16_ISSUE_NOTE: str = (
    "Legacy aether_adas/depth_engine.py loads hf_depth_anything_v2_small on CUDA in torch.float16, "
    "whereas M14 handover LegacyRelativeBackend hardcoded use_fp16=False (FP32 tensor -> FP16 weights "
    "RuntimeError). Neural GPU execution and FP16/FP32 alignment verification are explicitly deferred "
    "beyond Phase 2 core-cpu."
)


@runtime_checkable
class DepthBackend(Protocol):
    def capability(self) -> CapabilityDeclaration: ...

    def initialize(self, config: ModuleConfig, ctx: RuntimeContext) -> None: ...

    def shutdown(self) -> None: ...


class CpuSyntheticMetricDepthBackend:
    """Deterministic CPU-compatible test backend for synthetic depth & noise/fault injection."""

    MODULE_ID = "M14_metric_depth_foundation"
    BACKEND_NAME = "m14_cpu_synthetic_depth"
    VERSION = "0.3.0"

    def __init__(self) -> None:
        self._lifecycle = LifecycleGuard(self.BACKEND_NAME)

    def capability(self) -> CapabilityDeclaration:
        return CapabilityDeclaration(
            backend_name=self.BACKEND_NAME,
            module_id=self.MODULE_ID,
            version=self.VERSION,
            supported_modes=(ExecutionMode.REPLAY, ExecutionMode.SIMULATION),
            input_types=(MessageType.SENSOR_FRAME, MessageType.CALIBRATION),
            output_types=(MessageType.DEPTH_MAP,),
            requires_gpu=False,
            requires_calibration=True,
            deterministic=True,
            simulation_only=False,
            resource_budget=ResourceBudget(
                max_ram_mb=512,
                max_vram_mb=0,
                max_cpu_threads=2,
                max_latency_ms=50.0,
                requires_gpu=False,
                allow_network_downloads=False,
            ),
            notes="Deterministic CPU test backend for M14 metric/relative depth verification.",
        )

    def initialize(self, config: ModuleConfig, ctx: RuntimeContext) -> None:
        self._lifecycle.mark_configured()
        self._lifecycle.mark_running()

    def estimate_from_array(
        self,
        raw_depth: np.ndarray,
        camera: CalibratedCamera,
        *,
        depth_kind: DepthKind,
        run_id: str,
        epoch: int,
        seq: int,
        t_capture_ns: int,
        t_measurement_ns: int,
        image_key: MessageKey,
        calibration_id: Optional[str],
        valid_mask: Optional[np.ndarray] = None,
        sigma_z_m: Optional[np.ndarray] = None,
        min_depth_m: float = 0.2,
        max_depth_m: float = 80.0,
        legacy_heuristic_ancestor: bool = False,
    ) -> DepthEstimate:
        validate_depth_camera(camera)
        prov = Provenance(
            producer=self.MODULE_ID,
            backend=self.BACKEND_NAME,
            algorithm_version=self.VERSION,
            code_revision="phase2_local",
            config_hash="m14_cpu_synth_v1",
            input_keys=(image_key,),
            correlation_ids=(f"m14_cam:{camera.camera_id}",),
            synthetic=True,
            evaluation_tier=EvaluationTier.LEGACY_HEURISTIC if legacy_heuristic_ancestor else EvaluationTier.SYNTHETIC,
            legacy_heuristic_ancestor=legacy_heuristic_ancestor,
        )
        return build_depth_estimate(
            raw_values=raw_depth,
            depth_kind=depth_kind,
            run_id=run_id,
            epoch=epoch,
            source_id=self.MODULE_ID,
            seq=seq,
            t_capture_ns=t_capture_ns,
            t_measurement_ns=t_measurement_ns,
            frame_id=camera.optical_frame_id,
            image_key=image_key,
            provenance=prov,
            calibration_id=calibration_id,
            valid_mask=valid_mask,
            sigma_z_m=sigma_z_m,
            min_depth_m=min_depth_m,
            max_depth_m=max_depth_m,
            scale_model="cpu_synthetic_analytical_v1" if depth_kind == DepthKind.AXIAL_M else None,
        )

    def shutdown(self) -> None:
        self._lifecycle.mark_closed()


class CpuAnchoredDepthBackend:
    """CPU backend anchoring relative inverse depth to sparse calibrated metric anchors."""

    MODULE_ID = "M14_metric_depth_foundation"
    BACKEND_NAME = "m14_cpu_anchored_depth"
    VERSION = "0.3.0"

    def __init__(self, fit_config: AnchorFitConfig = AnchorFitConfig()) -> None:
        self._fit_config = fit_config
        self._lifecycle = LifecycleGuard(self.BACKEND_NAME)

    def capability(self) -> CapabilityDeclaration:
        return CapabilityDeclaration(
            backend_name=self.BACKEND_NAME,
            module_id=self.MODULE_ID,
            version=self.VERSION,
            supported_modes=(ExecutionMode.REPLAY, ExecutionMode.SIMULATION, ExecutionMode.LIVE_PASSIVE),
            input_types=(MessageType.DEPTH_MAP, MessageType.CALIBRATION),
            output_types=(MessageType.DEPTH_MAP,),
            requires_gpu=False,
            requires_calibration=True,
            deterministic=True,
            simulation_only=False,
            resource_budget=ResourceBudget(
                max_ram_mb=512,
                max_vram_mb=0,
                max_cpu_threads=2,
                max_latency_ms=80.0,
                requires_gpu=False,
                allow_network_downloads=False,
            ),
            notes="CPU RANSAC + Huber IRLS affine scale-and-shift metric depth anchoring.",
        )

    def initialize(self, config: ModuleConfig, ctx: RuntimeContext) -> None:
        self._lifecycle.mark_configured()
        self._lifecycle.mark_running()

    def anchor(
        self,
        relative: DepthEstimate,
        anchors: DepthEstimate,
        *,
        exclude_mask: Optional[np.ndarray] = None,
        max_skew_ns: int = 20_000_000,
    ) -> AnchorFitResult:
        return estimate_scale_shift_anchored_depth(
            relative,
            anchors,
            config=self._fit_config,
            exclude_mask=exclude_mask,
            max_skew_ns=max_skew_ns,
        )

    def shutdown(self) -> None:
        self._lifecycle.mark_closed()


class CpuStereoSgbmDepthBackend:
    """CPU OpenCV StereoSGBM with left-right consistency check and principal-point correction."""

    MODULE_ID = "M14_metric_depth_foundation"
    BACKEND_NAME = "m14_cpu_stereo_sgbm"
    VERSION = "0.3.0"

    def __init__(self, *, num_disparities: int = 64, block_size: int = 5) -> None:
        if num_disparities <= 0 or (num_disparities % 16) != 0:
            raise ValueError("num_disparities must be a positive multiple of 16")
        if block_size < 3 or (block_size % 2) == 0:
            raise ValueError("block_size must be an odd integer >= 3")
        self._num_disp = num_disparities
        self._block_size = block_size
        self._lifecycle = LifecycleGuard(self.BACKEND_NAME)

    def capability(self) -> CapabilityDeclaration:
        return CapabilityDeclaration(
            backend_name=self.BACKEND_NAME,
            module_id=self.MODULE_ID,
            version=self.VERSION,
            supported_modes=(ExecutionMode.REPLAY, ExecutionMode.SIMULATION, ExecutionMode.LIVE_PASSIVE),
            input_types=(MessageType.SENSOR_FRAME, MessageType.CALIBRATION),
            output_types=(MessageType.DEPTH_MAP,),
            requires_gpu=False,
            requires_calibration=True,
            deterministic=True,
            simulation_only=False,
            resource_budget=ResourceBudget(
                max_ram_mb=512,
                max_vram_mb=0,
                max_cpu_threads=4,
                max_latency_ms=150.0,
                requires_gpu=False,
                allow_network_downloads=False,
            ),
            notes="CPU StereoSGBM rectified metric depth baseline with L-R consistency gating.",
        )

    def initialize(self, config: ModuleConfig, ctx: RuntimeContext) -> None:
        self._lifecycle.mark_configured()
        self._lifecycle.mark_running()

    def estimate_stereo(
        self,
        left_gray_or_bgr: np.ndarray,
        right_gray_or_bgr: np.ndarray,
        left_camera: CalibratedCamera,
        baseline_m: float,
        *,
        right_cx_px: Optional[float] = None,
        run_id: str,
        epoch: int,
        seq: int,
        t_capture_ns: int,
        t_measurement_ns: int,
        image_key: MessageKey,
        calibration_id: str,
        lr_consistency_px: float = 1.0,
        right_image_key: Optional[MessageKey] = None,
        source_id: Optional[str] = None,
        synthetic: bool = True,
    ) -> DepthEstimate:
        validate_depth_camera(left_camera)
        lg = cv2.cvtColor(left_gray_or_bgr, cv2.COLOR_BGR2GRAY) if left_gray_or_bgr.ndim == 3 else left_gray_or_bgr
        rg = cv2.cvtColor(right_gray_or_bgr, cv2.COLOR_BGR2GRAY) if right_gray_or_bgr.ndim == 3 else right_gray_or_bgr
        p1 = 8 * self._block_size * self._block_size
        p2 = 32 * self._block_size * self._block_size
        left_matcher = cv2.StereoSGBM_create(
            minDisparity=0,
            numDisparities=self._num_disp,
            blockSize=self._block_size,
            P1=p1,
            P2=p2,
            uniquenessRatio=10,
            speckleWindowSize=50,
            speckleRange=2,
        )
        right_matcher = cv2.StereoSGBM_create(
            minDisparity=-self._num_disp,
            numDisparities=self._num_disp,
            blockSize=self._block_size,
            P1=p1,
            P2=p2,
            uniquenessRatio=10,
            speckleWindowSize=50,
            speckleRange=2,
        )
        dl = left_matcher.compute(lg, rg).astype(np.float64) / 16.0
        dr = right_matcher.compute(rg, lg).astype(np.float64) / 16.0
        h, w = dl.shape
        xx = np.arange(w)[None, :]
        x_r = np.rint(xx - dl).astype(np.int64)
        valid = (dl > 0.0) & (x_r >= 0) & (x_r < w)
        x_r_clamped = np.clip(x_r, 0, w - 1)
        yy = np.arange(h)[:, None]
        rev = dr[yy, x_r_clamped]
        valid &= (rev >= -self._num_disp) & (rev < 0.0) & (np.abs(dl + rev) <= lr_consistency_px)

        prov = Provenance(
            producer=self.MODULE_ID,
            backend=self.BACKEND_NAME,
            algorithm_version=self.VERSION,
            code_revision="phase2_local",
            config_hash="m14_sgbm_v1",
            input_keys=(image_key,) if right_image_key is None else (image_key, right_image_key),
            correlation_ids=(f"m14_stereo:{left_camera.camera_id}",),
            synthetic=synthetic,
            evaluation_tier=EvaluationTier.SYNTHETIC if synthetic else EvaluationTier.EXPERIMENTAL,
        )
        return disparity_to_metric_depth(
            dl,
            left_camera,
            baseline_m,
            right_cx_px=right_cx_px,
            run_id=run_id,
            epoch=epoch,
            source_id=source_id or self.MODULE_ID,
            seq=seq,
            t_capture_ns=t_capture_ns,
            t_measurement_ns=t_measurement_ns,
            image_key=image_key,
            provenance=prov,
            calibration_id=calibration_id,
            valid_mask=valid,
        )

    def shutdown(self) -> None:
        self._lifecycle.mark_closed()


class _DeferredNeuralDepthBackendStub:
    """Explicitly non-operational future neural depth backend interface (GPU deferred)."""

    def __init__(self, backend_name: str, cap: CapabilityDeclaration, reason_note: str) -> None:
        self._backend_name = backend_name
        self._cap = cap
        self._note = reason_note

    def capability(self) -> CapabilityDeclaration:
        return self._cap

    def initialize(self, config: ModuleConfig, ctx: RuntimeContext) -> None:
        raise BackendUnavailableError(
            f"Neural backend {self._backend_name!r} is preserved as an interface only and NOT operational in Phase 2 core-cpu: {self._note}",
            reason=ReasonCode.UNVERIFIED_BACKEND,
        )

    def shutdown(self) -> None:
        return None


def _dav2_capability() -> CapabilityDeclaration:
    return CapabilityDeclaration(
        backend_name="m14_depth_anything_v2",
        module_id="M14_metric_depth_foundation",
        version="0.3.0-interface-only",
        supported_modes=(ExecutionMode.REPLAY, ExecutionMode.LIVE_PASSIVE),
        input_types=(MessageType.SENSOR_FRAME,),
        output_types=(MessageType.DEPTH_MAP,),
        requires_gpu=True,
        requires_calibration=False,
        deterministic=False,
        simulation_only=False,
        resource_budget=ResourceBudget(
            max_ram_mb=2048,
            max_vram_mb=1024,
            max_cpu_threads=4,
            max_latency_ms=100.0,
            requires_gpu=True,
            allow_network_downloads=False,
        ),
        notes=f"NOT OPERATIONAL in Phase 2 (interface preserved). {LEGACY_CUDA_FP16_ISSUE_NOTE}",
    )


def _metric3d_capability() -> CapabilityDeclaration:
    return CapabilityDeclaration(
        backend_name="m14_metric3d_v2",
        module_id="M14_metric_depth_foundation",
        version="0.3.0-interface-only",
        supported_modes=(ExecutionMode.REPLAY,),
        input_types=(MessageType.SENSOR_FRAME, MessageType.CALIBRATION),
        output_types=(MessageType.DEPTH_MAP,),
        requires_gpu=True,
        requires_calibration=True,
        deterministic=False,
        simulation_only=False,
        resource_budget=ResourceBudget(
            max_ram_mb=4096,
            max_vram_mb=3072,
            max_cpu_threads=4,
            max_latency_ms=250.0,
            requires_gpu=True,
            allow_network_downloads=False,
        ),
        notes="NOT OPERATIONAL in Phase 2 (interface preserved; requires approved weights & GPU env).",
    )


def register_m14_backends(registry: BackendRegistry) -> None:
    """Register operational CPU depth backends and explicitly-non-operational neural interfaces."""
    registry.register(CpuSyntheticMetricDepthBackend().capability(), lambda: CpuSyntheticMetricDepthBackend())
    registry.register(CpuAnchoredDepthBackend().capability(), lambda: CpuAnchoredDepthBackend())
    registry.register(CpuStereoSgbmDepthBackend().capability(), lambda: CpuStereoSgbmDepthBackend())

    dav2_cap = _dav2_capability()
    registry.register(
        dav2_cap,
        lambda: _DeferredNeuralDepthBackendStub(dav2_cap.backend_name, dav2_cap, LEGACY_CUDA_FP16_ISSUE_NOTE),
    )
    m3d_cap = _metric3d_capability()
    registry.register(
        m3d_cap,
        lambda: _DeferredNeuralDepthBackendStub(m3d_cap.backend_name, m3d_cap, "GPU neural weights not installed"),
    )


def create_m14_health_monitor() -> HealthMonitor:
    """Create canonical F00 HealthMonitor tracking M14 depth validity and anchoring failures."""
    return HealthMonitor(
        module_id="M14_metric_depth_foundation",
        rules=(
            HealthRule(
                check_id="depth_invalid_fraction",
                enter_threshold=0.5,
                exit_threshold=0.2,
                severity=HealthState.DEGRADED,
                bad_samples=1,
                good_samples=2,
                ttl_ns=1_000_000_000,
                reason_code=ReasonCode.INVALID_EVIDENCE,
            ),
            HealthRule(
                check_id="anchor_failure",
                enter_threshold=0.5,
                exit_threshold=0.1,
                severity=HealthState.FAILED,
                bad_samples=1,
                good_samples=2,
                ttl_ns=1_000_000_000,
                reason_code=ReasonCode.NO_SCALE,
            ),
        ),
    )
