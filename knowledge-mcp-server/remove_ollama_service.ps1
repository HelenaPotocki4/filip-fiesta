#Requires -Version 5.1
<#
.SYNOPSIS
    Removes the OllamaService Windows Service registered by deploy_ollama_service.ps1.

.DESCRIPTION
    1. Auto-elevates to Administrator if needed
    2. Stops OllamaService and waits for Stopped state
    3. Removes the service via NSSM
    4. Clears DependOnService on KnowledgeMCP (if set)
    5. Optionally deletes model directory and logs
    Model files are NOT deleted by default -- you are prompted for each.

.NOTES
    To re-deploy: run deploy_ollama_service.ps1 as Administrator.
    To remove KnowledgeMCP service: run uninstall.ps1 or setup_wizard.py --unregister.
#>

# ---------------------------------------------------------------------------
# Auto-elevation (PS 5.1+)
# ---------------------------------------------------------------------------
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    Write-Host "Elevation requested -- an Administrator window should open." -ForegroundColor Yellow
    Write-Host "If nothing opened, UAC was declined. Right-click and choose 'Run as Administrator'." -ForegroundColor Yellow
    exit
}

# ---------------------------------------------------------------------------
# Transcript
# ---------------------------------------------------------------------------
$TranscriptLog = "$env:TEMP\remove_ollama_service.log"
Start-Transcript -Path $TranscriptLog -Append | Out-Null
Write-Host "Logging to: $TranscriptLog" -ForegroundColor DarkGray
Write-Host ""

# ---------------------------------------------------------------------------
# Config -- must match values used in deploy_ollama_service.ps1
# ---------------------------------------------------------------------------
$ServiceName      = "OllamaService"
$KnowledgeSvcName = "KnowledgeMCP"
$ModelDir         = "C:\OllamaCentralModels"

# ---------------------------------------------------------------------------
# Helper output functions
# ---------------------------------------------------------------------------
function Ok($msg)   { Write-Host "  [OK] $msg" -ForegroundColor Green }
function Warn($msg) { Write-Warning "  [!!] $msg" }
function Info($msg) { Write-Host "  [..] $msg" -ForegroundColor Cyan }

Write-Host "=== Remove OllamaService ===" -ForegroundColor White
Write-Host ""

# ---------------------------------------------------------------------------
# Step 1 -- Stop OllamaService
# ---------------------------------------------------------------------------
$svc = Get-Service $ServiceName -ErrorAction SilentlyContinue
if (-not $svc) {
    Write-Host "  $ServiceName is not registered -- nothing to remove." -ForegroundColor DarkGray
} else {
    if ($svc.Status -ne 'Stopped') {
        Info "Stopping $ServiceName ..."

        $gcNssm = Get-Command nssm -ErrorAction SilentlyContinue
        if ($gcNssm) {
            & $gcNssm.Source stop $ServiceName 2>&1 | Out-Null
        } else {
            Stop-Service $ServiceName -Force -ErrorAction SilentlyContinue
        }

        # Wait up to 15s for Stopped state
        $stopDeadline = (Get-Date).AddSeconds(15)
        while ((Get-Date) -lt $stopDeadline) {
            $svc = Get-Service $ServiceName -ErrorAction SilentlyContinue
            if (-not $svc -or $svc.Status -eq 'Stopped') { break }
            Start-Sleep -Seconds 1
        }
        $svc = Get-Service $ServiceName -ErrorAction SilentlyContinue
        if ($svc -and $svc.Status -ne 'Stopped') {
            Warn "$ServiceName did not stop within 15s -- remove may fail."
        } else {
            Ok "$ServiceName stopped"
        }
    } else {
        Ok "$ServiceName already stopped"
    }

    # ---------------------------------------------------------------------------
    # Step 2 -- Remove the service via NSSM (or sc.exe fallback)
    # ---------------------------------------------------------------------------
    Info "Removing $ServiceName ..."
    $gcNssm = Get-Command nssm -ErrorAction SilentlyContinue
    if ($gcNssm) {
        $removeOut = & $gcNssm.Source remove $ServiceName confirm 2>&1
        if ($LASTEXITCODE -ne 0) {
            Warn "nssm remove returned $LASTEXITCODE : $removeOut"
            Warn "Try manually: sc.exe delete $ServiceName"
        } else {
            Ok "$ServiceName removed"
        }
    } else {
        # NSSM not found -- fall back to sc.exe
        $scOut = & sc.exe delete $ServiceName 2>&1
        if ($LASTEXITCODE -ne 0) {
            Warn "sc.exe delete returned $LASTEXITCODE : $scOut"
        } else {
            Ok "$ServiceName removed via sc.exe"
        }
    }
}

# ---------------------------------------------------------------------------
# Step 3 -- Clear DependOnService on KnowledgeMCP (if set)
# ---------------------------------------------------------------------------
$kmSvc = Get-Service $KnowledgeSvcName -ErrorAction SilentlyContinue
if ($kmSvc) {
    $scqc = & sc.exe qc $KnowledgeSvcName 2>&1 | Out-String
    if ($scqc -match "DEPENDENCIES\s*:\s*$ServiceName") {
        Info "Clearing DependOnService on $KnowledgeSvcName ..."
        $gcNssm = Get-Command nssm -ErrorAction SilentlyContinue
        if ($gcNssm) {
            $depOut = & $gcNssm.Source set $KnowledgeSvcName DependOnService "" 2>&1
            if ($LASTEXITCODE -eq 0) {
                Ok "DependOnService cleared -- $KnowledgeSvcName will now start independently"
            } else {
                Warn "Could not clear DependOnService: $depOut"
            }
        } else {
            Warn "NSSM not found -- clear manually: nssm set $KnowledgeSvcName DependOnService `"`""
        }
    } else {
        Write-Host "  $KnowledgeSvcName has no dependency on $ServiceName -- nothing to clear." -ForegroundColor DarkGray
    }
} else {
    Write-Host "  $KnowledgeSvcName not registered -- skipping dependency check." -ForegroundColor DarkGray
}

Write-Host ""

# ---------------------------------------------------------------------------
# Step 4 -- Optionally delete model directory
# ---------------------------------------------------------------------------
if (Test-Path $ModelDir) {
    $size = (Get-ChildItem $ModelDir -Recurse -File -ErrorAction SilentlyContinue |
             Measure-Object -Property Length -Sum).Sum
    $sizeMB = if ($size) { [math]::Round($size / 1MB, 1) } else { 0 }
    Write-Warning "Model directory $ModelDir contains ${sizeMB} MB of data."
    $delModels = Read-Host "  Delete $ModelDir and all models? [y/N]"
    if ($delModels -eq 'y' -or $delModels -eq 'Y') {
        try {
            Remove-Item $ModelDir -Recurse -Force -ErrorAction Stop
            Ok "Deleted $ModelDir"
        } catch {
            Warn "Could not fully delete $ModelDir : $_"
            Warn "Some files may be locked. Close any processes using the models and retry."
        }
    } else {
        Write-Host "  Kept $ModelDir -- models are still on disk." -ForegroundColor DarkGray
        Write-Host "  To delete later: Remove-Item '$ModelDir' -Recurse -Force" -ForegroundColor DarkGray
    }
} else {
    Write-Host "  $ModelDir not found -- nothing to delete." -ForegroundColor DarkGray
}

Write-Host ""
Ok "Done."
Write-Host ""

Stop-Transcript | Out-Null
Write-Host "Full log: $TranscriptLog" -ForegroundColor DarkGray
Write-Host ""
