# TM #64: PowerShell `ValueFromRemainingArguments` Silently Forwards Mistyped Script Flags to Subprocess

**Tags**: PowerShell, scripting, argparse, debugging, parameter validation\
**Date**: 2026-06-04\
**Severity**: Medium — cryptic subprocess failure; root cause is non-obvious

______________________________________________________________________

## Problem

A PowerShell startup script had a `-ShowLog` switch and a passthrough catch-all for server flags:

```powershell
param(
    [switch]$ShowLog,
    [switch]$Restart,
    [Parameter(ValueFromRemainingArguments)]
    [string[]]$PassThruArgs   # intended for --no-watch, --fts-only, --model-ttl
)
```

A user ran:

```powershell
.\start.ps1 -showlogs    # typo: plural 's'
```

The script appeared to start normally, then immediately reported:

```
[!!] Server process exited unexpectedly - check <dir> for errors
```

No further output. The server log was empty for this run.

______________________________________________________________________

## Root Cause

`-showlogs` does not match the defined `-ShowLog` parameter (PowerShell prefix-matching requires the arg to be a prefix of the parameter name; `showlogs` is not a prefix of `ShowLog`).

Because `$PassThruArgs` is marked `ValueFromRemainingArguments`, PowerShell silently captures the unrecognized named parameter:

```
$PassThruArgs = @('-showlogs')
```

The script then forwards it to the subprocess:

```powershell
$serverArgs = @('server.py') + $PassThruArgs
# → python server.py -showlogs
```

`argparse` in `server.py` does not recognize `-showlogs` and exits:

```
server.py: error: unrecognized arguments: -showlogs
```

This exit happens in a hidden background window (`-WindowStyle Hidden`). The script's process monitor sees the process die and reports the generic "exited unexpectedly" message. The actual error is invisible.

______________________________________________________________________

## Fix

Validate `$PassThruArgs` before forwarding — reject any single-dash arg that looks like a mistyped script flag rather than a valid server arg (all valid server passthrough args use `--`):

```powershell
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
```

This produces an immediate, actionable error:

```
[!!] Unknown parameter: '-showlogs'
     Script flags: -ShowLog, -Restart
     Server flags: --no-watch, --fts-only, --model-ttl <seconds>
```

______________________________________________________________________

## Why This Is Hard to Diagnose

Three factors combine to hide the real error:

1. `ValueFromRemainingArguments` swallows the unrecognized parameter silently — no PowerShell error
1. The subprocess runs in a hidden window — argparse's error message is invisible
1. The process monitor's generic "exited unexpectedly" message gives no hint of the cause

Running the server directly with `.venv\Scripts\python.exe server.py -showlogs` immediately shows the argparse error — the hidden-window background mode is the only thing that makes this hard.

______________________________________________________________________

## Prevention Rule

**Any `ValueFromRemainingArguments` parameter that forwards to a subprocess should validate its contents.** Specifically:

- Single-dash args (`-x`) are almost always mistyped script flags
- Double-dash args (`--x`) are the expected passthrough format
- Validate at the top of the script, before any work begins, so the failure is immediate and visible

______________________________________________________________________

## Source

`knowledge-mcp-server/start.ps1`\
Observed: 2026-06-04. `-showlogs` (plural) mistyped instead of `-ShowLog`; server died silently in background mode.
