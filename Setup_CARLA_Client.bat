@echo off
setlocal
cd /d "%~dp0"
echo This creates a separate Python 3.12 environment and installs the core CPU dependencies and matching CARLA CLIENT ONLY.
echo The Unreal Engine CARLA 0.9.16 SERVER is a separate download. See docs\simulation_center.md.
echo This script requires Internet access. No neural weights or server downloads are triggered.
choice /C YN /M "Proceed with local dependency installation"
if errorlevel 2 exit /b 0
if not exist ".venv-carla\Scripts\python.exe" (
  py -3.12 -m venv .venv-carla
  if errorlevel 1 goto failed
)
".venv-carla\Scripts\python.exe" -m pip install -r requirements-core-cpu.in -r requirements-carla-client.txt
if errorlevel 1 goto failed
".venv-carla\Scripts\python.exe" -m pip check
if errorlevel 1 goto failed
echo Client installed. Run Launch_Simulation_Center.bat --carla-root "C:\Simulators\CARLA_0.9.16" (adapt path).
echo For hybrid CPU inference install the optional requirements-hybrid.txt in the same environment after reviewing dependencies and license.
exit /b 0
:failed
echo Installation failed. Read the actual pip error; no success has been claimed.
exit /b 1
