@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga - Selenium E2E (Edge)
echo.
echo  Selenium UI: tests\e2e\test_selenium_ui.py
echo  Requires running site (start.bat) or SITE_PUBLIC_URL.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode selenium
echo.
pause
