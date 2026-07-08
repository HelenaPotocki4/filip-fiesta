# TM #35: Old Server Process Stays Alive After Code Fix — Restart Trap

**Date**: 2026-06-02

**Problem**: A bug was fixed in `server.py` and the server was restarted. The fix appeared to have no effect — the same error kept occurring. The file was correct; the running code was not.

**Root Cause**: `start.ps1` checks whether port 9130 is already listening at startup and exits early with "already running" if it is:

```powershell
if (Test-NetConnection -Port 9130 ...) {
    Write-Host "Knowledge MCP Server is already running."
    exit 0
}
```

The old server process (with the buggy code) was still running from before the fix. When `start.ps1` was run again, it detected the port and exited immediately — the new code was never loaded. The process served stale buggy code indefinitely.

**Why it's deceptive**: The terminal shows "already running" which looks like success. The dashboard is reachable. Everything appears fine. The fix is just silently not applied.

**Solution implemented**: Added a `-Restart` flag that kills the existing process before starting fresh:

```powershell
param([switch]$Restart)

if ($Restart) {
    $listening = Get-NetTCPConnection -LocalPort 9130 -State Listen -ErrorAction SilentlyContinue
    if ($listening) {
        $pids = $listening | Select-Object -ExpandProperty OwningProcess -Unique
        foreach ($procId in $pids) {
            Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
        }
        Start-Sleep -Seconds 2
    }
}
```

Usage after a code fix:

```powershell
.\start.ps1 -Restart
```

**General Pattern**: Any long-running server that guards against double-start by port detection will silently block hot-reloads. Always provide an explicit restart mechanism. Document it prominently so developers know to use it after code changes.

**Signal to watch for**: "I fixed the code but the bug is still there after restart." Check whether the server was actually reloaded or just re-detected as already running. Verify with process listing or a version/health endpoint that returns a build timestamp.
