# install.ps1 — AL LSP MCP Server — One-time installer
# Sets up the Python virtual environment and verifies altool is available.
# After running this, the server is ready — Claude Code spawns it automatically.

$ErrorActionPreference = "Stop"
$dir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$venv = Join-Path $dir ".venv"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AL LSP MCP Server -- Installer" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# -- 1. Check Python 3.10+ ----------------------------------------------------
Write-Host "Checking Python..." -ForegroundColor Yellow
try { $pyver = & python --version 2>&1 } catch {
    Write-Host "ERROR: Python not found. Install Python 3.10+ from python.org" -ForegroundColor Red; exit 1
}
$m = [regex]::Match($pyver, 'Python (\d+)\.(\d+)')
if (-not $m.Success) { Write-Host "ERROR: Cannot parse version: $pyver" -ForegroundColor Red; exit 1 }
if ([int]$m.Groups[1].Value -lt 3 -or ([int]$m.Groups[1].Value -eq 3 -and [int]$m.Groups[2].Value -lt 10)) {
    Write-Host "ERROR: Python 3.10+ required. Found: $pyver" -ForegroundColor Red; exit 1
}
Write-Host "  OK  $pyver" -ForegroundColor Green

# -- 2. Virtual environment ---------------------------------------------------
if (Test-Path $venv) {
    Write-Host "Virtual environment already exists." -ForegroundColor DarkGray
} else {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv $venv
    Write-Host "  OK  .venv created" -ForegroundColor Green
}

# -- 3. Install dependencies --------------------------------------------------
Write-Host "Installing dependencies (mcp[cli]>=1.6.0)..." -ForegroundColor Yellow
& "$venv\Scripts\pip" install -e $dir --quiet
Write-Host "  OK  mcp[cli] installed" -ForegroundColor Green

# -- 4. Verify import ---------------------------------------------------------
Write-Host "Verifying mcp package..." -ForegroundColor Yellow
$ErrorActionPreference = "Continue"
& "$venv\Scripts\python" -c "from mcp.server.fastmcp import FastMCP" 2>&1 | Out-Null
$ok = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = "Stop"
if ($ok) { Write-Host "  OK  FastMCP imports correctly" -ForegroundColor Green }
else { Write-Host "ERROR: FastMCP import failed. Try: pip install 'mcp[cli]'" -ForegroundColor Red; exit 1 }

# -- 5. Check altool ----------------------------------------------------------
Write-Host "Checking altool (al command)..." -ForegroundColor Yellow
$al = Get-Command al -ErrorAction SilentlyContinue
if ($al) {
    Write-Host "  OK  al found: $($al.Source)" -ForegroundColor Green
} else {
    Write-Host "  [!] 'al' not found in PATH." -ForegroundColor Yellow
    Write-Host "      Install the AL Development Tools NuGet package:" -ForegroundColor DarkGray
    Write-Host "      dotnet tool install --global Microsoft.Dynamics.BusinessCentral.Development.Tools" -ForegroundColor Yellow
    Write-Host "      Or set AL_LSP_ALTOOL in .mcp.json env block to the full path of alc.exe." -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Installation complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "  The server is already registered in .mcp.json." -ForegroundColor White
Write-Host "  Enable it and set your project path in .mcp.json:" -ForegroundColor White
Write-Host ""
Write-Host '    "al-lsp": {' -ForegroundColor DarkGray
Write-Host '      "command": ".\\al-lsp-mcp-server\\.venv\\Scripts\\python.exe",' -ForegroundColor DarkGray
Write-Host '      "args": [".\\al-lsp-mcp-server\\server.py"],' -ForegroundColor DarkGray
Write-Host '      "disabled": false,' -ForegroundColor DarkGray
Write-Host '      "env": {' -ForegroundColor DarkGray
Write-Host '        "AL_LSP_PROJECTS": "C:\\path\\to\\your\\ALProject"' -ForegroundColor DarkGray
Write-Host '      }' -ForegroundColor DarkGray
Write-Host '    }' -ForegroundColor DarkGray
Write-Host ""
Write-Host "  Or call al_lsp_restart(projects='C:\\path\\to\\ALProject') from the agent." -ForegroundColor DarkGray
Write-Host ""
