# TM #77: Serena Update — Stop the Full Process Tree Before git pull

**Doc Type**: Teachable Moment
**Tags**: Serena, PowerShell, Process Tree, Git, Update, File Lock
**Date Added**: 2026-06-24

## What Happened

A `git pull` in `C:\serena` failed while the Serena MCP server was running, with git refusing due
to unstaged changes. Two blockers were present: the running Serena server had modified
`.serena/project.yml` (auto-generated config fields) and held a file lock on it; `Stop-SerenaAll.ps1`
had called `Stop-Process` on the port-owning `uv` launcher, but `uv` spawns a Python child process,
so killing `uv` left the Python child running and still holding the file lock.

## Root Cause

`Stop-Process` only kills the named PID, not its children — `uv run serena ...` forks a Python
subprocess that becomes an orphan (still holding file handles) when only the parent is killed.
Separately, Serena writes auto-generated schema fields to `project.yml` on startup (e.g.
`language_backend:`, `added_modes:`); these are schema migrations, not user edits, but git sees
them as uncommitted local changes blocking the pull.

## Fix

Use `taskkill /T /F /PID $procId` instead of `Stop-Process` to kill the entire process tree
including children. Before pulling, check `git diff .serena/project.yml`: if only empty/comment-
only keys were added, discard with `git checkout -- .serena/project.yml` and pull; if meaningful
values were added, commit them first, then pull. Key rule: always stop Serena (full process tree)
before running `git pull` in the Serena directory or any repo Serena has open, since it holds file
handles on config files while running.

## Links

- Full article: `docs/articles/teachable-moments/TM_77_SERENA_UPDATE_STOP_PROCESS_TREE.md`
