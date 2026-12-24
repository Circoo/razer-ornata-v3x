@echo off
setlocal
set "ROOT=%~dp0"

:: --- 1. Locate a supported LLVM-MinGW g++ compiler ---
set "CXX_CMD="
call :find_llvm_gxx

if not defined CXX_CMD (
  echo.
  echo [!] Supported compiler ^(LLVM-MinGW UCRT^) was not found on this PC.
  echo     Other compilers ^(like MSVC or legacy MinGW^) can cause build errors.
  echo.
  choice /C YN /M "Would you like to automatically download and install LLVM-MinGW (UCRT) via winget now"
  if errorlevel 2 (
    echo Build cancelled. Install MartinStorsjo.LLVM-MinGW.UCRT and try again.
    pause
    goto :eof
  )
  echo Installing LLVM-MinGW ^(UCRT^)...
  winget install -e --id MartinStorsjo.LLVM-MinGW.UCRT --accept-source-agreements --accept-package-agreements
  call :find_llvm_gxx
)

if not defined CXX_CMD (
  echo.
  echo [!] LLVM-MinGW was installed, or could not be auto-located yet.
  echo     Please close this terminal, open a new one so PATH refreshes, and run build-windows.bat again.
  pause
  goto :eof
)

echo Using compiler: "%CXX_CMD%"

:: --- 2. Locate Python & sort themes ---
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

:: --- 3. Collect theme sources & compile ---
set "THEME_SRCS="
for %%f in ("%ROOT%\themes\*.cpp") do (
  if /I not "%%~nxf"=="test-theme.cpp" call set "THEME_SRCS=%%THEME_SRCS%% "%%f""
)

echo Compiling ornata-helper.exe...
"%CXX_CMD%" -std=c++17 -O2 -static -Wall -Wextra ^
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
goto :eof

:find_llvm_gxx
for /f "delims=" %%G in ('where g++ 2^>nul') do (
  if not defined CXX_CMD (
    "%%G" --version 2>nul | findstr /I "clang" >nul && set "CXX_CMD=%%G"
  )
)
if not defined CXX_CMD (
  for /d %%D in ("%LOCALAPPDATA%\Microsoft\WinGet\Packages\MartinStorsjo.LLVM-MinGW.UCRT*\llvm-mingw*\bin" "C:\llvm-mingw*\bin" "%ProgramFiles%\llvm-mingw*\bin") do (
    if not defined CXX_CMD if exist "%%D\g++.exe" set "CXX_CMD=%%D\g++.exe"
  )
)
exit /b 0
