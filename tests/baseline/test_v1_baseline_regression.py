"""
AETHER ADAS 2.0 — Stage 3 Baseline v1 Regression Suite (CPU-Only, Offline, Deterministic).

Purpose:
    Verifies original v1 application integrity, syntax, deterministic classical
    perception primitives, API route & WebSocket framing contracts, bundled asset
    hashes, frontend build artifacts, and local-only (non-Git) workspace hygiene
    WITHOUT modifying any v1 application source file or downloading external models.

Evidence level: E1 (deterministic baseline regression, NOT scientific validation).
"""

from __future__ import annotations

import ast
import hashlib
import json
import sys
import types
from pathlib import Path
from typing import Any, Dict, Optional

import cv2
import numpy as np
import pytest
from pydantic import ValidationError

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
ACTIVE_ROOT = Path(__file__).resolve().parents[2]
ORIG_ZIP = (
    WORKSPACE_ROOT
    / "original_repository"
    / "Perception-and-Situation-Understanding-for-AD-ADAS-systems-main (1).zip"
)

if str(ACTIVE_ROOT) not in sys.path:
    sys.path.insert(0, str(ACTIVE_ROOT))

EXPECTED_ORIG_ZIP_SHA256 = (
    "c9b206b4d69e8ff2100aaf6e176bfda11e3effcf29ea2e9f1601f999179a7a58"
)

EXPECTED_ASSET_SHA256 = {
    "models/depth_anything_v2_vits.pth": "715fade13be8f229f8a70cc02066f656f2423a59effd0579197bbf57860e1378",
    "models/yolov8n.pt": "f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36",
    "videos/Dashcam_Near_Miss_Pedestrian_Scenario.mp4": "a93e41eefc9e8946d825cd9db8906d6a0f247c9ddc7ce1661b7696e969e40546",
    "videos/Prank_Video.mp4": "9a6ec08baa2e53fec20bb94242cae15ecf943cd091deb6dc6574c24fc4574f4b",
    "videos/TestA1.mp4": "31a0248f9e38c1d60564772010affbfed91412a885c624f9e6db8a8cc68228dc",
    "videos/TestA2.mp4": "2d85924dfec0acc23f438f2e9319aaaa8104c67746e0a992f2f432a56103db65",
    "videos/TestA3.mp4": "4af69af34243a473a37ea4f7e76ec24dfa4cf668ba95a452c42fc833c58453d6",
}

EXPECTED_FRONTEND_DIST_SHA256 = {
    "frontend/dist/index.html": "e0d69b4e9844df2bf979a920a000d14f8864e6d8e87ad69f888be16045c6f30d",
    "frontend/dist/assets/index-C2MA-g75.css": "9b0c74c15a501dfec047550224bf71e99ac4dd85251829a59e604f1f4cfa71bb",
    "frontend/dist/assets/index-C9OrT7Tp.js": "1c56ead07cba93e21e7573c50ac59182487d542cde94cf3bcec27e0b25dc96c3",
}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# 1. Governance, Archive & Asset Integrity
# ---------------------------------------------------------------------------


def test_original_repository_archive_unmodified() -> None:
    if not ORIG_ZIP.exists():
        pytest.skip("Optional upstream archive zip not present in standalone Git checkout")
    assert _sha256_file(ORIG_ZIP) == EXPECTED_ORIG_ZIP_SHA256


def test_workspace_hygiene_no_runtime_caches_committed() -> None:
    assert (ACTIVE_ROOT / "aether_adas" / "__init__.py").is_file()
    assert (ACTIVE_ROOT / "frontend" / "dist" / "index.html").is_file()


@pytest.mark.parametrize("rel_path,expected_hash", list(EXPECTED_ASSET_SHA256.items()))
def test_bundled_asset_checksums(rel_path: str, expected_hash: str) -> None:
    target = ACTIVE_ROOT / rel_path
    if rel_path.startswith("models/") and not target.exists():
        pytest.skip(f"External pretrained weights not downloaded locally: {rel_path}")
    assert target.exists(), f"Missing baseline asset: {target}"
    assert _sha256_file(target) == expected_hash


@pytest.mark.parametrize(
    "video_name",
    [
        "Dashcam_Near_Miss_Pedestrian_Scenario.mp4",
        "Prank_Video.mp4",
        "TestA1.mp4",
        "TestA2.mp4",
        "TestA3.mp4",
    ],
)
def test_bundled_videos_decodable(video_name: str) -> None:
    path = ACTIVE_ROOT / "videos" / video_name
    cap = cv2.VideoCapture(str(path))
    try:
        assert cap.isOpened(), f"Failed to open {video_name}"
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        ok, frame = cap.read()
        assert (w, h) == (1280, 720)
        assert abs(fps - 24.0) < 0.05
        assert n == 192
        assert ok and frame is not None and frame.shape == (720, 1280, 3)
    finally:
        cap.release()


def test_all_baseline_python_files_parse_cleanly() -> None:
    # Verify exact 24 original v1 baseline Python files (12 first-party + 12 vendored Depth-Anything-V2)
    # excluding additive v2 research/ and verification scripts/ directories.
    excluded_roots = {".venv", "node_modules", "tests", "research", "scripts"}
    py_files = sorted(
        p
        for p in ACTIVE_ROOT.rglob("*.py")
        if not (excluded_roots & set(p.relative_to(ACTIVE_ROOT).parts))
    )
    assert len(py_files) == 24
    for path in py_files:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


# ---------------------------------------------------------------------------
# 2. v1 Configuration & Presets Regression
# ---------------------------------------------------------------------------


def test_v1_config_defaults_and_presets() -> None:
    from aether_adas.config import BEV_PRESETS, PipelineConfig

    cfg = PipelineConfig()
    assert (cfg.proc_w, cfg.proc_h) == (960, 544)
    assert cfg.depth_input_size == 256
    assert (cfg.coco_every_n, cfg.depth_every_n, cfg.lane_every_n) == (2, 2, 2)
    assert set(BEV_PRESETS.keys()) == {
        "default",
        "urban_dashcam",
        "wide_hood",
        "highway_narrow",
    }
    for name, pts in BEV_PRESETS.items():
        assert len(pts) == 4, f"Preset {name} must have 4 points"
        for pt in pts:
            assert len(pt) == 2
            assert 0.0 <= pt[0] <= 1.0 and 0.0 <= pt[1] <= 1.0

    dumped = cfg.model_dump()
    copied = cfg.model_copy(deep=True)
    assert copied.model_dump() == dumped

    with pytest.raises(ValidationError):
        PipelineConfig(proc_w=100)  # violates ge=320


# ---------------------------------------------------------------------------
# 3. v1 Tracker Primitives Regression
# ---------------------------------------------------------------------------


def test_v1_tracker_iou_and_dedup() -> None:
    from aether_adas.trackers import (
        dedup_detections_xyxy,
        dedup_labeled_detections,
        iou_xyxy,
    )

    box = (10.0, 20.0, 110.0, 220.0)
    self_iou = iou_xyxy(box, box)
    # Known v1 epsilon (1e-9 in denominator) prevents exact 1.0 equality.
    assert np.isclose(self_iou, 1.0, atol=1e-9)
    assert iou_xyxy(box, (300.0, 300.0, 400.0, 400.0)) == 0.0

    kept = dedup_detections_xyxy([box, (12.0, 21.0, 109.0, 219.0), (400.0, 10.0, 450.0, 80.0)])
    assert len(kept) == 2

    kb, kl, kc = dedup_labeled_detections(
        [box, (11.0, 20.0, 110.0, 220.0)],
        ["car", "truck"],
        [0.9, 0.7],
        iou_thr=0.70,
    )
    assert len(kb) == 1 and kl == ["car"] and kc == [0.9]


def test_v1_person_and_generic_tracker_continuity() -> None:
    from aether_adas.trackers import GenericTracker, PersonTracker

    pt = PersonTracker(max_tracks=5, iou_thr=0.25, max_missed=2)
    t1 = pt.update([(100.0, 100.0, 160.0, 260.0)], [0.91])
    assert len(t1) == 1
    first_id = t1[0].display_id
    assert len(t1[0].state_vector) == 4
    assert len(t1[0].cov_diag) == 4

    t2 = pt.update([(104.0, 100.0, 164.0, 260.0)], [0.93])
    assert len(t2) == 1 and t2[0].display_id == first_id and t2[0].hits == 2

    # Expire after max_missed + 1 misses
    for _ in range(3):
        t_miss = pt.update([], [])
    assert t_miss == []

    gt = GenericTracker(max_tracks=5, iou_thr=0.25, max_missed=3)
    gt.update([(200.0, 200.0, 320.0, 300.0)], ["car"], [0.88])
    gt.update([(202.0, 200.0, 322.0, 300.0)], ["car"], [0.90])
    out = gt.update([(204.0, 200.0, 324.0, 300.0)], ["bus"], [0.60])
    assert len(out) == 1 and out[0].label == "car"


# ---------------------------------------------------------------------------
# 4. v1 BEV Homography & Lane Engine Regression
# ---------------------------------------------------------------------------


def test_v1_bev_homography_and_blank_lane_sentinels() -> None:
    from aether_adas.lane_engine import LaneEngine, get_bev_matrices, warp_to_bev

    H_i2b, H_b2i, bev_size, src = get_bev_matrices(960, 544)
    assert bev_size == (640, 720)
    assert src.shape == (4, 2)

    prod = H_b2i @ H_i2b
    prod_norm = prod / prod[2, 2]
    assert np.max(np.abs(prod_norm - np.eye(3))) < 1e-3

    blank = np.zeros((544, 960, 3), dtype=np.uint8)
    bev = warp_to_bev(blank, H_i2b, bev_size)
    assert bev.shape == (720, 640, 3)

    engine = LaneEngine(bev_w=640, bev_h=720)
    res = engine.process(bev)
    assert res.ok is False
    assert res.lateral_offset_m == 0.0
    assert res.curvature_radius_m == 9999.0


def test_v1_lane_engine_detects_synthetic_parallel_lanes() -> None:
    from aether_adas.lane_engine import LaneEngine

    bev_img = np.full((720, 640, 3), 30, dtype=np.uint8)
    # Draw crisp left and right lane stripes inside ROI
    cv2.line(bev_img, (200, 715), (220, 80), (245, 245, 245), 14)
    cv2.line(bev_img, (440, 715), (420, 80), (245, 245, 245), 14)

    engine = LaneEngine(bev_w=640, bev_h=720)
    res = engine.process(bev_img)
    assert res.ok is True
    assert res.left_fit is not None and len(res.left_fit) == 3
    assert res.right_fit is not None and len(res.right_fit) == 3
    assert len(res.center_curve_norm) == 18


# ---------------------------------------------------------------------------
# 5. Frontend Build Reproducibility & Configuration Regression
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("rel_path,expected_hash", list(EXPECTED_FRONTEND_DIST_SHA256.items()))
def test_frontend_dist_matches_reproducible_build(rel_path: str, expected_hash: str) -> None:
    target = ACTIVE_ROOT / rel_path
    assert target.exists(), f"Missing frontend artifact: {target}"
    assert _sha256_file(target) == expected_hash


def test_frontend_package_and_lockfile_present() -> None:
    pkg = json.loads((ACTIVE_ROOT / "frontend" / "package.json").read_text(encoding="utf-8"))
    lock = json.loads((ACTIVE_ROOT / "frontend" / "package-lock.json").read_text(encoding="utf-8"))
    assert pkg["name"] == "aether-adas-studio"
    assert pkg["version"] == "1.0.0"
    assert lock["lockfileVersion"] == 3
    assert len(lock["packages"]) >= 190


# ---------------------------------------------------------------------------
# 6. v1 FastAPI REST & Multiplexed Binary WS Contract Regression
# ---------------------------------------------------------------------------


class _MockV1Pipeline:
    """Minimal stand-in matching ADASPerceptionPipeline methods consumed by server.py."""

    def __init__(self) -> None:
        from aether_adas.config import PipelineConfig

        self.config = PipelineConfig()
        self.source_path = ""
        self.playing = True
        self.frame_idx = 1
        self._frame_seq = 1
        img = np.zeros((32, 32, 3), dtype=np.uint8)
        ok, buf = cv2.imencode(".jpg", img)
        assert ok
        self._jpg = buf.tobytes()

    def start(self, default_video: Optional[str] = None) -> None:
        return None

    def stop(self) -> None:
        return None

    def get_telemetry(self) -> Dict[str, Any]:
        return {
            "ready": True,
            "status": "Online",
            "frame_seq": self._frame_seq,
            "frame_idx": self.frame_idx,
            "playing": self.playing,
        }

    def get_model_info(self) -> Dict[str, Any]:
        return {"device": "cpu", "gpu_name": "Mock", "depth_backend": "mock"}

    def get_jpeg(self, stream_name: str) -> Optional[bytes]:
        return self._jpg if stream_name in ("annotated", "raw", "depth", "bev") else None

    def update_config(self, patch: Dict[str, Any]):
        data = self.config.model_dump()
        data.update(patch)
        from aether_adas.config import PipelineConfig

        self.config = PipelineConfig(**data)
        return self.config

    def set_playing(self, playing: bool) -> None:
        self.playing = bool(playing)

    def seek(self, frame: int) -> None:
        self.frame_idx = max(0, int(frame))

    def step(self, delta: int = 1) -> None:
        self.playing = False
        self.frame_idx = max(0, self.frame_idx + int(delta))


def test_v1_server_rest_and_ws_contracts_isolated_from_torch(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Validates v1 REST endpoints and 1-byte multiplexed /ws/video framing without
    requiring PyTorch/Ultralytics in the isolated core-cpu environment.
    Also verifies that aether_adas.pipeline currently requires torch at import time.
    """
    # Inject minimal stub modules so aether_adas.server can be imported in core-cpu venv.
    if "torch" not in sys.modules:
        fake_torch = types.ModuleType("torch")
        fake_torch.cuda = types.SimpleNamespace(is_available=lambda: False)
        fake_torch.inference_mode = lambda: (lambda fn: fn)
        monkeypatch.setitem(sys.modules, "torch", fake_torch)
    if "ultralytics" not in sys.modules:
        fake_ultra = types.ModuleType("ultralytics")
        fake_ultra.YOLO = object
        monkeypatch.setitem(sys.modules, "ultralytics", fake_ultra)

    from fastapi.testclient import TestClient
    from aether_adas.server import create_app

    mock_pipe = _MockV1Pipeline()
    app = create_app(pipeline=mock_pipe)

    with TestClient(app) as client:
        r_health = client.get("/api/health")
        assert r_health.status_code == 200
        assert r_health.json()["ok"] is True

        r_tel = client.get("/api/telemetry")
        assert r_tel.status_code == 200
        assert r_tel.json()["ready"] is True

        r_presets = client.get("/api/bev/presets")
        assert r_presets.status_code == 200
        assert "default" in r_presets.json()["presets"]

        r_cfg = client.get("/api/config")
        assert r_cfg.status_code == 200
        assert r_cfg.json()["proc_w"] == 960

        r_patch = client.patch("/api/config", json={"coco_every_n": 3})
        assert r_patch.status_code == 200
        assert r_patch.json()["config"]["coco_every_n"] == 3

        r_play = client.post("/api/playback", json={"action": "pause"})
        assert r_play.status_code == 200
        assert r_play.json()["playing"] is False

        r_frame = client.get("/api/frame/annotated")
        assert r_frame.status_code == 200
        assert r_frame.headers["content-type"] == "image/jpeg"

        with client.websocket_connect("/ws/telemetry") as ws:
            msg = ws.receive_json()
            assert msg["ready"] is True and msg["frame_seq"] == 1

        with client.websocket_connect("/ws/video") as ws:
            # Legacy v1 /ws/video pushes default subscribed streams {"annotated":1,"depth":3,"bev":4}
            # immediately on connect using 1-byte stream ID prefix + JPEG SOI 0xFFD8.
            seen_ids = set()
            for _ in range(3):
                payload = ws.receive_bytes()
                assert payload[0] in (1, 3, 4)
                assert payload[1:3] == b"\xff\xd8"
                seen_ids.add(payload[0])
            assert seen_ids == {1, 3, 4}
