$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

Write-Host "[1/3] Finding a compatible Python installation..." -ForegroundColor Cyan
$pythonExe = $null
$pyLauncher = Get-Command py.exe -ErrorAction SilentlyContinue

# Prefer stable Python 3.13. Avoid the 3.15 free-threaded default for now:
# GUI/dependency wheels may not yet be available for that interpreter.
if ($pyLauncher) {
    foreach ($version in @("3.13", "3.12", "3.14", "3.11")) {
        try {
            $resolved = (& $pyLauncher.Source "-$version" -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1)
            if ($LASTEXITCODE -eq 0 -and $resolved -and (Test-Path $resolved.Trim())) {
                $pythonExe = $resolved.Trim()
                Write-Host "Selected Python $version via py launcher." -ForegroundColor Green
                break
            }
        } catch { }
    }
}

# If the Python launcher has no suitable registered runtime, inspect PATH interpreters.
if (-not $pythonExe) {
    foreach ($commandName in @("python.exe", "python3.exe")) {
        foreach ($cmd in @(Get-Command $commandName -All -ErrorAction SilentlyContinue)) {
            $candidate = $cmd.Source
            if (-not $candidate -or $candidate -like "*\\Microsoft\\WindowsApps\\*") { continue }
            try {
                $versionText = (& $candidate --version 2>&1 | Out-String).Trim()
                if ($versionText -match "Python (\d+)\.(\d+)") {
                    $major = [int]$Matches[1]; $minor = [int]$Matches[2]
                    if (($major -gt 3) -or ($major -eq 3 -and $minor -ge 11)) {
                        if ($versionText -notmatch "3\.15") {
                            $pythonExe = (& $candidate -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1).Trim()
                            if ($pythonExe -and (Test-Path $pythonExe)) { break }
                        }
                    }
                }
            } catch { }
        }
        if ($pythonExe) { break }
    }
}

if (-not $pythonExe) {
    Write-Host "No compatible stable Python 3.11-3.14 interpreter was found." -ForegroundColor Red
    Write-Host "Your Python 3.15 installation is detected, but this prototype uses PySide6 wheels that may not support it yet."
    Write-Host "Install Python 3.13 (64-bit), then run this launcher again."
    exit 1
}

Write-Host "Using: $pythonExe" -ForegroundColor Green
$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "[2/3] Creating project-local virtual environment..."
    & $pythonExe -m venv (Join-Path $PSScriptRoot ".venv")
    if ($LASTEXITCODE -ne 0) { throw "Could not create the virtual environment." }
}

Write-Host "[2/3] Installing/checking dependencies..."
& $venvPython -m pip install --disable-pip-version-check -r (Join-Path $PSScriptRoot "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

Write-Host "[3/3] Starting Carson Cortana..."
& $venvPython (Join-Path $PSScriptRoot "main.py")
if ($LASTEXITCODE -ne 0) { throw "Carson Cortana exited with an error." }
