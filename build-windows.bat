@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%\themes"
set "PY_CMD="
for %%P in ("%LOCALAPPDATA%\Programs\Python\Python313\python.exe" "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" "%ProgramFiles%\Python313\python.exe" "%ProgramFiles%\Python312\python.exe" "%ProgramFiles%\Python311\python.exe") do (
  if not defined PY_CMD if exist %%~P set "PY_CMD=%%~P"
)
if not defined PY_CMD (
  for /f "delims=" %%W in ('where python 2^>nul') do (
    echo "%%W" | findstr /I /C:"WindowsApps" >nul || if not defined PY_CMD set "PY_CMD=%%W"
  )
)
if defined PY_CMD if exist "%ROOT%\themes\themes.txt" "%PY_CMD%" "%ROOT%\sort-themes.py"
cd /d "%ROOT%\"
if exist generated-themes.cpp del generated-themes.cpp

set "THEME_SRCS="
for %%f in ("%ROOT%\themes\*.cpp") do (
  if /I not "%%~nxf"=="test-theme.cpp" call set "THEME_SRCS=%%THEME_SRCS%% "%%f""
)

echo Compiling ornata-helper.exe...
g++ -std=c++17 -O2 -static -Wall -Wextra ^
  -I"%ROOT%\" ^
  -I"%ROOT%\themes" ^
  -I"%ROOT%\razer-common" ^
  -I"%ROOT%\win32" ^
  -include "%ROOT%\win32\win32_compat.h" ^
  ornata-helper.cpp ^
  "%ROOT%\win32\win32_razer_hid.cpp" ^
  "%ROOT%\win32\win32_evdev.cpp" ^
  "%ROOT%\win32\win32_fn_hotkeys.cpp" ^
  helper\device.cpp ^
  helper\macro.cpp ^
  %THEME_SRCS% ^
  -o ornata-helper.exe ^
  -lhid -lsetupapi -lws2_32 -luser32 -lshell32 -lpthread

if errorlevel 1 ( echo Build failed! & pause & goto :eof )

echo Build succeeded!
pause


