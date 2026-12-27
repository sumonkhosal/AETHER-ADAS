"""
AETHER ADAS 2.0 — F00 Time, Clock Normalization, Epoch Management, and Synchronization.

Normative rules:
- All timestamps are signed 64-bit integer nanoseconds (int64).
- Boolean values (bool / np.bool_), floating-point values, and out-of-range integers are rejected.
- Absolute nanosecond timestamps are NEVER converted through float64 seconds (avoids >2^53 precision loss).
- On JSON boundaries, int64 timestamps serialize as exact base-10 decimal strings.
- Out-of-order, stale, and clock-skewed observations are explicitly classified and logged, never silently dropped.
"""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable, Deque, Dict, Generic, List, Mapping, Optional, Sequence, Tuple, TypeVar

import numpy as np

from .types import (
    ClockDomain,
    ReasonCode,
    TimeQuality,
    validate_finite_float,
    validate_non_bool_int,
    validate_nonempty_str,
)

INT64_MIN: int = -(1 << 63)
INT64_MAX: int = (1 << 63) - 1
UINT32_MAX: int = (1 << 32) - 1
UINT64_MAX: int = (1 << 64) - 1
NS_PER_SECOND: int = 1_000_000_000
NS_PER_MS: int = 1_000_000

DEFAULT_CAMERA_SYNC_TOLERANCE_NS: int = 10 * NS_PER_MS
DEFAULT_LIDAR_RADAR_SYNC_TOLERANCE_NS: int = 30 * NS_PER_MS
DEFAULT_MAX_AGE_NS: int = 250 * NS_PER_MS


def validate_timestamp_ns(
    value: Any,
    name: str = "timestamp_ns",
    *,
    allow_negative: bool = True,
) -> int:
    """Validate a signed int64 nanosecond timestamp, rejecting bool, float, and int64 overflow."""
    if isinstance(value, (bool, np.bool_)):
        raise TypeError(f"{name} must be signed int64 nanoseconds, not bool ({value!r})")
    if isinstance(value, (float, np.floating)):
        raise TypeError(
            f"{name} must be signed int64 nanoseconds, not float ({value!r}); "
            "do not pass floating-point seconds as canonical timestamps"
        )
    if not isinstance(value, (int, np.integer)):
        raise TypeError(f"{name} must be signed int64 nanoseconds, got {type(value).__name__}")
    ts = int(value)
    lo = INT64_MIN if allow_negative else 0
    if ts < lo or ts > INT64_MAX:
        raise OverflowError(f"{name}={ts} is outside signed int64 range [{lo}, {INT64_MAX}]")
    return ts


def timestamp_ns_to_json_str(ts_ns: int) -> str:
    """Serialize signed int64 nanoseconds as an exact base-10 decimal string."""
    valid = validate_timestamp_ns(ts_ns, "timestamp_ns")
    return str(valid)


def json_str_to_timestamp_ns(raw: Any, name: str = "timestamp_ns") -> int:
    """Parse exact decimal string (no floats/booleans/whitespace junk) into signed int64 ns."""
    if not isinstance(raw, str):
        raise TypeError(f"{name} JSON representation must be a decimal string, got {type(raw).__name__}")
    stripped = raw.strip()
    if stripped != raw or not stripped:
        raise ValueError(f"{name} decimal string must not be empty or padded: {raw!r}")
    digits = stripped[1:] if stripped[0] == "-" else stripped
    if not digits.isdigit():
        raise ValueError(f"{name} is not a valid base-10 integer string: {raw!r}")
    return validate_timestamp_ns(int(stripped, 10), name)


def delta_ns(t_later_ns: int, t_earlier_ns: int) -> int:
    """Exact integer nanosecond difference (t_later_ns - t_earlier_ns) with int64 check."""
    t2 = validate_timestamp_ns(t_later_ns, "t_later_ns")
    t1 = validate_timestamp_ns(t_earlier_ns, "t_earlier_ns")
    diff = t2 - t1
    if diff < INT64_MIN or diff > INT64_MAX:
        raise OverflowError(f"delta_ns overflow: {t2} - {t1}")
    return diff


def relative_delta_s(t_later_ns: int, t_earlier_ns: int) -> float:
    """
    Convert a RELATIVE nanosecond interval to float64 seconds.

    Absolute timestamps are subtracted in exact integer arithmetic first so large
    epoch timestamps never suffer float64 mantissa truncation.
    """
    return float(delta_ns(t_later_ns, t_earlier_ns)) * 1e-9


@dataclass(frozen=True)
class ClockOffsetModel:
    """
    Affine sensor-to-canonical clock normalization model in integer-safe form:

        t_canonical_ns = canonical_origin_ns + offset_ns + (t_sensor_ns - sensor_origin_ns)
                         + round((t_sensor_ns - sensor_origin_ns) * drift_ppm / 1_000_000)

    Keeping origin differences in exact int64 avoids float64 loss on large Unix/hardware epochs.
    """

    clock_id: str
    source_domain: ClockDomain
    target_domain: ClockDomain = ClockDomain.RUN_LOCAL_CANONICAL
    sensor_origin_ns: int = 0
    canonical_origin_ns: int = 0
    offset_ns: int = 0
    drift_ppm: float = 0.0
    time_quality: TimeQuality = TimeQuality.HARDWARE
    time_sigma_ns: Optional[int] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.clock_id, "clock_id")
        if not isinstance(self.source_domain, ClockDomain):
            raise TypeError("source_domain must be ClockDomain")
        if not isinstance(self.target_domain, ClockDomain):
            raise TypeError("target_domain must be ClockDomain")
        validate_timestamp_ns(self.sensor_origin_ns, "sensor_origin_ns")
        validate_timestamp_ns(self.canonical_origin_ns, "canonical_origin_ns")
        validate_timestamp_ns(self.offset_ns, "offset_ns")
        validate_finite_float(self.drift_ppm, "drift_ppm", min_value=-100_000.0, max_value=100_000.0)
        if not isinstance(self.time_quality, TimeQuality):
            raise TypeError("time_quality must be TimeQuality")
        if self.time_sigma_ns is not None:
            validate_timestamp_ns(self.time_sigma_ns, "time_sigma_ns", allow_negative=False)

    def to_canonical_ns(self, t_sensor_ns: int) -> int:
        ts = validate_timestamp_ns(t_sensor_ns, "t_sensor_ns")
        rel_ns = delta_ns(ts, self.sensor_origin_ns)
        # Integer-safe drift correction on relative delta only
        drift_corr_ns = int(round(rel_ns * (self.drift_ppm * 1e-6))) if self.drift_ppm != 0.0 else 0
        out = self.canonical_origin_ns + self.offset_ns + rel_ns + drift_corr_ns
        return validate_timestamp_ns(out, "t_canonical_ns")

    def to_dict(self) -> dict[str, Any]:
        return {
            "clock_id": self.clock_id,
            "source_domain": self.source_domain.value,
            "target_domain": self.target_domain.value,
            "sensor_origin_ns": timestamp_ns_to_json_str(self.sensor_origin_ns),
            "canonical_origin_ns": timestamp_ns_to_json_str(self.canonical_origin_ns),
            "offset_ns": timestamp_ns_to_json_str(self.offset_ns),
            "drift_ppm": self.drift_ppm,
            "time_quality": self.time_quality.value,
            "time_sigma_ns": (
                timestamp_ns_to_json_str(self.time_sigma_ns)
                if self.time_sigma_ns is not None
                else None
            ),
        }


class MonotonicClock:
    """
    Monotonic runtime clock for latency and deadline accounting.

    Never subtract wall-clock (UTC) time from event time. Supports deterministic
    manual stepping during replay/unit tests via `deterministic=True`.
    """

    def __init__(
        self,
        *,
        deterministic: bool = False,
        start_ns: int = 0,
        source: Optional[Callable[[], int]] = None,
    ) -> None:
        if type(deterministic) is not bool:
            raise TypeError("deterministic must be exact bool")
        self._deterministic = deterministic
        self._now_ns = validate_timestamp_ns(start_ns, "start_ns", allow_negative=False)
        self._source = source or time.monotonic_ns
        self._last_observed_ns = self._now_ns if deterministic else validate_timestamp_ns(
            self._source(), "monotonic_init_ns", allow_negative=False
        )

    @property
    def deterministic(self) -> bool:
        return self._deterministic

    def now_ns(self) -> int:
        if self._deterministic:
            return self._now_ns
        t = validate_timestamp_ns(self._source(), "monotonic_now_ns", allow_negative=False)
        if t < self._last_observed_ns:
            raise RuntimeError(
                f"Monotonic clock regressed from {self._last_observed_ns} to {t}"
            )
        self._last_observed_ns = t
        return t

    def advance_ns(self, dt_ns: int) -> int:
        if not self._deterministic:
            raise RuntimeError("advance_ns is only valid on a deterministic MonotonicClock")
        step = validate_timestamp_ns(dt_ns, "dt_ns", allow_negative=False)
        self._now_ns = validate_timestamp_ns(self._now_ns + step, "now_ns", allow_negative=False)
        return self._now_ns

    def set_ns(self, t_ns: int) -> int:
        if not self._deterministic:
            raise RuntimeError("set_ns is only valid on a deterministic MonotonicClock")
        target = validate_timestamp_ns(t_ns, "t_ns", allow_negative=False)
        if target < self._now_ns:
            raise ValueError(f"Deterministic monotonic clock cannot regress: {target} < {self._now_ns}")
        self._now_ns = target
        return self._now_ns


@dataclass(frozen=True)
class EpochTransition:
    old_epoch: int
    new_epoch: int
    reason: str
    t_mono_ns: int


class EpochManager:
    """Tracks uint32 reset epochs across seeks, loops, source switches, and resets."""

    def __init__(self, initial_epoch: int = 0) -> None:
        self._epoch = validate_non_bool_int(initial_epoch, "initial_epoch", min_value=0, max_value=UINT32_MAX)
        self._history: List[EpochTransition] = []

    @property
    def current(self) -> int:
        return self._epoch

    @property
    def history(self) -> Tuple[EpochTransition, ...]:
        return tuple(self._history)

    def advance(self, reason: str, t_mono_ns: int) -> int:
        validate_nonempty_str(reason, "reason")
        t_m = validate_timestamp_ns(t_mono_ns, "t_mono_ns", allow_negative=False)
        if self._epoch >= UINT32_MAX:
            raise OverflowError("uint32 epoch counter exhausted")
        old = self._epoch
        self._epoch += 1
        self._history.append(EpochTransition(old_epoch=old, new_epoch=self._epoch, reason=reason, t_mono_ns=t_m))
        return self._epoch


T = TypeVar("T")


@dataclass(frozen=True)
class TimedObservation(Generic[T]):
    """Observation wrapper carrying canonical acquisition/processing times and replay key."""

    source_id: str
    epoch: int
    seq: int
    t_capture_ns: int
    t_measurement_ns: int
    t_ingest_mono_ns: Optional[int]
    clock_domain: ClockDomain
    time_quality: TimeQuality
    payload: T

    def __post_init__(self) -> None:
        validate_nonempty_str(self.source_id, "source_id")
        validate_non_bool_int(self.epoch, "epoch", min_value=0, max_value=UINT32_MAX)
        validate_non_bool_int(self.seq, "seq", min_value=0, max_value=UINT64_MAX)
        tc = validate_timestamp_ns(self.t_capture_ns, "t_capture_ns")
        tm = validate_timestamp_ns(self.t_measurement_ns, "t_measurement_ns")
        if tm > tc:
            raise ValueError(
                f"Causal violation: t_measurement_ns ({tm}) > t_capture_ns ({tc})"
            )
        if self.t_ingest_mono_ns is not None:
            validate_timestamp_ns(self.t_ingest_mono_ns, "t_ingest_mono_ns", allow_negative=False)
        if not isinstance(self.clock_domain, ClockDomain):
            raise TypeError("clock_domain must be ClockDomain")
        if not isinstance(self.time_quality, TimeQuality):
            raise TypeError("time_quality must be TimeQuality")

    @property
    def replay_sort_key(self) -> Tuple[int, str, int]:
        return (self.t_capture_ns, self.source_id, self.seq)

    def age_ns(self, reference_time_ns: int) -> int:
        return delta_ns(reference_time_ns, self.t_measurement_ns)


@dataclass(frozen=True)
class IngestOutcome:
    accepted: bool
    reason: ReasonCode
    detail: str


@dataclass(frozen=True)
class SyncResult(Generic[T]):
    reference_time_ns: int
    epoch: int
    aligned: Dict[str, TimedObservation[T]]
    missing_sources: Tuple[str, ...]
    stale_sources: Tuple[str, ...]
    skew_ns: int
    ok: bool
    reasons: Tuple[ReasonCode, ...]


class StreamSynchronizer(Generic[T]):
    """
    Deterministic, causal multi-sensor synchronizer and replay orderer.

    - Rejects out-of-order or duplicate timestamps per source explicitly (recording counts).
    - Enforces configurable per-source synchronization skew and maximum freshness age.
    - Clears all buffers on epoch change to prevent cross-epoch contamination.
    """

    def __init__(
        self,
        required_sources: Sequence[str],
        *,
        optional_sources: Sequence[str] = (),
        sync_tolerances_ns: Optional[Mapping[str, int]] = None,
        default_sync_tolerance_ns: int = DEFAULT_CAMERA_SYNC_TOLERANCE_NS,
        max_age_ns: int = DEFAULT_MAX_AGE_NS,
        max_buffer_per_source: int = 32,
        epoch: int = 0,
    ) -> None:
        self._required = tuple(validate_nonempty_str(s, "required_source") for s in required_sources)
        if not self._required:
            raise ValueError("required_sources must be non-empty")
        self._optional = tuple(validate_nonempty_str(s, "optional_source") for s in optional_sources)
        self._all_sources = set(self._required) | set(self._optional)
        self._default_tol_ns = validate_timestamp_ns(
            default_sync_tolerance_ns, "default_sync_tolerance_ns", allow_negative=False
        )
        self._max_age_ns = validate_timestamp_ns(max_age_ns, "max_age_ns", allow_negative=False)
        self._max_buffer = validate_non_bool_int(max_buffer_per_source, "max_buffer_per_source", min_value=1)
        self._tolerances: Dict[str, int] = {}
        for src in self._all_sources:
            tol = sync_tolerances_ns.get(src, self._default_tol_ns) if sync_tolerances_ns else self._default_tol_ns
            self._tolerances[src] = validate_timestamp_ns(tol, f"sync_tolerance[{src}]", allow_negative=False)
        self._epoch = validate_non_bool_int(epoch, "epoch", min_value=0, max_value=UINT32_MAX)
        self._buffers: Dict[str, Deque[TimedObservation[T]]] = {s: deque() for s in self._all_sources}
        self._last_ts: Dict[str, int] = {}
        self._last_seq: Dict[str, int] = {}
        self.out_of_order_count: int = 0
        self.overflow_eviction_count: int = 0
        self.epoch_mismatch_count: int = 0

    @property
    def epoch(self) -> int:
        return self._epoch

    def reset(self, new_epoch: int) -> None:
        self._epoch = validate_non_bool_int(new_epoch, "new_epoch", min_value=0, max_value=UINT32_MAX)
        for buf in self._buffers.values():
            buf.clear()
        self._last_ts.clear()
        self._last_seq.clear()

    def ingest(self, obs: TimedObservation[T]) -> IngestOutcome:
        if obs.source_id not in self._all_sources:
            return IngestOutcome(False, ReasonCode.NO_SENSOR, f"Unknown source_id={obs.source_id!r}")
        if obs.epoch != self._epoch:
            self.epoch_mismatch_count += 1
            return IngestOutcome(
                False,
                ReasonCode.RESET,
                f"Epoch mismatch: obs.epoch={obs.epoch} != active epoch={self._epoch}",
            )
        prev_ts = self._last_ts.get(obs.source_id)
        if prev_ts is not None and obs.t_capture_ns <= prev_ts:
            self.out_of_order_count += 1
            return IngestOutcome(
                False,
                ReasonCode.OUT_OF_ORDER,
                f"Non-increasing timestamp for {obs.source_id}: {obs.t_capture_ns} <= {prev_ts}",
            )
        prev_seq = self._last_seq.get(obs.source_id)
        if prev_seq is not None and obs.seq <= prev_seq:
            self.out_of_order_count += 1
            return IngestOutcome(
                False,
                ReasonCode.OUT_OF_ORDER,
                f"Non-increasing seq for {obs.source_id}: {obs.seq} <= {prev_seq}",
            )
        buf = self._buffers[obs.source_id]
        if len(buf) >= self._max_buffer:
            buf.popleft()
            self.overflow_eviction_count += 1
        buf.append(obs)
        self._last_ts[obs.source_id] = obs.t_capture_ns
        self._last_seq[obs.source_id] = obs.seq
        return IngestOutcome(True, ReasonCode.NONE, "accepted")

    def align_at(self, reference_time_ns: int) -> SyncResult[T]:
        """
        Build a causal synchronized bundle at `reference_time_ns`.

        Only observations with `t_capture_ns <= reference_time_ns` are eligible
        (zero future leakage). Selects the closest causal sample within each
        source's sync tolerance and verifies freshness `age_ns <= max_age_ns`.
        """
        ref = validate_timestamp_ns(reference_time_ns, "reference_time_ns")
        aligned: Dict[str, TimedObservation[T]] = {}
        missing: List[str] = []
        stale: List[str] = []
        reasons: List[ReasonCode] = []

        for src in sorted(self._all_sources):
            buf = self._buffers[src]
            # Strict causal filter: never leak future observations (t_capture_ns > ref)
            causal = [o for o in buf if o.t_capture_ns <= ref]
            if not causal:
                if src in self._required:
                    missing.append(src)
                continue
            best = causal[-1]  # newest causal sample
            skew = delta_ns(ref, best.t_capture_ns)
            age = delta_ns(ref, best.t_measurement_ns)
            tol = self._tolerances[src]
            if age > self._max_age_ns:
                stale.append(src)
                if src in self._required and ReasonCode.STALE_INPUT not in reasons:
                    reasons.append(ReasonCode.STALE_INPUT)
                continue
            if skew > tol:
                if src in self._required:
                    missing.append(src)
                    if ReasonCode.BAD_SYNC not in reasons:
                        reasons.append(ReasonCode.BAD_SYNC)
                continue
            aligned[src] = best

        if missing and ReasonCode.NO_SENSOR not in reasons and ReasonCode.BAD_SYNC not in reasons:
            reasons.append(ReasonCode.NO_SENSOR)

        if aligned:
            times = [o.t_capture_ns for o in aligned.values()]
            spread_ns = max(times) - min(times)
        else:
            spread_ns = 0

        ok = (len(missing) == 0) and (len([s for s in stale if s in self._required]) == 0)
        return SyncResult(
            reference_time_ns=ref,
            epoch=self._epoch,
            aligned=aligned,
            missing_sources=tuple(sorted(missing)),
            stale_sources=tuple(sorted(stale)),
            skew_ns=spread_ns,
            ok=ok,
            reasons=tuple(reasons),
        )


def sort_replay_events(observations: Sequence[TimedObservation[T]]) -> Tuple[TimedObservation[T], ...]:
    """Deterministically order observations by canonical (t_capture_ns, source_id, seq)."""
    return tuple(sorted(observations, key=lambda o: o.replay_sort_key))
