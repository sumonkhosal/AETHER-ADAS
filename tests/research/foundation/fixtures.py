"""Deterministic synthetic fixtures for F00 Shared Engineering Foundation tests."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Optional

import numpy as np

from aether_adas.research.core import (
    BevGridSpec,
    BufferRef,
    Calibration,
    CameraIntrinsics,
    ClockDomain,
    ClockOffsetModel,
    DistortionModel,
    Envelope,
    EnvelopeStatus,
    EvaluationTier,
    FRAME_BASE_LINK,
    FRAME_MAP,
    FRAME_ODOM,
    FrameRegistry,
    MessageKey,
    MessageType,
    MetricEvidence,
    MetricValidationStatus,
    Provenance,
    R_BASE_CAM_IDEAL,
    ReasonCode,
    RigidTransform,
    ScaleStatus,
    TimeQuality,
    TransformEstimate,
    camera_optical_frame,
    rotation_to_quaternion_xyzw,
    se3_from_rt,
)

SHA256_SAMPLE_A = "a" * 64
SHA256_SAMPLE_B = "b" * 64
RUN_ID_FIXTURE = "00000000-0000-4000-8000-00000000f001"


def make_provenance(
    *,
    producer: str = "f00_fixture",
    backend: str = "synthetic_analytic",
    synthetic: bool = True,
    evaluation_tier: EvaluationTier = EvaluationTier.SYNTHETIC,
    legacy_heuristic_ancestor: bool = False,
) -> Provenance:
    return Provenance(
        producer=producer,
        backend=backend,
        algorithm_version="0.1.0",
        code_revision="local-f00",
        config_hash=SHA256_SAMPLE_A[:16],
        model_hash=None,
        input_keys=(),
        correlation_ids=("fixture-root-0",),
        synthetic=synthetic,
        evaluation_tier=evaluation_tier,
        legacy_heuristic_ancestor=legacy_heuristic_ancestor,
    )


def make_buffer_ref(buffer_id: str = "buf-0", shape=(64, 64), dtype: str = "float32") -> BufferRef:
    n_bytes = int(np.prod(shape)) * np.dtype(dtype).itemsize
    return BufferRef(
        buffer_id=buffer_id,
        shape=shape,
        dtype=dtype,
        encoding="raw",
        byte_length=n_bytes,
        sha256=SHA256_SAMPLE_A,
    )


def make_calibrated_rig() -> tuple[Calibration, FrameRegistry]:
    """Synthetic calibrated front-camera rig anchored in base_link (FLU)."""
    cam_frame = camera_optical_frame("front")
    K = np.array([[720.0, 0.0, 480.0], [0.0, 720.0, 272.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    intr = CameraIntrinsics(
        camera_id="front",
        distortion_model=DistortionModel.PINHOLE_RADTAN,
        K=K,
        distortion_coeffs=(-0.05, 0.01, 0.0, 0.0, 0.0),
        width=960,
        height=544,
    )
    t_base_cam = np.array([1.45, 0.0, 1.50], dtype=np.float64)
    T_base_cam = se3_from_rt(R_BASE_CAM_IDEAL, t_base_cam)
    ext = TransformEstimate(
        parent_frame=FRAME_BASE_LINK,
        child_frame=cam_frame,
        quaternion_xyzw=rotation_to_quaternion_xyzw(R_BASE_CAM_IDEAL),
        translation_m=t_base_cam,
        covariance6x6=np.diag([1e-4, 1e-4, 1e-4, 1e-6, 1e-6, 1e-6]),
    )
    clock = ClockOffsetModel(
        clock_id="cam_front_hw",
        source_domain=ClockDomain.SENSOR_HARDWARE,
        sensor_origin_ns=1_000_000_000_000,
        canonical_origin_ns=0,
        offset_ns=250_000,
        drift_ppm=12.0,
        time_quality=TimeQuality.HARDWARE,
        time_sigma_ns=50_000,
    )
    cal = Calibration(
        rig_id="synthetic_rig_v1",
        calibration_id="cal_synth_v1",
        intrinsics=(intr,),
        extrinsics=(ext,),
        clock_models=(clock,),
        valid_from_ns=0,
        source_method="synthetic_analytic_fixture",
        calibration_report_sha256=SHA256_SAMPLE_A,
    )
    reg = FrameRegistry()
    reg.register(RigidTransform(FRAME_MAP, FRAME_ODOM, np.eye(4, dtype=np.float64)))
    reg.register(RigidTransform(FRAME_ODOM, FRAME_BASE_LINK, se3_from_rt(np.eye(3), np.array([10.0, 2.0, 0.0]))))
    reg.register(RigidTransform(FRAME_BASE_LINK, cam_frame, T_base_cam))
    return cal, reg


def make_valid_metric_envelope(
    *,
    validated: bool = False,
    seq: int = 1,
    t_capture_ns: int = 2_000_000_000,
    t_measurement_ns: Optional[int] = None,
    calibration_id: Optional[str] = "cal_synth_v1",
) -> Envelope:
    tm = t_capture_ns if t_measurement_ns is None else t_measurement_ns
    payload = TransformEstimate(
        parent_frame=FRAME_ODOM,
        child_frame=FRAME_BASE_LINK,
        quaternion_xyzw=np.array([0.0, 0.0, 0.0, 1.0]),
        translation_m=np.array([5.0, 0.0, 0.0]),
        covariance6x6=np.eye(6) * 1e-3,
    )
    if validated:
        assert calibration_id is not None
        evidence = MetricEvidence(
            calibration_id=calibration_id,
            eval_protocol_id="kitti_odom_split_v1",
            dataset_split_id="kitti_heldout_09_10",
            evidence_sha256=SHA256_SAMPLE_B,
            held_out=True,
            odd_scope="daytime_dry_urban",
        )
        prov = make_provenance(
            synthetic=False,
            evaluation_tier=EvaluationTier.BENCHMARKED,
            legacy_heuristic_ancestor=False,
        )
        mvs = MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC
    else:
        evidence = None
        prov = make_provenance(synthetic=True, evaluation_tier=EvaluationTier.SYNTHETIC)
        mvs = MetricValidationStatus.METRIC_UNVALIDATED

    return Envelope(
        message_type=MessageType.TRANSFORM_ESTIMATE,
        run_id=RUN_ID_FIXTURE,
        epoch=0,
        source_id="ego_est",
        seq=seq,
        t_capture_ns=t_capture_ns,
        t_measurement_ns=tm,
        t_ingest_mono_ns=100_000,
        t_publish_mono_ns=120_000,
        clock_id="run_canonical",
        clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
        time_quality=TimeQuality.HARDWARE,
        time_sigma_ns=10_000,
        frame_id=FRAME_ODOM,
        calibration_id=calibration_id,
        status=EnvelopeStatus.VALID,
        reason_codes=(),
        scale_status=ScaleStatus.METRIC,
        metric_validation_status=mvs,
        metric_evidence=evidence,
        provenance=prov,
        payload=payload,
    )


def make_file_with_sha256(path: Path, data: bytes) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()
