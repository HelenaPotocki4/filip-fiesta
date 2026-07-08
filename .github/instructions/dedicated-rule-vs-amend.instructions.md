---
applyTo: "**"
---

# Dedicated Rule File vs. Amending an Existing Rule

## Rule

When adding a tech-specific behavioral exception, **create a dedicated rule file** rather than
amending an existing general-purpose rule. Amending a general-purpose file creates cascading
sync failures between its Claude Code version and its Copilot mirror.

## Create a Dedicated File When ALL THREE Hold

1. **Tech-specific** — the exception applies to one language, framework, or tool (AL/BC, Python-only, .NET only)
2. **Non-trivial** — more than one sentence of procedure text
3. **Mirror obligation** — the general-purpose file has a `.github/instructions/` Copilot mirror

If all three hold, amending the general-purpose file will cause sync failures. Use a dedicated pair instead.

## Amend an Existing File When

1. **Universal** — the change applies to all languages and tools
2. **One-liner** — a single qualifying sentence, no multi-step procedure
3. **No mirror divergence risk** — the Copilot mirror does not exist or is not affected

## How to Create the Dedicated Pair

**Claude Code file**: `.claude/rules/<slug>.md`
- May cross-reference other Claude Code rule files
- Carries the full rule text

**Copilot mirror**: `.github/instructions/<slug>.instructions.md`
- MUST have `applyTo: "**"` YAML frontmatter
- MUST be self-contained — inline all procedure text
- MUST NOT reference `.claude/rules/` or any file outside `.github/` — Copilot agents cannot read those paths
- Targeted duplication is acceptable; broken cross-references are not

**General-purpose file**: add **ONE pointer line only** — not the full rule text, not a summary
paragraph. One line pointing to the dedicated files. Reviewers flag anything beyond one line as a
sync surface.

## The Self-Contained Test

Read this file standalone. It must fully describe the rule with zero missing context. If any
step references a file Copilot cannot load, inline the content instead.

## Why

Embedding a tech-specific exception in a general-purpose file:
1. Creates 6+ sync surfaces (the file + its mirror + other referencing docs)
2. Requires different wording in each location due to cross-reference constraints
3. Each reviewer pass finds new mismatches; each fix creates new ones

Three rounds × ~10 reviewer findings each before the dedicated-file approach was used. One
round with a dedicated pair resolved it.

## Source

Established June 2026. PR #312 (AL/BC Serena rule — v2.28.0).
