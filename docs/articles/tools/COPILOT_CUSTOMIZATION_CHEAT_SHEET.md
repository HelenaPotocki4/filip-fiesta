# GitHub Copilot — Customization Quick Reference

**Doc Type**: Knowledge
**Tags**: GitHub Copilot, Customization, Repository Instructions, Prompt Engineering, VS Code, JetBrains, Quick Reference

**Source**: [GitHub Copilot Customization Cheat Sheet](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)\
**Date Captured**: 2026-04-02 (updated from 2026-03-17)\
**Applies To**: VS Code, Visual Studio, JetBrains, Eclipse, Xcode, GitHub.com, Copilot CLI

______________________________________________________________________

## ⚡ Quick Summary

| Feature             | File Location                                                            | Trigger                        |
| ------------------- | ------------------------------------------------------------------------ | ------------------------------ |
| Custom instructions | `.github/copilot-instructions.md`                                        | Automatic (always on)          |
| Prompt files        | `.github/prompts/*.prompt.md`                                            | Manual (pick in chat)          |
| Custom agents       | `.github/agents/AGENT-NAME.md`                                           | Manual (agent dropdown)        |
| Subagents           | N/A (runtime)                                                            | Automatic or by name in prompt |
| Agent skills        | `.github/skills/<skill-name>/SKILL.md`                                   | Automatic (when relevant)      |
| Hooks               | `.github/hooks/*.json`                                                   | Automatic (lifecycle events)   |
| MCP servers         | VS Code: `.vscode/mcp.json`<br>Copilot CLI: `~/.copilot/mcp-config.json` | Automatic or by name           |

> **MCP config filenames are IDE-specific.** VS Code uses `.vscode/mcp.json`; Copilot CLI uses `~/.copilot/mcp-config.json`. Other IDEs (Visual Studio, JetBrains, etc.) use different paths — check their docs before creating a new config file.

______________________________________________________________________

## 📋 Feature Overview

### 1. Custom Instructions

Always-on context automatically applied to every interaction within its scope.

| Scope              | File Location                            |
| ------------------ | ---------------------------------------- |
| Repo-wide          | `.github/copilot-instructions.md`        |
| Path-specific      | `.github/instructions/*.instructions.md` |
| Third-party agents | `AGENTS.md`                              |
| Personal / Org     | UI settings on GitHub.com                |

**Best for**: Enforcing coding standards, accessibility rules, review checklists — anything that applies broadly.

______________________________________________________________________

### 2. Prompt Files

Reusable, standalone prompt templates with input variables. Triggered manually.

- **Location**: `.github/prompts/*.prompt.md`
- **Trigger**: Reference directly in chat or use the prompt file picker
- **Best for**: Focused single tasks you run repeatedly with different inputs (e.g., generate unit tests, run a code review checklist)

______________________________________________________________________

### 3. Custom Agents

Specialist persona with its own instructions, tool restrictions, and context.

| Scope            | File Location                                    |
| ---------------- | ------------------------------------------------ |
| Repo             | `.github/agents/AGENT-NAME.md`                   |
| Org / Enterprise | `agents/AGENT-NAME.md` in `.github-private` repo |
| Personal         | User profile                                     |

- **Trigger**: Select from the agent dropdown in your IDE, on GitHub, or in Copilot CLI
- **Best for**: Projects or processes with distinct stages needing specialized capabilities (e.g., React reviewer agent, read-only auditing agent)

______________________________________________________________________

### 4. Subagents

Separate agents spawned by the main agent to handle delegated work in an isolated context.

- **Location**: N/A — runtime process, not user-configured
- **Trigger**: Automatic, or reference a subagent directly in your prompt
- **Best for**: Complex subtasks that should run in isolation (e.g., codebase research, running test suites)

______________________________________________________________________

### 5. Agent Skills

A folder of instructions, scripts, and resources that Copilot loads automatically when relevant to a task.

| Scope                            | File Locations                                                                     |
| -------------------------------- | ---------------------------------------------------------------------------------- |
| Project (GitHub Copilot)         | `.github/skills/<skill-name>/SKILL.md`                                             |
| Project (Claude / other agents)  | `.claude/skills/<skill-name>/SKILL.md`, `.agents/skills/<skill-name>/SKILL.md`     |
| Personal (GitHub Copilot)        | `~/.copilot/skills/<skill-name>/SKILL.md`                                          |
| Personal (Claude / other agents) | `~/.claude/skills/<skill-name>/SKILL.md`, `~/.agents/skills/<skill-name>/SKILL.md` |

> **Note**: GitHub Copilot loads skills from `.github/skills/` (project) and `~/.copilot/skills/` (personal) only. The `.claude/` and `.agents/` paths are supported by other AI agents (e.g., Claude Code), not by Copilot.

- **Trigger**: Automatic — chosen by Copilot when relevant to your prompt
- **Best for**: Multi-step workflows with bundled assets (e.g., GitHub Actions failure debugging, deployment procedures, release note drafting)

______________________________________________________________________

### 6. Hooks

Custom shell commands that execute **deterministically** at specific points in an agent's workflow.

- **Location**: `.github/hooks/*.json`
- **Trigger**: Automatic — fires at configured lifecycle events
- **Best for**: Tasks that must run at a guaranteed point in the agent lifecycle, regardless of what the agent decided to do
- **Example use cases**: Run a formatter after every file edit, approve or deny tool executions, prevent credential leaks with secret scanning

> **Key distinction vs Agent Skills**: Skills are *chosen* by the agent when relevant; Hooks *always* execute at their configured lifecycle event — you cannot skip them.

______________________________________________________________________

### 7. MCP Servers

Connection to external systems, APIs, and databases.

- **Location**: VS Code: `.vscode/mcp.json` · Copilot CLI: `~/.copilot/mcp-config.json` · Other IDEs: path varies — consult IDE docs · GitHub.com coding agent: repo settings UI
- **Trigger**: Automatic, or ask for a specific tool by name
- **Best for**: Tasks requiring access to external tools or real-time data (e.g., GitHub MCP server for issues/PRs, Playwright MCP server for browser testing)

______________________________________________________________________

## 🎯 Choosing the Right Feature

| Need                                      | Use                            |
| ----------------------------------------- | ------------------------------ |
| Enforce standards across all interactions | **Custom instructions**        |
| Different rules for different code areas  | **Path-specific instructions** |
| Reusable prompt template (run manually)   | **Prompt files**               |
| Specialized persona for a project         | **Custom agent**               |
| Multi-step workflow with bundled scripts  | **Agent skill**                |
| Guaranteed action at a lifecycle event    | **Hooks**                      |
| Access to external systems or APIs        | **MCP server**                 |
| Isolated subtask from main agent          | **Subagent** (automatic)       |

______________________________________________________________________

## 🖥️ IDE & Surface Support

| Feature             | VS Code | Visual Studio | JetBrains | Eclipse | Xcode   | GitHub.com | Copilot CLI |
| ------------------- | ------- | ------------- | --------- | ------- | ------- | ---------- | ----------- |
| Custom instructions | ✓       | ✓             | Preview   | Preview | Preview | ✓          | ✓           |
| Prompt files        | ✓       | ✓             | Preview   | ✗       | Preview | ✗          | ✓           |
| Custom agents       | ✓       | ✗             | Preview   | Preview | Preview | ✓          | ✓           |
| Subagents           | ✓       | ✗             | Preview   | Preview | Preview | ✗          | ✓           |
| Agent skills        | ✓       | ✗             | Preview   | ✗       | ✗       | ✓          | ✓           |
| Hooks               | Preview | ✗             | ✗         | ✗       | ✗       | ✓          | ✓           |
| MCP servers         | ✓       | ✓             | ✓         | ✓       | ✓       | ✓          | ✓           |

______________________________________________________________________

## 💡 Hidden Gems

### 1. Path-Specific Instructions

Use `.github/instructions/*.instructions.md` to apply different rules to different parts of your codebase — for example, stricter standards for `src/api/` than for `tests/`.

### 2. Org-Wide Agents

Store agents in the `.github-private` repo to share custom agents across your entire organization without exposing them in individual repos.

### 3. Agent Skills Auto-Load

Unlike prompt files (which you manually invoke), agent skills load automatically when Copilot determines they're relevant — similar to how it picks context. Great for "set and forget" workflows.

### 4. Hooks Are Guaranteed — Skills Are Not

If you need something to *always* happen (run a formatter, check for secrets), use a Hook — it fires deterministically at its lifecycle event. Agent Skills are chosen by the AI when it thinks they're relevant, so they can be skipped. Hooks cannot.

______________________________________________________________________

## 🔗 Related Resources

- **[Customization Library](https://docs.github.com/en/copilot/tutorials/customization-library)** — curated examples
- **[Copilot Chat Cheat Sheet](COPILOT_CHAT_CHEAT_SHEET.md)** — slash commands, chat variables, participants
- **[Custom Instructions Support](https://docs.github.com/en/copilot/reference/custom-instructions-support)** — detailed per-IDE breakdown
