---
applyTo: "**"
---

# Branch-Before-Edit Rule

## Rule

Before the first file change (any edit or write operation) in any response, verify the current branch is not a protected branch (typically `main` or `master`). If it is, create a feature branch first — no exceptions.

This is a hard gate at the edit boundary, not an initialization-time suggestion.

## How to apply

1. Before the **first** file edit or write in any response, run `git branch --show-current` and check the result.
2. If the result is `main`, `master`, or the repo's declared primary branch: create a branch first, then edit.
3. If already on a feature branch: proceed.

For branch naming, see the git workflow section in the project's main instructions — that section is the authoritative list. Do not duplicate it here.

**Shell mutations also require a branch check.** Any Bash/shell command that writes or replaces files (`mv`, `cp`, `sed -i`, `echo >`, `touch`, `tee`) is subject to this gate. If a shell command would create or overwrite a file on a protected branch, verify and switch branches first.

**Post-merge cleanup is a trigger context too.** Merging a PR and switching back to `main` (`git checkout main && git pull`) is itself a legitimate, correct action — but it does NOT exempt the edits that follow. "We just merged, now update a related doc" is new work like any other; the gate must fire again at that first post-merge edit, the same as it would for any other task starting mid-conversation. Do not treat "I'm on `main` because I legitimately just merged" as a reason to skip the check.

## Why this rule exists separately from the main instructions

The main instructions say "always create a branch before making changes." The initialize workflow says "suggest creating a branch if work is planned." Both fire at session start — when no work is planned yet.

When a task starts mid-conversation (user says "ok add it" after an investigative question), initialization context is gone and there is no re-check. The first edit call is the only reliable gate.

See also: `docs/patterns/GIT_BRANCH_FIRST_WORKFLOW_FOR_AI_AGENTS.md` — established this check/create/proceed pattern in February 2026. The new contribution of this rule is the **edit-boundary anchor**: the check must fire at the edit call, not at session start.

## Source

TM #78 — June 2026: edits landed on main because branch creation was an init-time suggestion, not a pre-edit gate. Rule was violated the same session it was being documented.

2026-07-05: violated again — after merging a PR, `git checkout main && git pull` ran (correctly), then a doc file was edited directly on `main` as "post-merge cleanup," with no branch re-check in between. Added the explicit post-merge-cleanup trigger scenario above.

2026-07-06: violated a third time — after merging several PRs and syncing to `main`, answering a follow-up question required capturing a finding to a pending-notes file, and the edit went straight through with no branch check in between. Same pattern: a "wrap-up" action sandwiched between a legitimate `main` sync and the next edit skips the gate because it doesn't read as "starting new work." No rule-text change made at that time — the existing post-merge-cleanup trigger already covered the scenario; the gap was pure non-application.

2026-07-06 (later same day): violated a fourth time, inside the session-shutdown routine itself. A housekeeping pass ran first and correctly ended on a clean `main`. The shutdown routine's knowledge-capture step then wrote new KB article files directly on `main` — the "main is clean" conclusion from the prior read-only steps carried straight into a write-heavy step with no re-check at that boundary. This time a rule-text change was made, since relying on the general rule alone had failed four times in the same category: an explicit inline branch-check line was added directly into `session-shutdown.prompt.md`'s knowledge-capture step (and the parallel Claude Code skill), naming the exact moment to check rather than trusting the general rule to be recalled at a step boundary that doesn't read as "starting new work."

2026-07-07: violated a fifth time, inside the housekeeping routine itself — the same routine whose own commit-time step ("verify current branch is not main") had been read as sufficient coverage. An earlier step (removing a resolved pending-notes entry) edited a file while still on `main`, several steps before the commit-time check would have fired. Root cause: the routine's only branch check lived at the commit step, but multiple earlier steps (removing notes, archiving session-log entries, bumping version files) already write files before that point — the routine's step ordering didn't match the edit-boundary rule. Fixed by adding an explicit branch-check line right after the git-state step, naming the exact earlier steps it must precede. Lesson: a routine having *a* branch check somewhere is not the same as the check firing at the actual edit boundary — each routine needs auditing for where its check sits, not just whether one exists.
