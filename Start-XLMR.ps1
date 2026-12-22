$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$folder="runs/xlmr_frozen_probe_summary"
if (Test-Path "$folder/run.json") {throw 'Already complete'}
if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {$_.CommandLine -match 'xlmr_(worker|fit|audit|alignment)\.py'}) {throw 'XLM-R running'}
if ((Get-PSDrive D).Free -lt 5GB) {throw 'Insufficient space'}
$env:PYTHONUTF8='1'
$env:HF_HUB_OFFLINE='1'
foreach ($stream in 'stdout','stderr') {
    $log="$folder/$stream.log"
    if(Test-Path $log) {Rename-Item -LiteralPath $log -NewName "$stream.$(Get-Date -Format yyyyMMdd_HHmmss_fff).log"}
}
$p=Start-Process -WindowStyle Hidden -FilePath (Resolve-Path '.venv-videberta/Scripts/python.exe').Path -WorkingDirectory $PWD.Path -ArgumentList '-B','-u','xlmr_worker.py' -RedirectStandardOutput "$PWD/$folder/stdout.log" -RedirectStandardError "$PWD/$folder/stderr.log" -PassThru
$p.Id
