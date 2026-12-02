# Stop Swaga Flask (port 5000 + orphan run.py from this repo)
$ErrorActionPreference = "SilentlyContinue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendMarker = (Join-Path $Root "fashion-store\backend").ToLowerInvariant()

Write-Host ""
Write-Host "Останавливаю Swaga (порт 5000)..." -ForegroundColor Cyan

function Stop-Port([int]$Port) {
    $conns = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    foreach ($c in $conns) {
        $procId = $c.OwningProcess
        if ($procId -and $procId -ne 0) {
            $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
            Write-Host ("  порт {0}: PID {1} ({2})" -f $Port, $procId, $proc.ProcessName)
            Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
        }
    }
}

function Stop-ProjectRunPy {
    # Kill leftover run.py from this repo even if they no longer hold :5000
    # (debug reloader / double start.bat left orphans after Locust).
    $procs = Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" -ErrorAction SilentlyContinue
    foreach ($p in $procs) {
        $cmd = [string]$p.CommandLine
        if (-not $cmd) { continue }
        if ($cmd -notmatch 'run\.py') { continue }
        $cmdLower = $cmd.ToLowerInvariant()
        if ($cmdLower -notlike "*$BackendMarker*" -and $cmdLower -notlike "*kurscach*fashion-store*backend*") {
            # Relative ".venv\Scripts\python.exe" run.py: match by cwd via ExecutablePath
            $exe = [string]$p.ExecutablePath
            if (-not $exe -or $exe.ToLowerInvariant() -notlike "*$BackendMarker*") {
                continue
            }
        }
        Write-Host ("  run.py: PID {0}" -f $p.ProcessId)
        Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
    }
}

Stop-Port 5000
Stop-ProjectRunPy
Start-Sleep -Seconds 1
Stop-Port 5000
Stop-ProjectRunPy
Write-Host "Готово." -ForegroundColor Green
Write-Host ""
