param(
    [string]$Version = "",
    [switch]$PublishRelease
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

if ([string]::IsNullOrWhiteSpace($Version)) {
    try {
        $Version = (git describe --tags --abbrev=0 2>$null).Trim()
    } catch {}
    if ([string]::IsNullOrWhiteSpace($Version)) {
        $Version = "v1.3.2"
    }
}
if (-not $Version.StartsWith("v")) {
    $Version = "v$Version"
}

$stage = Join-Path $env:TEMP "razer-ornata-v3x-stage"
$appDir = Join-Path $stage "app"
$downloads = (New-Object -ComObject Shell.Application).NameSpace("shell:Downloads").Self.Path
if (-not (Test-Path $downloads)) { $downloads = [Environment]::GetFolderPath("Desktop") }
$zipOut = Join-Path $downloads "razer-ornata-v3x-$Version-windows.zip"

Remove-Item $stage -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item $zipOut -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path $appDir -Force | Out-Null

Copy-Item *.exe, *.tsv, *.txt, *.ico, *.png -Destination $appDir -Force
git ls-files "*.py" | ForEach-Object { Copy-Item $_ -Destination $appDir -Force }
foreach ($sub in @("palettes", "wow-themes", "win32")) {
    if (Test-Path $sub) {
        Copy-Item $sub -Destination (Join-Path $appDir $sub) -Recurse -Force
    }
}
Get-ChildItem $appDir -Filter "*.cpp" -Recurse | Remove-Item -Force
Get-ChildItem $appDir -Filter "*.h" -Recurse | Remove-Item -Force
Get-ChildItem $appDir -Filter "__pycache__" -Recurse | Remove-Item -Recurse -Force

$startBat = @(
    '@echo off',
    'setlocal',
    'cd /d "%~dp0app"',
    'set PYTHONPATH=%CD%;%PYTHONPATH%',
    '',
    'set "PYTHONW_CMD="',
    'for %%P in (',
    '    "%LOCALAPPDATA%\Programs\Python\Python313\pythonw.exe"',
    '    "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe"',
    '    "%LOCALAPPDATA%\Programs\Python\Python311\pythonw.exe"',
    '    "%ProgramFiles%\Python313\pythonw.exe"',
    '    "%ProgramFiles%\Python312\pythonw.exe"',
    '    "%ProgramFiles%\Python311\pythonw.exe"',
    ') do (',
    '    if not defined PYTHONW_CMD if exist %%~P set "PYTHONW_CMD=%%~P"',
    ')',
    '',
    'if not defined PYTHONW_CMD (',
    '    for /f "delims=" %%W in (''where pyw 2^>nul'') do (',
    '        echo "%%W" | findstr /I /C:"WindowsApps" >nul || (',
    '            if not defined PYTHONW_CMD set "PYTHONW_CMD=%%W"',
    '        )',
    '    )',
    ')',
    'if not defined PYTHONW_CMD (',
    '    for /f "delims=" %%W in (''where pythonw 2^>nul'') do (',
    '        echo "%%W" | findstr /I /C:"WindowsApps" >nul || (',
    '            if not defined PYTHONW_CMD set "PYTHONW_CMD=%%W"',
    '        )',
    '    )',
    ')',
    '',
    'if not defined PYTHONW_CMD (',
    '    powershell -NoProfile -ExecutionPolicy Bypass -Command ^',
    '      "Add-Type -AssemblyName System.Windows.Forms; " ^',
    '      "$res = [System.Windows.Forms.MessageBox]::Show(''Python 3 is required to run Razer Ornata V3 X, but was not found on this PC.'' + [Environment]::NewLine + [Environment]::NewLine + ''Would you like to install Python 3.12 automatically now?'', ''Razer Ornata V3 X - Python Required'', [System.Windows.Forms.MessageBoxButtons]::YesNo, [System.Windows.Forms.MessageBoxIcon]::Question); " ^',
    '      "if ($res -eq ''Yes'') { " ^',
    '      "  if (Get-Command winget -ErrorAction SilentlyContinue) { " ^',
    '      "    Start-Process -FilePath ''winget'' -ArgumentList ''install --id Python.Python.3.12 -e --source winget --accept-package-agreements --accept-source-agreements'' -Wait; " ^',
    '      "    exit 0 " ^',
    '      "  } else { " ^',
    '      "    Start-Process ''https://python.org''; " ^',
    '      "    exit 2 " ^',
    '      "  } " ^',
    '      "} else { exit 1 }"',
    '    if errorlevel 2 exit /b 1',
    '    if errorlevel 1 exit /b 1',
    '    for %%P in (',
    '        "%LOCALAPPDATA%\Programs\Python\Python313\pythonw.exe"',
    '        "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe"',
    '        "%ProgramFiles%\Python313\pythonw.exe"',
    '        "%ProgramFiles%\Python312\pythonw.exe"',
    '    ) do (',
    '        if not defined PYTHONW_CMD if exist %%~P set "PYTHONW_CMD=%%~P"',
    '    )',
    ')',
    '',
    'if not defined PYTHONW_CMD (',
    '    powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.MessageBox]::Show(''Python 3 could not be located automatically. Please install Python 3 from python.org and try again.'', ''Razer Ornata V3 X'', ''OK'', ''Error'')"',
    '    exit /b 1',
    ')',
    '',
    'tasklist /FI "IMAGENAME eq ornata-helper.exe" 2>NUL | find /I "ornata-helper.exe" >NUL',
    'if errorlevel 1 (',
    '    powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath ''.\ornata-helper.exe'' -WindowStyle Hidden"',
    '    timeout /t 1 /nobreak >nul',
    ')',
    '',
    'start "" "%PYTHONW_CMD%" ornata-gui.py %*'
)
Set-Content -Encoding ASCII -Path (Join-Path $stage "Start Razer Ornata V3 X.bat") -Value $startBat

$shortcutBat = @(
    '@echo off',
    'setlocal',
    'set "ROOT_DIR=%~dp0"',
    'if "%ROOT_DIR:~-1%"=="\" set "ROOT_DIR=%ROOT_DIR:~0,-1%"',
    '',
    'powershell -NoProfile -ExecutionPolicy Bypass -Command ^',
    '  "$ws = New-Object -ComObject WScript.Shell; " ^',
    '  "$startMenu = [Environment]::GetFolderPath(''Programs'') + ''\Razer Ornata V3 X.lnk''; " ^',
    '  "$desktop = [Environment]::GetFolderPath(''Desktop'') + ''\Razer Ornata V3 X.lnk''; " ^',
    '  "foreach ($lnkPath in @($startMenu, $desktop)) { " ^',
    '  "  $s = $ws.CreateShortcut($lnkPath); " ^',
    '  "  $s.TargetPath = ''%ROOT_DIR%\Start Razer Ornata V3 X.bat''; " ^',
    '  "  $s.WorkingDirectory = ''%ROOT_DIR%\app''; " ^',
    '  "  $s.IconLocation = ''%ROOT_DIR%\app\ornata.ico,0''; " ^',
    '  "  $s.WindowStyle = 7; " ^',
    '  "  $s.Description = ''Razer Ornata V3 X Control Panel''; " ^',
    '  "  $s.Save(); " ^',
    '  "}"',
    '',
    'echo [OK] Created Start Menu and Desktop shortcuts for Razer Ornata V3 X!',
    'pause'
)
Set-Content -Encoding ASCII -Path (Join-Path $stage "Install Start Menu & Desktop Shortcuts.bat") -Value $shortcutBat

Copy-Item README.md -Destination $stage -Force
if (Test-Path "docs") {
    Copy-Item "docs" -Destination (Join-Path $stage "docs") -Recurse -Force
}

Compress-Archive -Path "$stage\*" -DestinationPath $zipOut
Remove-Item $stage -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "[OK] Clean Windows release ZIP built at: $zipOut"

function Find-GhCli {
    $cmd = Get-Command gh -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    foreach ($p in @(
        "$env:ProgramFiles\GitHub CLI\gh.exe",
        "$env:LOCALAPPDATA\Programs\GitHub CLI\gh.exe"
    )) {
        if (Test-Path $p) { return $p }
    }
    return $null
}

$doPublish = $PublishRelease.IsPresent
if (-not $doPublish) {
    $ans = Read-Host "Publish or update GitHub Release $Version now? [y/N]"
    if ($ans -match "^[yY]") { $doPublish = $true }
}

if ($doPublish) {
    $ghExe = Find-GhCli
    if (-not $ghExe) {
        Write-Host "[INFO] GitHub CLI (gh) not found on this PC."
        if (Get-Command winget -ErrorAction SilentlyContinue) {
            $inst = Read-Host "Install GitHub CLI via winget now? [Y/n]"
            if ($inst -notmatch "^[nN]") {
                winget install --id GitHub.cli -e --source winget --accept-package-agreements --accept-source-agreements
                $ghExe = Find-GhCli
            }
        }
    }
    if (-not $ghExe) {
        Write-Warning "GitHub CLI (gh) is unavailable. Upload $zipOut manually at https://github.com"
        exit 0
    }

    & $ghExe auth status 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[INFO] Please sign in to GitHub CLI..."
        & $ghExe auth login
    }

    $notes = "Release $Version"
    if (Test-Path "CHANGELOG.md") {
        $clRaw = Get-Content "CHANGELOG.md" -Raw -Encoding UTF8
        $escapedVer = [regex]::Escape($Version)
        if ($clRaw -match "(?ms)^##\s+$escapedVer\s*\r?\n(.*?)(?=^##\s+|\z)") {
            $notes = $Matches[1].Trim()
        }
    }
    $notesFile = Join-Path $env:TEMP "ornata-release-$Version.md"
    [System.IO.File]::WriteAllText($notesFile, $notes, [System.Text.UTF8Encoding]::new($false))

    & $ghExe release view $Version 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        & $ghExe release upload $Version "$zipOut" --clobber
        & $ghExe release edit $Version --notes-file "$notesFile"
        Write-Host "[OK] Updated GitHub Release $Version with $zipOut"
    } else {
        & $ghExe release create $Version "$zipOut" --title "$Version" --notes-file "$notesFile"
        Write-Host "[OK] Published GitHub Release $Version with $zipOut"
    }
    Remove-Item $notesFile -Force -ErrorAction SilentlyContinue
}
