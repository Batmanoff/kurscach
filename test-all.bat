@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga - all tests
echo.
echo  1) smoke (pytest)
echo  2) if site is up: selenium + postman + locust
echo  Tip: start.bat first
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode all
echo.
pause
