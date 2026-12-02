@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga all
echo.
echo smoke, потом если сервер есть - остальное
echo лучше сначала start.bat
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode all
echo.
pause
