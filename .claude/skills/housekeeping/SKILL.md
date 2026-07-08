---
description: Audit and clean up the repository state — local working tree, remote sync, version files, pending specs, stale notes, and orphaned worktrees
allowed-tools: Read Write Edit Glob Grep Bash
model: inherit
effort: medium
---

# Repository Housekeeping

Run a full repo health check and fix anything found. Work through all steps in order.

## Step 1 — Git state (local + remote)

```bash
git fetch origin
git status
git log --oneline -5
```

Report:
- Current branch
- Any uncommitted changes (modified, deleted, untracked)
- Sync state vs. remote (ahead/behind)

**Branch check — before Step 2, not just Step 8**: if the current branch is `main`/`master`,
create `docs/housekeeping-YYYY-MM-DD` now, before making any edit. Steps 3a (removing resolved
notes), 4 (session-log archival), and 5 (version bumps) all write files well before Step 8's
commit — per `.claude/rules/branch_before_edit.md`, the gate fires at the first `Edit`/`Write`
call, not at commit time. Do not defer the branch check to Step 8.

## Step 2 — Classify uncommitted changes

For each file in `git status`:

| Change type | Action |
|-------------|--------|
| Modified KB article / TM / rule — cosmetic formatting only | Stage and commit on a `docs/housekeeping-*` branch |
| Modified KB article — content change | Investigate: was this an accidental edit or an intended change? Ask if unclear. |
| Deleted file that was moved/archived in a prior PR | Stage the deletion and commit — the PR missed it |
| Untracked file under `.claude/worktrees/` | Inspect — orphaned worktrees are safe to remove with `git worktree prune` |
| Modified source code | Do NOT commit without understanding why it was changed |

Never use `git add -A` or `git add .` — add files explicitly.

## Step 3 — Pending spec audit

Open `docs/specs/pending/INDEX.md`. For each spec listed as "High Priority":

1. Check if the spec file still exists at `docs/specs/pending/<FILE>.md`
2. If file is missing from pending but NOT in archive → it was deleted without archiving; find it with `git log --all -- docs/specs/pending/<FILE>.md` and investigate
3. If a "Recently Completed" row was added but the pending file was never deleted → delete the pending file now and commit

## Step 3a — Stale notes audit

Open `docs/notes/PENDING_NOTES.md`. For each entry:

| Tag | Action |
|-----|--------|
| `[resolved]` | Safe to remove — the linked PR/work has already landed. Delete the entry. |
| Any other tag (`[deferred]`, `[discuss]`, `[research]`, `[idea]`, `[bug]`, `[reminder]`, `[pending]`, or untagged — see `.claude/skills/note/SKILL.md` for the full label vocabulary), dated more than **30 days** before today | Flag as stale in the report (step 9) — still open, no progress since capture. Do not delete; surface for the user to decide (act on it, re-scope it, or drop it). |
| Any other tag, within 30 days | Leave as-is — still fresh, no action needed. |

**If any `[resolved]` entries are removed**: stage `docs/notes/PENDING_NOTES.md` for commit in step 8.
**If any stale non-resolved entries are found**: list them in the report — do not resolve or delete them without explicit user instruction.

## Step 4 — Session log compaction

Count sessions in SESSION_LOG.md:

```bash
grep -c "^## Session [0-9]" SESSION_LOG.md
```

**Threshold**: Keep the **5 most recent** `## Session` blocks (ordered by date in the heading,
newest first). Archive the rest.

If the count is ≤ 5: note "Session log OK (N sessions)" and skip the rest of this step.

**Never archive**:
- The file header (everything before the first `## Session` heading)
- The "Session Template" section (everything from `## Session Template` onwards)
- Any session block that contains a `⏸ PAUSED:` line **unless** a `▶ RESUMED:` line for the
  same task name appears later in SESSION_LOG.md (in a subsequent block) — per the per-task,
  last-marker-wins rule in `.claude/rules/compaction_stop.md`. A pause with no later matching
  `RESUMED:` line must stay until explicitly resolved.

**Archive procedure** (only when count > 5):

1. Identify the sessions to archive: all `## Session` blocks except the 5 most recent.
2. Group them by calendar month (read `YYYY-MM` from each `## Session YYYY-MM-DD` heading).
3. For each month group (oldest month first):
   a. Target file: `docs/session-archive/YYYY/SESSION_YYYY_MM_MON.md`
      (e.g., June 2026 → `docs/session-archive/2026/SESSION_2026_06_JUN.md`)
   b. If the `docs/session-archive/YYYY/` directory does not exist, create it.
   c. If the archive file **does not exist**, create it with this header:
      ```
      # Session Archive — [Month] [Year]

      Archived from SESSION_LOG.md on [YYYY-MM-DD].
      Sessions covering [Month] [Year] work on this project.

      ______________________________________________________________________
      ```
   d. Append the session blocks to the file (oldest first within the month).
4. Update `docs/session-archive/INDEX.md`:
   - For a **new** archive file: add a row using this format:
     `| [SESSION_YYYY_MM_MON.md](YYYY/SESSION_YYYY_MM_MON.md) | [Month] [Year] | [N sessions] |`
   - For an **existing** file: update the session count/period description in its row.
5. Remove the archived session blocks from SESSION_LOG.md (preserve header + 5 most recent blocks + template section).

**Month → filename suffix**: Jan=`01_JAN` Feb=`02_FEB` Mar=`03_MAR` Apr=`04_APR` May=`05_MAY`
Jun=`06_JUN` Jul=`07_JUL` Aug=`08_AUG` Sep=`09_SEP` Oct=`10_OCT` Nov=`11_NOV` Dec=`12_DEC`

## Step 5 — Version file sync

Check whether `TEMPLATE_CHANGELOG.md` has any version entries that are NOT reflected in the four version files:

- `.claude/AI_INIT.md` — `CLAUDE_INIT_vX.Y.Z`
- `.claude/AI_UPDATE.md` — `CLAUDE_UPDATE_vX.Y.Z`
- `docs/instructions/AI_INIT.md` — `AI_INIT_vX.Y.Z`
- `docs/instructions/AI_UPDATE.md` — `AI_UPDATE_vX.Y.Z`

**How to check**: Read the top TEMPLATE_CHANGELOG entry version (e.g. `v2.38.0`). Then read each version file and find the most recent changelog row. The row description should reference that template version. If it doesn't, a bump is missing.

**If a bump is missing**: add a row to each of the 4 files and bump the `VERSION_TAG` and `LAST_UPDATED`. Row format:
```
| vX.Y.Z | YYYY-MM-DD | Reviewed and verified for template vA.B.C. |
```

## Step 6 — Worktree cleanup

```bash
git worktree list
git worktree prune
```

Remove any `.claude/worktrees/` entries left over from agent runs.

## Step 7 — Remote branches (stale PR branches)

```bash
# Regular merge commits only:
git branch -r --merged main | grep -v "HEAD\|main"

# Squash/rebase-merged branches (missed by the above — TM #90; requires jq):
gh pr list --state merged --json headRefName,number --limit 100 \
  | jq -r '.[] | "\(.number) \(.headRefName)"' \
  | while read number branch; do
      git ls-remote --exit-code --quiet origin "$branch" 2>/dev/null && \
        echo "  origin/$branch (PR #$number squash-merged — branch not deleted)"
    done
```

List merged remote branches from both checks. Do NOT delete them — report to the user. Branch cleanup on the remote requires explicit user instruction.

## Step 8 — Commit and push

If any changes were made:

1. Verify current branch is NOT `main`. If it is, create `docs/housekeeping-YYYY-MM-DD` first.
2. Stage only the files identified in the steps above.
3. Commit with:
   ```
   docs: housekeeping — [one-line summary of what was fixed]
   ```
4. Push and open a PR.

## Step 9 — Report

Summarize what was found and what was fixed:

```
## Housekeeping Report

**Git state**: [clean / N files fixed]
**Pending specs**: [all OK / issues found + fixed]
**Notes**: [OK / N resolved entries removed / N stale entries flagged — list them]
**Session log**: [OK (N sessions) / compacted — archived N sessions to SESSION_YYYY_MM_MON.md]
**Version files**: [in sync / bumped X.Y.Z → X.Y.Z+1]
**Worktrees**: [clean / pruned N]
**Remote branches**: [list of stale merged branches if any — user action needed]
```
