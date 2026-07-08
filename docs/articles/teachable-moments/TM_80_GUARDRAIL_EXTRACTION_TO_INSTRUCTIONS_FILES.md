# TM #80 — Guardrail Extraction Pattern — extract inline copilot-instructions.md rules to .github/instructions/ files

**Doc Type**: Teachable Moment
**Tags**: GitHub Copilot, instructions files, guardrails, copilot-instructions.md, rule extraction
**Date Added**: 2026-06-24

______________________________________________________________________

## What Happened

On 2026-06-24, PR #303 removed the Reliability Guardrails Snapshot from `copilot-instructions.md` and replaced it with a pointer to `.github/instructions/`. This correctly removed the snapshot, but 7 inline guardrails (#16–22) were not all migrated to `.github/instructions/` files. Two of the seven (#16 — hallucination guard, #22 — no-apology) already had equivalents in PR #303's output (`verification-first.instructions.md` and `no-apology.instructions.md`), but the remaining 5 (#17–#21) had no always-loaded equivalents, leaving them without enforcement.

`copilot-instructions.md` grew to 1,564 lines. Guardrails #16–22 in the "Key Reminders" section contained full inline rule text — multi-sentence paragraphs covering verification, documentation scanning, sequential thinking, MCP policy, STOP protocol, and no-apology behavior.

Two problems with keeping rules inline in a 1,564-line file:

1. **Truncation risk**: When the file is only partially in context, inline rules at line 1,526 may not be loaded at all.
1. **Testability**: There is no way to verify a specific rule loaded — rules are anonymous fragments inside a long file.

Guardrail #23 (pre-task assessment) was created as part of this PR's implementation (PR #304). It follows the correct pattern: full rule text in `.github/instructions/pre-task-assessment.instructions.md`, the copilot-instructions.md entry a one-sentence summary with a pointer.

The fix was to create `.github/instructions/` files for the 5 unmigrated guardrails (#17–#21). Guardrail #16 was already covered by `verification-first.instructions.md` and #22 by `no-apology.instructions.md` from PR #303.

## Root Cause

The pattern for new guardrails was correct (use `.github/instructions/`), but the old inline guardrails were never backfilled when the extraction pattern was established. Rules written before the pattern existed were never migrated.

## Fix — The Pattern

### Rule extraction

Each guardrail becomes its own `.github/instructions/` file:

```text
.github/instructions/<slug>.instructions.md
```

File format:

```markdown
---
applyTo: "**"
---

# Rule Title (MANDATORY or similar)

<full rule text — 20–50 lines, actionable>
```

`applyTo: "**"` makes the file global — GitHub Copilot loads it on every file, regardless of what else is in context. This is the exact equivalent of `.claude/rules/` files in Claude Code.

### Pointer line in copilot-instructions.md

The inline text becomes a one-sentence summary + "See `<path>`" pointer:

```markdown
16. **Hallucination guardrail** — Never report success from assumptions or agent output alone; verify with `git status`, file existence, explicit error counts, and cited output. See `.github/instructions/verification-first.instructions.md`.
```

**Do NOT use bare pointers** (just "See `<path>`" with no summary). When copilot-instructions.md is only partially in context, a bare pointer gives Copilot nothing to act on. A one-sentence summary preserves the signal even if the pointer file is not loaded.

### Merging atomic rules

If two guardrails address the same failure mode (e.g., STOP protocol + no-apology — both govern what to do when execution is interrupted), merge them into one file rather than creating two. Separate files risk drift; the existing project docs already treat them as a unit.

When two numbered entries merge into one:

- The surviving entry carries the summary+pointer.
- The eliminated entry becomes an HTML comment tombstone:

```html
<!-- 22: already covered by no-apology.instructions.md (PR #303) -->
```

Not a visible list item — HTML comments don't render in Markdown and don't create a numbered entry with no content.

**Note on this implementation**: guardrails #21 and #22 were kept as separate files (`stop-protocol.instructions.md` and the pre-existing `no-apology.instructions.md`) because `no-apology.instructions.md` already existed from PR #303. The merge pattern above applies when creating both files from scratch. When one file already exists as a standalone, create only the missing complement.

### Structural comment

Add a comment before the first extracted guardrail explaining the pattern:

```html
<!-- Guardrails #16–23: full rule text is in .github/instructions/ files with applyTo: "**" -->
```

## When to Apply This Pattern

Extract to `.github/instructions/` when a guardrail:

- Has more than 2–3 sentences of rule text
- Needs to be independently loadable regardless of copilot-instructions.md context size
- Has a Claude Code equivalent (`.claude/rules/`) and symmetry is desirable
- Is referenced from other documents by name

Leave inline (one-liner) when a guardrail is a simple factual reminder with no multi-step behavior.

## Files Changed

| File                                                                 | Change                                                         |
| -------------------------------------------------------------------- | -------------------------------------------------------------- |
| `.github/instructions/pre-task-assessment.instructions.md`           | New — guardrail #23 (from TM #79)                              |
| `.github/instructions/task-start-docs-scan.instructions.md`          | New — guardrail #17                                            |
| `.github/instructions/content-map-guardrail.instructions.md`         | New — guardrail #18                                            |
| `.github/instructions/sequential-thinking-guardrail.instructions.md` | New — guardrail #19                                            |
| `.github/instructions/mcp-servers-policy.instructions.md`            | New — guardrail #20                                            |
| `.github/instructions/stop-protocol.instructions.md`                 | New — guardrail #21                                            |
| `.claude/rules/task_assessment.md`                                   | New — Claude Code enforcement gate (from TM #79)               |
| `CLAUDE.md`                                                          | Edited — enforcement gate reference added to Default Work Mode |
| `.claude/rules/plan_quality_gate.md`                                 | Edited — Relationship to Task Assessment section added         |

## Related

- TM #79 — Pre-task assessment gate: the rule that introduced guardrail #23 and the `.github/instructions/` pattern
- TM #75 — Behavioral default vs specific rules: why rule files need to be specific and loadable
- `.github/instructions/` — directory where all extracted guardrails live
- `.claude/rules/` — Claude Code equivalent (structural parallel, same purpose)

## Source

Observed: 2026-06-24 — PR #303 removed Reliability Guardrails Snapshot without migrating the 7
Copilot-specific guardrails (#16–22) to `.github/instructions/` files.
PR: #304
