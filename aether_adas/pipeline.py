from __future__ import annotations

import csv
import json
import threading
import time
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import torch

from .config import BEV_PRESETS, OUTPUT_DIR, VIDEOS_DIR, PipelineConfig
from .depth_engine import (
    DepthEngine,
    auto_invert_depth_for_people,
    compute_road_depth_histogram,
    depth_label_from_value,
    depth_to_colormap_stable,
    extract_depth_relief_grid,
    robust_bbox_depth,
    segment_road_region,
    update_depth_thresholds,
)
from .detectors import (
    VEHICLE_CLASSES,
    ObjectAndSignDetector,
    pretty_sign_label,
    traffic_light_state_from_bbox,
)
from .lane_engine import LaneEngine, LaneResult, get_bev_matrices, warp_to_bev
from .renderer import MultiVideoExporter, render_annotated_frame
from .situation_engine import (
    classify_distance_far_mid_close,
    classify_side_grid,
    compute_situation_assessment,
    infer_approach_intent,
    infer_ped_intent,
    update_grid_depth_mismatch,
)
from .trackers import (
    BBox,
    GenericTracker,
    PersonTracker,
    dedup_detections_xyxy,
    dedup_labeled_detections,
    dedup_tracks_by_iou,
    majority,
)


class ADASPerceptionPipeline:
    """
    Real-time GPU-accelerated AD/ADAS perception engine running in a dedicated
    worker thread with non-blocking frame buffers, telemetry snapshots, seek/step,
    live hyperparameter hot-swapping, BEV calibration, and multi-video recording.
    """

    def __init__(self) -> None:
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.gpu_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU Mode"
        self.config = PipelineConfig()

        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._worker: Optional[threading.Thread] = None
        self._ready = False
        self._init_status = "Booting ADAS Perception Core..."

        # Models (loaded in background warmup or explicit initialize())
        self.depth_engine: Optional[DepthEngine] = None
        self.detector: Optional[ObjectAndSignDetector] = None
        self.lane_engine = LaneEngine(bev_w=640, bev_h=720)

        # Capture state
        self._cap: Optional[cv2.VideoCapture] = None
        self.source_mode: str = "file"  # "file" or "webcam"
        self.source_path: str = ""
        self.source_name: str = "No Source"
        self.source_fps: float = 24.0
        self.total_frames: int = 0
        self.frame_idx: int = 0
        self.playing: bool = True
        self._pending_seek: Optional[int] = None
        self._pending_step: int = 0
        self._source_reload_request: Optional[Tuple[str, Any]] = None

        # Trackers & stateful perception buffers
        self.person_tracker = PersonTracker(max_tracks=10, iou_thr=0.25, max_missed=15)
        self.sign_tracker = GenericTracker(max_tracks=12, iou_thr=0.25, max_missed=25)
        self.vehicle_tracker = GenericTracker(max_tracks=14, iou_thr=0.25, max_missed=25)

        self._last_coco_boxes: List[BBox] = []
        self._last_coco_labels: List[str] = []
        self._last_coco_confs: List[float] = []
        self._last_sign_boxes: List[BBox] = []
        self._last_sign_labels: List[str] = []
        self._last_sign_confs: List[float] = []
        self._last_depth_raw: Optional[np.ndarray] = None
        self._last_lane_result: Optional[LaneResult] = None
        self._depth_vis_state: Dict[str, Optional[float]] = {"lo": None, "hi": None}
        self._depth_thr_state: Dict[str, Optional[float]] = {"p30": None, "p60": None}
        self._inv_smooth: float = 1.0
        self._inv_locked: bool = False
        self._last_rho: float = 0.0
        self._last_rho_samples: int = 0

        self._false_counts: Dict[str, Dict[str, int]] = self._empty_false_counts()
        self._confusion: Dict[str, Dict[str, int]] = self._empty_confusion()
        self._total_compared: int = 0

        # Selected entity in UI for Kalman deep inspection
        self.selected_entity_id: Optional[str] = None

        # Timeline events & telemetry history
        self._events: List[Dict[str, Any]] = []
        self._telemetry_log: List[Dict[str, Any]] = []
        self._fps_history: deque[float] = deque(maxlen=40)
        self._threat_history: deque[float] = deque(maxlen=80)
        self._rho_history: deque[float] = deque(maxlen=60)

        # Latest encoded JPEG frame buffers for instant zero-copy streaming
        self._jpeg_annotated: Optional[bytes] = None
        self._jpeg_raw: Optional[bytes] = None
        self._jpeg_depth: Optional[bytes] = None
        self._jpeg_bev: Optional[bytes] = None
        self._last_annotated_bgr: Optional[np.ndarray] = None
        self._last_raw_bgr: Optional[np.ndarray] = None
        self._last_depth_bgr: Optional[np.ndarray] = None
        self._last_bev_bgr: Optional[np.ndarray] = None
        self._frame_seq: int = 0

        # Multi-video recording exporter
        self._exporter: Optional[MultiVideoExporter] = None
        self.is_recording: bool = False
        self._last_export_summary: Optional[Dict[str, Any]] = None

        # Latest telemetry payload
        self.latest_telemetry: Dict[str, Any] = {
            "ready": False,
            "status": self._init_status,
            "device": self.device,
            "gpu_name": self.gpu_name,
        }

    @staticmethod
    def _empty_false_counts() -> Dict[str, Dict[str, int]]:
        return {
            "false_close": {"FAR": 0, "MID": 0, "CLOSE": 0},
            "false_mid": {"FAR": 0, "MID": 0, "CLOSE": 0},
            "false_far": {"FAR": 0, "MID": 0, "CLOSE": 0},
        }

    @staticmethod
    def _empty_confusion() -> Dict[str, Dict[str, int]]:
        return {
            "CLOSE": {"CLOSE": 0, "MID": 0, "FAR": 0},
            "MID": {"CLOSE": 0, "MID": 0, "FAR": 0},
            "FAR": {"CLOSE": 0, "MID": 0, "FAR": 0},
        }

    def start(self, default_video: Optional[str] = None) -> None:
        if self._worker and self._worker.is_alive():
            return
        self._stop_event.clear()
        self._worker = threading.Thread(
            target=self._run_loop, args=(default_video,), daemon=True, name="AetherADASWorker"
        )
        self._worker.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._worker and self._worker.is_alive():
            self._worker.join(timeout=4.0)
        with self._lock:
            if self._exporter is not None:
                self._exporter.close()
                self._exporter = None
                self.is_recording = False
            if self._cap is not None:
                self._cap.release()
                self._cap = None

    def _reset_temporal_state(self) -> None:
        self.person_tracker.reset()
        self.sign_tracker.reset()
        self.vehicle_tracker.reset()
        self.lane_engine.reset()
        self._last_coco_boxes, self._last_coco_labels, self._last_coco_confs = [], [], []
        self._last_sign_boxes, self._last_sign_labels, self._last_sign_confs = [], [], []
        self._last_depth_raw = None
        self._last_lane_result = None
        self._depth_vis_state = {"lo": None, "hi": None}
        self._depth_thr_state = {"p30": None, "p60": None}
        default_inv = self.depth_engine.default_invert if self.depth_engine else True
        self._inv_smooth = 1.0 if default_inv else 0.0
        self._inv_locked = False
        self._last_rho = 0.0
        self._last_rho_samples = 0
        self._false_counts = self._empty_false_counts()
        self._confusion = self._empty_confusion()
        self._total_compared = 0
        self._events = []
        self._telemetry_log = []
        self._threat_history.clear()
        self._rho_history.clear()

    def _open_capture(self, mode: str, target: Any) -> bool:
        if self._cap is not None:
            self._cap.release()
            self._cap = None

        if mode == "webcam":
            cam_idx = int(target)
            cap = cv2.VideoCapture(cam_idx, cv2.CAP_DSHOW)
            if not cap.isOpened():
                cap = cv2.VideoCapture(cam_idx)
            if not cap.isOpened():
                return False
            self._cap = cap
            self.source_mode = "webcam"
            self.source_path = f"webcam://{cam_idx}"
            self.source_name = f"Live Camera #{cam_idx}"
            self.source_fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
            self.total_frames = 0
            self.frame_idx = 0
            self._reset_temporal_state()
            return True

        p = Path(str(target))
        if not p.exists():
            return False
        cap = cv2.VideoCapture(str(p))
        if not cap.isOpened():
            return False
        self._cap = cap
        self.source_mode = "file"
        self.source_path = str(p)
        self.source_name = p.name
        fps = cap.get(cv2.CAP_PROP_FPS)
        self.source_fps = float(fps) if fps and fps > 1.0 else 24.0
        self.total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        self.frame_idx = 0
        self._reset_temporal_state()
        return True

    def load_video(self, path: str) -> bool:
        p = Path(path)
        if not p.exists():
            return False
        with self._lock:
            self._source_reload_request = ("file", str(p))
            self.playing = True
        return True

    def open_webcam(self, camera_index: int = 0) -> bool:
        with self._lock:
            self._source_reload_request = ("webcam", int(camera_index))
            self.playing = True
        return True

    def set_playing(self, playing: bool) -> None:
        with self._lock:
            self.playing = bool(playing)

    def seek(self, frame_number: int) -> None:
        with self._lock:
            self._pending_seek = max(0, int(frame_number))

    def step(self, delta: int = 1) -> None:
        with self._lock:
            self.playing = False
            self._pending_step = int(delta)

    def update_config(self, patch: Dict[str, Any]) -> PipelineConfig:
        with self._lock:
            data = self.config.model_dump()
            data.update(patch)
            new_cfg = PipelineConfig(**data)
            # If auto-invert lock reset requested
            if patch.get("depth_invert_mode") == "auto" and not new_cfg.invert_lock:
                self._inv_locked = False
            self.person_tracker.max_tracks = new_cfg.person_max_tracks
            self.person_tracker.iou_thr = new_cfg.track_iou_thr
            self.vehicle_tracker.max_tracks = new_cfg.vehicle_max_tracks
            self.vehicle_tracker.iou_thr = new_cfg.track_iou_thr
            self.sign_tracker.max_tracks = new_cfg.sign_max_tracks
            self.config = new_cfg
            # Force re-render if paused
            if not self.playing and self._last_raw_bgr is not None:
                self._pending_step = 0
            return self.config

    def reset_invert_lock(self) -> None:
        with self._lock:
            self._inv_locked = False
            default_inv = self.depth_engine.default_invert if self.depth_engine else True
            self._inv_smooth = 1.0 if default_inv else 0.0

    def reset_metrics(self) -> None:
        with self._lock:
            self._false_counts = self._empty_false_counts()
            self._confusion = self._empty_confusion()
            self._total_compared = 0

    def select_entity(self, entity_id: Optional[str]) -> None:
        with self._lock:
            self.selected_entity_id = entity_id

    def load_custom_model(self, kind: str, path: str) -> Dict[str, Any]:
        p = Path(path)
        if not p.exists():
            return {"ok": False, "error": f"File not found: {path}"}
        with self._lock:
            try:
                if kind == "coco" and self.detector is not None:
                    self.detector.load_coco(str(p))
                    self.config.coco_model_path = str(p)
                elif kind == "sign" and self.detector is not None:
                    self.detector.load_sign(str(p))
                    self.config.sign_model_path = str(p)
                elif kind == "depth" and self.depth_engine is not None:
                    self.depth_engine.load(ckpt_path=str(p))
                    self.config.depth_ckpt_path = str(p)
                else:
                    return {"ok": False, "error": f"Unknown model kind: {kind}"}
                return {"ok": True, "models": self.get_model_info()}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

    def start_recording(self) -> Dict[str, Any]:
        with self._lock:
            if self.is_recording:
                return {"ok": True, "recording": True}
            self._exporter = MultiVideoExporter(
                OUTPUT_DIR,
                fps=self.source_fps or 24.0,
                proc_size=(self.config.proc_w, self.config.proc_h),
                bev_size=(640, 720),
            )
            self.is_recording = True
            return {"ok": True, "recording": True, "run_ts": self._exporter.run_ts}

    def stop_recording(self) -> Dict[str, Any]:
        with self._lock:
            if not self.is_recording or self._exporter is None:
                return {"ok": True, "recording": False}
            summary = self._exporter.close()
            self._exporter = None
            self.is_recording = False
            self._last_export_summary = summary
            return {"ok": True, "recording": False, "summary": summary}

    def save_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            if self._last_annotated_bgr is None:
                return {"ok": False, "error": "No frame available yet."}
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            ann_path = OUTPUT_DIR / f"snapshot_annotated_{ts}.png"
            cv2.imwrite(str(ann_path), self._last_annotated_bgr)
            files = {"annotated": str(ann_path)}
            if self._last_depth_bgr is not None:
                d_path = OUTPUT_DIR / f"snapshot_depth_{ts}.png"
                cv2.imwrite(str(d_path), self._last_depth_bgr)
                files["depth"] = str(d_path)
            if self._last_bev_bgr is not None:
                b_path = OUTPUT_DIR / f"snapshot_bev_{ts}.png"
                cv2.imwrite(str(b_path), self._last_bev_bgr)
                files["bev"] = str(b_path)
            return {"ok": True, "files": files}

    def export_telemetry_report(self) -> Dict[str, Any]:
        with self._lock:
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            json_path = OUTPUT_DIR / f"aether_telemetry_{ts}.json"
            csv_path = OUTPUT_DIR / f"aether_telemetry_{ts}.csv"

            report = {
                "generated_at": datetime.now().isoformat(),
                "source": self.source_name,
                "device": self.gpu_name,
                "models": self.get_model_info(),
                "config": self.config.model_dump(),
                "grid_vs_depth_mismatch": self._false_counts,
                "grid_vs_depth_confusion": self._confusion,
                "total_compared": self._total_compared,
                "critical_events": self._events,
                "frames": self._telemetry_log,
            }
            json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

            fieldnames = [
                "frame",
                "fps",
                "threat_score",
                "alert_level",
                "pedestrians",
                "vehicles",
                "signs",
                "traffic_lights",
                "lane_ok",
                "lateral_offset_m",
                "curvature_radius_m",
                "p30",
                "p60",
                "rho",
                "depth_invert",
            ]
            with csv_path.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=fieldnames)
                writer.writeheader()
                for row in self._telemetry_log:
                    writer.writerow({k: row.get(k, "") for k in fieldnames})

            return {
                "ok": True,
                "json_path": str(json_path),
                "csv_path": str(csv_path),
                "frames_logged": len(self._telemetry_log),
            }

    def get_model_info(self) -> Dict[str, Any]:
        vram_mb = 0.0
        vram_total_mb = 0.0
        if torch.cuda.is_available():
            try:
                vram_mb = round(torch.cuda.memory_allocated(0) / (1024 * 1024), 1)
                vram_total_mb = round(
                    torch.cuda.get_device_properties(0).total_memory / (1024 * 1024), 1
                )
            except Exception:
                pass
        return {
            "device": self.device,
            "gpu_name": self.gpu_name,
            "vram_used_mb": vram_mb,
            "vram_total_mb": vram_total_mb,
            "depth_model": self.depth_engine.model_label if self.depth_engine else "Loading...",
            "depth_backend": self.depth_engine.backend if self.depth_engine else "loading",
            "coco_model": self.detector.coco_label if self.detector else "Loading...",
            "sign_model": self.detector.sign_label if self.detector else "Loading...",
            "has_custom_sign_model": bool(self.detector.has_custom_sign_model) if self.detector else False,
        }

    def get_jpeg(self, stream_name: str) -> Optional[bytes]:
        if stream_name == "annotated":
            return self._jpeg_annotated
        if stream_name == "raw":
            return self._jpeg_raw
        if stream_name == "depth":
            return self._jpeg_depth
        if stream_name == "bev":
            return self._jpeg_bev
        return None

    def get_telemetry(self) -> Dict[str, Any]:
        return self.latest_telemetry

    def _encode_jpeg(self, img_bgr: np.ndarray, quality: int = 82) -> bytes:
        ok, buf = cv2.imencode(".jpg", img_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
        return buf.tobytes() if ok else b""

    def _run_loop(self, default_video: Optional[str]) -> None:
        # 1. Load real GPU models
        self._init_status = f"Loading YOLOv8 on {self.gpu_name}..."
        self.latest_telemetry = {
            "ready": False,
            "status": self._init_status,
            "device": self.device,
            "gpu_name": self.gpu_name,
        }
        self.detector = ObjectAndSignDetector(device=self.device)

        self._init_status = f"Loading Depth Anything V2 Small on {self.gpu_name}..."
        self.latest_telemetry = {
            "ready": False,
            "status": self._init_status,
            "device": self.device,
            "gpu_name": self.gpu_name,
        }
        self.depth_engine = DepthEngine(device=self.device)

        # Open default video
        chosen = default_video
        if not chosen:
            vids = sorted(VIDEOS_DIR.glob("*.mp4"))
            preferred = VIDEOS_DIR / "Dashcam_Near_Miss_Pedestrian_Scenario.mp4"
            if preferred.exists():
                chosen = str(preferred)
            elif vids:
                chosen = str(vids[0])

        if chosen:
            self._open_capture("file", chosen)

        self._ready = True
        self._init_status = "Online"

        cached_frame0: Optional[np.ndarray] = None

        while not self._stop_event.is_set():
            loop_t0 = time.perf_counter()

            # Check pending source change
            with self._lock:
                req = self._source_reload_request
                self._source_reload_request = None
            if req is not None:
                self._open_capture(req[0], req[1])
                cached_frame0 = None

            if self._cap is None or not self._cap.isOpened():
                time.sleep(0.05)
                continue

            # Check seek / step / play state
            with self._lock:
                seek_to = self._pending_seek
                self._pending_seek = None
                step_delta = self._pending_step
                self._pending_step = 0
                is_playing = self.playing
                cfg = self.config.model_copy(deep=True)

            frame0: Optional[np.ndarray] = None
            need_process = False

            if seek_to is not None and self.source_mode == "file":
                target_f = max(0, min(max(0, self.total_frames - 1), seek_to))
                self._cap.set(cv2.CAP_PROP_POS_FRAMES, target_f)
                ok, f = self._cap.read()
                if ok and f is not None:
                    self._reset_temporal_state()
                    self.frame_idx = target_f + 1
                    frame0 = f
                    cached_frame0 = f
                    need_process = True
            elif step_delta != 0 and self.source_mode == "file":
                target_f = max(0, min(max(0, self.total_frames - 1), self.frame_idx - 1 + step_delta))
                self._cap.set(cv2.CAP_PROP_POS_FRAMES, target_f)
                ok, f = self._cap.read()
                if ok and f is not None:
                    if step_delta < 0:
                        self._reset_temporal_state()
                    self.frame_idx = target_f + 1
                    frame0 = f
                    cached_frame0 = f
                    need_process = True
            elif is_playing or cached_frame0 is None:
                ok, f = self._cap.read()
                if not ok or f is None:
                    if self.source_mode == "file" and cfg.loop_video and self.total_frames > 0:
                        self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        self._reset_temporal_state()
                        self.frame_idx = 0
                        ok, f = self._cap.read()
                    else:
                        with self._lock:
                            self.playing = False
                        time.sleep(0.04)
                        continue
                if ok and f is not None:
                    self.frame_idx += 1
                    frame0 = f
                    cached_frame0 = f
                    need_process = True
            else:
                # Paused: gently re-render cached frame at ~6 Hz so live visual toggles/BEV drag update immediately!
                frame0 = cached_frame0
                self._process_frame(frame0, cfg, advance_temporal=False)
                time.sleep(0.12)
                continue

            if need_process and frame0 is not None:
                self._process_frame(frame0, cfg, advance_temporal=True)

            # FPS cap
            elapsed = time.perf_counter() - loop_t0
            if cfg.max_fps_cap > 0:
                target_dt = 1.0 / float(cfg.max_fps_cap)
                if elapsed < target_dt:
                    time.sleep(target_dt - elapsed)

    def _process_frame(self, frame0: np.ndarray, cfg: PipelineConfig, advance_temporal: bool) -> None:
        t_frame0 = time.perf_counter()
        proc_w, proc_h = cfg.proc_w, cfg.proc_h
        frame = cv2.resize(frame0, (proc_w, proc_h), interpolation=cv2.INTER_LINEAR)

        # 1. Road Segmentation
        t0 = time.perf_counter()
        if cfg.enable_road_seg:
            _, road_mask = segment_road_region(frame)
        else:
            road_mask = np.zeros((proc_h, proc_w), dtype=bool)
            road_mask[int(0.55 * proc_h) :, :] = True
        ms_road = (time.perf_counter() - t0) * 1000.0

        # 2. Monocular Depth (Depth Anything V2)
        t0 = time.perf_counter()
        if cfg.enable_depth and self.depth_engine is not None:
            if self._last_depth_raw is None or (advance_temporal and self.frame_idx % cfg.depth_every_n == 0):
                depth_raw = self.depth_engine.infer(
                    frame, input_size=cfg.depth_input_size, use_fp16=cfg.use_fp16
                )
                self._last_depth_raw = depth_raw
            else:
                depth_raw = self._last_depth_raw
        else:
            depth_raw = self._last_depth_raw
            if depth_raw is None:
                depth_raw = np.linspace(0.0, 1.0, proc_h, dtype=np.float32)[:, None].repeat(proc_w, axis=1)

        p30, p60 = update_depth_thresholds(depth_raw, road_mask, self._depth_thr_state, ema=0.92)
        depth_color, depth_norm = depth_to_colormap_stable(
            depth_raw, self._depth_vis_state, ema=0.92, colormap_name=cfg.depth_colormap
        )
        if depth_color.shape[:2] != (proc_h, proc_w):
            depth_color = cv2.resize(depth_color, (proc_w, proc_h), interpolation=cv2.INTER_LINEAR)
        ms_depth = (time.perf_counter() - t0) * 1000.0

        # 3. Object Detection (YOLOv8 CUDA)
        t0 = time.perf_counter()
        if (
            self.detector is not None
            and (
                not self._last_coco_boxes
                or (advance_temporal and (self.frame_idx % cfg.coco_every_n == 0 or self.frame_idx <= 2))
            )
        ):
            nb, nl, nc = self.detector.detect_coco(frame, conf=cfg.coco_conf, iou=cfg.coco_iou)
            self._last_coco_boxes, self._last_coco_labels, self._last_coco_confs = nb, nl, nc
        coco_boxes = self._last_coco_boxes
        coco_labels = self._last_coco_labels
        coco_confs = self._last_coco_confs
        ms_yolo = (time.perf_counter() - t0) * 1000.0

        # 4. Traffic Light HSV State Classification
        tl_raw_boxes = [b for b, lab in zip(coco_boxes, coco_labels) if lab == "traffic light"]
        tl_boxes = dedup_detections_xyxy(tl_raw_boxes, iou_thr=0.60)
        traffic_lights: List[Dict[str, Any]] = []
        for idx, b in enumerate(tl_boxes):
            st, scores = traffic_light_state_from_bbox(frame, b)
            traffic_lights.append(
                {
                    "id": f"TL{idx + 1}",
                    "bbox": [round(v, 1) for v in b],
                    "state": st,
                    "scores": scores,
                }
            )

        # 5. BEV Homography + Hough + Sliding Window Lane Detection
        t0 = time.perf_counter()
        H_img2bev, H_bev2img, bev_size, _ = get_bev_matrices(
            proc_w, proc_h, src_norm=cfg.bev_src_points, bevW=640, bevH=720
        )
        bev_raw = warp_to_bev(frame, H_img2bev, bev_size)
        if cfg.enable_lanes and (
            self._last_lane_result is None
            or not advance_temporal
            or (self.frame_idx % cfg.lane_every_n == 0)
        ):
            lane_res = self.lane_engine.process(
                bev_raw, draw_windows=cfg.lane_debug_windows, lane_alpha=cfg.lane_alpha
            )
            self._last_lane_result = lane_res
        elif self._last_lane_result is not None:
            lane_res = self._last_lane_result
        else:
            lane_res = self.lane_engine.process(bev_raw, draw_windows=cfg.lane_debug_windows, lane_alpha=cfg.lane_alpha)
            self._last_lane_result = lane_res
        ms_lane = (time.perf_counter() - t0) * 1000.0

        # Select BEV X-Ray visualization stage
        stage_map = {
            "composite": lane_res.bev_composite,
            "raw": lane_res.bev_raw,
            "edges": lane_res.edges_vis,
            "hough": lane_res.hough_vis,
            "windows": lane_res.windows_vis,
            "poly": lane_res.poly_overlay_bev,
        }
        bev_vis = stage_map.get(cfg.bev_xray_stage, lane_res.bev_composite)

        # 6. Traffic Signs Detection + Tracking
        t0 = time.perf_counter()
        if (
            self.detector is not None
            and cfg.show_signs
            and (
                not self._last_sign_boxes
                or (advance_temporal and (self.frame_idx % cfg.sign_every_n == 0 or self.frame_idx <= 2))
            )
        ):
            sb, sl, sc = self.detector.detect_signs(
                frame,
                coco_boxes,
                coco_labels,
                coco_confs,
                conf=cfg.sign_conf,
                iou=cfg.sign_iou,
                enable_classical_fallback=cfg.enable_classical_sign_fallback,
            )
            self._last_sign_boxes, self._last_sign_labels, self._last_sign_confs = sb, sl, sc

        if advance_temporal:
            s_dets, s_labs, s_confs = dedup_labeled_detections(
                self._last_sign_boxes, self._last_sign_labels, self._last_sign_confs, iou_thr=0.65
            )
            sign_tracks = self.sign_tracker.update(s_dets, s_labs, s_confs)

            # Vehicles (filter out ego-vehicle's own dashboard/hood if detected as giant bottom-edge car)
            v_b, v_l, v_c = [], [], []
            for b, lab, cf in zip(coco_boxes, coco_labels, coco_confs):
                if lab in VEHICLE_CLASSES:
                    bw = b[2] - b[0]
                    bh = b[3] - b[1]
                    is_ego_dash = (
                        lab == "car"
                        and bw > 0.50 * proc_w
                        and b[3] > 0.94 * proc_h
                        and bw > bh * 1.15
                    )
                    if is_ego_dash:
                        continue
                    v_b.append(b)
                    v_l.append(lab)
                    v_c.append(cf)
            v_b, v_l, v_c = dedup_labeled_detections(v_b, v_l, v_c, iou_thr=0.70)
            veh_tracks = self.vehicle_tracker.update(v_b, v_l, v_c)

            # Pedestrians
            p_b, p_c = [], []
            for b, lab, cf in zip(coco_boxes, coco_labels, coco_confs):
                if lab == "person":
                    p_b.append(b)
                    p_c.append(cf)
            p_b, _, p_c = dedup_labeled_detections(p_b, ["person"] * len(p_b), p_c, iou_thr=0.70)
            ped_tracks = self.person_tracker.update(p_b, p_c)
            ped_tracks = dedup_tracks_by_iou(ped_tracks, iou_thr=0.65)
            self.person_tracker.tracks = ped_tracks
            dbg_person_dets = len(p_b)
        else:
            sign_tracks = self.sign_tracker.tracks
            veh_tracks = self.vehicle_tracker.tracks
            ped_tracks = self.person_tracker.tracks
            dbg_person_dets = len(ped_tracks)

        # 7. Auto-Invert Depth Correlation + Object Depth/Intent Reasoning
        y_split = int(0.45 * proc_h)
        van_x = proc_w // 2
        base_left_x = int(0.05 * proc_w)
        base_right_x = int(0.95 * proc_w)

        ped_depth_pairs: List[Tuple[float, Optional[float]]] = []
        for tr in ped_tracks:
            dval = robust_bbox_depth(depth_raw, tr.bbox, proc_h, proc_w)
            ped_depth_pairs.append((tr.bbox[3], dval))
        # Also include vehicles to stabilize correlation when few pedestrians exist
        corr_pairs = list(ped_depth_pairs)
        for tr in veh_tracks:
            dval = robust_bbox_depth(depth_raw, tr.bbox, proc_h, proc_w)
            corr_pairs.append((tr.bbox[3], dval))

        default_inv = self.depth_engine.default_invert if self.depth_engine else True
        inv_est, rho_val, rho_n = auto_invert_depth_for_people(corr_pairs, default_invert=default_inv)
        self._last_rho = rho_val
        self._last_rho_samples = rho_n
        if advance_temporal:
            self._rho_history.append(round(rho_val, 3))
            if cfg.invert_lock and not self._inv_locked:
                self._inv_smooth = cfg.invert_ema * self._inv_smooth + (1.0 - cfg.invert_ema) * (
                    1.0 if inv_est else 0.0
                )
                if self.frame_idx >= cfg.invert_warmup_frames:
                    self._inv_locked = True
            elif not self._inv_locked:
                self._inv_smooth = cfg.invert_ema * self._inv_smooth + (1.0 - cfg.invert_ema) * (
                    1.0 if inv_est else 0.0
                )

        if cfg.depth_invert_mode == "inverted":
            depth_invert_frame = True
        elif cfg.depth_invert_mode == "normal":
            depth_invert_frame = False
        else:
            depth_invert_frame = (
                (self._inv_smooth >= 0.5) if (self._inv_locked or self.frame_idx >= 10) else default_inv
            )

        # Update signs depth & side
        for tr in sign_tracks:
            xc = 0.5 * (tr.bbox[0] + tr.bbox[2])
            yb = tr.bbox[3]
            dval = robust_bbox_depth(depth_raw, tr.bbox, proc_h, proc_w)
            tr.last_depth_val = dval
            tr.last_dist_depth = depth_label_from_value(dval, p30, p60, invert=depth_invert_frame)
            tr.last_side = classify_side_grid(xc, yb, proc_w, proc_h, y_split, van_x, base_left_x, base_right_x)

        # Update vehicles depth & approach intent
        for tr in veh_tracks:
            xc = 0.5 * (tr.bbox[0] + tr.bbox[2])
            yb = tr.bbox[3]
            dval = robust_bbox_depth(depth_raw, tr.bbox, proc_h, proc_w)
            tr.last_depth_val = dval
            tr.last_dist_depth = depth_label_from_value(dval, p30, p60, invert=depth_invert_frame)
            tr.last_side = classify_side_grid(xc, yb, proc_w, proc_h, y_split, van_x, base_left_x, base_right_x)
            if advance_temporal:
                tr.depth_hist.append(dval)
            intent, slope = infer_approach_intent(list(tr.depth_hist), invert=depth_invert_frame, min_n=8, thr=0.025)
            tr.intent = intent
            tr.last_slope = slope

        # Update pedestrians intent + Grid vs Depth mismatch
        dbg_depth_valid = 0
        for tr in ped_tracks:
            xc = 0.5 * (tr.bbox[0] + tr.bbox[2])
            yb = tr.bbox[3]
            side = classify_side_grid(xc, yb, proc_w, proc_h, y_split, van_x, base_left_x, base_right_x)
            dist_grid = classify_distance_far_mid_close(yb, proc_h)
            tr.last_side = side
            tr.last_dist_grid = dist_grid

            if advance_temporal:
                tr.side_hist.append(side)
                tr.x_hist.append(float(xc))
                tr.y_hist.append(float(yb))

            if dist_grid in ("MID", "CLOSE"):
                tr.last_intent = infer_ped_intent(tr.side_hist, tr.x_hist, tr.y_hist, min_frames=8)
            else:
                tr.last_intent = "UNKNOWN"

            dval = robust_bbox_depth(depth_raw, tr.bbox, proc_h, proc_w)
            tr.last_depth_val = dval
            if advance_temporal:
                tr.depth_hist.append(dval)
            if dval is not None:
                dbg_depth_valid += 1

            dist_depth = depth_label_from_value(dval, p30, p60, invert=depth_invert_frame)
            tr.last_dist_depth = dist_depth

            if advance_temporal and dist_depth != "UNK":
                self._total_compared += 1
                update_grid_depth_mismatch(self._false_counts, self._confusion, dist_grid, dist_depth)

        # Situation Understanding & 3D World Projection
        situation = compute_situation_assessment(
            ped_tracks,
            veh_tracks,
            sign_tracks,
            traffic_lights,
            proc_w,
            proc_h,
            p30,
            p60,
            depth_invert_frame,
            lane_res.lateral_offset_m,
        )
        ms_track_reason = (time.perf_counter() - t0) * 1000.0

        # Record critical timeline events
        if advance_temporal:
            self._threat_history.append(situation["threat_score"])
            if situation["alert_level"] in ("CRITICAL_AEB", "WARNING"):
                # Deduplicate events within 12 frames
                if not self._events or (self.frame_idx - self._events[-1]["frame"] >= 12):
                    self._events.append(
                        {
                            "frame": self.frame_idx,
                            "level": situation["alert_level"],
                            "score": situation["threat_score"],
                            "summary": situation["reasons"][0]
                            if situation["reasons"]
                            else situation["recommended_action"],
                        }
                    )

        # 8. Render Annotated Feed
        t0 = time.perf_counter()
        with self._lock:
            sel_id = self.selected_entity_id

        annotated = render_annotated_frame(
            frame,
            cfg,
            road_mask,
            coco_boxes,
            lane_res,
            H_bev2img,
            ped_tracks,
            veh_tracks,
            sign_tracks,
            traffic_lights,
            sel_id,
            self._false_counts,
            self._total_compared,
            dbg_depth_valid,
            dbg_person_dets,
            depth_invert_frame,
            y_split,
            van_x,
            base_left_x,
            base_right_x,
        )
        ms_render = (time.perf_counter() - t0) * 1000.0

        # 9. Recording (Windows-safe AVI + MP4)
        with self._lock:
            if self.is_recording and self._exporter is not None and advance_temporal:
                rgb_depth = np.hstack([frame, depth_color])
                self._exporter.write(annotated, rgb_depth, lane_res.bev_composite)

        # 10. Encode JPEG buffers
        self._last_annotated_bgr = annotated
        self._last_raw_bgr = frame
        self._last_depth_bgr = depth_color
        self._last_bev_bgr = bev_vis

        self._jpeg_annotated = self._encode_jpeg(annotated, quality=84)
        self._jpeg_raw = self._encode_jpeg(frame, quality=80)
        self._jpeg_depth = self._encode_jpeg(depth_color, quality=78)
        self._jpeg_bev = self._encode_jpeg(bev_vis, quality=78)
        self._frame_seq += 1

        total_ms = (time.perf_counter() - t_frame0) * 1000.0
        inst_fps = 1000.0 / max(1.0, total_ms)
        if advance_temporal:
            self._fps_history.append(inst_fps)
        smooth_fps = float(np.mean(self._fps_history)) if self._fps_history else inst_fps

        # 11. Build rich live telemetry packet
        depth_hist = compute_road_depth_histogram(depth_raw, road_mask, p30, p60, bins=24)
        depth_relief = extract_depth_relief_grid(depth_norm, invert=depth_invert_frame, cols=28, rows=16)

        entities = self._serialize_entities(ped_tracks, veh_tracks, sign_tracks, traffic_lights)

        telemetry = {
            "ready": True,
            "status": "Online",
            "frame_seq": self._frame_seq,
            "frame_idx": self.frame_idx,
            "total_frames": self.total_frames,
            "source_mode": self.source_mode,
            "source_name": self.source_name,
            "source_fps": round(self.source_fps, 2),
            "playing": self.playing,
            "recording": self.is_recording,
            "recorded_frames": self._exporter.frames_written if self._exporter else 0,
            "proc_size": [proc_w, proc_h],
            "fps": round(smooth_fps, 1),
            "latency_ms": {
                "road": round(ms_road, 1),
                "depth": round(ms_depth, 1),
                "yolo": round(ms_yolo, 1),
                "lane": round(ms_lane, 1),
                "tracking": round(ms_track_reason, 1),
                "render": round(ms_render, 1),
                "total": round(total_ms, 1),
            },
            "models": self.get_model_info(),
            "situation": situation,
            "entities": entities,
            "counts": {
                "pedestrians": len(ped_tracks),
                "vehicles": len(veh_tracks),
                "signs": len(sign_tracks),
                "traffic_lights": len(traffic_lights),
            },
            "depth": {
                "p30": round(p30, 3),
                "p60": round(p60, 3),
                "invert": bool(depth_invert_frame),
                "invert_locked": bool(self._inv_locked),
                "invert_smooth": round(self._inv_smooth, 3),
                "rho": round(self._last_rho, 3),
                "rho_samples": self._last_rho_samples,
                "rho_history": list(self._rho_history),
                "histogram": depth_hist,
                "relief_grid": depth_relief,
            },
            "lanes": {
                "ok": lane_res.ok,
                "left_fit": [round(v, 6) for v in lane_res.left_fit] if lane_res.left_fit else None,
                "right_fit": [round(v, 6) for v in lane_res.right_fit] if lane_res.right_fit else None,
                "left_curve": lane_res.left_curve_norm,
                "right_curve": lane_res.right_curve_norm,
                "center_curve": lane_res.center_curve_norm,
                "lateral_offset_m": lane_res.lateral_offset_m,
                "curvature_radius_m": lane_res.curvature_radius_m,
                "hough_lines": lane_res.hough_line_count,
                "left_px": lane_res.left_px_count,
                "right_px": lane_res.right_px_count,
                "histogram": lane_res.histogram_bins,
                "H_img2bev": [[round(float(x), 4) for x in row] for row in H_img2bev],
                "H_bev2img": [[round(float(x), 4) for x in row] for row in H_bev2img],
            },
            "mismatch": {
                "total_compared": self._total_compared,
                "false_close": sum(self._false_counts["false_close"].values()),
                "false_mid": sum(self._false_counts["false_mid"].values()),
                "false_far": sum(self._false_counts["false_far"].values()),
                "details": self._false_counts,
                "confusion": self._confusion,
            },
            "charts": {
                "fps": [round(v, 1) for v in self._fps_history],
                "threat": [round(v, 1) for v in self._threat_history],
            },
            "events": self._events[-50:],
            "config": cfg.model_dump(),
            "selected_entity_id": sel_id,
        }

        self.latest_telemetry = telemetry

        if advance_temporal:
            self._telemetry_log.append(
                {
                    "frame": self.frame_idx,
                    "fps": round(smooth_fps, 1),
                    "threat_score": situation["threat_score"],
                    "alert_level": situation["alert_level"],
                    "pedestrians": len(ped_tracks),
                    "vehicles": len(veh_tracks),
                    "signs": len(sign_tracks),
                    "traffic_lights": len(traffic_lights),
                    "lane_ok": int(lane_res.ok),
                    "lateral_offset_m": lane_res.lateral_offset_m,
                    "curvature_radius_m": lane_res.curvature_radius_m,
                    "p30": round(p30, 3),
                    "p60": round(p60, 3),
                    "rho": round(self._last_rho, 3),
                    "depth_invert": int(depth_invert_frame),
                }
            )
            if len(self._telemetry_log) > 3000:
                self._telemetry_log = self._telemetry_log[-3000:]

    def _serialize_entities(
        self,
        ped_tracks: List[Any],
        veh_tracks: List[Any],
        sign_tracks: List[Any],
        traffic_lights: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        for tr in ped_tracks:
            st = tr.state_vector
            items.append(
                {
                    "id": f"P{tr.display_id}",
                    "kind": "person",
                    "label": "Pedestrian",
                    "bbox": [round(v, 1) for v in tr.bbox],
                    "conf": round(tr.conf, 2),
                    "side": tr.last_side,
                    "dist_grid": tr.last_dist_grid,
                    "dist_depth": tr.last_dist_depth,
                    "depth_val": round(tr.last_depth_val, 3) if tr.last_depth_val is not None else None,
                    "depth_hist": [round(v, 3) for v in tr.depth_hist if v is not None][-20:],
                    "intent": tr.last_intent,
                    "slope": 0.0,
                    "risk": round(tr.risk_score, 1),
                    "missed": tr.missed,
                    "age": tr.age,
                    "hits": tr.hits,
                    "last_iou": round(tr.last_iou, 3),
                    "kalman_state": [round(v, 2) for v in st],
                    "kalman_cov": [round(v, 4) for v in tr.cov_diag],
                    "innovation": [round(tr.last_innovation[0], 2), round(tr.last_innovation[1], 2)],
                    "kalman_gain": [round(tr.last_kalman_gain[0], 3), round(tr.last_kalman_gain[1], 3)],
                }
            )
        for tr in veh_tracks:
            st = tr.state_vector
            items.append(
                {
                    "id": f"V{tr.display_id}",
                    "kind": "vehicle",
                    "label": tr.label.capitalize(),
                    "bbox": [round(v, 1) for v in tr.bbox],
                    "conf": round(tr.conf, 2),
                    "side": tr.last_side,
                    "dist_grid": classify_distance_far_mid_close(tr.bbox[3], self.config.proc_h),
                    "dist_depth": tr.last_dist_depth,
                    "depth_val": round(tr.last_depth_val, 3) if tr.last_depth_val is not None else None,
                    "depth_hist": [round(v, 3) for v in tr.depth_hist if v is not None][-20:],
                    "intent": tr.intent,
                    "slope": round(tr.last_slope, 4),
                    "risk": round(tr.risk_score, 1),
                    "missed": tr.missed,
                    "age": tr.age,
                    "hits": tr.hits,
                    "last_iou": round(tr.last_iou, 3),
                    "kalman_state": [round(v, 2) for v in st],
                    "kalman_cov": [round(v, 4) for v in tr.cov_diag],
                    "innovation": [round(tr.last_innovation[0], 2), round(tr.last_innovation[1], 2)],
                    "kalman_gain": [round(tr.last_kalman_gain[0], 3), round(tr.last_kalman_gain[1], 3)],
                }
            )
        for tr in sign_tracks:
            st = tr.state_vector
            items.append(
                {
                    "id": f"S{tr.display_id}",
                    "kind": "sign",
                    "label": pretty_sign_label(tr.label),
                    "bbox": [round(v, 1) for v in tr.bbox],
                    "conf": round(tr.conf, 2),
                    "side": tr.last_side,
                    "dist_grid": classify_distance_far_mid_close(tr.bbox[3], self.config.proc_h),
                    "dist_depth": tr.last_dist_depth,
                    "depth_val": round(tr.last_depth_val, 3) if tr.last_depth_val is not None else None,
                    "depth_hist": [],
                    "intent": pretty_sign_label(tr.label),
                    "slope": 0.0,
                    "risk": 40.0 if pretty_sign_label(tr.label) in ("STOP", "NO ENTRY") else 10.0,
                    "missed": tr.missed,
                    "age": tr.age,
                    "hits": tr.hits,
                    "last_iou": round(tr.last_iou, 3),
                    "kalman_state": [round(v, 2) for v in st],
                    "kalman_cov": [round(v, 4) for v in tr.cov_diag],
                    "innovation": [round(tr.last_innovation[0], 2), round(tr.last_innovation[1], 2)],
                    "kalman_gain": [round(tr.last_kalman_gain[0], 3), round(tr.last_kalman_gain[1], 3)],
                }
            )
        for tl in traffic_lights:
            items.append(
                {
                    "id": tl["id"],
                    "kind": "traffic_light",
                    "label": f"Traffic Light ({tl['state']})",
                    "bbox": tl["bbox"],
                    "conf": 0.9,
                    "side": "FRONT",
                    "dist_grid": "MID",
                    "dist_depth": "MID",
                    "depth_val": None,
                    "depth_hist": [],
                    "intent": tl["state"],
                    "slope": 0.0,
                    "risk": 56.0 if tl["state"] == "RED" else (28.0 if tl["state"] == "YELLOW" else 5.0),
                    "missed": 0,
                    "age": 1,
                    "hits": 1,
                    "last_iou": 1.0,
                    "kalman_state": [0.0, 0.0, 0.0, 0.0],
                    "kalman_cov": [0.0, 0.0, 0.0, 0.0],
                    "innovation": [0.0, 0.0],
                    "kalman_gain": [0.0, 0.0],
                    "tl_scores": tl["scores"],
                }
            )
        kind_rank = {"person": 0, "vehicle": 1, "traffic_light": 2, "sign": 3}

        def _num_id(eid: str) -> int:
            digits = "".join(ch for ch in eid if ch.isdigit())
            return int(digits) if digits else 9999

        items.sort(key=lambda x: (kind_rank.get(x["kind"], 9), _num_id(x["id"])))
        return items
