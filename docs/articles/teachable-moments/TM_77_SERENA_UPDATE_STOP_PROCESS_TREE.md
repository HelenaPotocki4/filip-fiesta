# TM #77 — Serena Update: Stop the Full Process Tree Before git pull

**Doc Type**: Teachable Moment
**Tags**: Serena, PowerShell, Process Tree, Git, Update, File Lock
**Date Added**: 2026-06-24

______________________________________________________________________

## What Happened

Attempted `git pull` in `C:\serena` while Serena MCP server was running. Git refused:

```text
error: cannot pull with rebase: You have unstaged changes.
error: please commit or stash them.
```

The running Serena server had modified `.serena/project.yml` (auto-generated config fields), and also held a file lock on it. Two separate blockers:

1. **File lock** — `Stop-SerenaAll.ps1` called `Stop-Process` on the port owner (the `uv` launcher), but `uv` spawns a Python child process. Killing `uv` left the Python child running and holding the file lock.
1. **Modified config** — After the lock was released, `.serena/project.yml` had uncommitted auto-generated content (new config keys written by Serena on startup), blocking the merge.

## Root Causes

### 1. `Stop-Process` only kills the named PID — not its children

`uv run serena ...` forks a Python subprocess. When you kill the `uv` parent, the Python child becomes an orphan — still running, still holding file handles.

**Fix**: Use `taskkill /T /F /PID $procId` which kills the full process tree:

```powershell
# Before (wrong — orphans the Python child):
Stop-Process -Id $procId -Force

# After (correct — kills entire tree):
taskkill /T /F /PID $procId 2>$null | Out-Null
```

### 2. Serena writes auto-generated fields to `project.yml` on startup

When Serena starts against a project, it may add new config keys to `.serena/project.yml` (e.g. `language_backend:`, `added_modes:`, new language entries). These are schema migrations, not user edits. They block `git pull` because git sees them as uncommitted local changes.

**Fix**: If the added content has no value set (empty keys with comments), it is safe to discard:

```bash
git checkout -- .serena/project.yml
git pull
```

If the auto-generated content adds meaningful new keys with values, commit it first, then pull.

## Fix — Safe Serena Update Procedure

```powershell
# 1. Stop Serena (kill full process tree)
#    Run Stop-SerenaAll.ps1 (uses taskkill /T /F)

# 2. Check for auto-generated changes in project.yml
cd C:\serena
git status
git diff .serena/project.yml

# 3a. If only empty/comment-only keys added — discard and pull
git checkout -- .serena/project.yml
git pull

# 3b. If meaningful config values were changed — commit first
git add .serena/project.yml
git commit -m "chore: update serena project.yml schema (auto-generated)"
git pull

# 4. Restart Serena
```

## Key Rule

Always stop Serena **before** running `git pull` in the Serena directory or in any project repo that Serena has open. Serena holds file handles on config files while running.

## Related

- `Stop-SerenaAll.ps1` — stop script; `taskkill /T /F` fix applied June 2026
- `SERENA_SERVER_DEPLOYMENT_GUIDE.md` §6 — auto-start on boot

## Source

Observed: 2026-06-24 — Serena `git pull` blocked by file lock from orphaned Python child process after `Stop-Process` on `uv` launcher.
Fix: `taskkill /T /F /PID $procId` kills the full process tree including children.
