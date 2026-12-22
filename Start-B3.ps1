$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$dir=Join-Path $PWD 'runs/multi_attribute_b3'
New-Item -Path $dir -ItemType Directory -Force | Out-Null
if (Test-Path "$dir/complete.json") { Write-Output 'B3 completed'; return }
$active=Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'b3_(runner|encoder|probe|report)\.py' }
if ($active) { Write-Output 'B3 active';return }
$env:PYTHONUTF8='1'
$py=(Resolve-Path '.venv/Scripts/python.exe').Path
$p=Start-Process -WindowStyle Hidden -FilePath $py -WorkingDirectory $PWD.Path -ArgumentList '-B','-u','b3_start.py' -PassThru
Write-Output "Launcher PID $($p.Id). Active runner PID is in $dir/pid.txt"
