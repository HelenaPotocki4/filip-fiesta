# Start-KnowledgeMCP.ps1 - Knowledge MCP Server starter (direct / dev mode)
# Usage: .\start.ps1              (full mode - semantic search + file watcher, hidden window)
#        .\start.ps1 -ShowLog     (same but runs in foreground with visible output - for testing)
#        .\start.ps1 -Restart     (stop any running instance first, then start fresh)
#        .\start.ps1 --no-watch   (disable file watcher - lower CPU, re-index on restart)
#        .\start.ps1 --fts-only   (keyword search only - minimal RAM, no embedding model)
#        .\start.ps1 --model-ttl 30 (unload model after 30s idle - for testing)
#
# For persistent auto-start (production): use the Windows Service option in setup_wizard.py.
# To also run Ollama as a service (recommended): run deploy_ollama_service.ps1 first (as Admin).

param(
    [switch]$ShowLog,
    [switch]$Restart,
    [Parameter(ValueFromRemainingArguments)]
    [string[]]$PassThruArgs
)

$ErrorActionPreference = "Stop"

$port = 9130
$dir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$venv = Join-Path $dir ".venv"

# Warn about single-dash args that look like mistyped script flags rather than server.py args
# Valid server.py passthrough args all use -- (--no-watch, --fts-only, --model-ttl)
if ($PassThruArgs) {
    foreach ($arg in $PassThruArgs) {
        if ($arg -match '^-[^-]') {
            Write-Host "[!!] Unknown parameter: '$arg'" -ForegroundColor Red
            Write-Host "     Script flags: -ShowLog, -Restart" -ForegroundColor Yellow
            Write-Host "     Server flags: --no-watch, --fts-only, --model-ttl <seconds>" -ForegroundColor Yellow
            exit 1
        }
    }
}

# Pass any extra args (--no-watch, --fts-only, --model-ttl) through to server.py
$serverArgs = @(Join-Path $dir "server.py")
if ($PassThruArgs) { $serverArgs += $PassThruArgs }

# Skip in CI environments
if ($env:CI -or $env:GITHUB_ACTIONS) {
    Write-Host "[SKIP] CI environment - skipping Knowledge MCP startup"
    exit 0
}

# Already running?
$listening = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
if ($listening) {
    if ($Restart) {
        Write-Host "[..] Stopping existing server on port $port..."
        $pids = $listening | Select-Object -ExpandProperty OwningProcess -Unique
        foreach ($procId in $pids) {
            Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
        }
        Start-Sleep -Seconds 2
        Write-Host "[OK] Stopped. Starting fresh..."
    } else {
        Write-Host "[OK] Knowledge MCP already running on port $port - http://localhost:$port/mcp"
        Write-Host "     (Use .\start.ps1 -Restart to stop and restart)"
        exit 0
    }
}

if (-not (Test-Path (Join-Path $dir ".env"))) {
    Write-Host "[!!] .env not found. Run the setup wizard first:" -ForegroundColor Yellow
    Write-Host "     python $dir\setup_wizard.py" -ForegroundColor Yellow
}

if (-not (Test-Path $venv)) {
    Write-Host "[!!] Virtual environment not found. Run install.ps1 first:" -ForegroundColor Yellow
    Write-Host "     $dir\install.ps1" -ForegroundColor Yellow
    exit 1
}

# Always reinstall so dependency upgrades are picked up (pip install is idempotent)
Write-Host "[..] Installing/updating dependencies..."
$installTarget = "$dir[upload]"
& "$venv\Scripts\pip" install -e $installTarget --quiet

if ($ShowLog) {
    # Foreground mode - output visible in this terminal. Ctrl+C to stop.
    Write-Host "[>>] Starting Knowledge MCP Server on port $port (log visible - Ctrl+C to stop)..."
    & "$venv\Scripts\python" @serverArgs
} else {
    # Background mode (default) - hidden window, waits until port is ready.
    Write-Host "[>>] Starting Knowledge MCP Server on port $port..."
    $proc = Start-Process -FilePath "$venv\Scripts\python" `
        -ArgumentList $serverArgs `
        -WorkingDirectory $dir `
        -WindowStyle Hidden `
        -PassThru

    # Wait for either: port opens (success) or process exits (failure).
    # No hard time cap - the first run builds the full index and may take several minutes.
    Write-Host "[..] Waiting for server to initialize (checking every 3s)..."
    while ($true) {
        Start-Sleep -Seconds 3

        $listening = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
        if ($listening) { break }

        $stillRunning = Get-Process -Id $proc.Id -ErrorAction SilentlyContinue
        if (-not $stillRunning) {
            Write-Host "[!!] Server process exited unexpectedly - check $dir for errors" -ForegroundColor Red
            exit 1
        }

        Write-Host "    ... still initializing"
    }

    Write-Host "[OK] Knowledge MCP started - http://localhost:$port/mcp"
}
