@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga locust
echo.
echo Гоняю locust (нужен start.bat)
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode locust
echo.
pause
