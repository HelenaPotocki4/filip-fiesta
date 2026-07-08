---
mode: agent
description: Trigger `Shutdown` routine — update `SESSION_LOG.md`, append learned knowledge to `initialize/SESSION_MEMORY.md`, run a light housekeeping/notes check, and verify persistence.
---

You are ending a Copilot CLI session for this project.

If the user message contains the codeword `Shutdown`, execute this routine in order.

## Step 0 — Post-implementation cleanup gate

**Before anything else**, run through ALL of these checks — do not skip any:

**Specs:**
- Were any specs implemented this session? If yes:
  - Move spec from `docs/specs/pending/` → `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD` suffix
  - Remove row from High Priority section in `docs/specs/pending/INDEX.md`
  - Add row to "Recently Completed" section; update "Last Updated" date

**TEMPLATE_CHANGELOG.md:**
- Was any code, config, documentation, or template file changed this session? If yes, verify a new version entry exists in `TEMPLATE_CHANGELOG.md`. If missing, add it now.

**OVERVIEW.md (knowledge-mcp-server Docs tab):**
- Were any changes made to `knowledge-mcp-server/` this session? If yes, open `knowledge-mcp-server/OVERVIEW.md` and verify the MCP Tools table lists all currently enabled built-in tools.

**Version files (if TEMPLATE_CHANGELOG.md got a new entry):**
- Bump `VERSION_TAG` and `LAST_UPDATED` in ALL FOUR init/update files and add a one-line changelog row:
  - `docs/instructions/AI_INIT.md` — bump patch
  - `docs/instructions/AI_UPDATE.md` — bump patch
  - `.claude/AI_INIT.md` — bump patch
  - `.claude/AI_UPDATE.md` — bump patch
  - Row format: `| vX.Y.Z | YYYY-MM-DD | Reviewed and verified for template vA.B.C. |`

Do not skip or defer this gate — these are the steps that get missed without it.

## Step 0a — Light housekeeping check

Signals only — do not run the full `Housekeeping` routine:

```
grep -c "^## Session [0-9]" SESSION_LOG.md
git worktree list
```

Read `docs/notes/PENDING_NOTES.md` (if it exists).

- Session log: if the block count exceeds 5, note that compaction is due
- Worktrees: if any entries beyond the primary working tree are listed, note them as possible orphans
- Notes: if any entries are tagged `[resolved]` (safe to remove) or are any other tag/untagged and
  dated more than 30 days ago (stale, no progress — same staleness definition as
  `housekeeping.prompt.md` Step 3a), note them
- If any signal fires, recommend running the `Housekeeping` routine in the final summary — do not
  run it automatically as part of shutdown

## Step 1 — Summarize current session changes

Report:
- Current branch
- Files changed/created
- Validation commands run and outcomes
- The housekeeping recommendation from Step 0a, if any signal fired

## Step 2 — Update session log

Append a new session entry to `SESSION_LOG.md` with:
- Objective
- Work completed
- Files created/modified
- Testing results
- Pending work
- Next steps
- Current status

## Step 3 — Extract and persist learned knowledge

**Branch check first**: this step writes files. Check the current branch before the first file
write below — if it's `main`/`master`, create a feature branch now. Do not carry forward a
"main is clean" conclusion from Steps 0–2 into this step; those steps were read-only or
already-committed-state checks, this one writes new content.

Append a dated entry to `initialize/SESSION_MEMORY.md` with:
- Newly learned repository facts
- New conventions/workflows discovered
- Any follow-up cautions for the next session

Use the entry template defined in `initialize/SESSION_MEMORY.md`, including a `### YYYY-MM-DD HH:MM UTC` heading per entry.

Keep entries concise and factual.

## Step 4 — Verify state preservation

Read back the last entry from:
- `SESSION_LOG.md`
- `initialize/SESSION_MEMORY.md`

Then confirm both updates were persisted for the next independent session.
