@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Swaga - Postman routes (HTTP)
echo.
echo  Same routes as Swaga.postman_collection.json
echo  Collection: docs\kursovaya\postman\Swaga.postman_collection.json
echo  Requires running site (start.bat).
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1" -Mode postman
echo.
pause
