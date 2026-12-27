# Architecture

AETHER ADAS is split into two main layers under `aether_adas/`: a live monocular perception studio (`aether_adas/` + `frontend/`) and a multi-camera SLAM, hybrid perception, and simulation research stack (`aether_adas/research/`).

## 1. Monocular Perception Studio (`aether_adas/` + `frontend/`)

The desktop studio processes road-scene video or a webcam stream in a dedicated background worker (`aether_adas/pipeline.py`) and streams annotated frames and telemetry over FastAPI and WebSockets (`aether_adas/server.py`) to a React + Three.js frontend (`frontend/`).

| Module | Responsibility |
|---|---|
| `pipeline.py` | Background GPU worker loop, temporal state, seek/step playback, recording, and telemetry snapshots |
| `detectors.py` | YOLOv8 object/sign detection, deduplication, and HSV traffic-light state classification |
| `depth_engine.py` | Depth Anything V2 Small inference, road-region segmentation, percentile thresholds (`p30`/`p60`), auto-invert Pearson correlation lock, and colormap rendering |
| `lane_engine.py` | Perspective BEV homography, Canny/Hough proposals, 9-window sliding search, and quadratic lane fitting |
| `trackers.py` | Kalman filter (`[cx, cy, vx, vy]`) + IoU association for pedestrians, vehicles, and traffic signs |
| `situation_engine.py` | Distance classification (`FAR`/`MID`/`CLOSE`), pedestrian crossing intent, vehicle approach reasoning, threat index, and grid-vs-depth mismatch tracking |
| `renderer.py` | Annotated frame compositing, HUD rendering, and multi-stream AVI/MP4 recording |
| `desktop_app.py` | Local server bootstrap and optional native Edge WebView2 window (`pywebview`) |

The frontend (`frontend/src/`) renders four studio layouts: **Command Matrix** (quad view), **3D FSD World** (Three.js WebGL2 tactical scene with ego vehicle, extruded curved lane ribbons, 3D tracked agents, and optional depth relief mesh), **Wipe Compare** (draggable RGB/HUD/Depth split), and **Lab X-Ray** (Depth histogram + BEV pipeline stages), plus a live **Math X-Ray** overlay linked to `Explanation.pdf`.

## 2. Multi-Camera SLAM, Hybrid Research & Simulation Center (`aether_adas/research/`)

| Subpackage | Responsibility |
|---|---|
| `core/` | Typed message envelopes, coordinate frame transforms (`FLU`/`RDF`), covariance helpers, health state machine, checksum-gated model registry, safety guards, and timestamp synchronization |
| `runtime/` | Module protocol, registry, and deterministic step scheduler |
| `modules/m01_multicam_slam/` | Four-camera (front + rear rectified stereo) visual SLAM: ORB correspondences, PnP-RANSAC, joint rig reprojection refinement, local two-keyframe BA, geometric revisit loop closure, pose graph optimization, background-priority landmark filtering, and NPZ map persistence |
| `modules/m02_dynamic/` | Conservative movable-class masking for dynamic-scene exclusion |
| `modules/m05_simulation/` | Analytical four-camera fixture, CARLA 0.9.16 synchronous capture adapter, and OpenStreetMap-to-OpenDRIVE map import CLI |
| `modules/m07_calibration/` | Pinhole rig intrinsics/extrinsics models and calibration registry |
| `modules/m08_surround/` | Surround-view projection and classical BEV evidence grid (preserves unknown cells without fabricating occupancy) |
| `modules/m09_detection/` | Native safetensors YOLOv8n decoder with letterboxing and class-aware NMS |
| `modules/m14_depth/` | Stereo disparity (`Z = fB / d`), relative Depth Anything V2 inference, and held-out stereo anchoring with fail-closed fallback |
| `modules/m15_advisory/` | Rule-based advisory output (reports risk unavailable when calibrated 3D covariance is absent) |
| `modules/hybrid/` | Combined YOLOv8n + Depth Anything V2 + four-camera SLAM pipeline |
| `modules/situation/` | Map-frame stereo object projection, Hungarian + Kalman tracking, and planar ego filter |
| `modules/navigation/` | 2D waypoint controller and isolated low-speed CARLA pilot with fail-closed braking |
| `api/` | Loopback FastAPI servers for the Simulation Center (`simulation_center.py`) and offline evidence browser (`hybrid_studio.py`) |
| `benchmarks/` | Deterministic benchmark runner, synthetic world generator, trajectory evaluation, and replay tooling |
