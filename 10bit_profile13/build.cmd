@echo off
cd /d "%~dp0"
py build.py apply || exit /b 1
py build.py restore || exit /b 1
pause
