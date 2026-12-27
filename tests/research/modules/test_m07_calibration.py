"""M07 Multi-Camera Calibration Unit, Synthetic Rig, Covariance NEES & Failure-Mode Tests."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pytest

from aether_adas.research.benchmarks import load_pre_registered_thresholds
from aether_adas.research.core import (
    CameraIntrinsics,
    DistortionModel,
    FRAME_BASE_LINK,
    FrameRegistry,
    R_BASE_CAM_IDEAL,
    ReasonCode,
    TransformEstimate,
    camera_optical_frame,
    quaternion_xyzw_to_rotation,
    rotation_to_quaternion_xyzw,
    se3_compose,
    se3_from_rt,
    se3_inv,
    se3_log,
    so3_exp,
    so3_log,
)
from aether_adas.research.modules.m07_calibration import (
    CalibratedCamera,
    CalibrationRegistry,
    CalibrationRegistryError,
    M07CalibrationModule,
    build_calibration_record,
    calibrate_extrinsic_to_reference,
    calibrate_intrinsics,
    calibrate_multi_camera_rig,
    checkerboard_points,
    compute_stereo_rectification,
    evaluate_reprojection,
    fit_clock_offset_ns,
    register_m07_backends,
    validate_calibration,
)
from aether_adas.research.runtime import BackendRegistry

ACTIVE_ROOT = Path(__file__).resolve().parents[3]
THRESHOLDS_PATH = ACTIVE_ROOT / "configs" / "research" / "m16_phase2_thresholds.json"


def _make_synthetic_camera(
    cam_id: str = "front",
    model: DistortionModel = DistortionModel.PINHOLE_RADTAN,
) -> CalibratedCamera:
    K = np.array([[680.0, 0.0, 640.0], [0.0, 675.0, 360.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    if model == DistortionModel.NONE:
        d = ()
    elif model == DistortionModel.PINHOLE_RADTAN:
        d = (-0.12, 0.04, 0.0005, -0.0004, -0.008)
    else:
        d = (-0.04, 0.008, -0.001, 0.0002)
    return CalibratedCamera(
        intrinsics=CameraIntrinsics(
            camera_id=cam_id, distortion_model=model, K=K, distortion_coeffs=d, width=1280, height=720
        )
    )


def _generate_intrinsic_views(
    cam: CalibratedCamera,
    seed: int = 11,
    n_views: int = 16,
    noise_px: float = 0.2,
) -> List[Tuple[np.ndarray, np.ndarray]]:
    rng = np.random.default_rng(seed)
    board = checkerboard_points(9, 6, 0.08)
    board_center = np.mean(board, axis=0)
    views: List[Tuple[np.ndarray, np.ndarray]] = []
    attempts = 0
    while len(views) < n_views and attempts < 2000:
        attempts += 1
        r = rng.uniform([-0.55, -0.55, -0.6], [0.55, 0.55, 0.6])
        R = so3_exp(r)
        z_t = rng.uniform(0.95, 2.1)
        t = np.array([rng.uniform(-0.75 * z_t, 0.75 * z_t), rng.uniform(-0.42 * z_t, 0.42 * z_t), z_t], dtype=np.float64)
        # Center board near t
        pts_cam = (board - board_center[None, :]) @ R.T + t[None, :]
        uv, ok = cam.project_points(pts_cam, check_image_bounds=True)
        if not bool(np.all(ok)):
            continue
        uv_noisy = uv + rng.normal(0.0, noise_px, size=uv.shape)
        if np.any(uv_noisy[:, 0] < 0) or np.any(uv_noisy[:, 0] >= cam.width - 1) or np.any(uv_noisy[:, 1] < 0) or np.any(uv_noisy[:, 1] >= cam.height - 1):
            continue
        # Shift board pose to original board coordinates (still Z=0)
        views.append((board, uv_noisy))
    assert len(views) == n_views
    return views


@pytest.mark.parametrize("model", [DistortionModel.PINHOLE_RADTAN, DistortionModel.FISHEYE_EQUIDISTANT])
def test_intrinsics_calibration_and_high_precision_ray_roundtrip(model: DistortionModel) -> None:
    th = load_pre_registered_thresholds(THRESHOLDS_PATH)["m07_calibration"]
    cam_gt = _make_synthetic_camera("front", model=model)
    views = _generate_intrinsic_views(cam_gt, seed=17, n_views=16, noise_px=0.2)

    cam_est, rep, diag = calibrate_intrinsics("front", 1280, 720, model, views)
    assert rep.within_limit
    assert rep.rmse_px <= th["nominal_reprojection_rmse_max_px"]
    fx_rel_err = abs(cam_est.K[0, 0] - cam_gt.K[0, 0]) / cam_gt.K[0, 0]
    pp_err = float(np.linalg.norm(cam_est.K[:2, 2] - cam_gt.K[:2, 2]))
    assert fx_rel_err <= th["nominal_focal_rel_error_max"]
    assert pp_err <= th["nominal_principal_point_error_max_px"]

    # High-precision ray roundtrip including image corners (fixes OpenCV 5-iter default)
    corners_uv = np.array([[40.0, 40.0], [1240.0, 40.0], [640.0, 360.0], [40.0, 680.0], [1240.0, 680.0]])
    rays, ok_r = cam_est.unproject_rays(corners_uv, normalize=True)
    assert bool(np.all(ok_r))
    uv_rt, ok_p = cam_est.project_points(rays)
    assert bool(np.all(ok_p))
    assert float(np.max(np.abs(uv_rt - corners_uv))) < 1e-4

    # Undistort returns explicit valid mask and zero-distortion rectified camera
    img = np.full((720, 1280, 3), 128, dtype=np.uint8)
    und, vmask, rect_cam = cam_est.undistort_image(img, alpha=0.0)
    assert und.shape == img.shape and vmask.dtype == bool and vmask.shape == (720, 1280)
    assert rect_cam.distortion_model == DistortionModel.NONE


def test_extrinsic_reference_frame_inversion_and_covariance_nees_consistency() -> None:
    th = load_pre_registered_thresholds(THRESHOLDS_PATH)["m07_calibration"]
    cam = _make_synthetic_camera("front_left", model=DistortionModel.PINHOLE_RADTAN)

    # True extrinsic in non-base reference frame 'calib_rig_ref', plus explicit T_base_ref
    R_ref_cam_gt = R_BASE_CAM_IDEAL @ so3_exp(np.array([0.05, -0.08, 0.12]))
    t_ref_cam_gt = np.array([0.45, 0.30, 0.20], dtype=np.float64)
    T_ref_cam_gt = se3_from_rt(R_ref_cam_gt, t_ref_cam_gt)
    T_cam_ref_gt = se3_inv(T_ref_cam_gt)

    R_base_ref_gt = so3_exp(np.array([0.01, -0.02, 0.03]))
    t_base_ref_gt = np.array([1.20, 0.0, 1.35], dtype=np.float64)
    T_base_ref_gt = se3_from_rt(R_base_ref_gt, t_base_ref_gt)
    T_base_cam_gt = se3_compose(T_base_ref_gt, T_ref_cam_gt)

    # Independent 3D non-coplanar target points visible in front of camera
    rng_pts = np.random.default_rng(2026)
    pts_cam_gt = np.column_stack(
        [
            rng_pts.uniform(-1.5, 1.5, size=80),
            rng_pts.uniform(-0.9, 0.9, size=80),
            rng_pts.uniform(2.0, 5.5, size=80),
        ]
    )
    uv_clean, ok = cam.project_points(pts_cam_gt, check_image_bounds=True)
    pts_cam_gt = pts_cam_gt[ok]
    uv_clean = uv_clean[ok]
    assert pts_cam_gt.shape[0] >= 40
    pts_ref_gt = pts_cam_gt @ T_ref_cam_gt[:3, :3].T + T_ref_cam_gt[:3, 3][None, :]

    # 1. Without T_base_ref: parent_frame MUST remain 'calib_rig_ref' (NEVER silently base_link!)
    res_ref = calibrate_extrinsic_to_reference(cam, "calib_rig_ref", pts_ref_gt, uv_clean)
    assert res_ref.transform.parent_frame == "calib_rig_ref"
    assert res_ref.reference_is_base_link is False
    T_est_ref = se3_from_rt(quaternion_xyzw_to_rotation(res_ref.transform.quaternion_xyzw), res_ref.transform.translation_m)
    assert float(np.max(np.abs(T_est_ref - T_ref_cam_gt))) < 1e-8

    # 2. With mismatched T_base_ref child_frame -> MUST fail closed
    bad_base_ref = TransformEstimate(
        parent_frame=FRAME_BASE_LINK,
        child_frame="wrong_ref_frame",
        quaternion_xyzw=rotation_to_quaternion_xyzw(R_base_ref_gt),
        translation_m=t_base_ref_gt,
    )
    with pytest.raises(ValueError, match="Frame mismatch"):
        calibrate_extrinsic_to_reference(cam, "calib_rig_ref", pts_ref_gt, uv_clean, T_base_ref=bad_base_ref)

    # 3. With verified T_base_ref + 40 Monte Carlo noisy trials: verify error & NEES covariance consistency!
    T_base_ref_te = TransformEstimate(
        parent_frame=FRAME_BASE_LINK,
        child_frame="calib_rig_ref",
        quaternion_xyzw=rotation_to_quaternion_xyzw(R_base_ref_gt),
        translation_m=t_base_ref_gt,
    )
    rng_mc = np.random.default_rng(77)
    nees_values: List[float] = []
    trans_errs: List[float] = []
    rot_errs_deg: List[float] = []
    noise_px = 0.5
    for _ in range(40):
        uv_noisy = uv_clean + rng_mc.normal(0.0, noise_px, size=uv_clean.shape)
        res = calibrate_extrinsic_to_reference(cam, "calib_rig_ref", pts_ref_gt, uv_noisy, T_base_ref=T_base_ref_te)
        assert res.observable and res.reference_is_base_link
        assert res.transform.parent_frame == FRAME_BASE_LINK
        assert res.transform.covariance6x6 is not None
        T_bc_est = se3_from_rt(quaternion_xyzw_to_rotation(res.transform.quaternion_xyzw), res.transform.translation_m)
        # Canonical left-parent error: T_true = Exp(dxi^) T_est => dxi = Log(T_true @ T_est^-1)
        dxi = se3_log(se3_compose(T_base_cam_gt, se3_inv(T_bc_est)))
        nees = float(dxi.T @ np.linalg.solve(res.transform.covariance6x6, dxi))
        nees_values.append(nees)
        trans_errs.append(float(np.linalg.norm(T_bc_est[:3, 3] - T_base_cam_gt[:3, 3])))
        rot_errs_deg.append(math.degrees(float(np.linalg.norm(so3_log(T_base_cam_gt[:3, :3].T @ T_bc_est[:3, :3])))))

    mean_nees = float(np.mean(nees_values))
    assert th["covariance_nees_mean_min"] <= mean_nees <= th["covariance_nees_mean_max"]
    assert float(np.mean(trans_errs)) <= th["nominal_translation_error_max_m"]
    assert float(np.mean(rot_errs_deg)) <= th["nominal_rotation_error_max_deg"]


def test_multi_camera_rig_ba_stereo_rectify_clock_registry_and_9_failure_checks(tmp_path: Path) -> None:
    th = load_pre_registered_thresholds(THRESHOLDS_PATH)["m07_calibration"]
    cam_l = _make_synthetic_camera("stereo_left", DistortionModel.PINHOLE_RADTAN)
    cam_r = _make_synthetic_camera("stereo_right", DistortionModel.PINHOLE_RADTAN)

    # Stereo baseline 0.54 m along FLU -y (left at y=+0.27, right at y=-0.27)
    T_base_l_gt = se3_from_rt(R_BASE_CAM_IDEAL, np.array([1.5, 0.27, 1.4]))
    T_base_r_gt = se3_from_rt(R_BASE_CAM_IDEAL @ so3_exp(np.array([0.005, -0.01, 0.008])), np.array([1.5, -0.27, 1.4]))

    board = checkerboard_points(8, 5, 0.12)
    board_c = np.mean(board, axis=0)
    rng = np.random.default_rng(42)
    obs: List[Tuple[str, str, np.ndarray, np.ndarray]] = []
    init_boards: Dict[str, np.ndarray] = {}
    for b_idx in range(5):
        bid = f"board_{b_idx}"
        R_br = R_BASE_CAM_IDEAL @ so3_exp(rng.uniform([-0.25, -0.25, -0.2], [0.25, 0.25, 0.2]))
        t_br = np.array([4.5 + 0.5 * b_idx, rng.uniform(-0.3, 0.3), 1.3 + rng.uniform(-0.15, 0.15)])
        T_base_board_gt = se3_from_rt(R_br, t_br - R_br @ board_c)
        pts_base = board @ T_base_board_gt[:3, :3].T + T_base_board_gt[:3, 3][None, :]
        for cid, cam, T_bc_gt in (("stereo_left", cam_l, T_base_l_gt), ("stereo_right", cam_r, T_base_r_gt)):
            T_cb = se3_inv(T_bc_gt)
            pts_cam = pts_base @ T_cb[:3, :3].T + T_cb[:3, 3][None, :]
            uv, ok = cam.project_points(pts_cam, check_image_bounds=True)
            assert bool(np.all(ok))
            obs.append((cid, bid, board, uv + rng.normal(0.0, 0.25, size=uv.shape)))
        # Perturbed initial board guess
        init_boards[bid] = se3_compose(
            se3_from_rt(so3_exp(rng.normal(0.0, 0.02, 3)), rng.normal(0.0, 0.03, 3)), T_base_board_gt
        )

    init_cams = {
        "stereo_left": T_base_l_gt,
        "stereo_right": se3_compose(se3_from_rt(so3_exp(np.array([0.02, -0.02, 0.02])), np.array([0.03, -0.02, 0.01])), T_base_r_gt),
    }
    ext_res, overall_rep, diag = calibrate_multi_camera_rig(
        {"stereo_left": cam_l, "stereo_right": cam_r},
        obs,
        anchor_camera_id="stereo_left",
        reference_frame_id=FRAME_BASE_LINK,
        initial_T_ref_cam=init_cams,
        initial_T_ref_board=init_boards,
    )
    assert diag["observable"] is True
    assert overall_rep.rmse_px <= th["nominal_reprojection_rmse_max_px"]
    T_r_est = se3_from_rt(
        quaternion_xyzw_to_rotation(ext_res["stereo_right"].transform.quaternion_xyzw),
        ext_res["stereo_right"].transform.translation_m,
    )
    assert float(np.linalg.norm(T_r_est[:3, 3] - T_base_r_gt[:3, 3])) <= th["nominal_translation_error_max_m"]
    assert math.degrees(float(np.linalg.norm(so3_log(T_base_r_gt[:3, :3].T @ T_r_est[:3, :3])))) <= th["nominal_rotation_error_max_deg"]

    # Stereo rectification
    rect = compute_stereo_rectification(cam_l, cam_r, ext_res["stereo_left"].transform, ext_res["stereo_right"].transform)
    assert abs(rect.baseline_m - 0.54) < 0.02
    assert rect.rectified_left.distortion_model == DistortionModel.NONE

    # Exact int64 ns clock calibration on realistic 1.7e18 epoch
    t0_s = 1_750_000_000_000_000_000
    sensor_ts = [t0_s + i * 100_000_000 for i in range(25)]
    # True +20 ppm drift and +15 ms offset
    canon_ts = [t0_s + 15_000_000 + int(round((t - t0_s) * (1.0 + 20e-6))) for t in sensor_ts]
    clock_model, cdiag = fit_clock_offset_ns("cam_stereo_clk", sensor_ts, canon_ts)
    assert abs(clock_model.drift_ppm - 20.0) < 1e-3
    assert abs((clock_model.to_canonical_ns(t0_s) - t0_s) - 15_000_000) <= 2
    assert abs(clock_model.to_canonical_ns(sensor_ts[-1]) - canon_ts[-1]) <= 2

    # Build F00 Calibration, schema-validated JSON save/load, FrameRegistry bridge & version mismatch rejection
    cal = build_calibration_record(
        rig_id="aether_stereo_rig",
        calibration_id="cal_v2_20261209",
        cameras=(cam_l, cam_r),
        extrinsics=(ext_res["stereo_left"].transform, ext_res["stereo_right"].transform),
        clock_models=(clock_model,),
        valid_from_ns=t0_s,
        source_method="m07_synthetic_ba",
        report_metadata={"overall_rmse_px": overall_rep.rmse_px, "clock_rms_ns": cdiag["rms_ns"]},
    )
    val_ok = validate_calibration(
        cal,
        expected_calibration_id="cal_v2_20261209",
        required_camera_ids=("stereo_left", "stereo_right"),
        expected_parent_frame=FRAME_BASE_LINK,
        extrinsic_results=ext_res,
    )
    assert val_ok.valid is True and all(val_ok.checks_passed.values())

    reg = CalibrationRegistry()
    reg.register(cal)
    out_json = tmp_path / "cal_v2.json"
    reg.save_json("cal_v2_20261209", out_json)

    reg2 = CalibrationRegistry()
    cal_loaded = reg2.load_json(out_json)
    assert cal_loaded.calibration_id == "cal_v2_20261209"
    freg = reg2.populate_frame_registry("cal_v2_20261209")
    T_lr = freg.lookup(camera_optical_frame("stereo_left"), camera_optical_frame("stereo_right"))
    assert abs(float(np.linalg.norm(T_lr.matrix[:3, 3])) - 0.54) < 0.02

    # Negative validation checks: version mismatch, missing extrinsic, frame mismatch, degenerate views
    with pytest.raises(CalibrationRegistryError):
        reg2.get("cal_v2_20261209", expected_calibration_id="cal_v99_wrong")
    val_ver = validate_calibration(cal, expected_calibration_id="cal_v99_wrong")
    assert not val_ver.valid and not val_ver.checks_passed["calibration_version_mismatch"]
    val_frame = validate_calibration(cal, expected_parent_frame="wrong_parent")
    assert not val_frame.valid and not val_frame.checks_passed["frame_mismatch"]
    cal_missing_ext = build_calibration_record(
        rig_id="r",
        calibration_id="cal_missing_ext",
        cameras=(cam_l, cam_r),
        extrinsics=(ext_res["stereo_left"].transform,),
        clock_models=(),
        valid_from_ns=t0_s,
        source_method="test",
        report_metadata={},
    )
    val_miss = validate_calibration(cal_missing_ext)
    assert not val_miss.valid and not val_miss.checks_passed["missing_extrinsics"]

    # Degenerate identical views MUST be rejected by calibrate_intrinsics
    v_single = _generate_intrinsic_views(cam_l, seed=5, n_views=1, noise_px=0.0)[0]
    with pytest.raises(ValueError, match="diversity"):
        calibrate_intrinsics("stereo_left", 1280, 720, DistortionModel.PINHOLE_RADTAN, [v_single] * 6)

    # Non-Z==0 board MUST be rejected by calibrate_intrinsics
    b_nonplanar = v_single[0].copy()
    b_nonplanar[:, 2] = 0.05
    with pytest.raises(ValueError, match="Z == 0"):
        calibrate_intrinsics("stereo_left", 1280, 720, DistortionModel.PINHOLE_RADTAN, [(b_nonplanar, v_single[1])] * 6)

    # BackendRegistry integration & CPU-only check
    breg = BackendRegistry(host_gpu_available=False, host_vram_mb=0)
    register_m07_backends(breg)
    mod = breg.create(M07CalibrationModule.MODULE_ID, M07CalibrationModule.BACKEND_NAME)
    assert mod.capability().requires_gpu is False
    assert "torch" not in sys.modules
