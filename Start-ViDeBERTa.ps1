param([ValidateSet('diagnostics','frozen')][string]$Stage='frozen')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
if ($Stage -eq 'diagnostics') {
    $folder='runs/videberta_final_diagnostics_42'
    $scriptName='videberta_final_diagnostics.py'
} else {
    $folder='runs/videberta_frozen_probe_seed42'
    $scriptName='videberta_frozen.py'
}
if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {$_.CommandLine -match 'videberta_(frozen|final_diagnostics)\.py'}) {throw 'ViDeBERTa worker active'}
if (Test-Path "$folder/run.json") {throw 'Already scored'}
if ((Test-Path "$folder/progress.json") -and (Get-Content "$folder/progress.json" -Raw | ConvertFrom-Json).stage -eq 'complete') {throw 'Complete'}
if (!(Test-Path $folder)) {New-Item -ItemType Directory $folder | Out-Null}
$stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$env:PYTHONUTF8='1'
$p=Start-Process -WindowStyle Hidden -FilePath (Resolve-Path '.venv-videberta/Scripts/python.exe').Path -WorkingDirectory $PWD.Path -ArgumentList '-B','-u',$scriptName -RedirectStandardOutput "$PWD/$folder/$stamp.out" -RedirectStandardError "$PWD/$folder/$stamp.err" -PassThru
$p.Id
