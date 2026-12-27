"""F00 Tests: Runtime Lifecycle, Config Validation, Bounded Queues, Scheduler, Model Registry & CPU-Only Guard."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

import pytest

from aether_adas.research.core import (
    Envelope,
    EnvelopeStatus,
    ExecutionMode,
    FrameRegistry,
    HealthReport,
    HealthState,
    MessageType,
    ModelFormat,
    ModelRecord,
    ModelRegistry,
    ModelSecurityError,
    ModelValidationStatus,
    MonotonicClock,
    NS_PER_MS,
    ReasonCode,
    SafetyBoundaryViolationError,
)
from aether_adas.research.runtime import (
    BackendRegistry,
    BackendUnavailableError,
    BoundedQueue,
    CancellationToken,
    CapabilityDeclaration,
    DeterministicReplayScheduler,
    InputBatch,
    LifecycleError,
    LifecycleGuard,
    LifecycleState,
    ModuleConfig,
    OverflowPolicy,
    ResourceBudget,
    RuntimeContext,
    StructuredDiagnosticLogger,
    TimeoutPolicy,
)
from tests.research.foundation.fixtures import (
    RUN_ID_FIXTURE,
    make_file_with_sha256,
    make_valid_metric_envelope,
)

ACTIVE_ROOT = Path(__file__).resolve().parents[3]


class _DummyModule:
    def __init__(self, module_id: str, *, sleep_advance_ns: int = 0, raise_exc: bool = False) -> None:
        self.module_id = module_id
        self._guard = LifecycleGuard(module_id)
        self._sleep_advance_ns = sleep_advance_ns
        self._raise_exc = raise_exc
        self._ctx: RuntimeContext | None = None
        self.resets: list[tuple[int, str]] = []
        self.seen_seqs: list[int] = []

    def configure(self, config: ModuleConfig, context: RuntimeContext) -> None:
        self._ctx = context
        self._guard.mark_configured()

    def start(self) -> None:
        self._guard.mark_running()

    def process(self, inputs: InputBatch) -> Sequence[Envelope]:
        self._guard.assert_running()
        if inputs.cancellation_token is not None:
            inputs.cancellation_token.check_cancelled()
        if self._ctx is not None and self._sleep_advance_ns > 0:
            self._ctx.clock.advance_ns(self._sleep_advance_ns)
        if self._raise_exc:
            raise RuntimeError("injected_module_fault")
        for env in inputs.envelopes:
            self.seen_seqs.append(env.seq)
        return ()

    def reset(self, epoch: int, reason: str) -> None:
        self.resets.append((epoch, reason))

    def health(self) -> HealthReport:
        return HealthReport(self.module_id, HealthState.OK, (), 0)

    def close(self) -> None:
        self._guard.mark_closed()


def test_f00_operates_cpu_only_without_torch_import() -> None:
    assert "torch" not in sys.modules
    assert "ultralytics" not in sys.modules
    assert "transformers" not in sys.modules


def test_lifecycle_guard_and_config_validation() -> None:
    guard = LifecycleGuard("m_test")
    assert guard.state == LifecycleState.CREATED
    with pytest.raises(LifecycleError):
        guard.mark_running()
    with pytest.raises(LifecycleError):
        guard.assert_running()
    guard.mark_configured()
    guard.mark_running()
    guard.assert_running()
    guard.mark_closed()
    assert guard.state == LifecycleState.CLOSED

    # Config validation
    cfg = ModuleConfig.from_dict(
        {
            "module_id": "m07_calibration",
            "backend_name": "opencv_cpu",
            "enabled": False,
            "seed": 11,
            "parameters": {"rms_limit_px": 0.5},
        }
    )
    assert cfg.params_dict()["rms_limit_px"] == 0.5

    # Unknown config key rejected
    with pytest.raises(ValueError, match="Unknown ModuleConfig keys"):
        ModuleConfig.from_dict({"module_id": "m07", "backend_name": "cpu", "rogue_key": 1})

    # Implicit network download prohibited
    with pytest.raises(ValueError, match="network downloads"):
        ResourceBudget(allow_network_downloads=True)

    # CUDA device without requires_gpu=True rejected
    with pytest.raises(ValueError, match="requires_gpu"):
        ModuleConfig(module_id="m01", backend_name="gpu_test", device="cuda")


def test_backend_registry_capabilities_and_cpu_gpu_gating() -> None:
    reg = BackendRegistry(host_gpu_available=False, host_vram_mb=0)
    cap_cpu = CapabilityDeclaration(
        backend_name="classical_cpu",
        module_id="m07",
        version="0.1.0",
        supported_modes=(ExecutionMode.REPLAY, ExecutionMode.SIMULATION),
        input_types=(MessageType.SENSOR_FRAME,),
        output_types=(MessageType.CALIBRATION,),
        requires_gpu=False,
        requires_calibration=False,
        deterministic=True,
        simulation_only=False,
        resource_budget=ResourceBudget(max_ram_mb=256, max_vram_mb=0, requires_gpu=False),
    )
    cap_gpu = CapabilityDeclaration(
        backend_name="heavy_cuda",
        module_id="m01",
        version="0.1.0",
        supported_modes=(ExecutionMode.REPLAY,),
        input_types=(MessageType.SENSOR_FRAME,),
        output_types=(MessageType.TRANSFORM_ESTIMATE,),
        requires_gpu=True,
        requires_calibration=True,
        deterministic=False,
        simulation_only=False,
        resource_budget=ResourceBudget(max_ram_mb=4096, max_vram_mb=8192, requires_gpu=True),
    )
    called = {"cpu": 0, "gpu": 0}
    reg.register(cap_cpu, lambda: (called.__setitem__("cpu", called["cpu"] + 1) or object()))  # type: ignore[arg-type]
    reg.register(cap_gpu, lambda: (called.__setitem__("gpu", called["gpu"] + 1) or object()))  # type: ignore[arg-type]

    # Lazy registration: factories NOT invoked until create()
    assert called == {"cpu": 0, "gpu": 0}
    report = reg.capability_report(execution_mode=ExecutionMode.REPLAY)
    by_name = {b["backend_name"]: b for b in report["backends"]}
    assert by_name["classical_cpu"]["eligible"] is True
    assert by_name["heavy_cuda"]["eligible"] is False

    # Requesting GPU backend on CPU host cleanly raises BackendUnavailableError without invoking factory
    with pytest.raises(BackendUnavailableError):
        reg.create("m01", "heavy_cuda", execution_mode=ExecutionMode.REPLAY)
    assert called["gpu"] == 0

    # Prohibited actuation name rejected
    with pytest.raises(SafetyBoundaryViolationError):
        reg.register(
            CapabilityDeclaration(
                backend_name="can_bus_driver",
                module_id="m12",
                version="0.1.0",
                supported_modes=(ExecutionMode.SIMULATION,),
                input_types=(),
                output_types=(),
                requires_gpu=False,
                requires_calibration=False,
                deterministic=True,
                simulation_only=True,
                resource_budget=ResourceBudget(),
            ),
            lambda: object(),  # type: ignore[arg-type]
        )


def test_bounded_queue_policies_and_replay_scheduler_fail_closed() -> None:
    q_rej: BoundedQueue[int] = BoundedQueue(capacity=2, policy=OverflowPolicy.REJECT_NEW)
    assert q_rej.push(1).accepted is True
    assert q_rej.push(2).accepted is True
    res = q_rej.push(3)
    assert res.accepted is False and res.reason == ReasonCode.QUEUE_OVERFLOW
    assert q_rej.rejected_count == 1 and q_rej.high_watermark == 2

    q_drop: BoundedQueue[int] = BoundedQueue(capacity=2, policy=OverflowPolicy.DROP_OLDEST)
    q_drop.push(10)
    q_drop.push(20)
    res_d = q_drop.push(30)
    assert res_d.accepted is True and res_d.evicted == 10 and res_d.reason == ReasonCode.QUEUE_OVERFLOW
    assert q_drop.evicted_count == 1 and q_drop.pop() == 20 and q_drop.pop() == 30

    # Scheduler: deterministic ordering, timeout, cancellation, exception isolation, epoch reset
    clock = MonotonicClock(deterministic=True, start_ns=1000)
    logger = StructuredDiagnosticLogger(max_records=64)
    ctx = RuntimeContext(
        clock=clock,
        frame_registry=FrameRegistry(),
        model_registry=ModelRegistry(),
        logger=logger,
        execution_mode=ExecutionMode.REPLAY,
    )
    sched = DeterministicReplayScheduler(
        RUN_ID_FIXTURE,
        ctx,
        timeout_policy=TimeoutPolicy(step_timeout_ns=50 * NS_PER_MS),
    )
    m_ok = _DummyModule("m_ok")
    m_slow = _DummyModule("m_slow", sleep_advance_ns=80 * NS_PER_MS)
    m_err = _DummyModule("m_err", raise_exc=True)
    for m in (m_ok, m_slow, m_err):
        m.configure(ModuleConfig(module_id=m.module_id, backend_name="dummy"), ctx)
        sched.add_module(m)

    sched.start_all()
    e2 = make_valid_metric_envelope(seq=2, t_capture_ns=200 * NS_PER_MS)
    e1 = make_valid_metric_envelope(seq=1, t_capture_ns=100 * NS_PER_MS)
    outs = sched.step(200 * NS_PER_MS, [e2, e1])
    # Ordered deterministically (seq 1 before seq 2)
    assert m_ok.seen_seqs == [1, 2]
    # m_slow -> DEADLINE UNAVAILABLE; m_err -> BACKEND_ERROR INVALID
    reasons = [o.reason_codes[0] for o in outs]
    assert ReasonCode.DEADLINE in reasons and ReasonCode.BACKEND_ERROR in reasons
    assert any(o.status == EnvelopeStatus.UNAVAILABLE for o in outs)
    assert any(o.status == EnvelopeStatus.INVALID for o in outs)

    # Cancellation token halts before invoking module
    tok = CancellationToken()
    tok.cancel("user_abort")
    cancel_outs = sched.step(300 * NS_PER_MS, [e1], cancellation_token=tok)
    assert len(cancel_outs) == 1 and cancel_outs[0].reason_codes == (ReasonCode.CANCELLED,)

    # Epoch reset propagates to all modules
    sched.reset_all(1, "replay_seek")
    assert all(m.resets == [(1, "replay_seek")] for m in (m_ok, m_slow, m_err))
    sched.close_all()
    assert len(logger.records()) >= 4


def test_model_registry_checksum_approval_format_and_scientific_validity_separation(tmp_path: Path) -> None:
    # 1. Load real F00 manifest & confirm bundled v1 weights are registered but UNAPPROVED for research core
    manifest_reg = ModelRegistry.from_json_file(
        ACTIVE_ROOT / "configs" / "research" / "f00_model_registry.json",
        allowed_root=ACTIVE_ROOT,
    )
    res_unapproved = manifest_reg.verify_for_load(
        "legacy_depth_anything_v2_vits",
        ACTIVE_ROOT / "models" / "depth_anything_v2_vits.pth",
    )
    assert res_unapproved.ok is False and res_unapproved.reason_code == ReasonCode.MODEL_UNAPPROVED

    # 2. Controlled local temp safetensors model: verify SHA-256 match, mismatch, and validity separation
    model_file = tmp_path / "toy_model.safetensors"
    good_sha = make_file_with_sha256(model_file, b"deterministic-synthetic-safetensors-header")

    reg = ModelRegistry(allowed_root=tmp_path)
    reg.register(
        ModelRecord(
            model_id="toy_v1",
            version="0.1.0",
            backend="cpu_stub",
            source="local_unit_test",
            license="MIT",
            sha256=good_sha,
            expected_format=ModelFormat.SAFETENSORS,
            capabilities=("synthetic_only",),
            min_ram_mb=64,
            min_vram_mb=0,
            requires_gpu=False,
            validation_status=ModelValidationStatus.CHECKSUM_VERIFIED_ONLY,
            approved=True,
            local_relative_path="toy_model.safetensors",
        )
    )

    # Checksum matches -> ok=True for integrity, BUT scientifically_validated MUST BE FALSE!
    res_ok = reg.require_verified_load("toy_v1", model_file, require_scientifically_validated=False)
    assert res_ok.ok is True and res_ok.checksum_matched is True and res_ok.scientifically_validated is False

    # Requiring scientific validation MUST REJECT a checksum-only model
    with pytest.raises(ModelSecurityError) as exc_info:
        reg.require_verified_load("toy_v1", model_file, require_scientifically_validated=True)
    assert exc_info.value.reason == ReasonCode.MISSING_METRIC_EVIDENCE

    # Corrupted file rejected with CHECKSUM_MISMATCH
    model_file.write_bytes(b"tampered-bytes")
    with pytest.raises(ModelSecurityError) as exc_bad:
        reg.require_verified_load("toy_v1", model_file)
    assert exc_bad.value.reason == ReasonCode.CHECKSUM_MISMATCH

    # Remote URL rejected at record construction
    with pytest.raises(ValueError, match="Remote model URLs"):
        ModelRecord(
            model_id="remote_bad",
            version="1.0",
            backend="hf",
            source="hf",
            license="MIT",
            sha256=good_sha,
            expected_format=ModelFormat.SAFETENSORS,
            capabilities=("test",),
            min_ram_mb=64,
            min_vram_mb=0,
            requires_gpu=False,
            validation_status=ModelValidationStatus.UNVALIDATED,
            approved=False,
            local_relative_path="https://example.com/model.safetensors",
        )
