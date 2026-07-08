# Claude Code — Project Root CWD Requirement

**Status**: Pattern
**Tags**: Claude Code, CWD, settings.json, hooks, .claude, Windows
**Date Added**: 2026-05-28
**Applies to**: Claude Code CLI, any OS

______________________________________________________________________

## Problem

`/hooks` shows 0. Hooks never fire. `.claude/settings.json` looks correct. No error is displayed.

Claude Code resolves its project settings path as `<CWD>/.claude/settings.json`. If `claude.exe` is placed inside `.claude/` and launched from there, the CWD becomes `.claude/`, and the resolved path doubles to `.claude/.claude/settings.json` — a path that does not exist. The failure is completely silent.

______________________________________________________________________

## Rule

**Launch Claude Code from the project root — never from inside `.claude/`.**

| CWD at launch          | Settings resolved                              | Result                      |
| ---------------------- | ---------------------------------------------- | --------------------------- |
| `<repo-root>/`         | `<repo-root>/.claude/settings.json` ✅         | All hooks and settings load |
| `<repo-root>/.claude/` | `<repo-root>/.claude/.claude/settings.json` ❌ | 0 hooks, silent             |

______________________________________________________________________

## Recommended Setup (keeping `claude.exe` per-project)

Place `claude.exe` in the **repo root** (not inside `.claude/`). This lets you launch by double-clicking or opening a terminal at the root — CWD is the project root automatically.

Add to `.gitignore` so the binary is not tracked:

```gitignore
# Copilot CLI executables (local only)
claude.exe
```

Alternatively, keep `claude.exe` anywhere on your PATH and `cd` to the project root before running `claude`.

______________________________________________________________________

## Diagnostic

If `/hooks` = 0 with correct-looking settings, check the debug log:

```powershell
Get-ChildItem "$env:USERPROFILE\.claude\debug\" | Sort-Object LastWriteTime -Descending | Select-Object -First 1 | Get-Content | Select-Object -First 30
```

Look for a line like:

```
Broken symlink … .claude\.claude\settings.json
```

That confirms CWD doubling. Fix: move the launcher to the repo root.

______________________________________________________________________

## Related

- TM #58: `TM_58_CLAUDE_CODE_CWD_DOUBLING_EXE_IN_DOTCLAUDE_CONCISE.md`
- Windows settings/hooks path rules: `CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md`
- Memory: `feedback_claude_launch_cwd_must_be_repo_root`
