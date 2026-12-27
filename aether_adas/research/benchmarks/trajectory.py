"""
AETHER ADAS 2.0 — M16 Authoritative Trajectory Alignment & Evaluation Mathematics.

Single canonical replacement for duplicated M01 / M02 / M03 trajectory evaluators.

Normative rules enforced:
1. Exact Umeyama SVD alignment with proper rotation determinant enforcement (det(R) = +1).
2. Rigid SE(3) alignment fixes scale s == 1.0.
3. Sim(3) alignment is FORBIDDEN unless `allow_sim3=True` is explicitly requested by caller;
   even then, raw unaligned metric ATE, SE(3)-aligned ATE, estimated scale `s`, and scale
   bias `|s - 1|` are ALWAYS reported alongside Sim(3) errors so Sim(3) can NEVER conceal
   metric scale errors.
4. Failed or invalid frames are NEVER silently dropped: tracking availability, valid sample
   coverage, failed/invalid counts, and unmatched GT counts are always reported alongside ATE/RPE.
5. Uses F00 SE(3)/SO(3) algebra and exact signed int64 nanosecond timestamps exclusively.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from ..core.geometry import se3_compose, se3_from_rt, se3_inv, so3_log, validate_rotation, validate_se3
from ..core.time_sync import validate_timestamp_ns
from ..core.types import ReasonCode, readonly_array, validate_non_bool_int
from .replay import match_observations_by_timestamp


@dataclass(frozen=True)
class PoseSample:
    """Single timestamped SE(3) pose observation (T_world_body) with explicit validity."""

    t_ns: int
    T_world_body: Optional[np.ndarray]
    valid: bool = True
    reason_code: ReasonCode = ReasonCode.NONE

    def __post_init__(self) -> None:
        validate_timestamp_ns(self.t_ns, "t_ns")
        if type(self.valid) is not bool:
            raise TypeError("valid must be exact bool")
        if not isinstance(self.reason_code, ReasonCode):
            raise TypeError("reason_code must be ReasonCode")
        if self.valid:
            if self.T_world_body is None:
                raise ValueError("Valid PoseSample requires non-null T_world_body")
            T = validate_se3(self.T_world_body, name="T_world_body")
            object.__setattr__(self, "T_world_body", T)
        elif self.T_world_body is not None:
            arr = readonly_array(self.T_world_body, dtype=np.float64, finite=False, name="T_world_body")
            object.__setattr__(self, "T_world_body", arr)


@dataclass(frozen=True)
class UmeyamaAlignmentResult:
    scale: float
    R: np.ndarray
    t: np.ndarray
    estimate_scale: bool

    def apply_points(self, pts: np.ndarray) -> np.ndarray:
        p = readonly_array(pts, dtype=np.float64, shape=(None, 3), finite=True, name="pts")
        out = (self.scale * (p @ self.R.T)) + self.t[None, :]
        out.flags.writeable = False
        return out

    def apply_pose(self, T: np.ndarray) -> np.ndarray:
        Tm = validate_se3(T, name="T")
        R_out = self.R @ Tm[:3, :3]
        t_out = self.scale * (self.R @ Tm[:3, 3]) + self.t
        return se3_from_rt(R_out, t_out)


def umeyama_alignment(
    src_xyz: np.ndarray,
    dst_xyz: np.ndarray,
    *,
    estimate_scale: bool = False,
) -> UmeyamaAlignmentResult:
    """
    Exact Umeyama (1991) least-squares alignment minimizing sum_i ||dst_i - (s R src_i + t)||^2.

    Enforces proper rotation det(R) == +1 (no reflections).
    Requires at least 3 non-degenerate points when estimating rotation/scale.
    """
    src = readonly_array(src_xyz, dtype=np.float64, shape=(None, 3), finite=True, name="src_xyz")
    dst = readonly_array(dst_xyz, dtype=np.float64, shape=(src.shape[0], 3), finite=True, name="dst_xyz")
    n = src.shape[0]
    if n < 3:
        raise ValueError(f"Umeyama alignment requires at least 3 matched poses, got {n}")

    mu_src = np.mean(src, axis=0)
    mu_dst = np.mean(dst, axis=0)
    src_c = src - mu_src[None, :]
    dst_c = dst - mu_dst[None, :]

    var_src = float(np.sum(src_c * src_c) / n)
    if estimate_scale and var_src <= 1e-18:
        raise ValueError("Degenerate zero-variance source trajectory cannot estimate Sim(3) scale")

    cov = (dst_c.T @ src_c) / n
    U, D, Vt = np.linalg.svd(cov)
    # Rank 1 (straight-line) point geometry leaves rotation about the line unobservable.
    if D[0] <= 1e-18 or D[1] <= D[0] * 1e-8:
        raise ValueError("Degenerate trajectory: rigid alignment rotation is unobservable")
    S = np.eye(3, dtype=np.float64)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0.0:
        S[2, 2] = -1.0

    R = U @ S @ Vt
    R = validate_rotation(R, name="umeyama_R")

    if estimate_scale:
        scale = float(np.trace(np.diag(D) @ S) / var_src)
        if not math.isfinite(scale) or scale <= 0.0:
            raise ValueError(f"Degenerate non-positive Sim(3) scale estimated: {scale}")
    else:
        scale = 1.0

    t = mu_dst - scale * (R @ mu_src)
    t = readonly_array(t, dtype=np.float64, shape=(3,), finite=True, name="umeyama_t")
    return UmeyamaAlignmentResult(scale=scale, R=R, t=t, estimate_scale=estimate_scale)


def align_trajectories_se3(
    est_poses: Sequence[np.ndarray],
    gt_poses: Sequence[np.ndarray],
) -> Tuple[UmeyamaAlignmentResult, Tuple[np.ndarray, ...]]:
    """Rigid SE(3) Umeyama trajectory alignment (scale fixed to 1.0)."""
    if len(est_poses) != len(gt_poses):
        raise ValueError("est_poses and gt_poses must have equal length")
    src_xyz = np.array([validate_se3(T)[:3, 3] for T in est_poses], dtype=np.float64)
    dst_xyz = np.array([validate_se3(T)[:3, 3] for T in gt_poses], dtype=np.float64)
    res = umeyama_alignment(src_xyz, dst_xyz, estimate_scale=False)
    aligned = tuple(res.apply_pose(T) for T in est_poses)
    return res, aligned


def align_trajectories_sim3(
    est_poses: Sequence[np.ndarray],
    gt_poses: Sequence[np.ndarray],
    *,
    allow_sim3: bool = False,
) -> Tuple[UmeyamaAlignmentResult, Tuple[np.ndarray, ...]]:
    """
    Sim(3) Umeyama alignment — permitted ONLY when caller explicitly passes allow_sim3=True.
    Never silently used to conceal metric scale errors.
    """
    if not allow_sim3:
        raise ValueError(
            "Sim(3) alignment is disabled by default to prevent concealing metric scale errors; "
            "pass allow_sim3=True explicitly only for unscaled monocular evaluation"
        )
    if len(est_poses) != len(gt_poses):
        raise ValueError("est_poses and gt_poses must have equal length")
    src_xyz = np.array([validate_se3(T)[:3, 3] for T in est_poses], dtype=np.float64)
    dst_xyz = np.array([validate_se3(T)[:3, 3] for T in gt_poses], dtype=np.float64)
    res = umeyama_alignment(src_xyz, dst_xyz, estimate_scale=True)
    aligned = tuple(res.apply_pose(T) for T in est_poses)
    return res, aligned


def _pose_errors(est_poses: Sequence[np.ndarray], gt_poses: Sequence[np.ndarray]) -> Tuple[np.ndarray, np.ndarray]:
    """Compute per-pose translation error (m) and geodesic SO(3) rotation error (rad)."""
    n = len(est_poses)
    t_errs = np.empty(n, dtype=np.float64)
    r_errs = np.empty(n, dtype=np.float64)
    for idx, (Te, Tg) in enumerate(zip(est_poses, gt_poses)):
        t_errs[idx] = float(np.linalg.norm(Te[:3, 3] - Tg[:3, 3]))
        R_err = Tg[:3, :3].T @ Te[:3, :3]
        r_errs[idx] = float(np.linalg.norm(so3_log(R_err)))
    return t_errs, r_errs


def _error_stats(values: np.ndarray) -> Dict[str, float]:
    if values.size == 0:
        return {"rmse": math.nan, "mean": math.nan, "median": math.nan, "std": math.nan, "max": math.nan}
    return {
        "rmse": float(np.sqrt(np.mean(values * values))),
        "mean": float(np.mean(values)),
        "median": float(np.median(values)),
        "std": float(np.std(values)),
        "max": float(np.max(values)),
    }


@dataclass(frozen=True)
class TrajectoryEvaluationResult:
    """Comprehensive, failure-aware trajectory evaluation report."""

    total_gt_frames: int
    total_est_frames: int
    valid_est_frames: int
    failed_est_frames: int
    matched_valid_pairs: int
    unmatched_gt_frames: int
    tracking_availability: float
    valid_sample_coverage: float
    failure_rate: float
    max_timestamp_diff_ns: int
    # Unaligned metric errors (always reported!)
    unaligned_ate_trans_rmse_m: Optional[float]
    unaligned_ate_trans_mean_m: Optional[float]
    unaligned_ate_trans_max_m: Optional[float]
    unaligned_ate_rot_rmse_rad: Optional[float]
    unaligned_ate_rot_rmse_deg: Optional[float]
    # SE(3) rigid-aligned errors (scale fixed == 1.0)
    se3_ate_trans_rmse_m: Optional[float]
    se3_ate_trans_mean_m: Optional[float]
    se3_ate_trans_median_m: Optional[float]
    se3_ate_trans_max_m: Optional[float]
    se3_ate_rot_rmse_rad: Optional[float]
    se3_ate_rot_rmse_deg: Optional[float]
    # RPE over consecutive matched pairs separated by rpe_delta_steps
    rpe_delta_steps: int
    rpe_valid_pairs: int
    rpe_total_pairs: int
    rpe_trans_rmse_m: Optional[float]
    rpe_trans_mean_m: Optional[float]
    rpe_rot_rmse_rad: Optional[float]
    rpe_rot_rmse_deg: Optional[float]
    # Optional Sim(3) diagnostics (populated ONLY when allow_sim3=True)
    sim3_permitted: bool
    sim3_scale: Optional[float]
    sim3_scale_abs_error: Optional[float]
    sim3_ate_trans_rmse_m: Optional[float]
    sim3_ate_rot_rmse_deg: Optional[float]
    warnings: Tuple[str, ...]

    def to_flat_metrics(self) -> Dict[str, Any]:
        return {
            "total_gt_frames": self.total_gt_frames,
            "total_est_frames": self.total_est_frames,
            "valid_est_frames": self.valid_est_frames,
            "failed_est_frames": self.failed_est_frames,
            "matched_valid_pairs": self.matched_valid_pairs,
            "unmatched_gt_frames": self.unmatched_gt_frames,
            "tracking_availability": self.tracking_availability,
            "valid_sample_coverage": self.valid_sample_coverage,
            "failure_rate": self.failure_rate,
            "max_timestamp_diff_ns": self.max_timestamp_diff_ns,
            "unaligned_ate_trans_rmse_m": self.unaligned_ate_trans_rmse_m,
            "unaligned_ate_trans_mean_m": self.unaligned_ate_trans_mean_m,
            "unaligned_ate_trans_max_m": self.unaligned_ate_trans_max_m,
            "unaligned_ate_rot_rmse_rad": self.unaligned_ate_rot_rmse_rad,
            "unaligned_ate_rot_rmse_deg": self.unaligned_ate_rot_rmse_deg,
            "se3_ate_trans_rmse_m": self.se3_ate_trans_rmse_m,
            "se3_ate_trans_mean_m": self.se3_ate_trans_mean_m,
            "se3_ate_trans_median_m": self.se3_ate_trans_median_m,
            "se3_ate_trans_max_m": self.se3_ate_trans_max_m,
            "se3_ate_rot_rmse_rad": self.se3_ate_rot_rmse_rad,
            "se3_ate_rot_rmse_deg": self.se3_ate_rot_rmse_deg,
            "rpe_delta_steps": self.rpe_delta_steps,
            "rpe_valid_pairs": self.rpe_valid_pairs,
            "rpe_total_pairs": self.rpe_total_pairs,
            "rpe_trans_rmse_m": self.rpe_trans_rmse_m,
            "rpe_trans_mean_m": self.rpe_trans_mean_m,
            "rpe_rot_rmse_rad": self.rpe_rot_rmse_rad,
            "rpe_rot_rmse_deg": self.rpe_rot_rmse_deg,
            "sim3_permitted": self.sim3_permitted,
            "sim3_scale": self.sim3_scale,
            "sim3_scale_abs_error": self.sim3_scale_abs_error,
            "sim3_ate_trans_rmse_m": self.sim3_ate_trans_rmse_m,
            "sim3_ate_rot_rmse_deg": self.sim3_ate_rot_rmse_deg,
        }


def evaluate_trajectory(
    est_samples: Sequence[PoseSample],
    gt_samples: Sequence[PoseSample],
    *,
    max_diff_ns: int = 10_000_000,
    rpe_delta_steps: int = 1,
    allow_sim3: bool = False,
) -> TrajectoryEvaluationResult:
    """
    Evaluate estimated trajectory against independent ground truth without silently dropping
    failed frames and without permitting Sim(3) to conceal metric scale errors.
    """
    validate_timestamp_ns(max_diff_ns, "max_diff_ns", allow_negative=False)
    validate_non_bool_int(rpe_delta_steps, "rpe_delta_steps", min_value=1)

    total_gt = len(gt_samples)
    total_est = len(est_samples)
    if total_gt == 0:
        raise ValueError("gt_samples must be non-empty")
    if any(not g.valid or g.T_world_body is None for g in gt_samples):
        raise ValueError("All gt_samples must be valid ground-truth SE(3) poses")

    valid_est = [s for s in est_samples if s.valid and s.T_world_body is not None]
    failed_est = total_est - len(valid_est)

    match_report = match_observations_by_timestamp(
        [(s.t_ns, s) for s in valid_est],
        [(g.t_ns, g) for g in gt_samples],
        tolerance_ns=max_diff_ns,
    )
    matched_count = len(match_report.matched)
    unmatched_gt = len(match_report.unmatched_gt_indices)

    tracking_availability = float(matched_count) / float(total_gt)
    valid_sample_coverage = float(len(valid_est)) / float(max(1, total_est))
    failure_rate = 1.0 - tracking_availability

    warnings: List[str] = []
    if failed_est > 0:
        warnings.append(f"failed_est_frames_present:{failed_est}/{total_est}")
    if unmatched_gt > 0:
        warnings.append(f"unmatched_gt_frames:{unmatched_gt}/{total_gt}")

    est_matched = [p.est_item.T_world_body for p in match_report.matched]
    gt_matched = [p.gt_item.T_world_body for p in match_report.matched]

    # Unaligned metric errors
    if matched_count >= 1:
        un_t, un_r = _pose_errors(est_matched, gt_matched)
        un_t_s = _error_stats(un_t)
        un_r_s = _error_stats(un_r)
        un_t_rmse = un_t_s["rmse"]
        un_t_mean = un_t_s["mean"]
        un_t_max = un_t_s["max"]
        un_r_rmse_rad = un_r_s["rmse"]
        un_r_rmse_deg = math.degrees(un_r_rmse_rad)
    else:
        un_t_rmse = un_t_mean = un_t_max = un_r_rmse_rad = un_r_rmse_deg = None

    # SE(3) alignment (requires >= 3 matched poses)
    se3_t_rmse = se3_t_mean = se3_t_med = se3_t_max = se3_r_rmse_rad = se3_r_rmse_deg = None
    if matched_count >= 3:
        try:
            _, est_se3 = align_trajectories_se3(est_matched, gt_matched)
            se3_t, se3_r = _pose_errors(est_se3, gt_matched)
            se3_t_s = _error_stats(se3_t)
            se3_r_s = _error_stats(se3_r)
            se3_t_rmse = se3_t_s["rmse"]
            se3_t_mean = se3_t_s["mean"]
            se3_t_med = se3_t_s["median"]
            se3_t_max = se3_t_s["max"]
            se3_r_rmse_rad = se3_r_s["rmse"]
            se3_r_rmse_deg = math.degrees(se3_r_rmse_rad)
        except ValueError as exc:
            warnings.append(f"se3_alignment_degenerate:{exc}")
    else:
        warnings.append("insufficient_matched_poses_for_se3_alignment")

    # RPE evaluated strictly on ground-truth index stride delta (detects dropped intermediate frames!)
    gt_idx_to_pair = {p.gt_index: p for p in match_report.matched}
    rpe_total_pairs = max(0, total_gt - rpe_delta_steps)
    rpe_t_list: List[float] = []
    rpe_r_list: List[float] = []
    for k in range(rpe_total_pairs):
        p0 = gt_idx_to_pair.get(k)
        p1 = gt_idx_to_pair.get(k + rpe_delta_steps)
        if p0 is None or p1 is None:
            continue
        rel_gt = se3_compose(se3_inv(p0.gt_item.T_world_body), p1.gt_item.T_world_body)
        rel_est = se3_compose(se3_inv(p0.est_item.T_world_body), p1.est_item.T_world_body)
        E = se3_compose(se3_inv(rel_gt), rel_est)
        rpe_t_list.append(float(np.linalg.norm(E[:3, 3])))
        rpe_r_list.append(float(np.linalg.norm(so3_log(E[:3, :3]))))

    if rpe_t_list:
        rpe_t_arr = np.array(rpe_t_list, dtype=np.float64)
        rpe_r_arr = np.array(rpe_r_list, dtype=np.float64)
        rpe_t_rmse = float(np.sqrt(np.mean(rpe_t_arr * rpe_t_arr)))
        rpe_t_mean = float(np.mean(rpe_t_arr))
        rpe_r_rmse_rad = float(np.sqrt(np.mean(rpe_r_arr * rpe_r_arr)))
        rpe_r_rmse_deg = math.degrees(rpe_r_rmse_rad)
    else:
        rpe_t_rmse = rpe_t_mean = rpe_r_rmse_rad = rpe_r_rmse_deg = None

    # Optional Sim(3) alignment (only when explicitly permitted!)
    sim3_scale: Optional[float] = None
    sim3_scale_err: Optional[float] = None
    sim3_t_rmse: Optional[float] = None
    sim3_r_rmse_deg: Optional[float] = None
    if allow_sim3:
        warnings.append("sim3_alignment_enabled_compare_with_unaligned_and_se3_for_metric_scale")
        if matched_count >= 3:
            try:
                sim_res, est_sim3 = align_trajectories_sim3(est_matched, gt_matched, allow_sim3=True)
                sim_t, sim_r = _pose_errors(est_sim3, gt_matched)
                sim3_scale = sim_res.scale
                sim3_scale_err = abs(sim_res.scale - 1.0)
                sim3_t_rmse = float(np.sqrt(np.mean(sim_t * sim_t)))
                sim3_r_rmse_deg = math.degrees(float(np.sqrt(np.mean(sim_r * sim_r))))
            except ValueError as exc:
                warnings.append(f"sim3_alignment_degenerate:{exc}")

    return TrajectoryEvaluationResult(
        total_gt_frames=total_gt,
        total_est_frames=total_est,
        valid_est_frames=len(valid_est),
        failed_est_frames=failed_est,
        matched_valid_pairs=matched_count,
        unmatched_gt_frames=unmatched_gt,
        tracking_availability=tracking_availability,
        valid_sample_coverage=valid_sample_coverage,
        failure_rate=failure_rate,
        max_timestamp_diff_ns=match_report.max_observed_diff_ns,
        unaligned_ate_trans_rmse_m=un_t_rmse,
        unaligned_ate_trans_mean_m=un_t_mean,
        unaligned_ate_trans_max_m=un_t_max,
        unaligned_ate_rot_rmse_rad=un_r_rmse_rad,
        unaligned_ate_rot_rmse_deg=un_r_rmse_deg,
        se3_ate_trans_rmse_m=se3_t_rmse,
        se3_ate_trans_mean_m=se3_t_mean,
        se3_ate_trans_median_m=se3_t_med,
        se3_ate_trans_max_m=se3_t_max,
        se3_ate_rot_rmse_rad=se3_r_rmse_rad,
        se3_ate_rot_rmse_deg=se3_r_rmse_deg,
        rpe_delta_steps=rpe_delta_steps,
        rpe_valid_pairs=len(rpe_t_list),
        rpe_total_pairs=rpe_total_pairs,
        rpe_trans_rmse_m=rpe_t_rmse,
        rpe_trans_mean_m=rpe_t_mean,
        rpe_rot_rmse_rad=rpe_r_rmse_rad,
        rpe_rot_rmse_deg=rpe_r_rmse_deg,
        sim3_permitted=allow_sim3,
        sim3_scale=sim3_scale,
        sim3_scale_abs_error=sim3_scale_err,
        sim3_ate_trans_rmse_m=sim3_t_rmse,
        sim3_ate_rot_rmse_deg=sim3_r_rmse_deg,
        warnings=tuple(warnings),
    )
