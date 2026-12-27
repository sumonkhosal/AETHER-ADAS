"""F00 Unit & Contract Tests: Signed int64 Timestamps, Clock Domains, Sync, Stale & Out-of-Order."""

from __future__ import annotations

import numpy as np
import pytest

from aether_adas.research.core import (
    ClockDomain,
    ClockOffsetModel,
    EpochManager,
    INT64_MAX,
    INT64_MIN,
    MonotonicClock,
    NS_PER_MS,
    NS_PER_SECOND,
    ReasonCode,
    StreamSynchronizer,
    TimeQuality,
    TimedObservation,
    delta_ns,
    json_str_to_timestamp_ns,
    relative_delta_s,
    sort_replay_events,
    timestamp_ns_to_json_str,
    validate_timestamp_ns,
)


def test_timestamp_rejects_bool_float_and_int64_overflow() -> None:
    # Exact signed int64 bounds and np.int64 accepted
    assert validate_timestamp_ns(0) == 0
    assert validate_timestamp_ns(-123456789) == -123456789
    assert validate_timestamp_ns(INT64_MAX) == INT64_MAX
    assert validate_timestamp_ns(INT64_MIN) == INT64_MIN
    assert validate_timestamp_ns(np.int64(1_765_000_000_123_456_789)) == 1_765_000_000_123_456_789

    # Reject bool & np.bool_
    for bad_bool in (True, False, np.bool_(True), np.bool_(False)):
        with pytest.raises(TypeError, match="not bool"):
            validate_timestamp_ns(bad_bool)

    # Reject float & np.float64
    for bad_float in (1.0, 1e9, np.float64(0.0), float("nan")):
        with pytest.raises(TypeError, match="not float"):
            validate_timestamp_ns(bad_float)

    # Reject int64 overflow/underflow
    with pytest.raises(OverflowError):
        validate_timestamp_ns(INT64_MAX + 1)
    with pytest.raises(OverflowError):
        validate_timestamp_ns(INT64_MIN - 1)


def test_large_int64_decimal_json_roundtrip_without_float64_precision_loss() -> None:
    # Value strictly > 2^53 where float64 loses nanosecond precision
    t_exact = 1_765_234_567_890_123_457
    assert int(float(t_exact)) != t_exact  # proves float64 would corrupt it
    encoded = timestamp_ns_to_json_str(t_exact)
    assert encoded == "1765234567890123457"
    assert json_str_to_timestamp_ns(encoded) == t_exact

    # Relative delta remains exact via int64 subtraction before float scaling
    assert delta_ns(t_exact + 500, t_exact) == 500
    assert abs(relative_delta_s(t_exact + 500, t_exact) - 5e-7) < 1e-15

    for bad_str in ("1.5", " 123", "123 ", "abc", "", "99999999999999999999"):
        with pytest.raises((ValueError, OverflowError)):
            json_str_to_timestamp_ns(bad_str)


def test_clock_offset_model_preserves_nanosecond_precision_on_large_epochs() -> None:
    origin = 1_765_234_567_000_000_000
    cm = ClockOffsetModel(
        clock_id="cam0",
        source_domain=ClockDomain.SENSOR_HARDWARE,
        sensor_origin_ns=origin,
        canonical_origin_ns=10_000,
        offset_ns=250,
        drift_ppm=10.0,  # +10 ns per ms = +10,000 ns per second
    )
    # Exactly 1 second later: 10000 + 250 + 1_000_000_000 + 10_000
    assert cm.to_canonical_ns(origin + NS_PER_SECOND) == 1_000_020_250


def test_monotonic_clock_and_epoch_manager() -> None:
    clk = MonotonicClock(deterministic=True, start_ns=1000)
    assert clk.now_ns() == 1000
    assert clk.advance_ns(500) == 1500
    with pytest.raises(ValueError, match="cannot regress"):
        clk.set_ns(1200)

    em = EpochManager(initial_epoch=0)
    assert em.advance("seek_video", clk.now_ns()) == 1
    assert em.current == 1 and len(em.history) == 1


def test_synchronizer_out_of_order_stale_skew_causality_and_replay_determinism() -> None:
    sync: StreamSynchronizer[str] = StreamSynchronizer(
        required_sources=("cam", "lidar"),
        optional_sources=("radar",),
        sync_tolerances_ns={"cam": 10 * NS_PER_MS, "lidar": 30 * NS_PER_MS, "radar": 30 * NS_PER_MS},
        max_age_ns=100 * NS_PER_MS,
        epoch=0,
    )

    def _obs(src: str, seq: int, tc: int, tm: int | None = None, ep: int = 0) -> TimedObservation[str]:
        return TimedObservation(
            source_id=src,
            epoch=ep,
            seq=seq,
            t_capture_ns=tc,
            t_measurement_ns=tc if tm is None else tm,
            t_ingest_mono_ns=1000,
            clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
            time_quality=TimeQuality.HARDWARE,
            payload=f"{src}-{seq}",
        )

    # Causal check: t_measurement_ns > t_capture_ns rejected immediately
    with pytest.raises(ValueError, match="Causal violation"):
        _obs("cam", 1, tc=100 * NS_PER_MS, tm=120 * NS_PER_MS)

    assert sync.ingest(_obs("cam", 1, 100 * NS_PER_MS)).accepted is True
    assert sync.ingest(_obs("lidar", 1, 90 * NS_PER_MS)).accepted is True

    # Out-of-order / duplicate rejected explicitly
    ooo = sync.ingest(_obs("cam", 2, 100 * NS_PER_MS))
    assert ooo.accepted is False and ooo.reason == ReasonCode.OUT_OF_ORDER
    assert sync.out_of_order_count == 1

    # Wrong epoch rejected explicitly
    bad_ep = sync.ingest(_obs("cam", 3, 150 * NS_PER_MS, ep=1))
    assert bad_ep.accepted is False and bad_ep.reason == ReasonCode.RESET

    # Valid causal alignment at 105 ms (cam skew=5ms<=10ms, lidar skew=15ms<=30ms)
    res_ok = sync.align_at(105 * NS_PER_MS)
    assert res_ok.ok is True and set(res_ok.aligned.keys()) == {"cam", "lidar"}
    assert res_ok.skew_ns == 10 * NS_PER_MS

    # Future observation never leaks into earlier reference time
    assert sync.ingest(_obs("cam", 2, 200 * NS_PER_MS)).accepted is True
    res_causal = sync.align_at(105 * NS_PER_MS)
    assert res_causal.aligned["cam"].seq == 1  # did NOT leak seq=2 at 200 ms

    # Stale detection at 350 ms (age > 100 ms)
    res_stale = sync.align_at(350 * NS_PER_MS)
    assert res_stale.ok is False and ReasonCode.STALE_INPUT in res_stale.reasons
    assert "cam" in res_stale.stale_sources and "lidar" in res_stale.stale_sources

    # Epoch reset clears buffers cleanly
    sync.reset(1)
    assert sync.epoch == 1
    assert sync.align_at(400 * NS_PER_MS).ok is False

    # Deterministic replay sort by (t_capture_ns, source_id, seq)
    unordered = [_obs("lidar", 2, 200, ep=1), _obs("cam", 1, 200, ep=1), _obs("cam", 1, 100, ep=1)]
    ordered = sort_replay_events(unordered)
    assert [(o.t_capture_ns, o.source_id, o.seq) for o in ordered] == [
        (100, "cam", 1),
        (200, "cam", 1),
        (200, "lidar", 2),
    ]
