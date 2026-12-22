$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$d='runs/phobert_frozen_probe_summary'
if (!(Test-Path $d)) { New-Item -ItemType Directory $d | Out-Null }
if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {$_.CommandLine -match 'frozen_series\.py|frozen_probe\.py'}) { throw 'Worker active' }
$stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$p=Start-Process -WindowStyle Hidden -FilePath (Resolve-Path '.venv-phobert/Scripts/python.exe').Path -WorkingDirectory $PWD.Path -ArgumentList '-B','-u','frozen_series.py' -RedirectStandardOutput "$PWD/$d/runner_$stamp.out" -RedirectStandardError "$PWD/$d/runner_$stamp.err" -PassThru
$p.Id
