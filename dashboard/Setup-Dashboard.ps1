$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 $env:NEXT_TELEMETRY_DISABLED='1'
 node --version
 npm.cmd ci --no-audit --no-fund
 if($LASTEXITCODE){throw 'npm ci failed'}
 & "$PSScriptRoot/Build-Dashboard.ps1"
} finally {Pop-Location}
