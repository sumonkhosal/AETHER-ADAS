@echo off
setlocal
cd /d "%~dp0"
if defined AETHER_PYTHON goto run
if exist ".venv-carla\Scripts\python.exe" (
  set "AETHER_PYTHON=%CD%\.venv-carla\Scripts\python.exe"
  goto run
)
if exist ".venv\Scripts\python.exe" (
  set "AETHER_PYTHON=%CD%\.venv\Scripts\python.exe"
  goto run
)
set "AETHER_PYTHON=python"
:run
echo AETHER Simulation Center: http://127.0.0.1:8898
echo Dedicated CARLA only; experimental closed loop is disabled unless explicitly enabled.
"%AETHER_PYTHON%" -m aether_adas.research.api.simulation_center %*
if errorlevel 1 pause
endlocal
