# TM #83: Tech-Specific Exceptions Belong in Dedicated Rule Files (June 2026)

**Doc Type**: Teachable Moment
**Tags**: rule design, sync failures, AL/BC, general-purpose rules, dedicated file, Copilot, claude-rules, reviewer, mirror divergence
**Date Added**: 2026-06-26

## What Happened

PR #312 needed an AL/BC-specific exception (use Serena MCP, not Explore/Grep, for symbol
work). Three attempts to embed it inside existing general-purpose rule files
(`task_assessment.md`, `discussion_first.md`, `pre-task-assessment.instructions.md`) each
produced ~10 reviewer findings — 3 rounds, ~30 findings, zero merges. Switching to a
dedicated file pair resolved it in one round.

## Root Cause

General-purpose rules carry a dual obligation: a Claude Code version that may cross-reference
other `.claude/` files, and a Copilot mirror that must be self-contained (Copilot cannot read
`.claude/rules/`). Adding a tech-specific exception to a general-purpose file requires
different wording on each side, so the reviewer keeps finding mismatches between the pair —
each fix creating a new one. Attempting the fix directly in the Copilot file to dodge this
just forced duplication instead, drifting the Claude Code side.

## Rule

Create a dedicated rule file (+ Copilot mirror) when the exception is tech-specific (applies
to one language/framework/tool), non-trivial (more than one sentence), and the general-purpose
file has a Copilot mirror. Otherwise amend the existing file (universal, one-liner, no mirror
divergence risk). The general-purpose file gets exactly one pointer line to the dedicated
pair — not a summary, not an excerpt.

## Links

- Full article: `docs/articles/teachable-moments/TM_83_TECH_SPECIFIC_EXCEPTIONS_DEDICATED_RULE_FILE.md`
