param([Parameter(ValueFromRemainingArguments=$true)][string[]]$FilmArgs)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$runtimeRoot = Join-Path $projectRoot 'runtime'
$env:OPENFILM_HOME = Join-Path $runtimeRoot 'openfilm-config'
$env:OPENFILM_LIBRARY = Join-Path $runtimeRoot 'library'
$env:OPENFILM_EXPORTS = Join-Path $projectRoot 'output'
$env:OPENFILM_SAVED = Join-Path $runtimeRoot 'saved'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $runtimeRoot 'browsers'
$env:npm_config_cache = Join-Path $runtimeRoot 'npm-cache'
$env:TEMP = Join-Path $runtimeRoot 'temp'
$env:TMP = $env:TEMP
foreach ($directory in @($runtimeRoot, $env:OPENFILM_HOME, $env:OPENFILM_LIBRARY, $env:OPENFILM_EXPORTS, $env:OPENFILM_SAVED, $env:PLAYWRIGHT_BROWSERS_PATH, $env:npm_config_cache, $env:TEMP)) {
    New-Item -ItemType Directory -Path $directory -Force | Out-Null
}
& node (Join-Path $projectRoot 'vendor/openfilm/bin/openfilm.mjs') @FilmArgs
exit $LASTEXITCODE
