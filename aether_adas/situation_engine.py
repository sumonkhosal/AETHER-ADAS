from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from .detectors import pretty_sign_label
from .trackers import GenericTrack, PersonTrack, majority


def classify_side_grid(
    xc: float,
    yb: float,
    W: int,
    H: int,
    y_split: int,
    van_x: int,
    base_left_x: int,
    base_right_x: int,
) -> str:
    left_border = 0.40 * W
    right_border = 0.60 * W
    if yb <= y_split:
        if xc < left_border:
            return "LEFT"
        elif xc > right_border:
            return "RIGHT"
        else:
            return "FRONT"
    else:
        t = (yb - y_split) / max(1.0, float(H - y_split))
        x_left = van_x + t * (base_left_x - van_x)
        x_right = van_x + t * (base_right_x - van_x)
        if xc < x_left:
            return "LEFT"
        elif xc > x_right:
            return "RIGHT"
        else:
            return "FRONT"


def classify_distance_far_mid_close(yb: float, H: int) -> str:
    d1 = 0.50 * H
    d2 = 0.80 * H
    if yb < d1:
        return "FAR"
    elif yb < d2:
        return "MID"
    else:
        return "CLOSE"


def infer_ped_intent(
    side_hist: Sequence[str],
    x_hist: Sequence[float],
    y_hist: Sequence[float],
    min_frames: int = 8,
) -> str:
    if len(side_hist) < min_frames:
        return "UNKNOWN"
    recent_sides = list(side_hist)[-min_frames:]
    recent_x = list(x_hist)[-min_frames:]
    recent_y = list(y_hist)[-min_frames:]
    dx = recent_x[-1] - recent_x[0]
    dy = recent_y[-1] - recent_y[0]
    adx, ady = abs(dx), abs(dy)
    if adx > 20 and adx > 1.4 * ady:
        return "CROSS_L2R" if dx > 0 else "CROSS_R2L"
    maj = majority(recent_sides)
    stable_frac = sum(s == maj for s in recent_sides) / float(len(recent_sides))
    if ady > 20 and ady > 1.4 * adx and stable_frac >= 0.65:
        return "STRAIGHT"
    return "UNKNOWN"


def infer_approach_intent(
    depth_hist: Sequence[Optional[float]],
    invert: bool = False,
    min_n: int = 8,
    thr: float = 0.025,
) -> Tuple[str, float]:
    """Depth-history slope reasoning matching Explanation.pdf Eqs. 53-55."""
    vals = [v for v in depth_hist if v is not None]
    if len(vals) < min_n:
        return "UNKNOWN", 0.0
    arr = np.array(vals[-min_n:], dtype=np.float32)
    v0 = float(np.median(arr))
    if abs(v0) < 1e-6:
        v0 = 1.0
    valsn = arr / v0
    slope = float(valsn[-1] - valsn[0]) / float(min_n - 1)

    if not invert:
        if slope < -thr:
            return "APPROACHING", slope
        if slope > thr:
            return "MOVING_AWAY", slope
        return "STABLE", slope
    else:
        if slope > thr:
            return "APPROACHING", slope
        if slope < -thr:
            return "MOVING_AWAY", slope
        return "STABLE", slope


def update_grid_depth_mismatch(
    false_counts: Dict[str, Dict[str, int]],
    confusion: Dict[str, Dict[str, int]],
    grid_label: str,
    depth_label: str,
) -> None:
    if depth_label == "UNK":
        return
    if grid_label in confusion and depth_label in confusion[grid_label]:
        confusion[grid_label][depth_label] += 1
    if grid_label == "CLOSE" and depth_label != "CLOSE":
        false_counts["false_close"][depth_label] += 1
    elif grid_label == "MID" and depth_label != "MID":
        false_counts["false_mid"][depth_label] += 1
    elif grid_label == "FAR" and depth_label != "FAR":
        false_counts["false_far"][depth_label] += 1


def estimate_pseudo_3d_position(
    bbox: Tuple[float, float, float, float],
    W: int,
    H: int,
    dval: Optional[float],
    p30: Optional[float],
    p60: Optional[float],
    invert: bool,
) -> Tuple[float, float]:
    """
    Project an image-plane object bottom-center + depth value into an intuitive
    ego-centric 3D metric space (x_m lateral right-positive, z_m forward meters)
    for the real-time Three.js FSD Tactical World.
    """
    x1, y1, x2, y2 = bbox
    xc = 0.5 * (x1 + x2)
    yb = y2

    # Perspective ground distance estimate from image bottom y
    yb_norm = float(np.clip((yb - 0.32 * H) / max(1.0, 0.68 * H), 0.02, 1.0))
    z_geom = 3.2 + (1.0 - yb_norm) ** 1.45 * 36.0

    # Fuse monocular depth percentile placement when available
    if dval is not None and p30 is not None and p60 is not None and abs(p60 - p30) > 1e-4:
        span = p60 - p30
        if invert:
            # bigger depth = closer
            rel = float(np.clip((dval - (p30 - 0.8 * span)) / max(1e-4, 2.6 * span), 0.0, 1.0))
            z_depth = 3.0 + (1.0 - rel) * 34.0
        else:
            rel = float(np.clip((dval - (p30 - 0.8 * span)) / max(1e-4, 2.6 * span), 0.0, 1.0))
            z_depth = 3.0 + rel * 34.0
        z_m = 0.55 * z_depth + 0.45 * z_geom
    else:
        z_m = z_geom

    # Horizontal perspective unprojection (approx 68 deg horizontal FOV)
    u_norm = (xc - 0.5 * W) / max(1.0, 0.5 * W)
    half_width_at_z = z_m * 0.58
    x_m = float(np.clip(u_norm * half_width_at_z, -14.0, 14.0))
    return round(x_m, 2), round(float(np.clip(z_m, 2.5, 42.0)), 2)


def compute_situation_assessment(
    ped_tracks: Sequence[PersonTrack],
    veh_tracks: Sequence[GenericTrack],
    sign_tracks: Sequence[GenericTrack],
    traffic_lights: Sequence[Dict[str, Any]],
    W: int,
    H: int,
    p30: Optional[float],
    p60: Optional[float],
    invert: bool,
    lateral_offset_m: float,
) -> Dict[str, Any]:
    """
    Fuses pedestrian intent, depth proximity, vehicle approaching velocity,
    and traffic light state into a 0-100 ADAS Threat Index, alert level,
    risk reasons, and 3D world agent coordinates.
    """
    max_risk = 0.0
    reasons: List[str] = []
    agents_3d: List[Dict[str, Any]] = []

    # Pedestrians (highest priority vulnerable road users)
    for tr in ped_tracks:
        risk = 8.0
        dist_eff = tr.last_dist_depth if tr.last_dist_depth != "UNK" else tr.last_dist_grid
        in_front = tr.last_side == "FRONT"
        crossing = tr.last_intent in ("CROSS_L2R", "CROSS_R2L")

        x_m, z_m = estimate_pseudo_3d_position(tr.bbox, W, H, tr.last_depth_val, p30, p60, invert)
        cx, cy, vx, vy = tr.state_vector
        box_h_frac = (tr.bbox[3] - tr.bbox[1]) / max(1.0, float(H))

        # Distance urgency
        if dist_eff == "CLOSE" or tr.last_dist_grid == "CLOSE" or box_h_frac > 0.42:
            risk += 48.0
        elif dist_eff == "MID" or tr.last_dist_grid == "MID":
            risk += 24.0

        # Corridor urgency
        if in_front or abs(x_m) < 2.2:
            risk += 32.0
        elif abs(x_m) < 4.0:
            risk += 12.0

        # Crossing motion urgency
        if crossing:
            risk += 22.0

        # Moving toward center of ego lane?
        if (x_m < -0.5 and vx > 1.8) or (x_m > 0.5 and vx < -1.8):
            risk += 16.0

        risk = float(np.clip(risk, 0.0, 100.0))
        tr.risk_score = risk
        if risk > max_risk:
            max_risk = risk

        if risk >= 75.0:
            reasons.append(
                f"CRITICAL: Pedestrian #{tr.display_id} in {tr.last_side} corridor ({dist_eff}, {tr.last_intent})"
            )
        elif risk >= 52.0:
            reasons.append(
                f"CAUTION: Pedestrian #{tr.display_id} {tr.last_intent} ({tr.last_side}, {dist_eff})"
            )

        # Map image velocity (px/frame) into approximate m/s for 3D velocity arrow
        vx_mps = float(np.clip((vx / max(1.0, float(W))) * z_m * 16.0, -6.0, 6.0))
        vz_mps = float(np.clip(-(vy / max(1.0, float(H))) * z_m * 8.0, -4.0, 4.0))

        agents_3d.append(
            {
                "id": f"P{tr.display_id}",
                "numericId": tr.display_id,
                "kind": "person",
                "label": "pedestrian",
                "x": x_m,
                "z": z_m,
                "vx": round(vx_mps, 2),
                "vz": round(vz_mps, 2),
                "dist": dist_eff,
                "side": tr.last_side,
                "intent": tr.last_intent,
                "risk": round(risk, 1),
                "missed": tr.missed,
            }
        )

    # Vehicles
    for tr in veh_tracks:
        risk = 5.0
        x_m, z_m = estimate_pseudo_3d_position(tr.bbox, W, H, tr.last_depth_val, p30, p60, invert)
        dist_eff = tr.last_dist_depth if tr.last_dist_depth != "UNK" else classify_distance_far_mid_close(tr.bbox[3], H)
        in_front = abs(x_m) < 2.5

        if dist_eff == "CLOSE":
            risk += 34.0
        elif dist_eff == "MID":
            risk += 16.0

        if in_front:
            risk += 20.0

        if tr.intent == "APPROACHING":
            risk += 28.0

        risk = float(np.clip(risk, 0.0, 96.0))
        tr.risk_score = risk
        if risk > max_risk:
            max_risk = risk

        if risk >= 68.0:
            reasons.append(f"VEHICLE: {tr.label.upper()} #{tr.display_id} {tr.intent} ({dist_eff})")

        cx, cy, vx, vy = tr.state_vector
        vx_mps = float(np.clip((vx / max(1.0, float(W))) * z_m * 14.0, -10.0, 10.0))
        vz_mps = -4.5 if tr.intent == "APPROACHING" else (3.5 if tr.intent == "MOVING_AWAY" else 0.0)

        agents_3d.append(
            {
                "id": f"V{tr.display_id}",
                "numericId": tr.display_id,
                "kind": "vehicle",
                "label": tr.label,
                "x": x_m,
                "z": z_m,
                "vx": round(vx_mps, 2),
                "vz": round(vz_mps, 2),
                "dist": dist_eff,
                "side": tr.last_side,
                "intent": tr.intent,
                "risk": round(risk, 1),
                "missed": tr.missed,
            }
        )

    # Traffic lights
    red_light_active = False
    for idx, tl in enumerate(traffic_lights):
        state = tl.get("state", "UNKNOWN")
        if state == "RED":
            red_light_active = True
            max_risk = max(max_risk, 56.0)
        x_m, z_m = estimate_pseudo_3d_position(tuple(tl["bbox"]), W, H, None, p30, p60, invert)
        agents_3d.append(
            {
                "id": f"TL{idx + 1}",
                "numericId": idx + 1,
                "kind": "traffic_light",
                "label": state,
                "x": x_m,
                "z": min(32.0, max(12.0, z_m)),
                "vx": 0.0,
                "vz": 0.0,
                "dist": "MID",
                "side": "FRONT",
                "intent": state,
                "risk": 56.0 if state == "RED" else (28.0 if state == "YELLOW" else 5.0),
                "missed": 0,
            }
        )

    if red_light_active:
        reasons.append("SIGNAL: RED Traffic Light detected ahead — prepare to stop")

    # Signs
    for tr in sign_tracks:
        nice = pretty_sign_label(tr.label)
        x_m, z_m = estimate_pseudo_3d_position(tr.bbox, W, H, tr.last_depth_val, p30, p60, invert)
        if nice in ("STOP", "NO ENTRY"):
            max_risk = max(max_risk, 44.0)
            reasons.append(f"SIGN: {nice} detected on roadside")
        agents_3d.append(
            {
                "id": f"S{tr.display_id}",
                "numericId": tr.display_id,
                "kind": "sign",
                "label": nice,
                "x": x_m,
                "z": min(34.0, max(8.0, z_m)),
                "vx": 0.0,
                "vz": 0.0,
                "dist": tr.last_dist_depth,
                "side": tr.last_side,
                "intent": nice,
                "risk": 40.0 if nice in ("STOP", "NO ENTRY") else 10.0,
                "missed": tr.missed,
            }
        )

    # Lane departure gentle advisory
    if abs(lateral_offset_m) > 0.75:
        reasons.append(
            f"LDW: Lane offset {lateral_offset_m:+.2f} m ({'RIGHT' if lateral_offset_m > 0 else 'LEFT'} drift)"
        )
        max_risk = max(max_risk, 32.0)

    if max_risk >= 78.0:
        level = "CRITICAL_AEB"
        action = "AEB ENGAGE — EMERGENCY BRAKE"
    elif max_risk >= 55.0:
        level = "WARNING"
        action = "COLLISION WARNING — DECELERATE"
    elif max_risk >= 30.0:
        level = "ADVISORY"
        action = "CAUTION — MONITOR CORRIDOR"
    else:
        level = "NOMINAL"
        action = "NOMINAL CRUISE — PATH CLEAR"

    return {
        "threat_score": round(max_risk, 1),
        "alert_level": level,
        "recommended_action": action,
        "reasons": reasons[:5],
        "agents_3d": agents_3d,
    }
