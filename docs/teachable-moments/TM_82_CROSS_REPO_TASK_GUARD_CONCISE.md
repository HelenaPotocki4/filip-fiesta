# TM #82: Cross-Repo Task Guard — Absolute Paths Don't Uniquely Identify the Target Repo (June 2026)

**Doc Type**: Teachable Moment
**Tags**: cross-repo, git, session, task-scope, path-ambiguity, repo-target, confirmation
**Date Added**: 2026-06-25

## What Happened

Task prompt: "read this from beginning to the end and update `C:\...\New-Project-Template\.claude\AI_UPDATE.md`." The correct interpretation was that `AI_UPDATE.md` is a guide — read its procedure and apply it to the current repo (BE-terna-Retail). The agent instead treated New-Project-Template as the target: it explored, created a branch, and committed there — the wrong repo — with no confirmation asked.

## Root Cause

Absolute cross-repo paths appear in two lexically identical patterns — "read X and apply to current repo" (guide) versus "update X" (target) — with no syntactic difference between them; only the user knows which is intended. No existing rule fired at that moment: `discussion_first.md` guards design-discussion skipping, not scope ambiguity; `plan_quality_gate.md` doesn't catch a plan that is internally coherent but for the wrong repo.

## Fix

New rule `.claude/rules/cross_repo_guard.md` (mirrored to `.github/instructions/cross-repo-guard.instructions.md`): when a task's absolute path directory prefix differs from the session's `git rev-parse --show-toplevel`, STOP before any planning or tool calls and ask which repo is the target — "yes"/"proceed" do not count as an answer. Additionally, any `git add`/`commit`/`checkout -b`/`push` run outside the session's CWD requires a second explicit confirmation, since the session root is always the presumed git target.

## Links

- Full article: `docs/articles/teachable-moments/TM_82_CROSS_REPO_TASK_GUARD.md`
