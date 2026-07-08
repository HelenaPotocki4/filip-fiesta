---
applyTo: ".github/agents/**"
---

# Agent File Instructions

These instructions apply whenever you are reading, creating, or modifying files in `.github/agents/`.

## Agent File Format

Every agent file must begin with YAML frontmatter:

```markdown
---
name: Agent Display Name
description: One-sentence description of the agent's role and when to use it.
---
```

The `name` and `description` fields are used by Copilot CLI's `/agent` command to list and
identify agents. Keep `description` concise — it appears in the agent picker.

## Mandatory Sections

Every agent file **must** include these sections in order:

1. **Role declaration** — `# [Name] Agent` heading + one-paragraph summary
2. **`⚡ WORK MODE`** — states whether the agent is a direct executor or coordinator
3. **`🚫 CRITICAL: NO AGENT DELEGATION`** — forbids the agent from calling other agents
4. **`🔴 CRITICAL: Pre-Work Checklist`** — git branch check, SESSION_LOG check, etc.
5. **Core Responsibilities** — what the agent does
6. **Standards / Quality Checklist** — language/domain-specific rules

## Rules for Agent Files

- **Agents are EXECUTORS, not COORDINATORS** — they must never use the `task` tool or call
  other agents. Only Main Copilot coordinates. This prevents infinite recursion.
- **Keep scope focused** — each agent should do one thing well.
- **No @username mentions** — use descriptive text instead (GitHub spam prevention).
- **Read `copilot-instructions.md` first** — all agents must reference it for project context.

## Naming Convention

| Scope | File Location | Naming |
|-------|---------------|--------|
| Repository | `.github/agents/<role>-agent.md` | `developer-agent.md`, `reviewer-agent.md` |
| User | `~/.copilot/agents/<name>.md` | Any lowercase, hyphens |
| Org/Enterprise | `.github-private` repo `/agents/` | Any lowercase, hyphens |

## Invoking Agents (Copilot CLI)

```bash
# Interactive picker
/agent

# Reference by name in a prompt
Use the developer agent to implement the feature in docs/specs/pending/FEATURE_X_SPEC.md

# Specify at startup
copilot --agent=developer-agent --prompt "Implement the feature"
```

## When to Add a New Agent

Add a new agent when:
- A recurring task requires consistent specialized behaviour that doesn't fit existing agents
- A process has domain-specific standards too verbose for `copilot-instructions.md`
- You want to isolate a risky or complex operation into its own context

Do **not** duplicate agent files — check `.github/agents/README.md` for the existing roster first.
