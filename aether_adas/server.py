from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import cv2
from fastapi import FastAPI, File, HTTPException, Query, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .config import BEV_PRESETS, FRONTEND_DIST_DIR, OUTPUT_DIR, VIDEOS_DIR
from .pipeline import ADASPerceptionPipeline


SCENARIO_META: Dict[str, Dict[str, str]] = {
    "Dashcam_Near_Miss_Pedestrian_Scenario.mp4": {
        "title": "Pedestrian Near-Miss Crosswalk",
        "tag": "CRITICAL VRU",
        "desc": "Urban crosswalk lunge from left sidewalk with roadside European regulatory signs and lead vehicle.",
    },
    "Prank_Video.mp4": {
        "title": "Sudden Hood Jump Ambush",
        "tag": "AEB STRESS TEST",
        "desc": "Close-range frontal pedestrian intrusion with parked vehicles, crosswalk sign, and red traffic signal.",
    },
    "TestA1.mp4": {
        "title": "Downtown Bus & Transit Stop",
        "tag": "DENSE URBAN",
        "desc": "Approaching city bus, lead taxi, crowded right-side bus shelter, and multi-signal intersection.",
    },
    "TestA2.mp4": {
        "title": "In-Lane Pedestrian Confrontation",
        "tag": "CRITICAL VRU",
        "desc": "Pedestrian standing directly in ego lane ahead of yellow taxi, oncoming van/bus, and active traffic signals.",
    },
    "TestA3.mp4": {
        "title": "Mixed Traffic + Motorcycle Lane",
        "tag": "MULTI-AGENT",
        "desc": "Bus, lead taxi, flanking motorcycle near curb pedestrians, and downtown signalized corridor.",
    },
}


class VideoSourceRequest(BaseModel):
    path: str


class WebcamRequest(BaseModel):
    camera_index: int = 0


class PlaybackRequest(BaseModel):
    action: str  # play | pause | toggle | seek | step
    frame: Optional[int] = None
    delta: int = 1


class SelectEntityRequest(BaseModel):
    entity_id: Optional[str] = None


class LoadModelRequest(BaseModel):
    kind: str  # coco | sign | depth
    path: str


def create_app(pipeline: Optional[ADASPerceptionPipeline] = None) -> FastAPI:
    app = FastAPI(title="AETHER ADAS Studio API", version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    engine = pipeline or ADASPerceptionPipeline()
    app.state.pipeline = engine
    thumb_cache: Dict[str, bytes] = {}

    @app.on_event("startup")
    async def _on_startup() -> None:
        engine.start()

    @app.on_event("shutdown")
    async def _on_shutdown() -> None:
        engine.stop()

    @app.get("/api/health")
    async def health() -> Dict[str, Any]:
        tel = engine.get_telemetry()
        return {
            "ok": True,
            "ready": bool(tel.get("ready", False)),
            "status": tel.get("status", "Initializing"),
            "models": engine.get_model_info(),
        }

    @app.get("/api/telemetry")
    async def telemetry_once() -> Dict[str, Any]:
        return engine.get_telemetry()

    @app.get("/api/scenarios")
    async def list_scenarios() -> Dict[str, Any]:
        VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
        exts = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
        items: List[Dict[str, Any]] = []
        for p in sorted(VIDEOS_DIR.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in exts:
                continue
            cap = cv2.VideoCapture(str(p))
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
            fps = float(cap.get(cv2.CAP_PROP_FPS) or 24.0)
            frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            cap.release()
            meta = SCENARIO_META.get(
                p.name,
                {
                    "title": p.stem.replace("_", " "),
                    "tag": "CUSTOM VIDEO",
                    "desc": f"Local driving video ({w}x{h} @ {fps:.1f} fps)",
                },
            )
            items.append(
                {
                    "filename": p.name,
                    "path": str(p),
                    "title": meta["title"],
                    "tag": meta["tag"],
                    "desc": meta["desc"],
                    "width": w,
                    "height": h,
                    "fps": round(fps, 1),
                    "frames": frames,
                    "duration_s": round(frames / max(fps, 1.0), 1),
                    "active": str(p) == engine.source_path,
                }
            )
        return {"scenarios": items}

    @app.get("/api/scenarios/{filename}/thumb")
    async def scenario_thumb(filename: str) -> Response:
        if filename in thumb_cache:
            return Response(content=thumb_cache[filename], media_type="image/jpeg")
        target = None
        for p in VIDEOS_DIR.rglob(filename):
            if p.is_file():
                target = p
                break
        if target is None:
            raise HTTPException(status_code=404, detail="Video not found")
        cap = cv2.VideoCapture(str(target))
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if n > 4:
            cap.set(cv2.CAP_PROP_POS_FRAMES, n // 2)
        ok, frame = cap.read()
        cap.release()
        if not ok or frame is None:
            raise HTTPException(status_code=500, detail="Could not extract thumbnail")
        thumb = cv2.resize(frame, (320, 180), interpolation=cv2.INTER_AREA)
        ok_enc, buf = cv2.imencode(".jpg", thumb, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        if not ok_enc:
            raise HTTPException(status_code=500, detail="Thumbnail encode failed")
        data = buf.tobytes()
        thumb_cache[filename] = data
        return Response(content=data, media_type="image/jpeg")

    @app.post("/api/source/video")
    async def load_video(req: VideoSourceRequest) -> Dict[str, Any]:
        candidate = Path(req.path)
        if not candidate.exists():
            alt = VIDEOS_DIR / req.path
            if alt.exists():
                candidate = alt
        if not candidate.exists():
            raise HTTPException(status_code=404, detail=f"Video file not found: {req.path}")
        ok = engine.load_video(str(candidate))
        return {"ok": ok, "path": str(candidate), "name": candidate.name}

    @app.post("/api/source/upload")
    async def upload_video(file: UploadFile = File(...)) -> Dict[str, Any]:
        upload_dir = VIDEOS_DIR / "uploads"
        upload_dir.mkdir(parents=True, exist_ok=True)
        safe_name = Path(file.filename or "uploaded_video.mp4").name
        dest = upload_dir / safe_name
        with dest.open("wb") as out_f:
            shutil.copyfileobj(file.file, out_f)
        ok = engine.load_video(str(dest))
        return {"ok": ok, "path": str(dest), "name": dest.name}

    @app.post("/api/source/webcam")
    async def open_webcam(req: WebcamRequest) -> Dict[str, Any]:
        ok = engine.open_webcam(req.camera_index)
        return {"ok": ok, "camera_index": req.camera_index}

    @app.post("/api/playback")
    async def playback_control(req: PlaybackRequest) -> Dict[str, Any]:
        act = req.action.lower()
        if act == "play":
            engine.set_playing(True)
        elif act == "pause":
            engine.set_playing(False)
        elif act == "toggle":
            engine.set_playing(not engine.playing)
        elif act == "seek" and req.frame is not None:
            engine.seek(req.frame)
        elif act == "step":
            engine.step(req.delta)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown playback action: {req.action}")
        return {"ok": True, "playing": engine.playing, "frame_idx": engine.frame_idx}

    @app.get("/api/config")
    async def get_config() -> Dict[str, Any]:
        return engine.config.model_dump()

    @app.patch("/api/config")
    async def patch_config(patch: Dict[str, Any]) -> Dict[str, Any]:
        try:
            cfg = engine.update_config(patch)
            return {"ok": True, "config": cfg.model_dump()}
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.get("/api/bev/presets")
    async def bev_presets() -> Dict[str, Any]:
        return {"presets": BEV_PRESETS}

    @app.post("/api/depth/reset-invert")
    async def reset_invert() -> Dict[str, Any]:
        engine.reset_invert_lock()
        return {"ok": True}

    @app.post("/api/metrics/reset")
    async def reset_metrics() -> Dict[str, Any]:
        engine.reset_metrics()
        return {"ok": True}

    @app.post("/api/entity/select")
    async def select_entity(req: SelectEntityRequest) -> Dict[str, Any]:
        engine.select_entity(req.entity_id)
        return {"ok": True, "selected_entity_id": req.entity_id}

    @app.post("/api/models/load")
    async def load_model(req: LoadModelRequest) -> Dict[str, Any]:
        res = engine.load_custom_model(req.kind, req.path)
        if not res.get("ok"):
            raise HTTPException(status_code=400, detail=res.get("error", "Model load failed"))
        return res

    @app.post("/api/recording/start")
    async def rec_start() -> Dict[str, Any]:
        return engine.start_recording()

    @app.post("/api/recording/stop")
    async def rec_stop() -> Dict[str, Any]:
        return engine.stop_recording()

    @app.post("/api/snapshot")
    async def snapshot() -> Dict[str, Any]:
        res = engine.save_snapshot()
        if not res.get("ok"):
            raise HTTPException(status_code=400, detail=res.get("error", "Snapshot failed"))
        return res

    @app.post("/api/export/report")
    async def export_report() -> Dict[str, Any]:
        return engine.export_telemetry_report()

    @app.post("/api/output/open")
    async def open_output_folder() -> Dict[str, Any]:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(str(OUTPUT_DIR))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(OUTPUT_DIR)])
            else:
                subprocess.Popen(["xdg-open", str(OUTPUT_DIR)])
            return {"ok": True, "path": str(OUTPUT_DIR)}
        except Exception as exc:
            return {"ok": False, "path": str(OUTPUT_DIR), "error": str(exc)}

    @app.get("/api/frame/{stream_name}")
    async def single_frame(stream_name: str) -> Response:
        data = engine.get_jpeg(stream_name)
        if not data:
            raise HTTPException(status_code=503, detail="Frame not ready yet")
        return Response(
            content=data,
            media_type="image/jpeg",
            headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
        )

    @app.get("/api/stream/{stream_name}")
    async def mjpeg_stream(stream_name: str, fps: float = Query(default=25.0, ge=2.0, le=45.0)) -> StreamingResponse:
        if stream_name not in ("annotated", "raw", "depth", "bev"):
            raise HTTPException(status_code=404, detail="Unknown stream")

        async def _gen():
            interval = 1.0 / float(fps)
            last_sent: Optional[bytes] = None
            idle_ticks = 0
            while True:
                jpg = engine.get_jpeg(stream_name)
                if jpg and (jpg is not last_sent or idle_ticks >= 12):
                    last_sent = jpg
                    idle_ticks = 0
                    yield (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n"
                        b"Content-Length: "
                        + str(len(jpg)).encode("ascii")
                        + b"\r\n\r\n"
                        + jpg
                        + b"\r\n"
                    )
                else:
                    idle_ticks += 1
                await asyncio.sleep(interval)

        return StreamingResponse(
            _gen(),
            media_type="multipart/x-mixed-replace; boundary=frame",
            headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
        )

    @app.websocket("/ws/telemetry")
    async def ws_telemetry(websocket: WebSocket) -> None:
        await websocket.accept()
        try:
            while True:
                await websocket.send_json(engine.get_telemetry())
                await asyncio.sleep(0.08)
        except WebSocketDisconnect:
            return
        except Exception:
            return

    STREAM_IDS = {"annotated": 1, "raw": 2, "depth": 3, "bev": 4}

    @app.websocket("/ws/video")
    async def ws_video(websocket: WebSocket) -> None:
        """
        Single multiplexed binary WebSocket for all video viewports.
        Avoids HTTP/1.1 6-connection-per-origin exhaustion completely.
        Frame packet format: [1-byte stream_id][JPEG bytes]
        """
        await websocket.accept()
        subscribed = {"annotated", "depth", "bev"}
        last_sent_seq: Dict[str, int] = {}

        async def _recv_subs() -> None:
            nonlocal subscribed
            try:
                while True:
                    msg = await websocket.receive_json()
                    if isinstance(msg, dict) and isinstance(msg.get("streams"), list):
                        valid = {s for s in msg["streams"] if s in STREAM_IDS}
                        subscribed = valid
                        # Force immediate push of newly subscribed streams
                        for s in valid:
                            last_sent_seq.pop(s, None)
            except Exception:
                return

        recv_task = asyncio.create_task(_recv_subs())
        try:
            while True:
                if recv_task.done():
                    break
                cur_seq = engine._frame_seq
                sent_any = False
                for name in list(subscribed):
                    if last_sent_seq.get(name) == cur_seq:
                        continue
                    jpg = engine.get_jpeg(name)
                    if jpg:
                        header = bytes([STREAM_IDS[name]])
                        await websocket.send_bytes(header + jpg)
                        last_sent_seq[name] = cur_seq
                        sent_any = True
                await asyncio.sleep(0.033 if sent_any else 0.04)
        except WebSocketDisconnect:
            pass
        except Exception:
            pass
        finally:
            recv_task.cancel()

    # Serve compiled React + Three.js desktop UI when built
    if FRONTEND_DIST_DIR.exists():
        assets_dir = FRONTEND_DIST_DIR / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/")
        async def serve_index() -> FileResponse:
            return FileResponse(str(FRONTEND_DIST_DIR / "index.html"))

        @app.get("/{full_path:path}")
        async def serve_spa(full_path: str) -> Response:
            candidate = FRONTEND_DIST_DIR / full_path
            if candidate.exists() and candidate.is_file():
                return FileResponse(str(candidate))
            return FileResponse(str(FRONTEND_DIST_DIR / "index.html"))
    else:
        @app.get("/")
        async def no_frontend() -> JSONResponse:
            return JSONResponse(
                {"status": "Backend running. Frontend dist not built yet.", "dir": str(FRONTEND_DIST_DIR)}
            )

    return app
