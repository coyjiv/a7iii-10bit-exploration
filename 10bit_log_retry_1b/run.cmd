@echo off
cd /d "%~dp0.."
if not exist "tools\camera_tests\K2_open_gate\m3og_10bit_log_retry_1b.py" exit /b 1
.venv\Scripts\python.exe -I -B tools\camera_tests\K2_open_gate\m3og_10bit_log_retry_1b.py dump --go --firmware-shown 4.04
pause
