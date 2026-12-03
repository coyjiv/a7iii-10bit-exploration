@echo off
cd /d "%~dp0"
py build.py
if errorlevel 1 echo BUILD FAILED - do not run camera scripts.
pause
