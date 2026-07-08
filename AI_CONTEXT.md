# AI Context — Universal Entry Point

> **This file is the tool-agnostic entry point for any AI assistant working in this repository.**
> Read this first, then follow the pointers to your tool-specific configuration.

## Project Metadata

See `.github/template-config.json` for machine-readable project configuration (language, framework, database, features, etc.). Until initialized, values are `{{PLACEHOLDER}}` tokens.

## Knowledge Architecture

```
Knowledge lives ONCE → tool-specific files are thin adapters that reference it.
```

| Layer | Location | Content |
|-------|----------|---------|
| **Project standards** | `docs/domains/` | 13 guides: architecture, security, testing, database, logging, error handling, localization, git, GitHub Actions, modern patterns, reusable patterns, documentation |
| **Language guides** | `docs/languages/` | Per-language coding standards (AL, C#, Java, Python, TypeScript) |
| **Knowledge base** | `docs/articles/` | 50+ articles: patterns, workarounds, solutions, guardrails |
| **Active specs** | `docs/specs/pending/` | Feature specifications awaiting implementation |
| **Reference docs** | `docs/reference/` | Technology, domain, architecture, and example references |
| **Session state** | `SESSION_LOG.md` | Cross-session project memory and progress |
| **Agent role defs** | `.github/agents/` | 7 canonical agent definitions (tool-neutral body content) |

## Tool-Specific Entry Points

| AI Tool | Discovery File | Notes |
|---------|---------------|-------|
| **GitHub Copilot** | `.github/copilot-instructions.md` | Auto-loaded by VS Code & CLI. Full 1100+ line ruleset. |
| **Claude Code** | `CLAUDE.md` + `.claude/` | Auto-loaded. Thin pointer + rules/skills/agents. |
| **Cursor** | `.cursorrules` | Create as thin pointer to this file + `docs/domains/` |
| **Windsurf** | `.windsurfrules` | Create as thin pointer to this file + `docs/domains/` |
| **Cline** | `.clinerules` | Create as thin pointer to this file + `docs/domains/` |
| **JetBrains AI** | `.junie/guidelines.md` | Create as thin pointer; also reads copilot-instructions.md |

## Quick Start for Any AI Tool

1. **Read** `.github/template-config.json` for project facts
2. **Read** `docs/domains/` guides relevant to your task
3. **Check** `docs/specs/pending/INDEX.md` for active work
4. **Check** `docs/articles/INDEX.md` for known patterns/solutions
5. **Check** `SESSION_LOG.md` for recent project state
6. **Follow** your tool-specific discovery file for behavioral rules

## Initialization & Updates

| Task | Copilot | Claude Code |
|------|---------|-------------|
| First-time setup | `docs/instructions/AI_INIT.md` | `.claude/AI_INIT.md` |
| Maintenance sync | `docs/instructions/AI_UPDATE.md` | `.claude/AI_UPDATE.md` |

Both populate their respective config files from the same source (`template-config.json`).

## Key Principles

- **Knowledge lives once** — in `docs/` and `docs/domains/`
- **Tool configs are adapters** — thin files that import/reference shared knowledge
- **No duplication** — if you need content in multiple tools, reference it, don't copy it
- **Session state is shared** — all tools read/write `SESSION_LOG.md`
