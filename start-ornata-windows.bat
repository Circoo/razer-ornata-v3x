@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%CD%;%PYTHONPATH%"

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
    for /f "delims=" %%W in ('where pyw 2^>nul') do (
        echo "%%W" | findstr /I /C:"WindowsApps" >nul || (
            if not defined PYTHONW_CMD set "PYTHONW_CMD=%%W"
        )
    )
)
if not defined PYTHONW_CMD (
    for /f "delims=" %%W in ('where pythonw 2^>nul') do (
        echo "%%W" | findstr /I /C:"WindowsApps" >nul || (
            if not defined PYTHONW_CMD set "PYTHONW_CMD=%%W"
        )
    )
)
if not defined PYTHONW_CMD (
    set "PYTHONW_CMD=pythonw"
)

taskkill /F /IM ornata-helper.exe >nul 2>&1
if exist ".\ornata-helper.exe" (
    powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '.\ornata-helper.exe' -WindowStyle Hidden"
    timeout /t 1 /nobreak >nul
)

if "%~1"=="" (
    start "" "%PYTHONW_CMD%" ornata-gui.py
) else (
    start "" "%PYTHONW_CMD%" ornata-gui.py %*
)
endlocal
goto :eof
