@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%"

echo [1/3] Fetching and syncing master, dev, and tags from GitHub...
git fetch --all --tags --prune --force
if errorlevel 1 (
  echo [!] Git fetch failed. Check your network connection.
  pause
  goto :eof
)
git checkout master && git reset --hard origin/master
git checkout dev && git reset --hard origin/dev
git checkout master
if errorlevel 1 (
  echo [!] Branch sync failed. Check for local uncommitted changes.
  pause
  goto :eof
)

echo [2/3] Stopping running ornata-helper.exe if active...
taskkill /F /IM ornata-helper.exe >nul 2>&1

echo [3/3] Rebuilding ornata-helper.exe...
call "%ROOT%\build-windows.bat"
