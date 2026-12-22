$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'phobert_series\.py|phobert_official\.py|phobert_diagnostics_seed4[34]' }) { throw 'PhoBERT active' }
$folder='runs/phobert_official_summary'
if (!(Test-Path $folder)) { New-Item -ItemType Directory $folder | Out-Null }
$stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$p=Start-Process -WindowStyle Hidden -FilePath (Resolve-Path '.venv-phobert/Scripts/python.exe').Path -WorkingDirectory $PWD.Path -ArgumentList '-B','-u','phobert_series.py' -RedirectStandardOutput "$PWD/$folder/runner_$stamp.out" -RedirectStandardError "$PWD/$folder/runner_$stamp.err" -PassThru
$p.Id
