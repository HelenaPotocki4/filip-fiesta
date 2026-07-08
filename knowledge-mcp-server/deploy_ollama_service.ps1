#Requires -Version 5.1
<#
.SYNOPSIS
    Provisions Ollama as a persistent Windows Service with centralized model storage.

.DESCRIPTION
    1. Auto-elevates to Administrator if needed
    2. Creates centralized model directory (C:\OllamaCentralModels) with correct ACLs
    3. Optionally migrates existing models from %USERPROFILE%\.ollama\models
    4. Kills any running Ollama processes (tray app first, then server)
    5. Removes startup registry entry added by the Ollama GUI installer
    6. Registers OllamaService via NSSM with AppEnvironmentExtra (NOT AppEnvironment)
    7. Polls http://localhost:11434/api/tags for 30s to verify readiness

.NOTES
    Prerequisites: Ollama installed, NSSM installed (winget install nssm)
    After this script: run the Knowledge MCP setup_wizard.py to register
    KnowledgeMCP with DependOnService=OllamaService automatically.
#>

# ---------------------------------------------------------------------------
# Auto-elevation  -- relaunch as Administrator if not already elevated (PS 5.1+)
# ---------------------------------------------------------------------------
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    Write-Host "Elevation requested  -- an Administrator window should open." -ForegroundColor Yellow
    Write-Host "If nothing opened, UAC was declined. Right-click the script and choose 'Run as Administrator'." -ForegroundColor Yellow
    exit
}

# ---------------------------------------------------------------------------
# Transcript -- every run appends to this log file for post-run debugging
# ---------------------------------------------------------------------------
$TranscriptLog = "$env:TEMP\deploy_ollama_service.log"
Start-Transcript -Path $TranscriptLog -Append | Out-Null
Write-Host "Logging to: $TranscriptLog" -ForegroundColor DarkGray
Write-Host ""

# ---------------------------------------------------------------------------
# Config  -- edit these values before running
# ---------------------------------------------------------------------------
$ModelDir     = "C:\OllamaCentralModels"     # OLLAMA_MODELS root (manifests/ + blobs/ go directly here)
$OllamaLogDir = "$ModelDir\logs"             # NSSM stdout/stderr log directory
$ServiceName  = "OllamaService"              # Windows Service name
$OllamaExe    = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"  # Default install path

# Uncomment for dedicated service account (recommended on shared/server machines):
# $ServiceAccount = ".\OllamaUser"
# $ServicePassword = "<YourStrongPassword>"

# ---------------------------------------------------------------------------
# Helper output functions
# ---------------------------------------------------------------------------
function Ok($msg)   { Write-Host "  [OK] $msg" -ForegroundColor Green }
function Warn($msg) { Write-Warning "  [!!] $msg" }
function Info($msg) { Write-Host "  [..] $msg" -ForegroundColor Cyan }

Write-Host ""
Write-Host "=== Deploy OllamaService ===" -ForegroundColor White
Write-Host ""

# ---------------------------------------------------------------------------
# Step 1  -- Create model directory and set ACLs (must exist before migration)
# ---------------------------------------------------------------------------
Info "Creating $ModelDir ..."
New-Item -ItemType Directory -Path $ModelDir    -Force | Out-Null
New-Item -ItemType Directory -Path $OllamaLogDir -Force | Out-Null   # must exist before icacls /T so it inherits the ACL
icacls $ModelDir /grant "NT AUTHORITY\SYSTEM:(OI)(CI)M"    /T | Out-Null
icacls $ModelDir /grant "Authenticated Users:(OI)(CI)M"    /T | Out-Null
Ok "Directories ready"

# ---------------------------------------------------------------------------
# Step 2  -- Detect and offer to migrate existing models
# ---------------------------------------------------------------------------
$DefaultModelDir = "$env:USERPROFILE\.ollama\models"

# $ModelDir IS the OLLAMA_MODELS path  -- Ollama reads manifests/ and blobs/ directly from it.
# Move contents of $DefaultModelDir (not into a nested \models\ subdirectory).
if ((Test-Path $DefaultModelDir) -and (Get-ChildItem $DefaultModelDir -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 1)) {
    Write-Host ""
    Warn "Existing models found in $DefaultModelDir"
    Warn "OllamaService will use OLLAMA_MODELS=$ModelDir  -- old location will NOT be visible to the service."
    $migrate = Read-Host "  Move existing models to $ModelDir now? [y/N]"
    if ($migrate -eq 'y' -or $migrate -eq 'Y') {
        Info "Moving models (may take a while for large files)..."
        try {
            Move-Item "$DefaultModelDir\*" "$ModelDir\" -Force -ErrorAction Stop
            Ok "Models moved to $ModelDir"
        } catch {
            Warn "Migration partially failed: $_"
            Warn "Check both $DefaultModelDir and $ModelDir  -- complete manually before starting the service."
        }
    } else {
        Warn "Skipped migration. Run 'ollama pull <model>' after service starts to re-download models under the new path."
    }
    Write-Host ""
}

# ---------------------------------------------------------------------------
# Step 3  -- Kill existing Ollama processes (tray FIRST, then server)
#           Tray app (ollama app.exe / ollama-app.exe) respawns the server
#           if killed after it  -- wrong kill order breaks service registration.
# ---------------------------------------------------------------------------
Info "Stopping existing Ollama processes..."
Get-Process | Where-Object { $_.Name -like "ollama*app*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-Process -Name "ollama" -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 1

# Remove user-space startup entry added by OllamaSetup.exe GUI installer
Remove-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "Ollama" -ErrorAction SilentlyContinue
Ok "Ollama processes stopped and startup entry removed"

# ---------------------------------------------------------------------------
# Step 4  -- Find ollama.exe (PS 5.1 compatible  -- no ?. null-conditional)
# ---------------------------------------------------------------------------
if (-not (Test-Path $OllamaExe)) {
    $gcOllama = Get-Command ollama -ErrorAction SilentlyContinue
    if ($gcOllama) {
        $OllamaExe = $gcOllama.Source
    } else {
        Write-Error "ollama.exe not found at '$OllamaExe' and not on PATH. Install from https://ollama.com/download"
        exit 1
    }
}
Ok "Found ollama.exe: $OllamaExe"

# ---------------------------------------------------------------------------
# Step 5  -- Find NSSM (explicit error if absent)
# ---------------------------------------------------------------------------
$gcNssm = Get-Command nssm -ErrorAction SilentlyContinue
if (-not $gcNssm) {
    Write-Error "NSSM not found on PATH. Install with: winget install nssm"
    exit 1
}
$nssm = $gcNssm.Source
Ok "Found nssm: $nssm"

# ---------------------------------------------------------------------------
# Step 6  -- Remove existing OllamaService if present, then register fresh
# ---------------------------------------------------------------------------
$existingSvc = Get-Service $ServiceName -ErrorAction SilentlyContinue
if ($existingSvc) {
    Info "Removing existing $ServiceName ..."
    & $nssm stop $ServiceName 2>&1 | Out-Null

    # Wait for the service to reach Stopped state before removing.
    # nssm stop sends the signal but does not block until Win32 state == Stopped;
    # calling nssm remove on a Stopping service can silently fail.
    $stopDeadline = (Get-Date).AddSeconds(15)
    while ((Get-Date) -lt $stopDeadline) {
        $svc = Get-Service $ServiceName -ErrorAction SilentlyContinue
        if (-not $svc -or $svc.Status -eq 'Stopped') { break }
        Start-Sleep -Seconds 1
    }

    $removeOut = & $nssm remove $ServiceName confirm 2>&1
    if ($LASTEXITCODE -ne 0) {
        Warn "nssm remove returned $LASTEXITCODE : $removeOut"
        Warn "If the install step fails, stop the service manually and re-run."
    } else {
        Ok "Removed existing service"
    }
}

Info "Registering $ServiceName ..."
& $nssm install $ServiceName $OllamaExe serve

# AppEnvironmentExtra APPENDS to inherited env (safe).
# AppEnvironment REPLACES entire env  -- drops PATH/SYSTEMROOT, causes empty model list (GitHub NSSM #8559).
& $nssm set $ServiceName AppEnvironmentExtra "OLLAMA_MODELS=$ModelDir"
& $nssm set $ServiceName AppDirectory        (Split-Path $OllamaExe)
& $nssm set $ServiceName AppStdout           "$OllamaLogDir\ollama.log"
& $nssm set $ServiceName AppStderr           "$OllamaLogDir\ollama-err.log"
& $nssm set $ServiceName AppRotateFiles      1
& $nssm set $ServiceName AppRotateBytes      10485760    # 10 MB per log file
& $nssm set $ServiceName AppThrottle         5000        # 5s restart throttle on crash
& $nssm set $ServiceName Start               SERVICE_AUTO_START

# Uncomment for dedicated service account:
# & $nssm set $ServiceName ObjectName $ServiceAccount $ServicePassword

& $nssm start $ServiceName
Ok "Service registered and start command sent"

# ---------------------------------------------------------------------------
# Step 7  -- Poll /api/tags for 30s to verify Ollama is ready
# ---------------------------------------------------------------------------
Write-Host ""
Info "Waiting for OllamaService to become ready (up to ~33s)..."
$deadline = (Get-Date).AddSeconds(30)   # last 3s sleep can push actual wait to ~33s
$ready    = $false
while ((Get-Date) -lt $deadline) {
    try {
        Invoke-RestMethod "http://localhost:11434/api/tags" -TimeoutSec 3 | Out-Null
        $ready = $true
        break
    } catch {
        Start-Sleep -Seconds 3
    }
}

Write-Host ""
if ($ready) {
    Ok "OllamaService is ready at http://localhost:11434"
} else {
    Warn "OllamaService did not respond within ~33s."
    Warn "Check Ollama logs at: $OllamaLogDir"
    Warn "Or run: Get-Service $ServiceName | Select-Object Status,DisplayName"
}

# ---------------------------------------------------------------------------
# Step 8 -- Register KnowledgeMCP service (non-interactive, using existing config)
# KnowledgeMCP registration does not depend on Ollama being ready --
# DependOnService handles boot ordering; the server degrades gracefully if
# Ollama is briefly unavailable at startup.
# ---------------------------------------------------------------------------
$ServerDir = Split-Path -Parent $PSCommandPath
$PythonExe = Join-Path $ServerDir ".venv\Scripts\python.exe"
$WizardPy  = Join-Path $ServerDir "setup_wizard.py"
$EnvFile   = Join-Path $ServerDir ".env"

Write-Host ""
Write-Host "--- Step 8: Register KnowledgeMCP service ---" -ForegroundColor White
Write-Host ""

if (-not (Test-Path $EnvFile)) {
    Warn "No .env found -- KnowledgeMCP not configured yet."
    Write-Host "  Run setup_wizard.py once for initial config, then re-run this script." -ForegroundColor DarkGray
    Write-Host "  Or run manually after config: python `"$WizardPy`" --service" -ForegroundColor DarkGray
} elseif (-not (Test-Path $PythonExe)) {
    Warn "Virtual environment not found at $PythonExe"
    Write-Host "  Run install.ps1 first, then re-run this script." -ForegroundColor DarkGray
} else {
    & $PythonExe $WizardPy --service
    if ($LASTEXITCODE -ne 0) {
        Warn "KnowledgeMCP registration failed (exit $LASTEXITCODE)"
        Warn "Run manually: python `"$WizardPy`" --service"
    }
}

Write-Host ""
Stop-Transcript | Out-Null
Write-Host "Full deploy log: $TranscriptLog" -ForegroundColor DarkGray
Write-Host ""
