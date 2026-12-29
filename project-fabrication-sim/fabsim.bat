@echo off
setlocal
title fabsim
cd /d "%~dp0"

where uv >nul 2>nul
if %errorlevel%==0 (
    uv run python -m fabsim --gui
) else (
    python -m fabsim --gui
)

if errorlevel 1 (
    echo.
    echo fabsim failed to start. Check that uv or Python 3.11+ is installed and on PATH.
    pause
)

endlocal & exit /b %errorlevel%
