# TM #83 — Tech-Specific Exceptions Belong in Dedicated Rule Files — Not in General-Purpose Rules

**Doc Type**: Teachable Moment
**Tags**: rule design, sync failures, AL/BC, general-purpose rules, dedicated file, Copilot, claude-rules, reviewer, mirror divergence
**Date Added**: 2026-06-26

______________________________________________________________________

## What Happened

PR #312 goal: enforce that AL/Business Central tasks use Serena MCP for symbol work rather than
Explore agents or Grep. Three attempts to embed this as an exception inside existing
general-purpose rule files, each generating ~10 reviewer findings:

| Round | File amended                                               | Findings | Failure mode                                                                                                                                                |
| ----- | ---------------------------------------------------------- | -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | `.claude/rules/task_assessment.md`                         | ~10      | Copilot mirror (`pre-task-assessment.instructions.md`) diverged — exception text required different form (self-contained vs. cross-ref to `.claude/rules/`) |
| 2     | `.claude/rules/discussion_first.md`                        | ~10      | Same mirror divergence; `discussion_first` adjacent Copilot files also needed updating; each fix surface created a new mismatch                             |
| 3     | `.github/instructions/pre-task-assessment.instructions.md` | ~10      | Copilot file cannot reference `.claude/rules/` — Copilot agents cannot read it; inlining the procedure duplicated content; Claude Code side still diverged  |

Total: 3 rounds, ~30 reviewer findings, zero successful merges via the amend approach.

PR #312 resolved in one round after switching to a dedicated file pair.

______________________________________________________________________

## Root Cause

General-purpose rule files carry a **dual obligation**:

1. **Claude Code version** (`.claude/rules/`): may cross-reference other `.claude/` files
1. **Copilot mirror** (`.github/instructions/`): must be self-contained — Copilot agents cannot
   read `.claude/rules/`

When a tech-specific exception is added to a general-purpose file, both sides of the pair must
reflect it — but the exception text must differ between them because of the cross-reference
constraint. The reviewer then finds mismatches between the pair, flags them as BLOCKERs, and the
cycle repeats.

**Compounding factor — sync surface growth**: Each general-purpose rule referenced from CLAUDE.md,
pattern docs, or other rules creates additional sync surfaces. Every additional mention of the
exception is another place the reviewer can find a mismatch. With three general-purpose files and
their mirrors involved, a single exception touched 6+ locations — each with subtly different
required wording.

**Third-round trap**: Attempting the fix in the Copilot-facing file (`.github/instructions/`) to
avoid the Claude Code/Copilot split created a different problem — the procedure had to be inlined
(not referenced), so the Claude Code side now duplicated text rather than referencing it. Both
sides drifted.

______________________________________________________________________

## Fix

Dedicated file pair with a one-pointer-line in the general-purpose file.

### The dedicated file pair

| File                                                | Role                                                                                                |
| --------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `.claude/rules/al_bc_serena.md`                     | Claude Code version — full rule with cross-ref capability                                           |
| `.github/instructions/al-bc-serena.instructions.md` | Copilot mirror — self-contained; Step 0 inlined as 3-step procedure; no `.claude/rules/` references |

The Copilot mirror **duplicates procedure text** rather than referencing the Claude Code file.
This is intentional: targeted duplication within a two-file pair is cheaper to maintain than a
broken cross-reference.

### The pointer in the general-purpose file

`docs/patterns/SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md` received **one pointer line** after
the Rule of Thumb blockquote — not the full rule text:

> **AL/BC exception**: see `.claude/rules/al_bc_serena.md` (Claude Code) /
> `.github/instructions/al-bc-serena.instructions.md` (Copilot).

The general-purpose file points; the dedicated file carries.

______________________________________________________________________

## The Pattern

### Create a dedicated rule file when ALL THREE hold

1. **Tech-specific**: the exception applies to one language, framework, or tool (AL/BC, Python-only, .NET only, etc.)
1. **Non-trivial**: more than one sentence of procedure text
1. **Mirror obligation**: the general-purpose file it would be added to has a `.github/instructions/` Copilot mirror

### Amend an existing rule file when

1. **Universal**: the change applies to all languages and tools
1. **One-liner**: a single qualifying sentence, no multi-step procedure
1. **No mirror divergence risk**: the Copilot mirror is not affected or does not exist

### The self-contained test for Copilot mirrors

Read the Copilot mirror file standalone (`.github/instructions/` file, no other context). It
must fully describe the rule with zero missing context. If it references a file Copilot cannot
load (`.claude/rules/`, anything outside `.github/`), it fails — inline the content instead.

### Pointer line — not full rule text

The general-purpose file gets exactly **one pointer line** to the dedicated file. Not a summary.
Not an excerpt. One line. Reviewers will flag anything beyond one line as a sync surface.

______________________________________________________________________

## Related

- `.claude/rules/al_bc_serena.md` — the dedicated file created via this pattern
- `.github/instructions/al-bc-serena.instructions.md` — self-contained Copilot mirror
- `.claude/rules/dedicated_rule_vs_amend.md` — companion rule: when to create a dedicated file vs. amend
- `TM_80_GUARDRAIL_EXTRACTION_TO_INSTRUCTIONS_FILES.md` — related: extraction pattern for Copilot guardrails from copilot-instructions.md
- `TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md` — context: why Explore agents are unreliable for AL; the rule that was being propagated here

______________________________________________________________________

## Source

Observed: 2026-06-26 — PR #312. Three rounds of amending general-purpose files produced ~30
reviewer findings; dedicated file pair resolved in one round.
Template version: v2.28.0.
