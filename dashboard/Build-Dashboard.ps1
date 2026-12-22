$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 $env:NEXT_TELEMETRY_DISABLED='1'
 npm.cmd run build
 if($LASTEXITCODE){throw 'Export failed. Do not use an older export.'}
} finally {Pop-Location}
