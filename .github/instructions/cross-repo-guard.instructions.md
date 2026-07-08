---
applyTo: "**"
---

# Cross-Repo Task Guard (MANDATORY)

When a task contains an absolute file path pointing **outside the current repo's root**, STOP before doing anything and ask:

> "This path is in `[other-repo]`. Should changes land there, or should I treat it as a guide and work in the current repo? I'll wait for an explicit answer."

Do not plan, explore, or call tools until the user names the target repo explicitly. "Yes" or "proceed" is ambiguous — it does not count.

## Two patterns look identical

| Pattern | Looks like | Actual target |
|---------|-----------|---------------|
| **Guide** | "read `C:\...\Other-Repo\file.md` and update this repo" | Current repo |
| **Target** | "update `C:\...\Other-Repo\file.md`" | Other repo |

Only the user knows which is intended.

Does NOT fire for: relative paths, paths starting with the session git root, or `--path` flags passed to lookup-only tools.

## Git operations outside CWD require a second confirmation

Even after target is confirmed, `git add / commit / checkout -b / push` outside the session root requires explicit confirmation before execution. Never commit to another repo silently.

See `.claude/rules/cross_repo_guard.md` for full rule details and failure analysis.
