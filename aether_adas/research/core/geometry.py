"""
AETHER ADAS 2.0 — F00 Canonical Coordinate Systems, Lie Groups (SO(3)/SE(3)),
Frame Registry, Camera Pixel-Center Geometry, BEV Grid, Three.js v2 & CARLA Transforms.

Normative conventions (COORDINATE_SYSTEMS.md v1.0 & ratified ADR-R002):
- Right-handed Cartesian frames, SI units (m, rad, s), column vectors.
- T_A_B maps coordinates in B into A: p_A = R_A_B p_B + t_A_B.
- base_link: FLU (+x forward, +y left, +z up).
- camera/<id>/optical: RDF (+x right, +y down, +z forward).
- Quaternion order: [qx, qy, qz, qw], unit norm, canonical sign qw >= 0.
- Euler ZYX (yaw, pitch, roll) radians are DIAGNOSTIC ONLY, never authoritative pose.
- Image pixels: integer pixel centers, top-left (0, 0).
- BEV grid: half-open [x_min, x_max) x [y_min, y_max) in base_link, +z up normal,
  row forward-reversed, col toward-right.
- CARLA UE left-handed (+x fwd, +y right, +z up) converts via reflection S = diag(1, -1, 1)
  for polar vectors, R_flu = S R_ue S for rotations, and -S omega_ue for angular velocity
  (pseudovector sign flip because det(S) = -1).
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from .types import (
    DepthKind,
    DistortionModel,
    readonly_array,
    validate_finite_float,
    validate_non_bool_int,
    validate_nonempty_str,
)

# ---------------------------------------------------------------------------
# Canonical Frame Names & Constants
# ---------------------------------------------------------------------------

FRAME_MAP: str = "map"
FRAME_ODOM: str = "odom"
FRAME_BASE_LINK: str = "base_link"
FRAME_NONE: str = "none"


def camera_optical_frame(camera_id: str) -> str:
    cid = validate_nonempty_str(camera_id, "camera_id", max_len=64)
    return f"camera/{cid}/optical"


def image_frame(camera_id: str, variant: str = "rectified") -> str:
    cid = validate_nonempty_str(camera_id, "camera_id", max_len=64)
    var = validate_nonempty_str(variant, "variant", max_len=32)
    return f"image/{cid}/{var}"


def bev_frame(bev_id: str = "ego") -> str:
    bid = validate_nonempty_str(bev_id, "bev_id", max_len=64)
    return f"bev/{bid}"


def sensor_frame(modality: str, sensor_id: str) -> str:
    mod = validate_nonempty_str(modality, "modality", max_len=32)
    sid = validate_nonempty_str(sensor_id, "sensor_id", max_len=64)
    return f"{mod}/{sid}"


# Ideal aligned optical (RDF) -> base_link (FLU) rotation: det = +1.
# cam +z (fwd) -> base +x (fwd); cam +x (right) -> base -y (right); cam +y (down) -> base -z (down).
R_BASE_CAM_IDEAL: np.ndarray = readonly_array(
    [[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]],
    shape=(3, 3),
    name="R_BASE_CAM_IDEAL",
)

# Proper right-handed rotation from base_link (FLU) -> v2 Three.js display (+X right, +Y up, -Z forward):
# (X, Y, Z)_three = (-y, z, -x)_base, det = +1.
R_THREE_V2_FROM_BASE_FLU: np.ndarray = readonly_array(
    [[0.0, -1.0, 0.0], [0.0, 0.0, 1.0], [-1.0, 0.0, 0.0]],
    shape=(3, 3),
    name="R_THREE_V2_FROM_BASE_FLU",
)

# Improper reflection matrix converting CARLA UE left-handed (x fwd, y right, z up) <-> FLU (x fwd, y left, z up).
S_CARLA_UE_TO_FLU: np.ndarray = readonly_array(
    [[1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]],
    shape=(3, 3),
    name="S_CARLA_UE_TO_FLU",
)


# ---------------------------------------------------------------------------
# SO(3) and SE(3) Validation & Lie Group Operations
# ---------------------------------------------------------------------------


def validate_rotation(R: np.ndarray, *, tol: float = 1e-9, name: str = "R") -> np.ndarray:
    """Validate R in SO(3): finite 3x3 float64, R^T R = I, det(R) = +1 within tol."""
    mat = readonly_array(R, dtype=np.float64, shape=(3, 3), finite=True, name=name)
    orth_err = float(np.max(np.abs(mat.T @ mat - np.eye(3))))
    if orth_err > tol:
        raise ValueError(f"{name} is not orthonormal: max |R^T R - I| = {orth_err:.3e} > {tol:.3e}")
    det = float(np.linalg.det(mat))
    if abs(det - 1.0) > tol:
        raise ValueError(f"{name} determinant is {det:.12f}, expected +1 (tol={tol:.3e})")
    return mat


def validate_se3(T: np.ndarray, *, tol: float = 1e-9, name: str = "T") -> np.ndarray:
    """Validate T in SE(3): finite 4x4 float64, upper-left SO(3), bottom row [0, 0, 0, 1]."""
    mat = readonly_array(T, dtype=np.float64, shape=(4, 4), finite=True, name=name)
    validate_rotation(mat[:3, :3], tol=tol, name=f"{name}[:3,:3]")
    bot_err = float(np.max(np.abs(mat[3, :] - np.array([0.0, 0.0, 0.0, 1.0]))))
    if bot_err > tol:
        raise ValueError(f"{name} bottom row invalid: max error {bot_err:.3e} > {tol:.3e}")
    return mat


def validate_sim3(
    scale: float, R: np.ndarray, t: np.ndarray, *, tol: float = 1e-9
) -> Tuple[float, np.ndarray, np.ndarray]:
    """Validate Sim(3) tuple (s, R, t) with strictly positive scale."""
    s = validate_finite_float(scale, "scale", strictly_positive=True)
    Rm = validate_rotation(R, tol=tol, name="R")
    tv = readonly_array(t, dtype=np.float64, shape=(3,), finite=True, name="t")
    return s, Rm, tv


def skew(v: np.ndarray) -> np.ndarray:
    """Skew-symmetric hat operator [v]_x for v in R^3."""
    vec = readonly_array(v, dtype=np.float64, shape=(3,), finite=True, name="v")
    return np.array(
        [
            [0.0, -vec[2], vec[1]],
            [vec[2], 0.0, -vec[0]],
            [-vec[1], vec[0], 0.0],
        ],
        dtype=np.float64,
    )


def vee(M: np.ndarray) -> np.ndarray:
    """Inverse skew-symmetric operator from 3x3 skew matrix to R^3."""
    mat = readonly_array(M, dtype=np.float64, shape=(3, 3), finite=True, name="M")
    return np.array([mat[2, 1], mat[0, 2], mat[1, 0]], dtype=np.float64)


def so3_exp(phi: np.ndarray) -> np.ndarray:
    """Exact Rodrigues exponential map exp([phi]_x) in SO(3) with small-angle Taylor series."""
    w = readonly_array(phi, dtype=np.float64, shape=(3,), finite=True, name="phi")
    theta = float(np.linalg.norm(w))
    W = skew(w)
    W2 = W @ W
    if theta < 1e-6:
        t2 = theta * theta
        a = 1.0 - t2 / 6.0 + (t2 * t2) / 120.0
        b = 0.5 - t2 / 24.0 + (t2 * t2) / 720.0
    else:
        a = math.sin(theta) / theta
        b = (1.0 - math.cos(theta)) / (theta * theta)
    R = np.eye(3, dtype=np.float64) + a * W + b * W2
    R.flags.writeable = False
    return R


def so3_log(R: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """Exact SO(3) logarithmic map log(R) -> phi in R^3 (norm in [0, pi])."""
    Rm = validate_rotation(R, tol=tol, name="R")
    tr = float(np.trace(Rm))
    cos_theta = max(-1.0, min(1.0, 0.5 * (tr - 1.0)))
    theta = math.acos(cos_theta)

    if theta < 1e-6:
        t2 = theta * theta
        coeff = 0.5 * (1.0 + t2 / 6.0 + 7.0 * t2 * t2 / 360.0)
        phi = coeff * vee(Rm - Rm.T)
    elif math.pi - theta < 1e-5:
        # Robust branch near theta = pi using diagonal extraction + sign disambiguation
        A = 0.5 * (Rm + np.eye(3, dtype=np.float64))
        diag = np.maximum(np.diag(A), 0.0)
        idx = int(np.argmax(diag))
        axis = np.zeros(3, dtype=np.float64)
        axis[idx] = math.sqrt(diag[idx])
        for k in range(3):
            if k != idx:
                axis[k] = A[idx, k] / max(axis[idx], 1e-12)
        nrm = float(np.linalg.norm(axis))
        if nrm > 0.0:
            axis = axis / nrm
        # Align axis sign with skew part when nonzero
        skew_vec = vee(Rm - Rm.T)
        if float(np.dot(axis, skew_vec)) < 0.0:
            axis = -axis
        phi = theta * axis
    else:
        coeff = theta / (2.0 * math.sin(theta))
        phi = coeff * vee(Rm - Rm.T)

    phi.flags.writeable = False
    return phi


def so3_left_jacobian(phi: np.ndarray) -> np.ndarray:
    """Exact SO(3) left Jacobian J_l(phi) such that exp([phi + dphi]_x) ~ exp([J_l dphi]_x) exp([phi]_x)."""
    w = readonly_array(phi, dtype=np.float64, shape=(3,), finite=True, name="phi")
    theta = float(np.linalg.norm(w))
    W = skew(w)
    W2 = W @ W
    if theta < 1e-5:
        t2 = theta * theta
        a = 0.5 - t2 / 24.0 + (t2 * t2) / 720.0
        b = 1.0 / 6.0 - t2 / 120.0 + (t2 * t2) / 5040.0
    else:
        t2 = theta * theta
        a = (1.0 - math.cos(theta)) / t2
        b = (theta - math.sin(theta)) / (t2 * theta)
    J = np.eye(3, dtype=np.float64) + a * W + b * W2
    J.flags.writeable = False
    return J


def so3_left_jacobian_inv(phi: np.ndarray) -> np.ndarray:
    """Exact inverse SO(3) left Jacobian J_l(phi)^-1 (singular at ||phi|| = 2*pi*k, k>=1)."""
    w = readonly_array(phi, dtype=np.float64, shape=(3,), finite=True, name="phi")
    theta = float(np.linalg.norm(w))
    W = skew(w)
    W2 = W @ W
    if theta < 1e-5:
        t2 = theta * theta
        c = 1.0 / 12.0 + t2 / 720.0 + (t2 * t2) / 30240.0
    else:
        half = 0.5 * theta
        cot_half = math.cos(half) / math.sin(half)
        c = (1.0 / (theta * theta)) - (cot_half / (2.0 * theta))
    J_inv = np.eye(3, dtype=np.float64) - 0.5 * W + c * W2
    J_inv.flags.writeable = False
    return J_inv


def so3_right_jacobian(phi: np.ndarray) -> np.ndarray:
    """Exact SO(3) right Jacobian J_r(phi) = J_l(-phi)."""
    w = readonly_array(phi, dtype=np.float64, shape=(3,), finite=True, name="phi")
    return so3_left_jacobian(-w)


def so3_right_jacobian_inv(phi: np.ndarray) -> np.ndarray:
    """Exact inverse SO(3) right Jacobian J_r(phi)^-1 = J_l(-phi)^-1."""
    w = readonly_array(phi, dtype=np.float64, shape=(3,), finite=True, name="phi")
    return so3_left_jacobian_inv(-w)


def se3_from_rt(R: np.ndarray, t: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """Construct readonly 4x4 SE(3) matrix from SO(3) rotation R and 3-vector t [m]."""
    Rm = validate_rotation(R, tol=tol, name="R")
    tv = readonly_array(t, dtype=np.float64, shape=(3,), finite=True, name="t")
    T = np.eye(4, dtype=np.float64)
    T[:3, :3] = Rm
    T[:3, 3] = tv
    T.flags.writeable = False
    return T


def se3_exp(xi: np.ndarray) -> np.ndarray:
    """
    Exact SE(3) exponential map exp(xi^) for canonical tangent ordering xi = [rho(3), phi(3)].

    rho in meters (first 3), phi in radians (last 3).
    """
    vec = readonly_array(xi, dtype=np.float64, shape=(6,), finite=True, name="xi")
    rho = vec[:3]
    phi = vec[3:]
    R = so3_exp(phi)
    V = so3_left_jacobian(phi)
    t = V @ rho
    return se3_from_rt(R, t, tol=1e-7)


def se3_log(T: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """Exact SE(3) logarithmic map log(T) -> xi = [rho(3), phi(3)] (translation first, rotation second)."""
    Tm = validate_se3(T, tol=tol, name="T")
    R = Tm[:3, :3]
    t = Tm[:3, 3]
    phi = so3_log(R, tol=tol)
    V_inv = so3_left_jacobian_inv(phi)
    rho = V_inv @ t
    xi = np.concatenate([rho, phi])
    xi.flags.writeable = False
    return xi


def se3_inv(T: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """Exact SE(3) inverse T_BA = [R^T, -R^T t; 0, 1]."""
    Tm = validate_se3(T, tol=tol, name="T")
    Rt = Tm[:3, :3].T
    t_inv = -(Rt @ Tm[:3, 3])
    return se3_from_rt(Rt, t_inv, tol=tol)


def se3_compose(T_ab: np.ndarray, T_bc: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """Exact SE(3) composition T_ac = T_ab @ T_bc (column-vector convention)."""
    A = validate_se3(T_ab, tol=tol, name="T_ab")
    B = validate_se3(T_bc, tol=tol, name="T_bc")
    out = A @ B
    # Re-project bottom row exactly to [0, 0, 0, 1] and verify SO(3)
    out[3, :] = [0.0, 0.0, 0.0, 1.0]
    validate_se3(out, tol=max(tol, 1e-8), name="T_ac")
    out.flags.writeable = False
    return out


def se3_adjoint(T: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """
    6x6 SE(3) Adjoint matrix Ad(T) for canonical tangent order [rho(3), phi(3)]:

        Ad(T) = [[R, [t]_x R],
                 [0,    R   ]]
    """
    Tm = validate_se3(T, tol=tol, name="T")
    R = Tm[:3, :3]
    t = Tm[:3, 3]
    Ad = np.zeros((6, 6), dtype=np.float64)
    Ad[:3, :3] = R
    Ad[:3, 3:] = skew(t) @ R
    Ad[3:, 3:] = R
    Ad.flags.writeable = False
    return Ad


def transform_points(T_ab: np.ndarray, points_b: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """Transform 3D points (shape (3,) or (N, 3)) from frame B into frame A: p_A = R p_B + t."""
    Tm = validate_se3(T_ab, tol=tol, name="T_ab")
    pts = readonly_array(points_b, dtype=np.float64, finite=True, name="points_b")
    R = Tm[:3, :3]
    t = Tm[:3, 3]
    if pts.ndim == 1 and pts.shape == (3,):
        out = R @ pts + t
        out.flags.writeable = False
        return out
    if pts.ndim == 2 and pts.shape[1] == 3:
        out = (pts @ R.T) + t[None, :]
        out.flags.writeable = False
        return out
    raise ValueError(f"points_b must have shape (3,) or (N, 3), got {pts.shape}")


# ---------------------------------------------------------------------------
# Quaternions [qx, qy, qz, qw] & Diagnostic-Only Euler ZYX
# ---------------------------------------------------------------------------


def normalize_quaternion_xyzw(
    q: Sequence[float] | np.ndarray, *, canonical_qw_nonneg: bool = True
) -> np.ndarray:
    """Normalize quaternion [qx, qy, qz, qw] to unit norm with optional canonical qw >= 0."""
    qv = np.array(readonly_array(q, dtype=np.float64, shape=(4,), finite=True, name="quaternion_xyzw"), copy=True)
    norm = float(np.linalg.norm(qv))
    if norm <= 1e-12:
        raise ValueError(f"Quaternion norm too small to normalize: {norm}")
    qv /= norm
    if canonical_qw_nonneg:
        if qv[3] < 0.0 or (
            qv[3] == 0.0
            and (
                qv[0] < 0.0
                or (qv[0] == 0.0 and (qv[1] < 0.0 or (qv[1] == 0.0 and qv[2] < 0.0)))
            )
        ):
            qv = -qv
    qv.flags.writeable = False
    return qv


def quaternion_xyzw_to_rotation(q: Sequence[float] | np.ndarray) -> np.ndarray:
    """Convert unit quaternion [qx, qy, qz, qw] to SO(3) rotation matrix."""
    qx, qy, qz, qw = normalize_quaternion_xyzw(q, canonical_qw_nonneg=False)
    xx, yy, zz = qx * qx, qy * qy, qz * qz
    xy, xz, yz = qx * qy, qx * qz, qy * qz
    wx, wy, wz = qw * qx, qw * qy, qw * qz
    R = np.array(
        [
            [1.0 - 2.0 * (yy + zz), 2.0 * (xy - wz), 2.0 * (xz + wy)],
            [2.0 * (xy + wz), 1.0 - 2.0 * (xx + zz), 2.0 * (yz - wx)],
            [2.0 * (xz - wy), 2.0 * (yz + wx), 1.0 - 2.0 * (xx + yy)],
        ],
        dtype=np.float64,
    )
    validate_rotation(R, tol=1e-9, name="R_from_quat")
    R.flags.writeable = False
    return R


def rotation_to_quaternion_xyzw(
    R: np.ndarray, *, canonical_qw_nonneg: bool = True, tol: float = 1e-9
) -> np.ndarray:
    """Convert SO(3) rotation matrix to canonical unit quaternion [qx, qy, qz, qw] (Shepperd method)."""
    Rm = validate_rotation(R, tol=tol, name="R")
    tr = float(np.trace(Rm))
    if tr > 0.0:
        s = 2.0 * math.sqrt(tr + 1.0)
        qw = 0.25 * s
        qx = (Rm[2, 1] - Rm[1, 2]) / s
        qy = (Rm[0, 2] - Rm[2, 0]) / s
        qz = (Rm[1, 0] - Rm[0, 1]) / s
    elif Rm[0, 0] > Rm[1, 1] and Rm[0, 0] > Rm[2, 2]:
        s = 2.0 * math.sqrt(1.0 + Rm[0, 0] - Rm[1, 1] - Rm[2, 2])
        qw = (Rm[2, 1] - Rm[1, 2]) / s
        qx = 0.25 * s
        qy = (Rm[0, 1] + Rm[1, 0]) / s
        qz = (Rm[0, 2] + Rm[2, 0]) / s
    elif Rm[1, 1] > Rm[2, 2]:
        s = 2.0 * math.sqrt(1.0 + Rm[1, 1] - Rm[0, 0] - Rm[2, 2])
        qw = (Rm[0, 2] - Rm[2, 0]) / s
        qx = (Rm[0, 1] + Rm[1, 0]) / s
        qy = 0.25 * s
        qz = (Rm[1, 2] + Rm[2, 1]) / s
    else:
        s = 2.0 * math.sqrt(1.0 + Rm[2, 2] - Rm[0, 0] - Rm[1, 1])
        qw = (Rm[1, 0] - Rm[0, 1]) / s
        qx = (Rm[0, 2] + Rm[2, 0]) / s
        qy = (Rm[1, 2] + Rm[2, 1]) / s
        qz = 0.25 * s
    return normalize_quaternion_xyzw([qx, qy, qz, qw], canonical_qw_nonneg=canonical_qw_nonneg)


def euler_zyx_rad_to_rotation(yaw_rad: float, pitch_rad: float, roll_rad: float) -> np.ndarray:
    """
    DIAGNOSTIC ONLY: Construct R = Rz(yaw) @ Ry(pitch) @ Rx(roll) from ZYX radians.
    Never store Euler angles as authoritative pose.
    """
    y = validate_finite_float(yaw_rad, "yaw_rad")
    p = validate_finite_float(pitch_rad, "pitch_rad")
    r = validate_finite_float(roll_rad, "roll_rad")
    cy, sy = math.cos(y), math.sin(y)
    cp, sp = math.cos(p), math.sin(p)
    cr, sr = math.cos(r), math.sin(r)
    R = np.array(
        [
            [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
            [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
            [-sp, cp * sr, cp * cr],
        ],
        dtype=np.float64,
    )
    R.flags.writeable = False
    return R


def rotation_to_euler_zyx_rad(R: np.ndarray, *, tol: float = 1e-9) -> Tuple[float, float, float]:
    """DIAGNOSTIC ONLY: Extract (yaw_rad, pitch_rad, roll_rad) ZYX intrinsic radians from SO(3)."""
    Rm = validate_rotation(R, tol=tol, name="R")
    sp = max(-1.0, min(1.0, -float(Rm[2, 0])))
    pitch = math.asin(sp)
    if abs(abs(sp) - 1.0) < 1e-9:
        roll = 0.0
        yaw = math.atan2(-float(Rm[0, 1]), float(Rm[1, 1]))
    else:
        roll = math.atan2(float(Rm[2, 1]), float(Rm[2, 2]))
        yaw = math.atan2(float(Rm[1, 0]), float(Rm[0, 0]))
    return (yaw, pitch, roll)


# ---------------------------------------------------------------------------
# Named Rigid Transform & Frame Registry
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RigidTransform:
    """Named rigid transform T_parent_child mapping child_frame -> parent_frame."""

    parent_frame: str
    child_frame: str
    matrix: np.ndarray

    def __post_init__(self) -> None:
        validate_nonempty_str(self.parent_frame, "parent_frame")
        validate_nonempty_str(self.child_frame, "child_frame")
        mat = validate_se3(self.matrix, tol=1e-9, name="RigidTransform.matrix")
        object.__setattr__(self, "matrix", mat)

    def inverse(self) -> "RigidTransform":
        return RigidTransform(
            parent_frame=self.child_frame,
            child_frame=self.parent_frame,
            matrix=se3_inv(self.matrix),
        )

    def compose(self, other: "RigidTransform") -> "RigidTransform":
        """Compose self (T_A_B) with other (T_B_C) -> T_A_C."""
        if self.child_frame != other.parent_frame:
            raise ValueError(
                f"Frame mismatch in compose: T_{self.parent_frame}_{self.child_frame} "
                f"@ T_{other.parent_frame}_{other.child_frame}"
            )
        return RigidTransform(
            parent_frame=self.parent_frame,
            child_frame=other.child_frame,
            matrix=se3_compose(self.matrix, other.matrix),
        )


class FrameRegistry:
    """
    Explicit multi-frame SE(3) graph with shortest-path transform lookup.

    Stores directed T_parent_child transforms and traverses inverses automatically
    while rejecting unknown or disconnected frames (never falls back to identity).
    """

    def __init__(self) -> None:
        self._edges: Dict[Tuple[str, str], RigidTransform] = {}
        self._adj: Dict[str, set[str]] = {}

    def register(self, transform: RigidTransform) -> None:
        if transform.parent_frame == transform.child_frame:
            raise ValueError("Cannot register self-loop frame transform")
        self._edges[(transform.parent_frame, transform.child_frame)] = transform
        self._edges[(transform.child_frame, transform.parent_frame)] = transform.inverse()
        self._adj.setdefault(transform.parent_frame, set()).add(transform.child_frame)
        self._adj.setdefault(transform.child_frame, set()).add(transform.parent_frame)

    @property
    def frames(self) -> Tuple[str, ...]:
        return tuple(sorted(self._adj.keys()))

    def lookup(self, target_frame: str, source_frame: str) -> RigidTransform:
        """Return T_target_source mapping coordinates from source_frame into target_frame."""
        validate_nonempty_str(target_frame, "target_frame")
        validate_nonempty_str(source_frame, "source_frame")
        if target_frame == source_frame:
            if target_frame not in self._adj:
                raise KeyError(f"Frame {target_frame!r} is not registered")
            return RigidTransform(target_frame, source_frame, np.eye(4, dtype=np.float64))
        if target_frame not in self._adj or source_frame not in self._adj:
            raise KeyError(f"Unregistered frame(s): target={target_frame!r}, source={source_frame!r}")

        # BFS from target_frame to source_frame so edge chain composes left-to-right: T_target_source
        queue: Deque[Tuple[str, List[str]]] = deque([(target_frame, [target_frame])])
        visited = {target_frame}
        while queue:
            curr, path = queue.popleft()
            for nxt in sorted(self._adj[curr]):
                if nxt in visited:
                    continue
                new_path = path + [nxt]
                if nxt == source_frame:
                    T_acc = self._edges[(new_path[0], new_path[1])]
                    for a, b in zip(new_path[1:-1], new_path[2:]):
                        T_acc = T_acc.compose(self._edges[(a, b)])
                    return T_acc
                visited.add(nxt)
                queue.append((nxt, new_path))
        raise KeyError(f"No transform path between {target_frame!r} and {source_frame!r}")


# ---------------------------------------------------------------------------
# Camera Pixel-Center Projection, Unprojection, Crop/Resize & Ground Plane
# ---------------------------------------------------------------------------


def validate_intrinsics_matrix(K: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """Validate zero-skew rectified pinhole K = [[fx, 0, cx], [0, fy, cy], [0, 0, 1]]."""
    Km = readonly_array(K, dtype=np.float64, shape=(3, 3), finite=True, name="K")
    if Km[0, 0] <= 0.0 or Km[1, 1] <= 0.0:
        raise ValueError(f"Focal lengths must be positive, got fx={Km[0,0]}, fy={Km[1,1]}")
    if abs(Km[0, 1]) > tol or abs(Km[1, 0]) > tol:
        raise ValueError(f"Camera intrinsics K must have zero skew (K[0,1]={Km[0,1]}, K[1,0]={Km[1,0]})")
    if float(np.max(np.abs(Km[2, :] - np.array([0.0, 0.0, 1.0])))) > tol:
        raise ValueError(f"Bottom row of K must be [0, 0, 1], got {Km[2, :]}")
    return Km


def project_pinhole(K: np.ndarray, points_cam: np.ndarray, *, min_z_m: float = 1e-9) -> Tuple[np.ndarray, np.ndarray]:
    """
    Project 3D optical-frame points (N, 3) into pixel coordinates (N, 2) using integer pixel centers.
    Returns (uv, valid_mask). Points with Z <= min_z_m are marked invalid (never silently divided).
    """
    Km = validate_intrinsics_matrix(K)
    pts = readonly_array(points_cam, dtype=np.float64, shape=(None, 3), finite=True, name="points_cam")
    z = pts[:, 2]
    valid = z > min_z_m
    uv = np.zeros((pts.shape[0], 2), dtype=np.float64)
    if np.any(valid):
        x = pts[valid, 0] / z[valid]
        y = pts[valid, 1] / z[valid]
        uv[valid, 0] = Km[0, 0] * x + Km[0, 2]
        uv[valid, 1] = Km[1, 1] * y + Km[1, 2]
    uv.flags.writeable = False
    valid.flags.writeable = False
    return uv, valid


def unproject_pinhole(
    K: np.ndarray,
    uv: np.ndarray,
    depth_values: np.ndarray,
    *,
    depth_kind: DepthKind = DepthKind.AXIAL_M,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Unproject pixel coordinates (N, 2) + positive depth (N,) into optical camera 3D points (N, 3).

    Supports AXIAL_M (Z directly) and RANGE_M (converts Z = r / ||K^-1 [u, v, 1]||).
    Rejects relative/display depth kinds to prevent silent metric misuse.
    """
    if depth_kind not in (DepthKind.AXIAL_M, DepthKind.RANGE_M, DepthKind.INVERSE_M):
        raise ValueError(
            f"Cannot unproject metric 3D points from non-metric depth_kind={depth_kind.value}"
        )
    Km = validate_intrinsics_matrix(K)
    uv_arr = readonly_array(uv, dtype=np.float64, shape=(None, 2), finite=True, name="uv")
    d_arr = readonly_array(depth_values, dtype=np.float64, shape=(uv_arr.shape[0],), finite=False, name="depth_values")
    valid = np.isfinite(d_arr) & (d_arr > 0.0)

    rays_x = (uv_arr[:, 0] - Km[0, 2]) / Km[0, 0]
    rays_y = (uv_arr[:, 1] - Km[1, 2]) / Km[1, 1]
    rays = np.stack([rays_x, rays_y, np.ones_like(rays_x)], axis=1)

    pts = np.zeros((uv_arr.shape[0], 3), dtype=np.float64)
    if np.any(valid):
        if depth_kind == DepthKind.AXIAL_M:
            z = d_arr[valid]
        elif depth_kind == DepthKind.INVERSE_M:
            z = 1.0 / d_arr[valid]
        else:
            ray_norm = np.linalg.norm(rays[valid], axis=1)
            z = d_arr[valid] / ray_norm
        pts[valid] = rays[valid] * z[:, None]
    pts.flags.writeable = False
    valid.flags.writeable = False
    return pts, valid


def transform_intrinsics_crop_resize(
    K: np.ndarray,
    *,
    crop_x: float = 0.0,
    crop_y: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    pad_x: float = 0.0,
    pad_y: float = 0.0,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Transform K under crop -> resize -> pad using exact pixel-center mapping:

        u' = scale_x * (u - crop_x + 0.5) - 0.5 + pad_x
        v' = scale_y * (v - crop_y + 0.5) - 0.5 + pad_y

    Returns (K_new, pixel_transform_3x3) such that [u', v', 1]^T = A [u, v, 1]^T and K_new = A @ K.
    """
    Km = validate_intrinsics_matrix(K)
    cx = validate_finite_float(crop_x, "crop_x")
    cy = validate_finite_float(crop_y, "crop_y")
    sx = validate_finite_float(scale_x, "scale_x", strictly_positive=True)
    sy = validate_finite_float(scale_y, "scale_y", strictly_positive=True)
    px = validate_finite_float(pad_x, "pad_x")
    py = validate_finite_float(pad_y, "pad_y")
    tx = sx * (0.5 - cx) - 0.5 + px
    ty = sy * (0.5 - cy) - 0.5 + py
    A = np.array([[sx, 0.0, tx], [0.0, sy, ty], [0.0, 0.0, 1.0]], dtype=np.float64)
    K_new = A @ Km
    A.flags.writeable = False
    K_new.flags.writeable = False
    return K_new, A


def intersect_ground_plane(
    K: np.ndarray,
    uv: np.ndarray,
    T_base_cam: np.ndarray,
    *,
    plane_normal_base: Sequence[float] = (0.0, 0.0, 1.0),
    plane_offset_d0: float = 0.0,
    min_denom: float = 1e-4,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Intersect optical camera rays with plane n^T p + d0 = 0 expressed in base_link (FLU).
    Rejects horizon/parallel rays (|n^T d| < min_denom) and rays behind the camera (lambda <= 0).
    Returns (points_base (N,3), valid_mask (N,)). Invalid rows are zeroed with valid_mask=False (no NaN).
    """
    Km = validate_intrinsics_matrix(K)
    T = validate_se3(T_base_cam, name="T_base_cam")
    uv_arr = readonly_array(uv, dtype=np.float64, shape=(None, 2), finite=True, name="uv")
    n = readonly_array(plane_normal_base, dtype=np.float64, shape=(3,), finite=True, name="plane_normal_base")
    n_norm = float(np.linalg.norm(n))
    if n_norm <= 1e-12:
        raise ValueError("plane_normal_base must be nonzero")
    n_unit = n / n_norm
    d0 = validate_finite_float(plane_offset_d0, "plane_offset_d0") / n_norm
    min_d = validate_finite_float(min_denom, "min_denom", strictly_positive=True)

    o = T[:3, 3]
    R = T[:3, :3]
    rays_cam = np.stack(
        [
            (uv_arr[:, 0] - Km[0, 2]) / Km[0, 0],
            (uv_arr[:, 1] - Km[1, 2]) / Km[1, 1],
            np.ones(uv_arr.shape[0], dtype=np.float64),
        ],
        axis=1,
    )
    rays_base = rays_cam @ R.T
    rays_base_unit = rays_base / np.linalg.norm(rays_base, axis=1, keepdims=True)

    denom = rays_base_unit @ n_unit
    numer = -(float(np.dot(n_unit, o)) + d0)

    valid = np.abs(denom) >= min_d
    lam = np.zeros(uv_arr.shape[0], dtype=np.float64)
    lam[valid] = numer / denom[valid]
    valid = valid & (lam > 0.0) & np.isfinite(lam)

    pts = np.zeros((uv_arr.shape[0], 3), dtype=np.float64)
    if np.any(valid):
        pts[valid] = o[None, :] + lam[valid, None] * rays_base_unit[valid]
    pts.flags.writeable = False
    valid.flags.writeable = False
    return pts, valid


# ---------------------------------------------------------------------------
# Canonical BEV Grid (FLU base_link, Half-Open [x_min, x_max) x [y_min, y_max))
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BevGridSpec:
    """
    Canonical BEV raster anchored in base_link (FLU):
    - Half-open bounds: x in [x_min_m, x_max_m), y in [y_min_m, y_max_m).
    - Exact integer dimensions: n_rows = (x_max - x_min) / r, n_cols = (y_max - y_min) / r.
    - row = n_rows - 1 - floor((x - x_min) / r)   (row 0 is farthest forward)
    - col = n_cols - 1 - floor((y - y_min) / r)   (col 0 is leftmost +y, increasing right)
    - Upward normal is explicitly +z = [0, 0, 1] in FLU (never negated by col x row).
    """

    x_min_m: float = -10.0
    x_max_m: float = 50.0
    y_min_m: float = -20.0
    y_max_m: float = 20.0
    resolution_m: float = 0.25
    frame_id: str = FRAME_BASE_LINK

    def __post_init__(self) -> None:
        xmin = validate_finite_float(self.x_min_m, "x_min_m")
        xmax = validate_finite_float(self.x_max_m, "x_max_m")
        ymin = validate_finite_float(self.y_min_m, "y_min_m")
        ymax = validate_finite_float(self.y_max_m, "y_max_m")
        res = validate_finite_float(self.resolution_m, "resolution_m", strictly_positive=True)
        validate_nonempty_str(self.frame_id, "frame_id")
        if xmax <= xmin or ymax <= ymin:
            raise ValueError("BEV bounds must satisfy x_max_m > x_min_m and y_max_m > y_min_m")
        nr_f = (xmax - xmin) / res
        nc_f = (ymax - ymin) / res
        if abs(nr_f - round(nr_f)) > 1e-9 or abs(nc_f - round(nc_f)) > 1e-9:
            raise ValueError(
                f"BEV extent must be an exact integer multiple of resolution_m={res}: "
                f"rows={nr_f}, cols={nc_f}"
            )

    @property
    def n_rows(self) -> int:
        return int(round((self.x_max_m - self.x_min_m) / self.resolution_m))

    @property
    def n_cols(self) -> int:
        return int(round((self.y_max_m - self.y_min_m) / self.resolution_m))

    @property
    def normal_up_base(self) -> np.ndarray:
        return readonly_array([0.0, 0.0, 1.0], shape=(3,), name="normal_up_base")

    def world_to_cell(self, xy_base: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Map (N, 2) base_link (x, y) meters to (rows, cols, valid_mask) using exact half-open bounds."""
        pts = readonly_array(xy_base, dtype=np.float64, shape=(None, 2), finite=True, name="xy_base")
        x = pts[:, 0]
        y = pts[:, 1]
        valid = (
            (x >= self.x_min_m)
            & (x < self.x_max_m)
            & (y >= self.y_min_m)
            & (y < self.y_max_m)
        )
        rows = np.full(pts.shape[0], -1, dtype=np.int64)
        cols = np.full(pts.shape[0], -1, dtype=np.int64)
        if np.any(valid):
            rx = np.floor((x[valid] - self.x_min_m) / self.resolution_m).astype(np.int64)
            cy = np.floor((y[valid] - self.y_min_m) / self.resolution_m).astype(np.int64)
            # Clamp defensive floating-point edge (e.g. x = x_max - 1e-16) inside valid [0, N-1]
            rx = np.clip(rx, 0, self.n_rows - 1)
            cy = np.clip(cy, 0, self.n_cols - 1)
            rows[valid] = (self.n_rows - 1) - rx
            cols[valid] = (self.n_cols - 1) - cy
        rows.flags.writeable = False
        cols.flags.writeable = False
        valid.flags.writeable = False
        return rows, cols, valid

    def cell_to_world_center(self, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
        """Map valid integer (rows, cols) back to exact cell center (x_m, y_m) in base_link."""
        r = readonly_array(rows, dtype=np.int64, shape=(None,), finite=False, name="rows")
        c = readonly_array(cols, dtype=np.int64, shape=(r.shape[0],), finite=False, name="cols")
        if np.any((r < 0) | (r >= self.n_rows) | (c < 0) | (c >= self.n_cols)):
            raise ValueError("Cell indices out of BEV grid bounds")
        x = self.x_min_m + (self.n_rows - r - 0.5) * self.resolution_m
        y = self.y_min_m + (self.n_cols - c - 0.5) * self.resolution_m
        out = np.stack([x, y], axis=1)
        out.flags.writeable = False
        return out

    def to_dict(self) -> dict[str, object]:
        return {
            "x_min_m": self.x_min_m,
            "x_max_m": self.x_max_m,
            "y_min_m": self.y_min_m,
            "y_max_m": self.y_max_m,
            "resolution_m": self.resolution_m,
            "n_rows": self.n_rows,
            "n_cols": self.n_cols,
            "frame_id": self.frame_id,
        }


# ---------------------------------------------------------------------------
# v2 Three.js Display Transform & CARLA UE <-> Canonical FLU Contract
# ---------------------------------------------------------------------------


def base_flu_to_threejs_v2(points_or_vel_base: np.ndarray) -> np.ndarray:
    """
    Proper right-handed rotation (det = +1) from base_link (FLU) to v2 Three.js display:
    (X, Y, Z)_three = (-y, z, -x)_base. Physical forward (+x) maps to Three.js (-Z).
    """
    pts = readonly_array(points_or_vel_base, dtype=np.float64, finite=True, name="points_or_vel_base")
    if pts.ndim == 1 and pts.shape == (3,):
        out = R_THREE_V2_FROM_BASE_FLU @ pts
    elif pts.ndim == 2 and pts.shape[1] == 3:
        out = pts @ R_THREE_V2_FROM_BASE_FLU.T
    else:
        raise ValueError(f"Expected shape (3,) or (N, 3), got {pts.shape}")
    out.flags.writeable = False
    return out


def carla_ue_point_to_flu(vec_ue: np.ndarray) -> np.ndarray:
    """Convert CARLA UE left-handed polar vector (position, linear velocity/accel) to FLU."""
    v = readonly_array(vec_ue, dtype=np.float64, finite=True, name="vec_ue")
    if v.ndim == 1 and v.shape == (3,):
        out = S_CARLA_UE_TO_FLU @ v
    elif v.ndim == 2 and v.shape[1] == 3:
        out = v @ S_CARLA_UE_TO_FLU.T
    else:
        raise ValueError(f"Expected shape (3,) or (N, 3), got {v.shape}")
    out.flags.writeable = False
    return out


def carla_ue_rotation_to_flu(R_ue: np.ndarray, *, tol: float = 1e-9) -> np.ndarray:
    """Convert rotation matrix from CARLA UE left-handed basis to FLU: R_flu = S R_ue S (det=+1)."""
    Rm = validate_rotation(R_ue, tol=tol, name="R_ue")
    out = S_CARLA_UE_TO_FLU @ Rm @ S_CARLA_UE_TO_FLU
    validate_rotation(out, tol=tol, name="R_flu")
    out.flags.writeable = False
    return out


def carla_ue_angular_velocity_to_flu(omega_ue_radps: np.ndarray) -> np.ndarray:
    """
    Convert angular velocity (axial pseudovector, rad/s) from CARLA UE left-handed to FLU.

    Because det(S) = -1, skew-matrix conjugation satisfies:
        S [omega_ue]_x S = [det(S) * S omega_ue]_x = [-S omega_ue]_x
    Therefore omega_flu = -S omega_ue = (-wx, +wy, -wz).
    """
    w = readonly_array(omega_ue_radps, dtype=np.float64, shape=(3,), finite=True, name="omega_ue_radps")
    out = -(S_CARLA_UE_TO_FLU @ w)
    out.flags.writeable = False
    return out


def carla_ue_euler_deg_to_flu_rotation(
    roll_deg: float, pitch_deg: float, yaw_deg: float
) -> np.ndarray:
    """
    Convert CARLA Unreal Engine left-handed Euler angles (roll, pitch, yaw in degrees)
    into a canonical right-handed FLU SO(3) rotation matrix.

    CARLA UE convention:
      - Yaw clockwise around +Z up -> FLU yaw = -yaw_ue (CCW around +Z up)
      - Pitch nose-up around +Y right -> FLU pitch = -pitch_ue (CCW around +Y left is nose-down)
      - Roll right-wing-down around +X forward -> FLU roll = +roll_ue (CCW around +X forward)
    """
    r_ue = math.radians(validate_finite_float(roll_deg, "roll_deg"))
    p_ue = math.radians(validate_finite_float(pitch_deg, "pitch_deg"))
    y_ue = math.radians(validate_finite_float(yaw_deg, "yaw_deg"))
    return euler_zyx_rad_to_rotation(yaw_rad=-y_ue, pitch_rad=-p_ue, roll_rad=r_ue)


def carla_ue_pose_to_flu(
    position_ue_m: Sequence[float] | np.ndarray,
    roll_deg: float,
    pitch_deg: float,
    yaw_deg: float,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Convert CARLA UE pose (position [m], roll/pitch/yaw [deg]) to canonical FLU
    (T_flu_body 4x4 SE(3), canonical quaternion_xyzw [qx, qy, qz, qw] with qw >= 0).
    """
    t_flu = carla_ue_point_to_flu(np.asarray(position_ue_m, dtype=np.float64))
    R_flu = carla_ue_euler_deg_to_flu_rotation(roll_deg, pitch_deg, yaw_deg)
    T_flu = se3_from_rt(R_flu, t_flu)
    q_xyzw = rotation_to_quaternion_xyzw(R_flu, canonical_qw_nonneg=True)
    return T_flu, q_xyzw


def flu_pose_to_carla_ue(T_flu: np.ndarray) -> Tuple[np.ndarray, float, float, float]:
    """Inverse diagnostic conversion: canonical FLU SE(3) -> CARLA UE (pos_m, roll_deg, pitch_deg, yaw_deg)."""
    Tm = validate_se3(T_flu, name="T_flu")
    pos_ue = carla_ue_point_to_flu(Tm[:3, 3])  # S^-1 = S
    yaw_flu, pitch_flu, roll_flu = rotation_to_euler_zyx_rad(Tm[:3, :3])
    return (
        pos_ue,
        math.degrees(roll_flu),
        math.degrees(-pitch_flu),
        math.degrees(-yaw_flu),
    )
