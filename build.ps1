param([string]$Python = '', [switch]$SkipInstall)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (-not $Python) {
        if (-not (Test-Path '.venv\Scripts\python.exe')) {
            py -3.13 -m venv .venv
            if ($LASTEXITCODE) { throw 'Python 3.13 is required' }
        }
        $Python = (Resolve-Path '.venv\Scripts\python.exe').Path
    }
    if (-not $SkipInstall) {
        & $Python -m pip install -r requirements-dev.txt
        if ($LASTEXITCODE) { throw 'Dependency installation failed' }
    }
    & $Python -m pytest -q
    if ($LASTEXITCODE) { throw 'Tests failed' }
    & $Python -m PyInstaller --noconfirm --clean M67-RGB-Studio-Next.spec
    if ($LASTEXITCODE) { throw 'Build failed' }
    Write-Output 'Built dist\M67-RGB-Studio-Next\M67-RGB-Studio-Next.exe'
} finally { Pop-Location }
