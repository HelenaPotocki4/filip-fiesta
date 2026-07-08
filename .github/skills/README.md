# Agent Skills

This directory contains **agent skills** for Copilot CLI and compatible AI agents.

## What Are Agent Skills?

Skills are folders of instructions, scripts, and resources that Copilot loads automatically
when relevant to improve its performance on specialized tasks. Unlike `copilot-instructions.md`
(which applies to every interaction), skills are loaded **only when relevant** to the current
prompt.

**Official docs**: <https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills>

---

## Structure

Each skill lives in its own subdirectory and contains a required `SKILL.md` file:

```
.github/skills/
├── README.md                        ← This file
├── clarify/
│   └── SKILL.md
├── code-review-checklist/
│   └── SKILL.md
├── create-specification/
│   └── SKILL.md
├── debug-workflow-failures/
│   └── SKILL.md
├── discussion/
│   └── SKILL.md
├── note/
│   └── SKILL.md
├── pre-commit/
│   └── SKILL.md
├── process-article/
│   └── SKILL.md
└── sync-tool-map/
    └── SKILL.md
```

---

## Skill File Format

Every `SKILL.md` must have YAML frontmatter:

```markdown
---
name: my-skill-name          # Required. Lowercase, hyphens. Must match directory name.
description: |               # Required. Tells Copilot when to use this skill.
  Use when ...
allowed-tools: shell         # Optional. Pre-approve tools (use with caution).
---

Skill instructions go here as Markdown.
```

> ⚠️ **Security**: Only add `allowed-tools: shell` if you fully trust the skill's scripts.
> Pre-approving `shell` allows the skill to run terminal commands without your confirmation.

---

## Invoking Skills

Skills activate automatically when Copilot judges them relevant. You can also invoke
a skill by name in your prompt:

```
Use the /debug-workflow-failures skill to investigate this CI failure.
```

### Useful skill CLI commands

| Command | Effect |
|---------|--------|
| `/skills list` | List all available skills |
| `/skills info <name>` | Show details about a skill |
| `/skills reload` | Reload skills after adding a new one (no restart needed) |
| `/skills` | Toggle skills on/off interactively |

---

## When to Use Skills vs Custom Instructions

| Use | When |
|-----|------|
| `copilot-instructions.md` | Simple rules that apply to almost every interaction |
| Skills | Detailed, step-by-step guidance for specialized tasks Copilot should only load when relevant |

---

## Adding New Skills

1. Create a subdirectory: `.github/skills/<your-skill-name>/`
2. Create `SKILL.md` with the required frontmatter and instructions
3. Optionally add scripts or other resources to the skill directory
4. In a running CLI session, run `/skills reload` to load without restarting

---

## Claude Code Equivalents

These skills are maintained in sync with Claude Code skills (`.claude/skills/`). Names differ
where they were already established differently — this table maps them:

| Claude Code `/skill` | `.github/skills/` | `.github/prompts/` |
|---|---|---|
| `/review` | `code-review-checklist` | `code-review.prompt.md` |
| `/create-spec` | `create-specification` | `create-specification.prompt.md` |
| `/housekeeping` | *(none — prompt only)* | `housekeeping.prompt.md` |
| `/shutdown` | *(none — prompt only)* | `session-shutdown.prompt.md` |
| `/initialize` | *(none — prompt only)* | `session-startup.prompt.md` |
| `/note` | `note` | *(none)* |
| `/discussion` | `discussion` | *(none)* |
| `/pre-commit` | `pre-commit` | *(none)* |
| `/process-article` | `process-article` | *(none)* |
| `/debug-workflow-failures` | `debug-workflow-failures` | *(none)* |
| `/clarify` | `clarify` | *(none)* |
| `/sync-tool-map` | `sync-tool-map` | *(none)* |

**Adaptation rules** when syncing Claude → GitHub skill content:
- Strip Claude-only frontmatter fields: `model`, `effort`, `allowed-tools`, `argument-hint`
- Replace `{{args}}` / `$ARGUMENTS` with natural language ("the topic the user provides")
- Replace MCP tool names with abstract descriptions ("look up relevant KB articles")
- Remove `!` prefix from shell commands — use plain code blocks instead
- Replace agent-spawn steps with inlined checklists

---

## More Resources

- [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills)
- [Community skills gallery](https://awesome-copilot.github.com/skills/)
- [Customization cheat sheet](./../docs/articles/tools/COPILOT_CUSTOMIZATION_CHEAT_SHEET.md)
