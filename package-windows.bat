@echo off
cd /d "%~dp0"
if not exist "ornata-helper.exe" (
    echo [1/2] Building ornata-helper.exe...
    call "%~dp0build-windows.bat"
    if errorlevel 1 exit /b 1
)
echo [2/2] Packaging Windows release ZIP...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0package-windows.ps1" %*
pause
