$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 $env:NEXT_TELEMETRY_DISABLED='1'
 foreach($step in 'data','typecheck','lint','test','build','smoke'){
 npm.cmd run $step
 if($LASTEXITCODE){throw "Failed: $step"}
 }
} finally {Pop-Location}
