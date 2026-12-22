@echo off
setlocal
cd /d "%~dp0"
set PYTHONPATH=%CD%;%PYTHONPATH%

set "PYTHONW_CMD="
for %%P in (
    "%LOCALAPPDATA%\Programs\Python\Python313\pythonw.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\pythonw.exe"
    "%ProgramFiles%\Python313\pythonw.exe"
    "%ProgramFiles%\Python312\pythonw.exe"
    "%ProgramFiles%\Python311\pythonw.exe"
) do (
    if not defined PYTHONW_CMD if exist %%~P set "PYTHONW_CMD=%%~P"
)

if not defined PYTHONW_CMD (
    where pyw >nul 2>&1 && set "PYTHONW_CMD=pyw"
)
if not defined PYTHONW_CMD (
    set "PYTHONW_CMD=pythonw"
)

taskkill /F /IM ornata-helper.exe >NUL 2>&1
powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '.\ornata-helper.exe' -WindowStyle Hidden"
timeout /t 1 /nobreak >nul

set "EXTRA_ARGS=%*"
if defined EXTRA_ARGS (
    powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '%PYTHONW_CMD%' -ArgumentList @('ornata-gui.py', '%EXTRA_ARGS%') -WorkingDirectory '%CD%'; Start-Sleep -Milliseconds 1200"
) else (
    powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '%PYTHONW_CMD%' -ArgumentList 'ornata-gui.py' -WorkingDirectory '%CD%'; Start-Sleep -Milliseconds 1200"
)
