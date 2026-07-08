# Branch-Before-Edit Rule

## Rule

Before the first file change (`Edit` or `Write` tool call) in any response, verify the current branch is not a protected branch (typically `main` or `master`). If it is, create a feature branch first — no exceptions.

This is a hard gate at the edit boundary, not an initialization-time suggestion.

## How to apply

1. Before the **first** `Edit` or `Write` call in any response, run `git branch --show-current` and check the result.
2. If the result is `main`, `master`, or the repo's declared primary branch: create a branch first, then edit.
3. If already on a feature branch: proceed.

For branch naming, see `CLAUDE.md §Git Workflow` — that section is the authoritative list. Do not duplicate it here.

**Shell mutations also require a branch check.** Any Bash/shell command that writes or replaces files (`mv`, `cp`, `sed -i`, `echo >`, `touch`, `tee`) is subject to this gate. If a shell command would create or overwrite a file on a protected branch, verify and switch branches first.

**Post-merge cleanup is a trigger context too.** Merging a PR and switching back to `main` (`git checkout main && git pull`) is itself a legitimate, correct action — but it does NOT exempt the edits that follow. "We just merged, now update OVERVIEW.md / archive the spec / bump a related doc" is new work like any other; the gate must fire again at that first post-merge `Edit`/`Write` call, the same as it would for any other task starting mid-conversation. Do not treat "I'm on `main` because I legitimately just merged" as a reason to skip the check.

## Why this rule exists separately from CLAUDE.md

CLAUDE.md says "always create a branch before making changes." The `/initialize` skill says "suggest creating a branch if work is planned." Both fire at session start — when no work is planned yet.

When a task starts mid-conversation (user says "ok add it" after an investigative question), initialization context is gone and there is no re-check. The first `Edit` call is the only reliable gate.

See also: `docs/patterns/GIT_BRANCH_FIRST_WORKFLOW_FOR_AI_AGENTS.md` — established this check/create/proceed pattern in February 2026. The new contribution of this rule is the **edit-boundary anchor**: the check must fire at the `Edit`/`Write` call, not at session start.

## Source

TM #78 — June 2026: edits landed on main because branch creation was an init-time suggestion, not a pre-edit gate. Rule was violated the same session it was being documented.

2026-07-05: violated again — after merging PR #378, `git checkout main && git pull` ran (correctly), then two `Edit` calls updated `knowledge-mcp-server/OVERVIEW.md` directly on `main` as "post-merge cleanup," with no branch re-check in between. Added the explicit post-merge-cleanup trigger scenario above.

2026-07-06: violated a third time — after merging PRs #388/#368/#385 and syncing to `main`, the user asked "what is next?"; answering it required capturing a `review_findings_capture.md` finding (a stale CI-footer discovery from the prior turn) to `PENDING_NOTES.md`, and the `Edit` call went straight through with no branch check in between. Same pattern as the two prior incidents: a "wrap-up" action (housekeeping, note-capture, cleanup) sandwiched between a legitimate `main` sync and the next `Edit` skips the gate because it doesn't read as "starting new work." No rule-text change made this time — the existing post-merge-cleanup trigger already covers this scenario; the gap was pure non-application, not missing coverage. Recorded here per `violation_response.md` because a third identical recurrence is itself a signal worth tracking, even without a new fix to apply.

2026-07-06 (later same day): violated a **fourth** time, this time inside `/shutdown` itself. `/housekeeping` ran first and correctly ended on a clean `main` (nothing needed committing). `/shutdown` was invoked next; its Step 4 ("Capture new knowledge") wrote a new Teachable Moment article (3 files: full TM, concise TM, `docs/articles/INDEX.md` row) directly on `main` — the "main is clean" conclusion from the housekeeping pass and shutdown's own read-only Steps 1–2 carried straight into a write-heavy step with no re-check at that specific boundary. Unlike the third occurrence, this time a rule-text change *was* made, because relying on the general rule alone had now failed four times in the same category: added an explicit inline branch-check line directly into `.claude/skills/shutdown/SKILL.md` Step 4 and its Copilot mirror `.github/prompts/session-shutdown.prompt.md` Step 3 (the closest structural analog — it also writes files, to `initialize/SESSION_MEMORY.md`), naming the exact moment to check rather than trusting the general rule to be recalled at a step boundary that doesn't read as "starting new work."

2026-07-07: violated a **fifth** time, inside `/housekeeping` itself this time — the same skill whose own Step 8 ("Verify current branch is NOT main") had been read as sufficient coverage. Housekeeping's Step 3a (remove a `[resolved]` PENDING_NOTES.md entry) issued an `Edit` call while still on `main` — a git-state hook banner had warned "on PROTECTED branch 'main'" one turn earlier, and the edit went through anyway. Root cause: the skill's only branch check lived at Step 8 (commit time), several steps after Step 2/3a/4/5 already write files — the skill's own step ordering didn't match the rule's edit-boundary anchor. Fixed by adding an explicit branch-check line right after Step 1 in `.claude/skills/housekeeping/SKILL.md` and its Copilot mirror `.github/prompts/housekeeping.prompt.md`, naming Steps 3a/4/5 as the write points the check must precede — same shape of fix as the fourth occurrence, but in a skill that itself already had *a* branch check, just in the wrong place (commit-time, not edit-time). Lesson: "the skill mentions a branch check somewhere" is not equivalent to "the check fires at the edit boundary" — each skill needs auditing for *where* its check sits, not just whether one exists.
