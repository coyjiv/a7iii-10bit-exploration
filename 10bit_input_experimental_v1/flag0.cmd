@echo off
cd /d "%~dp0.."
if not exist "tools\camera_tests\K2_open_gate\m3og_10bit_input_experimental_v1_flag0.py" exit /b 1
set /p OK=Camera idle? Type FLAG0 to continue: 
if not "%OK%"=="FLAG0" exit /b 1
.venv\Scripts\python.exe -I -B tools\camera_tests\K2_open_gate\m3og_10bit_input_experimental_v1_flag0.py dump --go --firmware-shown 4.04
pause
