$d=Join-Path $PSScriptRoot 'runs/extended_attribute_b3_4'
if(Test-Path "$d/progress.json"){
 $s=Get-Content -Raw "$d/progress.json" | ConvertFrom-Json
 $s | Format-List
 Get-Process -Id $s.pid -ErrorAction SilentlyContinue | Select-Object Id,StartTime,CPU
}
Get-Content "$d/gpu_monitoring.csv" -Tail 2 -ErrorAction SilentlyContinue
Get-Content "$d/execution.log" -Tail 3 -ErrorAction SilentlyContinue
Get-Content "$d/error.log" -Tail 3 -ErrorAction SilentlyContinue
