# Scope and Limitations

AETHER ADAS is an offline perception, SLAM, and simulation research project. It is not a road-ready driving stack or safety system, and it has no physical vehicle or actuator interface.

Key technical boundaries:

- **Monocular depth is relative:** In the desktop studio, Depth Anything V2 produces relative inverse depth calibrated online against road-region percentiles (`p30`/`p60`) and auto-invert correlation. It does not output true calibrated meters.
- **Four-camera SLAM rig assumptions:** The research SLAM engine assumes two synchronized, rectified stereo pairs (front and rear) with known nominal baseline and pinhole calibration. Fisheye cameras, rolling shutter, online extrinsic calibration, and full 360-degree overlap are not implemented.
- **Map scale and covariance:** Sparse maps are capped for local experiments rather than city-scale submapping. The custom visual SLAM module does not currently output calibrated 6-DoF pose covariance, so downstream probabilistic risk abstains rather than fabricating uncertainty values.
- **Throughput:** The desktop studio runs interactively on a CUDA GPU (tested on an RTX 3050 Ti Laptop GPU). The CPU-only research hybrid pipeline runs slower than real time and is intended for deterministic record/replay evaluation.
- **CARLA validation:** CARLA 0.9.16 server/client packages are external prerequisites. All automated CI tests validate the analytical fixture, contracts, SLAM geometry, navigation controller, and HTTP/WebSocket APIs without requiring a live Unreal Engine instance.
