"""
AETHER ADAS 2.0 — M16 Dataset-Independent Replay & Explicit Timestamp Matching.

Uses signed int64 nanosecond timestamps exclusively via F00 time_sync utilities.
Never converts absolute epoch timestamps through floating-point seconds.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Generic, List, Mapping, Optional, Protocol, Sequence, Tuple, TypeVar, runtime_checkable

from ..core.time_sync import (
    DEFAULT_CAMERA_SYNC_TOLERANCE_NS,
    DEFAULT_MAX_AGE_NS,
    StreamSynchronizer,
    TimedObservation,
    UINT32_MAX,
    UINT64_MAX,
    delta_ns,
    sort_replay_events,
    validate_timestamp_ns,
)
from ..core.types import ClockDomain, ReasonCode, TimeQuality, validate_non_bool_int, validate_nonempty_str

T = TypeVar("T")


@dataclass(frozen=True)
class ReplayObservation(Generic[T]):
    """Dataset-independent observation record with exact signed int64 nanosecond timestamps."""

    dataset_id: str
    sequence_id: str
    source_id: str
    epoch: int
    seq: int
    t_measurement_ns: int
    t_capture_ns: int
    payload: T
    calibration_id: Optional[str] = None
    ground_truth: Any = None
    valid: bool = True
    reason_code: ReasonCode = ReasonCode.NONE

    def __post_init__(self) -> None:
        validate_nonempty_str(self.dataset_id, "dataset_id")
        validate_nonempty_str(self.sequence_id, "sequence_id")
        validate_nonempty_str(self.source_id, "source_id")
        validate_non_bool_int(self.epoch, "epoch", min_value=0, max_value=UINT32_MAX)
        validate_non_bool_int(self.seq, "seq", min_value=0, max_value=UINT64_MAX)
        tm = validate_timestamp_ns(self.t_measurement_ns, "t_measurement_ns")
        tc = validate_timestamp_ns(self.t_capture_ns, "t_capture_ns")
        if tm > tc:
            raise ValueError(f"Causal violation: t_measurement_ns ({tm}) > t_capture_ns ({tc})")
        if self.calibration_id is not None:
            validate_nonempty_str(self.calibration_id, "calibration_id")
        if type(self.valid) is not bool:
            raise TypeError("valid must be exact bool")
        if not isinstance(self.reason_code, ReasonCode):
            raise TypeError("reason_code must be ReasonCode")

    @property
    def replay_sort_key(self) -> Tuple[int, int, int, str, int]:
        return (self.epoch, self.t_measurement_ns, self.t_capture_ns, self.source_id, self.seq)


@dataclass(frozen=True)
class TimestampMatchPair(Generic[T]):
    est_index: int
    gt_index: int
    est_t_ns: int
    gt_t_ns: int
    abs_diff_ns: int
    est_item: T
    gt_item: Any


@dataclass(frozen=True)
class TimestampMatchReport(Generic[T]):
    matched: Tuple[TimestampMatchPair[T], ...]
    unmatched_est_indices: Tuple[int, ...]
    unmatched_gt_indices: Tuple[int, ...]
    max_observed_diff_ns: int
    tolerance_ns: int


def match_observations_by_timestamp(
    est_items: Sequence[Tuple[int, T]],
    gt_items: Sequence[Tuple[int, Any]],
    *,
    tolerance_ns: int,
) -> TimestampMatchReport[T]:
    """
    Explicit one-to-one exact int64 nanosecond timestamp association.

    Matches closest (|t_est - t_gt| <= tolerance_ns) pairs deterministically without
    converting nanosecond timestamps through float seconds.
    """
    tol = validate_timestamp_ns(tolerance_ns, "tolerance_ns", allow_negative=False)
    est_times = [validate_timestamp_ns(t, f"est_items[{i}].t_ns") for i, (t, _) in enumerate(est_items)]
    gt_times = [validate_timestamp_ns(t, f"gt_items[{j}].t_ns") for j, (t, _) in enumerate(gt_items)]

    # Build all candidate pairs within tolerance sorted deterministically by (abs_diff_ns, gt_idx, est_idx)
    candidates: List[Tuple[int, int, int]] = []
    for i, te in enumerate(est_times):
        for j, tg in enumerate(gt_times):
            diff = abs(delta_ns(te, tg))
            if diff <= tol:
                candidates.append((diff, j, i))
    candidates.sort()

    used_est: set[int] = set()
    used_gt: set[int] = set()
    pairs: List[TimestampMatchPair[T]] = []
    for diff, j, i in candidates:
        if i in used_est or j in used_gt:
            continue
        used_est.add(i)
        used_gt.add(j)
        pairs.append(
            TimestampMatchPair(
                est_index=i,
                gt_index=j,
                est_t_ns=est_times[i],
                gt_t_ns=gt_times[j],
                abs_diff_ns=diff,
                est_item=est_items[i][1],
                gt_item=gt_items[j][1],
            )
        )
    # Sort matched pairs chronologically by gt_t_ns then gt_index
    pairs.sort(key=lambda p: (p.gt_t_ns, p.gt_index, p.est_index))
    unmatched_est = tuple(i for i in range(len(est_items)) if i not in used_est)
    unmatched_gt = tuple(j for j in range(len(gt_items)) if j not in used_gt)
    max_diff = max((p.abs_diff_ns for p in pairs), default=0)
    return TimestampMatchReport(
        matched=tuple(pairs),
        unmatched_est_indices=unmatched_est,
        unmatched_gt_indices=unmatched_gt,
        max_observed_diff_ns=max_diff,
        tolerance_ns=tol,
    )


class DatasetReplayStream:
    """
    Dataset-independent deterministic replay stream wrapping F00 sort_replay_events
    and StreamSynchronizer for multi-sensor bundles.
    """

    def __init__(self, observations: Sequence[ReplayObservation[Any]]) -> None:
        self._ordered: Tuple[ReplayObservation[Any], ...] = sort_replay_events(observations)

    @property
    def observations(self) -> Tuple[ReplayObservation[Any], ...]:
        return self._ordered

    def __len__(self) -> int:
        return len(self._ordered)

    def replay_synchronized_bundles(
        self,
        required_sources: Sequence[str],
        *,
        tolerance_ns: int = DEFAULT_CAMERA_SYNC_TOLERANCE_NS,
        max_age_ns: int = DEFAULT_MAX_AGE_NS,
        reference_source: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Deterministically ingest observations in sorted replay order into F00 StreamSynchronizer,
        emitting synchronized bundles and explicit counts of rejected/out-of-order/stale frames.
        """
        sync = StreamSynchronizer(
            required_sources=required_sources,
            default_sync_tolerance_ns=tolerance_ns,
            max_age_ns=max_age_ns,
        )
        req_set = set(required_sources)
        ref_src = reference_source or required_sources[0]

        bundles = []
        rejected_counts: Dict[str, int] = {}
        ingested = 0
        for obs in self._ordered:
            if obs.source_id not in req_set:
                continue
            ingested += 1
            if not obs.valid:
                key = obs.reason_code.value
                rejected_counts[key] = rejected_counts.get(key, 0) + 1
                continue
            outcome = sync.ingest(
                TimedObservation(
                    source_id=obs.source_id,
                    seq=obs.seq,
                    epoch=obs.epoch,
                    t_capture_ns=obs.t_capture_ns,
                    t_measurement_ns=obs.t_measurement_ns,
                    t_ingest_mono_ns=obs.t_capture_ns if obs.t_capture_ns >= 0 else 0,
                    clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
                    time_quality=TimeQuality.SIM,
                    payload=obs,
                )
            )
            if not outcome.accepted:
                key = outcome.reason.value
                rejected_counts[key] = rejected_counts.get(key, 0) + 1
                continue
            if obs.source_id == ref_src:
                res = sync.align_at(obs.t_capture_ns)
                bundles.append(res)

        return {
            "ingested_count": ingested,
            "bundle_count": len(bundles),
            "valid_bundle_count": sum(1 for b in bundles if b.ok),
            "failed_bundle_count": sum(1 for b in bundles if not b.ok),
            "rejected_counts": rejected_counts,
            "bundles": tuple(bundles),
        }


@runtime_checkable
class SyntheticDatasetGenerator(Protocol):
    """Protocol for independent deterministic synthetic benchmark generators."""

    @property
    def dataset_id(self) -> str: ...

    @property
    def sequence_id(self) -> str: ...

    def generate(self, seed: int) -> Sequence[ReplayObservation[Any]]: ...
