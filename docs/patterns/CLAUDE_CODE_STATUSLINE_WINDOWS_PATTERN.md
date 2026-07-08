# Claude Code Status Line on Windows — Configuration & Implementation Pattern

**Status**: Pattern
**Tags**: Claude Code, Windows, PowerShell, Status Line, Hooks, Settings JSON, Git Bash, ANSI Colors, Multi-line Output
**Date Added**: 2026-05-28
**Applies to**: Claude Code CLI on Windows 11 / Windows Server, any project

______________________________________________________________________

## Problem

On Windows, configuring `statusLine.command` (and command-based `hooks`) in `settings.json` fails silently in ways that look like the setting is being ignored. There is no visible error, no log line, just an empty status bar. Three stacked failure modes are common:

1. **`~` not expanded by `pwsh -File`** — the literal string `~` reaches PowerShell, which does not expand it the way bash does. The script path is not found and `pwsh` exits 64.
1. **Git Bash backslash mangling** — when Git Bash is installed (the typical Windows dev setup), Claude Code routes `statusLine.command` through Git Bash, not PowerShell directly. Git Bash treats `\` as an escape character, so `C:\Users\me\script.ps1` arrives with separators stripped. The command fails with no surfaced error.
1. **`[Console]::In.ReadToEnd()` returns empty under Git Bash pipe** — the PowerShell script reads stdin via the .NET console handle, but Git Bash pipes stdin through the process's pipe handle. The console reader returns nothing, the script produces no output, the status bar stays blank.

A "fix" that addresses only #1 (absolute path with backslashes) still fails on #2 and #3.

______________________________________________________________________

## Solution

### `settings.json` command shape (both user-level and project-level)

```json
{
  "statusLine": {
    "type": "command",
    "command": "powershell -NoProfile -File C:/Users/<USER>/.claude/statusline-command.ps1"
  }
}
```

Three rules:

| Rule                                                                 | Why                                                                                              |
| -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| Use `powershell` (Windows PowerShell 5.1), not `pwsh` (PowerShell 7) | `powershell` is always on Git Bash's `PATH`; `pwsh` often isn't, depending on PS7 install method |
| Use **forward slashes** in the path                                  | Git Bash leaves `/` alone; backslashes are silently stripped                                     |
| Never use `~` — write the absolute path                              | `pwsh -File` / `powershell -File` does not expand `~`                                            |

Same rules apply to any other command-based setting on Windows: `hooks.*.command`, `mcpServers.*.command` (when invoking PowerShell scripts), etc.

### PowerShell script stdin contract

```powershell
$ErrorActionPreference = 'SilentlyContinue'

$raw = $input | Out-String      # NOT [Console]::In.ReadToEnd()
if (-not $raw) { return }
try { $j = $raw | ConvertFrom-Json } catch { return }
```

`$input` is the pipeline variable that PowerShell populates from stdin when the script is invoked via `... | powershell -File ...`. It works whether the parent is Git Bash, cmd.exe, or PowerShell. `[Console]::In.ReadToEnd()` only works reliably when the parent attaches a console handle (i.e., interactive PowerShell), and returns empty when Git Bash pipes stdin.

### JSON schema notes (the script reads from stdin)

Reliable fields (always present in normal sessions):

- `workspace.current_dir` — preferred over the equivalent top-level `cwd` (per docs, "both contain the same value")
- `model.display_name`, `model.id`
- `context_window.used_percentage` / `.remaining_percentage` (may be `null` before first API call and immediately after `/compact`)
- `cost.total_cost_usd`, `cost.total_duration_ms`, `cost.total_api_duration_ms`, `cost.total_lines_added`, `cost.total_lines_removed`

Often absent in normal sessions — do NOT depend on:

- `worktree.branch` — only populated in `--worktree` sessions. Always shell out to `git rev-parse --abbrev-ref HEAD` instead.
- `workspace.git_worktree` — only populated when cwd is inside a linked git worktree.
- `rate_limits.*` — only populated for Claude.ai Pro/Max subscribers, only after the first API response.
- `pr.*`, `worktree.*`, `effort.*`, `vim.*`, `agent.*`, `session_name` — all conditionally absent.

### Two-variable pattern for cwd (truncation pitfall)

A common bug: truncating `$cwd` for display but reusing the same variable for `git -C $cwd ...`. The shortened string is no longer a real path, git silently fails, and the branch never appears.

```powershell
$cwd        = $j.workspace.current_dir
$cwdDisplay = $cwd
if ($cwdDisplay.Length -gt 40) {
    $cwdDisplay = '...' + $cwdDisplay.Substring($cwdDisplay.Length - 37)
}
# Use $cwd for git calls, $cwdDisplay for output rendering.
```

### Multi-line output

Each line written to stdout becomes a row in the status bar. Either emit them as separate PowerShell statements (each implicit `Write-Output`) or build the lines and conditionally emit:

```powershell
$line1
$line2
if ($line3) { $line3 }
```

The status bar adapts to the row count automatically.

### ANSI colors (works in modern Windows Terminal / VS Code terminal)

```powershell
$esc    = [char]27
$Cyan   = "$esc[36m"
$Green  = "$esc[32m"
$Yellow = "$esc[33m"
$Red    = "$esc[31m"
$Dim    = "$esc[2m"
$Reset  = "$esc[0m"
```

Standard threshold pattern for progress bars: 🟢 `<70%` → green, 🟡 `70–89%` → yellow, 🔴 `≥90%` → red.

Emojis (`📁 🌿 📝 ⏱ 🔌 🚦`) render in Windows Terminal and the integrated VS Code terminal but not in legacy `conhost.exe`. Modern Claude Code installs always launch in Windows Terminal — assume rendering is available.

______________________________________________________________________

## Verification recipe

Before restarting Claude Code, prove the script works end-to-end from a Git Bash shell (which mimics what Claude Code does internally):

```bash
echo '{"workspace":{"current_dir":"C:/path/to/repo"},"model":{"display_name":"Opus"},"context_window":{"used_percentage":42},"cost":{"total_cost_usd":1.23,"total_duration_ms":425000,"total_api_duration_ms":61000}}' \
  | powershell -NoProfile -File C:/Users/<USER>/.claude/statusline-command.ps1
```

Expected: one or more output lines, exit 0. If output is empty or exit is non-zero, the same will happen inside Claude Code.

If the statusline is still blank after restart, run `claude --debug` once — the debug output prints the statusline command's exit code and stderr to the terminal. This is currently the only built-in logging mechanism for statusline execution.

______________________________________________________________________

## Pitfalls discovered (failure modes catalog)

| Symptom                                                     | Root cause                                                      | Fix                                                                  |
| ----------------------------------------------------------- | --------------------------------------------------------------- | -------------------------------------------------------------------- |
| Status bar empty, exit code 64 in `--debug`                 | `~` not expanded                                                | Use absolute path                                                    |
| Status bar empty, exit code unclear                         | Git Bash strips `\` from path                                   | Use forward slashes                                                  |
| Status bar empty, script seems fine                         | `pwsh` not in Git Bash PATH                                     | Use `powershell` instead                                             |
| Status bar empty, script runs but emits nothing             | `[Console]::In` returns empty                                   | Use `$input \| Out-String`                                           |
| Branch never appears, cwd shows correctly                   | `$cwd` mutated by truncation before git call                    | Separate `$cwd` and `$cwdDisplay`                                    |
| Wrong branch appears in non-git workspaces                  | Fallback to `(Get-Location).Path` picks up the script's own dir | Trust only paths Claude Code passes — don't fall back to process cwd |
| Status bar shows on first restart but stale data thereafter | Settings reloaded but `statusLine` is read at startup only      | `/exit` and `claude` again after any `statusLine` config change      |

______________________________________________________________________

## Performance considerations

- The script runs after every assistant message (debounced at 300 ms). It must finish quickly.
- Avoid more than 1–2 git subprocesses per invocation. On large repos, `git diff --numstat` can take >100 ms; multiple sequential git calls compound to visible UI lag.
- For richer git status, consider caching by `session_id` to a temp file with a short TTL (5 s is a reasonable default).
- Available env vars set by Claude Code v2.1.153+: `$env:COLUMNS`, `$env:LINES` — use for terminal-width-aware truncation.
- Optional `refreshInterval` (seconds) in `settings.json` re-runs the command on a fixed timer in addition to event-driven updates. Useful when the session is idle but external state (git, time) changes.

______________________________________________________________________

## Reference implementation

A complete three-line implementation (identity / usage / Pro rate-limits) covering the four canonical docs patterns (context window bar, git status with colors, cost and duration, multi-line) lives at:

- Script: `C:/Users/<USER>/.claude/statusline-command.ps1`
- Settings (user): `C:/Users/<USER>/.claude/settings.json`
- Settings (project): `<repo>/.claude/settings.json`

Both settings files use the same command shape; project-level mirrors user-level intentionally so the status line works whether the user opens the project from any cwd or from outside the repo.

______________________________________________________________________

## Official docs

- [Customize your status line](https://code.claude.com/docs/en/statusline) — the canonical reference. Note the **Windows configuration** section: easy to miss, contains the Git Bash routing warning.
- [Available data](https://code.claude.com/docs/en/statusline#available-data) — full JSON schema with which fields can be absent vs. null.
