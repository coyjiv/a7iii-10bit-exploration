@echo off
cd /d "%~dp0.."
if not exist "10bit_framebuffer_v35\build_ok.txt" exit /b 1
if not exist "tools\camera_tests\K2_open_gate\m3og_10bit_framebuffer_v35.py" exit /b 1
set /p CONFIRM=Type READONLY to continue: 
if not "%CONFIRM%"=="READONLY" exit /b 1
.venv\Scripts\python.exe -I -B tools\camera_tests\K2_open_gate\m3og_10bit_framebuffer_v35.py dump --go --firmware-shown 4.04
pause
