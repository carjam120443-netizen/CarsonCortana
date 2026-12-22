@echo off
setlocal
title Carson Cortana 1.0 - Launcher
cd /d "%~dp0"

echo.
echo  ==========================================
echo       CARSON CORTANA 1.0
echo       First-run setup happens automatically
echo  ==========================================
echo.

where py >nul 2>nul
if errorlevel 1 (
    where python >nul 2>nul
    if errorlevel 1 (
        echo Python was not found.
        echo Install Python 3.11 or newer from https://www.python.org/downloads/
        echo During setup, enable "Add Python to PATH".
        pause
        start "" "https://www.python.org/downloads/"
        exit /b 1
    )
    set "PYTHON=python"
) else (
    set "PYTHON=py -3"
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating the private project environment...
    %PYTHON% -m venv .venv
    if errorlevel 1 goto :failed
)

echo [2/3] Checking and installing required packages...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --upgrade pip
if errorlevel 1 goto :failed
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :failed

echo [3/3] Starting Carson Cortana...
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto :failed
exit /b 0

:failed
echo.
echo Carson Cortana could not start. The error above may explain why.
echo Check that Python 3.11+ is installed and that you have an internet
echo connection for the first dependency installation.
pause
exit /b 1
