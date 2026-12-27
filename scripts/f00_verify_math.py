"""
AETHER ADAS 2.0 — F00 Standalone Mathematical Verification Script.

Verifies SE(3)/SO(3) Lie algebra, quaternions, camera projection, BEV FLU grid,
CARLA UE <-> FLU kinematics (including pseudovector angular velocity), analytical vs.
central finite-difference Jacobians, Covariance Intersection conservatism, and
50,000-sample deterministic Monte Carlo covariance propagation against the
PRE-REGISTERED tolerances in configs/research/f00_verification_tolerances.json.

CPU-only, deterministic, offline. Never modifies tolerances retrospectively.
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np

ACTIVE_ROOT = Path(__file__).resolve().parents[1]
if str(ACTIVE_ROOT) not in sys.path:
    sys.path.insert(0, str(ACTIVE_ROOT))

from aether_adas.research.core import covariance as cov
from aether_adas.research.core import geometry as geom


def _make_spd(rng: np.random.Generator, dim: int, scales: np.ndarray) -> np.ndarray:
    A = rng.normal(size=(dim, dim))
    M = A @ A.T + np.eye(dim)
    D = np.diag(scales)
    P = D @ (M / np.max(np.abs(M))) @ D
    P = 0.5 * (P + P.T)
    return P


def _rel_frob(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.linalg.norm(a - b, ord="fro") / max(1e-18, np.linalg.norm(b, ord="fro")))


def run_verification(tol_path: Path) -> Dict[str, Any]:
    spec = json.loads(tol_path.read_text(encoding="utf-8"))
    tols = spec["tolerances"]
    mc_cfg = spec["monte_carlo_protocol"]

    seed = int(mc_cfg["seed"])
    n_samples = int(mc_cfg["num_samples"])
    sig_t = float(mc_cfg["linear_regime_trans_std_m"])
    sig_r = float(mc_cfg["linear_regime_rot_std_rad"])
    fd_step = float(mc_cfg["finite_diff_step"])

    rng = np.random.default_rng(seed)
    checks: Dict[str, Dict[str, Any]] = {}

    # 1. SE(3) & SO(3) group axioms, exp/log roundtrip, quaternion roundtrip
    xi_list = [
        np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0]),
        np.array([1.25, -0.4, 2.1, 1e-7, -2e-7, 1.5e-7]),
        np.array([3.5, -2.0, 1.1, 0.45, -0.72, 1.05]),
        np.array([-4.0, 1.5, 0.8, -1.1, 0.65, -0.95]),
        np.array([0.5, 0.2, -0.3, math.pi - 1e-3, 0.0, 0.0]),
    ]
    max_exp_log_err = 0.0
    max_inv_err = 0.0
    max_quat_err = 0.0
    for xi in xi_list:
        T = geom.se3_exp(xi)
        xi_rt = geom.se3_log(T)
        T_rt = geom.se3_exp(xi_rt)
        max_exp_log_err = max(max_exp_log_err, float(np.max(np.abs(T - T_rt))))
        I_rt = geom.se3_compose(T, geom.se3_inv(T))
        max_inv_err = max(max_inv_err, float(np.max(np.abs(I_rt - np.eye(4)))))
        q = geom.rotation_to_quaternion_xyzw(T[:3, :3], canonical_qw_nonneg=True)
        R_rt = geom.quaternion_xyzw_to_rotation(q)
        max_quat_err = max(max_quat_err, float(np.max(np.abs(R_rt - T[:3, :3]))))

    checks["se3_exp_log_roundtrip"] = {
        "observed": max_exp_log_err,
        "tolerance": tols["se3_algebra_max_abs"],
        "passed": max_exp_log_err <= tols["se3_algebra_max_abs"],
    }
    checks["se3_inverse_identity"] = {
        "observed": max_inv_err,
        "tolerance": tols["se3_algebra_max_abs"],
        "passed": max_inv_err <= tols["se3_algebra_max_abs"],
    }
    checks["quaternion_roundtrip"] = {
        "observed": max_quat_err,
        "tolerance": tols["quaternion_roundtrip_max_abs"],
        "passed": max_quat_err <= tols["quaternion_roundtrip_max_abs"],
    }

    # 2. Pixel-center projection/unprojection & crop/resize invariance + BEV FLU roundtrip
    K = np.array([[720.0, 0.0, 640.0], [0.0, 715.0, 360.0], [0.0, 0.0, 1.0]])
    pts_cam = np.array([[0.0, 0.0, 10.0], [2.5, -1.2, 15.0], [-4.1, 0.8, 22.0]])
    uv, valid = geom.project_pinhole(K, pts_cam)
    assert bool(np.all(valid))
    pts_rec, valid_u = geom.unproject_pinhole(K, uv, pts_cam[:, 2])
    assert bool(np.all(valid_u))
    uv_rec, _ = geom.project_pinhole(K, pts_rec)
    proj_err = float(np.max(np.abs(uv_rec - uv)))
    checks["pixel_projection_roundtrip"] = {
        "observed": proj_err,
        "tolerance": tols["pixel_projection_roundtrip_px"],
        "passed": proj_err <= tols["pixel_projection_roundtrip_px"],
    }

    bev = geom.BevGridSpec()
    test_rows = np.array([0, 10, bev.n_rows - 1], dtype=np.int64)
    test_cols = np.array([0, 42, bev.n_cols - 1], dtype=np.int64)
    centers = bev.cell_to_world_center(test_rows, test_cols)
    r_back, c_back, v_back = bev.world_to_cell(centers)
    centers_back = bev.cell_to_world_center(r_back, c_back)
    bev_err = float(np.max(np.abs(centers_back - centers))) if bool(np.all(v_back)) else math.inf
    checks["bev_cell_center_roundtrip"] = {
        "observed": bev_err,
        "tolerance": tols["bev_cell_center_roundtrip_m"],
        "passed": bool(np.all(v_back)) and bev_err <= tols["bev_cell_center_roundtrip_m"],
    }

    # 3. CARLA UE <-> FLU pose roundtrip & kinematic angular velocity pseudovector check
    T_flu, _ = geom.carla_ue_pose_to_flu([12.5, 4.2, 1.8], roll_deg=4.5, pitch_deg=-3.2, yaw_deg=37.0)
    pos_ue, r_deg, p_deg, y_deg = geom.flu_pose_to_carla_ue(T_flu)
    T_flu_rt, _ = geom.carla_ue_pose_to_flu(pos_ue, r_deg, p_deg, y_deg)
    carla_pose_err = float(np.max(np.abs(T_flu_rt - T_flu)))
    checks["carla_pose_roundtrip"] = {
        "observed": carla_pose_err,
        "tolerance": tols["carla_pose_roundtrip_max_abs"],
        "passed": carla_pose_err <= tols["carla_pose_roundtrip_max_abs"],
    }

    # Verify omega_flu = -S omega_ue via finite-difference rotation evolution:
    # R_flu(dt) = S (exp([omega_ue*dt]_x) R_ue) S == exp([omega_flu*dt]_x) (S R_ue S)
    R_ue0 = geom.so3_exp(np.array([0.3, -0.5, 0.8]))
    omega_ue = np.array([0.25, -0.40, 0.65])
    dt = 1e-6
    R_flu0 = geom.carla_ue_rotation_to_flu(R_ue0)
    R_flu_dt_from_ue = geom.carla_ue_rotation_to_flu(geom.so3_exp(omega_ue * dt) @ R_ue0)
    omega_flu_fd = geom.so3_log(R_flu_dt_from_ue @ R_flu0.T) / dt
    omega_flu_analytic = geom.carla_ue_angular_velocity_to_flu(omega_ue)
    omega_err = float(np.max(np.abs(omega_flu_analytic - omega_flu_fd)))
    checks["carla_angular_velocity_pseudovector_fd"] = {
        "observed": omega_err,
        "tolerance": tols["carla_omega_kinematic_fd_max_abs"],
        "passed": omega_err <= tols["carla_omega_kinematic_fd_max_abs"],
    }

    # 4. Exact Analytical vs Central Finite-Difference Jacobians
    r_test = np.array([0.55, -0.72, 0.91])
    t_test = np.array([2.4, -1.7, 0.85])
    T_test = geom.se3_from_rt(geom.so3_exp(r_test), t_test)
    T_test_inv = geom.se3_inv(T_test)

    # 4a. Same-direction Rodrigues [rvec, tvec] -> Left SE(3) [rho, phi]
    def _fn_rod_to_left(x: np.ndarray) -> np.ndarray:
        T_p = geom.se3_from_rt(geom.so3_exp(x[:3]), x[3:])
        return geom.se3_log(geom.se3_compose(T_p, T_test_inv))

    J_rod_ana = cov.rodrigues_to_left_se3_jacobian(r_test, t_test)
    J_rod_fd = cov.numerical_jacobian(_fn_rod_to_left, np.concatenate([r_test, t_test]), eps=fd_step)
    err_j_rod = float(np.max(np.abs(J_rod_ana - J_rod_fd)))
    checks["jacobian_rodrigues_to_left_se3_fd"] = {
        "observed": err_j_rod,
        "tolerance": tols["jacobian_finite_diff_max_abs"],
        "passed": err_j_rod <= tols["jacobian_finite_diff_max_abs"],
    }

    # 4b. Left SE(3) [rho, phi] -> Same-direction Rodrigues [rvec, tvec]
    def _fn_left_to_rod(xi: np.ndarray) -> np.ndarray:
        T_p = geom.se3_compose(geom.se3_exp(xi), T_test)
        return np.concatenate([geom.so3_log(T_p[:3, :3]), T_p[:3, 3]])

    J_l2r_ana = cov.left_se3_to_rodrigues_jacobian(r_test, t_test)
    J_l2r_fd = cov.numerical_jacobian(_fn_left_to_rod, np.zeros(6), eps=fd_step)
    err_j_l2r = float(np.max(np.abs(J_l2r_ana - J_l2r_fd)))
    checks["jacobian_left_se3_to_rodrigues_fd"] = {
        "observed": err_j_l2r,
        "tolerance": tols["jacobian_finite_diff_max_abs"],
        "passed": err_j_l2r <= tols["jacobian_finite_diff_max_abs"],
    }

    # 4c. Inverse-direction Rodrigues [rvec_ba, tvec_ba] -> Left SE(3) on T_ab = T_ba^-1 (M07/M11)
    def _fn_inv_rod_to_left(x_ba: np.ndarray) -> np.ndarray:
        T_ba_p = geom.se3_from_rt(geom.so3_exp(x_ba[:3]), x_ba[3:])
        T_ab_p = geom.se3_inv(T_ba_p)
        return geom.se3_log(geom.se3_compose(T_ab_p, T_test))  # T_ab_est^-1 == T_ba_est == T_test

    J_inv_rod_ana = cov.inverse_rodrigues_to_left_se3_jacobian(r_test, t_test)
    J_inv_rod_fd = cov.numerical_jacobian(_fn_inv_rod_to_left, np.concatenate([r_test, t_test]), eps=fd_step)
    err_j_inv_rod = float(np.max(np.abs(J_inv_rod_ana - J_inv_rod_fd)))
    checks["jacobian_inverse_rodrigues_to_left_se3_fd"] = {
        "observed": err_j_inv_rod,
        "tolerance": tols["jacobian_finite_diff_max_abs"],
        "passed": err_j_inv_rod <= tols["jacobian_finite_diff_max_abs"],
    }

    # 4d. Right-local SE(3) -> Left-parent SE(3) via Ad(T) (M03)
    def _fn_right_to_left(xi_r: np.ndarray) -> np.ndarray:
        T_p = geom.se3_compose(T_test, geom.se3_exp(xi_r))
        return geom.se3_log(geom.se3_compose(T_p, T_test_inv))

    J_r2l_ana = geom.se3_adjoint(T_test)
    J_r2l_fd = cov.numerical_jacobian(_fn_right_to_left, np.zeros(6), eps=fd_step)
    err_j_r2l = float(np.max(np.abs(J_r2l_ana - J_r2l_fd)))
    checks["jacobian_right_local_to_left_parent_fd"] = {
        "observed": err_j_r2l,
        "tolerance": tols["jacobian_finite_diff_max_abs"],
        "passed": err_j_r2l <= tols["jacobian_finite_diff_max_abs"],
    }

    # 4e. Pose Inversion Left-Parent Jacobian (-Ad(T^-1))
    def _fn_inv_left(xi_ab: np.ndarray) -> np.ndarray:
        T_ab_p = geom.se3_compose(geom.se3_exp(xi_ab), T_test)
        T_ba_p = geom.se3_inv(T_ab_p)
        return geom.se3_log(geom.se3_compose(T_ba_p, T_test))

    J_inv_ana = -geom.se3_adjoint(T_test_inv)
    J_inv_fd = cov.numerical_jacobian(_fn_inv_left, np.zeros(6), eps=fd_step)
    err_j_inv = float(np.max(np.abs(J_inv_ana - J_inv_fd)))
    checks["jacobian_se3_inversion_fd"] = {
        "observed": err_j_inv,
        "tolerance": tols["jacobian_finite_diff_max_abs"],
        "passed": err_j_inv <= tols["jacobian_finite_diff_max_abs"],
    }

    # 5. Deterministic Monte Carlo Covariance Verification (50,000 samples)
    scales_rod = np.array([sig_r, sig_r, sig_r, sig_t, sig_t, sig_t])
    scales_se3 = np.array([sig_t, sig_t, sig_t, sig_r, sig_r, sig_r])
    P_rod = _make_spd(rng, 6, scales_rod)
    P_se3 = _make_spd(rng, 6, scales_se3)

    # 5a. MC: Same-direction Rodrigues -> Left SE(3) (and compare naive permutation error!)
    samples_rod = rng.multivariate_normal(np.zeros(6), P_rod, size=n_samples)
    out_rod_to_left = np.empty((n_samples, 6), dtype=np.float64)
    for k in range(n_samples):
        dx = samples_rod[k]
        T_p = geom.se3_from_rt(geom.so3_exp(r_test + dx[:3]), t_test + dx[3:])
        out_rod_to_left[k] = geom.se3_log(geom.se3_compose(T_p, T_test_inv))
    P_mc_r2l = np.cov(out_rod_to_left, rowvar=False)
    P_ana_r2l = cov.rodrigues_to_left_se3_covariance(r_test, t_test, P_rod)
    rel_mc_r2l = _rel_frob(P_mc_r2l, P_ana_r2l)
    # Show naive block permutation [t, r] would fail catastrophically
    perm = np.array([3, 4, 5, 0, 1, 2])
    P_naive_perm = P_rod[np.ix_(perm, perm)]
    rel_naive_perm = _rel_frob(P_mc_r2l, P_naive_perm)
    checks["mc_rodrigues_to_left_se3"] = {
        "observed_rel_frob": rel_mc_r2l,
        "naive_permutation_rel_frob": rel_naive_perm,
        "tolerance": tols["monte_carlo_relative_frobenius_max"],
        "passed": rel_mc_r2l <= tols["monte_carlo_relative_frobenius_max"],
    }

    # 5b. MC: Inverse-direction OpenCV [rvec_ba, tvec_ba] -> Left SE(3) T_ab (M07/M11)
    out_inv_rod = np.empty((n_samples, 6), dtype=np.float64)
    for k in range(n_samples):
        dx = samples_rod[k]
        T_ba_p = geom.se3_from_rt(geom.so3_exp(r_test + dx[:3]), t_test + dx[3:])
        T_ab_p = geom.se3_inv(T_ba_p)
        out_inv_rod[k] = geom.se3_log(geom.se3_compose(T_ab_p, T_test))
    P_mc_inv_rod = np.cov(out_inv_rod, rowvar=False)
    _, P_ana_inv_rod = cov.inverse_rodrigues_to_left_se3_covariance(r_test, t_test, P_rod)
    rel_mc_inv_rod = _rel_frob(P_mc_inv_rod, P_ana_inv_rod)
    checks["mc_inverse_rodrigues_to_left_se3"] = {
        "observed_rel_frob": rel_mc_inv_rod,
        "tolerance": tols["monte_carlo_relative_frobenius_max"],
        "passed": rel_mc_inv_rod <= tols["monte_carlo_relative_frobenius_max"],
    }

    # 5c. MC: Right-local -> Left-parent SE(3) (M03)
    samples_se3 = rng.multivariate_normal(np.zeros(6), P_se3, size=n_samples)
    out_right_to_left = np.empty((n_samples, 6), dtype=np.float64)
    for k in range(n_samples):
        T_p = geom.se3_compose(T_test, geom.se3_exp(samples_se3[k]))
        out_right_to_left[k] = geom.se3_log(geom.se3_compose(T_p, T_test_inv))
    P_mc_right = np.cov(out_right_to_left, rowvar=False)
    P_ana_right = cov.right_local_to_left_parent_covariance(T_test, P_se3)
    rel_mc_right = _rel_frob(P_mc_right, P_ana_right)
    checks["mc_right_local_to_left_parent"] = {
        "observed_rel_frob": rel_mc_right,
        "tolerance": tols["monte_carlo_relative_frobenius_max"],
        "passed": rel_mc_right <= tols["monte_carlo_relative_frobenius_max"],
    }

    # 5d. MC: SE(3) Pose Inversion Covariance
    out_inv = np.empty((n_samples, 6), dtype=np.float64)
    for k in range(n_samples):
        T_ab_p = geom.se3_compose(geom.se3_exp(samples_se3[k]), T_test)
        T_ba_p = geom.se3_inv(T_ab_p)
        out_inv[k] = geom.se3_log(geom.se3_compose(T_ba_p, T_test))
    P_mc_inv = np.cov(out_inv, rowvar=False)
    P_ana_inv = cov.invert_pose_covariance(T_test, P_se3)
    rel_mc_inv = _rel_frob(P_mc_inv, P_ana_inv)
    checks["mc_se3_inversion"] = {
        "observed_rel_frob": rel_mc_inv,
        "tolerance": tols["monte_carlo_relative_frobenius_max"],
        "passed": rel_mc_inv <= tols["monte_carlo_relative_frobenius_max"],
    }

    # 5e. MC: SE(3) Correlated Pose Composition & Conservative Unknown-Correlation Bound
    T_bc = geom.se3_exp(np.array([-1.2, 0.8, 0.4, -0.35, 0.25, -0.5]))
    T_ac = geom.se3_compose(T_test, T_bc)
    T_ac_inv = geom.se3_inv(T_ac)
    P_bc = _make_spd(rng, 6, scales_se3)
    # Build valid cross-covariance C = 0.6 * L_ab @ L_bc^T
    L_ab = np.linalg.cholesky(P_se3)
    L_bc = np.linalg.cholesky(P_bc)
    C_cross = 0.6 * (L_ab @ L_bc.T)
    P_joint = np.block([[P_se3, C_cross], [C_cross.T, P_bc]])
    joint_samples = rng.multivariate_normal(np.zeros(12), P_joint, size=n_samples)
    out_comp = np.empty((n_samples, 6), dtype=np.float64)
    for k in range(n_samples):
        Tab_p = geom.se3_compose(geom.se3_exp(joint_samples[k, :6]), T_test)
        Tbc_p = geom.se3_compose(geom.se3_exp(joint_samples[k, 6:]), T_bc)
        out_comp[k] = geom.se3_log(geom.se3_compose(geom.se3_compose(Tab_p, Tbc_p), T_ac_inv))
    P_mc_comp = np.cov(out_comp, rowvar=False)
    P_ana_corr, mode_corr = cov.compose_pose_covariance(T_test, P_se3, P_bc, cross_ab_bc=C_cross)
    P_ana_cons, mode_cons = cov.compose_pose_covariance(T_test, P_se3, P_bc)  # default unknown correlation
    rel_mc_comp = _rel_frob(P_mc_comp, P_ana_corr)
    min_eig_margin = float(np.min(np.linalg.eigvalsh(P_ana_cons - P_ana_corr)))
    checks["mc_se3_correlated_composition"] = {
        "observed_rel_frob": rel_mc_comp,
        "mode": mode_corr,
        "tolerance": tols["monte_carlo_relative_frobenius_max"],
        "passed": rel_mc_comp <= tols["monte_carlo_relative_frobenius_max"],
    }
    checks["conservative_unknown_correlation_dominates_correlated"] = {
        "min_eig_P_cons_minus_P_corr": min_eig_margin,
        "mode": mode_cons,
        "tolerance_floor": tols["ci_consistency_eigenvalue_floor"],
        "passed": min_eig_margin >= tols["ci_consistency_eigenvalue_floor"],
    }

    # 6. Covariance Intersection Consistency across swept cross-correlations rho in [-0.95, 0.95]
    P1 = np.array([[2.0, 0.4], [0.4, 1.5]])
    P2 = np.array([[1.2, -0.3], [-0.3, 2.5]])
    L1 = np.linalg.cholesky(P1)
    L2 = np.linalg.cholesky(P2)
    _, P_ci, omega = cov.covariance_intersection_fuse(np.zeros(2), P1, np.zeros(2), P2)
    I1, I2 = np.linalg.inv(P1), np.linalg.inv(P2)
    K1 = P_ci @ (omega * I1)
    K2 = P_ci @ ((1.0 - omega) * I2)
    worst_ci_eig = math.inf
    for rho in np.linspace(-0.95, 0.95, 39):
        C12 = rho * (L1 @ L2.T)
        P_true_fuse = K1 @ P1 @ K1.T + K2 @ P2 @ K2.T + K1 @ C12 @ K2.T + K2 @ C12.T @ K1.T
        worst_ci_eig = min(worst_ci_eig, float(np.min(np.linalg.eigvalsh(P_ci - P_true_fuse))))
    checks["covariance_intersection_consistency"] = {
        "omega": omega,
        "worst_min_eig_P_ci_minus_P_true": worst_ci_eig,
        "tolerance_floor": tols["ci_consistency_eigenvalue_floor"],
        "passed": worst_ci_eig >= tols["ci_consistency_eigenvalue_floor"],
    }

    all_passed = all(c["passed"] for c in checks.values())
    return {
        "schema_version": "1.0",
        "evidence_level": "E1_synthetic_mathematical_verification",
        "scientifically_validated_real_world": False,
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "platform": platform.platform(),
        },
        "tolerances_file": str(tol_path),
        "monte_carlo_protocol": mc_cfg,
        "all_passed": all_passed,
        "total_checks": len(checks),
        "passed_checks": sum(1 for c in checks.values() if c["passed"]),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="F00 Mathematical Verification Runner")
    parser.add_argument(
        "--tolerances",
        type=Path,
        default=ACTIVE_ROOT / "configs" / "research" / "f00_verification_tolerances.json",
    )
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    report = run_verification(args.tolerances)
    text = json.dumps(report, indent=2, allow_nan=False)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
