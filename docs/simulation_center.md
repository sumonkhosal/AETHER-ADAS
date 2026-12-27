# Simulation Center & CARLA Setup

The Simulation Center (`aether_adas.research.api.simulation_center`) provides a local web dashboard for running reproducible four-camera SLAM and hybrid perception experiments, injecting sensor faults, scrubbing recorded timelines, and exporting metrics (`JSON`, `CSV`, and frame logs).

## Running the analytical fixture (no CARLA needed)

```bash
python -m aether_adas.research.api.simulation_center --port 8898
```

Or on Windows:

```powershell
.\Launch_Simulation_Center.bat
```

Open `http://127.0.0.1:8898`, pick **Analytical fixture**, **Classical four-camera SLAM**, 33 frames, seed 21, and press **Start experiment**. Fault modes (**Front stereo outage**, **All cameras missing**, **Camera blur**) inject deterministic mid-run degradations while keeping missing frames in the evaluation denominator.

Results are written to `Simulation_Runs/<run_id>/`.

## Optional CARLA 0.9.16 integration

CARLA 0.9.16 is an external Unreal Engine 4 simulator and is not bundled with this repository.

1. Download and extract the CARLA 0.9.16 server (containing `CarlaUE4.exe` on Windows or `CarlaUE4.sh` on Linux).
2. Install the matching client wheel in a Python 3.10-3.12 environment:
   ```powershell
   .\Setup_CARLA_Client.bat
   ```
   Or manually:
   ```bash
   pip install -r requirements-core-cpu.in -r requirements-carla-client.txt
   ```
3. Launch the Simulation Center pointing at your CARLA directory:
   ```bash
   python -m aether_adas.research.api.simulation_center --carla-root /path/to/CARLA_0.9.16
   ```

By default CARLA Traffic Manager drives the ego vehicle for observation-only capture. The optional low-speed closed-loop pilot requires passing `--enable-experimental-control` explicitly at startup and is restricted to short, clear, non-junction routes at <= 1 m/s.

## OpenStreetMap to OpenDRIVE corridor import

Map download and conversion commands live in `aether_adas.research.modules.m05_simulation`:

```bash
python -m aether_adas.research.modules.m05_simulation fetch-map --out maps/corridor.osm
python -m aether_adas.research.modules.m05_simulation check-map --osm maps/corridor.osm
python -m aether_adas.research.modules.m05_simulation convert-map --osm maps/corridor.osm --xodr maps/corridor.xodr
```
