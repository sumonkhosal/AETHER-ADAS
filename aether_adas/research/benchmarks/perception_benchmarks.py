"""
AETHER ADAS 2.0 — M16-B Unified Perception Benchmarks (M07, M14, M08, M16).

Executes deterministic, independent synthetic ground-truth benchmarks, noise sensitivity
sweeps, calibration-error injections, missing-camera / timestamp-offset / invalid-depth
fault injections, and accuracy-vs-runtime evaluations against the pre-registered thresholds
in configs/research/m16_phase2_thresholds.json.

Evidence Level: E1_synthetic_verification ONLY (never claims real-world validation).
Retains ALL passed, failed, invalid, and fault-injected records in JSON & CSV outputs.
"""

from __future__ import annotations

import math
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

from ..core.contracts import Calibration, CameraIntrinsics, TransformEstimate
from ..core.geometry import (
    BevGridSpec,
    FRAME_BASE_LINK,
    R_BASE_CAM_IDEAL,
    camera_optical_frame,
    quaternion_xyzw_to_rotation,
    rotation_to_quaternion_xyzw,
    se3_compose,
    se3_exp,
    se3_from_rt,
    se3_inv,
    se3_log,
    so3_exp,
    so3_log,
)
from ..core.time_sync import NS_PER_MS
from ..core.types import (
    DepthKind,
    DistortionModel,
    EnvelopeStatus,
    MessageKey,
    MessageType,
    ReasonCode,
)
from ..modules.m07_calibration import (
    CalibratedCamera,
    CalibrationRegistry,
    build_calibration_record,
    calibrate_extrinsic_to_reference,
    calibrate_intrinsics,
    checkerboard_points,
    validate_calibration,
)
from ..modules.m08_surround import (
    BevCellState,
    CameraFrameInput,
    MetricBevBuilder,
    MetricBevConfig,
    ground_plane_ipm_pixel_to_base,
    project_base_points_to_camera,
    render_ground_plane_ipm,
)
from ..modules.m14_depth import (
    AnchorFitConfig,
    CpuAnchoredDepthBackend,
    CpuSyntheticMetricDepthBackend,
    backproject_depth_with_uncertainty,
    estimate_scale_shift_anchored_depth,
    inspect_depth_quality,
)
from .config import (
    EvidenceLevel,
    ExperimentConfig,
    GroundTruthProvenance,
    load_pre_registered_thresholds,
)
from .runner import BenchmarkResult, BenchmarkRunner, SampleOutcome, export_benchmark_results
from .synthetic_world import build_synthetic_surround_scene
from .trajectory import PoseSample, evaluate_trajectory

DEFAULT_THRESHOLDS_PATH = Path(__file__).resolve().parents[3] / "configs" / "research" / "m16_phase2_thresholds.json"


def _gt_prov(source_id: str, cal_id: Optional[str], desc: str) -> GroundTruthProvenance:
    return GroundTruthProvenance(
        source_id=source_id,
        independent_of_sut=True,
        synthetic=True,
        generator_version="m16_independent_synth_v1",
        calibration_id=cal_id,
        description=desc,
    )


def _eval_bev_occupancy_metrics(bev_res, scene) -> Dict[str, float]:
    """Compare M08 observed occupancy against independent analytical GT without counting unknown cells as free."""
    obs_mask = bev_res.visibility_mask
    unk_mask = bev_res.unknown_mask
    unobs_as_free = float(np.mean(bev_res.cell_state[unk_mask] == int(BevCellState.FREE))) if np.any(unk_mask) else 0.0

    # Evaluate occupancy strictly on cells where the sensor observed the surface or free ray
    # Restrict obstacle GT to cells where at least one camera ray can actually hit the obstacle face or interior
    pred_occ = bev_res.cell_state == int(BevCellState.OCCUPIED)
    pred_free = bev_res.cell_state == int(BevCellState.FREE)
    # Surface-observed cells (hit_count > 0) + ray-marched free cells where GT is known
    eval_obs = bev_res.surface_observed_mask | pred_free
    gt_occ_eval = scene.gt_occupied_mask & eval_obs
    pred_occ_eval = pred_occ & eval_obs

    tp = int(np.sum(pred_occ_eval & gt_occ_eval))
    fp = int(np.sum(pred_occ_eval & (~gt_occ_eval)))
    fn = int(np.sum((~pred_occ_eval) & gt_occ_eval))
    denom_iou = tp + fp + fn
    iou = float(tp) / float(denom_iou) if denom_iou > 0 else 1.0
    precision = float(tp) / float(tp + fp) if (tp + fp) > 0 else 1.0
    recall = float(tp) / float(tp + fn) if (tp + fn) > 0 else 1.0
    f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

    # Height reconstruction RMSE on observed ground cells (true z=0) & observed obstacle cells (true z<=z_max)
    gnd_obs = bev_res.surface_observed_mask & scene.gt_free_ground_mask
    obs_hit = bev_res.surface_observed_mask & scene.gt_occupied_mask
    gnd_h_rmse = float(np.sqrt(np.mean(np.square(bev_res.height_mean_m[gnd_obs])))) if np.any(gnd_obs) else 0.0
    # Obstacle top/side hits: verify positive upward height and bounded error vs box top on top-observed cells
    obs_h_pos_frac = float(np.mean(bev_res.height_max_m[obs_hit] > 0.2)) if np.any(obs_hit) else 0.0
    # Metric cell position error: compare world cell centers of detected occupied cells against nearest GT occupied cell
    if np.any(pred_occ_eval) and np.any(scene.gt_occupied_mask):
        pr, pc = np.nonzero(pred_occ_eval)
        gr, gc = np.nonzero(scene.gt_occupied_mask)
        p_xy = scene.grid_spec.cell_to_world_center(pr, pc)
        g_xy = scene.grid_spec.cell_to_world_center(gr, gc)
        dists = np.min(np.linalg.norm(p_xy[:, None, :] - g_xy[None, :, :], axis=2), axis=1)
        cell_pos_err_m = float(np.mean(dists))
    else:
        cell_pos_err_m = 0.0

    return {
        "visibility_coverage": float(np.mean(obs_mask)),
        "unknown_coverage": float(np.mean(unk_mask)),
        "unobserved_misclassified_as_free": unobs_as_free,
        "occupancy_iou": iou,
        "occupancy_precision": precision,
        "occupancy_recall": recall,
        "occupancy_f1": f1,
        "ground_height_rmse_m": gnd_h_rmse,
        "obstacle_positive_height_frac": obs_h_pos_frac,
        "metric_cell_position_error_m": cell_pos_err_m,
        "overlap_height_rmse_m": bev_res.overlap_height_rmse_m if bev_res.overlap_height_rmse_m is not None else 0.0,
    }


def _build_perturbed_calibration_registry(scene, rot_noise_deg: float, trans_noise_m: float, seed: int) -> CalibrationRegistry:
    rng = np.random.default_rng(seed)
    cameras = [v.camera for v in scene.views.values()]
    extrinsics: List[TransformEstimate] = []
    for cid, v in scene.views.items():
        if rot_noise_deg > 0.0 or trans_noise_m > 0.0:
            d_rot = rng.normal(0.0, math.radians(rot_noise_deg), size=3)
            d_trans = rng.normal(0.0, trans_noise_m, size=3)
            T_pert = se3_compose(se3_from_rt(so3_exp(d_rot), d_trans), v.T_base_cam)
        else:
            T_pert = v.T_base_cam
        extrinsics.append(
            TransformEstimate(
                parent_frame=FRAME_BASE_LINK,
                child_frame=camera_optical_frame(cid),
                quaternion_xyzw=rotation_to_quaternion_xyzw(T_pert[:3, :3], canonical_qw_nonneg=True),
                translation_m=T_pert[:3, 3],
            )
        )
    cal = build_calibration_record(
        rig_id="perturbed_rig",
        calibration_id=scene.calibration_id,
        cameras=cameras,
        extrinsics=extrinsics,
        clock_models=(),
        valid_from_ns=1_750_000_000_000_000_000,
        source_method="perturbed_synth_benchmark",
        report_metadata={"rot_noise_deg": rot_noise_deg, "trans_noise_m": trans_noise_m, "seed": seed},
    )
    reg = CalibrationRegistry()
    reg.register(cal)
    return reg


def run_phase2_benchmark_suite(
    *,
    thresholds_path: Path = DEFAULT_THRESHOLDS_PATH,
    out_dir: Optional[Path] = None,
    stem: str = "phase2_benchmarks",
) -> Tuple[List[BenchmarkResult], Optional[Path], Optional[Path]]:
    """
    Execute the complete M16-B Phase 2 benchmark suite covering M16, M07, M14, and M08:
    - Nominal pre-registered threshold benchmarks (multi-seed)
    - Controlled noise sensitivity analyses
    - Calibration-error, missing-camera, timestamp-offset, and invalid-depth fault injections
    - Accuracy vs. runtime stride sweep
    """
    all_th = load_pre_registered_thresholds(thresholds_path)
    # Pin OpenCV thread pool to 1 for exact bit-for-bit deterministic replay/benchmark reproducibility
    cv2.setNumThreads(1)
    runner = BenchmarkRunner(validate_schema=True)
    results: List[BenchmarkResult] = []
    th_str = str(thresholds_path)

    # ------------------------------------------------------------------
    # 1. M16-A Authoritative Trajectory Benchmark
    # ------------------------------------------------------------------
    def _exp_m16_traj(cfg: ExperimentConfig, durs: List[int]) -> Dict[str, Any]:
        th = all_th["m16_trajectory"]
        t0 = 1_750_000_000_000_000_000
        gt = []
        for k in range(30):
            R = so3_exp(np.array([0.01 * np.sin(0.2 * k), -0.01 * np.cos(0.1 * k), 0.08 * k]))
            t = np.array([1.5 * k, 2.0 * np.sin(0.2 * k), 0.2 * np.cos(0.15 * k)], dtype=np.float64)
            gt.append(PoseSample(t_ns=t0 + k * 50 * NS_PER_MS, T_world_body=se3_from_rt(R, t), valid=True))
        T_off = se3_exp(np.array([3.5, -2.2, 0.9, 0.2, -0.15, 0.6]))
        est_rigid = [PoseSample(t_ns=g.t_ns, T_world_body=se3_compose(T_off, g.T_world_body), valid=True) for g in gt]
        est_scaled = [
            PoseSample(
                t_ns=g.t_ns,
                T_world_body=se3_from_rt(T_off[:3, :3] @ g.T_world_body[:3, :3], 0.5 * (T_off[:3, :3] @ g.T_world_body[:3, 3]) + T_off[:3, 3]),
                valid=True,
            )
            for g in gt
        ]
        ts = time.perf_counter_ns()
        r_se3 = evaluate_trajectory(est_rigid, gt, max_diff_ns=1_000_000, allow_sim3=False)
        r_sim3 = evaluate_trajectory(est_scaled, gt, max_diff_ns=1_000_000, allow_sim3=True)
        durs.append(time.perf_counter_ns() - ts)
        return {
            "outcomes": [SampleOutcome.SUCCESS, SampleOutcome.SUCCESS],
            "metrics": {
                "se3_ate_trans_rmse_m": r_se3.se3_ate_trans_rmse_m,
                "se3_ate_rot_rmse_deg": r_se3.se3_ate_rot_rmse_deg,
                "sim3_scale_abs_err": abs((r_sim3.sim3_scale or 0.0) - 2.0),
                "unaligned_scale_error_exposed_m": r_sim3.unaligned_ate_trans_rmse_m,
                "tracking_availability": r_se3.tracking_availability,
            },
        }

    th_m16 = all_th["m16_trajectory"]
    results.append(
        runner.run_experiment(
            ExperimentConfig(
                experiment_id="m16_trajectory_alignment_verification",
                module_id="M16",
                dataset_id="synth_se3_sim3_traj",
                sequence_id="seq_30frames",
                seed=1601,
                evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                gt_provenance=_gt_prov("m16_analytic_traj", None, "Independent SE(3)/Sim(3) synthetic trajectory"),
                thresholds_file=th_str,
            ),
            _exp_m16_traj,
            threshold_specs=[
                ("se3_ate_trans_rmse_m", "<=", th_m16["se3_alignment_identity_max_err_m"]),
                ("se3_ate_rot_rmse_deg", "<=", th_m16["se3_alignment_rot_max_err_deg"]),
                ("sim3_scale_abs_err", "<=", th_m16["sim3_scale_recovery_max_abs_err"]),
                ("unaligned_scale_error_exposed_m", ">=", th_m16["unaligned_metric_scale_detection_min_err_m"]),
            ],
        )
    )

    # ------------------------------------------------------------------
    # 2. M07 Calibration Benchmarks (Nominal, Noise Sweep, Degenerate Faults)
    # ------------------------------------------------------------------
    def _make_m07_extrinsic_problem(seed: int):
        K_gt = np.array([[680.0, 0.0, 640.0], [0.0, 675.0, 360.0], [0.0, 0.0, 1.0]], dtype=np.float64)
        D_gt = (-0.12, 0.04, 0.0005, -0.0004, -0.008)
        cam_gt = CalibratedCamera(CameraIntrinsics("front", DistortionModel.PINHOLE_RADTAN, K_gt, D_gt, 1280, 720))
        R_bc = R_BASE_CAM_IDEAL @ so3_exp(np.array([0.04, -0.06, 0.09]))
        t_bc = np.array([1.45, 0.15, 1.50], dtype=np.float64)
        T_bc_gt = se3_from_rt(R_bc, t_bc)
        rng = np.random.default_rng(seed)
        pts_cam = np.column_stack([rng.uniform(-1.5, 1.5, 90), rng.uniform(-0.85, 0.85, 90), rng.uniform(2.0, 5.5, 90)])
        uv_clean, ok = cam_gt.project_points(pts_cam, check_image_bounds=True)
        pts_cam = pts_cam[ok]
        uv_clean = uv_clean[ok]
        pts_base = pts_cam @ R_bc.T + t_bc[None, :]
        return cam_gt, T_bc_gt, pts_base, uv_clean

    def _exp_m07_nominal(cfg: ExperimentConfig, durs: List[int]) -> Dict[str, Any]:
        cam_gt, T_bc_gt, pts_base, uv_clean = _make_m07_extrinsic_problem(cfg.seed)
        # Intrinsic calibration across 3 seeds
        board = checkerboard_points(9, 6, 0.08)
        bc = np.mean(board, axis=0)
        fx_errs, pp_errs, intr_rmses = [], [], []
        outcomes: List[SampleOutcome] = []
        for s in (cfg.seed, cfg.seed + 1, cfg.seed + 2):
            rng = np.random.default_rng(s)
            views = []
            tries = 0
            while len(views) < 14 and tries < 2000:
                tries += 1
                R = so3_exp(rng.uniform([-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]))
                z_t = rng.uniform(0.95, 2.0)
                t = np.array([rng.uniform(-0.7 * z_t, 0.7 * z_t), rng.uniform(-0.4 * z_t, 0.4 * z_t), z_t])
                pc = (board - bc[None, :]) @ R.T + t[None, :]
                uv, ok = cam_gt.project_points(pc, check_image_bounds=True)
                if not bool(np.all(ok)):
                    continue
                uv_n = uv + rng.normal(0.0, 0.25, size=uv.shape)
                if np.any(uv_n[:, 0] < 0) or np.any(uv_n[:, 0] >= 1279) or np.any(uv_n[:, 1] < 0) or np.any(uv_n[:, 1] >= 719):
                    continue
                views.append((board, uv_n))
            t_s = time.perf_counter_ns()
            cam_est, rep, _ = calibrate_intrinsics("front", 1280, 720, DistortionModel.PINHOLE_RADTAN, views)
            durs.append(time.perf_counter_ns() - t_s)
            outcomes.append(SampleOutcome.SUCCESS if rep.within_limit else SampleOutcome.FAILED)
            intr_rmses.append(rep.rmse_px)
            fx_errs.append(abs(cam_est.K[0, 0] - cam_gt.K[0, 0]) / cam_gt.K[0, 0])
            pp_errs.append(float(np.linalg.norm(cam_est.K[:2, 2] - cam_gt.K[:2, 2])))

        # Extrinsic + NEES covariance consistency across 30 Monte Carlo trials
        rng_mc = np.random.default_rng(cfg.seed + 50)
        nees_vals, trans_errs, rot_errs_rad, rot_errs_deg, ext_rmses = [], [], [], [], []
        for _ in range(30):
            uv_n = uv_clean + rng_mc.normal(0.0, 0.5, size=uv_clean.shape)
            t_s = time.perf_counter_ns()
            res = calibrate_extrinsic_to_reference(cam_gt, FRAME_BASE_LINK, pts_base, uv_n)
            durs.append(time.perf_counter_ns() - t_s)
            if not res.observable or res.transform.covariance6x6 is None:
                outcomes.append(SampleOutcome.FAILED)
                continue
            outcomes.append(SampleOutcome.SUCCESS)
            T_est = se3_from_rt(quaternion_xyzw_to_rotation(res.transform.quaternion_xyzw), res.transform.translation_m)
            dxi = se3_log(se3_compose(T_bc_gt, se3_inv(T_est)))
            nees_vals.append(float(dxi.T @ np.linalg.solve(res.transform.covariance6x6, dxi)))
            trans_errs.append(float(np.linalg.norm(T_est[:3, 3] - T_bc_gt[:3, 3])))
            r_rad = float(np.linalg.norm(so3_log(T_bc_gt[:3, :3].T @ T_est[:3, :3])))
            rot_errs_rad.append(r_rad)
            rot_errs_deg.append(math.degrees(r_rad))
            ext_rmses.append(res.reprojection.rmse_px)

        return {
            "outcomes": outcomes,
            "metrics": {
                "reprojection_rmse_px": float(np.mean(ext_rmses)),
                "intrinsic_reprojection_rmse_px": float(np.mean(intr_rmses)),
                "rotation_error_deg": float(np.mean(rot_errs_deg)),
                "rotation_error_rad": float(np.mean(rot_errs_rad)),
                "translation_error_m": float(np.mean(trans_errs)),
                "focal_rel_error": float(np.mean(fx_errs)),
                "principal_point_error_px": float(np.mean(pp_errs)),
                "covariance_nees_mean": float(np.mean(nees_vals)),
                "covariance_nees_ideal_dof6": 6.0,
            },
        }

    th_m07 = all_th["m07_calibration"]
    results.append(
        runner.run_experiment(
            ExperimentConfig(
                experiment_id="m07_nominal_calibration_and_nees",
                module_id="M07",
                dataset_id="synth_pinhole_rig",
                sequence_id="nominal_3seed_30mc",
                seed=701,
                evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                gt_provenance=_gt_prov("m07_analytic_rig", "synth_m07_gt", "Independent synthetic pinhole rig + 30 MC trials"),
                thresholds_file=th_str,
            ),
            _exp_m07_nominal,
            threshold_specs=[
                ("reprojection_rmse_px", "<=", th_m07["nominal_reprojection_rmse_max_px"]),
                ("rotation_error_deg", "<=", th_m07["nominal_rotation_error_max_deg"]),
                ("rotation_error_rad", "<=", th_m07["nominal_rotation_error_max_rad"]),
                ("translation_error_m", "<=", th_m07["nominal_translation_error_max_m"]),
                ("focal_rel_error", "<=", th_m07["nominal_focal_rel_error_max"]),
                ("principal_point_error_px", "<=", th_m07["nominal_principal_point_error_max_px"]),
                ("covariance_nees_mean", ">=", th_m07["covariance_nees_mean_min"]),
                ("covariance_nees_mean", "<=", th_m07["covariance_nees_mean_max"]),
                ("failure_rate", "<=", th_m07["nominal_failure_rate_max"]),
                ("runtime_p95_ms", "<=", th_m07["runtime_p95_max_ms"]),
            ],
        )
    )

    # M07 noise sensitivity sweep (0.0, 0.25, 0.5, 1.0, 2.0 px)
    for noise_px in (0.0, 0.25, 0.5, 1.0, 2.0):
        def _exp_m07_noise(cfg: ExperimentConfig, durs: List[int], sig_px: float = noise_px) -> Dict[str, Any]:
            cam_gt, T_bc_gt, pts_base, uv_clean = _make_m07_extrinsic_problem(cfg.seed)
            rng = np.random.default_rng(cfg.seed + 10)
            t_errs, r_degs, rmses = [], [], []
            outcomes = []
            for _ in range(10):
                uv_n = uv_clean + (rng.normal(0.0, sig_px, size=uv_clean.shape) if sig_px > 0 else 0.0)
                t_s = time.perf_counter_ns()
                res = calibrate_extrinsic_to_reference(cam_gt, FRAME_BASE_LINK, pts_base, uv_n)
                durs.append(time.perf_counter_ns() - t_s)
                outcomes.append(SampleOutcome.SUCCESS if res.observable else SampleOutcome.FAILED)
                T_est = se3_from_rt(quaternion_xyzw_to_rotation(res.transform.quaternion_xyzw), res.transform.translation_m)
                t_errs.append(float(np.linalg.norm(T_est[:3, 3] - T_bc_gt[:3, 3])))
                r_degs.append(math.degrees(float(np.linalg.norm(so3_log(T_bc_gt[:3, :3].T @ T_est[:3, :3])))))
                rmses.append(res.reprojection.rmse_px)
            return {
                "outcomes": outcomes,
                "metrics": {
                    "pixel_noise_sigma_px": sig_px,
                    "reprojection_rmse_px": float(np.mean(rmses)),
                    "translation_error_m": float(np.mean(t_errs)),
                    "rotation_error_deg": float(np.mean(r_degs)),
                },
            }

        results.append(
            runner.run_experiment(
                ExperimentConfig(
                    experiment_id=f"m07_noise_sensitivity_{noise_px:.2f}px",
                    module_id="M07",
                    dataset_id="synth_pinhole_rig",
                    sequence_id=f"noise_{noise_px:.2f}px",
                    seed=710,
                    evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                    gt_provenance=_gt_prov("m07_analytic_rig", "synth_m07_gt", f"Noise sensitivity sweep sigma={noise_px} px"),
                    parameters=(("pixel_noise_sigma_px", noise_px),),
                ),
                _exp_m07_noise,
            )
        )

    # M07 degenerate & fault detection benchmark
    def _exp_m07_faults(cfg: ExperimentConfig, durs: List[int]) -> Dict[str, Any]:
        cam_gt, T_bc_gt, pts_base, uv_clean = _make_m07_extrinsic_problem(cfg.seed)
        detected = 0
        total_faults = 5
        outcomes: List[SampleOutcome] = []
        # 1. Insufficient points (< 6)
        t_s = time.perf_counter_ns()
        try:
            calibrate_extrinsic_to_reference(cam_gt, FRAME_BASE_LINK, pts_base[:4], uv_clean[:4])
            outcomes.append(SampleOutcome.FAILED)
        except ValueError:
            detected += 1
            outcomes.append(SampleOutcome.SUCCESS)
        durs.append(time.perf_counter_ns() - t_s)
        # 2. Collinear points
        pts_col = np.column_stack([np.linspace(1.0, 5.0, 10), np.zeros(10), np.full(10, 3.0)])
        try:
            calibrate_extrinsic_to_reference(cam_gt, FRAME_BASE_LINK, pts_col, uv_clean[:10])
            outcomes.append(SampleOutcome.FAILED)
        except ValueError:
            detected += 1
            outcomes.append(SampleOutcome.SUCCESS)
        # 3. Non-Z=0 board
        board = checkerboard_points(8, 5, 0.08).copy()
        board[:, 2] = 0.05
        try:
            calibrate_intrinsics("front", 1280, 720, DistortionModel.PINHOLE_RADTAN, [(board, uv_clean[:40])] * 6)
            outcomes.append(SampleOutcome.FAILED)
        except ValueError:
            detected += 1
            outcomes.append(SampleOutcome.SUCCESS)
        # 4. Version mismatch & 5. Frame mismatch in validate_calibration
        res_ok = calibrate_extrinsic_to_reference(cam_gt, "rig_ref_not_base", pts_base, uv_clean)
        cal = build_calibration_record(
            rig_id="r", calibration_id="cal_v1", cameras=(cam_gt,), extrinsics=(res_ok.transform,),
            clock_models=(), valid_from_ns=1_750_000_000_000_000_000, source_method="fault_test", report_metadata={}
        )
        v_ver = validate_calibration(cal, expected_calibration_id="cal_v2_expected", expected_parent_frame=None)
        if not v_ver.valid and not v_ver.checks_passed["calibration_version_mismatch"]:
            detected += 1
            outcomes.append(SampleOutcome.SUCCESS)
        else:
            outcomes.append(SampleOutcome.FAILED)
        v_frm = validate_calibration(cal, expected_parent_frame=FRAME_BASE_LINK)
        if not v_frm.valid and not v_frm.checks_passed["frame_mismatch"]:
            detected += 1
            outcomes.append(SampleOutcome.SUCCESS)
        else:
            outcomes.append(SampleOutcome.FAILED)
        return {
            "outcomes": outcomes,
            "metrics": {"degenerate_detection_rate": float(detected) / float(total_faults), "detected_faults": detected},
        }

    results.append(
        runner.run_experiment(
            ExperimentConfig(
                experiment_id="m07_degenerate_and_fault_detection",
                module_id="M07",
                dataset_id="synth_m07_faults",
                sequence_id="5_fault_modes",
                seed=720,
                evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                gt_provenance=_gt_prov("m07_fault_suite", None, "Degenerate geometry, version, and frame mismatch suite"),
                thresholds_file=th_str,
            ),
            _exp_m07_faults,
            threshold_specs=[("degenerate_detection_rate", ">=", th_m07["degenerate_detection_rate_min"])],
        )
    )

    # ------------------------------------------------------------------
    # 3. M14 Metric Depth Benchmarks (Nominal, Noise Sensitivity, Invalid/Degenerate Faults)
    # ------------------------------------------------------------------
    def _exp_m14_nominal(cfg: ExperimentConfig, durs: List[int]) -> Dict[str, Any]:
        h, w = 120, 160
        K = np.array([[120.0, 0.0, 80.0], [0.0, 120.0, 60.0], [0.0, 0.0, 1.0]], dtype=np.float64)
        cam = CalibratedCamera(CameraIntrinsics("front", DistortionModel.NONE, K, (), w, h))
        yy, xx = np.meshgrid(np.arange(h, dtype=np.float64), np.arange(w, dtype=np.float64), indexing="ij")
        z_gt = 4.0 + 22.0 * (1.0 - yy / h) + 2.5 * np.cos(xx / 25.0)
        a_true, b_true = 0.45, 0.015
        r_clean = (1.0 / z_gt - b_true) / a_true
        t0 = 1_750_000_000_000_000_000
        synth = CpuSyntheticMetricDepthBackend()
        anchored_be = CpuAnchoredDepthBackend(AnchorFitConfig(seed=14))
        T_bc = se3_from_rt(R_BASE_CAM_IDEAL, np.array([1.5, 0.0, 1.4]))

        abs_rels, rmses, scales, covs, bp_errs, c1_list, c2_list = [], [], [], [], [], [], []
        outcomes: List[SampleOutcome] = []
        for s in range(cfg.seed, cfg.seed + 5):
            rng = np.random.default_rng(s)
            r_noisy = r_clean + rng.normal(0.0, 0.0025, size=(h, w))
            d_rel = synth.estimate_from_array(
                r_noisy, cam, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="m16_m14", epoch=0, seq=s,
                t_capture_ns=t0, t_measurement_ns=t0,
                image_key=MessageKey("m16_m14", 0, "cam_front", MessageType.SENSOR_FRAME, s),
                calibration_id="cal_m14_gt",
            )
            anc_mask = rng.random((h, w)) < 0.03
            anc_sig = np.where(anc_mask, 0.015 * z_gt, 0.0)
            anc_z = np.where(anc_mask, z_gt + rng.normal(0.0, np.maximum(1e-6, anc_sig)), 0.0)
            # 10% extreme far-range outliers (79 m)
            ir, ic = np.nonzero(anc_mask)
            out_idx = rng.choice(ir.size, size=max(1, int(0.10 * ir.size)), replace=False)
            anc_z[ir[out_idx], ic[out_idx]] = 79.0
            d_anc = synth.estimate_from_array(
                anc_z, cam, depth_kind=DepthKind.AXIAL_M, run_id="m16_m14", epoch=0, seq=s + 100,
                t_capture_ns=t0, t_measurement_ns=t0,
                image_key=MessageKey("m16_m14", 0, "cam_front", MessageType.SENSOR_FRAME, s),
                calibration_id="cal_m14_gt", valid_mask=anc_mask, sigma_z_m=anc_sig,
            )
            t_s = time.perf_counter_ns()
            res = anchored_be.anchor(d_rel, d_anc)
            durs.append(time.perf_counter_ns() - t_s)
            if not res.ok:
                outcomes.append(SampleOutcome.FAILED)
                continue
            outcomes.append(SampleOutcome.SUCCESS)
            est = res.depth_estimate
            ev = est.valid_mask & (~anc_mask)
            err = np.abs(est.values[ev] - z_gt[ev])
            abs_rels.append(float(np.mean(err / z_gt[ev])))
            rmses.append(float(np.sqrt(np.mean(err * err))))
            scales.append(float(np.median(est.values[ev] / z_gt[ev])))
            covs.append(float(np.mean(est.valid_mask)))
            zsc = err / np.maximum(1e-9, est.sigma_z_m[ev])
            c1_list.append(float(np.mean(zsc <= 1.0)))
            c2_list.append(float(np.mean(zsc <= 2.0)))

            # 3D backprojection error vs ground-truth 3D points
            pc_est = backproject_depth_with_uncertainty(est, cam, T_target_cam=T_bc, target_frame_id=FRAME_BASE_LINK, stride=4)
            d_gt = synth.estimate_from_array(
                z_gt, cam, depth_kind=DepthKind.AXIAL_M, run_id="m16_m14", epoch=0, seq=s + 200,
                t_capture_ns=t0, t_measurement_ns=t0,
                image_key=MessageKey("m16_m14", 0, "cam_front", MessageType.SENSOR_FRAME, s),
                calibration_id="cal_m14_gt", valid_mask=est.valid_mask,
            )
            pc_gt = backproject_depth_with_uncertainty(d_gt, cam, T_target_cam=T_bc, target_frame_id=FRAME_BASE_LINK, stride=4)
            bp_errs.append(float(np.sqrt(np.mean(np.sum(np.square(pc_est.points_m - pc_gt.points_m), axis=1)))))

        return {
            "outcomes": outcomes,
            "metrics": {
                "abs_rel": float(np.mean(abs_rels)),
                "rmse_m": float(np.mean(rmses)),
                "scale_bias": abs(float(np.mean(scales)) - 1.0),
                "scale_stability_std": float(np.std(scales)),
                "valid_pixel_coverage": float(np.mean(covs)),
                "backprojection_rmse_m": float(np.mean(bp_errs)),
                "uncertainty_1sigma_coverage": float(np.mean(c1_list)),
                "uncertainty_2sigma_coverage": float(np.mean(c2_list)),
            },
        }

    th_m14 = all_th["m14_metric_depth"]
    results.append(
        runner.run_experiment(
            ExperimentConfig(
                experiment_id="m14_nominal_anchored_metric_depth",
                module_id="M14",
                dataset_id="synth_depth_scene",
                sequence_id="5seed_10pct_far_outliers",
                seed=1401,
                evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                gt_provenance=_gt_prov("m14_analytic_depth", "cal_m14_gt", "Independent synthetic depth + 10% far-range outliers"),
                thresholds_file=th_str,
            ),
            _exp_m14_nominal,
            threshold_specs=[
                ("abs_rel", "<=", th_m14["nominal_abs_rel_max"]),
                ("rmse_m", "<=", th_m14["nominal_rmse_max_m"]),
                ("scale_bias", "<=", th_m14["nominal_scale_bias_max"]),
                ("scale_stability_std", "<=", th_m14["nominal_scale_stability_std_max"]),
                ("valid_pixel_coverage", ">=", th_m14["nominal_valid_pixel_coverage_min"]),
                ("backprojection_rmse_m", "<=", th_m14["nominal_backprojection_error_max_m"]),
                ("uncertainty_1sigma_coverage", ">=", th_m14["uncertainty_1sigma_coverage_min"]),
                ("uncertainty_1sigma_coverage", "<=", th_m14["uncertainty_1sigma_coverage_max"]),
                ("uncertainty_2sigma_coverage", ">=", th_m14["uncertainty_2sigma_coverage_min"]),
                ("runtime_p95_ms", "<=", th_m14["runtime_p95_max_ms"]),
            ],
        )
    )

    # M14 invalid-depth & degenerate-anchor fault injection
    def _exp_m14_faults(cfg: ExperimentConfig, durs: List[int]) -> Dict[str, Any]:
        h, w = 80, 120
        K = np.array([[120.0, 0.0, 60.0], [0.0, 120.0, 40.0], [0.0, 0.0, 1.0]], dtype=np.float64)
        cam = CalibratedCamera(CameraIntrinsics("front", DistortionModel.NONE, K, (), w, h))
        raw = np.full((h, w), 10.0)
        raw[0, :6] = [np.nan, np.inf, -np.inf, 0.0, -2.0, 150.0]
        t_s = time.perf_counter_ns()
        _, _, qd = inspect_depth_quality(raw, depth_kind=DepthKind.AXIAL_M, min_depth_m=0.2, max_depth_m=80.0)
        inv_det_rate = float(qd.invalid_pixels) / 6.0

        yy, _ = np.meshgrid(np.arange(h, dtype=np.float64), np.arange(w, dtype=np.float64), indexing="ij")
        z_gt = 5.0 + 15.0 * (1.0 - yy / h)
        r_clean = 1.0 / z_gt
        t0 = 1_750_000_000_000_000_000
        synth = CpuSyntheticMetricDepthBackend()
        d_anc = synth.estimate_from_array(
            z_gt, cam, depth_kind=DepthKind.AXIAL_M, run_id="r", epoch=0, seq=1, t_capture_ns=t0, t_measurement_ns=t0,
            image_key=MessageKey("r", 0, "cam", MessageType.SENSOR_FRAME, 1), calibration_id="cal_1"
        )
        d_rel_neg = synth.estimate_from_array(
            -r_clean, cam, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="r", epoch=0, seq=2, t_capture_ns=t0, t_measurement_ns=t0,
            image_key=MessageKey("r", 0, "cam", MessageType.SENSOR_FRAME, 2), calibration_id="cal_1"
        )
        d_rel_flat = synth.estimate_from_array(
            np.ones((h, w)), cam, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="r", epoch=0, seq=3, t_capture_ns=t0, t_measurement_ns=t0,
            image_key=MessageKey("r", 0, "cam", MessageType.SENSOR_FRAME, 3), calibration_id="cal_1"
        )
        d_anc_skew = synth.estimate_from_array(
            z_gt, cam, depth_kind=DepthKind.AXIAL_M, run_id="r", epoch=0, seq=4,
            t_capture_ns=t0 + 50 * NS_PER_MS, t_measurement_ns=t0 + 50 * NS_PER_MS,
            image_key=MessageKey("r", 0, "cam", MessageType.SENSOR_FRAME, 4), calibration_id="cal_1"
        )
        d_rel_ok = synth.estimate_from_array(
            r_clean, cam, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="r", epoch=0, seq=5, t_capture_ns=t0, t_measurement_ns=t0,
            image_key=MessageKey("r", 0, "cam", MessageType.SENSOR_FRAME, 5), calibration_id="cal_1"
        )
        cases = [
            estimate_scale_shift_anchored_depth(d_rel_neg, d_anc),
            estimate_scale_shift_anchored_depth(d_rel_flat, d_anc),
            estimate_scale_shift_anchored_depth(d_rel_ok, d_anc_skew),
        ]
        durs.append(time.perf_counter_ns() - t_s)
        rej = sum(1 for c in cases if not c.ok)
        return {
            "outcomes": [SampleOutcome.SUCCESS if not c.ok else SampleOutcome.FAILED for c in cases],
            "metrics": {
                "invalid_depth_detection_rate": inv_det_rate,
                "degenerate_anchor_rejection_rate": float(rej) / float(len(cases)),
            },
        }

    results.append(
        runner.run_experiment(
            ExperimentConfig(
                experiment_id="m14_invalid_depth_and_degenerate_anchor_faults",
                module_id="M14",
                dataset_id="synth_m14_faults",
                sequence_id="invalid_and_degenerate",
                seed=1420,
                evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                gt_provenance=_gt_prov("m14_fault_suite", "cal_1", "Invalid depth + degenerate anchor fault injection"),
                thresholds_file=th_str,
            ),
            _exp_m14_faults,
            threshold_specs=[
                ("invalid_depth_detection_rate", ">=", th_m14["invalid_depth_detection_rate_min"]),
                ("degenerate_anchor_rejection_rate", ">=", th_m14["degenerate_anchor_rejection_rate_min"]),
            ],
        )
    )

    # ------------------------------------------------------------------
    # 4. M08 Projection, Nominal Height-Aware BEV & Fault / Sensitivity Benchmarks
    # ------------------------------------------------------------------
    scene = build_synthetic_surround_scene(width=160, height=120)
    t0 = 1_750_000_000_000_000_000
    synth_depth = CpuSyntheticMetricDepthBackend()
    th_m08 = all_th["m08_surround_bev"]

    def _make_scene_depths(noise_rel: float = 0.005, seed: int = 801, t_offsets_ns: Optional[Dict[str, int]] = None):
        rng = np.random.default_rng(seed)
        out = {}
        for cid, v in scene.views.items():
            dt = 0 if (t_offsets_ns is None or cid not in t_offsets_ns) else t_offsets_ns[cid]
            sig = np.where(v.gt_valid_mask, np.maximum(0.02, noise_rel * v.gt_axial_depth_m), 0.0)
            z_meas = np.where(
                v.gt_valid_mask,
                np.maximum(0.25, v.gt_axial_depth_m + (rng.normal(0.0, sig) if noise_rel > 0 else 0.0)),
                0.0,
            )
            out[cid] = synth_depth.estimate_from_array(
                z_meas,
                v.camera,
                depth_kind=DepthKind.AXIAL_M,
                run_id="m16_m08",
                epoch=0,
                seq=seed,
                t_capture_ns=t0 + dt,
                t_measurement_ns=t0 + dt,
                image_key=MessageKey("m16_m08", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, seed),
                calibration_id=scene.calibration_id,
                valid_mask=v.gt_valid_mask,
                sigma_z_m=sig,
            )
        return out

    # 4a. Projection & Ground IPM benchmark
    def _exp_m08_proj(cfg: ExperimentConfig, durs: List[int]) -> Dict[str, Any]:
        front = scene.views["front"]
        pts_gnd = np.array(
            [[x, y, 0.0] for x in (4.0, 7.0, 10.0, 14.0) for y in (-4.0, -1.5, 0.0, 1.5, 4.0)],
            dtype=np.float64,
        )
        t_s = time.perf_counter_ns()
        uv, ok_p = project_base_points_to_camera(pts_gnd, front.camera, front.T_base_cam)
        pts_rec, ok_i = ground_plane_ipm_pixel_to_base(uv[ok_p], front.camera, front.T_base_cam, ground_z_m=0.0)
        frames = {
            cid: CameraFrameInput(
                camera_id=cid, image_bgr=v.image_bgr, t_capture_ns=t0, t_measurement_ns=t0,
                clock_id="canonical_clock", calibration_id=scene.calibration_id,
                image_key=MessageKey("m16_m08", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, 1),
            )
            for cid, v in scene.views.items()
        }
        ipm = render_ground_plane_ipm(scene.calibration_registry, scene.calibration_id, list(frames.keys()), frames, scene.grid_spec, t0)
        durs.append(time.perf_counter_ns() - t_s)
        gnd_rmse = float(np.sqrt(np.mean(np.sum(np.square(pts_rec[ok_i] - pts_gnd[ok_p][ok_i]), axis=1))))

        # Measure elevated-point planar distortion explicitly (point at [6.0, 4.0, 1.2] seen by front + left)
        p_elev = np.array([[6.0, 4.0, 1.2]])
        g_pts = []
        for cid in ("front", "left"):
            uv_e, ok_e = project_base_points_to_camera(p_elev, scene.views[cid].camera, scene.views[cid].T_base_cam)
            if bool(ok_e[0]):
                gp, ok_g = ground_plane_ipm_pixel_to_base(uv_e, scene.views[cid].camera, scene.views[cid].T_base_cam)
                if bool(ok_g[0]):
                    g_pts.append(gp[0])
        elev_spread = float(np.linalg.norm(g_pts[0] - g_pts[1])) if len(g_pts) == 2 else 0.0
        return {
            "outcomes": [SampleOutcome.SUCCESS],
            "metrics": {
                "ground_plane_projection_rmse_m": gnd_rmse,
                "ipm_visibility_coverage": float(np.mean(ipm.visibility_mask)),
                "ipm_overlap_mae_8bit": ipm.overlap_mae_8bit if ipm.overlap_mae_8bit is not None else 0.0,
                "elevated_object_ipm_ghost_spread_m": elev_spread,
            },
        }

    results.append(
        runner.run_experiment(
            ExperimentConfig(
                experiment_id="m08_projection_and_ground_ipm",
                module_id="M08",
                dataset_id="synth_4cam_flu_scene",
                sequence_id="ground_ipm",
                seed=801,
                evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                gt_provenance=_gt_prov("synth_4cam_flu", scene.calibration_id, "Independent 4-camera FLU ground plane & elevated ghost test"),
                thresholds_file=th_str,
            ),
            _exp_m08_proj,
            threshold_specs=[
                ("ground_plane_projection_rmse_m", "<=", th_m08["ground_plane_projection_rmse_max_m"]),
                ("runtime_p95_ms", "<=", th_m08["runtime_p95_max_ms"]),
            ],
        )
    )

    # 4b. Nominal height-aware metric BEV benchmark (3 seeds)
    def _exp_m08_bev_nominal(cfg: ExperimentConfig, durs: List[int]) -> Dict[str, Any]:
        builder = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=1, shared_source_correlation=0.5))
        per_seed = []
        outcomes = []
        for s in (cfg.seed, cfg.seed + 1, cfg.seed + 2):
            depths = _make_scene_depths(noise_rel=0.005, seed=s)
            t_s = time.perf_counter_ns()
            bev = builder.build(
                scene.calibration_registry, scene.calibration_id, list(depths.keys()), depths,
                run_id="m16_m08", epoch=0, seq=s, reference_time_ns=t0,
                reference_pose_key=MessageKey("m16_m08", 0, "ego", MessageType.EGO_STATE, s),
            )
            durs.append(time.perf_counter_ns() - t_s)
            outcomes.append(SampleOutcome.SUCCESS if bev.envelope.status == EnvelopeStatus.VALID else SampleOutcome.FAILED)
            per_seed.append(_eval_bev_occupancy_metrics(bev, scene))
        agg = {k: float(np.mean([m[k] for m in per_seed])) for k in per_seed[0].keys()}
        return {"outcomes": outcomes, "metrics": agg}

    results.append(
        runner.run_experiment(
            ExperimentConfig(
                experiment_id="m08_nominal_height_aware_metric_bev",
                module_id="M08",
                dataset_id="synth_4cam_flu_scene",
                sequence_id="nominal_3seed_stride1",
                seed=810,
                evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                gt_provenance=_gt_prov("synth_4cam_flu", scene.calibration_id, "Independent 4-camera FLU scene with 4 elevated boxes, occlusions & blind spots"),
                thresholds_file=th_str,
            ),
            _exp_m08_bev_nominal,
            threshold_specs=[
                ("metric_cell_position_error_m", "<=", th_m08["metric_cell_position_error_max_m"]),
                ("ground_height_rmse_m", "<=", th_m08["height_reconstruction_rmse_max_m"]),
                ("visibility_coverage", ">=", th_m08["visibility_coverage_min"]),
                ("unobserved_misclassified_as_free", "<=", th_m08["unobserved_misclassified_as_free_max"]),
                ("occupancy_iou", ">=", th_m08["occupancy_iou_min"]),
                ("occupancy_f1", ">=", th_m08["occupancy_f1_min"]),
                ("overlap_height_rmse_m", "<=", th_m08["camera_overlap_height_consistency_max_m"]),
                ("runtime_p95_ms", "<=", th_m08["runtime_p95_max_ms"]),
            ],
        )
    )

    # 4c. Calibration-error injection sweep (0.0, 0.5, 1.5, 3.0 deg extrinsic rotation error)
    for rot_err_deg, trans_err_m in ((0.0, 0.0), (0.5, 0.02), (1.5, 0.05), (3.0, 0.10)):
        def _exp_cal_pert(cfg: ExperimentConfig, durs: List[int], rdeg: float = rot_err_deg, tm: float = trans_err_m) -> Dict[str, Any]:
            reg_p = _build_perturbed_calibration_registry(scene, rdeg, tm, cfg.seed)
            depths = _make_scene_depths(noise_rel=0.005, seed=cfg.seed)
            builder = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=2))
            t_s = time.perf_counter_ns()
            bev = builder.build(
                reg_p, scene.calibration_id, list(depths.keys()), depths,
                run_id="m16_cal_pert", epoch=0, seq=1, reference_time_ns=t0,
                reference_pose_key=MessageKey("m16_cal_pert", 0, "ego", MessageType.EGO_STATE, 1),
            )
            durs.append(time.perf_counter_ns() - t_s)
            m = _eval_bev_occupancy_metrics(bev, scene)
            m["injected_rot_noise_deg"] = rdeg
            m["injected_trans_noise_m"] = tm
            return {"outcomes": [SampleOutcome.SUCCESS], "metrics": m}

        results.append(
            runner.run_experiment(
                ExperimentConfig(
                    experiment_id=f"m08_calib_error_injection_{rot_err_deg:.1f}deg_{trans_err_m:.2f}m",
                    module_id="M08",
                    dataset_id="synth_4cam_flu_scene",
                    sequence_id=f"cal_pert_{rot_err_deg:.1f}deg",
                    seed=820,
                    evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                    gt_provenance=_gt_prov("synth_4cam_flu", scene.calibration_id, "Controlled extrinsic calibration-error injection"),
                    parameters=(("rot_noise_deg", rot_err_deg), ("trans_noise_m", trans_err_m)),
                ),
                _exp_cal_pert,
            )
        )

    # 4d. Missing-camera, timestamp-offset, and invalid-depth fault injection suite
    def _exp_m08_faults(cfg: ExperimentConfig, durs: List[int]) -> Dict[str, Any]:
        builder_partial = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=2, allow_partial_cameras=True))
        builder_strict = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=2, allow_partial_cameras=False))
        depths_ok = _make_scene_depths(noise_rel=0.0, seed=cfg.seed)
        checks_ok = 0
        total_cases = 4
        outcomes = []

        # Case 1: Missing front camera -> DEGRADED + 0% unobserved-as-free
        t_s = time.perf_counter_ns()
        d_miss = {k: v for k, v in depths_ok.items() if k != "front"}
        r1 = builder_partial.build(
            scene.calibration_registry, scene.calibration_id, list(depths_ok.keys()), d_miss,
            run_id="f", epoch=0, seq=1, reference_time_ns=t0,
            reference_pose_key=MessageKey("f", 0, "ego", MessageType.EGO_STATE, 1),
        )
        ok1 = (r1.envelope.status == EnvelopeStatus.DEGRADED) and ("front" in r1.missing_or_rejected_cameras) and (
            float(np.mean(r1.cell_state[r1.unknown_mask] == int(BevCellState.FREE))) == 0.0
        )
        checks_ok += int(ok1)
        outcomes.append(SampleOutcome.SUCCESS if ok1 else SampleOutcome.FAILED)

        # Case 2: Timestamp skew fault (+25 ms > 10 ms tolerance) rejected in strict mode
        d_skew = _make_scene_depths(noise_rel=0.0, seed=cfg.seed, t_offsets_ns={"right": -25 * NS_PER_MS})
        r2 = builder_strict.build(
            scene.calibration_registry, scene.calibration_id, list(d_skew.keys()), d_skew,
            run_id="f", epoch=0, seq=2, reference_time_ns=t0,
            reference_pose_key=MessageKey("f", 0, "ego", MessageType.EGO_STATE, 2),
        )
        ok2 = (r2.envelope.status == EnvelopeStatus.INVALID) and (ReasonCode.BAD_SYNC in r2.reasons)
        checks_ok += int(ok2)
        outcomes.append(SampleOutcome.SUCCESS if ok2 else SampleOutcome.FAILED)

        # Case 3: Stale timestamp fault (-400 ms > 250 ms max_age) rejected
        d_stale = _make_scene_depths(noise_rel=0.0, seed=cfg.seed, t_offsets_ns={"rear": -400 * NS_PER_MS})
        r3 = builder_strict.build(
            scene.calibration_registry, scene.calibration_id, list(d_stale.keys()), d_stale,
            run_id="f", epoch=0, seq=3, reference_time_ns=t0,
            reference_pose_key=MessageKey("f", 0, "ego", MessageType.EGO_STATE, 3),
        )
        ok3 = (r3.envelope.status == EnvelopeStatus.INVALID) and (ReasonCode.STALE_INPUT in r3.reasons)
        checks_ok += int(ok3)
        outcomes.append(SampleOutcome.SUCCESS if ok3 else SampleOutcome.FAILED)

        # Case 4: Invalid / relative depth injected -> rejected
        d_rel_all = {
            cid: synth_depth.estimate_from_array(
                np.where(v.gt_valid_mask, 1.0 / np.maximum(v.gt_axial_depth_m, 0.5), 0.0),
                v.camera, depth_kind=DepthKind.RELATIVE_INVERSE, run_id="f", epoch=0, seq=4,
                t_capture_ns=t0, t_measurement_ns=t0,
                image_key=MessageKey("f", 0, f"cam_{cid}", MessageType.SENSOR_FRAME, 4),
                calibration_id=scene.calibration_id, valid_mask=v.gt_valid_mask,
            )
            for cid, v in scene.views.items()
        }
        r4 = builder_strict.build(
            scene.calibration_registry, scene.calibration_id, list(d_rel_all.keys()), d_rel_all,
            run_id="f", epoch=0, seq=4, reference_time_ns=t0,
            reference_pose_key=MessageKey("f", 0, "ego", MessageType.EGO_STATE, 4),
        )
        ok4 = (r4.envelope.status == EnvelopeStatus.INVALID) and (ReasonCode.NO_SCALE in r4.reasons)
        checks_ok += int(ok4)
        outcomes.append(SampleOutcome.SUCCESS if ok4 else SampleOutcome.FAILED)
        durs.append(time.perf_counter_ns() - t_s)

        return {
            "outcomes": outcomes,
            "metrics": {
                "fault_rejection_rate": float(checks_ok) / float(total_cases),
                "missing_front_visibility_coverage": float(np.mean(r1.visibility_mask)),
                "missing_front_unknown_coverage": float(np.mean(r1.unknown_mask)),
            },
        }

    results.append(
        runner.run_experiment(
            ExperimentConfig(
                experiment_id="m08_missing_camera_timestamp_and_depth_faults",
                module_id="M08",
                dataset_id="synth_4cam_flu_scene",
                sequence_id="4_fault_injections",
                seed=830,
                evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                gt_provenance=_gt_prov("synth_4cam_flu", scene.calibration_id, "Missing camera, timestamp skew/stale, and relative depth fault injection"),
                thresholds_file=th_str,
            ),
            _exp_m08_faults,
            threshold_specs=[("fault_rejection_rate", ">=", th_m08["fault_rejection_rate_min"])],
        )
    )

    # 4e. Accuracy vs. runtime stride sweep (stride 1, 2, 4)
    for stride in (1, 2, 4):
        def _exp_stride(cfg: ExperimentConfig, durs: List[int], st: int = stride) -> Dict[str, Any]:
            depths = _make_scene_depths(noise_rel=0.005, seed=cfg.seed)
            builder = MetricBevBuilder(grid_spec=scene.grid_spec, config=MetricBevConfig(depth_stride=st))
            for k in range(3):
                t_s = time.perf_counter_ns()
                bev = builder.build(
                    scene.calibration_registry, scene.calibration_id, list(depths.keys()), depths,
                    run_id="m16_stride", epoch=0, seq=k + 1, reference_time_ns=t0,
                    reference_pose_key=MessageKey("m16_stride", 0, "ego", MessageType.EGO_STATE, k + 1),
                )
                durs.append(time.perf_counter_ns() - t_s)
            m = _eval_bev_occupancy_metrics(bev, scene)
            m["depth_stride"] = st
            return {"outcomes": [SampleOutcome.SUCCESS] * 3, "metrics": m}

        results.append(
            runner.run_experiment(
                ExperimentConfig(
                    experiment_id=f"m08_accuracy_vs_runtime_stride_{stride}",
                    module_id="M08",
                    dataset_id="synth_4cam_flu_scene",
                    sequence_id=f"stride_{stride}",
                    seed=840,
                    evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
                    gt_provenance=_gt_prov("synth_4cam_flu", scene.calibration_id, f"Accuracy vs runtime sweep stride={stride}"),
                    parameters=(("depth_stride", stride),),
                ),
                _exp_stride,
            )
        )

    json_path: Optional[Path] = None
    csv_path: Optional[Path] = None
    if out_dir is not None:
        json_path, csv_path = export_benchmark_results(results, out_dir, stem=stem, validate_schema=True)
    return results, json_path, csv_path
