@echo off
setlocal
set ROOT=%~dp0
cd /d "%ROOT%themes"
python generate-themes.py
cd /d "%ROOT%"
if exist generated-themes.cpp del generated-themes.cpp

set "THEME_SRCS="
for %%f in ("%ROOT%themes\*.cpp") do (
  if /I not "%%~nxf"=="test-theme.cpp" call set "THEME_SRCS=%%THEME_SRCS%% "%%f""
)

echo Compiling ornata-helper.exe...
g++ -std=c++17 -O2 -static -Wall -Wextra ^
  -I"%ROOT%themes" ^
  -I"%ROOT%razer-common" ^
  -I"%ROOT%win32" ^
  -include "%ROOT%win32\win32_compat.h" ^
  ornata-helper.cpp ^
  "%ROOT%win32\win32_razer_hid.cpp" ^
  "%ROOT%win32\win32_evdev.cpp" ^
  helper\device.cpp ^
  %THEME_SRCS% ^
  -o ornata-helper.exe ^
  -lhid -lsetupapi -lws2_32 -luser32 -lshell32 -lpthread

if errorlevel 1 ( echo Build failed! & pause & exit /b 1 )

echo Compiling custom theme workers...
for %%f in (ornata-custom-*.cpp) do (
  g++ -std=c++17 -O2 -static ^
    -I"%ROOT%razer-common" ^
    -I"%ROOT%win32" ^
    -include "%ROOT%win32\win32_compat.h" ^
    "%%f" ^
    "%ROOT%win32\win32_razer_hid.cpp" ^
    -o "%%~nf.exe" ^
    -lhid -lsetupapi -lws2_32 -luser32
)

echo Build succeeded!
pause
