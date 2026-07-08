# Halt-State and Version-Drift Banners — Two Pure-File-Read Injection Hooks (Opt-In)

**Doc Type**: Guide
**Tags**: UserPromptSubmit, Hooks, Fail-Open, Opt-In, SESSION_LOG, compaction_stop, Version Drift, Behavioral Enforcement
**Date Added**: 2026-07-06

______________________________________________________________________

## What this is

Two fully local, per-user, opt-in `UserPromptSubmit` hooks, bundled in this one doc because
they share an identical mechanism and risk profile: both read a small, bounded slice of a
tracked file, regex-match it, and emit a warning only when something is actually wrong. Neither
spawns a subprocess or makes a network call, so neither needs the timeout/kill treatment
`inject-git-state.ps1` requires.

- **`.claude/hooks/inject-paused-task-banner.ps1`** — counters `.claude/rules/compaction_stop.md`:
  that rule documents a `⏸ PAUSED: [task]` marker for `SESSION_LOG.md`, but the marker has had
  zero real usage in this repo's history and no way to be marked resolved. This hook makes an
  unresolved pause unavoidable at the decision point instead of relying on the agent remembering
  to check.
- **`.claude/hooks/inject-version-drift-banner.ps1`** — counters `.claude/rules/ changelog_version_update.md`: this repo has had two real drift incidents (`copilot- instructions.md`'s footer stuck at `2.24.0` for months; `INDEX.md`'s stats table out of sync)
  where a text rule said "keep 5 files in sync" and nothing mechanically checked it.

Both instantiate the pattern documented in
`docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` — see that article for the
full rationale (why force-injection beats rule-text revisions, the presence-not-obedience
ceiling, the fail-open requirement).

**This is opt-in, not automatic.** An untouched checkout of this template ships none of this
active — each hook only runs if you register it yourself in your personal, gitignored
`.claude/settings.local.json` (Step 2 below).

______________________________________________________________________

## Honest ceiling — read this before enabling

- **Forces presence, not obedience.** Both banners are reliably injected when something is
  noteworthy; nothing forces the agent to act on either. A paused-task warning can still be
  ignored, same as a git-state warning can.
- **Silent when nothing is wrong**, same budget choice as `inject-git-state.ps1` — no paused
  task, no version drift, no output at all. Cost is paid only on flagged turns.
- **The paused-task hook is SESSION_LOG.md-only.** `compaction_stop.md` also documents a
  plan-file marker format (`⏸ [task] — PAUSED:`, different position) — that format is
  intentionally out of scope, since plan-file paths are per-session and unpredictable, not
  reliably scannable by a tracked script.
- **The version-drift hook only checks the 5 files `changelog_version_update.md` tracks** — it
  is not a general-purpose "any doc is stale" detector, and a missing tracked file is skipped
  (not flagged), since the hook can't distinguish "removed in a downstream fork" from "drift."

______________________________________________________________________

## Step 1 — What each hook does

### `inject-paused-task-banner.ps1`

1. Reads the hook payload from stdin, extracts `.cwd`.
1. Reads `<cwd>/SESSION_LOG.md` in full (cheap — the file runs well under 1000 lines in normal
   use) and scans every line for two markers: `⏸ PAUSED: [task]` and `▶ RESUMED: [task]` (the
   companion marker introduced alongside this hook — see `.claude/rules/compaction_stop.md`'s
   "Marking a paused task as resumed" section).
1. **Per-task, last-marker-wins matching**: for each task name, finds its own last marker by
   file position (its most recent `PAUSED` or `RESUMED` line) and uses that alone to decide
   current status. Two simpler designs were tried and rejected: global "last marker in the whole
   file wins" (an unrelated task's `RESUMED` line would incorrectly clear a different, still-
   active pause), and "was this task ever resumed anywhere" (a task paused, resumed, then paused
   again under the same name would be wrongly treated as resolved, since the resume happened
   before the second pause, not after it).
1. Any task still paused → one banner naming all of them. None active → nothing.
1. **Always exits 0.** Missing file, no `.cwd`, or any error → silent (no fallback line) — a
   broken read must not be mistaken for "nothing paused."

### `inject-version-drift-banner.ps1`

1. Reads the hook payload from stdin, extracts `.cwd`.
1. Reads `TEMPLATE_CHANGELOG.md`'s first 15 lines to get the truth version from its top
   `## [X.Y.Z]` entry.
1. For each of `.claude/AI_INIT.md`, `.claude/AI_UPDATE.md`, `docs/instructions/AI_INIT.md`,
   `docs/instructions/AI_UPDATE.md`: reads the first **40** lines (not 15 — one of these files
   has a "Version Verification" section that pushes its newest changelog row past line 15) and
   extracts the embedded `Template vX.Y.Z` from the newest row.
1. Reads `.github/copilot-instructions.md`'s last 5 lines for its `**Template Version**: X.Y.Z`
   footer (a bare version, not the `Template vX.Y.Z` prose form the other 4 files use).
1. Any file whose embedded version disagrees with the truth → one banner listing all of them
   with found-vs-expected. All match → nothing. A file that can't be read/parsed is skipped, not
   flagged.
1. **Always exits 0.**

______________________________________________________________________

## Step 2 — Register the hooks (opt-in, you do this yourself)

Add both as separate entries in your personal `.claude/settings.local.json`'s `UserPromptSubmit`
array — the same pattern `GIT_STATE_BANNER.md` documents for adding a second hook alongside the
tool-map hook. If you already have other hooks registered, add these as **additional** entries;
do not replace existing ones:

```json
"hooks": {
  "UserPromptSubmit": [
    {
      "hooks": [
        {
          "type": "command",
          "command": "powershell -NoProfile -File \"${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-paused-task-banner.ps1\""
        }
      ]
    },
    {
      "hooks": [
        {
          "type": "command",
          "command": "powershell -NoProfile -File \"${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-version-drift-banner.ps1\""
        }
      ]
    }
  ]
}
```

Each hook runs independently on the same `UserPromptSubmit` event — their outputs are separate
`additionalContext` blocks, and a slow/broken read in one cannot affect the other.

The commands use **project-relative paths**, not `$USERPROFILE` — Claude Code executes hook
commands with the project root as the working directory.

`.claude/settings.local.json` is gitignored and machine-specific — this registration step is
never shipped active by the template; you opt in per machine.

______________________________________________________________________

## Copilot parity — N/A

Same as `GIT_STATE_BANNER.md`: Copilot CLI has no `UserPromptSubmit`-equivalent auto-injection
mechanism, so there is nothing to mirror for either hook. The underlying conventions each hook
enforces (`▶ RESUMED:` marker, keeping the 5 version files in sync) are still documented in
their respective Copilot-side instruction files
(`.github/instructions/paused-task-state.instructions.md`,
`.github/instructions/changelog-version-update.instructions.md`) — Copilot users just don't get
the automatic per-turn check.

______________________________________________________________________

**Related**: `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` ·
`docs/articles/tools/GIT_STATE_BANNER.md` · `docs/articles/tools/TOOL_ROUTING_MAP.md` ·
`.claude/rules/compaction_stop.md` · `.claude/rules/changelog_version_update.md` ·
`.claude/hooks/inject-paused-task-banner.ps1` · `.claude/hooks/inject-version-drift-banner.ps1`
