# TM #39: Statusline Broken by `-Command` Mode and `$env:USERPROFILE` via Git Bash

**Tags**: Teachable Moment, Claude Code, Windows, PowerShell, statusLine, Git Bash, stdin, $env:USERPROFILE, -File, -Command

**Date**: 2026-06-03

______________________________________________________________________

## What Happened

The Claude Code `statusLine` stopped displaying after a "machine-agnostic" fix changed the command from:

```json
"powershell -NoProfile -File C:/Users/<USERNAME>/.claude/statusline-command.ps1"
```

to:

```json
"powershell -NoProfile -Command \"& (Join-Path $env:USERPROFILE '.claude/statusline-command.ps1')\""
```

The statusline silently produced no output.

______________________________________________________________________

## Root Cause (Two Bugs)

### Bug 1: `-Command` mode does not pass stdin to called scripts

Claude Code pipes JSON stats to the statusLine command via stdin. PowerShell's `-File` flag forwards this stdin to the script. PowerShell's `-Command` flag does **not** — `$input` is empty inside the called script.

```powershell
# -File: stdin reaches the script ✓
powershell -NoProfile -File script.ps1

# -Command: $input is empty inside script.ps1 ✗
powershell -NoProfile -Command "& script.ps1"
```

The script's early-exit guard `if (-not $raw) { return }` silently swallowed this failure.

### Bug 2: `$env:USERPROFILE` is a PowerShell syntax — bash strips it

Claude Code routes shell commands through **Git Bash** on Windows. Bash sees `$env` as a variable (undefined → empty string), leaving the literal `:USERPROFILE` as the path. The script was never found.

```bash
# In Git Bash:
echo "$env:USERPROFILE"   # → ":USERPROFILE"  (bash strips $env)
echo "$USERPROFILE"       # → "C:\Users\FilipMoric"  ✓
```

______________________________________________________________________

## The Fix

```json
"command": "powershell -NoProfile -File \"$USERPROFILE/.claude/statusline-command.ps1\""
```

- **`-File`**: stdin flows correctly to the script
- **`$USERPROFILE`**: bash variable — expands to `C:\Users\<USERNAME>` before PowerShell sees it; machine-agnostic and bash-safe

______________________________________________________________________

## Lesson

When writing Claude Code `statusLine` or `hooks` commands on Windows:

| Need                              | Use                                                      | Avoid                            |
| --------------------------------- | -------------------------------------------------------- | -------------------------------- |
| Pass stdin to PS script           | `-File`                                                  | `-Command "& script"`            |
| Machine-agnostic home path        | `$USERPROFILE` (bash)                                    | `$env:USERPROFILE` (PS only)     |
| Debug silently failing statusline | Test with `-File` + `printf '\{...\}' \| powershell ...` | Assume `-Command` works the same |

______________________________________________________________________

## Bonus: Settings Hygiene

Personal preferences (statusLine, sound hooks) belong in `.claude/settings.local.json` (gitignored), not the tracked `.claude/settings.json`. This prevents personal/machine config from polluting the shared template.
