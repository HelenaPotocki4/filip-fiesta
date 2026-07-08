# Combined Branch Workflow Rule

## Rule

When creating a combined branch by merging two or more source branches, **verify it is
current with main before declaring the branch ready** — even if it was created from
main at creation time.

Main can advance during a session (another PR merged). The creation-time check is not
sufficient.

## Mandatory check after all merges are complete

```bash
git fetch origin
git log --oneline HEAD..origin/main   # commits on main not on branch
```

If any commits appear: pull main before continuing.

```bash
git merge origin/main --no-edit
```

## Full corrected workflow

```
1. git checkout main && git pull origin main
2. git checkout -b <combined-branch-name>
3. git merge origin/branch-A --no-edit
4. git merge origin/branch-B --no-edit
5. [resolve conflicts if any, commit]
6. git fetch origin
7. git log --oneline HEAD..origin/main   ← verify zero gap
8. git merge origin/main --no-edit       ← pull if gap > 0
9. git push origin <combined-branch-name>
```

## When this matters most

- Long sessions where multiple PRs may land on main between branch creation and completion
- Source branches that predated recent main merges
- Any case where the user says "first pull from main" — that is the gap this check was
  designed to prevent proactively

## Source

TM #93 — 2026-06-28. Combined branch `docs/register-binding-combined` was created
current with main but became stale when PR #537 merged during the session.
Copilot equivalent: `.github/instructions/combined-branch-workflow.instructions.md`
