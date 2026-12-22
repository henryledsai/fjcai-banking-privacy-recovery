param([ValidateSet(43,44)][int]$Seed=43)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
if ((Get-PSDrive D).Free -lt 4GB) {throw 'Insufficient space'}
$folder="runs/videberta_frozen_probe_seed$Seed"
if (!(Test-Path $folder)) {New-Item -ItemType Directory $folder | Out-Null}
if ((Test-Path "$folder/run.json") -and (Get-Content "$folder/run.json" -Raw | ConvertFrom-Json).status -eq 'complete') {throw 'Already complete'}
$stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$env:PYTHONUTF8='1'
$env:HF_HUB_OFFLINE='1'
$p=Start-Process -WindowStyle Hidden -FilePath (Resolve-Path '.venv-videberta/Scripts/python.exe').Path -WorkingDirectory $PWD.Path -ArgumentList '-B','-u','vi_worker.py',$Seed -RedirectStandardOutput "$PWD/$folder/$stamp.out" -RedirectStandardError "$PWD/$folder/$stamp.err" -PassThru
$p.Id
