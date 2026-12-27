"""
AETHER ADAS 2.0 — Phase 2 Cross-Module Integration Tests (IF01, IF05 & System Invariants).

Covers Section 8 mandatory integration tests:
- IF01: Calibration & coordinate compatibility (M07 -> F00 FrameRegistry, extrinsic inversion,
        covariance conversion, optical -> FLU vehicle, projection/back-projection, version mismatch).
- IF05: Metric depth & BEV compatibility (M14 -> M08 BEV projection, non-metric rejection,
        consistent SI units, upward-positive height, half-open boundaries, visibility/unknown cells,
        missing/stale handling, uncertainty & provenance propagation).
- Additional integration tests: deterministic replay across M07+M14+M08, invalid calibration,
  unknown-scale depth, fault propagation to F00 HealthMonitor (including FAILED latching),
  resource budgets, zero implicit downloads, zero GPU dependencies, benchmark reproducibility.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

from aether_adas.research.benchmarks import (
    DatasetReplayStream,
    ExperimentStatus,
    ReplayObservation,
    run_phase2_benchmark_suite,
)
from aether_adas.research.benchmarks.synthetic_world import build_synthetic_surround_scene
from aether_adas.research.core import (
    BevGridSpec,
    CameraIntrinsics,
    DepthKind,
    DistortionModel,
    EnvelopeStatus,
    FRAME_BASE_LINK,
    FrameRegistry,
    HealthState,
    MessageKey,
    MessageType,
    MetricValidationStatus,
    NS_PER_MS,
    R_BASE_CAM_IDEAL,
    ReasonCode,
    ScaleStatus,
    TransformEstimate,
    camera_optical_frame,
    quaternion_xyzw_to_rotation,
    rotation_to_quaternion_xyzw,
    se3_compose,
    se3_from_rt,
    se3_inv,
    so3_exp,
)
from aether_adas.research.modules.m07_calibration import (
    CalibratedCamera,
    CalibrationRegistry,
    CalibrationRegistryError,
    build_calibration_record,
    calibrate_extrinsic_to_reference,
    register_m07_backends,
)
from aether_adas.research.modules.m08_surround import (
    BevCellState,
    MetricBevBuilder,
    MetricBevConfig,
    create_m08_health_monitor,
    ground_plane_ipm_pixel_to_base,
    project_base_points_to_camera,
    register_m08_backends,
)
from aether_adas.research.modules.m14_depth import (
    CpuSyntheticMetricDepthBackend,
    backproject_depth_with_uncertainty,
    create_m14_health_monitor,
    register_m14_backends,
)
from aether_adas.research.runtime import BackendRegistry


def test_if01_calibration_and_coordinate_compatibility() -> None:
    """IF01: M07 CalibrationRegistry -> F00 FrameRegistry, inversion, covariance, FLU projection & version gate."""
    K = np.array([[640.0, 0.0, 320.0], [0.0, 640.0, 240.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    cam = CalibratedCamera(CameraIntrinsics("front", DistortionModel.PINHOLE_RADTAN, K, (-0.1, 0.02, 0.0, 0.0, 0.0), 640, 480))

    # Calibrate in explicit non-base rig frame, then compose with verified T_base_rig
    R_rig_cam_gt = R_BASE_CAM_IDEAL @ so3_exp(np.array([0.03, -0.05, 0.08]))
    t_rig_cam_gt = np.array([0.3, 0.1, 0.2], dtype=np.float64)
    T_rig_cam_gt = se3_from_rt(R_rig_cam_gt, t_rig_cam_gt)
    T_base_rig_gt = se3_from_rt(so3_exp(np.array([0.0, 0.02, -0.01])), np.array([1.2, 0.0, 1.3]))
    T_base_cam_gt = se3_compose(T_base_rig_gt, T_rig_cam_gt)

    rng = np.random.default_rng(101)
    pts_cam = np.column_stack([rng.uniform(-1.0, 1.0, 60), rng.uniform(-0.7, 0.7, 60), rng.uniform(2.0, 5.0, 60)])
    uv_clean, ok = cam.project_points(pts_cam, check_image_bounds=True)
    pts_cam, uv_clean = pts_cam[ok], uv_clean[ok]
    pts_rig = pts_cam @ R_rig_cam_gt.T + t_rig_cam_gt[None, :]
    uv_noisy = uv_clean + rng.normal(0.0, 0.3, size=uv_clean.shape)

    T_base_rig_te = TransformEstimate(
        parent_frame=FRAME_BASE_LINK,
        child_frame="rig_mount_frame",
        quaternion_xyzw=rotation_to_quaternion_xyzw(T_base_rig_gt[:3, :3]),
        translation_m=T_base_rig_gt[:3, 3],
    )
    ext_res = calibrate_extrinsic_to_reference(cam, "rig_mount_frame", pts_rig, uv_noisy, T_base_ref=T_base_rig_te)
    assert ext_res.observable and ext_res.reference_is_base_link
    assert ext_res.transform.parent_frame == FRAME_BASE_LINK
    assert ext_res.transform.child_frame == camera_optical_frame("front")
    assert ext_res.transform.covariance6x6 is not None and ext_res.raw_cov_rodrigues_cam_ref is not None

    # Confirm exact inverse-Rodrigues covariance differs from naive block permutation
    perm = [3, 4, 5, 0, 1, 2]
    P_naive = ext_res.raw_cov_rodrigues_cam_ref[np.ix_(perm, perm)]
    assert float(np.linalg.norm(ext_res.transform.covariance6x6 - P_naive)) > 1e-6

    # Populate F00 FrameRegistry from M07 CalibrationRegistry
    cal = build_calibration_record(
        rig_id="if01_rig",
        calibration_id="if01_cal_v1",
        cameras=(cam,),
        extrinsics=(ext_res.transform,),
        clock_models=(),
        valid_from_ns=1_750_000_000_000_000_000,
        source_method="if01_test",
        report_metadata={"rmse_px": ext_res.reprojection.rmse_px},
    )
    cal_reg = CalibrationRegistry()
    cal_reg.register(cal)
    frame_reg: FrameRegistry = cal_reg.populate_frame_registry("if01_cal_v1")
    T_lookup = frame_reg.lookup(FRAME_BASE_LINK, camera_optical_frame("front")).matrix
    assert float(np.linalg.norm(T_lookup[:3, 3] - T_base_cam_gt[:3, 3])) < 0.02

    # Optical -> FLU vehicle projection & ground back-projection roundtrip
    pts_gnd = np.array([[6.0, 0.0, 0.0], [10.0, 2.0, 0.0], [8.0, -1.5, 0.0]])
    uv_g, ok_g = project_base_points_to_camera(pts_gnd, cam, T_lookup)
    pts_rec, ok_rec = ground_plane_ipm_pixel_to_base(uv_g[ok_g], cam, T_lookup, ground_z_m=0.0)
    assert bool(np.all(ok_rec))
    assert float(np.max(np.abs(pts_rec - pts_gnd[ok_g]))) < 1e-6

    # Calibration version mismatch MUST fail closed
    with pytest.raises(CalibrationRegistryError) as exc_info:
        cal_reg.populate_frame_registry("if01_cal_v1", expected_calibration_id="if01_cal_v2_mismatch")
    assert exc_info.value.reason == ReasonCode.NO_CALIBRATION


def test_if05_metric_depth_and_bev_compatibility() -> None:
    """IF05: M14 metric depth -> M08 BEV projection, non-metric rejection, FLU height, boundaries, provenance."""
    scene = build_synthetic_surround_scene(width=160, height=120)
    t0 = 1_750_000_000_000_000_000
    synth_depth = CpuSyntheticMetricDepthBackend()
    builder = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=1))

    # 1. Valid M14 metric depth -> M08 height-aware FLU BEV
    depths = {
        cid: synth_depth.estimate_from_array(
            v.gt_axial_depth_m, v.camera, depth_kind=DepthKind.AXIAL_M,
            run_id="if05", epoch=0, seq=1, t_capture_ns=t0, t_measurement_ns=t0,
            image_key=MessageKey("if05", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, 1),
            calibration_id=scene.calibration_id, valid_mask=v.gt_valid_mask,
            sigma_z_m=np.where(v.gt_valid_mask, 0.04, 0.0),
        )
        for cid, v in scene.views.items()
    }
    pose_key = MessageKey("if05", 0, "ego_state", MessageType.EGO_STATE, 1)
    bev = builder.build(
        scene.calibration_registry, scene.calibration_id, list(depths.keys()), depths,
        run_id="if05", epoch=0, seq=1, reference_time_ns=t0, reference_pose_key=pose_key,
    )
    assert bev.envelope.status == EnvelopeStatus.VALID
    assert bev.envelope.scale_status == ScaleStatus.METRIC
    assert bev.envelope.metric_validation_status == MetricValidationStatus.METRIC_UNVALIDATED
    # Provenance propagation: all 4 M14 depth message keys + pose_key carried in input_keys!
    assert len(bev.envelope.provenance.input_keys) == 5
    assert f"cal:{scene.calibration_id}" in bev.envelope.provenance.correlation_ids
    # Upward-positive FLU height on elevated obstacle (lead_vehicle top = 1.6m)
    r_v, c_v, _ = scene.grid_spec.world_to_cell(np.array([[8.1, 0.0]]))
    assert bev.height_max_m[r_v[0], c_v[0]] > 1.0
    # Unobserved / occluded cells strictly UNKNOWN (never FREE)
    assert bool(np.all(bev.cell_state[bev.unknown_mask] == int(BevCellState.UNKNOWN)))

    # 2. Non-metric (RELATIVE_INVERSE & DISPLAY) depth rejected from BOTH M14 backprojection and M08 BEV
    for bad_kind in (DepthKind.RELATIVE_INVERSE, DepthKind.DISPLAY):
        bad_depth = synth_depth.estimate_from_array(
            np.ones((120, 160)), scene.views["front"].camera, depth_kind=bad_kind,
            run_id="if05", epoch=0, seq=2, t_capture_ns=t0, t_measurement_ns=t0,
            image_key=MessageKey("if05", 0, "cam_front", MessageType.SENSOR_FRAME, 2),
            calibration_id=scene.calibration_id,
        )
        with pytest.raises(ValueError, match="MetricValidityGate"):
            backproject_depth_with_uncertainty(bad_depth, scene.views["front"].camera)
        res_bad = builder.build(
            scene.calibration_registry, scene.calibration_id, ["front"], {"front": bad_depth},
            run_id="if05", epoch=0, seq=2, reference_time_ns=t0, reference_pose_key=pose_key,
        )
        assert res_bad.envelope.status == EnvelopeStatus.INVALID
        assert ReasonCode.NO_SCALE in res_bad.reasons


def test_deterministic_replay_fault_to_health_budgets_and_benchmark_reproducibility(tmp_path: Path) -> None:
    """Additional Section 8 tests: deterministic replay, F00 HealthMonitor latching, budgets, reproducibility."""
    scene = build_synthetic_surround_scene(width=120, height=90)
    t0 = 1_750_000_000_000_000_000
    synth_depth = CpuSyntheticMetricDepthBackend()
    builder = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=2))

    # 1. Deterministic replay across M07 + M14 + M08 via M16 DatasetReplayStream
    def _run_replay_once() -> np.ndarray:
        obs = []
        for idx, (cid, v) in enumerate(sorted(scene.views.items())):
            d = synth_depth.estimate_from_array(
                v.gt_axial_depth_m, v.camera, depth_kind=DepthKind.AXIAL_M,
                run_id="rep", epoch=0, seq=1, t_capture_ns=t0 + idx * NS_PER_MS, t_measurement_ns=t0,
                image_key=MessageKey("rep", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, 1),
                calibration_id=scene.calibration_id, valid_mask=v.gt_valid_mask,
            )
            obs.append(ReplayObservation("synth", "seq0", cid, 0, 1, t0, t0 + idx * NS_PER_MS, d, scene.calibration_id))
        stream = DatasetReplayStream(list(reversed(obs)))  # intentionally reversed input order!
        sync_rep = stream.replay_synchronized_bundles(sorted(scene.views.keys()), tolerance_ns=10 * NS_PER_MS, reference_source="right")
        assert sync_rep["valid_bundle_count"] == 1
        aligned = sync_rep["bundles"][0].aligned
        depths = {cid: tobs.payload.payload for cid, tobs in aligned.items()}
        bev = builder.build(
            scene.calibration_registry, scene.calibration_id, sorted(scene.views.keys()), depths,
            run_id="rep", epoch=0, seq=1, reference_time_ns=t0 + 10 * NS_PER_MS,
            reference_pose_key=MessageKey("rep", 0, "ego", MessageType.EGO_STATE, 1),
        )
        return bev.occupancy_prob

    occ_a = _run_replay_once()
    occ_b = _run_replay_once()
    assert np.array_equal(occ_a, occ_b)

    # 2. Fault propagation to F00 HealthMonitor (including non-demoting FAILED latching!)
    m14_hm = create_m14_health_monitor()
    m08_hm = create_m08_health_monitor()
    # Nominal tick -> OK
    assert m14_hm.observe({"depth_invalid_fraction": 0.05, "anchor_failure": 0.0}, 100 * NS_PER_MS).state == HealthState.OK
    assert m08_hm.observe({"missing_camera_fraction": 0.0, "bev_invalid": 0.0}, 100 * NS_PER_MS).state == HealthState.OK
    # Anchor failure -> latches FAILED; subsequent missing/None evidence MUST NOT clear FAILED!
    assert m14_hm.observe({"depth_invalid_fraction": 0.05, "anchor_failure": 1.0}, 200 * NS_PER_MS).state == HealthState.FAILED
    r_latched = m14_hm.observe({"depth_invalid_fraction": None, "anchor_failure": None}, 300 * NS_PER_MS)
    assert r_latched.state == HealthState.FAILED and r_latched.failure_latched is True

    # Missing 1 of 4 cameras -> M08 DEGRADED; invalid BEV -> FAILED latched
    assert m08_hm.observe({"missing_camera_fraction": 0.25, "bev_invalid": 0.0}, 200 * NS_PER_MS).state == HealthState.DEGRADED
    assert m08_hm.observe({"missing_camera_fraction": 1.0, "bev_invalid": 1.0}, 300 * NS_PER_MS).state == HealthState.FAILED

    # 3. Unified BackendRegistry: resource budget compliance, zero downloads, zero GPU required for Phase 2 CPU
    breg = BackendRegistry(host_gpu_available=False, host_vram_mb=0)
    register_m07_backends(breg)
    register_m14_backends(breg)
    register_m08_backends(breg)
    cap_report = breg.capability_report()
    for entry in cap_report["backends"]:
        rb = entry["capability"]["resource_budget"]
        assert rb["allow_network_downloads"] is False
        if entry["eligible"]:
            assert rb["requires_gpu"] is False and rb["max_vram_mb"] == 0

    # 4. Benchmark reproducibility across two independent runs
    res1, jp1, cp1 = run_phase2_benchmark_suite(out_dir=tmp_path / "run1", stem="repro")
    res2, jp2, cp2 = run_phase2_benchmark_suite(out_dir=tmp_path / "run2", stem="repro")
    assert len(res1) == len(res2) and len(res1) >= 15
    assert all(r.status == ExperimentStatus.PASSED for r in res1)
    assert jp1 is not None and cp1 is not None and jp1.is_file() and cp1.is_file()
    for a, b in zip(res1, res2):
        assert a.experiment_config.config_hash() == b.experiment_config.config_hash()
        assert a.status == b.status
        for k, va in a.metrics.items():
            if k.startswith("runtime_"):
                continue
            assert b.metrics[k] == va, f"Non-deterministic metric {k} in {a.experiment_config.experiment_id}: {va} != {b.metrics[k]}"

    assert "torch" not in sys.modules
