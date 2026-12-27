"""
AETHER ADAS 2.0 — M08 Backend Registry Declarations & Preserved Future Learned BEV Interfaces.

Operational CPU backends (Phase 2):
- `m08_cpu_panorama`: Visual display-only surround stitching.
- `m08_cpu_ground_ipm`: Conditional flat-ground-plane inverse perspective mapping.
- `m08_cpu_metric_bev`: Depth-assisted height-aware FLU metric BEV & occupancy evidence.

Preserved future learned BEV capabilities inside M08 (per ratified ADR-R001 — NO M18!):
- `m08_bevformer`: Documented future temporal camera BEV backend (UNAVAILABLE on core-cpu, not installed).
- `m08_bevfusion`: Documented future multi-sensor camera+LiDAR BEV backend (UNAVAILABLE on core-cpu, not installed).
- `m08_hybrid_learned_bev`: Documented future classical+learned hybrid BEV capability (UNAVAILABLE on core-cpu).
"""

from __future__ import annotations

from ...core.health import HealthMonitor, HealthRule
from ...core.types import ExecutionMode, HealthState, MessageType, ReasonCode
from ...runtime.protocol import (
    CapabilityDeclaration,
    LifecycleGuard,
    ModuleConfig,
    ResourceBudget,
    RuntimeContext,
)
from ...runtime.registry import BackendRegistry, BackendUnavailableError


class _CpuM08Backend:
    def __init__(self, cap: CapabilityDeclaration) -> None:
        self._cap = cap
        self._lifecycle = LifecycleGuard(cap.backend_name)

    def capability(self) -> CapabilityDeclaration:
        return self._cap

    def initialize(self, config: ModuleConfig, ctx: RuntimeContext) -> None:
        self._lifecycle.mark_configured()
        self._lifecycle.mark_running()

    def shutdown(self) -> None:
        self._lifecycle.mark_closed()


class _FutureLearnedBevStub:
    """Explicitly unimplemented future learned BEV capability preserved inside M08 (ADR-R001)."""

    def __init__(self, cap: CapabilityDeclaration) -> None:
        self._cap = cap

    def capability(self) -> CapabilityDeclaration:
        return self._cap

    def initialize(self, config: ModuleConfig, ctx: RuntimeContext) -> None:
        raise BackendUnavailableError(
            f"Future learned BEV backend {self._cap.backend_name!r} is preserved as a documented M08 "
            "capability only and NOT installed or executable in Phase 2 core-cpu.",
            reason=ReasonCode.UNVERIFIED_BACKEND,
        )

    def shutdown(self) -> None:
        return None


def register_m08_backends(registry: BackendRegistry) -> None:
    """Register operational CPU M08 backends and preserved future learned BEV capabilities."""
    mod_id = "M08_surround_stitching_and_bev"
    cpu_budget = ResourceBudget(
        max_ram_mb=1024,
        max_vram_mb=0,
        max_cpu_threads=4,
        max_latency_ms=100.0,
        requires_gpu=False,
        allow_network_downloads=False,
    )
    gpu_heavy_budget = ResourceBudget(
        max_ram_mb=8192,
        max_vram_mb=6144,
        max_cpu_threads=4,
        max_latency_ms=200.0,
        requires_gpu=True,
        allow_network_downloads=False,
    )

    cpu_caps = (
        CapabilityDeclaration(
            backend_name="m08_cpu_panorama",
            module_id=mod_id,
            version="0.2.0",
            supported_modes=(ExecutionMode.REPLAY, ExecutionMode.SIMULATION, ExecutionMode.LIVE_PASSIVE),
            input_types=(MessageType.SENSOR_FRAME, MessageType.CALIBRATION),
            output_types=(MessageType.SENSOR_FRAME,),
            requires_gpu=False,
            requires_calibration=True,
            deterministic=True,
            simulation_only=False,
            resource_budget=cpu_budget,
            notes="Display-only visual spherical/cylindrical panorama (never metric).",
        ),
        CapabilityDeclaration(
            backend_name="m08_cpu_ground_ipm",
            module_id=mod_id,
            version="0.2.0",
            supported_modes=(ExecutionMode.REPLAY, ExecutionMode.SIMULATION, ExecutionMode.LIVE_PASSIVE),
            input_types=(MessageType.SENSOR_FRAME, MessageType.CALIBRATION),
            output_types=(MessageType.BEV_GRID,),
            requires_gpu=False,
            requires_calibration=True,
            deterministic=True,
            simulation_only=False,
            resource_budget=cpu_budget,
            notes="Conditional flat-ground-plane IPM on canonical FLU BevGridSpec.",
        ),
        CapabilityDeclaration(
            backend_name="m08_cpu_metric_bev",
            module_id=mod_id,
            version="0.2.0",
            supported_modes=(ExecutionMode.REPLAY, ExecutionMode.SIMULATION, ExecutionMode.LIVE_PASSIVE),
            input_types=(MessageType.DEPTH_MAP, MessageType.CALIBRATION),
            output_types=(MessageType.BEV_GRID,),
            requires_gpu=False,
            requires_calibration=True,
            deterministic=True,
            simulation_only=False,
            resource_budget=cpu_budget,
            notes="Depth-assisted height-aware FLU metric BEV with correlation-damped occupancy evidence.",
        ),
    )
    for cap in cpu_caps:
        registry.register(cap, lambda c=cap: _CpuM08Backend(c))

    future_caps = (
        CapabilityDeclaration(
            backend_name="m08_bevformer",
            module_id=mod_id,
            version="0.2.0-future-interface",
            supported_modes=(ExecutionMode.REPLAY,),
            input_types=(MessageType.SENSOR_FRAME, MessageType.CALIBRATION),
            output_types=(MessageType.BEV_GRID,),
            requires_gpu=True,
            requires_calibration=True,
            deterministic=False,
            simulation_only=False,
            resource_budget=gpu_heavy_budget,
            notes="Preserved future BEVFormer capability (NOT installed/executed in Phase 2; exceeds 4 GB VRAM).",
        ),
        CapabilityDeclaration(
            backend_name="m08_bevfusion",
            module_id=mod_id,
            version="0.2.0-future-interface",
            supported_modes=(ExecutionMode.REPLAY,),
            input_types=(MessageType.SENSOR_FRAME, MessageType.LIDAR_CLOUD, MessageType.CALIBRATION),
            output_types=(MessageType.BEV_GRID,),
            requires_gpu=True,
            requires_calibration=True,
            deterministic=False,
            simulation_only=False,
            resource_budget=gpu_heavy_budget,
            notes="Preserved future BEVFusion capability (NOT installed/executed in Phase 2; exceeds 4 GB VRAM).",
        ),
        CapabilityDeclaration(
            backend_name="m08_hybrid_learned_bev",
            module_id=mod_id,
            version="0.2.0-future-interface",
            supported_modes=(ExecutionMode.REPLAY,),
            input_types=(MessageType.SENSOR_FRAME, MessageType.DEPTH_MAP, MessageType.CALIBRATION),
            output_types=(MessageType.BEV_GRID,),
            requires_gpu=True,
            requires_calibration=True,
            deterministic=False,
            simulation_only=False,
            resource_budget=gpu_heavy_budget,
            notes="Preserved ADR-R001 outstanding hybrid learned BEV capability (NO M18; NOT executed in Phase 2).",
        ),
    )
    for cap in future_caps:
        registry.register(cap, lambda c=cap: _FutureLearnedBevStub(c))


def create_m08_health_monitor() -> HealthMonitor:
    """Create canonical F00 HealthMonitor tracking M08 BEV visibility and fault degradation."""
    return HealthMonitor(
        module_id="M08_surround_stitching_and_bev",
        rules=(
            HealthRule(
                check_id="missing_camera_fraction",
                enter_threshold=0.25,
                exit_threshold=0.05,
                severity=HealthState.DEGRADED,
                bad_samples=1,
                good_samples=2,
                ttl_ns=1_000_000_000,
                reason_code=ReasonCode.NO_SENSOR,
            ),
            HealthRule(
                check_id="bev_invalid",
                enter_threshold=0.5,
                exit_threshold=0.1,
                severity=HealthState.FAILED,
                bad_samples=1,
                good_samples=2,
                ttl_ns=1_000_000_000,
                reason_code=ReasonCode.INVALID_EVIDENCE,
            ),
        ),
    )
