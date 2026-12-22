$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$d='runs/videberta_frozen_probe_seed43'
$worker=Get-Content "$d/worker.json" -Raw | ConvertFrom-Json
Wait-Process -Id $worker.pid -ErrorAction SilentlyContinue
if ((Get-Content "$d/worker.json" -Raw | ConvertFrom-Json).stage -eq 'complete') {
    & "$PSScriptRoot/Start-ViSeries.ps1" -Seed 44
}
