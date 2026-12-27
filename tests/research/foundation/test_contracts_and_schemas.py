"""F00 Contract, Metric Validity Gate & JSON Schema Draft 2020-12 Conformance Tests."""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import numpy as np
import pytest

from aether_adas.research.core import (
    AgentForecast,
    BevGrid,
    BevGridSpec,
    ClaimStatus,
    ClockDomain,
    DepthKind,
    DepthMap,
    Detection2D,
    DetectionSet,
    DynamicMask,
    EgoState,
    Envelope,
    EnvelopeStatus,
    EvaluationTier,
    Explanation,
    FRAME_BASE_LINK,
    FRAME_ODOM,
    ForecastMode,
    ForecastSet,
    HealthReport,
    HealthState,
    ImageEncoding,
    MessageKey,
    MessageType,
    MetricEvidence,
    MetricValidationStatus,
    MetricValidityGate,
    ReasonCode,
    ResearchSnapshot,
    RiskEstimate,
    SafetyActionLabel,
    SafetySupervisionDecision,
    ScaleStatus,
    SensorFrame,
    TimeQuality,
    Track3D,
    TrackSet,
    TransformEstimate,
    camera_optical_frame,
    parse_envelope_timestamps,
)
from tests.research.foundation.fixtures import (
    RUN_ID_FIXTURE,
    SHA256_SAMPLE_A,
    make_buffer_ref,
    make_calibrated_rig,
    make_provenance,
    make_valid_metric_envelope,
)

ACTIVE_ROOT = Path(__file__).resolve().parents[3]
SCHEMAS_DIR = ACTIVE_ROOT / "schemas" / "research"
CONFIGS_DIR = ACTIVE_ROOT / "configs" / "research"


def _load_validator(schema_name: str) -> jsonschema.Draft202012Validator:
    schema = json.loads((SCHEMAS_DIR / schema_name).read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def test_metric_validity_enforcement_blocks_heuristics_and_unverified_promotion() -> None:
    # 1. Legacy heuristic ancestor CANNOT claim METRIC_UNVALIDATED or EMPIRICALLY_VALIDATED_METRIC
    with pytest.raises(ValueError, match="Legacy heuristic"):
        Envelope(
            message_type=MessageType.DEPTH_MAP,
            run_id=RUN_ID_FIXTURE,
            epoch=0,
            source_id="legacy_depth",
            seq=1,
            t_capture_ns=1_000_000,
            t_measurement_ns=1_000_000,
            clock_id="pts",
            clock_domain=ClockDomain.VIDEO_PTS,
            time_quality=TimeQuality.PTS,
            frame_id=camera_optical_frame("front"),
            calibration_id="cal_synth_v1",
            status=EnvelopeStatus.VALID,
            scale_status=ScaleStatus.METRIC,
            metric_validation_status=MetricValidationStatus.METRIC_UNVALIDATED,
            provenance=make_provenance(
                synthetic=False,
                evaluation_tier=EvaluationTier.LEGACY_HEURISTIC,
                legacy_heuristic_ancestor=True,
            ),
            payload=None,
        )

    # 2. SI units (ScaleStatus.METRIC) alone CANNOT claim EMPIRICALLY_VALIDATED_METRIC without MetricEvidence
    with pytest.raises(ValueError, match="MetricEvidence"):
        Envelope(
            message_type=MessageType.TRANSFORM_ESTIMATE,
            run_id=RUN_ID_FIXTURE,
            epoch=0,
            source_id="vo",
            seq=2,
            t_capture_ns=2_000_000,
            t_measurement_ns=2_000_000,
            clock_id="run",
            clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
            time_quality=TimeQuality.HARDWARE,
            frame_id=FRAME_ODOM,
            calibration_id="cal_synth_v1",
            status=EnvelopeStatus.VALID,
            scale_status=ScaleStatus.METRIC,
            metric_validation_status=MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC,
            metric_evidence=None,
            provenance=make_provenance(synthetic=False, evaluation_tier=EvaluationTier.BENCHMARKED),
            payload=None,
        )

    # 3. Synthetic data CANNOT claim EMPIRICALLY_VALIDATED_METRIC even with MetricEvidence
    with pytest.raises(ValueError, match="Synthetic"):
        Envelope(
            message_type=MessageType.TRANSFORM_ESTIMATE,
            run_id=RUN_ID_FIXTURE,
            epoch=0,
            source_id="vo",
            seq=3,
            t_capture_ns=2_000_000,
            t_measurement_ns=2_000_000,
            clock_id="run",
            clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
            time_quality=TimeQuality.SIM,
            frame_id=FRAME_ODOM,
            calibration_id="cal_synth_v1",
            status=EnvelopeStatus.VALID,
            scale_status=ScaleStatus.METRIC,
            metric_validation_status=MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC,
            metric_evidence=MetricEvidence("cal_synth_v1", "p1", "s1", SHA256_SAMPLE_A, True, "sim"),
            provenance=make_provenance(synthetic=True, evaluation_tier=EvaluationTier.BENCHMARKED),
            payload=None,
        )

    # 4. MetricValidityGate distinguishes METRIC_UNVALIDATED vs EMPIRICALLY_VALIDATED_METRIC
    env_unval = make_valid_metric_envelope(validated=False)
    assert MetricValidityGate.check(env_unval, require_empirically_validated=False).eligible is True
    dec_strict = MetricValidityGate.check(env_unval, require_empirically_validated=True)
    assert dec_strict.eligible is False and ReasonCode.MISSING_METRIC_EVIDENCE in dec_strict.reasons

    env_val = make_valid_metric_envelope(validated=True)
    assert MetricValidityGate.check(env_val, require_empirically_validated=True).eligible is True
    # Stale age rejected
    dec_stale = MetricValidityGate.check(
        env_val,
        require_empirically_validated=True,
        max_age_ns=100_000_000,
        reference_time_ns=env_val.t_capture_ns + 500_000_000,
    )
    assert dec_stale.eligible is False and ReasonCode.STALE_INPUT in dec_stale.reasons


def test_all_core_payloads_and_json_schema_conformance() -> None:
    env_val = _load_validator("envelope_v1.schema.json")
    cal_val = _load_validator("calibration_v1.schema.json")
    health_val = _load_validator("health_report_v1.schema.json")
    snap_val = _load_validator("research_snapshot_v1.schema.json")
    model_val = _load_validator("model_registry_v1.schema.json")

    # Validate F00 model registry config against schema
    model_manifest = json.loads((CONFIGS_DIR / "f00_model_registry.json").read_text(encoding="utf-8"))
    model_val.validate(model_manifest)

    cal, _ = make_calibrated_rig()
    cal_val.validate(cal.to_dict())

    ref_key = MessageKey(RUN_ID_FIXTURE, 0, "cam_front", MessageType.SENSOR_FRAME, 1)
    pose_key = MessageKey(RUN_ID_FIXTURE, 0, "ego", MessageType.EGO_STATE, 1)

    sf = SensorFrame("front", "rectified", 960, 544, ImageEncoding.BGR8, make_buffer_ref("img0", (544, 960, 3), "uint8"))
    det = DetectionSet(
        image_key=ref_key,
        detections=(Detection2D("d1", 0, "person", "coco80", (10.0, 20.0, 60.0, 140.0), 0.91),),
        detector_completed=True,
    )
    dmask = DynamicMask(
        image_key=ref_key,
        mask_ref=make_buffer_ref("dyn", (544, 960), "bool"),
        unknown_mask_ref=make_buffer_ref("unk", (544, 960), "bool"),
        map_exclude_ref=make_buffer_ref("mapex", (544, 960), "bool"),
        method="hybrid",
        coverage=0.12,
        static_support_count=420,
    )
    dmap = DepthMap(
        image_key=ref_key,
        values_ref=make_buffer_ref("dep", (544, 960), "float32"),
        valid_mask_ref=make_buffer_ref("dep_ok", (544, 960), "bool"),
        depth_kind=DepthKind.AXIAL_M,
        min_valid_value=0.5,
        max_valid_value=80.0,
    )
    ego = EgoState(
        T_odom_base=TransformEstimate(FRAME_ODOM, FRAME_BASE_LINK, [0.0, 0.0, 0.0, 1.0], translation_m=[1.0, 0.0, 0.0]),
        tracking_state=HealthState.OK,
        reference_key=ref_key,
        v_odom_mps=np.array([5.0, 0.0, 0.0]),
        covariance15x15=np.eye(15) * 1e-3,
    )
    bev = BevGrid(BevGridSpec(), make_buffer_ref("occ"), make_buffer_ref("unk_bev"), pose_key)
    tracks = TrackSet(
        (
            Track3D(
                "T1",
                0,
                "coco80",
                "confirmed",
                10_000_000,
                (ref_key,),
                existence_probability=0.95,
                position_odom_m=np.array([15.0, 1.0, 0.0]),
                velocity_odom_mps=np.array([-2.0, 0.0, 0.0]),
                covariance6x6=np.eye(6) * 0.05,
                size_m=np.array([0.8, 0.8, 1.7]),
                yaw_rad=0.0,
            ),
        )
    )
    fc = ForecastSet(
        track_keys=(pose_key,),
        horizon_s=(0.0, 1.0, 2.0),
        agent_forecasts=(
            AgentForecast(
                "T1",
                (
                    ForecastMode(0.7, np.array([[15.0, 1.0], [13.0, 1.0], [11.0, 1.0]])),
                    ForecastMode(0.3, np.array([[15.0, 1.0], [13.5, 0.5], [12.0, 0.0]])),
                ),
            ),
        ),
        context_quality="synthetic",
        reference_pose_key=pose_key,
    )
    risk = RiskEstimate(
        event_definition="swept_footprint_overlap_5s",
        horizon_s=5.0,
        risk_method="monte_carlo_cv",
        affected_track_ids=("T1",),
        probability=0.12,
        interval_95=(0.10, 0.14),
        ttc_s=3.4,
        closest_approach_m=0.8,
        calibrated=False,
    )
    hr = HealthReport("f00_test", HealthState.OK, (), 5_000_000)
    health_val.validate(hr.to_dict())
    exp = Explanation((pose_key,), "Advisory only", ClaimStatus.SUPPORTED, "rule-v1", False)
    saf = SafetySupervisionDecision("NOMINAL", SafetyActionLabel.OBSERVE, ())
    snap = ResearchSnapshot(RUN_ID_FIXTURE, 0, 2_000_000_000, 1, (pose_key,), (hr,), (("core_cpu", True),))
    snap_val.validate(snap.to_dict())

    for mtype, payload in (
        (MessageType.SENSOR_FRAME, sf),
        (MessageType.CALIBRATION, cal),
        (MessageType.DETECTION_SET, det),
        (MessageType.DYNAMIC_MASK, dmask),
        (MessageType.DEPTH_MAP, dmap),
        (MessageType.EGO_STATE, ego),
        (MessageType.BEV_GRID, bev),
        (MessageType.TRACK_SET, tracks),
        (MessageType.FORECAST_SET, fc),
        (MessageType.RISK_ESTIMATE, risk),
        (MessageType.HEALTH_REPORT, hr),
        (MessageType.EXPLANATION, exp),
        (MessageType.SAFETY_SUPERVISION_DECISION, saf),
        (MessageType.RESEARCH_SNAPSHOT, snap),
    ):
        env = Envelope(
            message_type=mtype,
            run_id=RUN_ID_FIXTURE,
            epoch=0,
            source_id="f00_test",
            seq=1,
            t_capture_ns=1_765_234_567_890_123_457,
            t_measurement_ns=1_765_234_567_890_123_450,
            clock_id="run_canonical",
            clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
            time_quality=TimeQuality.SIM,
            frame_id=FRAME_ODOM,
            calibration_id="cal_synth_v1",
            status=EnvelopeStatus.VALID,
            scale_status=ScaleStatus.METRIC,
            metric_validation_status=MetricValidationStatus.METRIC_UNVALIDATED,
            provenance=make_provenance(),
            payload=payload,
        )
        as_dict = json.loads(env.to_json())
        env_val.validate(as_dict)
        parsed_ts = parse_envelope_timestamps(as_dict)
        assert parsed_ts["t_capture_ns"] == 1_765_234_567_890_123_457

    # Negative schema test: raw integer timestamp instead of decimal string rejected
    bad_dict = make_valid_metric_envelope(validated=True).to_dict()
    bad_dict["t_capture_ns"] = 12345  # violates int64_ns_str string schema
    with pytest.raises(jsonschema.ValidationError):
        env_val.validate(bad_dict)

    # Negative schema test: EMPIRICALLY_VALIDATED_METRIC with null metric_evidence rejected
    bad_metric = make_valid_metric_envelope(validated=True).to_dict()
    bad_metric["metric_evidence"] = None
    with pytest.raises(jsonschema.ValidationError):
        env_val.validate(bad_metric)
