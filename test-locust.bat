@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga - Locust (load)
echo.
echo  Locust: tests\load\locustfile.py (headless 30s)
echo  Requires running site (start.bat) or SITE_PUBLIC_URL.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode locust
echo.
pause
