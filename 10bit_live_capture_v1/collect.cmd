@echo off
cd /d "%~dp0.."
if not exist "10bit_live_capture_v1\build_ok.txt" exit /b 1
if not exist "tools\camera_tests\K2_open_gate\m3og_live_capture_v1_collect.py" exit /b 1
set /p CONFIRM=Type COLLECT to continue: 
if not "%CONFIRM%"=="COLLECT" exit /b 1
.venv\Scripts\python.exe -I -B tools\camera_tests\K2_open_gate\m3og_live_capture_v1_collect.py dump --go --firmware-shown 4.04
pause
