"""
AETHER ADAS 2.0 — F00 Canonical Covariance & Uncertainty Propagation Mathematics.

Canonical pose perturbation convention (COORDINATE_SYSTEMS.md v1.0 & ADR-R002):
    T_true = Exp(delta_xi^) @ T_est
    delta_xi = [rho_x, rho_y, rho_z, phi_x, phi_y, phi_z]^T  (parent frame: m, rad)

Local linearization assumptions (explicitly documented):
1. All Jacobian-based covariance transformations (P_y = J P_x J^T) assume perturbations
   remain in the locally linear regime around T_est (typically ||delta_phi|| << 0.1 rad),
   where second-order curvature of SO(3)/SE(3) is negligible relative to first-order variance.
2. Nonlinear parameterization changes (e.g., OpenCV additive Rodrigues [rvec, tvec] in
   M07/M11, or SE(3) inversion) NEVER use naive block permutation; they apply exact
   analytical Lie-group Jacobians (SO(3) left/right Jacobian J_l / J_r and SE(3) Adjoint).
3. Cross-correlation is NEVER silently assumed zero. When composing two poses with unknown
   cross-covariance, `compose_pose_covariance` defaults to a conservative Minkowski /
   Covariance-Intersection upper bound unless the caller explicitly declares
   `assume_independent=True`.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Optional, Tuple

import numpy as np
from scipy.optimize import minimize_scalar

from .geometry import (
    S_CARLA_UE_TO_FLU,
    se3_adjoint,
    se3_from_rt,
    se3_inv,
    skew,
    so3_exp,
    so3_left_jacobian,
    so3_left_jacobian_inv,
    so3_right_jacobian,
    validate_se3,
)
from .types import readonly_array, validate_finite_float


@dataclass(frozen=True)
class CovarianceValidationResult:
    """Result of validating a square symmetric PSD covariance matrix."""

    matrix: np.ndarray
    is_valid: bool
    was_clipped: bool
    min_eigenvalue: float
    max_eigenvalue: float
    symmetry_error: float
    reason: str


def inspect_covariance(
    P: np.ndarray,
    *,
    dim: Optional[int] = None,
    sym_rtol: float = 1e-9,
    sym_atol: float = 1e-12,
    psd_rel_tol: float = 1e-9,
    allow_clip: bool = False,
) -> CovarianceValidationResult:
    """
    Validate finiteness, square shape, symmetry, and positive semidefiniteness.

    Small negative eigenvalues within [-psd_rel_tol * max(1, lambda_max), 0) may be
    clipped ONLY when `allow_clip=True`, and `was_clipped=True` is explicitly returned
    so callers log the numerical correction.
    """
    arr = np.array(P, dtype=np.float64, copy=True)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] == 0:
        empty = readonly_array(np.zeros((1, 1), dtype=np.float64))
        return CovarianceValidationResult(empty, False, False, math.nan, math.nan, math.nan, "not_square_nonempty")
    if dim is not None and arr.shape[0] != dim:
        empty = readonly_array(np.zeros((1, 1), dtype=np.float64))
        return CovarianceValidationResult(
            empty, False, False, math.nan, math.nan, math.nan, f"expected_dim_{dim}_got_{arr.shape[0]}"
        )
    if not np.all(np.isfinite(arr)):
        empty = readonly_array(np.zeros((1, 1), dtype=np.float64))
        return CovarianceValidationResult(empty, False, False, math.nan, math.nan, math.nan, "non_finite")

    sym_err = float(np.max(np.abs(arr - arr.T)))
    scale_entry = float(np.max(np.abs(arr)))
    sym_bound = sym_atol + sym_rtol * max(1.0, scale_entry)
    if sym_err > sym_bound:
        arr.flags.writeable = False
        return CovarianceValidationResult(
            arr, False, False, math.nan, math.nan, sym_err, f"asymmetric:{sym_err:.3e}>{sym_bound:.3e}"
        )

    sym = 0.5 * (arr + arr.T)
    eigvals, eigvecs = np.linalg.eigh(sym)
    min_eig = float(eigvals[0])
    max_eig = float(eigvals[-1])
    psd_floor = -psd_rel_tol * max(1.0, abs(max_eig))

    if min_eig < psd_floor:
        sym.flags.writeable = False
        return CovarianceValidationResult(
            sym, False, False, min_eig, max_eig, sym_err, f"not_psd:min_eig={min_eig:.3e}<{psd_floor:.3e}"
        )

    was_clipped = False
    if min_eig < 0.0:
        if not allow_clip:
            # Within tolerance; symmetrize without hiding the negative eigenvalue
            sym.flags.writeable = False
            return CovarianceValidationResult(sym, True, False, min_eig, max_eig, sym_err, "ok_within_psd_tol")
        clipped_vals = np.maximum(eigvals, 0.0)
        sym = (eigvecs * clipped_vals[None, :]) @ eigvecs.T
        sym = 0.5 * (sym + sym.T)
        min_eig = float(np.min(np.linalg.eigvalsh(sym)))
        was_clipped = True

    sym.flags.writeable = False
    return CovarianceValidationResult(
        sym, True, was_clipped, min_eig, max_eig, sym_err, "clipped_psd" if was_clipped else "ok"
    )


def validate_covariance(
    P: np.ndarray,
    *,
    dim: Optional[int] = None,
    sym_rtol: float = 1e-9,
    sym_atol: float = 1e-12,
    psd_rel_tol: float = 1e-9,
    allow_clip: bool = False,
    name: str = "covariance",
) -> np.ndarray:
    """Validate covariance and return readonly float64 matrix or raise ValueError."""
    res = inspect_covariance(
        P, dim=dim, sym_rtol=sym_rtol, sym_atol=sym_atol, psd_rel_tol=psd_rel_tol, allow_clip=allow_clip
    )
    if not res.is_valid:
        raise ValueError(f"Invalid {name}: {res.reason}")
    return res.matrix


def numerical_jacobian(
    fn: Callable[[np.ndarray], np.ndarray],
    x: np.ndarray,
    *,
    eps: float = 1e-6,
) -> np.ndarray:
    """Central finite-difference Jacobian d(fn)/dx evaluated at x."""
    x0 = np.array(readonly_array(x, dtype=np.float64, finite=True, name="x"), copy=True)
    if x0.ndim != 1:
        raise ValueError(f"x must be 1D, got shape {x0.shape}")
    h = validate_finite_float(eps, "eps", strictly_positive=True)
    y0 = np.asarray(fn(x0), dtype=np.float64)
    if y0.ndim != 1:
        raise ValueError(f"fn(x) must return 1D array, got shape {y0.shape}")
    J = np.zeros((y0.shape[0], x0.shape[0]), dtype=np.float64)
    for k in range(x0.shape[0]):
        dx = np.zeros_like(x0)
        dx[k] = h
        yp = np.asarray(fn(x0 + dx), dtype=np.float64)
        ym = np.asarray(fn(x0 - dx), dtype=np.float64)
        J[:, k] = (yp - ym) / (2.0 * h)
    J.flags.writeable = False
    return J


def propagate_linear_covariance(J: np.ndarray, P_x: np.ndarray, *, allow_clip: bool = True) -> np.ndarray:
    """Linear covariance propagation P_y = J P_x J^T with input and output PSD validation."""
    Jm = readonly_array(J, dtype=np.float64, shape=(None, None), finite=True, name="J")
    Px = validate_covariance(P_x, dim=Jm.shape[1], name="P_x")
    Py = Jm @ Px @ Jm.T
    Py = 0.5 * (Py + Py.T)
    return validate_covariance(Py, dim=Jm.shape[0], allow_clip=allow_clip, name="P_y")


def propagate_nonlinear_covariance(
    fn: Callable[[np.ndarray], np.ndarray],
    x: np.ndarray,
    P_x: np.ndarray,
    *,
    jacobian: Optional[np.ndarray] = None,
    eps: float = 1e-6,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    First-order nonlinear propagation y = fn(x), P_y = J P_x J^T.
    Uses analytical `jacobian` when supplied; otherwise computes central finite differences.
    Returns (y_mean, P_y, J).
    """
    x0 = readonly_array(x, dtype=np.float64, shape=(None,), finite=True, name="x")
    Px = validate_covariance(P_x, dim=x0.shape[0], name="P_x")
    y0 = readonly_array(fn(x0), dtype=np.float64, shape=(None,), finite=True, name="fn(x)")
    J = (
        readonly_array(jacobian, dtype=np.float64, shape=(y0.shape[0], x0.shape[0]), finite=True, name="jacobian")
        if jacobian is not None
        else numerical_jacobian(fn, x0, eps=eps)
    )
    Py = propagate_linear_covariance(J, Px)
    return y0, Py, J


# ---------------------------------------------------------------------------
# SE(3) Covariance Operations (Canonical Left-Parent [rho, phi])
# ---------------------------------------------------------------------------


def adjoint_transform_covariance(T: np.ndarray, P: np.ndarray) -> np.ndarray:
    """Apply SE(3) adjoint congruence: P_out = Ad(T) P Ad(T)^T."""
    Ad = se3_adjoint(T)
    return propagate_linear_covariance(Ad, P)


def right_local_to_left_parent_covariance(T_est: np.ndarray, P_right: np.ndarray) -> np.ndarray:
    """
    Convert right-local perturbation covariance (M03: T_true = T_est Exp(delta_R^))
    into canonical left-parent covariance (F00: T_true = Exp(delta_L^) T_est):

        delta_L = Ad(T_est) delta_R  =>  P_left = Ad(T_est) P_right Ad(T_est)^T
    """
    return adjoint_transform_covariance(T_est, P_right)


def left_parent_to_right_local_covariance(T_est: np.ndarray, P_left: np.ndarray) -> np.ndarray:
    """
    Convert canonical left-parent covariance into right-local covariance:

        delta_R = Ad(T_est^-1) delta_L  =>  P_right = Ad(T_est^-1) P_left Ad(T_est^-1)^T
    """
    return adjoint_transform_covariance(se3_inv(T_est), P_left)


def invert_pose_covariance(T_ab: np.ndarray, P_ab_left: np.ndarray) -> np.ndarray:
    """
    Propagate canonical left-parent SE(3) covariance through pose inversion T_ba = T_ab^-1:

        delta_xi_ba = -Ad(T_ba) delta_xi_ab
        P_ba = Ad(T_ba) P_ab Ad(T_ba)^T
    """
    T_ba = se3_inv(T_ab)
    return adjoint_transform_covariance(T_ba, P_ab_left)


def compose_pose_covariance(
    T_ab: np.ndarray,
    P_ab_left: np.ndarray,
    P_bc_left: np.ndarray,
    *,
    cross_ab_bc: Optional[np.ndarray] = None,
    assume_independent: bool = False,
) -> Tuple[np.ndarray, str]:
    """
    Propagate canonical left-parent SE(3) covariance across T_ac = T_ab @ T_bc:

        delta_xi_ac ~ delta_xi_ab + Ad(T_ab) delta_xi_bc

    Correlation policy (never silently assume independence!):
    - If `cross_ab_bc` (6x6 E[dxi_ab dxi_bc^T]) is provided: exact correlated propagation
      (validated via full 12x12 joint block PSD check).
    - Else if `assume_independent=True` is EXPLICITLY passed: P_ab + Ad P_bc Ad^T.
    - Else (DEFAULT when cross-correlation is unknown): conservative Minkowski/CI upper bound
      (1/w) P_ab + (1/(1-w)) Ad P_bc Ad^T with trace-minimizing w in (0, 1).

    Returns (P_ac, correlation_mode).
    """
    Pab = validate_covariance(P_ab_left, dim=6, name="P_ab_left")
    Pbc = validate_covariance(P_bc_left, dim=6, name="P_bc_left")
    Ad = se3_adjoint(T_ab)
    Pbc_mapped = propagate_linear_covariance(Ad, Pbc)

    if cross_ab_bc is not None:
        C = readonly_array(cross_ab_bc, dtype=np.float64, shape=(6, 6), finite=True, name="cross_ab_bc")
        joint = np.block([[Pab, C], [C.T, Pbc]])
        validate_covariance(joint, dim=12, name="joint_ab_bc_covariance")
        J_comp = np.hstack([np.eye(6, dtype=np.float64), Ad])
        Pac = propagate_linear_covariance(J_comp, joint)
        return Pac, "exact_correlated"

    if assume_independent:
        Pac = Pab + Pbc_mapped
        Pac = 0.5 * (Pac + Pac.T)
        return validate_covariance(Pac, dim=6, allow_clip=True, name="P_ac"), "explicit_independent"

    # Conservative covariance upper bound for unknown cross-correlation:
    # For any valid cross-covariance C, P_ab + P_b' + C + C^T <= (1/w) P_ab + (1/(1-w)) P_b'
    tr_a = float(np.trace(Pab))
    tr_b = float(np.trace(Pbc_mapped))
    if tr_a <= 1e-18 and tr_b <= 1e-18:
        return validate_covariance(np.zeros((6, 6), dtype=np.float64), dim=6), "conservative_unknown_correlation"
    if tr_a <= 1e-18:
        return Pbc_mapped, "conservative_unknown_correlation"
    if tr_b <= 1e-18:
        return Pab, "conservative_unknown_correlation"
    sa = math.sqrt(tr_a)
    sb = math.sqrt(tr_b)
    w = max(1e-6, min(1.0 - 1e-6, sa / (sa + sb)))
    Pac = (1.0 / w) * Pab + (1.0 / (1.0 - w)) * Pbc_mapped
    Pac = 0.5 * (Pac + Pac.T)
    return validate_covariance(Pac, dim=6, allow_clip=True, name="P_ac"), "conservative_unknown_correlation"


def covariance_intersection_fuse(
    x1: np.ndarray,
    P1: np.ndarray,
    x2: np.ndarray,
    P2: np.ndarray,
    *,
    objective: str = "trace",
) -> Tuple[np.ndarray, np.ndarray, float]:
    """
    Fuse two state estimates (x1, P1) and (x2, P2) with UNKNOWN cross-correlation
    via exact Covariance Intersection (Julier & Uhlmann):

        P_ci^-1 = w P1^-1 + (1 - w) P2^-1
        x_ci    = P_ci (w P1^-1 x1 + (1 - w) P2^-1 x2)

    Guaranteed consistent (P_ci >= true MSE covariance) for every valid cross-correlation.
    Requires strictly positive definite P1, P2. Returns (x_ci, P_ci, omega).
    """
    v1 = readonly_array(x1, dtype=np.float64, shape=(None,), finite=True, name="x1")
    v2 = readonly_array(x2, dtype=np.float64, shape=(v1.shape[0],), finite=True, name="x2")
    n = v1.shape[0]
    C1 = validate_covariance(P1, dim=n, name="P1")
    C2 = validate_covariance(P2, dim=n, name="P2")
    if float(np.min(np.linalg.eigvalsh(C1))) <= 0.0 or float(np.min(np.linalg.eigvalsh(C2))) <= 0.0:
        raise ValueError("Covariance Intersection requires strictly positive definite P1 and P2")
    I1 = np.linalg.inv(C1)
    I2 = np.linalg.inv(C2)

    if objective not in ("trace", "det"):
        raise ValueError(f"Unknown CI objective {objective!r}; use 'trace' or 'det'")

    def _loss(w: float) -> float:
        info = w * I1 + (1.0 - w) * I2
        cov = np.linalg.inv(info)
        if objective == "trace":
            return float(np.trace(cov))
        sign, logdet = np.linalg.slogdet(cov)
        return float(logdet) if sign > 0 else 1e30

    res = minimize_scalar(_loss, bounds=(0.0, 1.0), method="bounded")
    omega = float(np.clip(res.x, 0.0, 1.0))
    info_opt = omega * I1 + (1.0 - omega) * I2
    P_ci = np.linalg.inv(info_opt)
    P_ci = 0.5 * (P_ci + P_ci.T)
    P_ci = validate_covariance(P_ci, dim=n, allow_clip=True, name="P_ci")
    x_ci = P_ci @ (omega * (I1 @ v1) + (1.0 - omega) * (I2 @ v2))
    x_ci.flags.writeable = False
    return x_ci, P_ci, omega


# ---------------------------------------------------------------------------
# Exact Analytical Rodrigues [rvec, tvec] <-> Canonical Left-Parent SE(3) [rho, phi]
# ---------------------------------------------------------------------------


def rodrigues_to_left_se3_jacobian(rvec: np.ndarray, tvec: np.ndarray) -> np.ndarray:
    """
    Exact 6x6 analytical Jacobian mapping additive OpenCV [rvec(3), tvec(3)]
    perturbations on T = (exp([r]_x), t) into canonical left-parent SE(3)
    tangent perturbations [rho(3), phi(3)] on the SAME transform T:

        T_true = (exp([r + dr]_x), t + dt) = Exp([rho, phi]^) @ T
        phi = J_l(r) dr
        rho = dt + [t]_x phi = [t]_x J_l(r) dr + I dt

        J = [[ [t]_x J_l(r),   I_3 ],
             [    J_l(r),      0   ]]
    """
    r = readonly_array(rvec, dtype=np.float64, shape=(3,), finite=True, name="rvec")
    t = readonly_array(tvec, dtype=np.float64, shape=(3,), finite=True, name="tvec")
    Jl = so3_left_jacobian(r)
    J = np.zeros((6, 6), dtype=np.float64)
    J[:3, :3] = skew(t) @ Jl
    J[:3, 3:] = np.eye(3, dtype=np.float64)
    J[3:, :3] = Jl
    J.flags.writeable = False
    return J


def left_se3_to_rodrigues_jacobian(rvec: np.ndarray, tvec: np.ndarray) -> np.ndarray:
    """Exact 6x6 inverse Jacobian mapping left-parent [rho, phi] -> additive [rvec, tvec]."""
    r = readonly_array(rvec, dtype=np.float64, shape=(3,), finite=True, name="rvec")
    t = readonly_array(tvec, dtype=np.float64, shape=(3,), finite=True, name="tvec")
    Jl_inv = so3_left_jacobian_inv(r)
    J_inv = np.zeros((6, 6), dtype=np.float64)
    J_inv[:3, 3:] = Jl_inv
    J_inv[3:, :3] = np.eye(3, dtype=np.float64)
    J_inv[3:, 3:] = -skew(t)
    J_inv.flags.writeable = False
    return J_inv


def rodrigues_to_left_se3_covariance(
    rvec: np.ndarray, tvec: np.ndarray, P_rvec_tvec: np.ndarray
) -> np.ndarray:
    """Convert same-direction additive [rvec, tvec] covariance to left-parent SE(3) [rho, phi]."""
    J = rodrigues_to_left_se3_jacobian(rvec, tvec)
    return propagate_linear_covariance(J, P_rvec_tvec)


def left_se3_to_rodrigues_covariance(
    rvec: np.ndarray, tvec: np.ndarray, P_left: np.ndarray
) -> np.ndarray:
    """Convert same-direction left-parent SE(3) [rho, phi] covariance to additive [rvec, tvec]."""
    J_inv = left_se3_to_rodrigues_jacobian(rvec, tvec)
    return propagate_linear_covariance(J_inv, P_left)


def inverse_rodrigues_to_left_se3_jacobian(rvec_ba: np.ndarray, tvec_ba: np.ndarray) -> np.ndarray:
    """
    Exact 6x6 analytical Jacobian mapping INVERSE-direction OpenCV additive
    [rvec_ba(3), tvec_ba(3)] (T_ba = T_CW or T_cam_ref as in M07 & M11) directly into
    canonical left-parent SE(3) tangent [rho_ab(3), phi_ab(3)] on T_ab = T_ba^-1:

        J = -Ad(T_ab) @ J_rod_to_left(r_ba, t_ba)
          = [[     0,        -R_ba^T ],
             [ -J_r(r_ba),       0   ]]

    (The lever-arm cross terms cancel identically: R_ab [t_ba]_x + [t_ab]_x R_ab = 0.)
    """
    r_ba = readonly_array(rvec_ba, dtype=np.float64, shape=(3,), finite=True, name="rvec_ba")
    t_ba = readonly_array(tvec_ba, dtype=np.float64, shape=(3,), finite=True, name="tvec_ba")
    R_ba = so3_exp(r_ba)
    T_ba = se3_from_rt(R_ba, t_ba)
    T_ab = se3_inv(T_ba)
    J_direct = rodrigues_to_left_se3_jacobian(r_ba, t_ba)
    J = -(se3_adjoint(T_ab) @ J_direct)
    J.flags.writeable = False
    return J


def inverse_rodrigues_to_left_se3_covariance(
    rvec_ba: np.ndarray, tvec_ba: np.ndarray, P_rvec_tvec_ba: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Convert inverse-direction OpenCV [rvec_ba, tvec_ba] pose & covariance (M07/M11)
    to canonical (T_ab 4x4 SE(3), P_ab_left 6x6 [rho, phi]).
    """
    r_ba = readonly_array(rvec_ba, dtype=np.float64, shape=(3,), finite=True, name="rvec_ba")
    t_ba = readonly_array(tvec_ba, dtype=np.float64, shape=(3,), finite=True, name="tvec_ba")
    T_ab = se3_inv(se3_from_rt(so3_exp(r_ba), t_ba))
    J = inverse_rodrigues_to_left_se3_jacobian(r_ba, t_ba)
    P_ab = propagate_linear_covariance(J, P_rvec_tvec_ba)
    return T_ab, P_ab


def carla_ue_covariance_to_flu(P_ue_left: np.ndarray) -> np.ndarray:
    """
    Convert 6x6 left-parent SE(3) covariance [rho, phi] from CARLA UE left-handed frame
    into canonical FLU right-handed frame.

    Polar rho transforms with S = diag(1,-1,1); axial phi transforms with -S = diag(-1,1,-1).
    """
    M = np.zeros((6, 6), dtype=np.float64)
    M[:3, :3] = S_CARLA_UE_TO_FLU
    M[3:, 3:] = -S_CARLA_UE_TO_FLU
    return propagate_linear_covariance(M, P_ue_left)
