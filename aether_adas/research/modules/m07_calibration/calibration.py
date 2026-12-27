"""
AETHER ADAS 2.0 — M07 Calibration Solvers, Extrinsic Inversion, Covariance & Validation.

Reconciles all defects identified in M07 handover v0.1.1:
1. Strict Z==0 planarity, unique-point, and view-diversity checks in calibrate_intrinsics().
2. SQPnP + cheirality-safe LM extrinsic estimation retaining exact raw (rvec, tvec) prior to
   F00 inverse_rodrigues_to_left_se3_covariance conversion.
3. Explicit reference_frame_id verification: NEVER assumes calibration reference == base_link
   unless explicitly established via a verified T_base_ref transform.
4. Column-equilibrated single-SVD covariance with cond(J) <= 1e6 gate and exact symmetrization.
5. Exact int64 nanosecond clock offset regression avoiding float64 epoch truncation.
6. Comprehensive 9-check calibration validator & stereo rectification.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import deque
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import cv2
import numpy as np
from scipy.optimize import least_squares

from ...core.contracts import Calibration, CameraIntrinsics, TransformEstimate
from ...core.covariance import (
    compose_pose_covariance,
    inspect_covariance,
    inverse_rodrigues_to_left_se3_covariance,
    validate_covariance,
)
from ...core.geometry import (
    FRAME_BASE_LINK,
    camera_optical_frame,
    quaternion_xyzw_to_rotation,
    rotation_to_quaternion_xyzw,
    se3_compose,
    se3_from_rt,
    se3_inv,
    so3_exp,
    so3_log,
    validate_intrinsics_matrix,
    validate_se3,
)
from ...core.time_sync import ClockOffsetModel, delta_ns, validate_timestamp_ns
from ...core.types import (
    ClockDomain,
    DistortionModel,
    ReasonCode,
    TimeQuality,
    readonly_array,
    validate_finite_float,
    validate_non_bool_int,
    validate_nonempty_str,
)
from .models import (
    CalibratedCamera,
    CalibrationValidationReport,
    ExtrinsicCalibrationResult,
    ReprojectionReport,
    StereoRectificationResult,
    _check_2d_points,
)


def checkerboard_points(cols: int, rows: int, square_m: float) -> np.ndarray:
    """Generate exact Z=0 planar checkerboard corners (cols*rows, 3) in meters."""
    c = validate_non_bool_int(cols, "cols", min_value=2)
    r = validate_non_bool_int(rows, "rows", min_value=2)
    sq = validate_finite_float(square_m, "square_m", strictly_positive=True)
    grid = np.mgrid[0:c, 0:r].T.reshape(-1, 2).astype(np.float64) * sq
    pts = np.concatenate([grid, np.zeros((grid.shape[0], 1), dtype=np.float64)], axis=1)
    pts.flags.writeable = False
    return pts


def _validate_correspondences(
    obj_pts: np.ndarray,
    img_pts: np.ndarray,
    *,
    width: int,
    height: int,
    min_points: int = 6,
    require_z_zero: bool = False,
) -> Tuple[np.ndarray, np.ndarray]:
    x = _check_2d_points(obj_pts, 3, "obj_pts")
    u = _check_2d_points(img_pts, 2, "img_pts")
    if x.shape[0] != u.shape[0]:
        raise ValueError(f"Point count mismatch: obj_pts={x.shape[0]} vs img_pts={u.shape[0]}")
    if x.shape[0] < min_points:
        raise ValueError(f"Insufficient calibration observations: {x.shape[0]} < {min_points}")
    # Reject duplicate 3D points (prevents inflated rank/count)
    unique_x = np.unique(np.round(x, decimals=9), axis=0)
    if unique_x.shape[0] < min_points:
        raise ValueError(f"Degenerate duplicate calibration points: only {unique_x.shape[0]} unique")
    if require_z_zero and float(np.max(np.abs(x[:, 2]))) > 1e-9:
        raise ValueError("Planar intrinsic calibration targets must lie on Z == 0")
    xc = x - np.mean(x, axis=0, keepdims=True)
    s_vals = np.linalg.svd(xc, compute_uv=False)
    if s_vals[0] <= 1e-9 or (s_vals[1] / s_vals[0]) < 1e-4:
        raise ValueError("Degenerate collinear 3D calibration target geometry")
    uc = u - np.mean(u, axis=0, keepdims=True)
    su = np.linalg.svd(uc, compute_uv=False)
    if su[0] <= 1e-6 or (su[1] / su[0]) < 1e-4:
        raise ValueError("Degenerate collinear 2D image observations")
    if np.any(u[:, 0] < -0.5) or np.any(u[:, 0] >= width - 0.5) or np.any(u[:, 1] < -0.5) or np.any(u[:, 1] >= height - 0.5):
        raise ValueError("Observed calibration pixel coordinates fall outside image bounds")
    return x, u


def _equilibrated_svd_covariance(
    jac: np.ndarray,
    residuals: np.ndarray,
    *,
    max_cond: float = 1e6,
) -> Tuple[Optional[np.ndarray], float, int, bool, str]:
    """
    Column-equilibrated single-SVD Gauss-Newton covariance estimator:
        J_scaled = J @ D^-1,   (J^T J)^-1 = D^-1 V S^-2 V^T D^-1
    Symmetrizes explicitly and rejects ill-conditioned (cond > max_cond) or rank-deficient fits.
    """
    m, n = jac.shape
    if m <= n or n == 0:
        return None, math.inf, 0, False, "insufficient_dof"
    if not np.all(np.isfinite(jac)) or not np.all(np.isfinite(residuals)):
        return None, math.inf, 0, False, "non_finite_jacobian"

    col_norms = np.linalg.norm(jac, axis=0)
    if np.any(col_norms <= 1e-12):
        return None, math.inf, int(np.sum(col_norms > 1e-12)), False, "zero_sensitivity_parameter"

    inv_scale = 1.0 / col_norms
    J_eq = jac * inv_scale[None, :]
    _, s, vt = np.linalg.svd(J_eq, full_matrices=False)
    tol = max(m, n) * np.finfo(np.float64).eps * s[0]
    rank = int(np.sum(s > tol))
    if rank < n or s[-1] <= 0.0:
        return None, math.inf, rank, False, "unobservable_rank_deficient"

    cond = float(s[0] / s[-1])
    if not math.isfinite(cond) or cond > max_cond:
        return None, cond, rank, False, f"ill_conditioned:cond={cond:.2e}>{max_cond:.2e}"

    sse = float(np.dot(residuals, residuals))
    sigma2 = sse / float(m - n)
    if sigma2 <= 1e-24:
        # Zero-noise fit: report observable geometry, explicit zero-noise diagnostic (do not pretend calibrated noise!)
        cov_zero = np.zeros((n, n), dtype=np.float64)
        cov_zero.flags.writeable = False
        return cov_zero, cond, rank, True, "noiseless_fit_zero_residual"

    W = (vt.T / s[None, :]) * inv_scale[:, None]
    cov = sigma2 * (W @ W.T)
    cov = 0.5 * (cov + cov.T)
    cov = validate_covariance(cov, dim=n, allow_clip=True, name="gn_covariance")
    return cov, cond, rank, True, "local_linearized_iid_pixel_noise"


def evaluate_reprojection(
    camera: CalibratedCamera,
    T_ref_cam: np.ndarray,
    points_ref: np.ndarray,
    observed_uv: np.ndarray,
    *,
    limit_px: float = 1.5,
) -> ReprojectionReport:
    """
    Evaluate 2D reprojection residuals using canonical F00 T_ref_cam (camera -> reference).
    Inverts T_ref_cam internally to transform reference points into camera optical frame.
    """
    T_rc = validate_se3(T_ref_cam, name="T_ref_cam")
    pts_ref = _check_2d_points(points_ref, 3, "points_ref")
    uv_obs = _check_2d_points(observed_uv, 2, "observed_uv")
    if pts_ref.shape[0] != uv_obs.shape[0] or pts_ref.shape[0] == 0:
        raise ValueError("points_ref and observed_uv must be non-empty and equal length")
    lim = validate_finite_float(limit_px, "limit_px", strictly_positive=True)

    T_cr = se3_inv(T_rc)
    pts_cam = pts_ref @ T_cr[:3, :3].T + T_cr[:3, 3][None, :]
    uv_proj, valid = camera.project_points(pts_cam)
    invalid_cnt = int(np.sum(~valid))
    if not np.any(valid):
        return ReprojectionReport(
            count=0,
            rmse_px=math.inf,
            median_px=math.inf,
            p95_px=math.inf,
            max_px=math.inf,
            limit_px=lim,
            within_limit=False,
            invalid_projection_count=invalid_cnt,
            metric_certified=False,
        )
    errs = np.linalg.norm(uv_proj[valid] - uv_obs[valid], axis=1)
    rmse = float(np.sqrt(np.mean(errs * errs)))
    return ReprojectionReport(
        count=int(errs.size),
        rmse_px=rmse,
        median_px=float(np.median(errs)),
        p95_px=float(np.percentile(errs, 95.0)),
        max_px=float(np.max(errs)),
        limit_px=lim,
        within_limit=(invalid_cnt == 0 and rmse <= lim),
        invalid_projection_count=invalid_cnt,
        metric_certified=False,
    )


def calibrate_intrinsics(
    camera_id: str,
    width: int,
    height: int,
    distortion_model: DistortionModel,
    views: Sequence[Tuple[np.ndarray, np.ndarray]],
    *,
    min_views: int = 5,
    max_reprojection_rmse_px: float = 1.5,
) -> Tuple[CalibratedCamera, ReprojectionReport, Dict[str, Any]]:
    """
    Calibrate camera intrinsics with strict Z==0 planarity, unique-point, and
    view-diversity (homography spread) checks to reject degenerate planar configurations.
    """
    validate_nonempty_str(camera_id, "camera_id")
    w = validate_non_bool_int(width, "width", min_value=16)
    h = validate_non_bool_int(height, "height", min_value=16)
    if distortion_model not in (DistortionModel.NONE, DistortionModel.PINHOLE_RADTAN, DistortionModel.FISHEYE_EQUIDISTANT):
        raise ValueError(f"Unsupported distortion_model={distortion_model}")
    if len(views) < min_views:
        raise ValueError(f"Insufficient calibration views: {len(views)} < {min_views}")

    obj_list: List[np.ndarray] = []
    img_list: List[np.ndarray] = []
    homography_vecs: List[np.ndarray] = []
    for idx, (x_raw, u_raw) in enumerate(views):
        x, u = _validate_correspondences(x_raw, u_raw, width=w, height=h, min_points=6, require_z_zero=True)
        obj_list.append(x)
        img_list.append(u)
        H, _ = cv2.findHomography(x[:, :2], u, method=0)
        if H is None or not np.all(np.isfinite(H)):
            raise ValueError(f"Degenerate homography on view {idx}")
        hv = H.reshape(-1) / max(1e-12, float(np.linalg.norm(H)))
        homography_vecs.append(hv)

    # View-diversity guard: reject identical / purely parallel views (fixes M07 audit bug #10)
    H_mat = np.stack(homography_vecs, axis=0)
    Hc = H_mat - np.mean(H_mat, axis=0, keepdims=True)
    sh = np.linalg.svd(Hc, compute_uv=False)
    if sh[0] < 1e-4 or (len(sh) > 2 and sh[2] < 1e-5):
        raise ValueError("Degenerate calibration views: insufficient viewpoint / orientation diversity")

    intrinsic_cov: Optional[np.ndarray] = None
    if distortion_model in (DistortionModel.NONE, DistortionModel.PINHOLE_RADTAN):
        flags = cv2.CALIB_FIX_K4 | cv2.CALIB_FIX_K5 | cv2.CALIB_FIX_K6
        if distortion_model == DistortionModel.NONE:
            flags |= cv2.CALIB_ZERO_TANGENT_DIST | cv2.CALIB_FIX_K1 | cv2.CALIB_FIX_K2 | cv2.CALIB_FIX_K3
        obj32 = [x.astype(np.float32) for x in obj_list]
        img32 = [u.astype(np.float32) for u in img_list]
        _, K, D, rvecs, tvecs, std_intr, _, _ = cv2.calibrateCameraExtended(
            obj32, img32, (w, h), None, None, flags=flags
        )
        K_clean = np.array(K, dtype=np.float64, copy=True)
        K_clean[0, 1] = 0.0
        K_clean[1, 0] = 0.0
        K_clean = validate_intrinsics_matrix(K_clean)
        if distortion_model == DistortionModel.NONE:
            coeffs: Tuple[float, ...] = ()
        else:
            d_flat = np.asarray(D, dtype=np.float64).ravel()[:5]
            coeffs = tuple(float(v) for v in d_flat)
        std_arr = np.asarray(std_intr, dtype=np.float64).ravel()[:4]  # [fx, fy, cx, cy]
        if np.all(np.isfinite(std_arr)) and np.all(std_arr >= 0.0):
            intrinsic_cov = np.diag(std_arr * std_arr)
    else:
        obj64 = [x.reshape(-1, 1, 3).astype(np.float64) for x in obj_list]
        img64 = [u.reshape(-1, 1, 2).astype(np.float64) for u in img_list]
        K_init = np.zeros((3, 3), dtype=np.float64)
        D_init = np.zeros((4, 1), dtype=np.float64)
        flags = cv2.fisheye.CALIB_RECOMPUTE_EXTRINSIC | cv2.fisheye.CALIB_FIX_SKEW | cv2.fisheye.CALIB_CHECK_COND
        criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 100, 1e-9)
        _, K, D, rvecs, tvecs = cv2.fisheye.calibrate(
            obj64, img64, (w, h), K_init, D_init, flags=flags, criteria=criteria
        )
        K_clean = validate_intrinsics_matrix(np.array(K, dtype=np.float64))
        coeffs = tuple(float(v) for v in np.asarray(D, dtype=np.float64).ravel()[:4])

    intr = CameraIntrinsics(
        camera_id=camera_id,
        distortion_model=distortion_model,
        K=K_clean,
        distortion_coeffs=coeffs,
        width=w,
        height=h,
    )
    cam = CalibratedCamera(intrinsics=intr, intrinsic_covariance=intrinsic_cov)

    # Evaluate reprojection across all views using exact calibrated camera model
    all_errs: List[np.ndarray] = []
    invalid_total = 0
    for x, u, rv, tv in zip(obj_list, img_list, rvecs, tvecs):
        R_cb = so3_exp(np.asarray(rv, dtype=np.float64).ravel())
        t_cb = np.asarray(tv, dtype=np.float64).ravel()
        T_bc = se3_inv(se3_from_rt(R_cb, t_cb))
        rep_v = evaluate_reprojection(cam, T_bc, x, u, limit_px=max_reprojection_rmse_px)
        invalid_total += rep_v.invalid_projection_count
        pts_cam = x @ R_cb.T + t_cb[None, :]
        uv_p, ok = cam.project_points(pts_cam)
        if np.any(ok):
            all_errs.append(np.linalg.norm(uv_p[ok] - u[ok], axis=1))

    cat = np.concatenate(all_errs) if all_errs else np.zeros((0,), dtype=np.float64)
    rmse = float(np.sqrt(np.mean(cat * cat))) if cat.size else math.inf
    rep = ReprojectionReport(
        count=int(cat.size),
        rmse_px=rmse,
        median_px=float(np.median(cat)) if cat.size else math.inf,
        p95_px=float(np.percentile(cat, 95.0)) if cat.size else math.inf,
        max_px=float(np.max(cat)) if cat.size else math.inf,
        limit_px=max_reprojection_rmse_px,
        within_limit=(invalid_total == 0 and rmse <= max_reprojection_rmse_px),
        invalid_projection_count=invalid_total,
        metric_certified=False,
    )
    diag = {
        "num_views": len(views),
        "homography_singular_values": [float(v) for v in sh[:4]],
        "intrinsic_std_fx_fy_cx_cy": (
            [float(math.sqrt(intrinsic_cov[i, i])) for i in range(4)] if intrinsic_cov is not None else None
        ),
    }
    return cam, rep, diag


def _solve_pnp_cheirality_safe(
    camera: CalibratedCamera,
    points_ref: np.ndarray,
    observed_uv: np.ndarray,
    *,
    init_rvec_tvec: Optional[np.ndarray] = None,
    max_cond: float = 1e6,
) -> Tuple[np.ndarray, np.ndarray, Optional[np.ndarray], float, int, bool, str]:
    """
    Solve OpenCV T_cam_ref = [rvec_cam_ref, tvec_cam_ref] via SQPnP + cheirality-safe LM.
    Retains the exact optimized (rvec, tvec) used for Jacobian linearization!
    """
    if init_rvec_tvec is None:
        rays, ok_r = camera.unproject_rays(observed_uv, normalize=False)
        if int(np.sum(ok_r)) < 6:
            raise ValueError("Insufficient valid undistorted observations for PnP initialization")
        pts_init = np.ascontiguousarray(points_ref[ok_r], dtype=np.float64)
        uv_norm = np.ascontiguousarray(rays[ok_r, :2] / rays[ok_r, 2:3], dtype=np.float64)
        ok_pnp, r0, t0 = cv2.solvePnP(
            pts_init, uv_norm, np.eye(3, dtype=np.float64), None, flags=cv2.SOLVEPNP_SQPNP
        )
        if not ok_pnp:
            ok_pnp, r0, t0 = cv2.solvePnP(
                pts_init, uv_norm, np.eye(3, dtype=np.float64), None, flags=cv2.SOLVEPNP_EPNP
            )
        if not ok_pnp:
            raise ValueError("PnP initialization failed on calibration observations")
        x0 = np.concatenate([r0.ravel(), t0.ravel()]).astype(np.float64)
    else:
        x0 = np.array(readonly_array(init_rvec_tvec, shape=(6,), name="init_rvec_tvec"), copy=True)

    n_pts = points_ref.shape[0]
    z_floor = 1e-4

    def _residual(params: np.ndarray) -> np.ndarray:
        R = so3_exp(params[:3])
        t = params[3:]
        pts_cam = points_ref @ R.T + t[None, :]
        z = pts_cam[:, 2]
        if np.any(z <= z_floor):
            # Smooth cheirality penalty without crashing LM step trials
            pts_safe = pts_cam.copy()
            pts_safe[:, 2] = np.maximum(z, z_floor)
            uv_p, _ = camera.project_points(pts_safe)
            res_img = (uv_p - observed_uv).ravel()
            pen = np.maximum(0.0, z_floor - z) * 1e4
            return res_img + np.repeat(pen, 2)
        uv_p, _ = camera.project_points(pts_cam)
        return (uv_p - observed_uv).ravel()

    fit = least_squares(_residual, x0, method="lm", xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=300)
    r_opt = np.array(fit.x[:3], dtype=np.float64, copy=True)
    t_opt = np.array(fit.x[3:], dtype=np.float64, copy=True)

    # Verify strict positive depth at optimum (cheirality check)
    R_opt = so3_exp(r_opt)
    pts_cam_opt = points_ref @ R_opt.T + t_opt[None, :]
    if np.any(pts_cam_opt[:, 2] <= 1e-6):
        raise ValueError("Calibration optimum violates cheirality (points behind camera)")

    cov_rod, cond, rank, obs, status = _equilibrated_svd_covariance(fit.jac, fit.fun, max_cond=max_cond)
    r_opt.flags.writeable = False
    t_opt.flags.writeable = False
    return r_opt, t_opt, cov_rod, cond, rank, obs, status


def calibrate_extrinsic_to_reference(
    camera: CalibratedCamera,
    reference_frame_id: str,
    points_ref: np.ndarray,
    observed_uv: np.ndarray,
    *,
    T_base_ref: Optional[TransformEstimate] = None,
    assume_independent_base_ref: bool = False,
    limit_px: float = 1.5,
    max_cond: float = 1e6,
) -> ExtrinsicCalibrationResult:
    """
    Calibrate single-camera extrinsic transform using F00 conventions exclusively.

    CRITICAL REFERENCE-FRAME RULE:
    - Estimates OpenCV T_cam_ref in `reference_frame_id`, retains exact raw (rvec, tvec),
      and converts to canonical F00 T_ref_cam + left-parent [rho, phi] covariance via
      F00's verified `inverse_rodrigues_to_left_se3_covariance`.
    - NEVER assumes `reference_frame_id == base_link`. To output `T_base_cam`, either
      `reference_frame_id` must explicitly be `'base_link'` OR the caller must provide a
      verified `T_base_ref` (`parent_frame='base_link'`, `child_frame=reference_frame_id`).
    """
    validate_nonempty_str(reference_frame_id, "reference_frame_id")
    pts, uv = _validate_correspondences(
        points_ref, observed_uv, width=camera.width, height=camera.height, min_points=6, require_z_zero=False
    )
    r_cr, t_cr, cov_rod, cond, rank, observable, status = _solve_pnp_cheirality_safe(
        camera, pts, uv, max_cond=max_cond
    )

    if cov_rod is not None:
        T_rc_mat, P_rc_left = inverse_rodrigues_to_left_se3_covariance(r_cr, t_cr, cov_rod)
    else:
        T_rc_mat = se3_inv(se3_from_rt(so3_exp(r_cr), t_cr))
        P_rc_left = None

    rep = evaluate_reprojection(camera, T_rc_mat, pts, uv, limit_px=limit_px)

    # Compose explicitly into base_link ONLY if T_base_ref is verified and matches reference_frame_id
    if T_base_ref is not None:
        if T_base_ref.parent_frame != FRAME_BASE_LINK:
            raise ValueError(f"T_base_ref.parent_frame must be {FRAME_BASE_LINK!r}, got {T_base_ref.parent_frame!r}")
        if T_base_ref.child_frame != reference_frame_id:
            raise ValueError(
                f"Frame mismatch: T_base_ref.child_frame={T_base_ref.child_frame!r} != "
                f"reference_frame_id={reference_frame_id!r}"
            )
        if T_base_ref.translation_m is None:
            raise ValueError("T_base_ref must provide metric translation_m")
        T_br_mat = se3_from_rt(quaternion_xyzw_to_rotation(T_base_ref.quaternion_xyzw), T_base_ref.translation_m)
        T_out_mat = se3_compose(T_br_mat, T_rc_mat)
        parent_out = FRAME_BASE_LINK
        if P_rc_left is not None and T_base_ref.covariance6x6 is not None:
            P_out, _ = compose_pose_covariance(
                T_br_mat, T_base_ref.covariance6x6, P_rc_left, assume_independent=assume_independent_base_ref
            )
        elif P_rc_left is not None:
            P_out, _ = compose_pose_covariance(
                T_br_mat, np.zeros((6, 6), dtype=np.float64), P_rc_left, assume_independent=True
            )
        else:
            P_out = None
        ref_is_base = True
    else:
        T_out_mat = T_rc_mat
        P_out = P_rc_left
        parent_out = reference_frame_id
        ref_is_base = (reference_frame_id == FRAME_BASE_LINK)

    te = TransformEstimate(
        parent_frame=parent_out,
        child_frame=camera.optical_frame_id,
        quaternion_xyzw=rotation_to_quaternion_xyzw(T_out_mat[:3, :3], canonical_qw_nonneg=True),
        translation_m=T_out_mat[:3, 3],
        covariance6x6=P_out,
    )
    return ExtrinsicCalibrationResult(
        transform=te,
        reference_frame_id=reference_frame_id,
        raw_rvec_cam_ref=r_cr,
        raw_tvec_cam_ref=t_cr,
        raw_cov_rodrigues_cam_ref=cov_rod,
        jacobian_condition_number=cond,
        jacobian_rank=rank,
        observable=observable,
        reprojection=rep,
        solver_status=status,
        reference_is_base_link=ref_is_base,
    )


def calibrate_multi_camera_rig(
    cameras: Mapping[str, CalibratedCamera],
    observations: Sequence[Tuple[str, str, np.ndarray, np.ndarray]],
    anchor_camera_id: str,
    reference_frame_id: str,
    initial_T_ref_cam: Mapping[str, np.ndarray],
    initial_T_ref_board: Mapping[str, np.ndarray],
    *,
    T_base_ref: Optional[TransformEstimate] = None,
    assume_independent_base_ref: bool = False,
    limit_px: float = 1.5,
    max_cond: float = 1e6,
) -> Tuple[Dict[str, ExtrinsicCalibrationResult], ReprojectionReport, Dict[str, Any]]:
    """
    Fixed-intrinsic multi-camera bundle adjustment solving non-anchor camera poses and
    board poses simultaneously, enforcing BFS connectivity from anchor_camera_id,
    retaining exact raw (rvec, tvec) for inverse-Rodrigues covariance conversion, and
    emitting canonical F00 TransformEstimates.

    `observations`: sequence of `(camera_id, board_id, points_board_Nx3, observed_uv_Nx2)`.
    `initial_T_ref_cam`: initial canonical `T_ref_cam` (camera -> reference) per camera.
    `initial_T_ref_board`: initial canonical `T_ref_board` (board -> reference) per board.
    """
    validate_nonempty_str(reference_frame_id, "reference_frame_id")
    if anchor_camera_id not in cameras:
        raise ValueError(f"anchor_camera_id={anchor_camera_id!r} not in cameras")
    if not observations:
        raise ValueError("observations must be non-empty")

    cam_ids = sorted(cameras.keys())
    board_ids = sorted(initial_T_ref_board.keys())
    if set(initial_T_ref_cam.keys()) != set(cam_ids):
        raise ValueError("initial_T_ref_cam must provide an initial pose for every camera")

    # Validate observations & build bipartite camera-board graph for BFS observability check
    adj: Dict[str, set[str]] = {f"c:{c}": set() for c in cam_ids}
    for b in board_ids:
        adj[f"b:{b}"] = set()
    clean_obs: List[Tuple[str, str, np.ndarray, np.ndarray]] = []
    seen_pairs: set[Tuple[str, str]] = set()
    for cid, bid, x_raw, u_raw in observations:
        if cid not in cameras or bid not in initial_T_ref_board:
            raise ValueError(f"Unknown camera/board pair ({cid!r}, {bid!r})")
        if (cid, bid) in seen_pairs:
            raise ValueError(f"Duplicate observation pair ({cid!r}, {bid!r})")
        seen_pairs.add((cid, bid))
        cam = cameras[cid]
        x, u = _validate_correspondences(x_raw, u_raw, width=cam.width, height=cam.height, min_points=6)
        clean_obs.append((cid, bid, x, u))
        adj[f"c:{cid}"].add(f"b:{bid}")
        adj[f"b:{bid}"].add(f"c:{cid}")

    # BFS reachability from anchor camera
    visited = {f"c:{anchor_camera_id}"}
    q: deque[str] = deque([f"c:{anchor_camera_id}"])
    while q:
        node = q.popleft()
        for nxt in sorted(adj[node]):
            if nxt not in visited:
                visited.add(nxt)
                q.append(nxt)
    expected_nodes = {f"c:{c}" for c in cam_ids} | {f"b:{b}" for b in board_ids}
    if visited != expected_nodes:
        missing = sorted(expected_nodes - visited)
        raise ValueError(f"Disconnected multi-camera calibration graph (unobservable nodes): {missing}")

    # Parameterize T_cam_ref for each non-anchor camera and T_ref_board for each board
    free_cams = [c for c in cam_ids if c != anchor_camera_id]
    T_ref_anchor = validate_se3(initial_T_ref_cam[anchor_camera_id], name=f"T_ref_{anchor_camera_id}")
    T_anchor_ref = se3_inv(T_ref_anchor)

    p0_blocks: List[np.ndarray] = []
    for cid in free_cams:
        T_cr = se3_inv(validate_se3(initial_T_ref_cam[cid], name=f"T_ref_{cid}"))
        p0_blocks.append(np.concatenate([so3_log(T_cr[:3, :3]), T_cr[:3, 3]]))
    for bid in board_ids:
        T_rb = validate_se3(initial_T_ref_board[bid], name=f"T_ref_{bid}")
        p0_blocks.append(np.concatenate([so3_log(T_rb[:3, :3]), T_rb[:3, 3]]))
    p0 = np.concatenate(p0_blocks) if p0_blocks else np.zeros((0,), dtype=np.float64)

    n_free_cams = len(free_cams)
    z_floor = 1e-4

    def _unpack(p: np.ndarray) -> Tuple[Dict[str, Tuple[np.ndarray, np.ndarray, np.ndarray]], Dict[str, np.ndarray]]:
        cam_cr: Dict[str, Tuple[np.ndarray, np.ndarray, np.ndarray]] = {
            anchor_camera_id: (so3_log(T_anchor_ref[:3, :3]), T_anchor_ref[:3, 3], T_anchor_ref)
        }
        for i, cid in enumerate(free_cams):
            rv = p[6 * i : 6 * i + 3]
            tv = p[6 * i + 3 : 6 * i + 6]
            cam_cr[cid] = (rv, tv, se3_from_rt(so3_exp(rv), tv))
        boards_rb: Dict[str, np.ndarray] = {}
        off = 6 * n_free_cams
        for j, bid in enumerate(board_ids):
            rv = p[off + 6 * j : off + 6 * j + 3]
            tv = p[off + 6 * j + 3 : off + 6 * j + 6]
            boards_rb[bid] = se3_from_rt(so3_exp(rv), tv)
        return cam_cr, boards_rb

    def _residual(p: np.ndarray) -> np.ndarray:
        cam_cr, boards_rb = _unpack(p)
        res_parts: List[np.ndarray] = []
        for cid, bid, x_b, u_obs in clean_obs:
            T_cb = se3_compose(cam_cr[cid][2], boards_rb[bid])
            pts_cam = x_b @ T_cb[:3, :3].T + T_cb[:3, 3][None, :]
            z = pts_cam[:, 2]
            if np.any(z <= z_floor):
                pts_safe = pts_cam.copy()
                pts_safe[:, 2] = np.maximum(z, z_floor)
                uv_p, _ = cameras[cid].project_points(pts_safe)
                pen = np.maximum(0.0, z_floor - z) * 1e4
                res_parts.append((uv_p - u_obs).ravel() + np.repeat(pen, 2))
            else:
                uv_p, _ = cameras[cid].project_points(pts_cam)
                res_parts.append((uv_p - u_obs).ravel())
        return np.concatenate(res_parts)

    fit = least_squares(_residual, p0, method="trf", xtol=1e-10, ftol=1e-10, gtol=1e-10, max_nfev=250)
    cam_cr_opt, boards_rb_opt = _unpack(fit.x)
    cov_full, cond, rank, observable, status = _equilibrated_svd_covariance(fit.jac, fit.fun, max_cond=max_cond)

    # Validate T_base_ref once if supplied
    T_br_mat: Optional[np.ndarray] = None
    if T_base_ref is not None:
        if T_base_ref.parent_frame != FRAME_BASE_LINK or T_base_ref.child_frame != reference_frame_id:
            raise ValueError("T_base_ref frame mismatch against FRAME_BASE_LINK / reference_frame_id")
        if T_base_ref.translation_m is None:
            raise ValueError("T_base_ref requires metric translation_m")
        T_br_mat = se3_from_rt(quaternion_xyzw_to_rotation(T_base_ref.quaternion_xyzw), T_base_ref.translation_m)

    results: Dict[str, ExtrinsicCalibrationResult] = {}
    all_errs: List[np.ndarray] = []
    for cid in cam_ids:
        rv, tv, T_cr = cam_cr_opt[cid]
        if cid == anchor_camera_id:
            cov_rod_i: Optional[np.ndarray] = None
            T_rc = T_ref_anchor
            P_rc_left: Optional[np.ndarray] = None
        else:
            idx = free_cams.index(cid)
            if cov_full is not None:
                cov_rod_i = np.array(cov_full[6 * idx : 6 * idx + 6, 6 * idx : 6 * idx + 6], dtype=np.float64, copy=True)
                cov_rod_i = 0.5 * (cov_rod_i + cov_rod_i.T)
                cov_rod_i = validate_covariance(cov_rod_i, dim=6, allow_clip=True, name=f"cov_rod_{cid}")
                T_rc, P_rc_left = inverse_rodrigues_to_left_se3_covariance(rv, tv, cov_rod_i)
            else:
                cov_rod_i = None
                T_rc = se3_inv(T_cr)
                P_rc_left = None

        # Aggregate per-camera reprojection errors across its observed boards
        cam_pts_ref: List[np.ndarray] = []
        cam_uv_obs: List[np.ndarray] = []
        for ocid, bid, x_b, u_obs in clean_obs:
            if ocid != cid:
                continue
            T_rb = boards_rb_opt[bid]
            cam_pts_ref.append(x_b @ T_rb[:3, :3].T + T_rb[:3, 3][None, :])
            cam_uv_obs.append(u_obs)
        pts_ref_cat = np.concatenate(cam_pts_ref, axis=0)
        uv_obs_cat = np.concatenate(cam_uv_obs, axis=0)
        rep_i = evaluate_reprojection(cameras[cid], T_rc, pts_ref_cat, uv_obs_cat, limit_px=limit_px)
        pts_cam_cat = pts_ref_cat @ T_cr[:3, :3].T + T_cr[:3, 3][None, :]
        uv_p_cat, ok_cat = cameras[cid].project_points(pts_cam_cat)
        if np.any(ok_cat):
            all_errs.append(np.linalg.norm(uv_p_cat[ok_cat] - uv_obs_cat[ok_cat], axis=1))

        if T_br_mat is not None and T_base_ref is not None:
            T_out = se3_compose(T_br_mat, T_rc)
            parent_out = FRAME_BASE_LINK
            if P_rc_left is not None and T_base_ref.covariance6x6 is not None:
                P_out, _ = compose_pose_covariance(
                    T_br_mat, T_base_ref.covariance6x6, P_rc_left, assume_independent=assume_independent_base_ref
                )
            elif P_rc_left is not None:
                P_out, _ = compose_pose_covariance(
                    T_br_mat, np.zeros((6, 6), dtype=np.float64), P_rc_left, assume_independent=True
                )
            else:
                P_out = T_base_ref.covariance6x6
            ref_is_base = True
        else:
            T_out = T_rc
            P_out = P_rc_left
            parent_out = reference_frame_id
            ref_is_base = (reference_frame_id == FRAME_BASE_LINK)

        te = TransformEstimate(
            parent_frame=parent_out,
            child_frame=cameras[cid].optical_frame_id,
            quaternion_xyzw=rotation_to_quaternion_xyzw(T_out[:3, :3], canonical_qw_nonneg=True),
            translation_m=T_out[:3, 3],
            covariance6x6=P_out,
        )
        results[cid] = ExtrinsicCalibrationResult(
            transform=te,
            reference_frame_id=reference_frame_id,
            raw_rvec_cam_ref=readonly_array(rv, shape=(3,), name="rv"),
            raw_tvec_cam_ref=readonly_array(tv, shape=(3,), name="tv"),
            raw_cov_rodrigues_cam_ref=cov_rod_i,
            jacobian_condition_number=cond,
            jacobian_rank=rank,
            observable=observable,
            reprojection=rep_i,
            solver_status="anchor_fixed" if cid == anchor_camera_id else status,
            reference_is_base_link=ref_is_base,
        )

    cat_all = np.concatenate(all_errs) if all_errs else np.zeros((0,), dtype=np.float64)
    rmse_all = float(np.sqrt(np.mean(cat_all * cat_all))) if cat_all.size else math.inf
    overall_rep = ReprojectionReport(
        count=int(cat_all.size),
        rmse_px=rmse_all,
        median_px=float(np.median(cat_all)) if cat_all.size else math.inf,
        p95_px=float(np.percentile(cat_all, 95.0)) if cat_all.size else math.inf,
        max_px=float(np.max(cat_all)) if cat_all.size else math.inf,
        limit_px=limit_px,
        within_limit=(rmse_all <= limit_px),
        invalid_projection_count=0,
        metric_certified=False,
    )
    diag = {
        "anchor_camera_id": anchor_camera_id,
        "num_cameras": len(cam_ids),
        "num_boards": len(board_ids),
        "jacobian_condition_number": cond,
        "jacobian_rank": rank,
        "param_count": int(p0.size),
        "observable": observable,
        "solver_status": status,
        "has_inter_camera_cross_covariance": bool(cov_full is not None and len(free_cams) > 1),
    }
    return results, overall_rep, diag


def compute_stereo_rectification(
    left_cam: CalibratedCamera,
    right_cam: CalibratedCamera,
    T_parent_left: TransformEstimate,
    T_parent_right: TransformEstimate,
    *,
    alpha: float = 0.0,
) -> StereoRectificationResult:
    """
    Compute stereo rectification maps directly from canonical F00 extrinsics
    T_parent_left and T_parent_right sharing the exact same parent_frame.
    """
    if T_parent_left.parent_frame != T_parent_right.parent_frame:
        raise ValueError(
            f"Stereo parent frame mismatch: {T_parent_left.parent_frame!r} != {T_parent_right.parent_frame!r}"
        )
    if T_parent_left.child_frame != left_cam.optical_frame_id or T_parent_right.child_frame != right_cam.optical_frame_id:
        raise ValueError("Transform child frames must match left/right camera optical frames")
    if (left_cam.width, left_cam.height) != (right_cam.width, right_cam.height):
        raise ValueError("Stereo rectification requires identical left/right image dimensions")
    if left_cam.distortion_model == DistortionModel.FISHEYE_EQUIDISTANT or right_cam.distortion_model == DistortionModel.FISHEYE_EQUIDISTANT:
        raise ValueError("Use pinhole/radtan models for standard stereoRectify (fisheye stereo not enabled in Phase 2)")
    if T_parent_left.translation_m is None or T_parent_right.translation_m is None:
        raise ValueError("Stereo extrinsics require metric translation_m")

    T_pl = se3_from_rt(quaternion_xyzw_to_rotation(T_parent_left.quaternion_xyzw), T_parent_left.translation_m)
    T_pr = se3_from_rt(quaternion_xyzw_to_rotation(T_parent_right.quaternion_xyzw), T_parent_right.translation_m)
    # OpenCV stereoRectify expects R, T mapping left optical -> right optical: T_right_left = inv(T_pr) @ T_pl
    T_rl = se3_compose(se3_inv(T_pr), T_pl)
    baseline_m = float(np.linalg.norm(T_rl[:3, 3]))
    if baseline_m <= 1e-4:
        raise ValueError(f"Degenerate zero-baseline stereo pair: baseline={baseline_m:.6f} m")

    size = (left_cam.width, left_cam.height)
    d_l = left_cam.D if left_cam.D.size else np.zeros((5,), dtype=np.float64)
    d_r = right_cam.D if right_cam.D.size else np.zeros((5,), dtype=np.float64)
    R1, R2, P1, P2, Q, roi1, roi2 = cv2.stereoRectify(
        left_cam.K, d_l, right_cam.K, d_r, size, T_rl[:3, :3], T_rl[:3, 3], alpha=alpha
    )
    map1_l, map2_l = cv2.initUndistortRectifyMap(left_cam.K, d_l, R1, P1, size, cv2.CV_32FC1)
    map1_r, map2_r = cv2.initUndistortRectifyMap(right_cam.K, d_r, R2, P2, size, cv2.CV_32FC1)

    rect_left = CalibratedCamera(
        intrinsics=CameraIntrinsics(
            camera_id=left_cam.camera_id,
            distortion_model=DistortionModel.NONE,
            K=validate_intrinsics_matrix(P1[:3, :3]),
            distortion_coeffs=(),
            width=left_cam.width,
            height=left_cam.height,
        )
    )
    rect_right = CalibratedCamera(
        intrinsics=CameraIntrinsics(
            camera_id=right_cam.camera_id,
            distortion_model=DistortionModel.NONE,
            K=validate_intrinsics_matrix(P2[:3, :3]),
            distortion_coeffs=(),
            width=right_cam.width,
            height=right_cam.height,
        )
    )
    return StereoRectificationResult(
        left_camera_id=left_cam.camera_id,
        right_camera_id=right_cam.camera_id,
        rectified_left=rect_left,
        rectified_right=rect_right,
        R1=readonly_array(R1, shape=(3, 3), name="R1"),
        R2=readonly_array(R2, shape=(3, 3), name="R2"),
        P1=readonly_array(P1, shape=(3, 4), name="P1"),
        P2=readonly_array(P2, shape=(3, 4), name="P2"),
        Q=readonly_array(Q, shape=(4, 4), name="Q"),
        baseline_m=baseline_m,
        map1_left=map1_l,
        map2_left=map2_l,
        map1_right=map1_r,
        map2_right=map2_r,
        valid_roi_left=tuple(int(v) for v in roi1),
        valid_roi_right=tuple(int(v) for v in roi2),
    )


def fit_clock_offset_ns(
    clock_id: str,
    sensor_timestamps_ns: Sequence[int],
    canonical_timestamps_ns: Sequence[int],
    *,
    source_domain: ClockDomain = ClockDomain.SENSOR_HARDWARE,
    target_domain: ClockDomain = ClockDomain.RUN_LOCAL_CANONICAL,
    time_quality: TimeQuality = TimeQuality.ESTIMATED,
    max_abs_drift_ppm: float = 10_000.0,
) -> Tuple[ClockOffsetModel, Dict[str, Any]]:
    """
    Fit affine clock offset & drift directly in exact signed int64 nanosecond deltas
    relative to integer pivot (sensor_origin_ns, canonical_origin_ns) — completely
    eliminating float64 epoch truncation on 1.7e18 ns timestamps.
    """
    validate_nonempty_str(clock_id, "clock_id")
    n = len(sensor_timestamps_ns)
    if n != len(canonical_timestamps_ns) or n < 3:
        raise ValueError(f"Clock calibration requires >= 3 equal-length event pairs, got {n} vs {len(canonical_timestamps_ns)}")

    ts = [validate_timestamp_ns(t, f"sensor_ts[{i}]") for i, t in enumerate(sensor_timestamps_ns)]
    tc = [validate_timestamp_ns(t, f"canonical_ts[{i}]") for i, t in enumerate(canonical_timestamps_ns)]
    if any(ts[i + 1] <= ts[i] for i in range(n - 1)):
        raise ValueError("sensor_timestamps_ns must be strictly increasing")
    if any(tc[i + 1] <= tc[i] for i in range(n - 1)):
        raise ValueError("canonical_timestamps_ns must be strictly increasing")

    s0 = ts[0]
    c0 = tc[0]
    dx = np.array([delta_ns(t, s0) for t in ts], dtype=np.float64)
    dy = np.array([delta_ns(t, c0) for t in tc], dtype=np.float64)
    span_ns = float(dx[-1] - dx[0])
    if span_ns <= 1e6:  # < 1 ms total baseline is degenerate for drift estimation
        raise ValueError(f"Degenerate clock observation span: {span_ns} ns (< 1 ms)")

    # Center dx at mean for well-conditioned OLS design matrix
    dx_mean = float(np.mean(dx))
    dx_c = (dx - dx_mean) / span_ns
    A = np.column_stack([dx_c, np.ones(n, dtype=np.float64)])
    s_vals = np.linalg.svd(A, compute_uv=False)
    if s_vals[-1] <= 1e-12 or (s_vals[0] / s_vals[-1]) > 1e6:
        raise ValueError("Ill-conditioned clock event spacing")

    # Solve dy - dx = drift_frac * dx + offset_0
    diff = dy - dx
    beta, _, _, _ = np.linalg.lstsq(A, diff, rcond=None)
    drift_frac = float(beta[0] / span_ns)
    drift_ppm = drift_frac * 1e6
    if not math.isfinite(drift_ppm) or abs(drift_ppm) > max_abs_drift_ppm:
        raise ValueError(f"Implausible clock drift {drift_ppm:.2f} ppm exceeds ±{max_abs_drift_ppm} ppm")

    offset_at_s0_f = float(beta[1] - drift_frac * dx_mean)
    offset_ns = int(round(offset_at_s0_f))
    pred = dx + drift_frac * dx + offset_at_s0_f
    res_ns = dy - pred
    rms_ns = float(np.sqrt(np.mean(res_ns * res_ns)))
    sigma_ns = max(1, int(round(rms_ns))) if rms_ns > 0.0 else 0

    model = ClockOffsetModel(
        clock_id=clock_id,
        source_domain=source_domain,
        target_domain=target_domain,
        sensor_origin_ns=s0,
        canonical_origin_ns=c0,
        offset_ns=offset_ns,
        drift_ppm=drift_ppm,
        time_quality=time_quality,
        time_sigma_ns=sigma_ns,
    )
    return model, {"rms_ns": rms_ns, "span_ns": span_ns, "n_events": n, "drift_ppm": drift_ppm}


def build_calibration_record(
    *,
    rig_id: str,
    calibration_id: str,
    cameras: Sequence[CalibratedCamera],
    extrinsics: Sequence[TransformEstimate],
    clock_models: Sequence[ClockOffsetModel],
    valid_from_ns: int,
    source_method: str,
    report_metadata: Mapping[str, Any],
) -> Calibration:
    """Construct an immutable F00 Calibration record with deterministic SHA-256 report digest."""
    report_json = json.dumps(dict(report_metadata), sort_keys=True, allow_nan=False, separators=(",", ":"))
    digest = hashlib.sha256(report_json.encode("utf-8")).hexdigest()
    return Calibration(
        rig_id=rig_id,
        calibration_id=calibration_id,
        intrinsics=tuple(c.intrinsics for c in cameras),
        extrinsics=tuple(extrinsics),
        clock_models=tuple(clock_models),
        valid_from_ns=valid_from_ns,
        source_method=source_method,
        calibration_report_sha256=digest,
    )


def validate_calibration(
    calibration: Calibration,
    *,
    expected_calibration_id: Optional[str] = None,
    required_camera_ids: Sequence[str] = (),
    expected_parent_frame: Optional[str] = FRAME_BASE_LINK,
    extrinsic_results: Optional[Mapping[str, ExtrinsicCalibrationResult]] = None,
    max_reprojection_rmse_px: float = 1.5,
    max_translation_std_m: float = 0.05,
    max_rotation_std_deg: float = 1.0,
) -> CalibrationValidationReport:
    """
    Execute ALL 9 mandatory M07 calibration validation & failure detection checks:
    1. degenerate_config
    2. insufficient_observations
    3. invalid_intrinsics
    4. excessive_reprojection_error
    5. missing_extrinsics
    6. unobservable_parameters
    7. calibration_uncertainty
    8. frame_mismatch
    9. calibration_version_mismatch
    """
    checks: Dict[str, bool] = {
        "degenerate_config": True,
        "insufficient_observations": True,
        "invalid_intrinsics": True,
        "excessive_reprojection_error": True,
        "missing_extrinsics": True,
        "unobservable_parameters": True,
        "calibration_uncertainty": True,
        "frame_mismatch": True,
        "calibration_version_mismatch": True,
    }
    reasons: List[ReasonCode] = []
    details: List[str] = []

    # 9. Calibration version mismatch
    if expected_calibration_id is not None and calibration.calibration_id != expected_calibration_id:
        checks["calibration_version_mismatch"] = False
        reasons.append(ReasonCode.NO_CALIBRATION)
        details.append(
            f"calibration_version_mismatch: got {calibration.calibration_id!r}, expected {expected_calibration_id!r}"
        )

    # 3. Intrinsics validity & required camera presence
    intr_by_id: Dict[str, CameraIntrinsics] = {}
    for intr in calibration.intrinsics:
        if intr.camera_id in intr_by_id:
            checks["invalid_intrinsics"] = False
            reasons.append(ReasonCode.INVALID_EVIDENCE)
            details.append(f"duplicate_camera_intrinsics:{intr.camera_id}")
        intr_by_id[intr.camera_id] = intr
        try:
            validate_intrinsics_matrix(intr.K)
            if intr.K[0, 2] < 0 or intr.K[0, 2] > intr.width or intr.K[1, 2] < 0 or intr.K[1, 2] > intr.height:
                checks["invalid_intrinsics"] = False
                reasons.append(ReasonCode.INVALID_EVIDENCE)
                details.append(f"principal_point_out_of_image:{intr.camera_id}")
        except Exception as exc:
            checks["invalid_intrinsics"] = False
            reasons.append(ReasonCode.INVALID_EVIDENCE)
            details.append(f"invalid_intrinsics:{intr.camera_id}:{exc}")

    if not intr_by_id:
        checks["degenerate_config"] = False
        reasons.append(ReasonCode.NO_CALIBRATION)
        details.append("no_camera_intrinsics_present")

    for req_cid in required_camera_ids:
        if req_cid not in intr_by_id:
            checks["degenerate_config"] = False
            reasons.append(ReasonCode.NO_CALIBRATION)
            details.append(f"missing_required_camera_intrinsics:{req_cid}")

    # 5 & 8. Missing extrinsics & frame mismatches
    ext_by_child: Dict[str, TransformEstimate] = {}
    for ext in calibration.extrinsics:
        ext_by_child[ext.child_frame] = ext
        if ext.parent_frame == ext.child_frame:
            checks["frame_mismatch"] = False
            reasons.append(ReasonCode.INVALID_EVIDENCE)
            details.append(f"self_loop_extrinsic:{ext.parent_frame}")
        if expected_parent_frame is not None and ext.parent_frame != expected_parent_frame:
            checks["frame_mismatch"] = False
            reasons.append(ReasonCode.NO_CALIBRATION)
            details.append(
                f"frame_mismatch:{ext.child_frame}:parent={ext.parent_frame!r}!=expected={expected_parent_frame!r}"
            )

    for cid in intr_by_id:
        opt_frame = camera_optical_frame(cid)
        if opt_frame not in ext_by_child:
            checks["missing_extrinsics"] = False
            reasons.append(ReasonCode.NO_CALIBRATION)
            details.append(f"missing_extrinsic_for:{opt_frame}")

    # 7. Extrinsic covariance validity & uncertainty bounds
    max_t_std: Optional[float] = None
    max_r_std_deg: Optional[float] = None
    for ext in calibration.extrinsics:
        if ext.covariance6x6 is not None:
            insp = inspect_covariance(ext.covariance6x6, dim=6)
            if not insp.is_valid:
                checks["calibration_uncertainty"] = False
                reasons.append(ReasonCode.NUMERIC)
                details.append(f"invalid_covariance:{ext.child_frame}:{insp.reason}")
            else:
                diag = np.diag(ext.covariance6x6)
                t_std = float(np.sqrt(max(0.0, float(np.max(diag[:3])))))
                r_std_deg = math.degrees(float(np.sqrt(max(0.0, float(np.max(diag[3:]))))))
                max_t_std = t_std if max_t_std is None else max(max_t_std, t_std)
                max_r_std_deg = r_std_deg if max_r_std_deg is None else max(max_r_std_deg, r_std_deg)
                if t_std > max_translation_std_m or r_std_deg > max_rotation_std_deg:
                    checks["calibration_uncertainty"] = False
                    reasons.append(ReasonCode.INVALID_EVIDENCE)
                    details.append(
                        f"excessive_uncertainty:{ext.child_frame}:t_std={t_std:.4f}m,r_std={r_std_deg:.3f}deg"
                    )

    # 2, 4, 6. Solver-level checks when ExtrinsicCalibrationResults are supplied
    max_rmse: Optional[float] = None
    if extrinsic_results is not None:
        for cid, eres in extrinsic_results.items():
            if eres.reprojection.count < 6:
                checks["insufficient_observations"] = False
                reasons.append(ReasonCode.NO_EVIDENCE)
                details.append(f"insufficient_observations:{cid}:count={eres.reprojection.count}")
            if not eres.observable:
                checks["unobservable_parameters"] = False
                reasons.append(ReasonCode.NUMERIC)
                details.append(f"unobservable_parameters:{cid}:status={eres.solver_status}")
            rmse = eres.reprojection.rmse_px
            if math.isfinite(rmse):
                max_rmse = rmse if max_rmse is None else max(max_rmse, rmse)
            if not math.isfinite(rmse) or rmse > max_reprojection_rmse_px:
                checks["excessive_reprojection_error"] = False
                reasons.append(ReasonCode.INVALID_EVIDENCE)
                details.append(f"excessive_reprojection_error:{cid}:rmse={rmse:.3f}px>{max_reprojection_rmse_px}px")

    dedup_reasons = tuple(dict.fromkeys(reasons))
    is_valid = all(checks.values())
    return CalibrationValidationReport(
        calibration_id=calibration.calibration_id,
        valid=is_valid,
        checks_passed=checks,
        reasons=dedup_reasons,
        details=tuple(details),
        max_reprojection_rmse_px=max_rmse,
        max_translation_std_m=max_t_std,
        max_rotation_std_deg=max_r_std_deg,
    )
