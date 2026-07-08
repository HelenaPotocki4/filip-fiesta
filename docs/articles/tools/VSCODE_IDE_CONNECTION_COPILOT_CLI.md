# VS Code IDE Connection — Copilot CLI /ide Command

**Doc Type**: Knowledge
**Tags**: VS Code, IDE, Copilot CLI, /ide Command, Editor Integration, Connection

**Applies to**: Any project where VS Code is the primary editor.

## What It Is

Copilot CLI can connect to an open VS Code workspace, unlocking two tools:

| Tool                  | Purpose                                                                   |
| --------------------- | ------------------------------------------------------------------------- |
| `ide-get_diagnostics` | Real-time errors/warnings from the language extension (no compile needed) |
| `ide-get_selection`   | Read the file/code currently selected/open in VS Code                     |

Additional benefits when connected:

- Proposed file edits appear as a **diff in a VS Code editor tab** (accept ✓ or reject ✗)
- Your current **editor selection is shared** with CLI prompts automatically

## Setup

### Automatic (at startup)

When you start `copilot` from a folder that is open as a trusted workspace in VS Code, the CLI
connects automatically. Look for **"Visual Studio Code connected"** in the startup message.

### Manual (during a session)

If VS Code was opened after the CLI started, or the working directories didn't match:

1. Open VS Code with your project (workspace must be in **trusted mode**)
1. In Copilot CLI prompt, type: `/ide`
1. Verify tools appear: `ide-get_diagnostics`, `ide-get_selection`

**Requirements**:

- VS Code with GitHub Copilot extension installed
- Same GitHub account as CLI

## Using ide-get_diagnostics

```powershell
# After calling ide-get_diagnostics, output is JSON array:
# [{ uri, filePath, diagnostics: [{ message, severity, range }] }]

# Parse and summarize:
$data    = <ide-get_diagnostics output> | ConvertFrom-Json
$allDiag = $data | ForEach-Object { $_.diagnostics }
$errors  = $allDiag | Where-Object { $_.severity -eq "error" }
Write-Host "Errors: $($errors.Count) | Warnings: $($allDiag.Count - $errors.Count)"
```

## VS Code Diagnostic Severity Values

| Value           | Meaning                            |
| --------------- | ---------------------------------- |
| `"error"`       | Compiler/language error — must fix |
| `"warning"`     | Warning — review needed            |
| `"information"` | Info hint                          |
| `"hint"`        | Style/suggestion                   |

## Development Workflow

```powershell
Edit code
  ↓
ide-get_diagnostics  →  0 errors? Continue
                     →  errors?   Fix immediately
  ↓
Before commit:
  alc.exe compile (full verification, TM #10 — count "error AL" explicitly)
```

## Initialization Check

At session start, verify IDE is connected:

```text
"ide-get_diagnostics" in available tools?
  YES → connected ✅
  NO  → type /ide in CLI, wait for confirmation
```

## Notes

- Output can be large (>26KB for full project) — save to temp file and grep/parse
- Diagnostics are live from VS Code's language server — reflects current unsaved state too
- Does NOT replace full compiler for final pre-commit check
- Works alongside Serena (complementary, not competing)
