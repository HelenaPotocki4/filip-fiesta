# TM #14: CLI Crash Recovery — Check Session Context First (Feb 13, 2026; updated Mar 25, 2026)

**Problem**: CLI crashed (or was killed); went directly to git, missed 160+ min of progress, assumed work was lost.
**Root Cause**: Skipped session context folders and went to git first.
**Solution**: Check `~/.copilot/session-state/` checkpoints FIRST.

## Recovery Pattern

```powershell
# Step 1: Find the killed session folder
Get-ChildItem ~/.copilot/session-state/ | Sort-Object LastWriteTime -Descending

# Step 2: Read plan.md → item-by-item status (✅ done vs IN PROGRESS)
# Step 3: Read checkpoints/index.md → list of checkpoints
# Step 4: Read the LATEST checkpoint file → richest context available
```

## Why Checkpoints Beat SESSION_LOG.md

The `checkpoints/` folder contains:

- Full conversation history (`<history>`)
- In-progress files with exact line numbers (`<important_files>`)
- Technical decisions and architecture notes (`<technical_details>`)
- Exact next steps (`<next_steps>`)

SESSION_LOG.md is for humans; checkpoints are for AI agent recovery.

## Pattern

```
❌ CLI crashes → go to git → assume work lost → start over
✅ CLI crashes → read ~/.copilot/session-state/ → latest checkpoint → resume exactly
```

**Impact**: Recovered 160+ minutes of work with zero loss in Mar 2026.
