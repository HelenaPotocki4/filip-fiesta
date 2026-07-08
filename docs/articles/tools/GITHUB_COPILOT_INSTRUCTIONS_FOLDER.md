# Using `.github/instructions/` for Copilot Behavioral Rules

**Doc Type**: Guide
**Tags**: GitHub Copilot, instructions, applyTo, behavioral rules, coding standards, workflow gates, custom instructions
**Date Added**: 2026-06-24

______________________________________________________________________

## Overview

The `.github/instructions/` folder is GitHub Copilot's **per-file instruction system** — a
complement to `.github/copilot-instructions.md` that lets you scope behavioral rules,
coding standards, and workflow gates to specific files or file patterns.

Each file in this folder follows the naming convention `<kebab-case-slug>.instructions.md`
and must have an `applyTo:` frontmatter field that tells Copilot when to load it.

This repository uses `.github/instructions/` as the **canonical source for behavioral rules**
for GitHub Copilot. The Claude Code equivalent lives in `.claude/rules/`.

______________________________________________________________________

## The Two-System Architecture

GitHub Copilot has two instruction systems that work together:

| System       | File                                     | Scope                     | Best for                                                   |
| ------------ | ---------------------------------------- | ------------------------- | ---------------------------------------------------------- |
| **System 1** | `.github/copilot-instructions.md`        | Every interaction         | Project context, agent list, navigation, session lifecycle |
| **System 2** | `.github/instructions/*.instructions.md` | Files matching `applyTo:` | Behavioral rules, coding standards, workflow gates         |

**When to use System 1**: Project configuration, technology stack, quick navigation links,
agent coordination, session codewords. Content that applies once as background context.

**When to use System 2**: Rules that must fire on every matching response — branch gates,
testing standards, security checks, documentation placement rules. Content that must be
actively enforced, not just consulted.

The two systems are additive. Both load for any matching file, combining their guidance.

______________________________________________________________________

## `applyTo:` Frontmatter

The `applyTo:` field controls which files trigger loading of this instruction file.

### Always-on rules

```yaml
---
applyTo: "**"
---
```

`"**"` matches every file. Use this for behavioral rules that apply universally:
branch-before-edit, no-apology, plan-quality-gate, pr-merge-approval.

### Scoped rules

```yaml
---
applyTo: "**/*.md"
---
```

Matches only Markdown files. Use for documentation placement rules.

```yaml
---
applyTo: "docs/specs/**"
---
```

Matches only files under `docs/specs/`. Use for spec creation rules.

### Single-glob rule

**IMPORTANT**: `applyTo:` accepts a **single glob string only**. Do NOT use
comma-separated patterns:

```yaml
# WRONG — this will not work:
applyTo: "docs/**,**/*.md"

# CORRECT — use separate files if you need multiple patterns:
applyTo: "docs/**"
```

If you need the same rule to apply to multiple distinct path patterns, create
a separate instruction file for each pattern, or use `"**"` if the rule applies broadly enough.

______________________________________________________________________

## Naming Convention

Files must be named: `<kebab-case-slug>.instructions.md`

Examples:

- `branch-before-edit.instructions.md`
- `security.instructions.md`
- `testing-standards.instructions.md`
- `documentation.instructions.md`

The kebab-case slug should describe the rule or standard being enforced.
Keep it concise — it appears in file listings and `ls` output.

______________________________________________________________________

## What Belongs Where

| Content type                              | Location                                                  |
| ----------------------------------------- | --------------------------------------------------------- |
| Project name, tech stack, architecture    | `.github/copilot-instructions.md`                         |
| Agent list and delegation guidance        | `.github/copilot-instructions.md`                         |
| Session lifecycle codewords               | `.github/copilot-instructions.md`                         |
| Branch-before-edit gate                   | `.github/instructions/branch-before-edit.instructions.md` |
| Security pre-commit checks                | `.github/instructions/security.instructions.md`           |
| Testing standards (AAA, naming, coverage) | `.github/instructions/testing-standards.instructions.md`  |
| Documentation file placement rules        | `.github/instructions/documentation.instructions.md`      |
| Spec creation rules and lifecycle         | `.github/instructions/specification.instructions.md`      |
| Plan quality gate (80/20 rule)            | `.github/instructions/plan-quality-gate.instructions.md`  |
| PR merge approval gate                    | `.github/instructions/pr-merge-approval.instructions.md`  |
| Stop-and-wait hand-off pattern            | `.github/instructions/agent-handoff.instructions.md`      |
| Tool retry circuit-breaker                | `.github/instructions/tool-retry.instructions.md`         |
| No-apology / root-cause response rule     | `.github/instructions/no-apology.instructions.md`         |
| Violation response protocol               | `.github/instructions/violation-response.instructions.md` |
| Discussion-first rule                     | `.github/instructions/discussion-first.instructions.md`   |

______________________________________________________________________

## The "2-Page Myth"

There is no page limit for `.github/instructions/` files. All matching files are loaded
and their content is additive — they do not compete or override each other.

This means you can have 12, 20, or more instruction files without any one "pushing out"
another. The rule is: every file whose `applyTo:` pattern matches the current file context
is loaded.

Do not combine unrelated rules into one big file to "stay under a limit". Separate files
are easier to maintain, update, and selectively disable.

______________________________________________________________________

## Examples

### branch-before-edit.instructions.md

```yaml
---
applyTo: "**"
---

# Branch-Before-Edit Rule

Before the first file edit in any response, verify the current branch is not
`main` or `master`. If it is, create a feature branch first — no exceptions.
```

### security.instructions.md

```yaml
---
applyTo: "**"
---

# Security & Code Quality Rules

## Mandatory Pre-Commit Checks
- Imports/References: Run compiler/build and clear missing-symbol issues
- RBAC: Sensitive methods start with permission checks
- Never commit secrets or credentials to source code
```

### tests.instructions.md (pre-existing, project-specific)

```yaml
---
applyTo: "**/*.test.*"
---

# Test File Instructions

These instructions apply when creating or modifying test files.
```

______________________________________________________________________

## Verification

To verify all instruction files have a valid `applyTo:` field, run in Git Bash:

```bash
# Count all .instructions.md files
ls .github/instructions/*.instructions.md | wc -l

# Check that each file has an applyTo: line
grep -l "applyTo:" .github/instructions/*.instructions.md | wc -l
```

Both counts should match. Any file without `applyTo:` will not be loaded by Copilot.

______________________________________________________________________

## Related Articles

- `docs/articles/tools/COPILOT_CUSTOMIZATION_CHEAT_SHEET.md` — full Copilot customization quick reference (custom instructions, prompt files, agents, skills, MCP)
- `docs/articles/tools/COPILOT_CHAT_CHEAT_SHEET.md` — Copilot Chat slash commands and chat variables
- `.github/instructions/` — all behavioral rule files for this repository
- `.claude/rules/` — Claude Code canonical source for the same behavioral rules
