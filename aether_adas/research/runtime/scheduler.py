"""
AETHER ADAS 2.0 — F00 Bounded Queues & Deterministic Replay Scheduler.

Enforces:
- Explicit bounded queues with overflow counters (NEVER silently drop IMU/sensor packets).
- Deterministic event ordering by (t_capture_ns, source_id, seq).
- Monotonic deadline & CancellationToken enforcement.
- Fail-closed exception handling converting module errors into INVALID Envelopes + structured logs.
"""

from __future__ import annotations

import threading
from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import Deque, Generic, List, Optional, Sequence, Tuple, TypeVar

from ..core.contracts import Envelope
from ..core.safety import SimulationContext
from ..core.time_sync import MonotonicClock, UINT32_MAX, delta_ns, validate_timestamp_ns
from ..core.types import (
    ClockDomain,
    EnvelopeStatus,
    EvaluationTier,
    MessageType,
    MetricValidationStatus,
    Provenance,
    ReasonCode,
    ScaleStatus,
    TimeQuality,
    validate_non_bool_int,
    validate_nonempty_str,
)
from .protocol import (
    CancellationToken,
    ExecutionTimeoutError,
    InputBatch,
    Module,
    OperationCancelledError,
    RuntimeContext,
    TimeoutPolicy,
)

T = TypeVar("T")


class OverflowPolicy(str, Enum):
    REJECT_NEW = "reject_new"
    DROP_OLDEST = "drop_oldest"


@dataclass(frozen=True)
class QueuePushResult(Generic[T]):
    accepted: bool
    evicted: Optional[T]
    reason: ReasonCode
    size_after: int


class BoundedQueue(Generic[T]):
    """
    Thread-safe bounded queue with explicit overflow telemetry.

    For critical sensor streams (e.g., IMU), use `OverflowPolicy.REJECT_NEW` so
    overflow explicitly invalidates integration rather than silently dropping samples.
    """

    def __init__(self, capacity: int, *, policy: OverflowPolicy = OverflowPolicy.REJECT_NEW) -> None:
        self._capacity = validate_non_bool_int(capacity, "capacity", min_value=1)
        if not isinstance(policy, OverflowPolicy):
            raise TypeError("policy must be OverflowPolicy")
        self._policy = policy
        self._items: Deque[T] = deque()
        self._lock = threading.Lock()
        self._rejected_count = 0
        self._evicted_count = 0
        self._high_watermark = 0

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def policy(self) -> OverflowPolicy:
        return self._policy

    @property
    def rejected_count(self) -> int:
        with self._lock:
            return self._rejected_count

    @property
    def evicted_count(self) -> int:
        with self._lock:
            return self._evicted_count

    @property
    def high_watermark(self) -> int:
        with self._lock:
            return self._high_watermark

    def __len__(self) -> int:
        with self._lock:
            return len(self._items)

    def push(self, item: T) -> QueuePushResult[T]:
        with self._lock:
            if len(self._items) >= self._capacity:
                if self._policy == OverflowPolicy.REJECT_NEW:
                    self._rejected_count += 1
                    return QueuePushResult(
                        accepted=False,
                        evicted=None,
                        reason=ReasonCode.QUEUE_OVERFLOW,
                        size_after=len(self._items),
                    )
                evicted = self._items.popleft()
                self._evicted_count += 1
                self._items.append(item)
                self._high_watermark = max(self._high_watermark, len(self._items))
                return QueuePushResult(
                    accepted=True,
                    evicted=evicted,
                    reason=ReasonCode.QUEUE_OVERFLOW,
                    size_after=len(self._items),
                )
            self._items.append(item)
            self._high_watermark = max(self._high_watermark, len(self._items))
            return QueuePushResult(
                accepted=True,
                evicted=None,
                reason=ReasonCode.NONE,
                size_after=len(self._items),
            )

    def pop(self) -> Optional[T]:
        with self._lock:
            if not self._items:
                return None
            return self._items.popleft()

    def clear(self) -> int:
        with self._lock:
            n = len(self._items)
            self._items.clear()
            return n


class DeterministicReplayScheduler:
    """
    Single-writer deterministic replay orchestrator for F00-compliant Modules.

    Executes modules in fixed registration order over deterministically sorted Envelopes,
    enforces deadlines and cancellation tokens, isolates module exceptions into fail-closed
    INVALID Envelopes, and coordinates epoch resets & clean shutdown.
    """

    def __init__(
        self,
        run_id: str,
        context: RuntimeContext,
        *,
        timeout_policy: TimeoutPolicy = TimeoutPolicy(),
        initial_epoch: int = 0,
    ) -> None:
        self._run_id = validate_nonempty_str(run_id, "run_id")
        self._context = context
        self._timeout_policy = timeout_policy
        self._epoch = validate_non_bool_int(initial_epoch, "initial_epoch", min_value=0, max_value=UINT32_MAX)
        self._modules: List[Module] = []
        self._started = False
        self._error_seq = 0

    @property
    def epoch(self) -> int:
        return self._epoch

    def add_module(self, module: Module) -> None:
        if self._started:
            raise RuntimeError("Cannot add modules after scheduler has started")
        if any(m.module_id == module.module_id for m in self._modules):
            raise ValueError(f"Duplicate module_id={module.module_id!r}")
        self._modules.append(module)

    def start_all(self) -> None:
        if self._started:
            return
        for mod in self._modules:
            mod.start()
        self._started = True
        self._context.logger.log(
            level="INFO",
            component="f00_scheduler",
            event="started",
            t_mono_ns=self._context.clock.now_ns(),
            fields={"module_ids": [m.module_id for m in self._modules], "epoch": self._epoch},
        )

    def reset_all(self, new_epoch: int, reason: str) -> None:
        ep = validate_non_bool_int(new_epoch, "new_epoch", min_value=0, max_value=UINT32_MAX)
        if ep <= self._epoch:
            raise ValueError(f"new_epoch ({ep}) must be strictly > current epoch ({self._epoch})")
        validate_nonempty_str(reason, "reason")
        self._epoch = ep
        for mod in self._modules:
            mod.reset(ep, reason)
        self._context.logger.log(
            level="INFO",
            component="f00_scheduler",
            event="epoch_reset",
            t_mono_ns=self._context.clock.now_ns(),
            reason=ReasonCode.RESET,
            fields={"epoch": ep, "reason": reason},
        )

    def step(
        self,
        reference_time_ns: int,
        inputs: Sequence[Envelope],
        *,
        cancellation_token: Optional[CancellationToken] = None,
        simulation_context: Optional[SimulationContext] = None,
    ) -> Tuple[Envelope, ...]:
        if not self._started:
            raise RuntimeError("Scheduler must be started via start_all() before step()")
        ref_ns = validate_timestamp_ns(reference_time_ns, "reference_time_ns")

        # Deterministic canonical ordering: (t_capture_ns, source_id, seq)
        ordered = tuple(sorted(inputs, key=lambda e: (e.t_capture_ns, e.source_id, e.seq)))
        outputs: List[Envelope] = []

        for mod in self._modules:
            t_start = self._context.clock.now_ns()
            deadline = t_start + self._timeout_policy.step_timeout_ns

            if cancellation_token is not None and cancellation_token.is_cancelled:
                outputs.append(
                    self._fail_closed_envelope(
                        mod.module_id,
                        ref_ns,
                        t_start,
                        ReasonCode.CANCELLED,
                        f"Cancelled before {mod.module_id}: {cancellation_token.reason}",
                    )
                )
                break

            batch = InputBatch(
                run_id=self._run_id,
                epoch=self._epoch,
                reference_time_ns=ref_ns,
                envelopes=ordered + tuple(outputs),
                deadline_mono_ns=deadline,
                cancellation_token=cancellation_token,
                simulation_context=simulation_context,
            )

            try:
                emitted = list(mod.process(batch))
                t_end = self._context.clock.now_ns()
                elapsed_ns = delta_ns(t_end, t_start)
                if elapsed_ns > self._timeout_policy.step_timeout_ns and self._timeout_policy.fail_closed_on_timeout:
                    raise ExecutionTimeoutError(
                        f"Module {mod.module_id} exceeded step_timeout_ns="
                        f"{self._timeout_policy.step_timeout_ns} (elapsed={elapsed_ns})"
                    )
                outputs.extend(emitted)
            except OperationCancelledError as exc:
                outputs.append(
                    self._fail_closed_envelope(mod.module_id, ref_ns, t_start, ReasonCode.CANCELLED, str(exc))
                )
                break
            except ExecutionTimeoutError as exc:
                outputs.append(
                    self._fail_closed_envelope(mod.module_id, ref_ns, t_start, ReasonCode.DEADLINE, str(exc))
                )
            except Exception as exc:
                outputs.append(
                    self._fail_closed_envelope(
                        mod.module_id, ref_ns, t_start, ReasonCode.BACKEND_ERROR, f"{type(exc).__name__}: {exc}"
                    )
                )

        return tuple(outputs)

    def close_all(self) -> None:
        errors: List[str] = []
        for mod in reversed(self._modules):
            try:
                mod.close()
            except Exception as exc:
                errors.append(f"{mod.module_id}: {type(exc).__name__}: {exc}")
        self._started = False
        self._context.logger.log(
            level="WARN" if errors else "INFO",
            component="f00_scheduler",
            event="closed",
            t_mono_ns=self._context.clock.now_ns(),
            reason=ReasonCode.BACKEND_ERROR if errors else ReasonCode.NONE,
            fields={"close_errors": errors},
        )

    def _fail_closed_envelope(
        self,
        module_id: str,
        ref_ns: int,
        t_start_mono_ns: int,
        reason: ReasonCode,
        detail: str,
    ) -> Envelope:
        self._error_seq += 1
        t_pub = self._context.clock.now_ns()
        self._context.logger.log(
            level="ERROR",
            component="f00_scheduler",
            event="module_fail_closed",
            t_mono_ns=t_pub,
            reason=reason,
            fields={"module_id": module_id, "detail": detail},
        )
        return Envelope(
            message_type=MessageType.HEALTH_REPORT,
            run_id=self._run_id,
            epoch=self._epoch,
            source_id=module_id,
            seq=self._error_seq,
            t_capture_ns=ref_ns,
            t_measurement_ns=ref_ns,
            t_ingest_mono_ns=t_start_mono_ns,
            t_publish_mono_ns=t_pub,
            clock_id="f00_scheduler",
            clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
            time_quality=TimeQuality.SIM if self._context.execution_mode.value == "simulation" else TimeQuality.ESTIMATED,
            frame_id="none",
            calibration_id=None,
            status=EnvelopeStatus.UNAVAILABLE if reason in (ReasonCode.DEADLINE, ReasonCode.CANCELLED) else EnvelopeStatus.INVALID,
            reason_codes=(reason,),
            scale_status=ScaleStatus.NOT_APPLICABLE,
            metric_validation_status=MetricValidationStatus.INVALID_OBSERVATION,
            provenance=Provenance(
                producer=module_id,
                backend="f00_scheduler_fail_closed",
                algorithm_version="0.1.0",
                code_revision="local-f00",
                config_hash="f00-fail-closed",
                synthetic=False,
                evaluation_tier=EvaluationTier.EXPERIMENTAL,
            ),
            payload=None,
        )
