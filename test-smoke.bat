@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga - smoke tests (pytest)
echo.
echo  Smoke tests: tests\test_smoke.py
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode smoke
echo.
pause
