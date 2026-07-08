# TM #58: Claude Code CWD Doubling — `claude.exe` Placed Inside `.claude/` (2026-05-28) [Diagnosed]

**Problem**: `/hooks` shows 0 and no hooks fire. No error message. Settings appear correct in `.claude/settings.json`.

**Root Cause**: `claude.exe` was placed inside the `.claude/` folder and launched from there. Claude Code's working directory became `.claude/`, so it looked for project settings at `<CWD>/.claude/settings.json` = `.claude/.claude/settings.json` — a path that does not exist.

______________________________________________________________________

## Rule

**Always launch `claude.exe` from the project root (or any directory that IS the project root).** Never place `claude.exe` inside `.claude/` and launch it from there.

Claude Code resolves `.claude/settings.json` relative to its CWD. If CWD is already `.claude/`, the resolved path doubles up to `.claude/.claude/settings.json` — silently, with no error.

| CWD at launch          | Settings path resolved                         | Result            |
| ---------------------- | ---------------------------------------------- | ----------------- |
| `<repo-root>/`         | `<repo-root>/.claude/settings.json` ✅         | Hooks load        |
| `<repo-root>/.claude/` | `<repo-root>/.claude/.claude/settings.json` ❌ | 0 hooks, no error |

______________________________________________________________________

## Fix

Move `claude.exe` to the repo root (or anywhere outside `.claude/`). Add it to `.gitignore` so it is not tracked:

```
# .gitignore
claude.exe
```

Launch by double-clicking or opening a terminal at the repo root and running `claude`.

______________________________________________________________________

## Diagnostic

If `/hooks` = 0 with no obvious cause, check `~/.claude/debug/*.txt` around line 20 for a line like:

```
Broken symlink … .claude\.claude\settings.json
```

That confirms the CWD-doubling root cause.

______________________________________________________________________

## Reference

- Full pattern guide: `.github/Agnostic Instructions/CLAUDE_CODE_PROJECT_ROOT_CWD_PATTERN.md`
- Memory: `feedback_claude_launch_cwd_must_be_repo_root`
