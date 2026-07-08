# TM #33: PowerShell `$PID` Is a Read-Only Automatic Variable

**Date**: 2026-06-02

**Problem**: A `start.ps1` loop used `$pid` as a loop variable name:

```powershell
$pids = $listening | Select-Object -ExpandProperty OwningProcess -Unique
foreach ($pid in $pids) {
    Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
}
```

This compiled and appeared to run, but `$pid` is PowerShell's built-in automatic variable for the **current process ID** — it is read-only and always equals the PID of the running PowerShell session. The `Stop-Process` call either silently failed (trying to kill itself) or killed the wrong process.

**Root Cause**: PowerShell automatic variables (`$PID`, `$PSVersionTable`, `$PROFILE`, `$HOME`, `$PWD`, etc.) are defined by the runtime and are case-insensitive. PowerShell is case-insensitive, so `$pid` and `$PID` are the same variable. Assigning to a read-only automatic variable inside a `foreach` header silently shadows or errors depending on PowerShell version — the loop variable never gets the intended value.

**Fix**: Rename the loop variable to anything that doesn't collide:

```powershell
foreach ($procId in $pids) {
    Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
}
```

**Key PowerShell read-only automatic variables to avoid as variable names**:

| Variable                     | Meaning                          |
| ---------------------------- | -------------------------------- |
| `$PID`                       | Current PowerShell process ID    |
| `$PSVersionTable`            | PowerShell version info          |
| `$PROFILE`                   | Path to profile script           |
| `$HOME`                      | User home directory              |
| `$PWD`                       | Current working directory        |
| `$HOST`                      | Current host application         |
| `$NULL` / `$TRUE` / `$FALSE` | Literals                         |
| `$LASTEXITCODE`              | Exit code of last native command |
| `$ERROR`                     | Array of recent errors           |
| `$INPUT`                     | Pipeline input in functions      |
| `$ARGS`                      | Unnamed function arguments       |
| `$PSScriptRoot`              | Directory of the running script  |

**Signal to watch for**: A loop or variable assignment that uses a short, common name like `$pid`, `$host`, `$input`, `$args`, `$error`, `$null` — check the PowerShell automatic variable list before using any of these.
