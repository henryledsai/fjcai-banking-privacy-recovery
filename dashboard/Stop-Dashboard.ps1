$ErrorActionPreference='Stop'
$file=Join-Path $PSScriptRoot '.server.json'
if(!(Test-Path -LiteralPath $file)){return}
$state=Get-Content -Raw -LiteralPath $file | ConvertFrom-Json
$p=Get-Process -Id $state.id -ErrorAction SilentlyContinue
if($p){
 if($p.ProcessName -ne 'node' -or $p.StartTime.ToUniversalTime().Ticks.ToString() -ne $state.started){throw 'Process identity changed. Refusing to stop.'}
 $procInfo=Get-CimInstance Win32_Process -Filter "ProcessId = $($p.Id)"
 if($procInfo.CommandLine -notmatch 'scripts/serve.mjs|node_modules/next/dist/bin/next dev'){throw 'Unrecognized process'}
 Stop-Process -InputObject $p
 $p.WaitForExit(5000) | Out-Null
}
Remove-Item -LiteralPath $file
