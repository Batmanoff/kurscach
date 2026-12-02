@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga postman
echo.
echo Гоняю postman-роуты (нужен start.bat)
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode postman
echo.
pause
