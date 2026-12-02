@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga selenium
echo.
echo Гоняю selenium - откроется Edge, будет видно куда кликает
echo (headless: set SELENIUM_HEADLESS=1)
echo Нужен start.bat
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode selenium
echo.
pause
