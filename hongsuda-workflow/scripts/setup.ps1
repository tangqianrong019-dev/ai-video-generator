param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$tempRoot = Join-Path $projectRoot 'runtime/temp'
New-Item -ItemType Directory -Path $tempRoot -Force | Out-Null
$env:TEMP = $tempRoot
$env:TMP = $tempRoot
$env:PIP_CACHE_DIR = Join-Path $projectRoot 'runtime/pip-cache'
$env:npm_config_cache = Join-Path $projectRoot 'runtime/npm-cache'
Push-Location $projectRoot
try {
    & $Python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment setup failed' }
    & ./.venv/Scripts/python.exe -m pip install -r requirements-core.txt
    if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed' }
    & npm.cmd ci --ignore-scripts
    if ($LASTEXITCODE -ne 0) { throw 'Node dependency installation failed' }
    & ./.venv/Scripts/python.exe scripts/video_tools.py doctor
    if ($LASTEXITCODE -ne 0) { throw 'Runtime check failed; install missing tools before rendering' }
} finally { Pop-Location }
