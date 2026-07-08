# TM #82 — Cross-Repo Task Guard — absolute paths in a task don't uniquely identify the target repo

**Doc Type**: Teachable Moment
**Tags**: cross-repo, git, session, task-scope, path-ambiguity, repo-target, confirmation
**Date Added**: 2026-06-25

______________________________________________________________________

## What Happened

Task prompt: "read this from beginning to the end and update `C:\...\New-Project-Template\.claude\AI_UPDATE.md`"

Two valid interpretations:

- **Correct**: `AI_UPDATE.md` is the *guide* — read its procedure and apply it to the *current* repo (BE-terna-Retail).
- **Wrong**: `New-Project-Template` is the *target* — run the update against that repo.

The agent chose the wrong one. It began exploring, created a branch, and committed — all in `New-Project-Template`, the repo the user did NOT intend to modify. No confirmation was asked.

## Root Cause

Absolute paths in task prompts appear in two patterns that are **lexically identical**:

| Pattern    | Example                                                           | Actual target |
| ---------- | ----------------------------------------------------------------- | ------------- |
| **Guide**  | "read `C:\...\Other-Repo\AI_UPDATE.md` and apply to current repo" | Current repo  |
| **Target** | "update `C:\...\Other-Repo\AI_UPDATE.md`"                         | Other repo    |

Both contain the same cross-repo absolute path. There is no syntactic difference. Only the user knows which is intended. The rule `discussion_first.md` did not intercept this because that rule guards against skipping design discussion, not against scope ambiguity. The rule `plan_quality_gate.md` did not intercept it because a plan for the wrong repo can still be internally coherent.

The gap: **no rule fired at the moment a cross-repo path appeared in the task**.

## Fix

New rule: `.claude/rules/cross_repo_guard.md` (Claude Code) + `.github/instructions/cross-repo-guard.instructions.md` (GitHub Copilot).

### The gate

When the task prompt contains an absolute path whose directory prefix differs from the session's `git rev-parse --show-toplevel`:

1. STOP — before any planning, exploration, or tool calls
1. Ask the confirmation question (exact wording in the rule file)
1. Wait for the user to name the target repo explicitly
1. "Yes" / "proceed" / "go ahead" do NOT count — they are ambiguous

### The two-confirmation requirement for git operations

Even after the user answers which repo is the target, any `git add`, `git commit`, `git checkout -b`, or `git push` run outside the session's CWD requires a second explicit confirmation before execution. The session root is the presumed git target. Deviating from it is never assumed — it is always confirmed.

## Why Existing Rules Did Not Catch This

| Rule                    | Why it didn't fire                                                                                 |
| ----------------------- | -------------------------------------------------------------------------------------------------- |
| `discussion_first.md`   | Guards against skipping design discussion, not against repo-target ambiguity                       |
| `plan_quality_gate.md`  | A plan for the wrong repo can grade B or higher                                                    |
| `branch_before_edit.md` | Fires at edit boundary — but the edit was in the wrong repo and appeared valid within that context |
| `violation_response.md` | Fires after a violation is detected, not before                                                    |

The cross-repo path is the unique signal. No other rule checks for it at task start.

## Scope

Fires for: absolute paths where the directory prefix does not match the session git root.

Does NOT fire for:

- Relative paths (assumed to be in the current repo)
- Paths that start with the session's git root
- Explicit `--path` flags passed to lookup-only tools

## Related

- `.claude/rules/cross_repo_guard.md` — the implemented rule
- `.github/instructions/cross-repo-guard.instructions.md` — Copilot-facing mirror
- `discussion_first.md` — related but distinct (covers design discussion, not repo targeting)
- `plan_quality_gate.md` — related but fires after a plan exists; cross-repo guard fires before planning

## Source

Observed: 2026-06-25 — agent committed to `New-Project-Template` when the task intended
`AI_UPDATE.md` as a guide for the current repo (BE-terna-Retail).
