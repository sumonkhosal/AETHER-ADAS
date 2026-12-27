"""AETHER ADAS 2.0 — M07 F00 Module Protocol Wrapper & Health Integration."""

from __future__ import annotations

from typing import Optional, Tuple

from ...core.contracts import Calibration, Envelope, HealthReport
from ...core.health import HealthMonitor, HealthRule
from ...core.types import (
    ClockDomain,
    EnvelopeStatus,
    EvaluationTier,
    ExecutionMode,
    HealthState,
    MessageType,
    MetricValidationStatus,
    Provenance,
    ReasonCode,
    ScaleStatus,
    TimeQuality,
)
from ...runtime.protocol import (
    CapabilityDeclaration,
    InputBatch,
    LifecycleGuard,
    ModuleConfig,
    ResourceBudget,
    RuntimeContext,
)
from ...runtime.registry import BackendRegistry
from .calibration import validate_calibration
from .registry import CalibrationRegistry


class M07CalibrationModule:
    """F00 Module protocol implementation serving validated versioned Calibration envelopes."""

    MODULE_ID = "M07_multi_camera_calibration"
    BACKEND_NAME = "m07_cpu_calibration"
    VERSION = "0.2.0"

    def __init__(self, registry: Optional[CalibrationRegistry] = None) -> None:
        self._registry = registry if registry is not None else CalibrationRegistry()
        self._lifecycle = LifecycleGuard(self.MODULE_ID)
        self._config: Optional[ModuleConfig] = None
        self._epoch: int = 0
        self._seq: int = 0
        self._health = HealthMonitor(
            module_id=self.MODULE_ID,
            rules=(
                HealthRule(
                    check_id="calibration_valid",
                    enter_threshold=0.5,
                    exit_threshold=0.1,
                    severity=HealthState.FAILED,
                    bad_samples=1,
                    good_samples=1,
                    ttl_ns=5_000_000_000,
                    reason_code=ReasonCode.NO_CALIBRATION,
                ),
            ),
        )

    @property
    def registry(self) -> CalibrationRegistry:
        return self._registry

    def capability(self) -> CapabilityDeclaration:
        return CapabilityDeclaration(
            backend_name=self.BACKEND_NAME,
            module_id=self.MODULE_ID,
            version=self.VERSION,
            supported_modes=(ExecutionMode.REPLAY, ExecutionMode.SIMULATION, ExecutionMode.LIVE_PASSIVE),
            input_types=(),
            output_types=(MessageType.CALIBRATION,),
            requires_gpu=False,
            requires_calibration=False,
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
            notes="CPU-only multi-camera calibration registry & validation module.",
        )

    def configure(self, config: ModuleConfig, ctx: RuntimeContext) -> None:
        self._config = config
        self._epoch = ctx.epoch
        self._lifecycle.mark_configured()
        self._lifecycle.mark_running()

    def step(self, batch: InputBatch, ctx: RuntimeContext) -> Tuple[Envelope, ...]:
        self._lifecycle.require_running()
        t_mono = ctx.clock.now_ns()
        cal_id = self._registry.active_calibration_id
        if cal_id is None:
            self._health.observe({"calibration_valid": 1.0}, t_mono)
            self._seq += 1
            env = Envelope(
                message_type=MessageType.CALIBRATION,
                run_id=ctx.run_id,
                epoch=ctx.epoch,
                source_id=self.MODULE_ID,
                seq=self._seq,
                t_capture_ns=batch.reference_time_ns,
                t_measurement_ns=batch.reference_time_ns,
                t_ingest_mono_ns=t_mono,
                t_publish_mono_ns=ctx.clock.now_ns(),
                clock_id="canonical_clock",
                clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
                time_quality=TimeQuality.SIM,
                frame_id="base_link",
                calibration_id=None,
                status=EnvelopeStatus.UNAVAILABLE,
                scale_status=ScaleStatus.NOT_APPLICABLE,
                metric_validation_status=MetricValidationStatus.INVALID_OBSERVATION,
                reason_codes=(ReasonCode.NO_CALIBRATION,),
                provenance=Provenance(
                    producer=self.MODULE_ID,
                    backend=self.BACKEND_NAME,
                    algorithm_version=self.VERSION,
                    code_revision="phase2_local",
                    config_hash="m07_default",
                    synthetic=True,
                    evaluation_tier=EvaluationTier.SYNTHETIC,
                ),
                payload=None,
            )
            return (env,)

        cal = self._registry.get(cal_id)
        val_rep = validate_calibration(cal, expected_parent_frame=None)
        self._health.observe({"calibration_valid": 0.0 if val_rep.valid else 1.0}, t_mono)
        self._seq += 1
        env = Envelope(
            message_type=MessageType.CALIBRATION,
            run_id=ctx.run_id,
            epoch=ctx.epoch,
            source_id=self.MODULE_ID,
            seq=self._seq,
            t_capture_ns=batch.reference_time_ns,
            t_measurement_ns=batch.reference_time_ns,
            t_ingest_mono_ns=t_mono,
            t_publish_mono_ns=ctx.clock.now_ns(),
            clock_id="canonical_clock",
            clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
            time_quality=TimeQuality.SIM,
            frame_id="base_link",
            calibration_id=cal.calibration_id,
            status=EnvelopeStatus.VALID if val_rep.valid else EnvelopeStatus.INVALID,
            scale_status=ScaleStatus.METRIC if val_rep.valid else ScaleStatus.UNSCALED,
            metric_validation_status=(
                MetricValidationStatus.METRIC_UNVALIDATED if val_rep.valid else MetricValidationStatus.INVALID_OBSERVATION
            ),
            reason_codes=val_rep.reasons,
            provenance=Provenance(
                producer=self.MODULE_ID,
                backend=self.BACKEND_NAME,
                algorithm_version=self.VERSION,
                code_revision="phase2_local",
                config_hash="m07_default",
                synthetic=True,
                evaluation_tier=EvaluationTier.SYNTHETIC,
            ),
            payload=cal if val_rep.valid else None,
        )
        return (env,)

    def reset(self, epoch: int, reason: str) -> None:
        self._epoch = epoch
        self._health.reset(epoch, reason, 0)

    def health(self) -> HealthReport:
        return self._health.report()

    def shutdown(self) -> None:
        self._lifecycle.mark_closed()


def register_m07_backends(registry: BackendRegistry) -> None:
    """Register M07 CPU calibration module factory into F00 BackendRegistry."""
    probe = M07CalibrationModule()
    registry.register(probe.capability(), lambda: M07CalibrationModule())
