# Changelog and Version Update Rule

## Rule

Every PR or commit that adds, changes, or removes any template file must include a
`TEMPLATE_CHANGELOG.md` entry and a bump of all four version files — in the **same commit**,
not as a follow-up.

## What triggers this

Any change to:
- `.claude/` files (rules, skills, agents)
- `.github/` files (agents, instructions, workflows, copilot-instructions.md)
- `docs/articles/` — new KB articles or TMs
- `docs/teachable-moments/` — concise pair files
- `CLAUDE.md`, `SESSION_LOG.md`, or any root-level template file

Code changes in `knowledge-mcp-server/` also trigger this if they affect template behavior.

## What to update

### 1. TEMPLATE_CHANGELOG.md — new top entry

```markdown
## [X.Y.Z] - YYYY-MM-DD

### Added / Changed / Removed
- **item** — one-line description
```

Version is semantic: patch (X.Y.Z+1) for single fixes or additions; minor (X.Y+1.0) for
feature additions that extend the template's capabilities.

### 2. Four version files — all four, every time

| File | Tag format |
|------|-----------|
| `.claude/AI_INIT.md` | `CLAUDE_INIT_vX.Y.Z` |
| `.claude/AI_UPDATE.md` | `CLAUDE_UPDATE_vX.Y.Z` |
| `docs/instructions/AI_INIT.md` | `AI_INIT_vX.Y.Z` |
| `docs/instructions/AI_UPDATE.md` | `AI_UPDATE_vX.Y.Z` |

In each file: bump `VERSION_TAG`, update `LAST_UPDATED`, add row to the changelog table:
```
| vX.Y.Z | YYYY-MM-DD | Reviewed and verified for template vA.B.C. |
```

### 3. `.github/copilot-instructions.md` footer — 5th tracked file

This file has its own `**Template Version**: X.Y.Z` / `**Last Updated**: YYYY-MM-DD` footer,
checked by `.github/scripts/check-instructions-date.py --pr-check` on every PR that touches
`TEMPLATE_CHANGELOG.md` or `copilot-instructions.md` itself. Update both lines to match the new
`TEMPLATE_CHANGELOG.md` version and today's date in the same commit:
```
**Last Updated**: YYYY-MM-DD
**Template Version**: X.Y.Z
```
This footer drifted silently for months (stuck at `2.24.0` while the changelog moved past
`2.49`) because it wasn't one of the four files above and the CI check that catches it isn't a
required/blocking check — see this rule's Source section for the incident.

## When to do this

Before creating a PR — not at shutdown, not as a separate PR. The TEMPLATE_CHANGELOG entry
and version bumps belong in the same PR as the work they describe.

## The shutdown skill already asks

The `/shutdown` skill cross-checks this at session end. This rule fires earlier — at PR creation
time — so the changelog is never split across commits.

## Source

Established 2026-06-27. User instruction: "do not forget in the end to update changelog and
version. This should be a rule and or skill."
Copilot equivalent: `.github/instructions/changelog-version-update.instructions.md`

2026-07-06: `.github/copilot-instructions.md`'s own `**Template Version**` footer was found
stuck at `2.24.0` while `TEMPLATE_CHANGELOG.md` had moved to `2.49.39` — it isn't one of the
four tracked version files, so nothing bumped it as the template evolved.
`check-instructions-date.py --pr-check` (CI) had been silently failing on every
changelog-touching PR as a result (confirmed on PR #389 and PR #385, both merged anyway since
the check isn't required/blocking). Fixed the footer and added it as a 5th tracked file above.
