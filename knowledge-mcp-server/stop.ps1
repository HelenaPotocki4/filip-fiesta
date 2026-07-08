# Stop-KnowledgeMCP.ps1 - Knowledge MCP Server stopper
# Usage: .\stop.ps1  (or: powershell -File stop.ps1)

# Self-elevate if not already running as Administrator
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    exit
}

$port = 9130

Write-Host ""
$conn = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
if ($conn) {
    $procId   = $conn.OwningProcess
    $parentId = (Get-CimInstance Win32_Process -Filter "ProcessId=$procId" -ErrorAction SilentlyContinue).ParentProcessId
    $parent   = if ($parentId) { Get-Process -Id $parentId -ErrorAction SilentlyContinue } else { $null }

    Write-Host "[>>] Stopping Knowledge MCP on port $port..."

    # Kill port-owner first, then its Python parent (uvicorn spawns a detached child worker)
    Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
    if ($parent -and $parent.ProcessName -like "python*") {
        Stop-Process -Id $parentId -Force -ErrorAction SilentlyContinue
    }

    Start-Sleep -Milliseconds 800
    $still = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($still) {
        Write-Host "[!!] Knowledge MCP still running - may need manual kill"
    } else {
        Write-Host "[OK] Knowledge MCP stopped"
    }
} else {
    Write-Host "[--] Knowledge MCP not running on port $port"
}
Write-Host ""
