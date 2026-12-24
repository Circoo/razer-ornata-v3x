@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%"

echo [1/3] Pulling latest updates from GitHub...
git pull origin master
if errorlevel 1 (
  echo [!] Git pull failed. Check your network or local uncommitted changes.
  pause
  goto :eof
)

echo [2/3] Stopping running ornata-helper.exe if active...
taskkill /F /IM ornata-helper.exe >nul 2>&1

echo [3/3] Rebuilding ornata-helper.exe...
call "%ROOT%\build-windows.bat"
