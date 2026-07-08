##############################################################################
# Knowledge MCP Server -- First-Time Installer
# Run this once to set up the server on a new machine.
# After installing, use start.ps1 to run the server.
##############################################################################

$ErrorActionPreference = "Stop"
$dir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$venv = Join-Path $dir ".venv"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Knowledge MCP Server -- Installer" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# -- 1. Check Python version --------------------------------------------------
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pyver = & python --version 2>&1
} catch {
    Write-Host "ERROR: Python not found. Install Python 3.10+ from python.org" -ForegroundColor Red
    exit 1
}

$match = [regex]::Match($pyver, 'Python (\d+)\.(\d+)')
if (-not $match.Success) {
    Write-Host "ERROR: Could not determine Python version from: $pyver" -ForegroundColor Red
    exit 1
}
$major = [int]$match.Groups[1].Value
$minor = [int]$match.Groups[2].Value
if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
    Write-Host "ERROR: Python 3.10+ required. Found: $pyver" -ForegroundColor Red
    Write-Host "       Download from: python.org" -ForegroundColor Red
    exit 1
}
Write-Host "  OK  $pyver" -ForegroundColor Green

# -- 2. Create virtual environment --------------------------------------------
if (Test-Path $venv) {
    Write-Host "Virtual environment already exists -- skipping creation." -ForegroundColor DarkGray
} else {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv $venv
    Write-Host "  OK  .venv created" -ForegroundColor Green
}

# -- 3. Install dependencies --------------------------------------------------
Write-Host "Installing dependencies (all extras: upload)..." -ForegroundColor Yellow
$installTarget = "$dir[upload]"
& "$venv\Scripts\pip" install -e $installTarget --quiet
Write-Host "  OK  Dependencies installed" -ForegroundColor Green

# -- 4. Smoke test -- verify mcp package installed ----------------------------
Write-Host "Verifying installation..." -ForegroundColor Yellow
$ErrorActionPreference = "Continue"
& "$venv\Scripts\python" -c "from mcp.server.fastmcp import FastMCP" 2>&1 | Out-Null
$importOk = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = "Stop"
if ($importOk) {
    Write-Host "  OK  All modules import correctly" -ForegroundColor Green
} else {
    Write-Host "ERROR: mcp package import failed. Try: pip install 'mcp[cli]'" -ForegroundColor Red
    exit 1
}

# -- Done ---------------------------------------------------------------------
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Installation complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# -- Prerequisites for Windows Service ----------------------------------------
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[!!] Not running as Administrator." -ForegroundColor Yellow
    Write-Host "     The Windows Service option in the wizard requires admin privileges." -ForegroundColor DarkGray
    Write-Host "     Re-run install.ps1 as Administrator to enable it." -ForegroundColor DarkGray
    Write-Host ""
}

# -- Firewall rule for remote access ------------------------------------------
$fwRuleName = "Knowledge MCP Server (port $port)"
$port = 9130
$existingRule = Get-NetFirewallRule -DisplayName $fwRuleName -ErrorAction SilentlyContinue
if ($existingRule) {
    Write-Host "[OK] Firewall rule already exists -- skipping." -ForegroundColor DarkGray
} elseif ($isAdmin) {
    Write-Host "[..] Creating inbound firewall rule for port $port..." -ForegroundColor Yellow
    New-NetFirewallRule -DisplayName $fwRuleName `
        -Direction Inbound -Protocol TCP -LocalPort $port -Action Allow | Out-Null
    Write-Host "[OK] Firewall rule created -- remote clients can now reach port $port" -ForegroundColor Green
} else {
    Write-Host "[!!] Skipping firewall rule (requires Administrator)." -ForegroundColor Yellow
    Write-Host "     Re-run install.ps1 as Administrator, or run manually:" -ForegroundColor DarkGray
    Write-Host "     New-NetFirewallRule -DisplayName '$fwRuleName' -Direction Inbound -Protocol TCP -LocalPort $port -Action Allow" -ForegroundColor DarkGray
}
Write-Host ""

$nssm = Get-Command nssm -ErrorAction SilentlyContinue
if (-not $nssm) {
    Write-Host "[!!] nssm not found (required to run as a Windows Service)." -ForegroundColor Yellow
    $ans = Read-Host "  Install nssm now via winget? [Y/n]"
    if (-not $ans -or $ans.ToLower().StartsWith("y")) {
        Write-Host "[..] Installing nssm..." -ForegroundColor Yellow
        $ErrorActionPreference = "Continue"
        winget install nssm --accept-package-agreements --accept-source-agreements
        $wingetOk = ($LASTEXITCODE -eq 0)
        $ErrorActionPreference = "Stop"
        if ($wingetOk) {
            Write-Host "[OK] nssm installed" -ForegroundColor Green
            Write-Host "     Note: restart your shell if 'nssm' is not found in the wizard." -ForegroundColor DarkGray
        } else {
            Write-Host "[!!] winget install failed. Install manually: winget install nssm" -ForegroundColor Red
            Write-Host "     or download from: nssm.cc" -ForegroundColor DarkGray
        }
    } else {
        Write-Host "[--] Skipped. The wizard's Windows Service option will not work without nssm." -ForegroundColor DarkGray
    }
    Write-Host ""
}

# -- Optional: Ollama as a Windows Service ------------------------------------
Write-Host "[TIP] Optional  -- Ollama auto-start:" -ForegroundColor Cyan
Write-Host "      If you want Ollama to start at boot alongside KnowledgeMCP," -ForegroundColor DarkGray
Write-Host "      run this script as Administrator BEFORE the setup wizard:" -ForegroundColor DarkGray
Write-Host "      .\deploy_ollama_service.ps1" -ForegroundColor Yellow
Write-Host "      The wizard will then auto-link the two services (DependOnService)." -ForegroundColor DarkGray
Write-Host ""

# -- Offer setup wizard -------------------------------------------------------
Write-Host "Run the setup wizard now? It will configure the server, register it" -ForegroundColor Cyan
Write-Host "with your AI client (.mcp.json), and optionally set it to auto-start" -ForegroundColor Cyan
Write-Host "on Windows login." -ForegroundColor Cyan
Write-Host ""
$answer = Read-Host "  Run setup wizard? [Y/n]"
if (-not $answer -or $answer.ToLower().StartsWith("y")) {
    Write-Host ""
    & "$venv\Scripts\python" (Join-Path $dir "setup_wizard.py")
} else {
    Write-Host ""
    Write-Host "Skipped. Next steps:" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  0. (Optional) Ollama as a Windows Service:" -ForegroundColor White
    Write-Host "       .\deploy_ollama_service.ps1   # run as Administrator" -ForegroundColor Yellow
    Write-Host "     Do this BEFORE the wizard so the dependency is set automatically." -ForegroundColor DarkGray
    Write-Host ""
    Write-Host "  1. Start the server:" -ForegroundColor White
    Write-Host "       .\start.ps1" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "  2. Register with your AI client:" -ForegroundColor White
    Write-Host "     Claude Code : add to <project>\.mcp.json" -ForegroundColor DarkGray
    Write-Host "     VS Code     : add to <project>\.vscode\mcp.json  (key: 'servers')" -ForegroundColor DarkGray
    Write-Host "     Copilot CLI : add to ~\.copilot\mcp-config.json" -ForegroundColor DarkGray
    Write-Host ""
    Write-Host "  3. (Optional) Run the wizard later:" -ForegroundColor White
    Write-Host "       python .\setup_wizard.py" -ForegroundColor Yellow
    Write-Host ""
}
Write-Host "See docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md for full documentation." -ForegroundColor DarkGray
Write-Host ""
