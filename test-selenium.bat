@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga selenium
echo.
echo Гоняю selenium (нужен start.bat)
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode selenium
echo.
pause
