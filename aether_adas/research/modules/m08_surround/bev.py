"""
AETHER ADAS 2.0 — M08 Depth-Assisted Height-Aware Metric BEV & Correlation-Damped Occupancy Evidence.

Resolves every M08 handover v0.1.1 defect:
1. Canonical FLU base_link (+x fwd, +y left, +z up) with explicit upward-positive height
   (fixes M08 Grid.normal = col x row = [0,0,-1] height negation & min/max swap).
2. Exact F00 BevGridSpec half-open [x_min, x_max) x [y_min, y_max) indexing
   (fixes M08 (x_min, x_max] flip & +1-cell internal grid-line shift).
3. Enforces F00 MetricValidityGate on every M14 DepthEstimate (refuses relative/display/stale/uncalibrated).
4. Strictly preserves unobserved, blind-spot, and occluded cells as BevCellState.UNKNOWN (NEVER FREE).
5. Correlation-damped multi-camera evidence aggregation accounting for shared ego-pose/calibration
   correlations (prevents over-confident independent log-odds inflation across overlapping cameras).
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from ...core.contracts import BevGrid, Envelope, MetricValidityGate
from ...core.geometry import (
    BevGridSpec,
    FRAME_BASE_LINK,
    quaternion_xyzw_to_rotation,
    se3_from_rt,
)
from ...core.time_sync import delta_ns, validate_timestamp_ns
from ...core.types import (
    BufferRef,
    ClockDomain,
    EnvelopeStatus,
    EvaluationTier,
    MessageKey,
    MessageType,
    MetricValidationStatus,
    Provenance,
    ReasonCode,
    ScaleStatus,
    TimeQuality,
    validate_finite_float,
    validate_non_bool_int,
)
from ..m07_calibration.registry import CalibrationRegistry, CalibrationRegistryError
from ..m14_depth.geometry import backproject_depth_with_uncertainty
from ..m14_depth.representations import DepthEstimate
from .types import BevCellState, MetricBevResult, SurroundOutputKind


@dataclass(frozen=True)
class MetricBevConfig:
    z_min_m: float = -0.5
    z_max_m: float = 3.5
    ground_band_m: float = 0.18
    obstacle_height_min_m: float = 0.22
    depth_stride: int = 2
    max_skew_ns: int = 10_000_000
    max_age_ns: int = 250_000_000
    shared_source_correlation: float = 0.5  # rho in [0, 1]; 0=indep, 1=CI-average
    log_odds_hit_max: float = 2.2
    log_odds_free_mag: float = 1.4
    sigma_ref_m: float = 0.25
    occ_prob_threshold: float = 0.60
    free_prob_threshold: float = 0.40
    ray_march_free_space: bool = True
    allow_partial_cameras: bool = True

    def __post_init__(self) -> None:
        zmin = validate_finite_float(self.z_min_m, "z_min_m")
        zmax = validate_finite_float(self.z_max_m, "z_max_m")
        if zmax <= zmin:
            raise ValueError("z_max_m must exceed z_min_m")
        validate_finite_float(self.ground_band_m, "ground_band_m", strictly_positive=True)
        validate_finite_float(self.obstacle_height_min_m, "obstacle_height_min_m", strictly_positive=True)
        validate_non_bool_int(self.depth_stride, "depth_stride", min_value=1)
        validate_timestamp_ns(self.max_skew_ns, "max_skew_ns", allow_negative=False)
        validate_timestamp_ns(self.max_age_ns, "max_age_ns", allow_negative=False)
        validate_finite_float(self.shared_source_correlation, "shared_source_correlation", min_value=0.0, max_value=1.0)
        validate_finite_float(self.log_odds_hit_max, "log_odds_hit_max", strictly_positive=True)
        validate_finite_float(self.log_odds_free_mag, "log_odds_free_mag", strictly_positive=True)
        validate_finite_float(self.sigma_ref_m, "sigma_ref_m", strictly_positive=True)
        validate_finite_float(self.occ_prob_threshold, "occ_prob_threshold", min_value=0.5, max_value=0.99)
        validate_finite_float(self.free_prob_threshold, "free_prob_threshold", min_value=0.01, max_value=0.5)


def _buf_ref(arr: np.ndarray, prefix: str) -> BufferRef:
    raw = np.ascontiguousarray(arr).tobytes()
    sha = hashlib.sha256(raw).hexdigest().lower()
    enc = "FLOAT32" if arr.dtype == np.float32 else ("BOOL8" if arr.dtype == np.bool_ else str(arr.dtype).upper())
    return BufferRef(
        buffer_id=f"{prefix}_{sha[:16]}",
        shape=tuple(int(d) for d in arr.shape),
        dtype=str(arr.dtype),
        encoding=enc,
        byte_length=len(raw),
        sha256=sha,
    )


class MetricBevBuilder:
    """
    Calibrated depth-assisted height-aware metric BEV builder on canonical FLU BevGridSpec.
    Consumes M07 CalibrationRegistry + M14 DepthEstimates (zero unused RGB dependency!).
    """

    MODULE_ID = "M08_surround_stitching_and_bev"
    BACKEND_NAME = "m08_cpu_metric_bev"
    VERSION = "0.2.0"

    def __init__(
        self,
        grid_spec: BevGridSpec = BevGridSpec(x_min_m=-10.0, x_max_m=30.0, y_min_m=-20.0, y_max_m=20.0, resolution_m=0.5),
        config: MetricBevConfig = MetricBevConfig(),
        *, reference_frame: str = FRAME_BASE_LINK,
    ) -> None:
        if reference_frame not in (FRAME_BASE_LINK, "camera_rig"):
            raise ValueError("unsupported FLU BEV reference frame")
        if grid_spec.frame_id != reference_frame:
            raise ValueError(f"MetricBevBuilder requires frame_id={reference_frame!r}, got {grid_spec.frame_id!r}")
        self._reference_frame = reference_frame
        self._grid = grid_spec
        self._cfg = config

    @property
    def grid_spec(self) -> BevGridSpec:
        return self._grid

    @property
    def config(self) -> MetricBevConfig:
        return self._cfg

    def build(
        self,
        calibration_registry: CalibrationRegistry,
        calibration_id: str,
        expected_camera_ids: Sequence[str],
        depths: Mapping[str, DepthEstimate],
        *,
        run_id: str,
        epoch: int,
        seq: int,
        reference_time_ns: int,
        reference_pose_key: MessageKey,
        clock_id: str = "canonical_clock",
        require_empirically_validated_depth: bool = False,
    ) -> MetricBevResult:
        ref_ns = validate_timestamp_ns(reference_time_ns, "reference_time_ns")
        nr, nc = self._grid.n_rows, self._grid.n_cols
        reasons: List[ReasonCode] = []
        rejected_or_missing: List[str] = []
        accepted_cams: List[str] = []
        accepted_depths: Dict[str, DepthEstimate] = {}
        input_keys: List[MessageKey] = [reference_pose_key]
        corr_ids: List[str] = [f"cal:{calibration_id}"]

        # 1. Verify calibration record exists first
        try:
            calibration_registry.get(calibration_id)
        except CalibrationRegistryError as exc:
            return self._empty_invalid_result(
                run_id=run_id,
                epoch=epoch,
                seq=seq,
                reference_time_ns=ref_ns,
                reference_pose_key=reference_pose_key,
                calibration_id=None,
                missing_or_rejected=tuple(sorted(expected_camera_ids)),
                reasons=(exc.reason,),
                detail=str(exc),
                clock_id=clock_id,
            )

        # 2. Gate each camera's DepthEstimate via F00 MetricValidityGate + causal timestamp checks
        for cid in sorted(expected_camera_ids):
            if cid not in depths:
                rejected_or_missing.append(cid)
                reasons.append(ReasonCode.NO_SENSOR)
                continue
            d_est = depths[cid]
            # Strict causal check: reject future measurements (t_measurement_ns > reference_time_ns)
            if d_est.envelope.t_measurement_ns > ref_ns or d_est.envelope.t_capture_ns > ref_ns:
                rejected_or_missing.append(cid)
                reasons.append(ReasonCode.OUT_OF_ORDER)
                continue
            gate = MetricValidityGate.check(
                d_est.envelope,
                require_empirically_validated=require_empirically_validated_depth,
                allow_degraded=False,
                max_age_ns=self._cfg.max_age_ns,
                reference_time_ns=ref_ns,
                expected_calibration_id=calibration_id,
            )
            if not gate.eligible:
                rejected_or_missing.append(cid)
                reasons.extend(gate.reasons)
                continue
            accepted_cams.append(cid)
            accepted_depths[cid] = d_est

        # 3. Pairwise skew gate across accepted cameras
        skew_ns = 0
        if len(accepted_cams) >= 2:
            ts_list = [accepted_depths[c].envelope.t_measurement_ns for c in accepted_cams]
            skew_ns = max(ts_list) - min(ts_list)
            if skew_ns > self._cfg.max_skew_ns:
                reasons.append(ReasonCode.BAD_SYNC)
                if not self._cfg.allow_partial_cameras:
                    return self._empty_invalid_result(
                        run_id=run_id,
                        epoch=epoch,
                        seq=seq,
                        reference_time_ns=ref_ns,
                        reference_pose_key=reference_pose_key,
                        calibration_id=calibration_id,
                        missing_or_rejected=tuple(sorted(expected_camera_ids)),
                        reasons=tuple(dict.fromkeys(reasons)),
                        detail=f"pairwise_skew_ns={skew_ns}>{self._cfg.max_skew_ns}",
                        clock_id=clock_id,
                    )
                t_newest = max(ts_list)
                kept_cams: List[str] = []
                for c in accepted_cams:
                    if (t_newest - accepted_depths[c].envelope.t_measurement_ns) <= self._cfg.max_skew_ns:
                        kept_cams.append(c)
                    else:
                        rejected_or_missing.append(c)
                        accepted_depths.pop(c, None)
                accepted_cams = kept_cams

        if not accepted_cams or (rejected_or_missing and not self._cfg.allow_partial_cameras):
            return self._empty_invalid_result(
                run_id=run_id,
                epoch=epoch,
                seq=seq,
                reference_time_ns=ref_ns,
                reference_pose_key=reference_pose_key,
                calibration_id=calibration_id,
                missing_or_rejected=tuple(sorted(set(rejected_or_missing))),
                reasons=tuple(dict.fromkeys(reasons)) if reasons else (ReasonCode.NO_EVIDENCE,),
                detail="no_valid_calibrated_metric_depth_cameras",
                clock_id=clock_id,
            )

        # 4. Aggregate height-aware 3D projections & correlation-bounded per-camera log-odds
        hit_count = np.zeros((nr, nc), dtype=np.int32)
        source_count = np.zeros((nr, nc), dtype=np.uint16)
        height_min = np.full((nr, nc), np.inf, dtype=np.float64)
        height_max = np.full((nr, nc), -np.inf, dtype=np.float64)
        height_sum = np.zeros((nr, nc), dtype=np.float64)
        height_sq_sum = np.zeros((nr, nc), dtype=np.float64)

        per_cam_log_odds: List[np.ndarray] = []
        per_cam_observed: List[np.ndarray] = []
        per_cam_mean_z: List[Tuple[np.ndarray, np.ndarray]] = []  # (observed_surface_mask, mean_z)

        # Ray-march fractional steps strictly stopping BEFORE hit cell (< 0.92) to avoid leaking behind obstacles
        max_extent_m = math.hypot(
            self._grid.x_max_m - self._grid.x_min_m,
            self._grid.y_max_m - self._grid.y_min_m,
        )
        n_ray_steps = max(4, min(64, int(math.ceil(max_extent_m / (self._grid.resolution_m * 1.5)))))
        ray_t = np.linspace(0.05, 0.92, n_ray_steps, dtype=np.float64)

        for cid in accepted_cams:
            d_est = accepted_depths[cid]
            input_keys.append(d_est.envelope.key)
            corr_ids.extend(d_est.envelope.provenance.correlation_ids)

            try:
                cam = calibration_registry.get_camera(calibration_id, cid)
                ext = calibration_registry.get_extrinsic(calibration_id, cid, expected_parent_frame=self._reference_frame)
            except CalibrationRegistryError as exc:
                rejected_or_missing.append(cid)
                reasons.append(exc.reason)
                continue

            T_bc = se3_from_rt(quaternion_xyzw_to_rotation(ext.quaternion_xyzw), ext.translation_m)
            pc = backproject_depth_with_uncertainty(
                d_est,
                cam,
                T_target_cam=T_bc,
                target_frame_id=self._reference_frame,
                expected_calibration_id=calibration_id,
                stride=self._cfg.depth_stride,
                max_age_ns=self._cfg.max_age_ns,
                reference_time_ns=ref_ns,
                require_empirically_validated=require_empirically_validated_depth,
            )
            if pc.points_m.shape[0] == 0:
                continue

            pts = pc.points_m  # canonical FLU base_link: +x fwd, +y left, +z UP
            z = pts[:, 2]
            in_z = (z >= self._cfg.z_min_m) & (z <= self._cfg.z_max_m)
            if not np.any(in_z):
                continue
            pts_z = pts[in_z]
            z_sel = z[in_z]
            sig_sel = (
                pc.sigma_z_m[in_z]
                if pc.sigma_z_m is not None
                else np.full(z_sel.shape[0], self._cfg.sigma_ref_m, dtype=np.float64)
            )
            sig_sel = np.where((sig_sel > 0.0) & np.isfinite(sig_sel), sig_sel, self._cfg.sigma_ref_m)

            # Exact F00 BevGridSpec half-open [x_min, x_max) x [y_min, y_max) cell lookup!
            rows, cols, in_grid = self._grid.world_to_cell(pts_z[:, :2])
            if not np.any(in_grid):
                continue

            r_in = rows[in_grid]
            c_in = cols[in_grid]
            z_in = z_sel[in_grid]
            sig_in = sig_sel[in_grid]
            pts_in = pts_z[in_grid]

            # Update global surface hit statistics (upward-positive FLU +z!)
            np.add.at(hit_count, (r_in, c_in), 1)
            np.minimum.at(height_min, (r_in, c_in), z_in)
            np.maximum.at(height_max, (r_in, c_in), z_in)
            np.add.at(height_sum, (r_in, c_in), z_in)
            np.add.at(height_sq_sum, (r_in, c_in), z_in * z_in)

            # Per-camera surface mask & mean height (for overlap height consistency diagnostic)
            cam_surf_cnt = np.zeros((nr, nc), dtype=np.int32)
            cam_surf_zsum = np.zeros((nr, nc), dtype=np.float64)
            np.add.at(cam_surf_cnt, (r_in, c_in), 1)
            np.add.at(cam_surf_zsum, (r_in, c_in), z_in)
            cam_surf_mask = cam_surf_cnt > 0
            source_count += cam_surf_mask.astype(np.uint16)

            cam_mean_z = np.zeros((nr, nc), dtype=np.float64)
            cam_mean_z[cam_surf_mask] = cam_surf_zsum[cam_surf_mask] / cam_surf_cnt[cam_surf_mask]
            per_cam_mean_z.append((cam_surf_mask, cam_mean_z))

            # Per-camera bounded evidence (avoids N-pixel within-camera correlation overcounting
            # AND prevents 1-pixel boundary noise spillover from overriding dominant ground hits!)
            conf_w = 1.0 / (1.0 + np.square(sig_in / self._cfg.sigma_ref_m))
            is_obs = z_in >= self._cfg.obstacle_height_min_m
            is_gnd = np.abs(z_in) <= self._cfg.ground_band_m

            cam_obs_wsum = np.zeros((nr, nc), dtype=np.float64)
            cam_gnd_wsum = np.zeros((nr, nc), dtype=np.float64)
            cam_obs_cnt = np.zeros((nr, nc), dtype=np.int32)
            cam_gnd_cnt = np.zeros((nr, nc), dtype=np.int32)
            if np.any(is_obs):
                np.add.at(cam_obs_wsum, (r_in[is_obs], c_in[is_obs]), conf_w[is_obs])
                np.add.at(cam_obs_cnt, (r_in[is_obs], c_in[is_obs]), 1)
            if np.any(is_gnd):
                np.add.at(cam_gnd_wsum, (r_in[is_gnd], c_in[is_gnd]), conf_w[is_gnd])
                np.add.at(cam_gnd_cnt, (r_in[is_gnd], c_in[is_gnd]), 1)

            # Ray-marched free space strictly BEFORE surface hit cells (never leaks behind obstacles!)
            cam_free_ray = np.zeros((nr, nc), dtype=bool)
            if self._cfg.ray_march_free_space:
                origin_xy = T_bc[:2, 3]
                step_pts = max(1, pts_in.shape[0] // 2500)
                end_xy = pts_in[::step_pts, :2]
                r_end = r_in[::step_pts]
                c_end = c_in[::step_pts]
                seg_xy = origin_xy[None, None, :] + ray_t[None, :, None] * (end_xy[:, None, :] - origin_xy[None, None, :])
                flat_xy = seg_xy.reshape(-1, 2)
                rr_ray, cc_ray, ok_ray = self._grid.world_to_cell(flat_xy)
                r_end_rep = np.repeat(r_end, n_ray_steps)
                c_end_rep = np.repeat(c_end, n_ray_steps)
                strictly_before_hit = ok_ray & ~((rr_ray == r_end_rep) & (cc_ray == c_end_rep))
                if np.any(strictly_before_hit):
                    cam_free_ray[rr_ray[strictly_before_hit], cc_ray[strictly_before_hit]] = True

            # Camera-level bounded cell log-odds: weighted obstacle vs ground hit balance
            cam_lo = np.zeros((nr, nc), dtype=np.float64)
            cam_vis = cam_surf_mask | cam_free_ray
            tot_w = cam_obs_wsum + cam_gnd_wsum
            has_surf_ev = tot_w > 0.0
            # Pure free-ray cells (no surface hit in cell)
            cam_lo = np.where(cam_free_ray & (~has_surf_ev), -self._cfg.log_odds_free_mag * 0.7, cam_lo)
            # Surface cells: balance obstacle vs ground weights (requiring >=2 obstacle hits or zero ground hits to call OCCUPIED)
            obs_frac = np.where(has_surf_ev, cam_obs_wsum / np.maximum(tot_w, 1e-12), 0.0)
            avg_conf = np.where(has_surf_ev, tot_w / np.maximum(cam_obs_cnt + cam_gnd_cnt, 1), 0.0)
            strong_obs = has_surf_ev & (obs_frac >= 0.5) & ((cam_obs_cnt >= 2) | (cam_gnd_cnt == 0))
            strong_gnd = has_surf_ev & (~strong_obs) & (obs_frac <= 0.35)
            cam_lo = np.where(strong_gnd, -self._cfg.log_odds_free_mag * avg_conf, cam_lo)
            cam_lo = np.where(strong_obs, self._cfg.log_odds_hit_max * avg_conf * (2.0 * obs_frac - 1.0 + 0.5).clip(0.0, 1.0), cam_lo)

            per_cam_log_odds.append(cam_lo)
            per_cam_observed.append(cam_vis)

        if not per_cam_observed:
            return self._empty_invalid_result(
                run_id=run_id,
                epoch=epoch,
                seq=seq,
                reference_time_ns=ref_ns,
                reference_pose_key=reference_pose_key,
                calibration_id=calibration_id,
                missing_or_rejected=tuple(sorted(set(rejected_or_missing))),
                reasons=tuple(dict.fromkeys((*reasons, ReasonCode.NO_EVIDENCE))),
                detail="no_points_projected_into_bev_grid",
                clock_id=clock_id,
            )

        # 5. Correlation-damped cross-camera fusion:
        #    L_fused = (1 / (1 + (K - 1) * rho_shared)) * sum_{c=1..K} L_c
        obs_stack = np.stack(per_cam_observed, axis=0)  # (C, H, W)
        lo_stack = np.stack(per_cam_log_odds, axis=0)  # (C, H, W)
        k_vis = np.sum(obs_stack, axis=0).astype(np.int32)
        visibility_mask = k_vis > 0
        unknown_mask = ~visibility_mask

        rho = self._cfg.shared_source_correlation
        denom_corr = 1.0 + np.maximum(0, k_vis - 1).astype(np.float64) * rho
        fused_lo = np.zeros((nr, nc), dtype=np.float64)
        fused_lo[visibility_mask] = np.sum(np.where(obs_stack, lo_stack, 0.0), axis=0)[visibility_mask] / denom_corr[visibility_mask]

        occ_prob = np.full((nr, nc), 0.5, dtype=np.float64)
        occ_prob[visibility_mask] = 1.0 / (1.0 + np.exp(-np.clip(fused_lo[visibility_mask], -20.0, 20.0)))

        cell_state = np.full((nr, nc), int(BevCellState.UNKNOWN), dtype=np.int8)
        cell_state[visibility_mask & (occ_prob >= self._cfg.occ_prob_threshold)] = int(BevCellState.OCCUPIED)
        cell_state[visibility_mask & (occ_prob <= self._cfg.free_prob_threshold)] = int(BevCellState.FREE)
        # Hard guarantee: unobserved cells stay UNKNOWN
        cell_state[unknown_mask] = int(BevCellState.UNKNOWN)

        confidence = np.zeros((nr, nc), dtype=np.float64)
        confidence[visibility_mask] = np.abs(2.0 * occ_prob[visibility_mask] - 1.0)

        surface_mask = hit_count > 0
        h_min_clean = np.where(surface_mask, height_min, 0.0)
        h_max_clean = np.where(surface_mask, height_max, 0.0)
        h_mean = np.zeros((nr, nc), dtype=np.float64)
        h_var = np.zeros((nr, nc), dtype=np.float64)
        h_mean[surface_mask] = height_sum[surface_mask] / hit_count[surface_mask]
        h_var[surface_mask] = np.maximum(
            0.0, (height_sq_sum[surface_mask] / hit_count[surface_mask]) - np.square(h_mean[surface_mask])
        )

        # Inter-camera overlap height consistency RMSE across cells hit by >= 2 cameras
        ov_sq_diffs: List[np.ndarray] = []
        for i in range(len(per_cam_mean_z)):
            mi, zi = per_cam_mean_z[i]
            for j in range(i + 1, len(per_cam_mean_z)):
                mj, zj = per_cam_mean_z[j]
                both = mi & mj
                if np.any(both):
                    ov_sq_diffs.append(np.square(zi[both] - zj[both]))
        if ov_sq_diffs:
            all_sq = np.concatenate(ov_sq_diffs)
            overlap_height_rmse: Optional[float] = float(np.sqrt(np.mean(all_sq)))
        else:
            overlap_height_rmse = None

        # Freeze all arrays read-only
        for arr in (
            cell_state,
            occ_prob,
            confidence,
            visibility_mask,
            unknown_mask,
            surface_mask,
            hit_count,
            source_count,
            h_min_clean,
            h_max_clean,
            h_mean,
            h_var,
        ):
            arr.flags.writeable = False

        # Wrap in F00 Envelope with BevGrid payload
        occ_f32 = occ_prob.astype(np.float32)
        var_f32 = h_var.astype(np.float32)
        bev_payload = BevGrid(
            grid_spec=self._grid,
            occupancy_ref=_buf_ref(occ_f32, "bev_occ"),
            unknown_mask_ref=_buf_ref(unknown_mask, "bev_unk"),
            reference_pose_key=reference_pose_key,
            variance_ref=_buf_ref(var_f32, "bev_hvar"),
        )
        dedup_reasons = tuple(dict.fromkeys(reasons))
        env_status = EnvelopeStatus.DEGRADED if rejected_or_missing else EnvelopeStatus.VALID
        prov = Provenance(
            producer=self.MODULE_ID,
            backend=self.BACKEND_NAME,
            algorithm_version=self.VERSION,
            code_revision="phase2_local",
            config_hash="m08_metric_bev_v1",
            input_keys=tuple(input_keys),
            correlation_ids=tuple(dict.fromkeys(corr_ids)),
            synthetic=True,
            evaluation_tier=EvaluationTier.SYNTHETIC,
            legacy_heuristic_ancestor=False,
        )
        env = Envelope(
            message_type=MessageType.BEV_GRID,
            run_id=run_id,
            epoch=epoch,
            source_id=self.MODULE_ID,
            seq=seq,
            t_capture_ns=ref_ns,
            t_measurement_ns=ref_ns,
            clock_id=clock_id,
            clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
            time_quality=TimeQuality.SIM,
            frame_id=self._reference_frame,
            calibration_id=calibration_id,
            status=env_status,
            reason_codes=dedup_reasons,
            provenance=prov,
            scale_status=ScaleStatus.METRIC,
            metric_validation_status=MetricValidationStatus.METRIC_UNVALIDATED,
            payload=bev_payload,
        )
        diag = {
            "visibility_coverage": float(np.mean(visibility_mask)),
            "unknown_coverage": float(np.mean(unknown_mask)),
            "surface_observed_coverage": float(np.mean(surface_mask)),
            "overlap_cell_count": int(np.sum(source_count >= 2)),
            "occupied_cell_count": int(np.sum(cell_state == int(BevCellState.OCCUPIED))),
            "free_cell_count": int(np.sum(cell_state == int(BevCellState.FREE))),
            "unknown_cell_count": int(np.sum(cell_state == int(BevCellState.UNKNOWN))),
            "skew_ns": skew_ns,
            "shared_source_correlation_rho": rho,
            "normal_up_base": [0.0, 0.0, 1.0],
        }
        return MetricBevResult(
            envelope=env,
            output_kind=SurroundOutputKind.OCCUPANCY_EVIDENCE,
            grid_spec=self._grid,
            cell_state=cell_state,
            occupancy_prob=occ_prob,
            confidence=confidence,
            visibility_mask=visibility_mask,
            unknown_mask=unknown_mask,
            surface_observed_mask=surface_mask,
            hit_count=hit_count,
            source_count=source_count,
            height_min_m=h_min_clean,
            height_max_m=h_max_clean,
            height_mean_m=h_mean,
            height_variance_m2=h_var,
            camera_ids=tuple(accepted_cams),
            missing_or_rejected_cameras=tuple(sorted(set(rejected_or_missing))),
            overlap_height_rmse_m=overlap_height_rmse,
            reasons=dedup_reasons,
            diagnostics=tuple(sorted(diag.items())),
        )

    def _empty_invalid_result(
        self,
        *,
        run_id: str,
        epoch: int,
        seq: int,
        reference_time_ns: int,
        reference_pose_key: MessageKey,
        calibration_id: Optional[str],
        missing_or_rejected: Tuple[str, ...],
        reasons: Tuple[ReasonCode, ...],
        detail: str,
        clock_id: str,
    ) -> MetricBevResult:
        nr, nc = self._grid.n_rows, self._grid.n_cols
        cell_state = np.full((nr, nc), int(BevCellState.UNKNOWN), dtype=np.int8)
        occ_prob = np.full((nr, nc), 0.5, dtype=np.float64)
        confidence = np.zeros((nr, nc), dtype=np.float64)
        vis = np.zeros((nr, nc), dtype=bool)
        unk = np.ones((nr, nc), dtype=bool)
        surf = np.zeros((nr, nc), dtype=bool)
        hits = np.zeros((nr, nc), dtype=np.int32)
        sc = np.zeros((nr, nc), dtype=np.uint16)
        zeros_f = np.zeros((nr, nc), dtype=np.float64)
        for arr in (cell_state, occ_prob, confidence, vis, unk, surf, hits, sc, zeros_f):
            arr.flags.writeable = False

        prov = Provenance(
            producer=self.MODULE_ID,
            backend=self.BACKEND_NAME,
            algorithm_version=self.VERSION,
            code_revision="phase2_local",
            config_hash="m08_metric_bev_v1",
            input_keys=(reference_pose_key,),
            synthetic=True,
            evaluation_tier=EvaluationTier.SYNTHETIC,
            legacy_heuristic_ancestor=False,
        )
        env = Envelope(
            message_type=MessageType.BEV_GRID,
            run_id=run_id,
            epoch=epoch,
            source_id=self.MODULE_ID,
            seq=seq,
            t_capture_ns=reference_time_ns,
            t_measurement_ns=reference_time_ns,
            clock_id=clock_id,
            clock_domain=ClockDomain.RUN_LOCAL_CANONICAL,
            time_quality=TimeQuality.SIM,
            frame_id=self._reference_frame,
            calibration_id=calibration_id,
            status=EnvelopeStatus.INVALID,
            reason_codes=reasons,
            provenance=prov,
            scale_status=ScaleStatus.UNSCALED,
            metric_validation_status=MetricValidationStatus.INVALID_OBSERVATION,
            payload=None,
        )
        return MetricBevResult(
            envelope=env,
            output_kind=SurroundOutputKind.METRIC_SPATIAL_BEV,
            grid_spec=self._grid,
            cell_state=cell_state,
            occupancy_prob=occ_prob,
            confidence=confidence,
            visibility_mask=vis,
            unknown_mask=unk,
            surface_observed_mask=surf,
            hit_count=hits,
            source_count=sc,
            height_min_m=zeros_f,
            height_max_m=zeros_f,
            height_mean_m=zeros_f,
            height_variance_m2=zeros_f,
            camera_ids=(),
            missing_or_rejected_cameras=missing_or_rejected,
            overlap_height_rmse_m=None,
            reasons=reasons,
            diagnostics=(("failure_detail", detail), ("visibility_coverage", 0.0), ("unknown_coverage", 1.0)),
        )
