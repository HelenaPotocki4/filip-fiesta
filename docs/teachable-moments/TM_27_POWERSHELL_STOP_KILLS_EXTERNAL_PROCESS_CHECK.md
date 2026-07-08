# TM #27: `$ErrorActionPreference = "Stop"` Kills External Process Checks Before the Handler Runs

**Category**: 💡 Teachable Moment
**Tags**: PowerShell, ErrorActionPreference, External Process, ExitCode, Smoke Test, Windows, Install Script
**Date Added**: 2026-05-31

______________________________________________________________________

## The Lesson

When `$ErrorActionPreference = "Stop"` is active, any non-zero exit code from an external process raises a **terminating exception before the next line executes**. Your explicit `if ($LASTEXITCODE -ne 0)` check never runs — the script has already thrown.

______________________________________________________________________

## What Happened

`knowledge-mcp-server/install.ps1` contained a smoke test to verify the Python package installed correctly:

```powershell
$ErrorActionPreference = "Stop"   # set earlier in the script

$result = & "$venv\Scripts\python" -c "from mcp.server.fastmcp import FastMCP"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!!] Import failed — package may not have installed correctly"
}
```

When the import failed (non-zero exit), PowerShell threw a terminating exception at the `&` line. The `if` check and the user-friendly error message were never reached. The script aborted with a generic, confusing exception instead.

______________________________________________________________________

## Why It Happens

`$ErrorActionPreference = "Stop"` applies to **all** error-producing operations, including non-zero exit codes from external executables. PowerShell converts the non-zero exit into an `ErrorRecord` immediately, and "Stop" means throw before continuing. There is no way to distinguish "check this exit code intentionally" from "unexpected failure" at this level.

______________________________________________________________________

## The Fix

Temporarily downgrade to `"Continue"` around any external process call where you intend to check the exit code yourself, then restore `"Stop"`:

```powershell
$ErrorActionPreference = "Continue"
& "$venv\Scripts\python" -c "from mcp.server.fastmcp import FastMCP" 2>&1 | Out-Null
$importOk = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = "Stop"

if (-not $importOk) {
    Write-Host "[!!] Import failed — package may not have installed correctly" -ForegroundColor Yellow
}
```

Key points:

- `2>&1 | Out-Null` suppresses both stdout and stderr — keeps output clean and avoids output-parsing problems
- Capture the boolean result *immediately* after the call, before anything else can change `$LASTEXITCODE`
- Always restore `"Stop"` — leaving it as `"Continue"` silences all subsequent errors in the script

______________________________________________________________________

## Related Footgun

The same smoke test had a second bug: the word `from` in the `-c` argument string was parsed by PowerShell as a language keyword before being passed to python. Using `2>&1 | Out-Null` + `$LASTEXITCODE` sidesteps both issues at once — no output to parse, no string content inspected by PowerShell.

See: `POWERSHELL_UTF8_BOM_SCRIPT_ENCODING.md` — "Footgun 2" section.

______________________________________________________________________

## How to Apply

Any time you write a PowerShell install, smoke-test, or validation script that:

1. Uses `$ErrorActionPreference = "Stop"` globally (common in scripts)
1. Calls an external executable and needs to check its exit code

...wrap the call in the Continue/check/Stop pattern above. Do not rely on `try/catch` alone — the exception message from a non-zero exit is generic and unhelpful.
