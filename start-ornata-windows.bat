@echo off
setlocal
cd /d "%~dp0"
set PYTHONPATH=%CD%;%PYTHONPATH%

tasklist /FI "IMAGENAME eq ornata-helper.exe" 2>NUL | find /I "ornata-helper.exe" >NUL
if errorlevel 1 (
    powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '.\ornata-helper.exe' -WindowStyle Hidden"
    timeout /t 1 /nobreak >nul
)

start "" pythonw ornata-gui.py
