@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
echo Review model provenance and checksums in models\README.md before proceeding.
echo This runs a 33-frame synthetic replay on CPU. No CARLA or vehicle control.
set /p APPROVAL=Type APPROVE to load the two local models: 
if not "%APPROVAL%"=="APPROVE" exit /b 1
if exist "runs\hybrid_nominal" (
  echo Output already exists. Use a new --out path with scripts.hybrid_run.
  pause
  exit /b 1
)
"%PY%" -m scripts.hybrid_run --synthetic nominal --profile hybrid --approve-local-models --out runs/hybrid_nominal
pause
