"""F00 Unit & Mathematical Verification Tests: Covariance, Adjoints, Rodrigues & Monte Carlo."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from aether_adas.research.core import (
    carla_ue_covariance_to_flu,
    compose_pose_covariance,
    covariance_intersection_fuse,
    inspect_covariance,
    inverse_rodrigues_to_left_se3_covariance,
    inverse_rodrigues_to_left_se3_jacobian,
    invert_pose_covariance,
    left_parent_to_right_local_covariance,
    left_se3_to_rodrigues_covariance,
    left_se3_to_rodrigues_jacobian,
    numerical_jacobian,
    propagate_linear_covariance,
    propagate_nonlinear_covariance,
    right_local_to_left_parent_covariance,
    rodrigues_to_left_se3_covariance,
    rodrigues_to_left_se3_jacobian,
    se3_compose,
    se3_exp,
    se3_from_rt,
    se3_inv,
    se3_log,
    so3_exp,
    validate_covariance,
)
from scripts.f00_verify_math import run_verification

ACTIVE_ROOT = Path(__file__).resolve().parents[3]
TOL_PATH = ACTIVE_ROOT / "configs" / "research" / "f00_verification_tolerances.json"


def test_invalid_covariance_rejection_and_logged_clipping() -> None:
    # Non-finite rejected
    P_nan = np.eye(3)
    P_nan[0, 0] = np.nan
    with pytest.raises(ValueError, match="non_finite"):
        validate_covariance(P_nan, dim=3)

    # Asymmetric rejected
    P_asym = np.array([[1.0, 0.2], [0.0, 1.0]])
    with pytest.raises(ValueError, match="asymmetric"):
        validate_covariance(P_asym, dim=2)

    # Negative definite rejected
    P_neg = np.diag([1.0, -1e-4])
    with pytest.raises(ValueError, match="not_psd"):
        validate_covariance(P_neg, dim=2)

    # Tiny negative eigenvalue within 1e-9 relative tol clipped ONLY when allow_clip=True & reported
    P_tiny = np.diag([1.0, -1e-11])
    res_clip = inspect_covariance(P_tiny, dim=2, allow_clip=True)
    assert res_clip.is_valid and res_clip.was_clipped and res_clip.min_eigenvalue >= 0.0


def test_right_local_and_left_parent_roundtrip_and_inversion() -> None:
    T = se3_exp(np.array([2.5, -1.2, 0.7, 0.4, -0.6, 0.9]))
    rng = np.random.default_rng(11)
    A = rng.normal(size=(6, 6))
    P_right = (A @ A.T + np.eye(6)) * 1e-4

    P_left = right_local_to_left_parent_covariance(T, P_right)
    P_right_rt = left_parent_to_right_local_covariance(T, P_left)
    assert np.allclose(P_right_rt, P_right, atol=1e-12)

    P_inv = invert_pose_covariance(T, P_left)
    P_inv_rt = invert_pose_covariance(se3_inv(T), P_inv)
    assert np.allclose(P_inv_rt, P_left, atol=1e-12)


def test_rodrigues_and_left_se3_exact_roundtrip_and_naive_perm_mismatch() -> None:
    rvec = np.array([0.5, -0.7, 0.8])
    tvec = np.array([3.0, -2.0, 1.5])
    J = rodrigues_to_left_se3_jacobian(rvec, tvec)
    J_inv = left_se3_to_rodrigues_jacobian(rvec, tvec)
    assert np.allclose(J @ J_inv, np.eye(6), atol=1e-12)

    P_rod = np.diag([1e-5, 2e-5, 3e-5, 4e-4, 5e-4, 6e-4])
    P_left = rodrigues_to_left_se3_covariance(rvec, tvec, P_rod)
    P_rod_rt = left_se3_to_rodrigues_covariance(rvec, tvec, P_left)
    assert np.allclose(P_rod_rt, P_rod, atol=1e-12)

    # Naive permutation omits both J_l(r) and [t]_x J_l(r) lever-arm coupling
    perm = [3, 4, 5, 0, 1, 2]
    P_naive = P_rod[np.ix_(perm, perm)]
    assert float(np.linalg.norm(P_left - P_naive)) > 1e-4

    # Inverse-direction OpenCV (T_CW / T_cam_ref) -> left-parent T_WC / T_base_cam
    T_ab, P_ab = inverse_rodrigues_to_left_se3_covariance(rvec, tvec, P_rod)
    assert np.allclose(T_ab, se3_inv(se3_from_rt(so3_exp(rvec), tvec)), atol=1e-12)
    validate_covariance(P_ab, dim=6)


def test_compose_covariance_never_silently_assumes_independence() -> None:
    T_ab = se3_exp(np.array([2.0, -1.0, 0.3, 0.2, -0.1, 0.4]))
    P_ab = np.diag([1e-3, 1e-3, 1e-3, 1e-5, 1e-5, 1e-5])
    P_bc = np.diag([2e-3, 1e-3, 1e-3, 2e-5, 1e-5, 1e-5])

    P_cons, mode_cons = compose_pose_covariance(T_ab, P_ab, P_bc)
    P_indep, mode_indep = compose_pose_covariance(T_ab, P_ab, P_bc, assume_independent=True)
    assert mode_cons == "conservative_unknown_correlation"
    assert mode_indep == "explicit_independent"
    # Conservative bound must strictly dominate the independent sum (P_cons >= P_indep)
    assert float(np.min(np.linalg.eigvalsh(P_cons - P_indep))) >= -1e-12


def test_nonlinear_propagation_ci_and_carla_covariance() -> None:
    fn = lambda x: np.array([x[0] * np.cos(x[1]), x[0] * np.sin(x[1])])
    y, P_y, J = propagate_nonlinear_covariance(fn, np.array([10.0, 0.5]), np.diag([0.04, 1e-4]))
    assert y.shape == (2,) and P_y.shape == (2, 2) and J.shape == (2, 2)

    x_ci, P_ci, w = covariance_intersection_fuse(
        np.array([1.0, 2.0]),
        np.array([[2.0, 0.3], [0.3, 1.0]]),
        np.array([1.2, 1.9]),
        np.array([[1.0, -0.2], [-0.2, 2.0]]),
    )
    assert 0.0 <= w <= 1.0
    assert x_ci.shape == (2,)
    validate_covariance(P_ci, dim=2)

    P_flu = carla_ue_covariance_to_flu(np.eye(6) * 0.01)
    assert np.allclose(P_flu, np.eye(6) * 0.01, atol=1e-12)


def test_pre_registered_math_and_monte_carlo_verification_suite() -> None:
    """Runs the complete F00 finite-difference + 50,000-sample Monte Carlo verification."""
    report = run_verification(TOL_PATH)
    assert report["all_passed"] is True, json.dumps(report["checks"], indent=2)
    # Confirm naive permutation genuinely failed while exact analytical Jacobian passed
    assert report["checks"]["mc_rodrigues_to_left_se3"]["naive_permutation_rel_frob"] > 0.2
