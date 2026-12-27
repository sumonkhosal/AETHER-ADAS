"""
AETHER ADAS Studio — Native Desktop Application Launcher.

Starts the GPU-accelerated FastAPI + WebSocket perception backend on a free
localhost port and opens a native Edge WebView2 desktop window via pywebview
with full OS file-picker integration.

Usage:
    python desktop_app.py                 # Native Windows desktop window
    python desktop_app.py --browser       # Run server and open in system browser
    python desktop_app.py --port 8765     # Pin specific localhost port
"""

from __future__ import annotations

import argparse
import os
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path
from typing import Optional

import uvicorn

from aether_adas.config import FRONTEND_DIST_DIR, OUTPUT_DIR, VIDEOS_DIR
from aether_adas.pipeline import ADASPerceptionPipeline
from aether_adas.server import create_app


def find_free_port(preferred: int = 8899) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def wait_for_server(url: str, timeout_s: float = 20.0) -> bool:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with opener.open(f"{url}/api/health", timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.2)
    return False


class DesktopBridgeAPI:
    """Native OS integration exposed to the React frontend as window.pywebview.api."""

    def __init__(self) -> None:
        self._window = None

    def attach_window(self, window) -> None:
        self._window = window

    def pick_video_file(self) -> Optional[str]:
        if self._window is None:
            return None
        import webview

        dlg_open = webview.FileDialog.OPEN if hasattr(webview, "FileDialog") else webview.OPEN_DIALOG
        result = self._window.create_file_dialog(
            dlg_open,
            directory=str(VIDEOS_DIR),
            allow_multiple=False,
            file_types=(
                "Driving Videos (*.mp4;*.avi;*.mov;*.mkv;*.webm)",
                "All files (*.*)",
            ),
        )
        if result and len(result) > 0:
            return str(result[0])
        return None

    def pick_model_file(self, kind: str = "coco") -> Optional[str]:
        if self._window is None:
            return None
        import webview

        dlg_open = webview.FileDialog.OPEN if hasattr(webview, "FileDialog") else webview.OPEN_DIALOG
        if kind == "depth":
            ft = ("PyTorch Checkpoint (*.pth;*.pt;*.safetensors)", "All files (*.*)")
        else:
            ft = ("YOLO Weights (*.pt;*.onnx)", "All files (*.*)")
        result = self._window.create_file_dialog(
            dlg_open,
            allow_multiple=False,
            file_types=ft,
        )
        if result and len(result) > 0:
            return str(result[0])
        return None

    def open_output_folder(self) -> bool:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(str(OUTPUT_DIR))  # type: ignore[attr-defined]
            return True
        except Exception:
            return False

    def toggle_fullscreen(self) -> bool:
        if self._window is not None:
            self._window.toggle_fullscreen()
            return True
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description="AETHER ADAS Perception Desktop Studio")
    parser.add_argument("--port", type=int, default=8899, help="Local server port")
    parser.add_argument("--video", type=str, default=None, help="Initial video path")
    parser.add_argument("--browser", action="store_true", help="Open in web browser instead of native window")
    parser.add_argument("--headless", action="store_true", help="Run API server only without opening UI")
    parser.add_argument("--debug", action="store_true", help="Enable WebView DevTools")
    args = parser.parse_args()

    if not FRONTEND_DIST_DIR.exists():
        print(f"[WARN] Frontend dist not found at {FRONTEND_DIST_DIR}. Run 'npm run build' in frontend/.")

    port = find_free_port(args.port)
    url = f"http://127.0.0.1:{port}"

    pipeline = ADASPerceptionPipeline()
    if args.video:
        pipeline.start(default_video=args.video)
    app = create_app(pipeline=pipeline)

    uv_config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
        access_log=False,
    )
    server = uvicorn.Server(uv_config)

    if args.headless:
        print(f"[AETHER ADAS] Headless server running at {url}")
        server.run()
        return

    server_thread = threading.Thread(target=server.run, daemon=True, name="AetherFastAPI")
    server_thread.start()

    if not wait_for_server(url, timeout_s=20.0):
        print("[ERROR] Backend server failed to start in time.")
        sys.exit(1)

    if args.browser:
        print(f"[AETHER ADAS] Running in browser mode at {url} (Ctrl+C to stop)")
        webbrowser.open(url)
        try:
            while server_thread.is_alive():
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass
        finally:
            server.should_exit = True
            pipeline.stop()
        return

    # Native Windows Edge WebView2 Desktop Window
    import webview

    bridge = DesktopBridgeAPI()
    window = webview.create_window(
        title="AETHER ADAS // Perception & Situation Understanding Studio",
        url=url,
        width=1540,
        height=940,
        min_size=(1160, 720),
        background_color="#04060b",
        resizable=True,
        js_api=bridge,
    )
    bridge.attach_window(window)

    def _on_closed() -> None:
        server.should_exit = True
        pipeline.stop()

    window.events.closed += _on_closed

    try:
        webview.start(debug=args.debug)
    finally:
        server.should_exit = True
        pipeline.stop()


if __name__ == "__main__":
    main()
