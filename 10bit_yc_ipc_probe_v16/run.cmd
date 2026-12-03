@echo off
cd /d "%~dp0.."
if not exist "tools\camera_tests\K2_open_gate\m3og_10bit_yc_ipc_probe_v16.py" exit /b 1
.venv\Scripts\python.exe -I -B tools\camera_tests\K2_open_gate\m3og_10bit_yc_ipc_probe_v16.py dump --go --firmware-shown 4.04
pause
