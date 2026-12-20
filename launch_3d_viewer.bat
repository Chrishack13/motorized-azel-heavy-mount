@echo off
setlocal
title Motorized Az/El Heavy Mount - 3D Viewer
cd /d "%~dp0"

set "PY_CMD="
where python >nul 2>&1 && set "PY_CMD=python"
if not defined PY_CMD (
    where py >nul 2>&1 && set "PY_CMD=py -3"
)

if not defined PY_CMD (
    echo [ERROR] Python 3 was not found in PATH.
    echo Please install Python 3 or run scripts\serve_viewer.py manually.
    pause
    exit /b 1
)

echo Launching Heavy-Duty 2-Axis Motorized Az/El Mount 3D Viewer...
echo Opening http://127.0.0.1:8088/ in your default browser...
echo.
%PY_CMD% "scripts\serve_viewer.py" --port 8088 --open
pause
