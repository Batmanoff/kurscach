@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga selenium
echo.
echo Selenium
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode selenium
echo.
pause
