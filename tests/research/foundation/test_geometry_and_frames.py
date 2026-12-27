"""F00 Unit & Property Tests: Coordinate Systems, SO(3)/SE(3), Frames, BEV, Three.js v2 & CARLA."""

from __future__ import annotations

import math

import numpy as np
import pytest
from hypothesis import given, settings, strategies as st

from aether_adas.research.core import (
    BevGridSpec,
    DepthKind,
    FRAME_BASE_LINK,
    FRAME_MAP,
    FRAME_ODOM,
    FrameRegistry,
    R_BASE_CAM_IDEAL,
    R_THREE_V2_FROM_BASE_FLU,
    RigidTransform,
    base_flu_to_threejs_v2,
    camera_optical_frame,
    carla_ue_angular_velocity_to_flu,
    carla_ue_point_to_flu,
    carla_ue_pose_to_flu,
    carla_ue_rotation_to_flu,
    euler_zyx_rad_to_rotation,
    flu_pose_to_carla_ue,
    intersect_ground_plane,
    normalize_quaternion_xyzw,
    project_pinhole,
    quaternion_xyzw_to_rotation,
    rotation_to_euler_zyx_rad,
    rotation_to_quaternion_xyzw,
    se3_compose,
    se3_exp,
    se3_from_rt,
    se3_inv,
    se3_log,
    so3_exp,
    so3_left_jacobian,
    so3_left_jacobian_inv,
    so3_log,
    transform_intrinsics_crop_resize,
    transform_points,
    unproject_pinhole,
    validate_intrinsics_matrix,
    validate_rotation,
    validate_se3,
)
from tests.research.foundation.fixtures import make_calibrated_rig


def test_rotation_orthogonality_and_reflection_rejection() -> None:
    validate_rotation(R_BASE_CAM_IDEAL)
    validate_rotation(R_THREE_V2_FROM_BASE_FLU)
    # Reflection (det = -1) must be rejected
    refl = np.diag([1.0, -1.0, 1.0])
    with pytest.raises(ValueError, match="determinant"):
        validate_rotation(refl)
    # Non-orthonormal matrix rejected
    bad = np.eye(3) * 1.01
    with pytest.raises(ValueError, match="orthonormal"):
        validate_rotation(bad)


def test_optical_to_base_flu_axis_mapping() -> None:
    # Optical +z (forward) -> base_link +x (forward)
    assert np.allclose(R_BASE_CAM_IDEAL @ np.array([0.0, 0.0, 1.0]), [1.0, 0.0, 0.0], atol=1e-12)
    # Optical +x (right) -> base_link -y (right)
    assert np.allclose(R_BASE_CAM_IDEAL @ np.array([1.0, 0.0, 0.0]), [0.0, -1.0, 0.0], atol=1e-12)
    # Optical +y (down) -> base_link -z (down)
    assert np.allclose(R_BASE_CAM_IDEAL @ np.array([0.0, 1.0, 0.0]), [0.0, 0.0, -1.0], atol=1e-12)


@given(
    xi=st.lists(
        st.floats(min_value=-2.0, max_value=2.0, allow_nan=False, allow_infinity=False),
        min_size=6,
        max_size=6,
    )
)
@settings(max_examples=40, deadline=None)
def test_se3_exp_log_inv_and_composition_properties(xi: list[float]) -> None:
    vec = np.array(xi, dtype=np.float64)
    # Bound rotation norm strictly below pi for unique log branch
    phi_norm = float(np.linalg.norm(vec[3:]))
    if phi_norm >= 2.8:
        vec[3:] *= 2.8 / phi_norm
    T = se3_exp(vec)
    validate_se3(T)
    xi_rt = se3_log(T)
    assert np.allclose(xi_rt, vec, atol=1e-9)
    T_inv = se3_inv(T)
    assert np.allclose(se3_compose(T, T_inv), np.eye(4), atol=1e-9)
    assert np.allclose(se3_compose(T_inv, T), np.eye(4), atol=1e-9)


def test_se3_noncommuting_composition_and_point_transform() -> None:
    T_ab = se3_from_rt(euler_zyx_rad_to_rotation(math.pi / 2, 0.0, 0.0), np.array([2.0, 0.0, 0.0]))
    T_bc = se3_from_rt(euler_zyx_rad_to_rotation(0.0, math.pi / 4, 0.0), np.array([0.0, 3.0, 1.0]))
    T_ac = se3_compose(T_ab, T_bc)
    T_ca_wrong = se3_compose(T_bc, T_ab)
    assert not np.allclose(T_ac, T_ca_wrong)

    p_c = np.array([1.0, -2.0, 4.0])
    p_a_chain = transform_points(T_ab, transform_points(T_bc, p_c))
    p_a_direct = transform_points(T_ac, p_c)
    assert np.allclose(p_a_chain, p_a_direct, atol=1e-12)


def test_so3_left_jacobian_and_inverse_identity() -> None:
    for phi in (np.zeros(3), np.array([1e-7, -2e-7, 1e-7]), np.array([0.6, -0.8, 1.1])):
        Jl = so3_left_jacobian(phi)
        Jl_inv = so3_left_jacobian_inv(phi)
        assert np.allclose(Jl @ Jl_inv, np.eye(3), atol=1e-12)


def test_quaternion_normalization_canonical_sign_and_euler_diagnostics() -> None:
    R = euler_zyx_rad_to_rotation(0.7, -0.25, 0.35)
    q = rotation_to_quaternion_xyzw(R, canonical_qw_nonneg=True)
    assert q[3] >= 0.0
    assert abs(float(np.linalg.norm(q)) - 1.0) < 1e-12
    assert np.allclose(quaternion_xyzw_to_rotation(q), R, atol=1e-12)
    # Negated hemisphere normalizes back to canonical qw >= 0
    q_neg = normalize_quaternion_xyzw(-2.5 * q, canonical_qw_nonneg=True)
    assert np.allclose(q_neg, q, atol=1e-12)
    y, p, r = rotation_to_euler_zyx_rad(R)
    assert np.allclose([y, p, r], [0.7, -0.25, 0.35], atol=1e-12)


def test_frame_registry_multihop_lookup_and_rejection() -> None:
    _, reg = make_calibrated_rig()
    cam = camera_optical_frame("front")
    T_odom_cam = reg.lookup(FRAME_ODOM, cam)
    T_cam_odom = reg.lookup(cam, FRAME_ODOM)
    assert np.allclose(se3_compose(T_odom_cam.matrix, T_cam_odom.matrix), np.eye(4), atol=1e-9)

    p_cam = np.array([0.0, 0.0, 10.0])  # 10 m ahead of camera
    p_odom = transform_points(T_odom_cam.matrix, p_cam)
    # odom->base (+10, +2, 0), base->cam (+1.45, 0, +1.5), cam fwd +10 -> base +x
    assert np.allclose(p_odom, [21.45, 2.0, 1.50], atol=1e-9)

    with pytest.raises(KeyError):
        reg.lookup(FRAME_MAP, "lidar/unregistered")


def test_pinhole_projection_range_conversion_crop_resize_and_ground_plane() -> None:
    K = np.array([[800.0, 0.0, 640.0], [0.0, 800.0, 360.0], [0.0, 0.0, 1.0]])
    # Reject nonzero K[0,1] skew (explicit regression against M14 K[1,0] bug)
    K_skew = K.copy()
    K_skew[0, 1] = 0.5
    with pytest.raises(ValueError, match="zero skew"):
        validate_intrinsics_matrix(K_skew)

    pts = np.array([[2.0, -1.0, 10.0], [0.0, 0.0, -5.0]])
    uv, valid = project_pinhole(K, pts)
    assert list(valid) == [True, False]

    # Exact RANGE_M -> AXIAL_M unprojection
    r_euclid = np.array([float(np.linalg.norm(pts[0]))])
    unproj, ok = unproject_pinhole(K, uv[:1], r_euclid, depth_kind=DepthKind.RANGE_M)
    assert ok[0] and np.allclose(unproj[0], pts[0], atol=1e-9)

    # Relative depth must NEVER unproject to metric 3D
    with pytest.raises(ValueError, match="non-metric"):
        unproject_pinhole(K, uv[:1], np.array([0.5]), depth_kind=DepthKind.RELATIVE_INVERSE)

    # Pixel-center crop + resize + pad invariance
    K_new, A = transform_intrinsics_crop_resize(K, crop_x=40.0, crop_y=20.0, scale_x=0.5, scale_y=0.5, pad_x=10.0, pad_y=5.0)
    uv_new, _ = project_pinhole(K_new, pts[:1])
    expected_u = 0.5 * (uv[0, 0] - 40.0 + 0.5) - 0.5 + 10.0
    expected_v = 0.5 * (uv[0, 1] - 20.0 + 0.5) - 0.5 + 5.0
    assert np.allclose(uv_new[0], [expected_u, expected_v], atol=1e-9)
    assert np.allclose((A @ np.array([uv[0, 0], uv[0, 1], 1.0]))[:2], uv_new[0], atol=1e-9)

    # Ground plane z=0 intersection + horizon abstention
    T_base_cam = se3_from_rt(R_BASE_CAM_IDEAL, np.array([1.5, 0.0, 1.6]))
    # Principal point ray is horizontal (parallel to ground z=0 -> invalid); below horizon hits ground
    uv_g = np.array([[640.0, 360.0], [640.0, 440.0], [640.0, 200.0]])
    pts_g, ok_g = intersect_ground_plane(K, uv_g, T_base_cam)
    assert list(ok_g) == [False, True, False]
    # v=440 -> dy/f = 80/800 = 0.1 down -> horizontal dist = 1.6 / 0.1 = 16.0 m ahead of camera => x=17.5 m
    assert np.allclose(pts_g[1], [17.5, 0.0, 0.0], atol=1e-9)


def test_bev_flu_half_open_boundaries_and_upward_normal() -> None:
    bev = BevGridSpec(x_min_m=-10.0, x_max_m=50.0, y_min_m=-20.0, y_max_m=20.0, resolution_m=0.25)
    assert (bev.n_rows, bev.n_cols) == (240, 160)
    # Explicit +z up normal (guards against M08 inverted col x row = [0,0,-1] bug)
    assert np.allclose(bev.normal_up_base, [0.0, 0.0, 1.0])

    # Exact half-open [x_min, x_max) x [y_min, y_max) boundary tests
    pts = np.array(
        [
            [-10.0, -20.0],  # min corner INCLUDED -> bottom-right (n_rows-1, n_cols-1)
            [50.0, 0.0],     # x_max EXCLUDED
            [0.0, 20.0],     # y_max EXCLUDED
            [49.99, 19.99],  # near max corner INCLUDED -> top-left (0, 0)
        ]
    )
    rows, cols, valid = bev.world_to_cell(pts)
    assert list(valid) == [True, False, False, True]
    assert (rows[0], cols[0]) == (239, 159)
    assert (rows[3], cols[3]) == (0, 0)


def test_v2_threejs_basis_and_carla_ue_conversion() -> None:
    # Three.js v2 proper rotation: det=+1, FLU forward (+x) -> -Z
    assert abs(float(np.linalg.det(R_THREE_V2_FROM_BASE_FLU)) - 1.0) < 1e-12
    assert np.allclose(base_flu_to_threejs_v2(np.array([10.0, 0.0, 0.0])), [0.0, 0.0, -10.0], atol=1e-12)
    assert np.allclose(base_flu_to_threejs_v2(np.array([0.0, 2.0, 0.0])), [-2.0, 0.0, 0.0], atol=1e-12)
    assert np.allclose(base_flu_to_threejs_v2(np.array([0.0, 0.0, 3.0])), [0.0, 3.0, 0.0], atol=1e-12)

    # CARLA UE left-handed (+y right) -> FLU (+y left)
    assert np.allclose(carla_ue_point_to_flu(np.array([5.0, 3.0, 1.5])), [5.0, -3.0, 1.5])
    T_flu, q = carla_ue_pose_to_flu([10.0, 4.0, 1.2], roll_deg=2.0, pitch_deg=-5.0, yaw_deg=90.0)
    assert q[3] >= 0.0
    # CARLA +90 deg CW yaw around +Z points along UE +Y (right), which is FLU -Y (yaw = -90 deg)
    fwd_flu = T_flu[:3, :3] @ np.array([1.0, 0.0, 0.0])
    assert fwd_flu[1] < -0.99  # pointing along FLU -y

    pos_ue, r_d, p_d, y_d = flu_pose_to_carla_ue(T_flu)
    assert np.allclose(pos_ue, [10.0, 4.0, 1.2], atol=1e-9)
    assert np.allclose([r_d, p_d, y_d], [2.0, -5.0, 90.0], atol=1e-9)

    # CARLA angular velocity pseudovector check: S [w_ue]_x S == [w_flu]_x
    R_ue0 = so3_exp(np.array([0.2, -0.4, 0.5]))
    w_ue = np.array([0.3, -0.5, 0.7])
    dt = 1e-6
    R_flu0 = carla_ue_rotation_to_flu(R_ue0)
    R_flu1 = carla_ue_rotation_to_flu(so3_exp(w_ue * dt) @ R_ue0)
    w_flu_fd = so3_log(R_flu1 @ R_flu0.T) / dt
    assert np.allclose(carla_ue_angular_velocity_to_flu(w_ue), w_flu_fd, atol=1e-6)
