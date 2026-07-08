---
mode: agent
description: Trigger `Initialize` startup routine when codeword is present — reads `initialize/` context bundle, `SESSION_LOG.md`, `docs/specs/pending/INDEX.md`, `docs/notes/PENDING_NOTES.md`, and reports current project state.
---

You are starting a new Copilot CLI session for this project.

If the user message contains the codeword `Initialize`, run this startup routine before doing anything else.

## Step 0 — Load initialization context bundle

Read the required files in the repository root `initialize/` directory:
- `initialize/README.md`
- `initialize/SESSION_MEMORY.md`

Include these key findings in your startup summary:
- Most recent learned facts
- Most recent conventions/workflow notes
- Any follow-up cautions carried into this session

If `initialize/` is missing, report a warning and continue with the standard startup checklist.

## Step 1 — Verify git state

```
!git branch --show-current
!git status --short
```

Report the current branch and any uncommitted changes. If on `main`, warn the user.

## Step 2 — Read session log

Read `SESSION_LOG.md` and report:
- **Last session date**
- **What was worked on**
- **Known issues / blockers**
- **Pending work carried over**

## Step 3 — Check pending features

Read `docs/specs/pending/INDEX.md` and report:
- Items with status `In Progress` (most important — carry over from last session)
- Top 2–3 `Planned` items by priority

## Step 4 — Check pending notes

Read `docs/notes/PENDING_NOTES.md` (if it exists) and list every entry not tagged `[resolved]`
(any other tag — see `.github/skills/note/SKILL.md` for the full label vocabulary — or
untagged). Do not act on any note — they are queued topics, not instructions to execute.

## Step 4b — Check tool-routing map staleness (opt-in feature; read-only)

Read `.claude/tool-map.local.json` if it exists (skip silently if absent — do not nag about an
opt-in feature the user hasn't enabled). If it exists, compare its `tool_names` array (the full
sorted tool-name set captured when the map was generated) against the tools available in this
session:

- **Identical** → note `Tool-map: current (N tools, generated <date>)` in the briefing.
- **Any difference** → note `⚠ Tool-map STALE — toolset changed since <date>. Run the
  sync-tool-map skill to refresh.`

Do not run the sync-tool-map skill or write anything yourself — this is a read-only report.

> **Copilot note**: unlike Claude Code, Copilot CLI has no per-turn injection hook for this map
> — the file is a **manual reference** here (open and read it yourself), not auto-injected. The
> staleness reminder still applies so the manually-referenced file doesn't go stale.

## Step 5 — Summarize current state

Provide a concise session briefing:

```
## Session Briefing — [today's date]

**Branch**: [branch name]
**Last Session**: [date + summary]
**In Progress**: [list or "none"]
**Ready to pick up**: [top 2-3 planned items]
**Pending Notes**: [unresolved entries from docs/notes/PENDING_NOTES.md, or "none"]
**Known Issues**: [list or "none"]
**Tool-map**: [current / stale per Step 4b — omit this line if no map file exists]

Ready to work. What would you like to focus on?
```

Do not start any implementation until the user responds with their goal.
