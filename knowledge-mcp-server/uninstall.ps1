##############################################################################
# Knowledge MCP Server -- Uninstaller
# Stops the server, removes the scheduled task, and cleans up local files.
# Run from the knowledge-mcp-server folder.
##############################################################################

$ErrorActionPreference = "Stop"
$dir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$venv = Join-Path $dir ".venv"
$port = 9130

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Knowledge MCP Server -- Uninstaller" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[!!] Not running as Administrator." -ForegroundColor Red
    Write-Host "     Removing the Windows Service requires admin privileges." -ForegroundColor DarkGray
    Write-Host "     Re-run uninstall.ps1 as Administrator." -ForegroundColor DarkGray
    Write-Host ""
    exit 1
}

# -- 1. Stop the server if running --------------------------------------------
$conn = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
if ($conn) {
    Write-Host "[>>] Stopping Knowledge MCP Server on port $port..." -ForegroundColor Yellow
    $procId = $conn.OwningProcess
    $parentId = (Get-CimInstance Win32_Process -Filter "ProcessId=$procId" -ErrorAction SilentlyContinue).ParentProcessId
    $parent = if ($parentId) { Get-Process -Id $parentId -ErrorAction SilentlyContinue } else { $null }

    Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
    if ($parent -and $parent.ProcessName -like "python*") {
        Stop-Process -Id $parentId -Force -ErrorAction SilentlyContinue
    }

    Start-Sleep -Milliseconds 800
    $still = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($still) {
        Write-Host "[!!] Server may still be running. Continue with uninstall anyway? [Y/n]" -ForegroundColor Red
        $ans = Read-Host "  "
        if ($ans -and -not $ans.ToLower().StartsWith("y")) { exit 1 }
    } else {
        Write-Host "[OK] Server stopped" -ForegroundColor Green
    }
} else {
    Write-Host "[--] Server not running on port $port" -ForegroundColor DarkGray
}

Write-Host ""

# -- 2. Remove Windows Service + config files (via wizard --unregister) -------
$pythonExe = if (Test-Path (Join-Path $venv "Scripts\python.exe")) {
    Join-Path $venv "Scripts\python.exe"
} else {
    "python"
}
$wizardPath = Join-Path $dir "setup_wizard.py"
if (Test-Path $wizardPath) {
    Write-Host "[..] Removing scheduled task and config files..." -ForegroundColor Yellow
    & $pythonExe $wizardPath --unregister
    Write-Host ""
}

# -- 3. Remove .venv ----------------------------------------------------------
if (Test-Path $venv) {
    $ans = Read-Host "  Remove .venv (Python virtual environment)? [Y/n]"
    if (-not $ans -or $ans.ToLower().StartsWith("y")) {
        Write-Host "[..] Removing .venv..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force $venv
        Write-Host "[OK] .venv removed" -ForegroundColor Green
    } else {
        Write-Host "[--] .venv kept" -ForegroundColor DarkGray
    }
}

# -- 4. Remove knowledge.db ---------------------------------------------------
$db = Join-Path $dir "knowledge.db"
if (Test-Path $db) {
    $ans = Read-Host "  Remove knowledge.db (search index)? [Y/n]"
    if (-not $ans -or $ans.ToLower().StartsWith("y")) {
        Remove-Item -Force $db
        Write-Host "[OK] knowledge.db removed" -ForegroundColor Green
    } else {
        Write-Host "[--] knowledge.db kept" -ForegroundColor DarkGray
    }
}

# -- Done ---------------------------------------------------------------------
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Uninstall complete." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Manual cleanup remaining (if applicable):" -ForegroundColor DarkGray
Write-Host "  Claude Code : remove 'knowledge' entry from <project>\.mcp.json" -ForegroundColor DarkGray
Write-Host "  VS Code     : remove 'knowledge' entry from <project>\.vscode\mcp.json" -ForegroundColor DarkGray
Write-Host "  Copilot CLI : remove 'knowledge' entry from ~\.copilot\mcp-config.json" -ForegroundColor DarkGray
Write-Host ""
