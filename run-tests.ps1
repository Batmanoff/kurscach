# Swaga tests (Windows)
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("smoke", "selenium", "locust", "postman", "all")]
    [string]$Mode
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Backend = Join-Path $Root "fashion-store\backend"
$VenvPython = Join-Path $Backend ".venv\Scripts\python.exe"
$PostmanCollection = Join-Path $Root "docs\kursovaya\postman\Swaga.postman_collection.json"
$SiteUrl = if ($env:SITE_PUBLIC_URL) { $env:SITE_PUBLIC_URL.TrimEnd("/") } else { "http://127.0.0.1:5000" }
$script:NativeExit = 0

function Write-Ru([string]$msg, [string]$color = "White") {
    Write-Host $msg -ForegroundColor $color
}

function Find-Python {
    # Prefer py launcher; skip Microsoft Store stubs that only print "Python"
    foreach ($cmd in @("py -3", "py", "python", "python3")) {
        try {
            $parts = $cmd -split " "
            $exe = $parts[0]
            $verArgs = @($parts | Select-Object -Skip 1) + @("--version")
            $out = & $exe @verArgs 2>&1 | Out-String
            if ($out -match "Python 3\.\d+") { return $cmd }
        } catch { }
    }
    return $null
}

function Invoke-Native {
    # Run external exe; print to host; store exit in $script:NativeExit (NOT via return/pipeline).
    # Don't name exe param FilePath: -f binds to -FilePath and breaks locust -f ....
    param(
        [Parameter(Mandatory = $true)]
        [string]$Exe,
        [Parameter(Mandatory = $false)]
        [string[]]$ArgumentList = @()
    )
    $script:NativeExit = 0
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        # Out-Host keeps stdout off the success stream so callers don't capture pytest text as $code
        & $Exe @ArgumentList 2>&1 | ForEach-Object {
            if ($_ -is [System.Management.Automation.ErrorRecord]) {
                $t = $_.ToString()
                if ($t) { Write-Host $t }
            } else {
                Write-Host $_
            }
        } | Out-Null
        if ($null -ne $LASTEXITCODE) {
            $script:NativeExit = [int]$LASTEXITCODE
        }
    } finally {
        $ErrorActionPreference = $prevEap
    }
}

function Get-NativeExit {
    return [int]$script:NativeExit
}

function Ensure-Venv {
    if (-not (Test-Path $Backend)) {
        Write-Ru "Нет папки: $Backend" "Red"
        exit 1
    }

    if (-not (Test-Path $VenvPython)) {
        $py = Find-Python
        if (-not $py) {
            Write-Ru "Python 3 не нашёл. Поставь с python.org (Add to PATH)" "Red"
            Write-Ru "или: winget install Python.Python.3.12" "Yellow"
            exit 1
        }
        Write-Ru "Делаю .venv ($py)..." "Yellow"
        $parts = $py -split " "
        if ($parts.Count -gt 1) { & $parts[0] $parts[1] -m venv "$Backend\.venv" }
        else { & $parts[0] -m venv "$Backend\.venv" }
        if (-not (Test-Path $VenvPython)) {
            Write-Ru ".venv не создался" "Red"
            exit 1
        }
    }

    Write-Ru "pip install..." "Yellow"
    Invoke-Native -Exe $VenvPython -ArgumentList @("-m", "pip", "install", "--upgrade", "pip", "--quiet")
    if ((Get-NativeExit) -ne 0) {
        Write-Ru "pip upgrade упал ($(Get-NativeExit))" "Red"
        exit (Get-NativeExit)
    }
    Invoke-Native -Exe $VenvPython -ArgumentList @(
        "-m", "pip", "install",
        "-r", "$Backend\requirements.txt",
        "-r", "$Backend\requirements-dev.txt",
        "--quiet"
    )
    if ((Get-NativeExit) -ne 0) {
        Write-Ru "pip install упал ($(Get-NativeExit))" "Red"
        exit (Get-NativeExit)
    }
    Write-Ru "venv ок: $VenvPython" "Green"
}

function Test-SiteUp {
    try {
        $r = Invoke-WebRequest -Uri "$SiteUrl/api/health" -UseBasicParsing -TimeoutSec 5
        return ($r.StatusCode -eq 200)
    } catch {
        return $false
    }
}

function Require-Site {
    if (-not (Test-SiteUp)) {
        Write-Ru "Сервер не отвечает: $SiteUrl" "Red"
        Write-Ru "Ошибка - сначала start.bat (или SITE_PUBLIC_URL)" "Yellow"
        exit 1
    }
    Write-Ru "Сервер ок: $SiteUrl" "Green"
}

function Invoke-Smoke {
    Write-Ru ""
    Write-Ru "Гоняю smoke" "Cyan"
    Push-Location $Backend
    try {
        Invoke-Native -Exe $VenvPython -ArgumentList @("-m", "pytest", "-v", "tests\test_smoke.py")
        return (Get-NativeExit)
    } finally {
        Pop-Location
    }
}

function Invoke-Selenium {
    Write-Ru ""
    Write-Ru "Selenium" "Cyan"
    Require-Site
    $env:SITE_PUBLIC_URL = $SiteUrl
    Push-Location $Backend
    try {
        Invoke-Native -Exe $VenvPython -ArgumentList @("-m", "pytest", "-v", "tests\e2e\test_selenium_ui.py")
        return (Get-NativeExit)
    } finally {
        Pop-Location
    }
}

function Write-LocustSummary {
    param(
        [string]$ReportsDir,
        [int]$Users,
        [int]$SpawnRate
    )
    $reqs = "?"
    $fails = "?"
    $statsPath = Join-Path $ReportsDir "load_stats.csv"
    if (Test-Path $statsPath) {
        try {
            $rows = Import-Csv -Path $statsPath
            $agg = $rows | Where-Object { $_.Name -eq "Aggregated" } | Select-Object -Last 1
            if ($agg) {
                $reqs = $agg."Request Count"
                $fails = $agg."Failure Count"
            }
        } catch { }
    }
    Write-Ru ""
    Write-Ru "итог: $Users юзеров (spawn $SpawnRate/с), запросов $reqs, фейлов $fails" "Cyan"
}

function Invoke-Locust {
    Write-Ru ""
    Write-Ru "Locust" "Cyan"
    Require-Site
    $users = 10
    $spawn = 2
    $runFor = if ($env:LOCUST_TIME) { $env:LOCUST_TIME } else { "30s" }
    $Reports = Join-Path $Backend "reports"
    if (-not (Test-Path $Reports)) { New-Item -ItemType Directory -Path $Reports | Out-Null }
    Push-Location $Backend
    try {
        Invoke-Native -Exe $VenvPython -ArgumentList @(
            "-m", "locust",
            "-f", "tests\load\locustfile.py",
            "--host", $SiteUrl,
            "--headless",
            "-u", "$users",
            "-r", "$spawn",
            "-t", "$runFor",
            "--csv", "reports\load"
        )
        $code = Get-NativeExit
        Write-LocustSummary -ReportsDir $Reports -Users $users -SpawnRate $spawn
        return $code
    } finally {
        Pop-Location
    }
}

function Invoke-Postman {
    Write-Ru ""
    Write-Ru "Гоняю postman-роуты" "Cyan"
    Require-Site
    if (-not (Test-Path $PostmanCollection)) {
        Write-Ru "Коллекции нет: $PostmanCollection" "Yellow"
    } else {
        Write-Ru "Коллекция: $PostmanCollection" "Green"
        Write-Ru "(можно импортнуть в Postman)" "DarkGray"
    }

    $paths = @("/api/health", "/", "/catalog", "/login", "/admin")
    $fail = 0
    foreach ($p in $paths) {
        try {
            $r = Invoke-WebRequest -Uri "$SiteUrl$p" -UseBasicParsing -TimeoutSec 10 -MaximumRedirection 0 -ErrorAction SilentlyContinue
            $code = [int]$r.StatusCode
        } catch {
            if ($_.Exception.Response) {
                $code = [int]$_.Exception.Response.StatusCode
            } else {
                Write-Ru "fail $p ($($_.Exception.Message))" "Red"
                $fail++
                continue
            }
        }
        $ok = $false
        if ($p -eq "/admin") {
            $ok = ($code -in 302, 401, 403)
        } else {
            $ok = ($code -eq 200)
        }
        if ($ok) {
            Write-Ru "ok  $p -> $code" "Green"
        } else {
            Write-Ru "fail $p -> $code" "Red"
            $fail++
        }
    }

    if ($fail -eq 0) {
        Write-Ru "Роуты ок" "Green"
        return 0
    }
    Write-Ru "Упало проверок: $fail" "Red"
    return 1
}

function Normalize-ExitCode($raw) {
    # If stdout ever leaked into assignment, keep only the last integer-looking value
    if ($null -eq $raw) { return 0 }
    if ($raw -is [int]) { return [int]$raw }
    if ($raw -is [System.Array]) {
        foreach ($item in ($raw | Select-Object -Last 5)) {
            if ($item -is [int]) { return [int]$item }
            if ("$item" -match '^\d+$') { return [int]"$item" }
        }
        return 1
    }
    if ("$raw" -match '^\d+$') { return [int]"$raw" }
    return 1
}

Write-Ru ""
Write-Ru "Swaga тесты: $Mode" "Cyan"

Ensure-Venv

$code = 0
switch ($Mode) {
    "smoke" { $code = Invoke-Smoke }
    "selenium" { $code = Invoke-Selenium }
    "locust" { $code = Invoke-Locust }
    "postman" { $code = Invoke-Postman }
    "all" {
        $code = Invoke-Smoke
        $code = Normalize-ExitCode $code
        if ($code -ne 0) { break }
        if (Test-SiteUp) {
            $c2 = Normalize-ExitCode (Invoke-Selenium)
            if ($c2 -ne 0) { $code = $c2 }
            $c3 = Normalize-ExitCode (Invoke-Postman)
            if ($c3 -ne 0) { $code = $c3 }
            $c4 = Normalize-ExitCode (Invoke-Locust)
            if ($c4 -ne 0) { $code = $c4 }
        } else {
            Write-Ru ""
            Write-Ru "Сервер не запущен - selenium/postman/locust пропускаю" "Yellow"
            Write-Ru "Сначала start.bat, потом остальные bat" "Yellow"
        }
    }
}

$code = Normalize-ExitCode $code

Write-Ru ""
if ($code -eq 0) {
    Write-Ru "Готово" "Green"
} else {
    Write-Ru "Упало (exit $code)" "Red"
}
exit $code
