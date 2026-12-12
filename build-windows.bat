@echo off
setlocal
set ROOT=%~dp0
cd /d "%ROOT%themes"
python generate-themes.py
cd /d "%ROOT%"
if exist generated-themes.cpp del generated-themes.cpp

echo Compiling ornata-helper.exe...
g++ -std=c++17 -O2 -Wall -Wextra ^
  -I"%ROOT%themes" ^
  -I"%ROOT%razer-common" ^
  -I"%ROOT%win32" ^
  -include "%ROOT%win32\win32_compat.h" ^
  ornata-helper.cpp ^
  "%ROOT%win32\win32_razer_hid.cpp" ^
  "%ROOT%win32\win32_evdev.cpp" ^
  helper\device.cpp ^
  themes\*.cpp ^
  -o ornata-helper.exe ^
  -lhid -lsetupapi -lws2_32 -luser32 -lshell32 -lpthread

if errorlevel 1 ( echo Build failed! & pause & exit /b 1 )

echo Compiling custom theme workers...
for %%f in (ornata-custom-*.cpp) do (
  g++ -std=c++17 -O2 ^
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
