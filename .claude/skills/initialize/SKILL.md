---
description: Initialize a Claude Code session with full project context
allowed-tools: Read Glob Grep
model: inherit
effort: medium
---

# Session Initialization

Perform the following startup routine:

1. **Read session state**: 
   !`cat SESSION_LOG.md | tail -80`

2. **Check for paused tasks**:
   - Scan SESSION_LOG.md for any `⏸ PAUSED:` markers
   - If found: list them prominently in the baseline report (step 6) under a dedicated **Paused Tasks** field, and treat them as **higher priority than any `<next_steps>` from a compaction summary**
   - Do NOT auto-resume a paused task — wait for explicit user instruction
   - If none found: continue normally

3. **Check pending work**:
   !`cat docs/specs/pending/INDEX.md | head -60`

4. **Check pending notes**:
   !`cat docs/notes/PENDING_NOTES.md`
   - List every entry not tagged `[resolved]` (any other tag — see `.claude/skills/note/SKILL.md` for the full label vocabulary — or untagged)
   - Surface these in the baseline report (step 6) under a dedicated **Pending Notes** field
   - Do not act on any note — they are queued topics, not instructions to execute

5. **Check current branch**:
   !`git status && git log --oneline -5`

6. **Check tool-routing map staleness** (opt-in feature — this step is read-only and only acts if a map already exists):
   !`cat .claude/tool-map.local.json 2>/dev/null || echo "NO_TOOL_MAP"`
   - If the output is `NO_TOOL_MAP` (file absent): the user has not opted into the tool-routing map. Say **nothing** about it — do not nag about an opt-in feature they haven't enabled.
   - If the file exists: compare its `tool_names` array (the full sorted tool-name set captured when the map was generated) against the tool names available in **this** session.
     - **Identical set** → the map is current. Note it in one line under step 7: `Tool-map: current (N tools, generated <date>).`
     - **Any difference** (a tool added or removed since generation) → the map is **stale**. Surface under step 7: `⚠ Tool-map STALE — toolset changed since <date> (+X new / −Y removed). Run /sync-tool-map to refresh.`
   - This step **never writes a file, never runs `/sync-tool-map`, and never registers the hook** — regenerating the map is the user's call. It only reports current-vs-stale. (This works within `/initialize`'s read-only `Read Glob Grep` contract precisely because `sync-tool-map` stores `tool_names` in cleartext — no hash recomputation, and thus no `Bash`, is needed.)

7. **Report baseline summary** including:
   - Current branch and clean/dirty state
   - Last session date and objective
   - Pending work items (top 3-5)
   - **Pending notes** (unresolved entries from `docs/notes/PENDING_NOTES.md`)
   - Any known issues from session log
   - **Paused tasks** (if any `⏸ PAUSED:` markers found — do NOT auto-resume)
   - **Tool-map status** (only if `.claude/tool-map.local.json` exists — current or stale, per step 6; omit the line entirely if no map file exists)
   - Recommended next action

8. **Create branch if needed**: If on `main` and work is planned, suggest creating a feature branch.
