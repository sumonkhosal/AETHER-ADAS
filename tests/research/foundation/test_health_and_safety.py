"""F00 Tests: Canonical Health FSM, Non-Demoting Failure Latching, Recovery, Reset & Safety Boundaries."""

from __future__ import annotations

import pytest

from aether_adas.research.core import (
    AdvisoryOnlyVlmGuard,
    ClaimStatus,
    ExecutionMode,
    Explanation,
    HealthMonitor,
    HealthReport,
    HealthRule,
    HealthState,
    MessageKey,
    MessageType,
    NS_PER_MS,
    ReasonCode,
    ResearchSnapshot,
    SOFTWARE_BOUNDARY_DISCLAIMER,
    SafetyActionLabel,
    SafetyBoundaryViolationError,
    SimulationContext,
    SimulationOnlyGate,
    assert_interface_allowed,
)
from tests.research.foundation.fixtures import RUN_ID_FIXTURE


def test_health_transitions_failure_latching_recovery_and_reset() -> None:
    events = []
    rules = (
        HealthRule(
            check_id="slam_loss",
            enter_threshold=1.0,
            exit_threshold=0.1,
            severity=HealthState.FAILED,
            bad_samples=1,
            good_samples=2,
            ttl_ns=500 * NS_PER_MS,
            required=True,
            stale_severity=HealthState.FAILED,
            latch_on_failed=True,
            reason_code=ReasonCode.NO_EVIDENCE,
        ),
        HealthRule(
            check_id="blur",
            enter_threshold=0.8,
            exit_threshold=0.5,
            severity=HealthState.DEGRADED,
            bad_samples=2,
            good_samples=2,
            ttl_ns=500 * NS_PER_MS,
            required=True,
            stale_severity=HealthState.DEGRADED,
            latch_on_failed=False,
            reason_code=ReasonCode.INVALID_EVIDENCE,
        ),
    )
    mon = HealthMonitor("m01_slam", rules, initial_epoch=0, recovery_good_samples=2, on_transition=events.append)

    # 1. Initial state is INIT (missing evidence never reports OK)
    assert mon.report().state == HealthState.INIT

    # 2. Clean observations -> OK
    r = mon.observe({"slam_loss": 0.0, "blur": 0.1}, 100 * NS_PER_MS)
    assert r.state == HealthState.OK and r.failure_latched is False

    # 3. Hysteresis: 1 bad blur sample stays OK; 2nd bad sample -> DEGRADED
    assert mon.observe({"slam_loss": 0.0, "blur": 0.9}, 150 * NS_PER_MS).state == HealthState.OK
    assert mon.observe({"slam_loss": 0.0, "blur": 0.9}, 200 * NS_PER_MS).state == HealthState.DEGRADED

    # 4. Hard fault -> FAILED and LATCHED
    r_fail = mon.observe({"slam_loss": 1.0, "blur": 0.1}, 250 * NS_PER_MS)
    assert r_fail.state == HealthState.FAILED and r_fail.failure_latched is True

    # 5. CRITICAL INVARIANT (fixes M10 core.py:69):
    # Missing (None), NaN, Inf, bool, clean samples, or stale ticks MUST NEVER clear FAILED!
    for idx, bad_val in enumerate((None, float("nan"), float("inf"), True, 0.0), start=1):
        r_chk = mon.observe({"slam_loss": bad_val, "blur": 0.0}, (250 + idx * 50) * NS_PER_MS)
        assert r_chk.state == HealthState.FAILED and r_chk.failure_latched is True
        assert ReasonCode.FAILURE_LATCHED in r_chk.reasons

    # Stale tick far past TTL STILL remains FAILED
    r_stale = mon.tick(2000 * NS_PER_MS)
    assert r_stale.state == HealthState.FAILED and r_stale.failure_latched is True

    # 6. Verified recovery workflow: FAILED -> RECOVERING -> failed check re-latches -> second attempt succeeds -> OK
    r_rec = mon.begin_recovery(2100 * NS_PER_MS, reason="relocalization_started")
    assert r_rec.state == HealthState.RECOVERING and r_rec.recovery_attempts == 1

    # Unverified external check forces back to FAILED
    r_fail_rec = mon.verify_recovery_step(
        {"slam_loss": 0.0, "blur": 0.1}, 2150 * NS_PER_MS, external_verification_passed=False
    )
    assert r_fail_rec.state == HealthState.FAILED and r_fail_rec.failure_latched is True

    # Second recovery attempt: 2 consecutive verified clean steps -> OK
    mon.begin_recovery(2200 * NS_PER_MS, reason="relocalization_retry")
    assert (
        mon.verify_recovery_step({"slam_loss": 0.0, "blur": 0.1}, 2250 * NS_PER_MS, external_verification_passed=True).state
        == HealthState.RECOVERING
    )
    r_ok = mon.verify_recovery_step({"slam_loss": 0.0, "blur": 0.1}, 2300 * NS_PER_MS, external_verification_passed=True)
    assert r_ok.state == HealthState.OK and r_ok.failure_latched is False

    # 7. Explicit epoch reset returns cleanly to INIT and rejects non-increasing epoch
    mon.observe({"slam_loss": 1.0}, 2350 * NS_PER_MS)
    assert mon.report().state == HealthState.FAILED
    with pytest.raises(ValueError, match="strictly >"):
        mon.reset(0, "bad_epoch", 2400 * NS_PER_MS)
    r_reset = mon.reset(1, "user_seek_reset", 2400 * NS_PER_MS)
    assert r_reset.state == HealthState.INIT and r_reset.failure_latched is False
    assert mon.epoch == 1
    assert len(events) > 0


def test_simulation_only_safety_boundary_negative_and_positive_cases() -> None:
    assert "NOT constitute an independently certified safety mechanism" in SOFTWARE_BOUNDARY_DISCLAIMER

    # 1. Missing or non-simulation modes MUST fail closed
    with pytest.raises(SafetyBoundaryViolationError):
        SimulationOnlyGate.require_simulation(None)
    for bad_mode in (ExecutionMode.LEGACY, ExecutionMode.LIVE_PASSIVE, ExecutionMode.REPLAY):
        with pytest.raises(SafetyBoundaryViolationError):
            SimulationContext.create(run_id=RUN_ID_FIXTURE, simulator_backend="mock", seed=42, execution_mode=bad_mode)

    # 2. Forged SimulationContext with fake token MUST fail closed
    with pytest.raises(SafetyBoundaryViolationError):
        SimulationContext(
            run_id=RUN_ID_FIXTURE,
            simulator_backend="forged",
            seed=1,
            execution_mode=ExecutionMode.SIMULATION,
            _capability_token="0" * 64,
        )

    # 3. Valid SimulationContext succeeds, rejects wrong run_id, and fails after revoke()
    ctx = SimulationContext.create(
        run_id=RUN_ID_FIXTURE, simulator_backend="m05_mock", seed=42, execution_mode=ExecutionMode.SIMULATION
    )
    assert ctx.certified_safety_mechanism is False
    assert SimulationOnlyGate.require_simulation(ctx, expected_run_id=RUN_ID_FIXTURE) is ctx
    with pytest.raises(SafetyBoundaryViolationError):
        SimulationOnlyGate.require_simulation(ctx, expected_run_id="different-run-id")
    ctx.revoke()
    with pytest.raises(SafetyBoundaryViolationError):
        SimulationOnlyGate.require_simulation(ctx)

    # 4. Fail-closed decision carries no actuator commands
    fc = SimulationOnlyGate.fail_closed_decision()
    assert fc.simulation_only is True and fc.no_actuator_commands is True
    assert fc.action_label == SafetyActionLabel.UNRESOLVED_STOP_LABEL

    # 5. Physical CAN / actuator interface names strictly prohibited
    for bad_iface in ("can_bus", "vehicle_actuator", "drive_by_wire_bridge", "socketcan"):
        with pytest.raises(SafetyBoundaryViolationError):
            assert_interface_allowed(bad_iface)


def test_advisory_only_vlm_guard_blocks_mutation_attempts() -> None:
    key = MessageKey(RUN_ID_FIXTURE, 0, "risk", MessageType.RISK_ESTIMATE, 1)
    snap = ResearchSnapshot(
        RUN_ID_FIXTURE,
        0,
        1_000_000,
        None,
        (key,),
        (HealthReport("risk", HealthState.OK, (), 0),),
        (("vlm_rule", True),),
    )
    redacted = AdvisoryOnlyVlmGuard.redact_snapshot_for_advisory(snap)
    assert redacted["advisory_read_only"] is True
    assert redacted["control_authority"] == "NONE"

    exp = Explanation((key,), "Pedestrian observed in crosswalk.", ClaimStatus.SUPPORTED, "rule-v1", False)
    assert AdvisoryOnlyVlmGuard.validate_advisory_payload(exp, {"notes": "ok"}) is exp

    # Prohibited control/mutation keys MUST raise SafetyBoundaryViolationError
    for bad_meta in ({"brake": 4.0}, {"steering": -0.2}, {"override_risk": 0.0}, {"trigger_aeb": True}):
        with pytest.raises(SafetyBoundaryViolationError):
            AdvisoryOnlyVlmGuard.validate_advisory_payload(exp, bad_meta)
