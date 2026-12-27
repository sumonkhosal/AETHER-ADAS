# AETHER ADAS

AETHER ADAS is a local perception, visual SLAM, and simulation workbench for monocular and multi-camera ADAS development in Python and TypeScript.

It combines a GPU-accelerated desktop perception studio (YOLOv8, Depth Anything V2 Small, Kalman + IoU multi-object tracking, BEV homography lane fitting, situation assessment, and a Three.js 3D tactical view) with a four-camera stereo SLAM engine, hybrid perception pipeline, and a local Simulation Center with optional CARLA 0.9.16 integration.

Everything runs locally for offline research and evaluation. It is not a road-ready driving system and has no physical vehicle or actuator interface.

## Live perception demos

Rendered directly from the local GPU pipeline on the bundled dashcam clips in `videos/` (annotated RGB detections and Kalman trails on the left, Depth Anything V2 and BEV sliding-window lanes on the right):

| Pedestrian near-miss scenario | Downtown multi-agent traffic |
|---|---|
| ![Pedestrian near-miss perception demo](docs/media/demo_pedestrian_nearmiss.gif) | ![Downtown multi-agent traffic perception demo](docs/media/demo_urban_traffic.gif) |

Full-resolution composite clip: [demo_pedestrian_nearmiss.mp4](docs/media/demo_pedestrian_nearmiss.mp4). Five sample road-scene videos are bundled under `videos/`.

## Studio screenshots

| Command Matrix | 3D Tactical World (Three.js) |
|---|---|
| ![Command Matrix](docs/media/studio_command_matrix.png) | ![3D Tactical World](docs/media/studio_3d_world.png) |

| Depth & BEV Lab X-Ray | Four-Camera SLAM Simulation Center |
|---|---|
| ![Depth and BEV Lab X-Ray](docs/media/studio_lab_xray.png) | ![Four-Camera SLAM Simulation Center](docs/media/simulation_center.png) |

## Quick start

### 1. Desktop Perception Studio

Requires Python 3.10+ (CUDA GPU recommended for real-time playback) and the pretrained weights described in [models/README.md](models/README.md).

```bash
pip install -r requirements_desktop.txt
python desktop_app.py
```

Or on Windows, double-click `Launch_Aether_ADAS.bat`. Useful flags:

```bash
python desktop_app.py --browser                         # open in default browser instead of WebView2
python desktop_app.py --video videos/TestA3.mp4         # boot directly into a specific scenario
```

### 2. Simulation Center (CPU-only, no CARLA required)

Runs reproducible four-camera visual SLAM experiments on the built-in analytical fixture with deterministic fault injection, timeline scrubbing, and JSON/CSV metric export:

```bash
pip install -r requirements-core-cpu.in
python -m aether_adas.research.api.simulation_center --port 8898
```

Then open `http://127.0.0.1:8898`. On Windows you can run `Launch_Simulation_Center.bat`. See [docs/simulation_center.md](docs/simulation_center.md) for optional CARLA 0.9.16 and OpenStreetMap/OpenDRIVE setup.

## Project layout

- `aether_adas/` - monocular perception pipeline (`pipeline.py`, `detectors.py`, `depth_engine.py`, `lane_engine.py`, `trackers.py`, `situation_engine.py`, `renderer.py`, `server.py`)
- `aether_adas/research/` - four-camera stereo SLAM, calibration, BEV projection, native safetensors YOLOv8n + Depth Anything V2 hybrid pipeline, situation tracking, navigation controller, benchmarks, and Simulation Center API
- `frontend/` - React, TypeScript, Tailwind, and Three.js WebGL2 cockpit UI (prebuilt bundle in `frontend/dist/`)
- `Depth-Anything-V2/` - Depth Anything V2 Small model architecture
- `videos/` - five road-scene dashcam test clips tracked via Git LFS
- `models/` - target directory for downloaded pretrained weights ([models/README.md](models/README.md))
- `configs/`, `schemas/`, `maps/` - research profiles, JSON schemas, and corridor map configs
- `scripts/` - benchmark, hybrid replay, weight conversion, and stress-test scripts
- `tests/` - baseline regression, foundation contracts, SLAM, navigation, and Simulation Center tests
- `docs/` - architecture notes, Simulation Center guide, limitations, and media

## Running tests

Run the CPU test suite (baseline regression, contracts, modules, four-camera SLAM, navigation, Simulation Center, and integration):

```bash
python -m pytest -q tests/baseline tests/research/foundation tests/research/modules tests/research/slam tests/research/navigation tests/research/simcenter tests/research/simulation tests/research/integration tests/research/benchmarks
```

## Documentation

- [docs/architecture.md](docs/architecture.md) - module breakdown across the perception studio and multi-camera SLAM stack
- [docs/simulation_center.md](docs/simulation_center.md) - local Simulation Center usage, CARLA 0.9.16 integration, and map conversion
- [docs/limitations.md](docs/limitations.md) - current technical scope and known constraints
- [models/README.md](models/README.md) - expected model weight files and SHA-256 checksums
- [Explanation.pdf](Explanation.pdf) - mathematical derivations referenced by the studio's Math X-Ray overlay

## License

Copyright (c) 2026 Sumon Khosal. All rights reserved. See [LICENSE](LICENSE) for viewing and evaluation terms.
