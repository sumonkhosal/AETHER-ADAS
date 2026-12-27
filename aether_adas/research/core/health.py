"""
AETHER ADAS 2.0 — F00 Canonical System Health State Machine & Failure Latching.

Canonical 6-state lifecycle (MASTER_ARCHITECTURE.md §4 & ADR-R002):
    INIT -> OK -> DEGRADED -> LOST -> RECOVERING -> OK | FAILED

Critical safety/reliability invariants (resolving M10 core.py:69 & M10/M12 conflicts):
1. Missing evidence at startup stays INIT (never silently OK).
2. Invalid numerical evidence (None, NaN, Inf, bool) is recorded with INVALID_EVIDENCE / NUMERIC.
3. NON-DEMOTING FAILURE LATCHING: Once a rule or monitor reaches FAILED, missing evidence,
   invalid inputs, or stale ticks MUST NEVER silently clear or demote FAILED.
4. Recovery from FAILED or LOST requires explicit recovery verification (`begin_recovery()`
   + verified recovery dwell + `confirm_recovery()`) OR an explicit epoch reset (`reset()`).
5. Diagnostic callbacks/logging execute strictly OUTSIDE the internal RLock to prevent stalls.
"""

from __future__ import annotations

import math
import threading
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from .contracts import HealthReport
from .time_sync import UINT32_MAX, delta_ns, validate_timestamp_ns
from .types import (
    HealthState,
    MessageKey,
    ReasonCode,
    validate_finite_float,
    validate_non_bool_int,
    validate_nonempty_str,
)

_STATE_PRECEDENCE: Dict[HealthState, int] = {
    HealthState.OK: 0,
    HealthState.INIT: 1,
    HealthState.DEGRADED: 2,
    HealthState.RECOVERING: 3,
    HealthState.LOST: 4,
    HealthState.FAILED: 5,
}


@dataclass(frozen=True)
class HealthRule:
    """Configurable hysteresis & TTL rule for a single diagnostic check."""

    check_id: str
    enter_threshold: float
    exit_threshold: float
    severity: HealthState
    bad_samples: int = 1
    good_samples: int = 3
    ttl_ns: int = 500_000_000  # 500 ms default
    required: bool = True
    stale_severity: HealthState = HealthState.DEGRADED
    latch_on_failed: bool = True
    reason_code: ReasonCode = ReasonCode.INVALID_EVIDENCE

    def __post_init__(self) -> None:
        validate_nonempty_str(self.check_id, "check_id")
        enter = validate_finite_float(self.enter_threshold, "enter_threshold")
        exit_v = validate_finite_float(self.exit_threshold, "exit_threshold")
        if exit_v >= enter:
            raise ValueError(f"exit_threshold ({exit_v}) must be strictly < enter_threshold ({enter})")
        if self.severity not in (HealthState.DEGRADED, HealthState.LOST, HealthState.FAILED):
            raise ValueError(f"severity must be DEGRADED, LOST, or FAILED, got {self.severity.value}")
        if self.stale_severity not in (HealthState.DEGRADED, HealthState.LOST, HealthState.FAILED):
            raise ValueError(f"stale_severity must be DEGRADED, LOST, or FAILED, got {self.stale_severity.value}")
        validate_non_bool_int(self.bad_samples, "bad_samples", min_value=1)
        validate_non_bool_int(self.good_samples, "good_samples", min_value=1)
        validate_timestamp_ns(self.ttl_ns, "ttl_ns", allow_negative=False)
        if self.ttl_ns <= 0:
            raise ValueError("ttl_ns must be strictly positive")
        if type(self.required) is not bool or type(self.latch_on_failed) is not bool:
            raise TypeError("required and latch_on_failed must be exact bool")
        if not isinstance(self.reason_code, ReasonCode):
            raise TypeError("reason_code must be ReasonCode")


@dataclass(frozen=True)
class HealthTransitionEvent:
    module_id: str
    epoch: int
    t_mono_ns: int
    check_id: str
    from_state: HealthState
    to_state: HealthState
    reason: ReasonCode
    detail: str


@dataclass
class _CheckSlot:
    state: HealthState = HealthState.INIT
    reason: ReasonCode = ReasonCode.NO_EVIDENCE
    last_value: Optional[float] = None
    last_update_ns: Optional[int] = None
    bad_streak: int = 0
    good_streak: int = 0
    latched_failed: bool = False


class HealthMonitor:
    """
    Thread-safe canonical F00 health monitor with hysteresis, staleness expiry,
    non-demoting FAILED latching, verified recovery workflow, and explicit epoch reset.
    """

    def __init__(
        self,
        module_id: str,
        rules: Sequence[HealthRule],
        *,
        initial_epoch: int = 0,
        recovery_good_samples: int = 3,
        on_transition: Optional[Callable[[HealthTransitionEvent], None]] = None,
    ) -> None:
        validate_nonempty_str(module_id, "module_id")
        if not rules:
            raise ValueError("HealthMonitor requires at least one HealthRule")
        self._module_id = module_id
        self._rules: Dict[str, HealthRule] = {}
        for r in rules:
            if r.check_id in self._rules:
                raise ValueError(f"Duplicate HealthRule check_id={r.check_id!r}")
            self._rules[r.check_id] = r
        self._epoch = validate_non_bool_int(initial_epoch, "initial_epoch", min_value=0, max_value=UINT32_MAX)
        self._recovery_required_samples = validate_non_bool_int(
            recovery_good_samples, "recovery_good_samples", min_value=1
        )
        self._on_transition = on_transition
        self._lock = threading.RLock()

        self._slots: Dict[str, _CheckSlot] = {cid: _CheckSlot() for cid in self._rules}
        self._last_tick_ns: Optional[int] = None
        self._aggregate_state: HealthState = HealthState.INIT
        self._failure_latched: bool = False
        self._in_recovery: bool = False
        self._recovery_attempts: int = 0
        self._recovery_streak: int = 0
        self._last_good_key: Optional[MessageKey] = None
        self._invalid_evidence_count: int = 0
        self._stale_count: int = 0
        self._reset_count: int = 0
        self._transitions: List[HealthTransitionEvent] = []

    @property
    def module_id(self) -> str:
        return self._module_id

    @property
    def epoch(self) -> int:
        with self._lock:
            return self._epoch

    @property
    def transition_history(self) -> Tuple[HealthTransitionEvent, ...]:
        with self._lock:
            return tuple(self._transitions)

    def _emit_outside_lock(self, events: Sequence[HealthTransitionEvent]) -> None:
        if self._on_transition is None:
            return
        for ev in events:
            self._on_transition(ev)

    def _validate_monotonic_ns(self, t_mono_ns: int) -> int:
        t = validate_timestamp_ns(t_mono_ns, "t_mono_ns", allow_negative=False)
        if self._last_tick_ns is not None and t < self._last_tick_ns:
            raise ValueError(
                f"Non-monotonic health timestamp: {t} < {self._last_tick_ns}"
            )
        self._last_tick_ns = t
        return t

    def observe(
        self,
        observations: Mapping[str, Any],
        t_mono_ns: int,
        *,
        good_key: Optional[MessageKey] = None,
    ) -> HealthReport:
        """
        Ingest scalar higher-is-worse check scores at monotonic timestamp `t_mono_ns`.
        Unknown check_ids raise KeyError. Invalid values (None, NaN, Inf, bool) are explicitly
        handled and NEVER silently clear an existing FAILED state.
        """
        pending_events: List[HealthTransitionEvent] = []
        with self._lock:
            now = self._validate_monotonic_ns(t_mono_ns)
            for check_id in observations:
                if check_id not in self._rules:
                    raise KeyError(f"Unknown health check_id={check_id!r}")

            self._expire_stale_locked(now, pending_events)

            for check_id, raw_val in observations.items():
                rule = self._rules[check_id]
                slot = self._slots[check_id]
                old_state = slot.state

                # Validate numeric evidence strictly (reject bool, None, NaN, Inf)
                valid_num = (
                    raw_val is not None
                    and not isinstance(raw_val, (bool, np.bool_))
                    and isinstance(raw_val, (int, float, np.integer, np.floating))
                    and math.isfinite(float(raw_val))
                )
                if not valid_num:
                    self._invalid_evidence_count += 1
                    slot.good_streak = 0
                    slot.last_value = None
                    slot.last_update_ns = now
                    # CRITICAL INVARIANT: Never demote an active FAILED state on missing/invalid evidence!
                    if slot.latched_failed or slot.state == HealthState.FAILED:
                        slot.state = HealthState.FAILED
                        slot.latched_failed = True
                        slot.reason = ReasonCode.FAILURE_LATCHED
                    else:
                        slot.state = rule.stale_severity if rule.required else HealthState.DEGRADED
                        slot.reason = ReasonCode.INVALID_EVIDENCE if raw_val is not None else ReasonCode.NO_EVIDENCE
                    if slot.state != old_state:
                        pending_events.append(
                            HealthTransitionEvent(
                                self._module_id,
                                self._epoch,
                                now,
                                check_id,
                                old_state,
                                slot.state,
                                slot.reason,
                                f"Invalid or missing evidence ({raw_val!r})",
                            )
                        )
                    continue

                val = float(raw_val)
                slot.last_value = val
                slot.last_update_ns = now

                if val >= rule.enter_threshold:
                    slot.bad_streak += 1
                    slot.good_streak = 0
                    if slot.bad_streak >= rule.bad_samples:
                        # Never demote FAILED to a lower severity
                        if _STATE_PRECEDENCE[rule.severity] >= _STATE_PRECEDENCE[slot.state] or slot.state == HealthState.INIT:
                            slot.state = rule.severity
                            slot.reason = rule.reason_code
                        if slot.state == HealthState.FAILED and rule.latch_on_failed:
                            slot.latched_failed = True
                            self._failure_latched = True
                elif val <= rule.exit_threshold:
                    slot.good_streak += 1
                    slot.bad_streak = 0
                    # Latched FAILED cannot auto-recover on normal observe(); requires explicit recovery or reset
                    if slot.latched_failed:
                        slot.state = HealthState.FAILED
                        slot.reason = ReasonCode.FAILURE_LATCHED
                    elif slot.state == HealthState.INIT:
                        if slot.good_streak >= 1:
                            slot.state = HealthState.OK
                            slot.reason = ReasonCode.NONE
                    elif slot.good_streak >= rule.good_samples:
                        slot.state = HealthState.OK
                        slot.reason = ReasonCode.NONE
                else:
                    # Hysteresis deadband: reset streaks, retain current state
                    slot.bad_streak = 0
                    slot.good_streak = 0

                if slot.state != old_state:
                    pending_events.append(
                        HealthTransitionEvent(
                            self._module_id,
                            self._epoch,
                            now,
                            check_id,
                            old_state,
                            slot.state,
                            slot.reason,
                            f"value={val}",
                        )
                    )

            report = self._recompute_aggregate_locked(now, pending_events, good_key=good_key)
            self._transitions.extend(pending_events)

        self._emit_outside_lock(pending_events)
        return report

    def tick(self, t_mono_ns: int) -> HealthReport:
        """Advance monitor clock to detect stale/expired observations without new inputs."""
        pending_events: List[HealthTransitionEvent] = []
        with self._lock:
            now = self._validate_monotonic_ns(t_mono_ns)
            self._expire_stale_locked(now, pending_events)
            report = self._recompute_aggregate_locked(now, pending_events)
            self._transitions.extend(pending_events)
        self._emit_outside_lock(pending_events)
        return report

    def begin_recovery(self, t_mono_ns: int, reason: str = "recovery_initiated") -> HealthReport:
        """Explicitly transition a LOST or latched-FAILED monitor into RECOVERING state."""
        validate_nonempty_str(reason, "reason")
        pending_events: List[HealthTransitionEvent] = []
        with self._lock:
            now = self._validate_monotonic_ns(t_mono_ns)
            if self._aggregate_state not in (HealthState.LOST, HealthState.FAILED, HealthState.DEGRADED):
                return self._build_report_locked(now)
            old_agg = self._aggregate_state
            self._in_recovery = True
            self._recovery_attempts += 1
            self._recovery_streak = 0
            self._aggregate_state = HealthState.RECOVERING
            pending_events.append(
                HealthTransitionEvent(
                    self._module_id,
                    self._epoch,
                    now,
                    "__aggregate__",
                    old_agg,
                    HealthState.RECOVERING,
                    ReasonCode.RECOVERY_UNVERIFIED,
                    reason,
                )
            )
            self._transitions.extend(pending_events)
            report = self._build_report_locked(now)
        self._emit_outside_lock(pending_events)
        return report

    def verify_recovery_step(
        self,
        observations: Mapping[str, Any],
        t_mono_ns: int,
        *,
        external_verification_passed: bool,
    ) -> HealthReport:
        """
        Evaluate a recovery verification sample while in RECOVERING state.
        Clears latched FAILED -> OK only after `recovery_good_samples` consecutive
        clean samples AND `external_verification_passed is True`. Any fault returns immediately to FAILED.
        """
        if type(external_verification_passed) is not bool:
            raise TypeError("external_verification_passed must be exact bool")
        pending_events: List[HealthTransitionEvent] = []
        with self._lock:
            now = self._validate_monotonic_ns(t_mono_ns)
            if not self._in_recovery:
                raise RuntimeError("verify_recovery_step called when monitor is not in RECOVERING state")

            all_clean = external_verification_passed
            for check_id, rule in self._rules.items():
                if check_id not in observations:
                    if rule.required:
                        all_clean = False
                    continue
                raw = observations[check_id]
                valid_num = (
                    raw is not None
                    and not isinstance(raw, (bool, np.bool_))
                    and isinstance(raw, (int, float, np.integer, np.floating))
                    and math.isfinite(float(raw))
                )
                if not valid_num or float(raw) > rule.exit_threshold:
                    all_clean = False
                    break

            if not all_clean:
                old_agg = self._aggregate_state
                self._in_recovery = False
                self._recovery_streak = 0
                self._failure_latched = True
                self._aggregate_state = HealthState.FAILED
                pending_events.append(
                    HealthTransitionEvent(
                        self._module_id,
                        self._epoch,
                        now,
                        "__aggregate__",
                        old_agg,
                        HealthState.FAILED,
                        ReasonCode.RECOVERY_UNVERIFIED,
                        "Recovery step failed verification; re-latched FAILED",
                    )
                )
                self._transitions.extend(pending_events)
                report = self._build_report_locked(now)
            else:
                self._recovery_streak += 1
                for check_id, raw in observations.items():
                    slot = self._slots[check_id]
                    slot.last_value = float(raw)
                    slot.last_update_ns = now
                if self._recovery_streak >= self._recovery_required_samples:
                    old_agg = self._aggregate_state
                    self._in_recovery = False
                    self._failure_latched = False
                    for slot in self._slots.values():
                        slot.latched_failed = False
                        slot.bad_streak = 0
                        slot.good_streak = self._recovery_required_samples
                        slot.state = HealthState.OK
                        slot.reason = ReasonCode.NONE
                    self._aggregate_state = HealthState.OK
                    pending_events.append(
                        HealthTransitionEvent(
                            self._module_id,
                            self._epoch,
                            now,
                            "__aggregate__",
                            old_agg,
                            HealthState.OK,
                            ReasonCode.NONE,
                            f"Recovery verified over {self._recovery_streak} consecutive steps",
                        )
                    )
                    self._transitions.extend(pending_events)
                report = self._build_report_locked(now)

        self._emit_outside_lock(pending_events)
        return report

    def reset(self, new_epoch: int, reason: str, t_mono_ns: int) -> HealthReport:
        """Explicit epoch reset returning monitor cleanly to INIT and clearing latches."""
        validate_nonempty_str(reason, "reason")
        pending_events: List[HealthTransitionEvent] = []
        with self._lock:
            ep = validate_non_bool_int(new_epoch, "new_epoch", min_value=0, max_value=UINT32_MAX)
            if ep <= self._epoch:
                raise ValueError(f"reset new_epoch ({ep}) must be strictly > current epoch ({self._epoch})")
            now = self._validate_monotonic_ns(t_mono_ns)
            old_agg = self._aggregate_state
            self._epoch = ep
            self._reset_count += 1
            self._failure_latched = False
            self._in_recovery = False
            self._recovery_streak = 0
            for cid in self._slots:
                self._slots[cid] = _CheckSlot()
            self._aggregate_state = HealthState.INIT
            pending_events.append(
                HealthTransitionEvent(
                    self._module_id,
                    self._epoch,
                    now,
                    "__aggregate__",
                    old_agg,
                    HealthState.INIT,
                    ReasonCode.RESET,
                    reason,
                )
            )
            self._transitions.extend(pending_events)
            report = self._build_report_locked(now)
        self._emit_outside_lock(pending_events)
        return report

    def _expire_stale_locked(self, now_ns: int, pending: List[HealthTransitionEvent]) -> None:
        for cid, rule in self._rules.items():
            slot = self._slots[cid]
            if slot.last_update_ns is None:
                continue
            age = delta_ns(now_ns, slot.last_update_ns)
            if age > rule.ttl_ns:
                old_state = slot.state
                self._stale_count += 1
                slot.good_streak = 0
                slot.bad_streak = 0
                # CRITICAL: Never demote latched FAILED on staleness
                if slot.latched_failed or slot.state == HealthState.FAILED:
                    slot.state = HealthState.FAILED
                    slot.latched_failed = True
                    slot.reason = ReasonCode.FAILURE_LATCHED
                else:
                    slot.state = rule.stale_severity
                    slot.reason = ReasonCode.STALE_INPUT
                    if slot.state == HealthState.FAILED and rule.latch_on_failed:
                        slot.latched_failed = True
                        self._failure_latched = True
                if slot.state != old_state:
                    pending.append(
                        HealthTransitionEvent(
                            self._module_id,
                            self._epoch,
                            now_ns,
                            cid,
                            old_state,
                            slot.state,
                            slot.reason,
                            f"Stale observation age_ns={age} > ttl_ns={rule.ttl_ns}",
                        )
                    )

    def _recompute_aggregate_locked(
        self,
        now_ns: int,
        pending: List[HealthTransitionEvent],
        *,
        good_key: Optional[MessageKey] = None,
    ) -> HealthReport:
        old_agg = self._aggregate_state
        if self._in_recovery:
            return self._build_report_locked(now_ns)

        worst = HealthState.OK
        any_required_seen = False
        for cid, rule in self._rules.items():
            slot = self._slots[cid]
            if rule.required:
                if slot.last_update_ns is not None:
                    any_required_seen = True
                if _STATE_PRECEDENCE[slot.state] > _STATE_PRECEDENCE[worst]:
                    worst = slot.state
            else:
                # Optional checks ignore INIT, escalate DEGRADED/LOST/FAILED
                if slot.state != HealthState.INIT and _STATE_PRECEDENCE[slot.state] > _STATE_PRECEDENCE[worst]:
                    worst = slot.state

        if self._failure_latched:
            worst = HealthState.FAILED
        elif not any_required_seen and worst == HealthState.OK:
            worst = HealthState.INIT

        self._aggregate_state = worst
        if worst == HealthState.OK and good_key is not None:
            self._last_good_key = good_key

        if worst != old_agg:
            pending.append(
                HealthTransitionEvent(
                    self._module_id,
                    self._epoch,
                    now_ns,
                    "__aggregate__",
                    old_agg,
                    worst,
                    ReasonCode.FAILURE_LATCHED if self._failure_latched else ReasonCode.NONE,
                    f"Aggregate transition {old_agg.value} -> {worst.value}",
                )
            )
        return self._build_report_locked(now_ns)

    def _build_report_locked(self, now_ns: int) -> HealthReport:
        reasons: List[ReasonCode] = []
        if self._failure_latched:
            reasons.append(ReasonCode.FAILURE_LATCHED)
        if self._in_recovery:
            reasons.append(ReasonCode.RECOVERY_UNVERIFIED)
        ages: List[int] = []
        for cid, slot in self._slots.items():
            if slot.reason != ReasonCode.NONE and slot.reason not in reasons:
                reasons.append(slot.reason)
            if slot.last_update_ns is not None:
                ages.append(delta_ns(now_ns, slot.last_update_ns))
        max_age = max(ages) if ages else None
        counters = (
            ("invalid_evidence", self._invalid_evidence_count),
            ("stale_expirations", self._stale_count),
            ("resets", self._reset_count),
            ("transitions", len(self._transitions)),
        )
        return HealthReport(
            module_id=self._module_id,
            state=self._aggregate_state,
            reasons=tuple(reasons),
            age_ns=max_age,
            recovery_attempts=self._recovery_attempts,
            failure_latched=self._failure_latched,
            last_good_key=self._last_good_key,
            counters=counters,
        )

    def report(self) -> HealthReport:
        with self._lock:
            now = self._last_tick_ns if self._last_tick_ns is not None else 0
            return self._build_report_locked(now)
