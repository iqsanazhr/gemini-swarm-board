[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$Host.UI.RawUI.WindowTitle = "AGY Omni-Bridge + Gemini Desktop Swarm"

$BridgeManager = Join-Path $env:USERPROFILE ".gemini\config\skills\bridge-mcp\scripts\bridge_manager.py"
$SessionsFile  = Join-Path $env:USERPROFILE ".gemini\config\skills\bridge-mcp\scripts\active_sessions.json"
$DashboardPy   = Join-Path $env:USERPROFILE ".gemini\config\skills\bridge-mcp\scripts\swarm_dashboard.py"

function Start-SwarmDashboard([bool]$OpenBrowser = $true) {
    $listening = $false
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $ar = $tcp.BeginConnect("127.0.0.1", 8765, $null, $null)
        if ($ar.AsyncWaitHandle.WaitOne(200)) {
            $tcp.EndConnect($ar)
            $listening = $true
        }
        $tcp.Close()
    } catch {}
    if (-not $listening) {
        Start-Process -FilePath "python" -ArgumentList "`"$DashboardPy`" --port 8765" -WindowStyle Hidden | Out-Null
        Start-Sleep -Milliseconds 700
    }
    if ($OpenBrowser) {
        Start-Process "http://127.0.0.1:8765" | Out-Null
    }
    Write-Host "Swarm Board UI: http://127.0.0.1:8765" -ForegroundColor Green
}

function Get-LatestGeminiExe {
    $root = Join-Path $env:LOCALAPPDATA "Google\Gemini"
    $best = Get-ChildItem $root -Directory -Filter "app-*" -ErrorAction SilentlyContinue |
        Sort-Object {
            $v = $_.Name -replace "^app-", ""
            try { [version]$v } catch { [version]"0.0.0" }
        } -Descending |
        Select-Object -First 1
    if ($best) {
        $exe = Join-Path $best.FullName "Gemini.exe"
        if (Test-Path $exe) { return $exe }
    }
    return $null
}

function Get-GeminiA11yStatus {
    $procs = Get-CimInstance Win32_Process -Filter "Name='Gemini.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -notmatch "--type=" }
    if (-not $procs) { return "stopped" }
    if ($procs | Where-Object { $_.CommandLine -match "--force-renderer-accessibility" }) {
        return "a11y_ready"
    }
    return "no_a11y"
}

function Start-GeminiA11y([bool]$ForceRestart = $false) {
    $st = Get-GeminiA11yStatus
    if ($st -eq "a11y_ready" -and -not $ForceRestart) {
        Write-Host "Gemini Desktop sudah aktif dengan --force-renderer-accessibility." -ForegroundColor Green
        return
    }
    if ($st -ne "stopped" -and $ForceRestart) {
        Write-Host "Merestart Gemini Desktop dalam mode Accessibility..." -ForegroundColor Yellow
        Get-Process -Name Gemini, GeminiAppLauncher, GeminiConnector -ErrorAction SilentlyContinue |
            Stop-Process -Force -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
    } elseif ($st -eq "no_a11y") {
        Write-Host "PERINGATAN: Gemini Desktop aktif TANPA --force-renderer-accessibility." -ForegroundColor Yellow
        Write-Host "Tekan [G] di menu untuk restart dalam mode A11y agar /swarm spawn bekerja." -ForegroundColor Yellow
        return
    }
    $exe = Get-LatestGeminiExe
    if (-not $exe) {
        Write-Host "Gemini.exe tidak ditemukan di %LOCALAPPDATA%\Google\Gemini." -ForegroundColor Red
        return
    }
    $flags = @(
        "--force-renderer-accessibility",
        "--disable-background-timer-throttling",
        "--disable-renderer-backgrounding",
        "--disable-backgrounding-occluded-windows"
    )
    Start-Process -FilePath $exe -ArgumentList $flags | Out-Null
    Write-Host "Meluncurkan $exe ($($flags -join ' '))" -ForegroundColor Green
}

function Copy-McpUrl {
    if (-not (Test-Path $SessionsFile)) { return $null }
    try {
        $data = Get-Content $SessionsFile -Raw -Encoding UTF8 | ConvertFrom-Json
        $url = $data.agy.mcp_url
        if ($url) {
            Set-Clipboard -Value $url
            return $url
        }
    } catch {}
    return $null
}

function Show-Header {
    Clear-Host
    Write-Host "=========================================================" -ForegroundColor Cyan
    Write-Host "   AGY OMNI-BRIDGE (MCP + NGROK) & GEMINI DESKTOP SWARM  " -ForegroundColor Cyan
    Write-Host "=========================================================" -ForegroundColor Cyan
    Write-Host ""
}

function Start-And-Show {
    Show-Header
    Write-Host "[1/2] Menyalakan Antigravity Omni-Bridge + ngrok..." -ForegroundColor White
    python $BridgeManager start agy
    Write-Host ""

    $url = Copy-McpUrl
    if ($url) {
        Write-Host "URL otomatis disalin ke Clipboard: $url" -ForegroundColor Green
    }

    Write-Host ""
    Write-Host "[2/2] Memeriksa Gemini Desktop (A11y Mode)..." -ForegroundColor White
    Start-GeminiA11y -ForceRestart:$false
}

Start-And-Show

while ($true) {
    Write-Host ""
    Write-Host "---------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host " [C] Copy URL /mcp   [D] Swarm Board UI   [S] Status" -ForegroundColor Gray
    Write-Host " [G] Restart Gemini A11y   [X] Stop Bridge   [Q] Tutup jendela" -ForegroundColor Gray
    Write-Host "---------------------------------------------------------" -ForegroundColor DarkGray
    $key = (Read-Host "Pilih aksi").Trim().ToUpper()
    switch ($key) {
        "C" {
            $u = Copy-McpUrl
            if ($u) { Write-Host "Disalin: $u" -ForegroundColor Green }
            else { Write-Host "URL belum tersedia." -ForegroundColor Yellow }
        }
        "D" {
            Start-SwarmDashboard -OpenBrowser:$true
        }
        "S" {
            python $BridgeManager status
            $gst = Get-GeminiA11yStatus
            Write-Host "Gemini Desktop Status: $gst" -ForegroundColor Cyan
        }
        "G" {
            Start-GeminiA11y -ForceRestart:$true
        }
        "X" {
            python $BridgeManager stop agy
            Start-Sleep -Seconds 1
            break
        }
        "Q" {
            Write-Host "Jendela ditutup. Bridge + ngrok tetap berjalan di background." -ForegroundColor Green
            break
        }
        default {
            Write-Host "Pilihan tidak dikenali: $key" -ForegroundColor Yellow
        }
    }
    if ($key -in @("X", "Q")) { break }
}
