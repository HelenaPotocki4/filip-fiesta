# Prompt Files

This directory contains **reusable prompt templates** for Copilot CLI and VS Code Copilot Chat.

**Official docs**: <https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions>

---

## What Are Prompt Files?

Prompt files are reusable, standalone prompt templates that you trigger manually. Unlike
`copilot-instructions.md` (always-on), prompt files are invoked on demand for specific tasks
you run repeatedly.

**Location**: `.github/prompts/*.prompt.md`  
**Format**: Markdown with optional YAML frontmatter  
**Invocation**: Reference in a prompt, or use the prompt file picker in VS Code

---

## Available Prompts

| File | Description |
|------|-------------|
| `session-startup.prompt.md` | Run the pre-work checklist: reads SESSION_LOG.md, checks pending work, reports project state |
| `session-shutdown.prompt.md` | Run shutdown checklist: updates SESSION_LOG.md, stores learned facts in `initialize/SESSION_MEMORY.md`, verifies persistence |
| `create-specification.prompt.md` | Create a feature spec following the project template |
| `code-review.prompt.md` | Structured code review against project standards |

---

## Using Prompt Files

### In Copilot CLI

Reference a prompt file directly in your prompt:

```
Use the @.github/prompts/session-startup.prompt.md prompt
```

For shutdown:

```
Use the @.github/prompts/session-shutdown.prompt.md prompt
```

Or use a slash command to list available prompts:

```
/prompts
```

### In VS Code Copilot Chat

1. Open the prompt file picker (`@` in chat)
2. Select the prompt file
3. Fill in any `{{variable}}` placeholders when prompted

---

## Prompt File Format

```markdown
---
mode: agent        # 'agent', 'ask', or 'edit'
description: Short description shown in the prompt picker
---

Your prompt instructions here.

Use {{variable_name}} for user-provided inputs.
```

### Frontmatter fields

| Field | Values | Description |
|-------|--------|-------------|
| `mode` | `agent`, `ask`, `edit` | How Copilot responds to the prompt |
| `description` | string | Shown in the VS Code prompt picker |

---

## Adding a New Prompt

1. Create `YOUR_TASK.prompt.md` in this directory
2. Add YAML frontmatter with `mode` and `description`
3. Write the prompt instructions in the Markdown body
4. Use `{{placeholder}}` syntax for user inputs
5. Reference it in your work: `Use the @.github/prompts/YOUR_TASK.prompt.md prompt`
