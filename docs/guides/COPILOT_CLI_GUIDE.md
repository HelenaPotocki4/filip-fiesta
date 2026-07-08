# GitHub Copilot CLI Guide

**Last Updated**: 2026-05-17\
**Status**: Active Reference\
**Audience**: Developers setting up local development environment

______________________________________________________________________

## Overview

GitHub Copilot CLI is a standalone AI-powered command-line interface that lets you work with
Copilot directly from your terminal. It supports interactive chat, autonomous task execution,
custom agents, VS Code integration, MCP servers, and much more.

**Why This Guide**: Explains what Copilot CLI is, why it's not included in repositories, how to
install it, and best practices for using it effectively.

> **Official docs**: <https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli>

______________________________________________________________________

## Table of Contents

1. [What is GitHub Copilot CLI](#what-is-github-copilot-cli)
1. [Why NOT Include in Repository](#why-not-include-in-repository)
1. [Installation Guide](#installation-guide)
1. [Quick Start](#quick-start)
1. [Interactive Session Features](#interactive-session-features)
1. [Custom Agents](#custom-agents)
1. [Agent Skills](#agent-skills)
1. [Hooks](#hooks)
1. [Prompt Files](#prompt-files)
1. [VS Code Integration](#vs-code-integration)
1. [MCP Servers](#mcp-servers)
1. [Context Management](#context-management)
1. [Repository Structure Guidelines](#repository-structure-guidelines)
1. [Best Practices](#best-practices)
1. [Troubleshooting](#troubleshooting)

______________________________________________________________________

## What is GitHub Copilot CLI

GitHub Copilot CLI is a standalone AI assistant invoked with the `copilot` command. It provides:

- **Interactive chat**: Ask questions, get explanations, and request code changes
- **Autonomous task execution**: Delegate multi-step tasks without per-step approval (autopilot)
- **Custom agents**: Specialized agents for code review, exploration, task running, and more
- **VS Code integration**: Share context, view diffs, and surface live diagnostics
- **MCP servers**: Extend capabilities with external tool integrations
- **Plan mode**: Collaborate on an implementation plan before any code is written
- **Session resumption**: Resume previous CLI sessions and pick up where you left off

**Available to**: All GitHub Copilot plan subscribers. Requires the Copilot CLI policy to be
enabled in your organization settings (if using an org subscription).

______________________________________________________________________

## Why NOT Include in Repository

**The GitHub Copilot CLI executable is NOT included in the repository** for these reasons:

- **Platform-specific binaries**: Windows, Mac, and Linux have different executables; a single binary cannot be shared across platforms.
- **Developer-owned installs**: Each developer installs and updates it independently using their package manager.
- **Development tool only**: Not needed to build or run the application; it's an optional local enhancement.

______________________________________________________________________

## Installation Guide

### Option 1: npm (all platforms)

Requires Node.js 22 or later.

```bash
npm install -g @github/copilot
```

To install the prerelease version:

```bash
npm install -g @github/copilot@prerelease
```

### Option 2: WinGet (Windows)

```powershell
winget install GitHub.Copilot
```

### Option 3: Homebrew (macOS and Linux)

```bash
brew install copilot-cli
```

### Option 4: Install script (macOS and Linux)

```bash
curl -fsSL https://gh.io/copilot-install | bash
```

> **Security note**: Piping a remote script directly to `bash` executes it without inspection.
> If you prefer to review the script first, download it and check before running:
>
> ```bash
> curl -fsSL https://gh.io/copilot-install -o copilot-install.sh
> # Review copilot-install.sh, then:
> bash copilot-install.sh
> ```

### Option 5: Manual download

Download executables directly from <https://github.com/github/copilot-cli/releases/>.

### Authentication

On first launch you'll be prompted to use `/login`. Follow the on-screen instructions.

You can also authenticate with a fine-grained personal access token (PAT) that has the
**Copilot Requests** permission, exported as `COPILOT_GITHUB_TOKEN`, `GH_TOKEN`, or
`GITHUB_TOKEN`.

______________________________________________________________________

## Quick Start

```bash
# Navigate to your project folder
cd /path/to/your/project

# Start Copilot CLI
copilot
```

Copilot will ask you to confirm trust for the folder. Choose:

- **Yes, proceed** — trust for this session only
- **Yes, and remember this folder** — trust permanently for this folder
- **No, exit (Esc)** — cancel

Once started, type a prompt in the interactive session:

```
Fix the null reference error in src/app.js
```

Copilot will request approval before running tools that modify or execute files. You can approve
once, approve for the rest of the session, or reject and redirect Copilot.

To stop a running operation at any time, press **Esc**.

### Useful startup flags

| Flag                                    | Effect                                                                                                                                                           |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `copilot --continue`                    | Resume the most recently closed session                                                                                                                          |
| `copilot --resume`                      | Select and resume an older session                                                                                                                               |
| `copilot --allow-all` / `--yolo`        | Auto-approve all tool use — **dangerous**: allows arbitrary code execution without review; never use in CI/CD, automated pipelines, or on untrusted repositories |
| `copilot --agent=<name> --prompt "..."` | Start with a specific custom agent and prompt                                                                                                                    |

______________________________________________________________________

## Interactive Session Features

Once inside an interactive Copilot CLI session, you have access to the following features and commands:

### Slash commands

| Command                | Purpose                                                          |
| ---------------------- | ---------------------------------------------------------------- |
| `/login`               | Authenticate with GitHub                                         |
| `/ide`                 | Connect to (or manage connection with) VS Code                   |
| `/agent`               | Select a custom agent                                            |
| `/mcp add`             | Add a new MCP server                                             |
| `/compact`             | Compress conversation history to free context space              |
| `/context`             | View current token usage                                         |
| `/usage`               | View session statistics (premium requests, lines edited, tokens) |
| `/pr`                  | View, create, or fix pull requests                               |
| `/fleet`               | Speed up multi-step tasks with parallel execution                |
| `/chronicle`           | Get insights from session history                                |
| `/resume`              | Select and resume a previous session                             |
| `/cwd` / `/cd`         | Switch the current working directory                             |
| `/add-dir /path`       | Add a trusted directory                                          |
| `/allow-all` / `/yolo` | Enable all permissions for the session                           |
| `/rewind`              | Roll back the session to a previous prompt                       |
| `/feedback`            | Submit feedback, bug reports, or feature requests                |
| `?`                    | List all available slash commands and options                    |

### Plan mode

Press **Shift+Tab** to toggle plan mode. In plan mode, Copilot collaborates with you on an
implementation plan before writing any code. Use this for larger tasks where you want to review
the approach first.

### Reference files in prompts

Prefix a relative path with `@` to include that file as context:

```
Explain @config/ci/ci-required-checks.yml
Fix the bug in @src/app.js
```

Start typing the path and use arrow keys + Tab to auto-complete.

### Run shell commands directly

Prefix with `!` to run a shell command without sending it to the model:

```
!git log --oneline -5
```

### Reasoning visibility

Press **Ctrl+T** to toggle visibility of the model's reasoning process. This setting persists
across sessions.

______________________________________________________________________

## Custom Agents

Copilot CLI ships with a set of built-in agents and supports custom user-defined agents.

### Built-in agents

| Agent           | Description                                                                          |
| --------------- | ------------------------------------------------------------------------------------ |
| Explore         | Quick codebase analysis without adding to main context                               |
| Task            | Executes commands (tests, builds) — brief summary on success, full output on failure |
| General-purpose | Complex multi-step tasks with full toolset in a separate context                     |
| Code-review     | Reviews changes, focuses on genuine issues with minimal noise                        |
| Research        | Deep research across codebase, repositories, and the web                             |
| Rubber duck     | Constructive critic for non-trivial tasks; consulted automatically by Copilot        |

### Project-level custom agents (this project)

This repository stores custom agent profiles in `.github/agents/`. These are available to
everyone working in this project using Copilot CLI.

Invoke an agent using:

```
/agent
```

Or reference the agent directly in a prompt:

```
Use the developer agent to implement the feature in docs/specs/pending/FEATURE_X_SPEC.md
```

Or specify at startup:

```bash
copilot --agent=developer-agent --prompt "Implement the feature"
```

### Custom agent locations

| Scope                     | Location                                       |
| ------------------------- | ---------------------------------------------- |
| User (all projects)       | `~/.copilot/agents/`                           |
| Repository (this project) | `.github/agents/`                              |
| Organization/Enterprise   | `/agents/` in the `.github-private` repository |

When naming conflicts occur, system-level overrides repository-level, which overrides
organization-level.

______________________________________________________________________

## Agent Skills

Skills are folders of instructions, scripts, and resources that Copilot loads **automatically when
relevant** to a prompt — unlike `copilot-instructions.md` (always loaded), skills are selective.

This repository stores skills in `.github/skills/`. See `.github/skills/README.md` for full details.

### Built-in skills for this project

| Skill                     | When it activates                                     |
| ------------------------- | ----------------------------------------------------- |
| `debug-workflow-failures` | Debugging failing GitHub Actions runs                 |
| `code-review-checklist`   | Reviewing pull requests and code changes              |
| `create-specification`    | Creating feature specifications and planning new work |

### Invoke a skill directly

```
Use the /debug-workflow-failures skill to investigate this CI failure.
```

### Useful skill commands

| Command               | Effect                                         |
| --------------------- | ---------------------------------------------- |
| `/skills list`        | List all available skills                      |
| `/skills info <name>` | Show details about a skill                     |
| `/skills reload`      | Reload skills added during the current session |

**Official docs**: <https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills>

______________________________________________________________________

## Hooks

Hooks are shell commands that execute **deterministically** at specific lifecycle points in a
Copilot CLI session. Unlike skills (which Copilot *chooses* when relevant), hooks *always* fire
at their configured event — they cannot be skipped.

This repository stores hooks in `.github/hooks/`. See `.github/hooks/README.md` for full details.

### Hooks in this project

| File            | Event        | Purpose                                                     |
| --------------- | ------------ | ----------------------------------------------------------- |
| `security.json` | `preToolUse` | Scans file writes for secrets/credentials — denies if found |

### Available hook events

| Event                 | When it fires              | Can deny? |
| --------------------- | -------------------------- | --------- |
| `sessionStart`        | New CLI session begins     | No        |
| `userPromptSubmitted` | User submits a prompt      | No        |
| `preToolUse`          | Before any tool runs       | **Yes**   |
| `postToolUse`         | After a tool completes     | No        |
| `agentStop`           | Main agent finishes a turn | No        |
| `sessionEnd`          | Session ends               | No        |

### Hook format

```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": ".github/hooks/scripts/my-hook.sh",
        "powershell": ".github/hooks/scripts/my-hook.ps1",
        "cwd": ".",
        "timeoutSec": 10
      }
    ]
  }
}
```

**Official docs**: <https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/use-hooks>

______________________________________________________________________

## Prompt Files

Prompt files are reusable, manually-triggered prompt templates. They are ideal for recurring
tasks where you want a consistent, structured prompt without retyping it each time.

This repository stores prompt templates in `.github/prompts/`. See `.github/prompts/README.md`
for full details.

### Prompts in this project

| File                             | Description                                          |
| -------------------------------- | ---------------------------------------------------- |
| `session-startup.prompt.md`      | Run the pre-work checklist at the start of a session |
| `create-specification.prompt.md` | Create a feature spec following the project template |
| `code-review.prompt.md`          | Structured code review against project standards     |

### Invoking a prompt

In Copilot CLI:

```
Use the @.github/prompts/session-startup.prompt.md prompt
```

In VS Code Copilot Chat, use the prompt file picker or reference the file with `@`.

### Prompt file format

```markdown
---
mode: agent        # 'agent', 'ask', or 'edit'
description: Shown in the VS Code prompt picker
---

Prompt instructions. Use {{variable}} for user inputs.
```

______________________________________________________________________

## VS Code Integration

Copilot CLI can connect to a running VS Code workspace, providing:

- **Editor selection as context** — select code in VS Code and reference it in CLI prompts
- **Diff view for file changes** — proposed edits appear as a visual diff in VS Code
- **Live diagnostics** — Copilot accesses real-time errors/warnings from VS Code's language server
- **Session continuity** — view CLI transcripts in VS Code and resume them in the terminal

### Connecting

Copilot CLI connects automatically at startup when the current directory matches a trusted
workspace open in VS Code. If it connects, you'll see **"Visual Studio Code connected"** in the
startup message.

To connect manually during a session, or to switch to a different VS Code instance:

```
/ide
```

### VS Code diff view

When `--allow-all` / `--yolo` is **not** active, proposed file changes appear as a diff in a new
VS Code editor tab. Accept (✓) or reject (✗) each change visually.

### Detailed knowledge article

See [`docs/articles/tools/VSCODE_IDE_CONNECTION_COPILOT_CLI.md`](../articles/tools/VSCODE_IDE_CONNECTION_COPILOT_CLI.md)
for diagnostics, PowerShell parsing examples, and the recommended development workflow.

______________________________________________________________________

## MCP Servers

Copilot CLI includes the **GitHub MCP server** by default, allowing you to interact with
GitHub.com resources (e.g., merge pull requests) from the CLI.

To add additional MCP servers:

```
/mcp add
```

Fill in the server details using Tab to move between fields, then press **Ctrl+S** to save.

MCP server configuration is stored in `mcp-config.json` in `~/.copilot/` (or the directory set
by the `COPILOT_HOME` environment variable).

______________________________________________________________________

## Context Management

Copilot CLI automatically compresses conversation history in the background when the context
window reaches 95% capacity.

You can manage context manually with these commands:

| Command    | Purpose                                    |
| ---------- | ------------------------------------------ |
| `/context` | Visual overview of current token usage     |
| `/usage`   | Detailed session statistics                |
| `/compact` | Manually compress older conversation turns |

**Recommended**: Check `/context` every 3–5 major milestones in a long session and run
`/compact` when usage exceeds 70%.

For detailed guidance, see [`docs/articles/tools/COPILOT_CLI_COMPACT_CONTEXT_MANAGEMENT.md`](../articles/tools/COPILOT_CLI_COMPACT_CONTEXT_MANAGEMENT.md).

______________________________________________________________________

## Repository Structure Guidelines

### What to include in repository

```
Project Name/
├── .github/
│   ├── copilot-instructions.md  ✅ Include (project config for Copilot)
│   ├── instructions/            ✅ Include (path-specific instruction files)
│   ├── skills/                  ✅ Include (agent skills — task-specific instructions)
│   ├── hooks/                   ✅ Include (lifecycle hooks — security, logging)
│   ├── prompts/                 ✅ Include (reusable prompt templates)
│   ├── workflows/               ✅ Include (CI/CD definitions)
│   └── agents/                  ✅ Include (custom agent profiles)
├── src/                         ✅ Include (source code)
├── tests/                       ✅ Include (tests)
├── docs/                        ✅ Include (documentation)
└── README.md                    ✅ Include (project info)
```

### What NOT to include (add to .gitignore)

```
Project Name/
├── .vscode/extensions/          ❌ EXCLUDE (VS Code extensions)
```

### Custom instructions supported by Copilot CLI

Copilot CLI reads these files automatically when working in a repository:

- `.github/copilot-instructions.md` — repository-wide instructions
- `.github/instructions/**/*.instructions.md` — path-specific instruction files
- `AGENTS.md` — root-level file for third-party agent instructions (e.g., Claude Code); placed at the repository root

______________________________________________________________________

## Best Practices

### Do's ✅

- ✅ **Install locally**: Each developer installs Copilot CLI independently
- ✅ **Keep updated**: Re-run the install command periodically to get the latest version
- ✅ **Use plan mode** (Shift+Tab) for large tasks before writing any code
- ✅ **Reference files with @**: Give Copilot precise context instead of describing files
- ✅ **Manage context**: Run `/compact` proactively before context fills up
- ✅ **Commit custom agents**: Keep `.github/agents/` in version control for team use
- ✅ **Use copilot-instructions.md**: Keep project context and custom instructions up to date

### Don'ts ❌

- ❌ **Don't commit credentials**: Never commit tokens or passwords
- ❌ **Don't use `--allow-all` on untrusted code**: Auto-approving all tool use in an untrusted folder is a security risk
- ❌ **Don't ignore context warnings**: A near-full context leads to degraded agent reasoning

### Tips for effective use

1. **Be specific in prompts**: "Refactor the `calculateTotal` function in @src/billing.js to handle null amounts" vs "fix code"
1. **Use plan mode for complex features**: Review the approach before any code is written
1. **Delegate with agents**: Use specialized agents (explore, task, code-review) for focused work
1. **Verify generated code**: Always review and test before committing
1. **Use `/rewind` if things go wrong**: Roll back to a previous prompt instead of manually undoing changes

______________________________________________________________________

## Troubleshooting

### Check installation

```bash
copilot --version
```

### Re-install or update

```bash
# npm
npm install -g @github/copilot

# Homebrew
brew upgrade copilot-cli

# WinGet
winget upgrade GitHub.Copilot
```

### Authentication issues

```bash
# Start CLI and use the /login slash command inside the interactive session
copilot
# Then at the prompt:
# /login
```

Or set the `COPILOT_GITHUB_TOKEN` environment variable to a fine-grained PAT with the
**Copilot Requests** permission.

### Get help

Inside an interactive session, enter `?` to list all available commands and options. From the
terminal:

```bash
copilot help
copilot help config
copilot help environment
copilot help permissions
```

______________________________________________________________________

## Additional Resources

- **Official usage guide**: <https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/overview>
- **Installation guide**: <https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli>
- **Best practices**: <https://docs.github.com/en/copilot/how-tos/copilot-cli/cli-best-practices>
- **CLI command reference**: <https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference>
- **Custom agents**: See `.github/agents/` for this project's agent profiles
- **VS Code connection**: See `VSCODE_IDE_CONNECTION_COPILOT_CLI.md`
- **Context management**: See `COPILOT_CLI_COMPACT_CONTEXT_MANAGEMENT.md`

______________________________________________________________________

## Related Documentation

- **Main Copilot Instructions**: [`.github/copilot-instructions.md`](../../.github/copilot-instructions.md)
- **Agent Definitions**: [`.github/agents/` directory](../../.github/agents/)
- **Workflow Examples**: [`.github/workflows/` directory](../../.github/workflows/)

______________________________________________________________________

**End of Copilot CLI Guide**
