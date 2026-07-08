#Requires -Version 5.1
<#
.SYNOPSIS
    Manage OllamaService and KnowledgeMCP Windows Services together.

.DESCRIPTION
    Usage:
      .\services.ps1 start           -- start OllamaService, wait for ready, then KnowledgeMCP
      .\services.ps1 start -ShowLog  -- start then tail KnowledgeMCP service log (Ctrl+C to stop)
      .\services.ps1 stop            -- stop KnowledgeMCP first, then OllamaService
      .\services.ps1 restart         -- stop then start
      .\services.ps1 status          -- show status of both services + API health checks

    start/stop/restart auto-elevate to Administrator if needed.
    status runs without elevation.

.NOTES
    To deploy (first time): .\deploy_ollama_service.ps1
    To remove:              .\remove_ollama_service.ps1
#>

param(
    [Parameter(Mandatory, Position=0)]
    [ValidateSet('start','stop','restart','status')]
    [string]$Action,
    [switch]$ShowLog   # tail KnowledgeMCP service log after start/restart (Ctrl+C to stop)
)

$ErrorActionPreference = "Stop"

$dir          = Split-Path -Parent $MyInvocation.MyCommand.Path
$OllamaSvc    = "OllamaService"
$KnowledgeSvc = "KnowledgeMCP"
$OllamaPort   = "http://localhost:11434/api/tags"

# ---------------------------------------------------------------------------
# Helper output functions (no em dashes -- PS 5.1 encoding safety)
# ---------------------------------------------------------------------------
function Ok($msg)   { Write-Host "  [OK] $msg" -ForegroundColor Green }
function Warn($msg) { Write-Warning "  [!!] $msg" }
function Info($msg) { Write-Host "  [..] $msg" -ForegroundColor Cyan }
function Hdr($msg)  { Write-Host ""; Write-Host "--- $msg ---" -ForegroundColor White; Write-Host "" }

# ---------------------------------------------------------------------------
# Status (no elevation needed)
# ---------------------------------------------------------------------------
function Show-Status {
    Hdr "Service Status"

    foreach ($name in @($OllamaSvc, $KnowledgeSvc)) {
        $svc = Get-Service $name -ErrorAction SilentlyContinue
        if (-not $svc) {
            Write-Host ("  {0,-20}  not registered (run deploy_ollama_service.ps1)" -f $name) -ForegroundColor DarkGray
        } else {
            $colour = switch ($svc.Status) {
                'Running' { 'Green'  }
                'Stopped' { 'Yellow' }
                default   { 'Red'    }
            }
            Write-Host ("  {0,-20}  {1}" -f $name, $svc.Status) -ForegroundColor $colour
        }
    }

    Write-Host ""
    # Ollama API health
    try {
        $tags = Invoke-RestMethod $OllamaPort -TimeoutSec 3
        $modelCount = if ($tags.models) { $tags.models.Count } else { 0 }
        Ok "Ollama API reachable -- $modelCount model(s) available"
    } catch {
        Write-Host "  Ollama API not reachable at $OllamaPort" -ForegroundColor DarkGray
    }

    # KnowledgeMCP health
    try {
        Invoke-RestMethod "http://localhost:9130/mcp" -TimeoutSec 3 | Out-Null
        Ok "KnowledgeMCP API reachable at http://localhost:9130"
    } catch {
        Write-Host "  KnowledgeMCP API not reachable at http://localhost:9130" -ForegroundColor DarkGray
    }

    Write-Host ""
}

# ---------------------------------------------------------------------------
# Elevation (for start/stop/restart only)
# ---------------------------------------------------------------------------
if ($Action -ne 'status') {
    $isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $isAdmin) {
        $extraArgs = if ($ShowLog) { "$Action -ShowLog" } else { $Action }
        Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" $extraArgs"
        Write-Host "Elevation requested -- an Administrator window should open." -ForegroundColor Yellow
        Write-Host "If nothing opened, UAC was declined. Right-click and choose 'Run as Administrator'." -ForegroundColor Yellow
        exit
    }
}

# ---------------------------------------------------------------------------
# Stop (KnowledgeMCP first, then OllamaService -- reverse dependency order)
# ---------------------------------------------------------------------------
function Stop-Both {
    Hdr "Stopping services"

    foreach ($name in @($KnowledgeSvc, $OllamaSvc)) {
        $svc = Get-Service $name -ErrorAction SilentlyContinue
        if (-not $svc) {
            Write-Host "  $name -- not registered, skipping" -ForegroundColor DarkGray
            continue
        }
        if ($svc.Status -eq 'Stopped') {
            Write-Host "  $name -- already stopped" -ForegroundColor DarkGray
            continue
        }
        Info "Stopping $name ..."
        Stop-Service $name -Force -ErrorAction SilentlyContinue

        $deadline = (Get-Date).AddSeconds(15)
        while ((Get-Date) -lt $deadline) {
            $svc = Get-Service $name -ErrorAction SilentlyContinue
            if (-not $svc -or $svc.Status -eq 'Stopped') { break }
            Start-Sleep -Seconds 1
        }
        $svc = Get-Service $name -ErrorAction SilentlyContinue
        if ($svc -and $svc.Status -ne 'Stopped') {
            Warn "$name did not stop within 15s -- current status: $($svc.Status)"
        } else {
            Ok "$name stopped"
        }
    }
    Write-Host ""
}

# ---------------------------------------------------------------------------
# Start (OllamaService first, wait for API ready, then KnowledgeMCP)
# ---------------------------------------------------------------------------
function Start-Both {
    Hdr "Starting services"

    # OllamaService
    $svc = Get-Service $OllamaSvc -ErrorAction SilentlyContinue
    if (-not $svc) {
        Warn "$OllamaSvc not registered -- run deploy_ollama_service.ps1 first"
    } elseif ($svc.Status -eq 'Running') {
        Write-Host "  $OllamaSvc -- already running" -ForegroundColor DarkGray
    } else {
        Info "Starting $OllamaSvc ..."
        Start-Service $OllamaSvc -ErrorAction SilentlyContinue
        Ok "$OllamaSvc start command sent"
    }

    # Wait for Ollama API before starting KnowledgeMCP
    # DependOnService handles boot ordering, but for manual start we wait
    # to avoid KnowledgeMCP starting before Ollama is ready to serve.
    Info "Waiting for Ollama API (up to ~33s)..."
    $deadline = (Get-Date).AddSeconds(30)
    $ready = $false
    while ((Get-Date) -lt $deadline) {
        try {
            Invoke-RestMethod $OllamaPort -TimeoutSec 3 | Out-Null
            $ready = $true
            break
        } catch {
            Start-Sleep -Seconds 3
        }
    }
    if ($ready) {
        Ok "Ollama API ready"
    } else {
        Warn "Ollama API did not respond within ~33s -- starting KnowledgeMCP anyway"
    }

    # Update Python dependencies before starting KnowledgeMCP (idempotent, catches any missing packages)
    $venv = Join-Path $dir ".venv"
    if (Test-Path $venv) {
        Info "Updating dependencies..."
        & "$venv\Scripts\pip" install -e "$dir[upload]" --quiet
        if ($LASTEXITCODE -ne 0) {
            Warn "pip install failed (exit $LASTEXITCODE) -- KnowledgeMCP may start without required packages"
        } else {
            Ok "Dependencies up to date"
        }
    }

    # KnowledgeMCP
    $svc = Get-Service $KnowledgeSvc -ErrorAction SilentlyContinue
    if (-not $svc) {
        Warn "$KnowledgeSvc not registered -- run deploy_ollama_service.ps1 first"
    } elseif ($svc.Status -eq 'Running') {
        Write-Host "  $KnowledgeSvc -- already running" -ForegroundColor DarkGray
    } else {
        Info "Starting $KnowledgeSvc ..."
        Start-Service $KnowledgeSvc -ErrorAction SilentlyContinue
        Ok "$KnowledgeSvc start command sent"
    }

    Write-Host ""
    Show-Status
}

# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------
switch ($Action) {
    'status'  { Show-Status }
    'stop'    { Stop-Both }
    'start'   { Start-Both }
    'restart' { Stop-Both; Start-Both }
}

if ($ShowLog -and $Action -in @('start','restart')) {
    $KnowledgeLog = Join-Path (Split-Path -Parent $PSCommandPath) "logs\service.log"
    if (Test-Path $KnowledgeLog) {
        Write-Host "Tailing KnowledgeMCP log -- Ctrl+C to stop services" -ForegroundColor DarkGray
        Write-Host "Ollama log: C:\OllamaCentralModels\logs\ollama.log" -ForegroundColor DarkGray
        Write-Host ""
        try {
            Get-Content $KnowledgeLog -Wait -Tail 30
        } finally {
            Write-Host ""
            Write-Host "Stopping services..." -ForegroundColor Yellow
            Stop-Both
        }
    } else {
        Warn "Log file not found yet: $KnowledgeLog (service may still be initializing)"
    }
}
