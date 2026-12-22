param([ValidateSet('Offline','Production','Development')][string]$Mode='Offline',[ValidateRange(1024,65535)][int]$Port=4173,[switch]$NoBrowser)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 $env:NEXT_TELEMETRY_DISABLED='1'
 $url="http://127.0.0.1:$Port/"
 $state=Join-Path $PSScriptRoot '.server.json'
 if(Test-Path -LiteralPath $state){
  $old=Get-Content -Raw -LiteralPath $state | ConvertFrom-Json
  if(Get-Process -Id $old.id -ErrorAction SilentlyContinue){throw 'Run Stop-Dashboard.ps1 first.'}
 }
 $probe=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,$Port)
 try {$probe.Start()} finally {$probe.Stop()}
 if($Mode -eq 'Development'){
  npm.cmd run data
  if($LASTEXITCODE){throw 'Invalid research snapshot'}
  $arguments="node_modules/next/dist/bin/next dev --webpack -H 127.0.0.1 -p $Port"
 } else {
  if($Mode -eq 'Production'){ & "$PSScriptRoot/Build-Dashboard.ps1" }
  if(!(Test-Path -LiteralPath 'out/index.html')){throw 'Run Setup-Dashboard.ps1 first.'}
  $arguments="scripts/serve.mjs $Port"
 }
 $proc=Start-Process -FilePath (Get-Command node.exe).Source -ArgumentList $arguments -WorkingDirectory $PSScriptRoot -PassThru -WindowStyle Hidden
 @{id=$proc.Id;started=$proc.StartTime.ToUniversalTime().Ticks.ToString();url=$url} | ConvertTo-Json | Set-Content -LiteralPath $state -Encoding ascii
 for($i=0;$i -lt 80;$i++){
  Start-Sleep -Milliseconds 250
  if($proc.HasExited){throw 'Node exited. Check port or run npm.cmd run preview.'}
  try {$response=Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 4} catch {continue}
  if($response.StatusCode -eq 200){Write-Output $url; if(!$NoBrowser){Start-Process $url}; return}
 }
 throw 'Timeout. Run Stop-Dashboard.ps1.'
} finally {Pop-Location}
