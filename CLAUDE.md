# {{PROJECT_NAME}} — Claude Code Project Memory

<!-- This file provides Claude Code with essential project context every session.
     For tool-agnostic documentation map, see AI_CONTEXT.md
     For full instructions, see .github/copilot-instructions.md
     Path-scoped rules in .claude/rules/ handle context-specific policies. -->

## Project Overview

- **Name**: {{PROJECT_NAME}}
- **Description**: {{PROJECT_DESCRIPTION}}
- **Language**: {{LANGUAGE}}
- **Framework**: {{FRAMEWORK}}
- **Database**: {{DATABASE}}
- **Architecture**: {{ARCHITECTURE_PATTERN}}

## Quick Commands

<!-- TODO: Replace with your actual build/test/lint commands -->
```bash
# Build
npm run build          # or: dotnet build, go build, cargo build

# Test
npm test               # or: pytest, dotnet test, go test ./...

# Lint
npm run lint           # or: pylint src/, dotnet format --check
```

## Key File Locations

| Purpose | Location |
|---------|----------|
| Full instructions | `.github/copilot-instructions.md` |
| Agent definitions | `.github/agents/` (canonical source) |
| Pending specs | `docs/specs/pending/INDEX.md` |
| Knowledge base | `docs/articles/INDEX.md` |
| Content map | `docs/CONTENT_MAP.md` |
| Session state | `SESSION_LOG.md` |
| Quick notes | `docs/notes/PENDING_NOTES.md` — captured via `/note` |
| User manuals | `docs/manuals/` |
| Archived specs | `docs/specs/archive/` |
| Claude Code init | `.claude/AI_INIT.md` |
| Claude Code update | `.claude/AI_UPDATE.md` |
| Knowledge MCP server | `knowledge-mcp-server/` — start: `start.ps1`; MCP tool rules: `.claude/rules/mcp_tools.md` |

## Default Work Mode

**Before any non-trivial task: scan available specialized tools, read their descriptions, try the best fit first.** Inline tools (Grep, Read, Glob, Edit) are the fallback when no specialized tool fits.

**Enforcement gate**: `.claude/rules/task_assessment.md` — fires at task start and on mid-task complexity escalation. KB lookup guardrail (max 3 per response): `.claude/rules/mcp_tools.md §KB Lookup Guardrail`.

**Knowledge MCP**: KB lookup (patterns, workarounds, teachable moments, HOW_TO guides) — concrete endpoints: `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints`. Server offline → `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`.

## Core Conventions (Always-On)

> **Code quality, security, documentation, testing, and spec rules** live in `.claude/rules/` — those files are the authoritative source. Do not add duplicates here.

### Git Workflow
- **Always create a branch** before making changes (never commit to main)
- Branch types: `feature/`, `spec/`, `fix/`, `refactor/`, `docs/`, `test/`
- Use conventional commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`
- Create PRs via `gh pr create`

### Session Lifecycle
1. **Start**: Read `SESSION_LOG.md` → Check `docs/specs/pending/INDEX.md` → Create branch
2. **During**: Track changes, note issues, follow pre-commit checklist
3. **End**: Update `SESSION_LOG.md` → Commit → Push → Create/update PR

### Branch Before Edit
Before the first `Edit` or `Write` call in any response: run `git branch --show-current`; if on `main`/`master`, create a feature branch first. Gate fires at the edit boundary — not at session start. Full rule: `.claude/rules/branch_before_edit.md`

### Cross-Repo Guard
When a task contains an absolute path pointing outside the current session's git root: STOP and ask which repo is the target before any planning or tool calls. Full rule: `.claude/rules/cross_repo_guard.md`

### Violation Response
When a rule violation is identified (by user or self-detected): stop the current task, do root cause analysis (which rule / why the gate didn't fire / what systemic fix closes the gap), implement the fix before resuming. Acknowledging and continuing is not valid. Full rule: `.claude/rules/violation_response.md`

### When to Stop
If confused, encountering repeated errors, or quality is declining — STOP and ask clarifying questions before continuing.

## Available Agents

| Agent | Purpose | Model |
|-------|---------|-------|
| developer | Implementation, testing, bug fixes | sonnet |
| reviewer | Code review, quality, security | opus |
| spec-writer | Technical specifications, planning | sonnet |
| workflow | GitHub Actions, CI/CD | sonnet |
| researcher | Deep research, multi-source analysis | sonnet |
| localization | Translation management, i18n | haiku |
| manual-writer | User documentation | haiku |
| article-auditor | Content-level KB article review — duplicate check, doc_type compliance, thin-section detection | sonnet |
| article-writer  | Create new KB article from topic + doc_type with routing, template enforcement, duplicate check | sonnet |

### Agent Trigger Conditions

Agents without explicit pipeline triggers are latent — they exist but will not be invoked unless manually called. Use these conditions as the default invocation policy:

| Agent | Fires When |
|-------|-----------|
| reviewer | Before any `gh pr create`; after implementation is complete (even if not opening PR) |
| article-auditor | After writing any new KB article or TM — always; `/process-article` fires this automatically |
| article-writer | When user requests a new KB article — do not write inline; use the agent |
| developer | When a spec exists and the implementation is delegatable (>20 min / >500 lines) |
| manual-writer | When user requests a doc in `docs/manuals/` — not inline |
| spec-writer | When a discussion concludes and a spec is needed — use the agent, do not write inline |

Agents not listed (workflow, researcher, localization) fire on explicit user request only.

**Plan agent vs. plan mode**: Use plan mode (`/plan`, Shift+Tab) when the plan needs session context — investigation you've already done. Use the Plan agent when you need an independent, unbiased breakdown with no author perspective.

## Available Skills (Slash Commands)

| Skill | When to Use |
|-------|-------------|
| `/discussion <topic>` | **Start here for any non-trivial feature.** Free-form discussion with the user about the problem before any planning or code. No predefined answers — the user steers. |
| `/create-spec` | Write a feature specification after discussion is complete |
| `/review` | Explicit skill command — runs the workflow pipeline regardless of PR content. For implicit review requests ("run a reviewer", "review the changes"), follow `.claude/rules/review_mode_selection.md`: pure-doc PRs → inline, code PRs → workflow. |
| `/pre-commit` | Run pre-commit validation before committing |
| `/initialize` | Initialize Claude Code session for a new project |
| `/shutdown` | Close session with documentation updates |
| `/housekeeping` | Audit and clean up repo state — git, version files, pending specs, stale notes, worktrees |
| `/note [text]` | Quick-capture a thought, idea, or pending topic to `docs/notes/PENDING_NOTES.md` |
| `/clarify` | Force a real stop mid-task — drops current work and fully engages your question or correction |
| `/process-article` | After writing a new KB article or TM — audit, fix, implement, cross-link, index, commit in one pass |

## Project-Specific Notes

<!-- TODO: Add project-specific context after initialization -->
<!-- Examples:
- Main entry point: src/main.py
- Database migrations: alembic/
- API docs: http://localhost:8000/docs
- Key environment variables: DATABASE_URL, SECRET_KEY
-->

## Session Management Tips

| Command | When to Use |
|---------|-------------|
| `/compact` | Context getting large — summarize and continue |
| `/compact [topic]` | Compact but preserve specific topic context |
| `/clear` | Start fresh (project memory stays) |
| `/plan` | Read-only mode to explore before executing |
| `/diff` | Review uncommitted changes |
| `/cost` | Check token usage this session |

**Key shortcuts**: `Shift+Tab` cycles mode (default → acceptEdits → plan) • `Esc Esc` opens rewind menu • `@path` references files inline

**Reference**: [Claude Code Cheatsheet](https://support.claude.com/en/articles/14553413-claude-code-cheatsheet)
