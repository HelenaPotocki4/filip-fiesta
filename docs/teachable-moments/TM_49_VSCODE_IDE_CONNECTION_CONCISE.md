# TM #49: VS Code IDE Connection via /ide Command (Mar 31, 2026)

**Problem**: Was compiling manually (~30s) to check for errors during development, unaware that the Copilot CLI `/ide` command gives instant real-time diagnostics from the VS Code AL extension.

**Solution**: Type `/ide` in Copilot CLI to connect to the open VS Code workspace. Unlocks `ide-get_diagnostics` (live errors/warnings) and `ide-get_selection` (what user is currently looking at).

______________________________________________________________________

## Setup (Once Per Session)

1. Open VS Code with the project
1. In Copilot CLI, type: `/ide`
1. Confirm connection — new tools appear: `ide-get_diagnostics`, `ide-get_selection`

**Requirements**: VS Code open, GitHub Copilot extension installed, same GitHub account.

______________________________________________________________________

## Tools Unlocked

| Tool                  | Use                                                             |
| --------------------- | --------------------------------------------------------------- |
| `ide-get_diagnostics` | Real-time errors/warnings from AL extension — no compile needed |
| `ide-get_selection`   | See exactly what file/code user has selected in VS Code         |

______________________________________________________________________

## Diagnostic Severity (VS Code LSP)

```
severity: "error"   → AL compiler errors (must fix)
severity: "warning" → warnings (pre-existing baseline: ~70 on this branch)
severity: "information" / "hint" → informational
```

**Quick check pattern**:

```powershell
$data  = ide-get_diagnostics output → parse JSON
$errors = $data | ForEach-Object { $_.diagnostics } | Where-Object { $_.severity -eq "error" }
# 0 errors = clean; >0 = investigate
```

______________________________________________________________________

## Workflow

```
Development loop:
  Edit code
    → ide-get_diagnostics  (instant, ~1s)  ← quick check
    → fix if needed
  Before commit:
    → alc.exe compile      (full, ~30s)    ← final verification
```

______________________________________________________________________

## ✅ DO's

- Connect `/ide` at every session start (after VS Code is open)
- Use `ide-get_diagnostics` for quick checks during editing
- Use `ide-get_selection` to help with whatever user is currently looking at
- Still run full compiler before committing (TM #10 — count errors explicitly)

## ❌ DON'Ts

- Don't skip `/ide` — it's free and instant
- Don't replace compiler with IDE diagnostics alone for final verification
- Don't assume IDE is connected — check tools list for `ide-get_diagnostics`

**Impact**: Instant error feedback during development without 30s compile cycles.
