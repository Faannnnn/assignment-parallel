<#
.SYNOPSIS
Helper script for recording the mandatory 2-3 minute video demonstration.
Runs Part A (DOS), Part B (DFS), Part C (DWBS), and stopped-server fault handling
in sequence with pauses so you can narrate cleanly while screen recording.
#>

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$code = Join-Path $root "submission\source_code"

function Pause-Step($title) {
    Write-Host ""
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host " $title" -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan
    Read-Host "Press ENTER to run this demo step"
}

Pause-Step "SCENE 1: Project Structure"
Get-ChildItem -Path $code -Recurse -Depth 2 | Select-Object FullName

Pause-Step "SCENE 2: Part A - Distributed Object System (Java RMI)"
$dosDir = Join-Path $code "part_a_dos"
$dosSrv = Start-Process java -ArgumentList "-cp out dcrms.server.FacilityServer --host 127.0.0.1 --port 1099" -WorkingDirectory $dosDir -PassThru -WindowStyle Minimized
Start-Sleep -Seconds 2
Push-Location $dosDir
java -cp out dcrms.client.FacilityClient --host 127.0.0.1 --port 1099 --demo
Pop-Location
Stop-Process -Id $dosSrv.Id -Force

Pause-Step "SCENE 3: Part B - Distributed File System (TCP Sockets)"
$dfsDir = Join-Path $code "part_b_dfs"
$dfsSrv = Start-Process python -ArgumentList "server.py --host 0.0.0.0 --port 9100" -WorkingDirectory $dfsDir -PassThru -WindowStyle Minimized
Start-Sleep -Seconds 2
Push-Location $dfsDir
python demo.py --host 127.0.0.1 --port 9100
Pop-Location
Stop-Process -Id $dfsSrv.Id -Force

Pause-Step "SCENE 4: Part C - Distributed Web-based System (FastAPI REST)"
$dwbsDir = Join-Path $code "part_c_dwbs"
$dwbsSrv = Start-Process python -ArgumentList "server.py --host 127.0.0.1 --port 8000" -WorkingDirectory $dwbsDir -PassThru -WindowStyle Minimized
Start-Sleep -Seconds 2
Push-Location $dwbsDir
python client.py --base-url http://127.0.0.1:8000 --demo
Pop-Location
Stop-Process -Id $dwbsSrv.Id -Force

Pause-Step "SCENE 5: Server-Stopped Fault Handling (DOS & DWBS Offline)"
Push-Location $dosDir
java -cp out dcrms.client.FacilityClient --host 127.0.0.1 --port 1099 --demo
Pop-Location

Write-Host "`nVideo Demo Sequence Complete!" -ForegroundColor Green
