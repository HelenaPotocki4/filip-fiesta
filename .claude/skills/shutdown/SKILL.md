---
description: Properly close a Claude Code session with documentation updates
allowed-tools: Read Write Edit Glob Grep Bash
model: inherit
effort: medium
---

# Session Shutdown

Perform the following end-of-session routine:

1. **Check for uncommitted changes**:
   !`git status`

2. **Light housekeeping check** (signals only — do not run the full `/housekeeping` skill):
   !`grep -c "^## Session [0-9]" SESSION_LOG.md`
   !`git worktree list`
   !`cat docs/notes/PENDING_NOTES.md`
   - Session log: if the block count exceeds 5, note that compaction is due
   - Worktrees: if any entries beyond the primary working tree are listed, note them as possible orphans
   - Notes: if any entries are tagged `[resolved]` (safe to remove) or are any other tag/untagged and dated more than 30 days ago (stale, no progress — same staleness definition as `/housekeeping` Step 3a), note them
   - If any signal fires, recommend running `/housekeeping` in the final summary (step 8) — do not run it automatically as part of shutdown

3. **Verify documentation state** — run through ALL of these, do not skip:

   **Specs:**
   - Were any specs implemented this session? If yes:
     - Move spec from `docs/specs/pending/` → `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD` suffix
     - Remove row from High Priority section in `docs/specs/pending/INDEX.md`
     - Add row to "Recently Completed" section
     - Update "Last Updated" date in INDEX.md

   **TEMPLATE_CHANGELOG.md:**
   - Was any code, config, documentation, or template file changed this session? If yes, verify a new version entry exists in `TEMPLATE_CHANGELOG.md`. If missing, add it now before writing the session log.
   - Common things that need a TEMPLATE_CHANGELOG entry: new MCP tools, new KB articles, new rules, new skills, agent changes, ui.html changes.

   **OVERVIEW.md (knowledge-mcp-server Docs tab):**
   - Were any changes made to `knowledge-mcp-server/` this session? If yes, open `knowledge-mcp-server/OVERVIEW.md` and verify the **MCP Tools table** (line ~105) lists all currently enabled built-in tools. Add any missing tools; remove any deleted ones.

   **Version files (if TEMPLATE_CHANGELOG.md got a new entry):**
   - Bump `VERSION_TAG` and `LAST_UPDATED` in ALL FOUR init/update files and add a one-line changelog row:
     - `docs/instructions/AI_INIT.md` — bump patch, e.g. `AI_INIT_v2.1.1` → `AI_INIT_v2.1.2`
     - `docs/instructions/AI_UPDATE.md` — same pattern
     - `.claude/AI_INIT.md` — bump patch, e.g. `CLAUDE_INIT_v1.2.0` → `CLAUDE_INIT_v1.2.1`
     - `.claude/AI_UPDATE.md` — same pattern
     - Changelog row format: `| vX.Y.Z | YYYY-MM-DD | Reviewed and verified for template vA.B.C. |`

4. **Capture new knowledge** (always do this before writing the session log):
   - **Branch check first**: this step writes files. Run `git branch --show-current` before the
     first `Write`/`Edit` call below — if it's `main`/`master`, create a feature branch now. Do
     not carry forward a "we're on main and it's clean" conclusion from step 1/2 into this step;
     those steps ended read-only, this one doesn't. (`.claude/rules/branch_before_edit.md` — this
     exact skill's step 4 caused a 4th recurrence of the "wrap-up sandwiched between clean main
     and next Edit" pattern on 2026-07-06.)
   - Review the session for reusable patterns, workarounds, or non-obvious lessons
   - For each piece of worth-keeping knowledge:
     - Write a new article in `docs/articles/` using the `_KNOWLEDGE_TEMPLATE.md` format
     - Register it in `docs/articles/INDEX.md` (add row, bump count and Last Updated)
   - For any memorable failure or lesson learned, consider a Teachable Moment (TM) article in `docs/articles/` prefixed `TM_NN_`
   - If nothing new was learned, explicitly note "No new knowledge" — do not skip silently

5. **Scan for paused tasks before writing SESSION_LOG.md**:
   - Review this session for any tasks explicitly paused or stopped by the user
   - For each paused task, include in the SESSION_LOG.md entry (step 6):
     ```
     ⏸ PAUSED: [task name] — user explicitly stopped; DO NOT RESUME without explicit instruction
     ```
   - If a plan file exists, also add:
     ```
     ⏸ [task name] — PAUSED: explicitly halted. DO NOT RESUME without explicit user instruction.
     ```
   - If no tasks were paused, note "No paused tasks this session" in the session log — do not skip silently

6. **Update SESSION_LOG.md** with a new entry:
   ```markdown
   ## Session YYYY-MM-DD HH:MM UTC
   
   **Duration**: ~X minutes
   **Objective**: [What was accomplished]
   
   ### Work Completed
   - [List of tasks done]
   
   ### Files Modified
   - [List of changed files]
   
   ### Testing Results
   - [Test outcomes]
   
   ### Known Issues
   - [Outstanding problems, or "None"]
   
   ### Next Steps
   1. [Recommended follow-up actions]
   
   ### Current Status
   - [Brief summary]
   ```

7. **Commit and push** if there are uncommitted changes:
   - Stage all changes
   - Commit with conventional commit message
   - Push to remote branch
   - Create or update PR if applicable

8. **Final summary** to user with next steps and responsibility assignments — include the housekeeping recommendation from step 2 if any signal fired.
