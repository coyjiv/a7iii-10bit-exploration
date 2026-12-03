@echo off
cd /d "%~dp0.."
if not exist "tools\camera_tests\K2_open_gate\m3og_10bit_input_experimental_v2_profile13_flag1.py" exit /b 1
set /p OK=Camera idle? Type FLAG1 to continue: 
if not "%OK%"=="FLAG1" exit /b 1
.venv\Scripts\python.exe -I -B tools\camera_tests\K2_open_gate\m3og_10bit_input_experimental_v2_profile13_flag1.py dump --go --firmware-shown 4.04
pause
