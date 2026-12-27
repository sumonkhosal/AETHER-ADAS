"""M16-A Unit & Contract Tests: Benchmark Infrastructure, Replay, Trajectory Eval & Adapters."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import List

import numpy as np
import pytest

from aether_adas.research.benchmarks import (
    BenchmarkRunner,
    DatasetReplayStream,
    DatasetUnavailableError,
    EvidenceLevel,
    ExperimentConfig,
    ExperimentStatus,
    GroundTruthProvenance,
    PoseSample,
    ReplayObservation,
    SampleOutcome,
    align_trajectories_se3,
    align_trajectories_sim3,
    create_default_adapter_registry,
    evaluate_trajectory,
    export_benchmark_results,
    load_pre_registered_thresholds,
    match_observations_by_timestamp,
    umeyama_alignment,
)
from aether_adas.research.core import (
    NS_PER_MS,
    ReasonCode,
    se3_compose,
    se3_exp,
    se3_from_rt,
    so3_exp,
)

ACTIVE_ROOT = Path(__file__).resolve().parents[3]
THRESHOLDS_PATH = ACTIVE_ROOT / "configs" / "research" / "m16_phase2_thresholds.json"


def _make_gt_trajectory(n: int = 20) -> List[PoseSample]:
    t0 = 1_700_000_000_000_000_000  # > 2^53 to verify int64 precision
    poses: List[PoseSample] = []
    for k in range(n):
        s = float(k) * 0.5
        R = so3_exp(np.array([0.02 * np.sin(0.2 * k), -0.01 * np.cos(0.15 * k), 0.1 * k]))
        t = np.array([2.0 * s, 1.5 * np.sin(0.3 * s), 0.3 * np.cos(0.2 * s)], dtype=np.float64)
        poses.append(PoseSample(t_ns=t0 + k * 50 * NS_PER_MS, T_world_body=se3_from_rt(R, t), valid=True))
    return poses


def test_config_provenance_guards_and_pre_registered_thresholds() -> None:
    # Cannot pass non-independent ground truth (blocks comparing two heuristics as GT)
    with pytest.raises(ValueError, match="independent_of_sut"):
        GroundTruthProvenance(
            source_id="heuristic_compare",
            independent_of_sut=False,
            synthetic=True,
            generator_version="1.0",
            calibration_id="cal_1",
            description="invalid comparison",
        )

    gt_prov = GroundTruthProvenance(
        source_id="synth_world_v1",
        independent_of_sut=True,
        synthetic=True,
        generator_version="1.0",
        calibration_id="cal_1",
        description="Independent analytical synthetic world",
    )
    # Synthetic GT cannot claim E2 real-dataset benchmark
    with pytest.raises(ValueError, match="E2_real_dataset_benchmark"):
        ExperimentConfig(
            experiment_id="bad_e2",
            module_id="M16",
            dataset_id="synth",
            sequence_id="seq0",
            seed=42,
            evidence_level=EvidenceLevel.E2_REAL_DATASET_BENCHMARK,
            gt_provenance=gt_prov,
        )

    cfg1 = ExperimentConfig(
        experiment_id="exp_1",
        module_id="M16",
        dataset_id="synth",
        sequence_id="seq0",
        seed=42,
        evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
        gt_provenance=gt_prov,
        thresholds_file=str(THRESHOLDS_PATH),
        parameters=(("noise_px", 0.5),),
    )
    cfg2 = ExperimentConfig(
        experiment_id="exp_1",
        module_id="M16",
        dataset_id="synth",
        sequence_id="seq0",
        seed=42,
        evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
        gt_provenance=gt_prov,
        thresholds_file=str(THRESHOLDS_PATH),
        parameters=(("noise_px", 0.5),),
    )
    assert cfg1.config_hash() == cfg2.config_hash()
    assert len(cfg1.config_hash()) == 64

    th = load_pre_registered_thresholds(THRESHOLDS_PATH)
    assert th["frozen_before_execution"] is True
    assert "m07_calibration" in th and "m14_metric_depth" in th and "m08_surround_bev" in th


def test_umeyama_se3_sim3_and_scale_concealment_protection() -> None:
    th = load_pre_registered_thresholds(THRESHOLDS_PATH)["m16_trajectory"]
    gt = _make_gt_trajectory(25)

    # 1. Rigid SE(3) offset recovery
    T_offset = se3_exp(np.array([4.2, -3.1, 1.5, 0.35, -0.22, 0.78]))
    est_rigid = [
        PoseSample(t_ns=g.t_ns, T_world_body=se3_compose(T_offset, g.T_world_body), valid=True) for g in gt
    ]
    res_se3 = evaluate_trajectory(est_rigid, gt, max_diff_ns=1_000_000, rpe_delta_steps=1, allow_sim3=False)
    assert res_se3.tracking_availability == 1.0
    assert res_se3.failure_rate == 0.0
    assert res_se3.se3_ate_trans_rmse_m is not None
    assert res_se3.se3_ate_trans_rmse_m <= th["se3_alignment_identity_max_err_m"]
    assert res_se3.se3_ate_rot_rmse_deg is not None
    assert res_se3.se3_ate_rot_rmse_deg <= th["se3_alignment_rot_max_err_deg"]
    assert res_se3.rpe_trans_rmse_m is not None and res_se3.rpe_trans_rmse_m <= 1e-9
    assert res_se3.sim3_permitted is False and res_se3.sim3_scale is None
    # Unaligned metric error MUST still reflect the real rigid offset
    assert res_se3.unaligned_ate_trans_rmse_m is not None and res_se3.unaligned_ate_trans_rmse_m > 1.0

    # 2. Sim(3) disabled by default -> raises ValueError
    with pytest.raises(ValueError, match="disabled by default"):
        align_trajectories_sim3([e.T_world_body for e in est_rigid], [g.T_world_body for g in gt])

    # 3. Scaled trajectory (0.5x metric error) — Sim(3) recovers exact 2.0 scale while unaligned & SE(3) expose scale error!
    scale_true = 0.5
    est_scaled = []
    for g in gt:
        R_s = T_offset[:3, :3] @ g.T_world_body[:3, :3]
        t_s = scale_true * (T_offset[:3, :3] @ g.T_world_body[:3, 3]) + T_offset[:3, 3]
        est_scaled.append(PoseSample(t_ns=g.t_ns, T_world_body=se3_from_rt(R_s, t_s), valid=True))

    res_sim3 = evaluate_trajectory(est_scaled, gt, max_diff_ns=1_000_000, allow_sim3=True)
    assert res_sim3.sim3_permitted is True
    assert res_sim3.sim3_scale is not None
    assert abs(res_sim3.sim3_scale - 2.0) <= th["sim3_scale_recovery_max_abs_err"]
    assert res_sim3.sim3_ate_trans_rmse_m is not None and res_sim3.sim3_ate_trans_rmse_m <= 1e-9
    # Crucial: unaligned & SE(3) ATE MUST remain large so Sim(3) cannot hide metric scale error!
    assert res_sim3.unaligned_ate_trans_rmse_m >= th["unaligned_metric_scale_detection_min_err_m"]
    assert res_sim3.se3_ate_trans_rmse_m is not None
    assert res_sim3.se3_ate_trans_rmse_m >= th["unaligned_metric_scale_detection_min_err_m"]

    # 4. Reflection invariance: det(R) must remain +1 even when mapping reflected points
    rng = np.random.default_rng(7)
    pts = rng.normal(size=(15, 3))
    pts_refl = pts @ np.diag([1.0, 1.0, -1.0])
    um = umeyama_alignment(pts, pts_refl, estimate_scale=False)
    assert abs(np.linalg.det(um.R) - 1.0) < 1e-12


def test_failed_frames_never_silently_dropped_and_replay_timestamp_matching() -> None:
    gt = _make_gt_trajectory(10)
    # Mark frames 3 and 7 as failed, shift frame 5 beyond sync tolerance
    est = []
    for idx, g in enumerate(gt):
        if idx in (3, 7):
            est.append(PoseSample(t_ns=g.t_ns, T_world_body=None, valid=False, reason_code=ReasonCode.NO_EVIDENCE))
        elif idx == 5:
            est.append(PoseSample(t_ns=g.t_ns + 25 * NS_PER_MS, T_world_body=g.T_world_body, valid=True))
        else:
            est.append(PoseSample(t_ns=g.t_ns + 500_000, T_world_body=g.T_world_body, valid=True))

    res = evaluate_trajectory(est, gt, max_diff_ns=5 * NS_PER_MS, rpe_delta_steps=1)
    assert res.total_gt_frames == 10
    assert res.failed_est_frames == 2
    assert res.matched_valid_pairs == 7  # 10 - 2 failed - 1 out-of-tolerance
    assert res.unmatched_gt_frames == 3
    assert abs(res.tracking_availability - 0.7) < 1e-12
    assert abs(res.failure_rate - 0.3) < 1e-12
    # RPE pairs with stride 1 across indices 0..9 when 3,5,7 missing: valid pairs (0,1),(1,2),(8,9) -> 3 of 9
    assert res.rpe_total_pairs == 9
    assert res.rpe_valid_pairs == 3

    # Exact int64 ns replay matching & DatasetReplayStream (causal: ref source arrives at/after companion)
    t0 = 1_750_000_000_000_000_123
    obs = [
        ReplayObservation("d", "s", "cam_right", 0, 1, t0 + 2_000_000, t0 + 3_000_000, {"v": 1}),
        ReplayObservation("d", "s", "cam_front", 0, 1, t0, t0 + 1_000_000, {"v": 2}),
        ReplayObservation("d", "s", "cam_front", 0, 2, t0 + 50_000_000, t0 + 51_000_000, {"v": 3}, valid=False, reason_code=ReasonCode.INVALID_EVIDENCE),
    ]
    stream = DatasetReplayStream(obs)
    rep = stream.replay_synchronized_bundles(
        ["cam_front", "cam_right"], tolerance_ns=10 * NS_PER_MS, reference_source="cam_right"
    )
    assert rep["ingested_count"] == 3
    assert rep["valid_bundle_count"] == 1
    assert rep["rejected_counts"].get(ReasonCode.INVALID_EVIDENCE.value) == 1

    mrep = match_observations_by_timestamp([(t0 + 1, "a")], [(t0, "b")], tolerance_ns=1)
    assert len(mrep.matched) == 1 and mrep.max_observed_diff_ns == 1


def test_benchmark_runner_export_reproducibility_and_dataset_adapters(tmp_path: Path) -> None:
    gt_prov = GroundTruthProvenance(
        source_id="synth_unit",
        independent_of_sut=True,
        synthetic=True,
        generator_version="1.0",
        calibration_id="cal_synth",
        description="Synthetic benchmark unit test",
    )
    cfg_ok = ExperimentConfig(
        experiment_id="m16_pass_case",
        module_id="M16",
        dataset_id="synth_traj",
        sequence_id="seq01",
        seed=101,
        evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
        gt_provenance=gt_prov,
    )
    cfg_err = ExperimentConfig(
        experiment_id="m16_error_case",
        module_id="M16",
        dataset_id="synth_traj",
        sequence_id="seq02",
        seed=102,
        evidence_level=EvidenceLevel.E1_SYNTHETIC_VERIFICATION,
        gt_provenance=gt_prov,
    )

    runner = BenchmarkRunner()

    def _run_ok(cfg: ExperimentConfig, durs: List[int]):
        rng = np.random.default_rng(cfg.seed)
        err = float(np.mean(np.abs(rng.normal(0.0, 0.01, size=100))))
        durs.extend([100_000, 120_000, 110_000])
        return {
            "outcomes": [SampleOutcome.SUCCESS, SampleOutcome.SUCCESS, SampleOutcome.INVALID_OUTPUT],
            "metrics": {"abs_err": err},
        }

    def _run_boom(_cfg: ExperimentConfig, _durs: List[int]):
        raise RuntimeError("injected_solver_failure")

    r1 = runner.run_experiment(cfg_ok, _run_ok, threshold_specs=[("abs_err", "<=", 0.05)])
    r2 = runner.run_experiment(cfg_ok, _run_ok, threshold_specs=[("abs_err", "<=", 0.05)])
    r_err = runner.run_experiment(cfg_err, _run_boom)

    assert r1.status == ExperimentStatus.PASSED
    assert r1.scientifically_validated_real_world is False
    assert r1.metrics["abs_err"] == r2.metrics["abs_err"]  # exact determinism
    assert r1.sample_accounting.invalid_count == 1
    assert abs(r1.sample_accounting.valid_sample_coverage - (2.0 / 3.0)) < 1e-12
    assert r_err.status == ExperimentStatus.ERROR
    assert any("injected_solver_failure" in msg for msg in r_err.failure_reasons)

    # Export retains BOTH passed and error results in JSON and CSV
    json_path, csv_path = export_benchmark_results([r1, r_err], tmp_path, stem="m16_unit")
    loaded = json.loads(json_path.read_text(encoding="utf-8"))
    assert loaded["total_experiments"] == 2
    assert loaded["passed_experiments"] == 1
    assert loaded["error_experiments"] == 1
    with csv_path.open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 2
    assert {row["status"] for row in rows} == {"PASSED", "ERROR"}

    # Future external dataset adapters fail closed locally without network downloads
    adapters = create_default_adapter_registry(tmp_path / "empty_datasets")
    assert set(adapters.keys()) == {"kitti_odometry", "euroc_mav", "nuscenes", "carla_sim_replay"}
    for name, adapter in adapters.items():
        assert adapter.spec.allow_download is False
        assert adapter.is_locally_available() is False
        with pytest.raises(DatasetUnavailableError) as exc_info:
            adapter.load_sequence("00")
        assert exc_info.value.reason == ReasonCode.NO_SENSOR

    assert "torch" not in sys.modules
