$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$folder="runs/mdeberta_frozen_probe_summary"
if (Test-Path "$folder/run.json") {throw 'Already complete'}
if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {$_.CommandLine -match 'mdeberta_(worker|fit|audit|alignment)(_v2)?\.py'}) {throw 'mDeBERTa-v3 running'}
if ((Get-PSDrive D).Free -lt 5GB) {throw 'Insufficient space'}
$env:PYTHONUTF8='1'
$env:HF_HUB_OFFLINE='1'
foreach ($stream in 'stdout','stderr') {
    $log="$folder/$stream.log"
    if(Test-Path $log) {Rename-Item -LiteralPath $log -NewName "$stream.$(Get-Date -Format yyyyMMdd_HHmmss_fff).log"}
}
$p=Start-Process -WindowStyle Hidden -FilePath (Resolve-Path '.venv-mdeberta/Scripts/python.exe').Path -WorkingDirectory $PWD.Path -ArgumentList '-B','-u','mdeberta_worker_v2.py' -RedirectStandardOutput "$PWD/$folder/stdout.log" -RedirectStandardError "$PWD/$folder/stderr.log" -PassThru
$p.Id
