@echo off
setlocal
title Carson Cortana 1.0
cd /d "%~dp0"
echo.
echo  ==========================================
echo       CARSON CORTANA 1.0
echo       Automatic setup and launch
echo  ==========================================
echo.
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0launch.ps1"
if errorlevel 1 (
  echo.
  echo Carson Cortana could not start. See the message above.
  pause
)
