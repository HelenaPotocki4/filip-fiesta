# Skill Mirror Sync Rule

## Rule

Every PR that adds or edits a file under `.claude/skills/*/SKILL.md` must, in the same commit,
check whether a Copilot equivalent exists and is in sync — `.github/skills/<name>/SKILL.md` or
`.github/prompts/<name>.prompt.md` — and create or update it, plus the mapping table in
`.github/skills/README.md`.

## What Triggers This

- A new file at `.claude/skills/<name>/SKILL.md`
- Any edit to an existing `.claude/skills/*/SKILL.md` that changes its instructions or behavior
  (pure typo/cosmetic fixes do not require a mirror update)

## What To Check

1. Look up `<name>` in `.github/skills/README.md`'s "Claude Code Equivalents" table.
2. **If no row exists** — the skill has never been mirrored. Create the Copilot equivalent now:
   - Session-lifecycle skills (triggered by a codeword like `Initialize`/`Housekeeping`/`Shutdown`,
     not a topic) → `.github/prompts/<name>.prompt.md`
   - Topic/keyword-triggered skills (invoked by name or judged relevant, like `/note`,
     `/discussion`, `/clarify`) → `.github/skills/<name>/SKILL.md`
   - Add a row to the mapping table.
3. **If a row exists** — open the mirrored file and apply the equivalent change, following the
   Adaptation rules already documented in `.github/skills/README.md`: strip Claude-only
   frontmatter fields (`model`, `effort`, `allowed-tools`, `argument-hint`), replace
   `{{args}}`/`$ARGUMENTS` with natural language, replace MCP tool names with abstract
   descriptions, remove `!` prefixes from shell commands, inline any agent-spawn steps as
   checklists.
4. **Frontmatter sanity check on the Claude file itself**: every `allowed-tools:` key must have
   a value or be omitted entirely. A dangling empty key (`allowed-tools: ` with nothing after
   it) parses as YAML null and can break parsers that expect a string/list — including
   Copilot's.

## When To Do This

Before opening the PR — not as a follow-up. Same commit as the `SKILL.md` change, same timing
discipline as `changelog_version_update.md`.

## Why

Two real incidents surfaced in one PR (2026-07-04): `.claude/skills/housekeeping/SKILL.md`
gained a stale-notes audit step that never reached `.github/prompts/housekeeping.prompt.md`,
and `.claude/skills/clarify/SKILL.md` had no Copilot mirror at all — despite
`.github/instructions/focus-mode.instructions.md` already instructing Copilot to invoke
`/clarify` by name. Both were caught only by a manual "final review, grade it" pass, not by any
gate. This rule makes the check mechanical instead of relying on the reviewer remembering to
look.

## Source

Established 2026-07-04. See PR `docs/init-skill-notes-housekeeping` — a final-review pass
surfaced both gaps after the fact.
Copilot equivalent: `.github/instructions/skill-mirror-sync.instructions.md`
