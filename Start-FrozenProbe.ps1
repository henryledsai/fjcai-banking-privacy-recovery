$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$d='runs/phobert_frozen_probe_seed42'
if (Test-Path "$d/run.json") { throw 'Already scored. Check run.json' }
if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {$_.CommandLine -match 'frozen_probe\.py'}) { throw 'Worker active' }
if (!(Test-Path $d)) { New-Item -ItemType Directory $d | Out-Null }
$stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$p=Start-Process -WindowStyle Hidden -FilePath (Resolve-Path '.venv-phobert/Scripts/python.exe').Path -WorkingDirectory $PWD.Path -ArgumentList '-B','-u','frozen_probe.py' -RedirectStandardOutput "$PWD/$d/stdout_$stamp.log" -RedirectStandardError "$PWD/$d/stderr_$stamp.log" -PassThru
$p.Id
