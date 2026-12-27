@echo off
setlocal
cd /d "%~dp0"
echo ====================================================================
echo   AETHER ADAS // Perception ^& Situation Understanding Studio
echo   Starting GPU Perception Engine + Native Desktop Cockpit...
echo ====================================================================
python desktop_app.py %*
if errorlevel 1 (
    echo.
    echo [ERROR] AETHER ADAS exited with an error. Check the output above.
    pause
)
endlocal
