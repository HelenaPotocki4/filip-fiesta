# Cross-Repo Task Guard

## Rule

When a task contains a file path that points outside the current session's git root, **STOP immediately** — before planning, before exploration, before any tool calls — and ask which repository the work should land in.

The confirmation question:

> "This task references a path in `[other-repo-name]`. Before I start:
> - Should changes land **in `[other-repo]`**?
> - Or should I **read that path as a guide** and apply the work to the current repo (`[current-repo]`)?
>
> I will wait for an explicit answer before proceeding."

Do not proceed until the user names the target repo explicitly. "Yes" or "proceed" does not count — it is ambiguous.

## Why this cannot be inferred

Paths to files in other repositories appear in two lexically identical patterns:

| Pattern | Example | Target |
|---------|---------|--------|
| **Target** | "update `C:\...\New-Project-Template\.claude\AI_UPDATE.md`" | New-Project-Template |
| **Guide** | "read `C:\...\New-Project-Template\.claude\AI_UPDATE.md` and apply to this repo" | Current repo |

Both patterns contain the same cross-repo path. Only the user knows which is intended. Do not guess.

## What this rule covers

Fires when the task prompt contains an **absolute path whose directory prefix differs from the session's git root** (`git rev-parse --show-toplevel`). This includes paths that start with a different repo name even on the same drive.

Does NOT fire for:
- Relative paths (assumed to be in the current repo)
- Paths that start with the session's git root
- Explicit `--path` flags passed to tools (those are lookup-only, not ambiguous about target)

## Git operations outside CWD are always blocked without confirmation

Even after the user answers the confirmation question, any `git add`, `git commit`, `git checkout -b`, or `git push` run outside the session's git root requires a second explicit confirmation:

> "I'm about to commit to `[other-repo]` on branch `[branch]`. Confirm?"

This is non-negotiable regardless of what the task says. The session's CWD is the presumed target for all git operations. Deviating from it requires two confirmations: intent (which repo) and action (which git command).

## Failure that introduced this rule (June 2026)

Task: "read this from beginning to the end and update `C:\...\New-Project-Template\.claude\AI_UPDATE.md`"

- **Correct interpretation**: AI_UPDATE.md is the guide; apply its procedure to BE-terna-Retail (current repo).
- **Wrong interpretation**: New-Project-Template is the target; run the update procedure against it.

Result: exploration, branch creation, and commits in New-Project-Template — the wrong repo. No confirmation was asked.

The `discussion_first.md` rule did not intercept this because the ambiguity was about *which repo is the target*, not about feature design.

## Source

Established: 2026-06-25. See TM #82 for full incident details.
Related: `discussion_first.md`, `plan_quality_gate.md`
