---
mode: agent
description: Audit and clean up the repository — local working tree, remote sync, version files, pending specs, stale notes, and orphaned worktrees
---

You are running the housekeeping routine for this project.

If the user message contains the codeword `Housekeeping`, execute this routine in order.

## Step 1 — Git state (local + remote)

Run:
```
git fetch origin
git status
git log --oneline -5
```

Report the current branch, uncommitted changes, and sync state vs. remote.

**Branch check — before Step 2, not just the final commit step**: if the current branch is
`main`/`master`, create a `docs/housekeeping-YYYY-MM-DD` branch now, before making any edit.
Removing resolved notes, archiving session-log entries, and bumping version files all write
files well before the commit step — the branch check must happen at the first edit, not be
deferred to commit time.

## Step 2 — Classify uncommitted changes

For each file in `git status`:

- **Modified KB article / TM / rule — cosmetic formatting only** → stage and commit on a `docs/housekeeping-*` branch
- **Deleted file moved/archived in a prior PR** → stage the deletion, commit — the PR missed it
- **Untracked files under `.claude/worktrees/`** → orphaned worktree entries; safe to prune with `git worktree prune`
- **Modified source code** → do NOT commit without understanding why it was changed

Never use `git add -A` or `git add .` — add files explicitly.

## Step 3 — Pending spec audit

Open `docs/specs/pending/INDEX.md`. For each spec listed as "High Priority":
- Check if the spec file still exists at `docs/specs/pending/<FILE>.md`
- If the file is missing from pending but a "Recently Completed" row exists and the pending file was never deleted → delete the pending file and commit

## Step 3a — Stale notes audit

Open `docs/notes/PENDING_NOTES.md`. For each entry:

- **Tagged `[resolved]`** → safe to remove — the linked PR/work has already landed. Delete the entry.
- **Any other tag** (`discuss`/`research`/`idea`/`bug`/`reminder`/`pending` — see `.github/skills/note/SKILL.md` for the full label vocabulary — or untagged), **dated more than 30 days before today** → flag as stale in the report (step 9); still open, no progress since capture. Do not delete — surface for the user to decide.
- **Any other tag, within 30 days** → leave as-is, still fresh.

If any `[resolved]` entries are removed, stage `docs/notes/PENDING_NOTES.md` for commit in step 8. If any stale non-resolved entries are found, list them in the report — do not resolve or delete them without explicit user instruction.

## Step 4 — Session log compaction

Count sessions in SESSION_LOG.md:

```
grep -c "^## Session [0-9]" SESSION_LOG.md
```

**Threshold**: Keep the **5 most recent** `## Session` blocks (newest = topmost in the file). Archive the rest.

If the count is ≤ 5: note "Session log OK (N sessions)" and skip this step.

**Never archive**:
- The file header (everything before the first `## Session` heading)
- The "Session Template" section (everything from `## Session Template` onwards)
- Any session block containing a `⏸ PAUSED:` line **unless** a `▶ RESUMED:` line for the same
  task name appears later in SESSION_LOG.md — per the per-task, last-marker-wins rule in
  `.github/instructions/paused-task-state.instructions.md`. A pause with no later matching
  `RESUMED:` line must stay until explicitly resolved.

**Archive procedure** (only when count > 5):

1. Sessions to archive: all `## Session` blocks except the 5 most recent.
2. Group by calendar month (read `YYYY-MM` from each heading).
3. For each month group (oldest first):
   - Target: `docs/session-archive/YYYY/SESSION_YYYY_MM_MON.md`
   - If the `YYYY/` directory doesn't exist, create it.
   - If the file doesn't exist, create it with header:
     ```
     # Session Archive — [Month] [Year]

     Archived from SESSION_LOG.md on [YYYY-MM-DD].
     Sessions covering [Month] [Year] work on this project.

     ______________________________________________________________________
     ```
   - Append the session blocks (oldest first within the month).
4. Update `docs/session-archive/INDEX.md` — add or update the row for the archive file:
   `| [SESSION_YYYY_MM_MON.md](YYYY/SESSION_YYYY_MM_MON.md) | [Month] [Year] | [N sessions] |`
5. Remove the archived blocks from SESSION_LOG.md (preserve header + 5 most recent + template section).

Month suffix: Jan=`01_JAN` Feb=`02_FEB` Mar=`03_MAR` Apr=`04_APR` May=`05_MAY` Jun=`06_JUN`
Jul=`07_JUL` Aug=`08_AUG` Sep=`09_SEP` Oct=`10_OCT` Nov=`11_NOV` Dec=`12_DEC`

## Step 5 — Version file sync

Check whether `TEMPLATE_CHANGELOG.md` has any version entries not reflected in the four version files:

- `.claude/AI_INIT.md` — `CLAUDE_INIT_vX.Y.Z`
- `.claude/AI_UPDATE.md` — `CLAUDE_UPDATE_vX.Y.Z`
- `docs/instructions/AI_INIT.md` — `AI_INIT_vX.Y.Z`
- `docs/instructions/AI_UPDATE.md` — `AI_UPDATE_vX.Y.Z`

Read the top TEMPLATE_CHANGELOG entry version. Check the most recent changelog row in each version file — it should reference that template version. If it doesn't, bump the `VERSION_TAG`, `LAST_UPDATED`, and add a row:

```
| vX.Y.Z | YYYY-MM-DD | Reviewed and verified for template vA.B.C. |
```

## Step 6 — Worktree cleanup

```
git worktree list
git worktree prune
```

## Step 7 — Remote branches (stale)

```
git branch -r --merged main | grep -v "HEAD\|main"
```

The above only catches regular merge commits. Squash/rebase-merged branches are missed.
Also check using the GitHub CLI:

```
gh pr list --state merged --json headRefName,number --limit 100 --template \
  '{{range .}}{{.number}} {{.headRefName}}{{"\n"}}{{end}}' \
  | while read number branch; do
      git ls-remote --exit-code --quiet origin "$branch" 2>/dev/null && \
        echo "  origin/$branch (PR #$number squash-merged — branch not deleted)"
    done
```

List all stale merged branches from both checks. Report to the user — do NOT delete them without explicit instruction.

## Step 8 — Commit and push

If changes were made, create a `docs/housekeeping-YYYY-MM-DD` branch (never commit directly to main), stage only the identified files, commit with `docs: housekeeping — [summary]`, push, and open a PR.

## Step 9 — Report

```
## Housekeeping Report

**Git state**: [clean / N files fixed]
**Pending specs**: [all OK / issues found + fixed]
**Notes**: [OK / N resolved entries removed / N stale entries flagged — list them]
**Session log**: [OK (N sessions) / compacted — archived N sessions to SESSION_YYYY_MM_MON.md]
**Version files**: [in sync / bumped to vX.Y.Z]
**Worktrees**: [clean / pruned N]
**Remote branches**: [list of stale merged branches if any]
```
