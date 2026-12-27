@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
echo AETHER Hybrid Studio (recorded evidence; not live CARLA)
echo Open http://127.0.0.1:8898 in your browser. Ctrl+C stops the server.
"%PY%" -m aether_adas.research.api.hybrid_studio --port 8898
pause
