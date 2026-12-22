$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$dir=Join-Path $PWD 'runs/extended_attribute_b3_4'
if(Test-Path "$dir/complete.json"){Write-Output 'Already complete';return}
if((Test-Path "$dir/manifest.json") -and (Test-Path "$dir/audit.json")){
 $result=Get-Content "$dir/audit.json" -Raw | ConvertFrom-Json
 if($result.status -eq 'partial'){Write-Output "Partial audit sealed. $($result.valid)/144 valid. Failed branches require a separate decision.";return}
}
$active=Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {$_.CommandLine -match 'b34_(run|gpu|probe|audit|publish)\.py'}
if($active){Write-Output "B3.4 already active $($active.ProcessId)";return}
$env:PYTHONUTF8='1'
$py=(Resolve-Path '.venv/Scripts/python.exe').Path
$p=Start-Process -FilePath $py -ArgumentList '-B','-u','b34_run.py' -WorkingDirectory $PWD.Path -WindowStyle Hidden -PassThru
Write-Output "Start PID $($p.Id). Check progress.json for Python PID."

