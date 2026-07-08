# TM #56: Claude Code Status Line on Windows — Three Stacked Failure Modes (2026-05-28) [Diagnosed]

**Problem**: Status line silently empty. Three rounds of "fixes" did not work — the bar stayed blank after every restart, with no visible error.

**Root Cause**: Three independent bugs stacked on top of each other. Fixing only one or two left the symptom unchanged, so each apparent failure looked like a regression of the previous fix.

| #   | Bug                                                                                                                                                                          | Symptom      | Fix                                        |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ | ------------------------------------------ |
| 1   | `pwsh -File ~/.claude/statusline-command.ps1` — `~` is not expanded by `pwsh -File`                                                                                          | Exit 64      | Absolute path                              |
| 2   | Backslashes in path: `C:\Users\...\script.ps1` — on Windows, Claude Code routes `statusLine.command` through **Git Bash** (when installed), which strips `\` as escape chars | Silent fail  | Forward slashes: `C:/Users/.../script.ps1` |
| 3   | Script reads stdin via `[Console]::In.ReadToEnd()` — returns empty when invoked through a Git Bash pipe (no console handle attached)                                         | Empty output | `$input \| Out-String`                     |

Bonus bug discovered in the same script: cwd variable mutated for display ('...' + truncated) and then reused for `git -C $cwd rev-parse`. Truncated string is not a valid path → branch never showed. Fix: separate `$cwd` (full, for git) from `$cwdDisplay` (truncated, for output).

______________________________________________________________________

## Rule

On Windows, any command-string setting in `settings.json` (`statusLine.command`, `hooks.*.command`, etc.) must follow three rules:

1. **`powershell`** — not `pwsh` (PS7 often not on Git Bash's PATH; PS5.1 always is)
1. **Forward slashes** — never backslashes in paths
1. **`$input | Out-String`** — never `[Console]::In.ReadToEnd()` to read stdin in the PS script

Canonical Windows shape:

```json
"statusLine": {
  "type": "command",
  "command": "powershell -NoProfile -File C:/Users/<USER>/.claude/statusline-command.ps1"
}
```

______________________________________________________________________

## Diagnostic

If the status bar is empty after a config change, run `claude --debug` once. The debug output prints the statusline command's exit code and stderr to the terminal — currently the only built-in logging for this. Stacked failures still surface here (you see the exit code of whichever bug Claude Code hit first).

Before restarting Claude Code, verify the script end-to-end from a shell:

```bash
echo '{"workspace":{"current_dir":"C:/repo"},"model":{"display_name":"Opus"},"context_window":{"used_percentage":42}}' \
  | powershell -NoProfile -File C:/Users/<USER>/.claude/statusline-command.ps1
```

Expected: at least one output line, exit 0. If the script fails here, it will fail inside Claude Code.

______________________________________________________________________

## Prevention

- Full pattern guide: `.github/Agnostic Instructions/CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md`
- User-level memory `windows-statusline-hook-paths` — applies the rules whenever statusline or hook config is being edited on Windows
- After any `statusLine` config change: `/exit` and `claude` again — the field is read at startup only, even though most other settings reload live
