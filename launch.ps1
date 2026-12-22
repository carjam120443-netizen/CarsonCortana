$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

Write-Host "[1/3] Finding Python 3.11 or newer..." -ForegroundColor Cyan
$candidates = New-Object System.Collections.Generic.List[object]

foreach ($commandName in @("python.exe", "python3.exe", "py.exe")) {
    foreach ($cmd in @(Get-Command $commandName -All -ErrorAction SilentlyContinue)) {
        if ($cmd.Source -and $cmd.Source -notlike "*\\Microsoft\\WindowsApps\\*") {
            $candidates.Add([pscustomobject]@{ Path = $cmd.Source; Launcher = ($commandName -eq "py.exe") })
        }
    }
}

$registryRoots = @(
    "HKCU:\Software\Python\PythonCore",
    "HKLM:\Software\Python\PythonCore",
    "HKLM:\Software\WOW6432Node\Python\PythonCore"
)
foreach ($root in $registryRoots) {
    if (Test-Path $root) {
        Get-ChildItem $root -ErrorAction SilentlyContinue | ForEach-Object {
            $installKey = Join-Path $_.PSPath "InstallPath"
            if (Test-Path $installKey) {
                $install = (Get-ItemProperty $installKey -ErrorAction SilentlyContinue).ExecutablePath
                if (-not $install) {
                    $install = Join-Path (Get-ItemProperty $installKey).'(default)' "python.exe"
                }
                if ($install -and (Test-Path $install)) {
                    $candidates.Add([pscustomobject]@{ Path = $install; Launcher = $false })
                }
            }
        }
    }
}

$pythonExe = $null
foreach ($candidate in $candidates) {
    try {
        if ($candidate.Launcher) {
            $resolved = (& $candidate.Path -3 -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1)
        } else {
            $resolved = (& $candidate.Path -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1)
        }
        if ($LASTEXITCODE -eq 0 -and $resolved -and (Test-Path $resolved)) {
            $versionText = (& $resolved --version 2>&1 | Out-String).Trim()
            if ($versionText -match "Python (\d+)\.(\d+)") {
                $major = [int]$Matches[1]
                $minor = [int]$Matches[2]
                if (($major -gt 3) -or ($major -eq 3 -and $minor -ge 11)) {
                    $pythonExe = $resolved.Trim()
                    break
                }
            }
        }
    } catch {
        continue
    }
}

if (-not $pythonExe) {
    Write-Host "Python 3.11+ was not found in PATH or the standard Python install registry." -ForegroundColor Red
    Write-Host "If Python is installed, open a terminal and run: py --list"
    Write-Host "You can also install Python from https://www.python.org/downloads/"
    exit 1
}

Write-Host "Using: $pythonExe" -ForegroundColor Green

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "[2/3] Creating project-local Python environment..."
    & $pythonExe -m venv (Join-Path $PSScriptRoot ".venv")
    if ($LASTEXITCODE -ne 0) { throw "Could not create the virtual environment." }
}

Write-Host "[2/3] Installing/checking project dependencies..."
& $venvPython -m pip install --disable-pip-version-check -r (Join-Path $PSScriptRoot "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

Write-Host "[3/3] Starting Carson Cortana..."
& $venvPython (Join-Path $PSScriptRoot "main.py")
if ($LASTEXITCODE -ne 0) { throw "Carson Cortana exited with an error." }
