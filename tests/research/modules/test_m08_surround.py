"""M08 Surround Stitching & Height-Aware Metric BEV Unit & Synthetic Scene Tests."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

from aether_adas.research.benchmarks import load_pre_registered_thresholds
from aether_adas.research.benchmarks.synthetic_world import build_synthetic_surround_scene
from aether_adas.research.core import (
    BevGridSpec,
    DepthKind,
    EnvelopeStatus,
    FRAME_BASE_LINK,
    MessageKey,
    MessageType,
    MetricValidationStatus,
    ReasonCode,
)
from aether_adas.research.modules.m08_surround import (
    BevCellState,
    CameraFrameInput,
    MetricBevBuilder,
    MetricBevConfig,
    SurroundOutputKind,
    ground_plane_ipm_pixel_to_base,
    project_base_points_to_camera,
    register_m08_backends,
    render_ground_plane_ipm,
    render_visual_panorama,
    validate_panorama_basis,
)
from aether_adas.research.modules.m14_depth import CpuSyntheticMetricDepthBackend
from aether_adas.research.runtime import BackendRegistry, BackendUnavailableError

ACTIVE_ROOT = Path(__file__).resolve().parents[3]
THRESHOLDS_PATH = ACTIVE_ROOT / "configs" / "research" / "m16_phase2_thresholds.json"


def _pose_key(seq: int = 1) -> MessageKey:
    return MessageKey("run_m08", 0, "ego_pose", MessageType.EGO_STATE, seq)


def test_flu_upward_normal_half_open_boundaries_and_mirrored_panorama_rejection() -> None:
    scene = build_synthetic_surround_scene(width=160, height=120)
    grid = scene.grid_spec

    # 1. Panorama basis handedness guard (fixes M08 audit bug #3!)
    # Valid FLU right-handed viewing triad: forward=[1,0,0], right=[0,-1,0], up=[0,0,1]
    f, r, u = validate_panorama_basis((1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0))
    assert np.allclose(np.cross(r, f), u, atol=1e-12)
    # Mirrored triad (passing FLU +y left as right) MUST be rejected!
    with pytest.raises(ValueError, match="mirrored"):
        validate_panorama_basis((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

    # 2. Ground-plane IPM roundtrip in FLU base_link (upward +z normal, z = 0)
    front = scene.views["front"]
    pts_gnd = np.array([[5.0, 0.0, 0.0], [8.0, 2.5, 0.0], [10.0, -3.0, 0.0]], dtype=np.float64)
    uv, ok_p = project_base_points_to_camera(pts_gnd, front.camera, front.T_base_cam)
    assert bool(np.all(ok_p))
    pts_rec, ok_i = ground_plane_ipm_pixel_to_base(uv, front.camera, front.T_base_cam, ground_z_m=0.0)
    assert bool(np.all(ok_i))
    assert float(np.max(np.abs(pts_rec - pts_gnd))) < 1e-10

    # 3. Half-open F00 BevGridSpec boundary check: x_min/y_min IN, x_max/y_max OUT (fixes M08 bug #2!)
    r_lo, c_lo, ok_lo = grid.world_to_cell(np.array([[grid.x_min_m, grid.y_min_m]]))
    _, _, ok_hi = grid.world_to_cell(np.array([[grid.x_max_m, grid.y_max_m]]))
    assert bool(ok_lo[0]) is True and bool(ok_hi[0]) is False
    assert int(r_lo[0]) == grid.n_rows - 1 and int(c_lo[0]) == grid.n_cols - 1

    # 4. Visual panorama & conditional ground IPM explicitly separated from metric BEV
    t0 = 1_750_000_000_000_000_000
    frames = {
        cid: CameraFrameInput(
            camera_id=cid,
            image_bgr=v.image_bgr,
            t_capture_ns=t0,
            t_measurement_ns=t0,
            clock_id="canonical_clock",
            calibration_id=scene.calibration_id,
            image_key=MessageKey("run_m08", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, 1),
        )
        for cid, v in scene.views.items()
    }
    pano = render_visual_panorama(scene.calibration_registry, scene.calibration_id, list(frames.keys()), frames, t0)
    assert pano.output_kind == SurroundOutputKind.VISUAL_PANORAMA
    assert float(np.mean(pano.visibility_mask)) > 0.60
    assert np.array_equal(pano.unknown_mask, ~pano.visibility_mask)

    ipm = render_ground_plane_ipm(scene.calibration_registry, scene.calibration_id, list(frames.keys()), frames, grid, t0)
    assert ipm.output_kind == SurroundOutputKind.GROUND_PLANE_IPM
    assert "ELEVATED_OBJECTS_DISTORTED" in ipm.planar_assumption_warning
    assert float(np.mean(ipm.visibility_mask)) > 0.60


def test_height_aware_metric_bev_occlusion_unknown_cells_overlap_and_correlation_damping() -> None:
    th = load_pre_registered_thresholds(THRESHOLDS_PATH)["m08_surround_bev"]
    scene = build_synthetic_surround_scene(width=160, height=120)
    t0 = 1_750_000_000_000_000_000
    synth_depth = CpuSyntheticMetricDepthBackend()

    depths = {
        cid: synth_depth.estimate_from_array(
            v.gt_axial_depth_m,
            v.camera,
            depth_kind=DepthKind.AXIAL_M,
            run_id="run_m08",
            epoch=0,
            seq=1,
            t_capture_ns=t0,
            t_measurement_ns=t0,
            image_key=MessageKey("run_m08", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, 1),
            calibration_id=scene.calibration_id,
            valid_mask=v.gt_valid_mask,
            sigma_z_m=np.where(v.gt_valid_mask, 0.05, 0.0),
        )
        for cid, v in scene.views.items()
    }

    builder = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=1, shared_source_correlation=0.5))
    bev = builder.build(
        scene.calibration_registry,
        scene.calibration_id,
        list(depths.keys()),
        depths,
        run_id="run_m08",
        epoch=0,
        seq=1,
        reference_time_ns=t0,
        reference_pose_key=_pose_key(1),
    )
    assert bev.envelope.status == EnvelopeStatus.VALID
    assert bev.envelope.metric_validation_status == MetricValidationStatus.METRIC_UNVALIDATED
    assert bev.output_kind == SurroundOutputKind.OCCUPANCY_EVIDENCE

    # 1. CRITICAL INVARIANT: Unobserved / blind-spot / occluded cells MUST remain UNKNOWN (0% misclassified as FREE!)
    assert np.any(bev.unknown_mask)  # blind spots & obstacle shadows exist
    unobs_as_free = float(np.mean(bev.cell_state[bev.unknown_mask] == int(BevCellState.FREE)))
    assert unobs_as_free == 0.0
    assert bool(np.all(bev.cell_state[bev.unknown_mask] == int(BevCellState.UNKNOWN)))

    # 2. Occlusion check behind lead_vehicle (x in [12.5, 16.0], y in [-0.5, 0.5] is occluded by 1.6m box at x in [8, 11.5])
    r_occ, c_occ, ok_occ = scene.grid_spec.world_to_cell(np.array([[13.5, 0.0]]))
    assert bool(ok_occ[0])
    assert bev.cell_state[r_occ[0], c_occ[0]] == int(BevCellState.UNKNOWN)

    # 3. CRITICAL FLU NORMAL FIX: Elevated lead_vehicle front face (x=8.0, y=0.0, z up to 1.6m) MUST have POSITIVE height!
    r_box, c_box, _ = scene.grid_spec.world_to_cell(np.array([[8.1, 0.0]]))
    assert bev.surface_observed_mask[r_box[0], c_box[0]]
    assert bev.height_max_m[r_box[0], c_box[0]] > 1.0  # strictly positive upward FLU +z!
    assert bev.height_max_m[r_box[0], c_box[0]] >= bev.height_min_m[r_box[0], c_box[0]]
    assert bev.cell_state[r_box[0], c_box[0]] == int(BevCellState.OCCUPIED)

    # 4. Height reconstruction RMSE on observed surface cells vs independent analytical GT
    # (compare front-face / observed obstacle cells and ground cells)
    gnd_obs = bev.surface_observed_mask & scene.gt_free_ground_mask
    assert np.any(gnd_obs)
    gnd_h_rmse = float(np.sqrt(np.mean(np.square(bev.height_mean_m[gnd_obs] - 0.0))))
    assert gnd_h_rmse <= th["height_reconstruction_rmse_max_m"]

    # 5. Visibility & camera overlap height consistency
    assert float(np.mean(bev.visibility_mask)) >= th["visibility_coverage_min"]
    assert bev.overlap_height_rmse_m is not None
    assert bev.overlap_height_rmse_m <= th["camera_overlap_height_consistency_max_m"]

    # 6. Correlation damping test: rho=1.0 (fully correlated) MUST produce <= log-odds confidence than rho=0.0 (independent)
    builder_indep = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=1, shared_source_correlation=0.0))
    builder_corr = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=1, shared_source_correlation=1.0))
    bev_i = builder_indep.build(
        scene.calibration_registry, scene.calibration_id, list(depths.keys()), depths,
        run_id="r", epoch=0, seq=2, reference_time_ns=t0, reference_pose_key=_pose_key(2)
    )
    bev_c = builder_corr.build(
        scene.calibration_registry, scene.calibration_id, list(depths.keys()), depths,
        run_id="r", epoch=0, seq=3, reference_time_ns=t0, reference_pose_key=_pose_key(3)
    )
    ov_cells = bev_i.source_count >= 2
    assert np.any(ov_cells)
    assert float(np.mean(bev_c.confidence[ov_cells])) <= float(np.mean(bev_i.confidence[ov_cells])) + 1e-12


def test_m08_fault_rejections_and_preserved_future_learned_bev_backends() -> None:
    scene = build_synthetic_surround_scene(width=160, height=120)
    t0 = 1_750_000_000_000_000_000
    synth_depth = CpuSyntheticMetricDepthBackend()
    builder_strict = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(allow_partial_cameras=False))
    builder_partial = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(allow_partial_cameras=True))

    # 1. Relative depth MUST be rejected from metric BEV!
    rel_depths = {
        cid: synth_depth.estimate_from_array(
            np.where(v.gt_valid_mask, 1.0 / np.maximum(v.gt_axial_depth_m, 0.5), 0.0),
            v.camera,
            depth_kind=DepthKind.RELATIVE_INVERSE,
            run_id="r", epoch=0, seq=1, t_capture_ns=t0, t_measurement_ns=t0,
            image_key=MessageKey("r", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, 1),
            calibration_id=scene.calibration_id,
            valid_mask=v.gt_valid_mask,
        )
        for cid, v in scene.views.items()
    }
    res_rel = builder_strict.build(
        scene.calibration_registry, scene.calibration_id, list(rel_depths.keys()), rel_depths,
        run_id="r", epoch=0, seq=1, reference_time_ns=t0, reference_pose_key=_pose_key(1)
    )
    assert res_rel.envelope.status == EnvelopeStatus.INVALID
    assert ReasonCode.NO_SCALE in res_rel.reasons

    # 2. Missing calibration ID rejected
    metric_depths = {
        cid: synth_depth.estimate_from_array(
            v.gt_axial_depth_m, v.camera, depth_kind=DepthKind.AXIAL_M,
            run_id="r", epoch=0, seq=2, t_capture_ns=t0, t_measurement_ns=t0,
            image_key=MessageKey("r", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, 2),
            calibration_id=scene.calibration_id, valid_mask=v.gt_valid_mask,
        )
        for cid, v in scene.views.items()
    }
    res_bad_cal = builder_strict.build(
        scene.calibration_registry, "nonexistent_cal_id", list(metric_depths.keys()), metric_depths,
        run_id="r", epoch=0, seq=2, reference_time_ns=t0, reference_pose_key=_pose_key(2)
    )
    assert res_bad_cal.envelope.status == EnvelopeStatus.INVALID
    assert ReasonCode.NO_CALIBRATION in res_bad_cal.reasons

    # 3. Stale timestamp rejected & missing camera causes explicit DEGRADED status in partial mode
    stale_front = synth_depth.estimate_from_array(
        scene.views["front"].gt_axial_depth_m, scene.views["front"].camera, depth_kind=DepthKind.AXIAL_M,
        run_id="r", epoch=0, seq=3, t_capture_ns=t0 - 500_000_000, t_measurement_ns=t0 - 500_000_000,
        image_key=MessageKey("r", 0, "cam_front", MessageType.SENSOR_FRAME, 3),
        calibration_id=scene.calibration_id, valid_mask=scene.views["front"].gt_valid_mask,
    )
    mixed = dict(metric_depths)
    mixed["front"] = stale_front
    res_deg = builder_partial.build(
        scene.calibration_registry, scene.calibration_id, list(mixed.keys()), mixed,
        run_id="r", epoch=0, seq=3, reference_time_ns=t0, reference_pose_key=_pose_key(3)
    )
    assert res_deg.envelope.status == EnvelopeStatus.DEGRADED
    assert "front" in res_deg.missing_or_rejected_cameras
    assert ReasonCode.STALE_INPUT in res_deg.reasons

    # 4. BackendRegistry preserves BEVFormer / BEVFusion / hybrid learned BEV as UNAVAILABLE future capabilities
    breg = BackendRegistry(host_gpu_available=False, host_vram_mb=0)
    register_m08_backends(breg)
    assert breg.is_eligible("M08_surround_stitching_and_bev", "m08_cpu_metric_bev")[0] is True
    for future_name in ("m08_bevformer", "m08_bevfusion", "m08_hybrid_learned_bev"):
        assert breg.is_eligible("M08_surround_stitching_and_bev", future_name)[0] is False
        with pytest.raises(BackendUnavailableError):
            breg.create("M08_surround_stitching_and_bev", future_name)

    assert "torch" not in sys.modules
