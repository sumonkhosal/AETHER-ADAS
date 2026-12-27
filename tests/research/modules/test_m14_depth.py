"""M14 Metric Depth Foundation Unit, Anchoring, Uncertainty & Failure-Mode Tests."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List

import numpy as np
import pytest

from aether_adas.research.benchmarks import load_pre_registered_thresholds
from aether_adas.research.core import (
    CameraIntrinsics,
    DepthKind,
    DistortionModel,
    EnvelopeStatus,
    EvaluationTier,
    FRAME_BASE_LINK,
    MessageKey,
    MessageType,
    MetricValidationStatus,
    Provenance,
    R_BASE_CAM_IDEAL,
    ReasonCode,
    ScaleStatus,
    se3_from_rt,
    se3_inv,
)
from aether_adas.research.modules.m07_calibration import CalibratedCamera
from aether_adas.research.modules.m14_depth import (
    AnchorFitConfig,
    CpuAnchoredDepthBackend,
    CpuStereoSgbmDepthBackend,
    CpuSyntheticMetricDepthBackend,
    LEGACY_CUDA_FP16_ISSUE_NOTE,
    backproject_depth_with_uncertainty,
    convert_metric_depth_representation,
    disparity_to_metric_depth,
    estimate_scale_shift_anchored_depth,
    inspect_depth_quality,
    project_metric_points_to_depth,
    register_m14_backends,
    validate_depth_camera,
)
from aether_adas.research.runtime import BackendRegistry, BackendUnavailableError

ACTIVE_ROOT = Path(__file__).resolve().parents[3]
THRESHOLDS_PATH = ACTIVE_ROOT / "configs" / "research" / "m16_phase2_thresholds.json"


def _cam(model: DistortionModel = DistortionModel.NONE, w: int = 160, h: int = 120) -> CalibratedCamera:
    K = np.array([[120.0, 0.0, w / 2.0], [0.0, 120.0, h / 2.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    d = () if model == DistortionModel.NONE else ((-0.08, 0.02, 0.0, 0.0, 0.0) if model == DistortionModel.PINHOLE_RADTAN else (-0.04, 0.01, 0.0, 0.0))
    return CalibratedCamera(CameraIntrinsics("front", model, K, d, w, h))


def _img_key(seq: int = 1) -> MessageKey:
    return MessageKey("run_m14", 0, "cam_front", MessageType.SENSOR_FRAME, seq)


def test_skew_bug_fix_camera_model_gate_and_depth_representation_conversions() -> None:
    # 1. Explicit K[0,1] skew MUST be rejected (fixes M14 v0.2.0 K[1,0]-only bug!)
    K_skew = np.array([[120.0, 15.0, 80.0], [0.0, 120.0, 60.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    with pytest.raises(ValueError, match="skew"):
        CameraIntrinsics("front", DistortionModel.NONE, K_skew, (), 160, 120)

    # 2. Supported models: NONE and PINHOLE_RADTAN pass; FISHEYE_EQUIDISTANT rejected in M14
    cam_none = validate_depth_camera(_cam(DistortionModel.NONE))
    cam_radtan = validate_depth_camera(_cam(DistortionModel.PINHOLE_RADTAN))
    assert cam_none.camera_id == "front" and cam_radtan.camera_id == "front"
    with pytest.raises(ValueError, match="Unsupported camera distortion model"):
        validate_depth_camera(_cam(DistortionModel.FISHEYE_EQUIDISTANT))

    # 3. Explicit AXIAL_M <-> RANGE_M <-> INVERSE_M conversions (not interchangeable!)
    h, w = 120, 160
    yy, xx = np.meshgrid(np.arange(h, dtype=np.float64), np.arange(w, dtype=np.float64), indexing="ij")
    z_gt = 4.0 + 16.0 * (1.0 - yy / h) + 2.0 * np.sin(xx / 30.0)
    sig_gt = 0.02 * z_gt
    t0 = 1_750_000_000_000_000_000

    synth = CpuSyntheticMetricDepthBackend()
    d_axial = synth.estimate_from_array(
        z_gt, cam_radtan, depth_kind=DepthKind.AXIAL_M, run_id="run_m14", epoch=0, seq=1,
        t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(1), calibration_id="cal_1", sigma_z_m=sig_gt
    )
    assert d_axial.envelope.metric_validation_status == MetricValidationStatus.METRIC_UNVALIDATED

    d_range = convert_metric_depth_representation(d_axial, DepthKind.RANGE_M, camera=cam_radtan)
    assert d_range.depth_kind == DepthKind.RANGE_M
    # Off-axis Euclidean range MUST strictly exceed axial depth Z
    assert float(np.mean(d_range.values - d_axial.values)) > 0.5
    d_axial_rt = convert_metric_depth_representation(d_range, DepthKind.AXIAL_M, camera=cam_radtan)
    assert float(np.max(np.abs(d_axial_rt.values - d_axial.values))) < 1e-10
    assert float(np.max(np.abs(d_axial_rt.sigma_z_m - d_axial.sigma_z_m))) < 1e-10

    d_inv = convert_metric_depth_representation(d_axial, DepthKind.INVERSE_M)
    d_axial_rt2 = convert_metric_depth_representation(d_inv, DepthKind.AXIAL_M)
    assert float(np.max(np.abs(d_axial_rt2.values - d_axial.values))) < 1e-12

    # 4. Relative & display depth MUST NEVER convert directly to metric or backproject!
    d_rel = synth.estimate_from_array(
        1.0 / z_gt, cam_none, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="run_m14", epoch=0, seq=2,
        t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(2), calibration_id="cal_1"
    )
    assert d_rel.envelope.scale_status == ScaleStatus.RELATIVE
    assert d_rel.envelope.metric_validation_status == MetricValidationStatus.RELATIVE_SCALE
    with pytest.raises(ValueError, match="calibrated metric anchoring"):
        convert_metric_depth_representation(d_rel, DepthKind.AXIAL_M, camera=cam_none)
    with pytest.raises(ValueError, match="MetricValidityGate"):
        backproject_depth_with_uncertainty(d_rel, cam_none)


def test_robust_anchoring_outliers_uncertainty_calibration_and_degenerate_rejection() -> None:
    th = load_pre_registered_thresholds(THRESHOLDS_PATH)["m14_metric_depth"]
    cam = _cam(DistortionModel.NONE, w=160, h=120)
    h, w = 120, 160
    yy, xx = np.meshgrid(np.arange(h, dtype=np.float64), np.arange(w, dtype=np.float64), indexing="ij")
    z_gt = 4.0 + 22.0 * (1.0 - yy / h) + 2.5 * np.cos(xx / 25.0)
    # True inverse affine relation: 1/Z = a_true * r + b_true  => r = (1/Z - b_true) / a_true
    a_true, b_true = 0.45, 0.015
    r_clean = (1.0 / z_gt - b_true) / a_true
    t0 = 1_750_000_000_000_000_000

    synth = CpuSyntheticMetricDepthBackend()
    anchored_be = CpuAnchoredDepthBackend(AnchorFitConfig(seed=14))

    # 1. Multi-seed noisy + 10% FAR-RANGE HIGH-LEVERAGE OUTLIERS (79.0 m) — verifies RANSAC fix!
    abs_rels: List[float] = []
    rmses: List[float] = []
    scales: List[float] = []
    cov1_list: List[float] = []
    cov2_list: List[float] = []
    for seed in (10, 11, 12, 13, 14):
        rng = np.random.default_rng(seed)
        r_noisy = r_clean + rng.normal(0.0, 0.0025, size=(h, w))
        d_rel = synth.estimate_from_array(
            r_noisy, cam, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="run_m14", epoch=0, seq=seed,
            t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(seed), calibration_id="cal_1"
        )
        # 3% sparse metric anchors with 1.5% Gaussian noise + 10% corrupted to 79.0 m high-leverage outliers
        anc_mask = rng.random((h, w)) < 0.03
        anc_z = np.zeros((h, w), dtype=np.float64)
        anc_sig = np.zeros((h, w), dtype=np.float64)
        anc_sig[anc_mask] = 0.015 * z_gt[anc_mask]
        anc_z[anc_mask] = z_gt[anc_mask] + rng.normal(0.0, anc_sig[anc_mask])
        idx_r, idx_c = np.nonzero(anc_mask)
        n_out = max(1, int(0.10 * idx_r.size))
        out_sel = rng.choice(idx_r.size, size=n_out, replace=False)
        anc_z[idx_r[out_sel], idx_c[out_sel]] = 79.0  # Extreme far-range high-leverage corruption!

        d_anc = synth.estimate_from_array(
            anc_z, cam, depth_kind=DepthKind.AXIAL_M, run_id="run_m14", epoch=0, seq=seed + 100,
            t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(seed), calibration_id="cal_1",
            valid_mask=anc_mask, sigma_z_m=anc_sig
        )
        res = anchored_be.anchor(d_rel, d_anc)
        assert res.ok is True, f"Failed on seed {seed}: {res.detail}"
        est = res.depth_estimate
        assert est.envelope.metric_validation_status == MetricValidationStatus.METRIC_UNVALIDATED
        eval_mask = est.valid_mask & (~anc_mask)
        assert float(np.mean(est.valid_mask)) >= th["nominal_valid_pixel_coverage_min"]
        err = np.abs(est.values[eval_mask] - z_gt[eval_mask])
        abs_rels.append(float(np.mean(err / z_gt[eval_mask])))
        rmses.append(float(np.sqrt(np.mean(err * err))))
        scales.append(float(np.median(est.values[eval_mask] / z_gt[eval_mask])))
        zscore = err / np.maximum(1e-9, est.sigma_z_m[eval_mask])
        cov1_list.append(float(np.mean(zscore <= 1.0)))
        cov2_list.append(float(np.mean(zscore <= 2.0)))

    assert float(np.mean(abs_rels)) <= th["nominal_abs_rel_max"]
    assert float(np.mean(rmses)) <= th["nominal_rmse_max_m"]
    assert abs(float(np.mean(scales)) - 1.0) <= th["nominal_scale_bias_max"]
    assert float(np.std(scales)) <= th["nominal_scale_stability_std_max"]
    assert th["uncertainty_1sigma_coverage_min"] <= float(np.mean(cov1_list)) <= th["uncertainty_1sigma_coverage_max"]
    assert float(np.mean(cov2_list)) >= th["uncertainty_2sigma_coverage_min"]

    # 2. Back-projection into base_link FLU with 3x3 covariance & zero-error check on clean depth
    T_base_cam = se3_from_rt(R_BASE_CAM_IDEAL, np.array([1.5, 0.0, 1.4]))
    d_clean = synth.estimate_from_array(
        z_gt, cam, depth_kind=DepthKind.AXIAL_M, run_id="run_m14", epoch=0, seq=99,
        t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(99), calibration_id="cal_1",
        sigma_z_m=0.05 * np.ones_like(z_gt)
    )
    pc = backproject_depth_with_uncertainty(
        d_clean, cam, T_target_cam=T_base_cam, target_frame_id=FRAME_BASE_LINK, expected_calibration_id="cal_1", stride=4
    )
    assert pc.points_m.shape[0] > 0 and pc.point_covariances_3x3 is not None
    # Reproject backprojected base_link points back into camera -> exact recovery
    T_cb = se3_inv(T_base_cam)
    pts_cam_rt = pc.points_m @ T_cb[:3, :3].T + T_cb[:3, 3][None, :]
    uv_rt, ok_rt = cam.project_points(pts_cam_rt)
    assert bool(np.all(ok_rt)) and float(np.max(np.abs(uv_rt - pc.uv_px))) < 1e-10

    # 3. Degenerate anchoring cases MUST all fail closed (100% rejection)
    d_rel_ok = synth.estimate_from_array(
        r_clean, cam, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="run_m14", epoch=0, seq=200,
        t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(200), calibration_id="cal_1"
    )
    # 3a. Wrong polarity (-r)
    d_rel_neg = synth.estimate_from_array(
        -r_clean, cam, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="run_m14", epoch=0, seq=201,
        t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(201), calibration_id="cal_1"
    )
    # 3b. Flat unobservable depth
    d_rel_flat = synth.estimate_from_array(
        np.ones((h, w)), cam, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="run_m14", epoch=0, seq=202,
        t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(202), calibration_id="cal_1"
    )
    # 3c. Insufficient anchors (5 pixels)
    m_few = np.zeros((h, w), dtype=bool)
    m_few[10:15, 10] = True
    d_anc_few = synth.estimate_from_array(
        z_gt, cam, depth_kind=DepthKind.AXIAL_M, run_id="run_m14", epoch=0, seq=203,
        t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(203), calibration_id="cal_1", valid_mask=m_few
    )
    # 3d. Bad timestamp skew (50 ms > 20 ms)
    d_anc_skew = synth.estimate_from_array(
        z_gt, cam, depth_kind=DepthKind.AXIAL_M, run_id="run_m14", epoch=0, seq=204,
        t_capture_ns=t0 + 50_000_000, t_measurement_ns=t0 + 50_000_000, image_key=_img_key(204), calibration_id="cal_1"
    )
    for bad_res in (
        estimate_scale_shift_anchored_depth(d_rel_neg, d_clean),
        estimate_scale_shift_anchored_depth(d_rel_flat, d_clean),
        estimate_scale_shift_anchored_depth(d_rel_ok, d_anc_few),
        estimate_scale_shift_anchored_depth(d_rel_ok, d_anc_skew),
    ):
        assert bad_res.ok is False
        assert bad_res.depth_estimate.envelope.status == EnvelopeStatus.INVALID
        assert bad_res.depth_estimate.envelope.metric_validation_status == MetricValidationStatus.INVALID_OBSERVATION


def test_invalid_depth_detection_stereo_cx_correction_nan_ts_rejection_and_backends() -> None:
    cam = _cam(DistortionModel.NONE, w=120, h=80)
    t0 = 1_750_000_000_000_000_000

    # 1. Invalid depth scrubbing: NaN, Inf, -Inf, 0, -3.0, > 80m -> 100% detected
    raw = np.full((80, 120), 10.0, dtype=np.float64)
    raw[0, 0] = np.nan
    raw[0, 1] = np.inf
    raw[0, 2] = -np.inf
    raw[0, 3] = 0.0
    raw[0, 4] = -3.0
    raw[0, 5] = 120.0
    _, clean_mask, qdiag = inspect_depth_quality(raw, depth_kind=DepthKind.AXIAL_M, min_depth_m=0.2, max_depth_m=80.0)
    assert qdiag.non_finite_pixels == 3
    assert qdiag.non_positive_pixels == 2
    assert qdiag.out_of_range_pixels == 1
    assert qdiag.invalid_pixels == 6 and int(np.sum(~clean_mask)) == 6

    # 2. FitConfig rejects NaN (fixes M14 v0.2.0 min(0.01, nan) bug)
    with pytest.raises(ValueError, match="finite"):
        AnchorFitConfig(max_range_m=float("nan"))

    # 3. project_metric_points_to_depth rejects float/NaN timestamps (fixes M14 NaN skew bypass!)
    prov = Provenance("M14", "lidar_proj", "0.3.0", "local", "cfg", synthetic=True, evaluation_tier=EvaluationTier.SYNTHETIC)
    with pytest.raises(TypeError):
        project_metric_points_to_depth(
            np.array([[0.0, 0.0, 5.0]]), cam, np.eye(4),
            sensor_timestamp_ns=float("nan"),  # type: ignore[arg-type]
            image_timestamp_ns=t0, run_id="r", epoch=0, source_id="lidar", seq=1,
            image_key=_img_key(1), provenance=prov, calibration_id="cal_1"
        )

    # 4. Disparity with unequal cx_left != cx_right
    disp = np.full((80, 120), 12.0, dtype=np.float64)
    d_st = disparity_to_metric_depth(
        disp, cam, baseline_m=0.5, right_cx_px=58.0,  # cx_l=60 -> d_corr = 12 - 2 = 10 -> Z = 120*0.5/10 = 6.0 m
        run_id="r", epoch=0, source_id="stereo", seq=1, t_capture_ns=t0, t_measurement_ns=t0,
        image_key=_img_key(1), provenance=prov, calibration_id="cal_1"
    )
    assert float(np.max(np.abs(d_st.values - 6.0))) < 1e-12

    # 5. CPU StereoSGBM synthetic textured shift test (positive disparity d = u_L - u_R = +10 px -> Z = 120*0.5/10 = 6.0 m)
    rng = np.random.default_rng(7)
    base_tex = rng.integers(20, 235, size=(80, 140), dtype=np.uint8)
    left_img = base_tex[:, 10:130]
    right_img = base_tex[:, 20:140]
    sgbm = CpuStereoSgbmDepthBackend(num_disparities=32, block_size=5)
    d_sgbm = sgbm.estimate_stereo(
        left_img, right_img, cam, baseline_m=0.5, run_id="r", epoch=0, seq=2,
        t_capture_ns=t0, t_measurement_ns=t0, image_key=_img_key(2), calibration_id="cal_1"
    )
    assert np.any(d_sgbm.valid_mask)
    assert abs(float(np.median(d_sgbm.values[d_sgbm.valid_mask])) - 6.0) < 0.25

    # 6. BackendRegistry: CPU backends eligible; neural backends explicitly UNAVAILABLE on core-cpu
    breg = BackendRegistry(host_gpu_available=False, host_vram_mb=0)
    register_m14_backends(breg)
    assert breg.is_eligible("M14_metric_depth_foundation", "m14_cpu_synthetic_depth")[0] is True
    assert breg.is_eligible("M14_metric_depth_foundation", "m14_cpu_anchored_depth")[0] is True
    assert breg.is_eligible("M14_metric_depth_foundation", "m14_depth_anything_v2")[0] is False
    assert breg.is_eligible("M14_metric_depth_foundation", "m14_metric3d_v2")[0] is False
    with pytest.raises(BackendUnavailableError):
        breg.create("M14_metric_depth_foundation", "m14_depth_anything_v2")
    assert "use_fp16=False" in LEGACY_CUDA_FP16_ISSUE_NOTE
    assert "torch" not in sys.modules
