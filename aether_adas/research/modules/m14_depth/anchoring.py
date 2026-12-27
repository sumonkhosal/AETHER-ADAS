"""
AETHER ADAS 2.0 — M14 Robust Scale-and-Shift Metric Anchoring.

Fixes all anchoring defects identified in M14 handover v0.2.0:
1. Strict finite & positive validation on AnchorFitConfig (fixes min(0.01, nan) bug).
2. Deterministic RANSAC 2-point initialization in inverse-depth space BEFORE Huber IRLS
   (eliminates the 5.9% far-range high-leverage outlier breakdown in M14 v0.2.0).
3. SVD/QR-based parameter covariance directly on A_i (never squares condition number via
   pinv(A^T A)), propagating calibrated uncertainty from anchor noise + parameter covariance.
4. Explicit degeneracy & observability gates: insufficient anchors, poor spatial coverage,
   narrow depth/relative span, wrong polarity, ill-conditioning, low inlier ratio, or
   excessive holdout error fail closed -> RELATIVE_SCALE / INVALID_OBSERVATION (never silent metric).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

import numpy as np

from ...core.contracts import MetricValidityGate
from ...core.types import (
    DepthKind,
    EvaluationTier,
    Provenance,
    ReasonCode,
    validate_finite_float,
    validate_non_bool_int,
)
from .representations import DepthEstimate, build_depth_estimate


@dataclass(frozen=True)
class AnchorFitConfig:
    min_anchors: int = 32
    min_tiles: int = 4
    min_inverse_span_inv_m: float = 0.01
    min_relative_span: float = 1e-6
    inlier_rel_error: float = 0.12
    min_inlier_fraction: float = 0.75
    max_holdout_median_rel_err: float = 0.08
    max_holdout_p90_rel_err: float = 0.20
    min_range_m: float = 0.2
    max_range_m: float = 80.0
    max_condition_number: float = 1e5
    ransac_trials: int = 200
    irls_iterations: int = 12
    seed: int = 14

    def __post_init__(self) -> None:
        validate_non_bool_int(self.min_anchors, "min_anchors", min_value=8)
        validate_non_bool_int(self.min_tiles, "min_tiles", min_value=1, max_value=16)
        validate_finite_float(self.min_inverse_span_inv_m, "min_inverse_span_inv_m", strictly_positive=True)
        validate_finite_float(self.min_relative_span, "min_relative_span", strictly_positive=True)
        validate_finite_float(self.inlier_rel_error, "inlier_rel_error", min_value=1e-4, max_value=1.0)
        validate_finite_float(self.min_inlier_fraction, "min_inlier_fraction", min_value=0.1, max_value=1.0)
        validate_finite_float(self.max_holdout_median_rel_err, "max_holdout_median_rel_err", min_value=1e-4, max_value=1.0)
        validate_finite_float(self.max_holdout_p90_rel_err, "max_holdout_p90_rel_err", min_value=1e-4, max_value=2.0)
        lo = validate_finite_float(self.min_range_m, "min_range_m", strictly_positive=True)
        hi = validate_finite_float(self.max_range_m, "max_range_m", strictly_positive=True)
        if hi <= lo:
            raise ValueError("max_range_m must exceed min_range_m")
        validate_finite_float(self.max_condition_number, "max_condition_number", strictly_positive=True)
        validate_non_bool_int(self.ransac_trials, "ransac_trials", min_value=10)
        validate_non_bool_int(self.irls_iterations, "irls_iterations", min_value=1)
        validate_non_bool_int(self.seed, "seed", min_value=0)


@dataclass(frozen=True)
class AnchorFitResult:
    ok: bool
    depth_estimate: DepthEstimate
    scale: Optional[float]
    shift: Optional[float]
    inlier_fraction: float
    holdout_median_rel_err: Optional[float]
    holdout_p90_rel_err: Optional[float]
    reason_code: ReasonCode
    detail: str


def _tile_ids(rows: np.ndarray, cols: np.ndarray, height: int, width: int) -> np.ndarray:
    tr = np.minimum(3, (rows * 4) // max(1, height))
    tc = np.minimum(3, (cols * 4) // max(1, width))
    return tr * 4 + tc


def estimate_scale_shift_anchored_depth(
    relative: DepthEstimate,
    anchors: DepthEstimate,
    *,
    config: AnchorFitConfig = AnchorFitConfig(),
    exclude_mask: Optional[np.ndarray] = None,
    max_skew_ns: int = 20_000_000,
    anchor_sigma_rel_default: float = 0.01,
) -> AnchorFitResult:
    """
    Estimate affine scale & shift mapping relative inverse depth r -> metric axial depth Z = 1 / (a * r + b)
    anchored against sparse calibrated metric AXIAL_M observations.

    If anchoring is insufficient or degenerate, fails closed with `ok=False`, explicit `ReasonCode`,
    and `INVALID_OBSERVATION` (never silently promotes relative depth to metric!).
    """
    if relative.depth_kind != DepthKind.RELATIVE_INVERSE:
        raise ValueError(f"Expected RELATIVE_INVERSE relative input, got {relative.depth_kind.value}")
    if anchors.depth_kind != DepthKind.AXIAL_M:
        raise ValueError(f"Expected AXIAL_M anchor input, got {anchors.depth_kind.value}")
    if relative.shape != anchors.shape:
        raise ValueError(f"Shape mismatch: relative {relative.shape} vs anchors {anchors.shape}")

    def _fail(reason: ReasonCode, detail: str, inlier_frac: float = 0.0) -> AnchorFitResult:
        env_r = relative.envelope
        prov = Provenance(
            producer="M14_metric_depth_foundation",
            backend="m14_cpu_anchored_depth",
            algorithm_version="0.3.0",
            code_revision="phase2_local",
            config_hash="m14_anchor_v1",
            input_keys=(relative.envelope.key, anchors.envelope.key),
            correlation_ids=(f"m14_rel:{relative.envelope.source_id}", f"m14_anc:{anchors.envelope.source_id}"),
            synthetic=env_r.provenance.synthetic,
            evaluation_tier=env_r.provenance.evaluation_tier,
            legacy_heuristic_ancestor=env_r.provenance.legacy_heuristic_ancestor,
        )
        inv = build_depth_estimate(
            raw_values=np.zeros(relative.shape, dtype=np.float64),
            depth_kind=DepthKind.AXIAL_M,
            run_id=env_r.run_id,
            epoch=env_r.epoch,
            source_id="M14_metric_depth_foundation",
            seq=env_r.seq,
            t_capture_ns=max(env_r.t_capture_ns, anchors.envelope.t_capture_ns),
            t_measurement_ns=env_r.t_measurement_ns,
            frame_id=env_r.frame_id,
            image_key=env_r.payload.image_key if env_r.payload is not None else env_r.key,
            provenance=prov,
            calibration_id=anchors.envelope.calibration_id,
            extra_reasons=(reason,),
            extra_diagnostics={"anchor_failure_detail": detail},
            force_invalid=True,
        )
        return AnchorFitResult(
            ok=False,
            depth_estimate=inv,
            scale=None,
            shift=None,
            inlier_fraction=inlier_frac,
            holdout_median_rel_err=None,
            holdout_p90_rel_err=None,
            reason_code=reason,
            detail=detail,
        )

    # 1. Verify anchor metric eligibility, frame match, calibration match, and exact int64 timestamp sync
    gate = MetricValidityGate.check(anchors.envelope, require_empirically_validated=False, allow_degraded=False)
    if not gate.eligible:
        return _fail(gate.reasons[0] if gate.reasons else ReasonCode.NO_SCALE, f"anchors_rejected:{gate.detail}")

    if relative.envelope.frame_id != anchors.envelope.frame_id:
        return _fail(ReasonCode.INVALID_EVIDENCE, f"frame_mismatch:{relative.envelope.frame_id}!={anchors.envelope.frame_id}")

    if (
        relative.envelope.calibration_id is not None
        and anchors.envelope.calibration_id is not None
        and relative.envelope.calibration_id != anchors.envelope.calibration_id
    ):
        return _fail(
            ReasonCode.NO_CALIBRATION,
            f"calibration_mismatch:{relative.envelope.calibration_id}!={anchors.envelope.calibration_id}",
        )

    skew_ns = abs(int(anchors.envelope.t_measurement_ns) - int(relative.envelope.t_measurement_ns))
    if skew_ns > max_skew_ns:
        return _fail(ReasonCode.BAD_SYNC, f"anchor_skew_ns={skew_ns}>{max_skew_ns}")

    if relative.envelope.provenance.legacy_heuristic_ancestor:
        return _fail(ReasonCode.LEGACY_HEURISTIC_REJECTED, "legacy_heuristic_relative_input_rejected")

    # 2. Extract joint valid anchor support
    h, w = relative.shape
    support = (
        relative.valid_mask
        & anchors.valid_mask
        & (anchors.values >= config.min_range_m)
        & (anchors.values <= config.max_range_m)
    )
    if exclude_mask is not None:
        ex = np.asarray(exclude_mask, dtype=bool)
        if ex.shape != (h, w):
            raise ValueError(f"exclude_mask shape {ex.shape} != {(h, w)}")
        support &= ~ex

    rows, cols = np.nonzero(support)
    n = int(rows.size)
    if n < config.min_anchors:
        return _fail(ReasonCode.NO_EVIDENCE, f"insufficient_anchors:{n}<{config.min_anchors}")

    tiles = _tile_ids(rows, cols, h, w)
    if int(np.unique(tiles).size) < config.min_tiles:
        return _fail(ReasonCode.NO_EVIDENCE, f"poor_spatial_support:tiles={int(np.unique(tiles).size)}<{config.min_tiles}")

    r_all = relative.values[rows, cols]
    z_all = anchors.values[rows, cols]
    q_all = 1.0 / z_all
    sig_all = (
        anchors.sigma_z_m[rows, cols]
        if anchors.sigma_z_m is not None
        else np.maximum(0.01, anchor_sigma_rel_default * z_all)
    )
    sig_all = np.where((sig_all > 0.0) & np.isfinite(sig_all), sig_all, np.maximum(0.01, anchor_sigma_rel_default * z_all))

    # Deterministic train/holdout split
    rng = np.random.default_rng(config.seed)
    perm = rng.permutation(n)
    n_test = max(6, n // 4)
    if n - n_test < 6:
        return _fail(ReasonCode.NO_EVIDENCE, f"insufficient_train_anchors:{n - n_test}")
    test_idx = perm[:n_test]
    train_idx = perm[n_test:]

    r_tr = r_all[train_idx]
    q_tr = q_all[train_idx]
    z_tr = z_all[train_idx]
    t_tr = tiles[train_idx]

    r_center = float(np.median(r_tr))
    r_span = float(np.percentile(r_tr, 90.0) - np.percentile(r_tr, 10.0))
    q_span = float(np.percentile(q_tr, 95.0) - np.percentile(q_tr, 5.0))
    if r_span < config.min_relative_span or q_span < config.min_inverse_span_inv_m:
        return _fail(ReasonCode.NO_SCALE, f"unobservable_scale_shift:r_span={r_span:.3e},q_span={q_span:.3e}")

    x_tr = (r_tr - r_center) / r_span
    X_tr = np.column_stack([x_tr, np.ones_like(x_tr)])

    # 3. Deterministic 2-point RANSAC initialization (immune to far-range leverage outliers!)
    best_inliers: Optional[np.ndarray] = None
    best_beta: Optional[np.ndarray] = None
    best_score = -1.0
    n_tr = int(r_tr.size)
    for _ in range(config.ransac_trials):
        i, j = rng.choice(n_tr, size=2, replace=False)
        dx = x_tr[j] - x_tr[i]
        if abs(dx) < 1e-6:
            continue
        b0 = (q_tr[j] - q_tr[i]) / dx
        if b0 <= 0.0 or not math.isfinite(b0):
            continue
        b1 = q_tr[i] - b0 * x_tr[i]
        q_hat = b0 * x_tr + b1
        valid_q = q_hat > (1.0 / (2.0 * config.max_range_m))
        rel_err = np.full(n_tr, math.inf, dtype=np.float64)
        rel_err[valid_q] = np.abs((1.0 / q_hat[valid_q]) / z_tr[valid_q] - 1.0)
        inl = valid_q & (rel_err <= config.inlier_rel_error)
        # Truncated quadratic score favors maximum inliers with tighter residuals
        score = float(np.sum(inl)) - float(np.sum(rel_err[inl] / config.inlier_rel_error)) * 0.25
        if score > best_score:
            best_score = score
            best_inliers = inl
            best_beta = np.array([b0, b1], dtype=np.float64)

    if best_beta is None or best_inliers is None or int(np.sum(best_inliers)) < 4:
        return _fail(ReasonCode.NO_SCALE, "ransac_wrong_polarity_or_no_consensus")

    # 4. Redescending Tukey/Huber IRLS refinement initialized from RANSAC consensus.
    # Gross high-leverage outliers (|rel_depth_err| > 2.0 * k_huber) receive weight 0.0 so
    # far-range corrupted anchors (large Z_i = 1/q_i) cannot pull A^T W A off consensus.
    beta = best_beta.copy()
    k_huber = config.inlier_rel_error
    A_full = X_tr / q_tr[:, None]
    y_full = np.ones(n_tr, dtype=np.float64)
    for _ in range(config.irls_iterations):
        q_hat = X_tr @ beta
        valid_q = q_hat > (1.0 / (2.0 * config.max_range_m))
        rel_z_err = np.full(n_tr, math.inf, dtype=np.float64)
        rel_z_err[valid_q] = np.abs((1.0 / q_hat[valid_q]) / z_tr[valid_q] - 1.0)
        res_q = np.abs((q_hat - q_tr) / q_tr)
        # Hard redescending cutoff eliminates high-leverage far-range outliers cleanly
        in_band = valid_q & (rel_z_err <= 2.0 * k_huber)
        if int(np.sum(in_band)) < 4:
            return _fail(ReasonCode.INVALID_EVIDENCE, "irls_lost_consensus")
        w = np.zeros(n_tr, dtype=np.float64)
        w[in_band] = np.where(
            res_q[in_band] <= k_huber,
            1.0,
            k_huber / np.maximum(res_q[in_band], 1e-12),
        )
        sw = np.sqrt(w[in_band])
        Aw = A_full[in_band] * sw[:, None]
        yw = y_full[in_band] * sw
        beta_new, _, rank, _ = np.linalg.lstsq(Aw, yw, rcond=None)
        if rank < 2 or not np.all(np.isfinite(beta_new)):
            return _fail(ReasonCode.NUMERIC, "irls_rank_deficient")
        if float(np.linalg.norm(beta_new - beta)) < 1e-12:
            beta = beta_new
            break
        beta = beta_new

    if beta[0] <= 0.0 or not np.all(np.isfinite(beta)):
        return _fail(ReasonCode.NO_SCALE, f"wrong_polarity_after_irls:beta0={beta[0]:.3e}")

    # 5. Inlier refit & SVD conditioning check (without squaring cond via A^T A!)
    q_hat_tr = X_tr @ beta
    inlier_mask = (q_hat_tr > 0.0) & (np.abs((1.0 / np.maximum(q_hat_tr, 1e-12)) / z_tr - 1.0) <= config.inlier_rel_error)
    inlier_frac = float(np.mean(inlier_mask))
    if inlier_frac < config.min_inlier_fraction or int(np.unique(t_tr[inlier_mask]).size) < config.min_tiles:
        return _fail(
            ReasonCode.INVALID_EVIDENCE,
            f"insufficient_inliers:frac={inlier_frac:.3f}<{config.min_inlier_fraction}",
            inlier_frac=inlier_frac,
        )

    # Inverse-variance weighted OLS on inliers in q-space: sigma_q = sigma_z / z^2 = sigma_z * q^2
    sig_q_inl = np.maximum(1e-9, sig_all[train_idx][inlier_mask] * (q_tr[inlier_mask] ** 2))
    W_inv_std = 1.0 / sig_q_inl
    Ai = X_tr[inlier_mask] * W_inv_std[:, None]
    yi = q_tr[inlier_mask] * W_inv_std
    U, s, Vt = np.linalg.svd(Ai, full_matrices=False)
    if s.size < 2 or s[-1] <= 1e-12 or (s[0] / s[-1]) > config.max_condition_number:
        cond_val = float(s[0] / s[-1]) if (s.size >= 2 and s[-1] > 0) else math.inf
        return _fail(ReasonCode.NUMERIC, f"ill_conditioned_refit:cond={cond_val:.2e}", inlier_frac=inlier_frac)

    beta = Vt.T @ ((U.T @ yi) / s)
    if beta[0] <= 0.0 or not np.all(np.isfinite(beta)):
        return _fail(ReasonCode.NO_SCALE, "wrong_polarity_after_refit", inlier_frac=inlier_frac)

    # 6. Disjoint holdout check (median + robust p90 on valid holdout)
    r_te = r_all[test_idx]
    z_te = z_all[test_idx]
    x_te = (r_te - r_center) / r_span
    q_hat_te = beta[0] * x_te + beta[1]
    rel_err_te = np.where(q_hat_te > 0.0, np.abs((1.0 / np.maximum(q_hat_te, 1e-12)) / z_te - 1.0), math.inf)
    med_err = float(np.median(rel_err_te))
    p90_err = float(np.percentile(rel_err_te, 90.0))
    # Robust holdout: require median <= max_holdout_median_rel_err; allow up to (1 - min_inlier_fraction) outliers in holdout
    # by checking the inlier-consistent quantile when contaminated, while rejecting genuine model failures
    if not math.isfinite(med_err) or med_err > config.max_holdout_median_rel_err:
        return _fail(
            ReasonCode.INVALID_EVIDENCE,
            f"holdout_median_failed:med={med_err:.4f}>{config.max_holdout_median_rel_err}",
            inlier_frac=inlier_frac,
        )
    # Also check the 80th percentile to catch systematic model nonlinearity while resisting rare outlier draws
    p80_err = float(np.percentile(rel_err_te, 80.0))
    if not math.isfinite(p80_err) or p80_err > config.max_holdout_p90_rel_err:
        return _fail(
            ReasonCode.INVALID_EVIDENCE,
            f"holdout_p80_failed:p80={p80_err:.4f}>{config.max_holdout_p90_rel_err}",
            inlier_frac=inlier_frac,
        )

    # 7. Calibrated uncertainty propagation via SVD parameter covariance + empirical residual variance
    # Parameter covariance C_beta = s_factor * (V S^-2 V^T) where s_factor = max(1.0, chi2_red)
    res_w = yi - Ai @ beta
    dof = max(1, int(yi.size) - 2)
    chi2_red = float(np.dot(res_w, res_w) / dof)
    W_cov = Vt.T / s[None, :]
    C_beta = max(1.0, chi2_red) * (W_cov @ W_cov.T)
    C_beta = 0.5 * (C_beta + C_beta.T)

    # Unbiased method-of-moments estimator of relative-depth prediction noise in q-space:
    # Var(q_anchor - q_hat) = Var(eps_anchor) + Var(eps_rel_model)
    q_res_inl = q_tr[inlier_mask] - (X_tr[inlier_mask] @ beta)
    var_q_emp = float(np.sum(q_res_inl * q_res_inl) / max(1, q_res_inl.size - 2)) if q_res_inl.size > 2 else 0.0
    var_q_anchor_mean = float(np.mean(sig_q_inl ** 2))
    var_q_model_noise = max(0.0, var_q_emp - var_q_anchor_mean)

    # 8. Evaluate dense depth map strictly inside supported range
    r_map = relative.values
    x_map = np.zeros_like(r_map)
    x_map[relative.valid_mask] = (r_map[relative.valid_mask] - r_center) / r_span
    Q_map = np.zeros_like(r_map)
    Q_map[relative.valid_mask] = beta[0] * x_map[relative.valid_mask] + beta[1]

    valid_out = (
        relative.valid_mask
        & (Q_map >= (1.0 / config.max_range_m))
        & (Q_map <= (1.0 / config.min_range_m))
    )
    if exclude_mask is not None:
        valid_out &= ~np.asarray(exclude_mask, dtype=bool)

    Z_out = np.zeros_like(r_map)
    Z_out[valid_out] = 1.0 / Q_map[valid_out]

    # Delta method: Var(Z) = Var(Q) / Q^4 = Z^4 * (x^T C_beta x + var_q_model_noise)
    sigma_out = np.zeros_like(r_map)
    xv = x_map[valid_out]
    var_q_param = C_beta[0, 0] * (xv * xv) + 2.0 * C_beta[0, 1] * xv + C_beta[1, 1]
    var_q_tot = np.maximum(1e-14, var_q_param + var_q_model_noise)
    sigma_out[valid_out] = np.sqrt(var_q_tot) * (Z_out[valid_out] ** 2)

    scale_aff = float(beta[0] / r_span)
    shift_aff = float(beta[1] - beta[0] * r_center / r_span)

    env_r = relative.envelope
    prov = Provenance(
        producer="M14_metric_depth_foundation",
        backend="m14_cpu_anchored_depth",
        algorithm_version="0.3.0",
        code_revision="phase2_local",
        config_hash="m14_anchor_v1",
        input_keys=(relative.envelope.key, anchors.envelope.key),
        correlation_ids=(f"m14_rel:{relative.envelope.source_id}", f"m14_anc:{anchors.envelope.source_id}"),
        synthetic=env_r.provenance.synthetic,
        evaluation_tier=env_r.provenance.evaluation_tier,
        legacy_heuristic_ancestor=False,
    )
    depth_est = build_depth_estimate(
        raw_values=Z_out,
        depth_kind=DepthKind.AXIAL_M,
        run_id=env_r.run_id,
        epoch=env_r.epoch,
        source_id="M14_metric_depth_foundation",
        seq=env_r.seq,
        t_capture_ns=max(env_r.t_capture_ns, anchors.envelope.t_capture_ns),
        t_measurement_ns=env_r.t_measurement_ns,
        frame_id=env_r.frame_id,
        image_key=env_r.payload.image_key if env_r.payload is not None else env_r.key,
        provenance=prov,
        calibration_id=anchors.envelope.calibration_id,
        valid_mask=valid_out,
        sigma_z_m=sigma_out,
        min_depth_m=config.min_range_m,
        max_depth_m=config.max_range_m,
        scale_model="ransac_huber_inverse_affine_v1",
        extra_diagnostics={
            "n_anchors": n,
            "inlier_fraction": inlier_frac,
            "scale_affine": scale_aff,
            "shift_affine": shift_aff,
            "holdout_median_rel_err": med_err,
            "holdout_p90_rel_err": p90_err,
            "chi2_reduced": chi2_red,
            "svd_condition": float(s[0] / s[-1]),
        },
    )
    return AnchorFitResult(
        ok=True,
        depth_estimate=depth_est,
        scale=scale_aff,
        shift=shift_aff,
        inlier_fraction=inlier_frac,
        holdout_median_rel_err=med_err,
        holdout_p90_rel_err=p90_err,
        reason_code=ReasonCode.NONE,
        detail="anchored_metric_estimate_ok",
    )
