"""
AETHER ADAS 2.0 — M14 Depth Representations, Validity Masks, Conversions & Quality Diagnostics.

Explicitly separates all six DepthKind representations:
- AXIAL_M (optical-axis Z in meters)
- RANGE_M (Euclidean ray distance r in meters)
- INVERSE_M (inverse axial depth 1/Z in m^-1)
- RELATIVE_INVERSE (arbitrary up-to-affine inverse depth — NEVER metric)
- RELATIVE_DEPTH (arbitrary up-to-scale/shift depth — NEVER metric)
- DISPLAY (visualization-only colormap/normalized depth — NEVER metric)

Enforces F00 MetricValidityGate and fixes M14's K[1,0] vs K[0,1] skew bug via F00 validate_intrinsics_matrix.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple

import numpy as np

from ...core.contracts import DepthMap, Envelope
from ...core.geometry import validate_intrinsics_matrix
from ...core.types import (
    BufferRef,
    ClockDomain,
    DepthKind,
    DistortionModel,
    EnvelopeStatus,
    EvaluationTier,
    MessageKey,
    MessageType,
    MetricEvidence,
    MetricValidationStatus,
    Provenance,
    ReasonCode,
    ScaleStatus,
    TimeQuality,
    readonly_array,
    validate_finite_float,
    validate_nonempty_str,
)
from ..m07_calibration.models import CalibratedCamera

METRIC_DEPTH_KINDS = frozenset({DepthKind.AXIAL_M, DepthKind.RANGE_M, DepthKind.INVERSE_M})
NON_METRIC_DEPTH_KINDS = frozenset({DepthKind.RELATIVE_INVERSE, DepthKind.RELATIVE_DEPTH, DepthKind.DISPLAY})
SUPPORTED_DEPTH_DISTORTION_MODELS = frozenset({DistortionModel.NONE, DistortionModel.PINHOLE_RADTAN})


def validate_depth_camera(camera: CalibratedCamera) -> CalibratedCamera:
    """
    Validate that camera intrinsics satisfy BOTH K[0,1] == 0 and K[1,0] == 0 (fixing M14 skew bug)
    and use ONLY explicitly implemented & verified camera distortion models.
    """
    if not isinstance(camera, CalibratedCamera):
        raise TypeError("camera must be M07 CalibratedCamera")
    validate_intrinsics_matrix(camera.K)
    if camera.distortion_model not in SUPPORTED_DEPTH_DISTORTION_MODELS:
        raise ValueError(
            f"Unsupported camera distortion model for M14 depth: {camera.distortion_model.value!r}; "
            f"supported models are {sorted(m.value for m in SUPPORTED_DEPTH_DISTORTION_MODELS)}"
        )
    return camera


def _buffer_ref_for_array(arr: np.ndarray, prefix: str) -> BufferRef:
    raw_bytes = np.ascontiguousarray(arr).tobytes()
    full_sha = hashlib.sha256(raw_bytes).hexdigest().lower()
    enc = "FLOAT32" if arr.dtype == np.float32 else ("BOOL8" if arr.dtype == np.bool_ else str(arr.dtype).upper())
    return BufferRef(
        buffer_id=f"{prefix}_{full_sha[:16]}",
        shape=tuple(int(d) for d in arr.shape),
        dtype=str(arr.dtype),
        encoding=enc,
        byte_length=len(raw_bytes),
        sha256=full_sha,
    )


@dataclass(frozen=True)
class DepthQualityDiagnostics:
    total_pixels: int
    valid_pixels: int
    invalid_pixels: int
    non_finite_pixels: int
    non_positive_pixels: int
    out_of_range_pixels: int
    valid_coverage: float
    min_valid_value: Optional[float]
    max_valid_value: Optional[float]
    mean_sigma_m: Optional[float]
    reasons: Tuple[ReasonCode, ...]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_pixels": self.total_pixels,
            "valid_pixels": self.valid_pixels,
            "invalid_pixels": self.invalid_pixels,
            "non_finite_pixels": self.non_finite_pixels,
            "non_positive_pixels": self.non_positive_pixels,
            "out_of_range_pixels": self.out_of_range_pixels,
            "valid_coverage": self.valid_coverage,
            "min_valid_value": self.min_valid_value,
            "max_valid_value": self.max_valid_value,
            "mean_sigma_m": self.mean_sigma_m,
            "reasons": [r.value for r in self.reasons],
        }


@dataclass(frozen=True)
class DepthEstimate:
    """
    Immutable F00-compliant depth bundle holding:
    - F00 Envelope (carrying DepthMap payload, ScaleStatus, MetricValidationStatus, Provenance)
    - Read-only float64 `values` (invalid pixels scrubbed to 0.0, NEVER hidden NaN in valid mask)
    - Read-only bool `valid_mask`
    - Optional read-only float64 `sigma_z_m` (strictly None on non-metric kinds)
    - Immutable diagnostics key-value tuple (cannot be mutated post-construction!)
    """

    envelope: Envelope
    depth_kind: DepthKind
    values: np.ndarray
    valid_mask: np.ndarray
    sigma_z_m: Optional[np.ndarray] = None
    diagnostics: Tuple[Tuple[str, Any], ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not isinstance(self.envelope, Envelope):
            raise TypeError("envelope must be F00 Envelope")
        if self.envelope.message_type != MessageType.DEPTH_MAP:
            raise ValueError(f"Expected DEPTH_MAP envelope, got {self.envelope.message_type.value}")
        if not isinstance(self.depth_kind, DepthKind):
            raise TypeError("depth_kind must be DepthKind")

        vals = np.array(self.values, dtype=np.float64, copy=True)
        vmask = np.array(self.valid_mask, dtype=bool, copy=True)
        if vals.ndim != 2 or vmask.shape != vals.shape:
            raise ValueError(f"values {vals.shape} and valid_mask {vmask.shape} must be matching 2D arrays")

        # Scrub non-finite and non-positive metric pixels into valid_mask=False
        finite_ok = np.isfinite(vals)
        vmask &= finite_ok
        if self.depth_kind in METRIC_DEPTH_KINDS:
            vmask &= vals > 0.0
        vals[~vmask] = 0.0
        vals.flags.writeable = False
        vmask.flags.writeable = False
        object.__setattr__(self, "values", vals)
        object.__setattr__(self, "valid_mask", vmask)

        if self.sigma_z_m is not None:
            if self.depth_kind not in METRIC_DEPTH_KINDS:
                raise ValueError("Metric uncertainty sigma_z_m is forbidden on non-metric depth kinds")
            sig = np.array(self.sigma_z_m, dtype=np.float64, copy=True)
            if sig.shape != vals.shape:
                raise ValueError(f"sigma_z_m shape {sig.shape} != values shape {vals.shape}")
            sig_ok = vmask & np.isfinite(sig) & (sig > 0.0)
            sig[~sig_ok] = 0.0
            sig.flags.writeable = False
            object.__setattr__(self, "sigma_z_m", sig)

        # Enforce strict consistency between DepthKind and Envelope ScaleStatus/MetricValidationStatus
        if self.depth_kind in NON_METRIC_DEPTH_KINDS:
            if self.envelope.scale_status == ScaleStatus.METRIC:
                raise ValueError(f"Non-metric depth_kind={self.depth_kind.value} cannot have scale_status=METRIC")
            if self.envelope.metric_validation_status in (
                MetricValidationStatus.METRIC_UNVALIDATED,
                MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC,
            ):
                raise ValueError(f"Non-metric depth_kind={self.depth_kind.value} cannot claim metric validation")

    @property
    def shape(self) -> Tuple[int, int]:
        return (int(self.values.shape[0]), int(self.values.shape[1]))

    def diagnostics_dict(self) -> Dict[str, Any]:
        return dict(self.diagnostics)


def inspect_depth_quality(
    raw_values: np.ndarray,
    *,
    depth_kind: DepthKind,
    valid_mask: Optional[np.ndarray] = None,
    sigma_z_m: Optional[np.ndarray] = None,
    min_depth_m: float = 0.2,
    max_depth_m: float = 80.0,
) -> Tuple[np.ndarray, np.ndarray, DepthQualityDiagnostics]:
    """
    Validate raw depth array, detect NaN/Inf/non-positive/out-of-range pixels,
    and return (scrubbed_values, clean_valid_mask, DepthQualityDiagnostics).
    """
    arr = np.asarray(raw_values, dtype=np.float64)
    if arr.ndim != 2 or arr.size == 0:
        raise ValueError(f"raw_values must be non-empty 2D array, got shape {arr.shape}")
    min_d = validate_finite_float(min_depth_m, "min_depth_m", strictly_positive=True)
    max_d = validate_finite_float(max_depth_m, "max_depth_m", strictly_positive=True)
    if max_d <= min_d:
        raise ValueError("max_depth_m must exceed min_depth_m")

    if valid_mask is None:
        base_mask = np.ones(arr.shape, dtype=bool)
    else:
        base_mask = np.asarray(valid_mask, dtype=bool)
        if base_mask.shape != arr.shape:
            raise ValueError(f"valid_mask shape {base_mask.shape} != raw_values shape {arr.shape}")

    finite_mask = np.isfinite(arr)
    non_finite_cnt = int(np.sum(base_mask & (~finite_mask)))
    clean_mask = base_mask & finite_mask

    non_pos_cnt = 0
    oor_cnt = 0
    if depth_kind in METRIC_DEPTH_KINDS:
        pos_mask = np.zeros(arr.shape, dtype=bool)
        pos_mask[clean_mask] = arr[clean_mask] > 0.0
        non_pos_cnt = int(np.sum(clean_mask & (~pos_mask)))
        clean_mask &= pos_mask

        if depth_kind in (DepthKind.AXIAL_M, DepthKind.RANGE_M):
            in_range = np.zeros(arr.shape, dtype=bool)
            in_range[clean_mask] = (arr[clean_mask] >= min_d) & (arr[clean_mask] <= max_d)
            oor_cnt = int(np.sum(clean_mask & (~in_range)))
            clean_mask &= in_range
        elif depth_kind == DepthKind.INVERSE_M:
            lo_q = 1.0 / max_d
            hi_q = 1.0 / min_d
            in_range = np.zeros(arr.shape, dtype=bool)
            in_range[clean_mask] = (arr[clean_mask] >= lo_q) & (arr[clean_mask] <= hi_q)
            oor_cnt = int(np.sum(clean_mask & (~in_range)))
            clean_mask &= in_range

    scrubbed = np.where(clean_mask, arr, 0.0).astype(np.float64)
    scrubbed.flags.writeable = False
    clean_mask.flags.writeable = False

    tot = int(arr.size)
    v_cnt = int(np.sum(clean_mask))
    inv_cnt = tot - v_cnt
    cov = float(v_cnt) / float(tot)
    reasons = []
    if v_cnt == 0:
        reasons.append(ReasonCode.NO_EVIDENCE)
    if non_finite_cnt > 0 or non_pos_cnt > 0:
        reasons.append(ReasonCode.INVALID_EVIDENCE)
    if depth_kind in NON_METRIC_DEPTH_KINDS:
        reasons.append(ReasonCode.NO_SCALE)

    mean_sig: Optional[float] = None
    if sigma_z_m is not None and v_cnt > 0:
        s_arr = np.asarray(sigma_z_m, dtype=np.float64)
        s_ok = clean_mask & np.isfinite(s_arr) & (s_arr > 0.0)
        if np.any(s_ok):
            mean_sig = float(np.mean(s_arr[s_ok]))

    diag = DepthQualityDiagnostics(
        total_pixels=tot,
        valid_pixels=v_cnt,
        invalid_pixels=inv_cnt,
        non_finite_pixels=non_finite_cnt,
        non_positive_pixels=non_pos_cnt,
        out_of_range_pixels=oor_cnt,
        valid_coverage=cov,
        min_valid_value=float(np.min(scrubbed[clean_mask])) if v_cnt > 0 else None,
        max_valid_value=float(np.max(scrubbed[clean_mask])) if v_cnt > 0 else None,
        mean_sigma_m=mean_sig,
        reasons=tuple(dict.fromkeys(reasons)),
    )
    return scrubbed, clean_mask, diag


def build_depth_estimate(
    *,
    raw_values: np.ndarray,
    depth_kind: DepthKind,
    run_id: str,
    epoch: int,
    source_id: str,
    seq: int,
    t_capture_ns: int,
    t_measurement_ns: int,
    frame_id: str,
    image_key: MessageKey,
    provenance: Provenance,
    calibration_id: Optional[str],
    valid_mask: Optional[np.ndarray] = None,
    sigma_z_m: Optional[np.ndarray] = None,
    min_depth_m: float = 0.2,
    max_depth_m: float = 80.0,
    clock_id: str = "canonical_clock",
    clock_domain: ClockDomain = ClockDomain.RUN_LOCAL_CANONICAL,
    time_quality: TimeQuality = TimeQuality.SIM,
    scale_model: Optional[str] = None,
    metric_evidence: Optional[MetricEvidence] = None,
    extra_reasons: Tuple[ReasonCode, ...] = (),
    extra_diagnostics: Optional[Dict[str, Any]] = None,
    force_invalid: bool = False,
) -> DepthEstimate:
    """
    Construct a fully validated F00 DepthEstimate enforcing strict scale & epistemic status:
    - Non-metric DepthKind -> RELATIVE / DISPLAY_ONLY scale & RELATIVE_SCALE / UNKNOWN_SCALE status.
    - Metric DepthKind without MetricEvidence -> METRIC_UNVALIDATED (SI units NEVER self-validate!).
    - Metric DepthKind with valid held-out MetricEvidence -> EMPIRICALLY_VALIDATED_METRIC.
    - Invalid/empty depth -> EnvelopeStatus.INVALID + INVALID_OBSERVATION.
    """
    scrubbed, clean_mask, qdiag = inspect_depth_quality(
        raw_values,
        depth_kind=depth_kind,
        valid_mask=valid_mask,
        sigma_z_m=sigma_z_m if depth_kind in METRIC_DEPTH_KINDS else None,
        min_depth_m=min_depth_m,
        max_depth_m=max_depth_m,
    )
    if force_invalid or qdiag.valid_pixels == 0:
        clean_mask = np.zeros(scrubbed.shape, dtype=bool)
        clean_mask.flags.writeable = False
        scrubbed = np.zeros(scrubbed.shape, dtype=np.float64)
        scrubbed.flags.writeable = False
        sig_out = None
        env_status = EnvelopeStatus.INVALID
        scale_st = ScaleStatus.UNSCALED if depth_kind in METRIC_DEPTH_KINDS else ScaleStatus.RELATIVE
        metric_st = MetricValidationStatus.INVALID_OBSERVATION
        payload = None
        reasons = tuple(dict.fromkeys((*qdiag.reasons, *extra_reasons, ReasonCode.INVALID_EVIDENCE)))
    else:
        reasons = tuple(dict.fromkeys((*qdiag.reasons, *extra_reasons)))
        if depth_kind == DepthKind.DISPLAY:
            scale_st = ScaleStatus.DISPLAY_ONLY
            metric_st = MetricValidationStatus.UNKNOWN_SCALE
            sig_out = None
        elif depth_kind in (DepthKind.RELATIVE_INVERSE, DepthKind.RELATIVE_DEPTH):
            scale_st = ScaleStatus.RELATIVE
            metric_st = MetricValidationStatus.RELATIVE_SCALE
            sig_out = None
        else:
            sig_out = sigma_z_m
            if calibration_id is None:
                scale_st = ScaleStatus.UNSCALED
                metric_st = MetricValidationStatus.UNKNOWN_SCALE
                reasons = tuple(dict.fromkeys((*reasons, ReasonCode.NO_CALIBRATION)))
            elif (
                metric_evidence is not None
                and not provenance.synthetic
                and provenance.evaluation_tier == EvaluationTier.BENCHMARKED
                and not provenance.legacy_heuristic_ancestor
            ):
                scale_st = ScaleStatus.METRIC
                metric_st = MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC
            else:
                scale_st = ScaleStatus.METRIC
                metric_st = MetricValidationStatus.METRIC_UNVALIDATED

        env_status = EnvelopeStatus.VALID if qdiag.valid_coverage > 0.0 else EnvelopeStatus.INVALID
        val_f32 = scrubbed.astype(np.float32)
        var_ref = None
        if sig_out is not None:
            var_f32 = np.where(clean_mask, np.square(np.asarray(sig_out, dtype=np.float64)), 0.0).astype(np.float32)
            var_ref = _buffer_ref_for_array(var_f32, "depth_var")

        lo_v = qdiag.min_valid_value if qdiag.min_valid_value is not None else min_depth_m
        hi_v = qdiag.max_valid_value if qdiag.max_valid_value is not None else max_depth_m
        if hi_v <= lo_v:
            hi_v = lo_v + 1e-6

        payload = DepthMap(
            image_key=image_key,
            values_ref=_buffer_ref_for_array(val_f32, "depth_val"),
            valid_mask_ref=_buffer_ref_for_array(clean_mask, "depth_mask"),
            depth_kind=depth_kind,
            min_valid_value=float(lo_v),
            max_valid_value=float(hi_v),
            variance_ref=var_ref,
            scale_model=scale_model,
        )

    env = Envelope(
        message_type=MessageType.DEPTH_MAP,
        run_id=run_id,
        epoch=epoch,
        source_id=source_id,
        seq=seq,
        t_capture_ns=t_capture_ns,
        t_measurement_ns=t_measurement_ns,
        clock_id=clock_id,
        clock_domain=clock_domain,
        time_quality=time_quality,
        frame_id=frame_id,
        calibration_id=calibration_id,
        status=env_status,
        reason_codes=reasons,
        provenance=provenance,
        scale_status=scale_st,
        metric_validation_status=metric_st,
        metric_evidence=metric_evidence if metric_st == MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC else None,
        payload=payload,
    )
    diag_items = dict(qdiag.to_dict())
    if extra_diagnostics:
        diag_items.update(extra_diagnostics)
    return DepthEstimate(
        envelope=env,
        depth_kind=depth_kind,
        values=scrubbed,
        valid_mask=clean_mask,
        sigma_z_m=sig_out,
        diagnostics=tuple(sorted(diag_items.items())),
    )


def convert_metric_depth_representation(
    depth: DepthEstimate,
    target_kind: DepthKind,
    *,
    camera: Optional[CalibratedCamera] = None,
) -> DepthEstimate:
    """
    Explicitly convert between metric depth representations:
    AXIAL_M <-> RANGE_M <-> INVERSE_M.

    Structurally FORBIDS converting relative/display depth into metric representations
    without explicit calibrated anchoring!
    """
    if depth.depth_kind not in METRIC_DEPTH_KINDS or target_kind not in METRIC_DEPTH_KINDS:
        raise ValueError(
            f"Cannot directly convert between {depth.depth_kind.value} and {target_kind.value}; "
            "relative/display depth requires calibrated metric anchoring"
        )
    if depth.depth_kind == target_kind:
        return depth

    h, w = depth.shape
    vals = depth.values
    mask = depth.valid_mask
    sig = depth.sigma_z_m

    # Compute ray norm map ||K^-1 [u, v, 1]|| when RANGE_M is involved
    ray_norms: Optional[np.ndarray] = None
    if DepthKind.RANGE_M in (depth.depth_kind, target_kind):
        if camera is None:
            raise ValueError("CalibratedCamera is required to convert between AXIAL_M/INVERSE_M and RANGE_M")
        validate_depth_camera(camera)
        if (camera.height, camera.width) != (h, w):
            raise ValueError(f"Camera shape {(camera.height, camera.width)} != depth shape {(h, w)}")
        uu, vv = np.meshgrid(np.arange(w, dtype=np.float64), np.arange(h, dtype=np.float64))
        uv_flat = np.column_stack([uu.ravel(), vv.ravel()])
        rays_z1, ok_r = camera.unproject_rays(uv_flat, normalize=False)
        norms = np.linalg.norm(rays_z1, axis=1).reshape(h, w)
        mask = mask & ok_r.reshape(h, w)
        ray_norms = norms

    # Step 1: convert source -> AXIAL_M
    axial = np.zeros_like(vals)
    axial_sig = None if sig is None else np.zeros_like(sig)
    if depth.depth_kind == DepthKind.AXIAL_M:
        axial[mask] = vals[mask]
        if axial_sig is not None and sig is not None:
            axial_sig[mask] = sig[mask]
    elif depth.depth_kind == DepthKind.INVERSE_M:
        axial[mask] = 1.0 / vals[mask]
        if axial_sig is not None and sig is not None:
            # First-order: |d(1/q)/dq| = 1/q^2 = Z^2
            axial_sig[mask] = sig[mask] * (axial[mask] * axial[mask])
    elif depth.depth_kind == DepthKind.RANGE_M:
        assert ray_norms is not None
        axial[mask] = vals[mask] / ray_norms[mask]
        if axial_sig is not None and sig is not None:
            axial_sig[mask] = sig[mask] / ray_norms[mask]

    # Step 2: convert AXIAL_M -> target_kind
    out = np.zeros_like(vals)
    out_sig = None if axial_sig is None else np.zeros_like(axial_sig)
    if target_kind == DepthKind.AXIAL_M:
        out[mask] = axial[mask]
        if out_sig is not None and axial_sig is not None:
            out_sig[mask] = axial_sig[mask]
    elif target_kind == DepthKind.INVERSE_M:
        out[mask] = 1.0 / axial[mask]
        if out_sig is not None and axial_sig is not None:
            out_sig[mask] = axial_sig[mask] / (axial[mask] * axial[mask])
    elif target_kind == DepthKind.RANGE_M:
        assert ray_norms is not None
        out[mask] = axial[mask] * ray_norms[mask]
        if out_sig is not None and axial_sig is not None:
            out_sig[mask] = axial_sig[mask] * ray_norms[mask]

    env = depth.envelope
    return build_depth_estimate(
        raw_values=out,
        depth_kind=target_kind,
        run_id=env.run_id,
        epoch=env.epoch,
        source_id=env.source_id,
        seq=env.seq,
        t_capture_ns=env.t_capture_ns,
        t_measurement_ns=env.t_measurement_ns,
        frame_id=env.frame_id,
        image_key=env.payload.image_key if env.payload is not None else env.key,
        provenance=env.provenance,
        calibration_id=env.calibration_id,
        valid_mask=mask,
        sigma_z_m=out_sig,
        clock_id=env.clock_id,
        clock_domain=env.clock_domain,
        time_quality=env.time_quality,
        scale_model=env.payload.scale_model if env.payload is not None else None,
        metric_evidence=env.metric_evidence,
        extra_diagnostics={"converted_from": depth.depth_kind.value},
    )
