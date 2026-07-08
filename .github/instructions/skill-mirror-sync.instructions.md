---
applyTo: "**"
---

# Skill Mirror Sync Rule

## Rule

Every change that adds or edits a Claude Code skill file (`.claude/skills/*/SKILL.md`) must, in
the same commit, be checked against its Copilot equivalent — `.github/skills/<name>/SKILL.md` or
`.github/prompts/<name>.prompt.md` — and the equivalent created or updated, plus the mapping
table in `.github/skills/README.md`.

This rule matters even though Copilot agents cannot read `.claude/` directly: when a human or
another agent asks you to review or extend a skill, check both sides of the mirror before
declaring the work complete.

## What Triggers This

- A new Claude skill with no Copilot equivalent
- An existing Claude skill whose instructions or behavior changed (pure typo/cosmetic fixes do
  not require a mirror update)

## What To Check

1. Look up the skill name in `.github/skills/README.md`'s "Claude Code Equivalents" table.
2. **If no row exists** — the skill has never been mirrored. Create the Copilot equivalent:
   - Session-lifecycle skills (triggered by a codeword like `Initialize`/`Housekeeping`/
     `Shutdown`, not a topic) → `.github/prompts/<name>.prompt.md`
   - Topic/keyword-triggered skills (invoked by name or judged relevant, like `note`,
     `discussion`, `clarify`) → `.github/skills/<name>/SKILL.md`
   - Add a row to the mapping table.
3. **If a row exists** — apply the equivalent change to the mirrored file:
   - Strip Claude-only frontmatter fields: `model`, `effort`, `allowed-tools`, `argument-hint`
   - Replace `{{args}}`/`$ARGUMENTS` with natural language ("the topic the user provides")
   - Replace MCP tool names with abstract descriptions ("look up relevant KB articles")
   - Remove `!` prefixes from shell commands — use plain code blocks instead
   - Replace agent-spawn steps with inlined checklists
4. **Frontmatter sanity check**: every `allowed-tools:` key in a Claude skill must have a value
   or be omitted entirely. A dangling empty key (`allowed-tools: ` with nothing after it) parses
   as YAML null and can break parsers that expect a string/list.

## Why

Two real incidents surfaced in one PR (2026-07-04): a housekeeping skill gained a stale-notes
audit step that never reached its Copilot mirror, and a `/clarify` skill had no Copilot mirror
at all — despite another Copilot instructions file already telling Copilot to invoke it by name.
Both were caught only by a manual review pass, not by any gate.

## Source

Established 2026-07-04.
