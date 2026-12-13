@echo off
setlocal
set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ws = New-Object -ComObject WScript.Shell; " ^
  "$startMenu = [Environment]::GetFolderPath('Programs') + '\Razer Ornata V3 X.lnk'; " ^
  "$desktop = [Environment]::GetFolderPath('Desktop') + '\Razer Ornata V3 X.lnk'; " ^
  "foreach ($lnkPath in @($startMenu, $desktop)) { " ^
  "  $s = $ws.CreateShortcut($lnkPath); " ^
  "  $s.TargetPath = '%APP_DIR%\start-ornata-windows.bat'; " ^
  "  $s.WorkingDirectory = '%APP_DIR%'; " ^
  "  $s.IconLocation = '%APP_DIR%\ornata.ico,0'; " ^
  "  $s.WindowStyle = 7; " ^
  "  $s.Description = 'Razer Ornata V3 X Control Panel'; " ^
  "  $s.Save(); " ^
  "}"

echo [OK] Created Start Menu and Desktop shortcuts for Razer Ornata V3 X!
pause
