@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga smoke
echo.
echo Гоняю smoke
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode smoke
echo.
pause
