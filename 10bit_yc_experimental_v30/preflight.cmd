@echo off
cd /d "%~dp0.."
if not exist "tools\camera_tests\K2_open_gate\m3og_10bit_yc_experimental_v30_preflight.py" exit /b 1
set /p OK=Camera idle? Type PREFLIGHT to continue: 
if not "%OK%"=="PREFLIGHT" exit /b 1
.venv\Scripts\python.exe -I -B tools\camera_tests\K2_open_gate\m3og_10bit_yc_experimental_v30_preflight.py dump --go --firmware-shown 4.04
pause
