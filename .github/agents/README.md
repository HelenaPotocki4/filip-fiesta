# Project Copilot Agents

This folder contains specialized GitHub Copilot agent definitions for your project.

**📋 Note**: These agents read project-specific configuration (name, tech stack, etc.) from the CONFIGURATION section at the top of `.github/copilot-instructions.md`.

## Available Agents

### 🔨 Developer Agent
**File**: [developer-agent.md](developer-agent.md)  
**Role**: Implementation and coding  
**Use when**: Implementing features, fixing bugs, writing code

**Usage**:
```
@workspace Act as Project Developer agent from .github/agents/developer-agent.md

Implement [feature name] from docs/specs/pending/[SPEC_FILE].md
```

### ✅ Reviewer Agent
**File**: [reviewer-agent.md](reviewer-agent.md)  
**Role**: Code review and specification creation  
**Use when**: Creating specifications, reviewing code, validating architecture

**Usage**:
```
@workspace Act as Project Reviewer agent from .github/agents/reviewer-agent.md

Review the changes in [file path] for code quality and security
```

### 🌍 Localization Agent
**File**: [localization-agent.md](localization-agent.md)  
**Role**: Translation management and internationalization  
**Use when**: Adding languages, managing translations, reviewing localization

**Usage**:
```
@workspace Act as Project Localization agent from .github/agents/localization-agent.md

Add German language support and validate all strings use localization functions
```

### 📖 Manual Writer Agent
**File**: [manual-writer-agent.md](manual-writer-agent.md)  
**Role**: Creating beginner-friendly user manuals  
**Use when**: Writing user documentation, creating step-by-step guides for non-technical users

**Usage**:
```
@workspace Act as Project Manual Writer agent from .github/agents/manual-writer-agent.md

Create a user manual for [feature name] that explains how to use it step-by-step
```

### 📝 Spec Writer Agent
**File**: [spec-writer-agent.md](spec-writer-agent.md)  
**Role**: Creating technical feature specifications  
**Use when**: Planning new features, documenting requirements, designing database schemas

**Usage**:
```
@workspace Act as {{PROJECT_NAME}} Spec Writer agent from .github/agents/spec-writer-agent.md

Create a specification for [feature name]
```

### ⚙️ Workflow Agent
**File**: [workflow-agent.md](workflow-agent.md)  
**Role**: GitHub Actions workflows and CI/CD pipeline management  
**Use when**: Creating workflows, debugging Actions, handling permissions, optimizing CI/CD

**Usage**:
```
@workspace Act as {{PROJECT_NAME}} Workflow agent from .github/agents/workflow-agent.md

Fix workflow permissions issue in [workflow file]
```

### 🔎 Researcher Agent
**File**: [researcher-agent.md](researcher-agent.md)  
**Role**: Deep research workflow and structured synthesis  
**Use when**: Running multi-source research, clarifying ambiguous prompts, producing citation-backed reports

**Usage**:
```
@workspace Act as Project Researcher agent from .github/agents/researcher-agent.md

Research [topic] with explicit citations and a structured report.
```

### 🔍 Article Auditor Agent
**File**: [article-auditor-agent.md](article-auditor-agent.md)  
**Role**: Content-level KB article quality review  
**Use when**: Reviewing an article or directory for thin content, doc_type compliance, or duplicate coverage

**Usage**:
```
@workspace Act as Project Article Auditor agent from .github/agents/article-auditor-agent.md

Audit docs/articles/al/ for content quality and doc_type compliance
```

### ✍️ Article Writer Agent
**File**: [article-writer-agent.md](article-writer-agent.md)  
**Role**: Creating new KB articles from topic + doc_type  
**Use when**: Adding a new article to `docs/articles/`

**Usage**:
```
@workspace Act as Project Article Writer agent from .github/agents/article-writer-agent.md

Write a new Teachable Moment article on topic: "AL posting routine errors"
```

## How to Use

Custom agents in `.github/agents/` are automatically available to Copilot CLI and VS Code Copilot.

### Copilot CLI (terminal)

```bash
# Interactive agent picker — lists all available agents
/agent

# Reference the agent by name in your prompt
Use the developer agent to implement the feature in docs/specs/pending/FEATURE_X_SPEC.md

# Specify at startup
copilot --agent=developer-agent --prompt "Implement the feature"
```

### VS Code Copilot Chat

Select the agent from the agent dropdown in the Copilot Chat panel, or reference it in
a prompt:

```
Use the reviewer agent to review the changes in src/services/user_service.py
```

### Quick Reference

| Agent | Copilot CLI flag | Task |
|-------|-----------------|------|
| Developer | `--agent=developer-agent` | Implementation, bug fixes, tests |
| Reviewer | `--agent=reviewer-agent` | Code review, specs, quality checks |
| Spec Writer | `--agent=spec-writer-agent` | Feature specifications, planning |
| Localization | `--agent=localization-agent` | Translations, i18n |
| Manual Writer | `--agent=manual-writer-agent` | User manuals, step-by-step guides |
| Workflow | `--agent=workflow-agent` | GitHub Actions, CI/CD |
| Researcher | `--agent=researcher-agent` | Deep research, synthesis, citation-backed reports |
| Article Auditor | `--agent=article-auditor-agent` | KB article content review, duplicate check |
| Article Writer  | `--agent=article-writer-agent` | Create new KB article |

## Agent Responsibilities

| Task | Agent | File |
|------|-------|------|
| Implement features | Developer | developer-agent.md |
| Fix bugs | Developer | developer-agent.md |
| Write code | Developer | developer-agent.md |
| Create tests | Developer | developer-agent.md |
| Create specifications | Spec Writer | spec-writer-agent.md |
| Design database schemas | Spec Writer | spec-writer-agent.md |
| Document user flows | Spec Writer | spec-writer-agent.md |
| Refresh stale specifications | Spec Writer | spec-writer-agent.md |
| Review code | Reviewer | reviewer-agent.md |
| Validate architecture | Reviewer | reviewer-agent.md |
| Security review | Reviewer | reviewer-agent.md |
| Quality checks | Reviewer | reviewer-agent.md |
| Add new languages | Localization | localization-agent.md |
| Manage translations | Localization | localization-agent.md |
| Review localization | Localization | localization-agent.md |
| Configure regional formats | Localization | localization-agent.md |
| Create user manuals | Manual Writer | manual-writer-agent.md |
| Write step-by-step guides | Manual Writer | manual-writer-agent.md |
| Document for non-technical users | Manual Writer | manual-writer-agent.md |
| Create visual guides | Manual Writer | manual-writer-agent.md |
| Write FAQs | Manual Writer | manual-writer-agent.md |
| Troubleshooting guides | Manual Writer | manual-writer-agent.md |
| Create workflows | Workflow | workflow-agent.md |
| Debug GitHub Actions | Workflow | workflow-agent.md |
| Fix workflow permissions | Workflow | workflow-agent.md |
| Optimize CI/CD pipelines | Workflow | workflow-agent.md |
| Handle git operations in workflows | Workflow | workflow-agent.md |
| Deep multi-source research | Researcher | researcher-agent.md |
| Clarification-first discovery | Researcher | researcher-agent.md |
| Generate cited structured reports | Researcher | researcher-agent.md |
| Review KB article content | Article Auditor | article-auditor-agent.md |
| Check doc_type compliance | Article Auditor | article-auditor-agent.md |
| Detect duplicate articles | Article Auditor | article-auditor-agent.md |
| Create new KB articles    | Article Writer  | article-writer-agent.md |
| Route articles to subdirs | Article Writer  | article-writer-agent.md |

## Pre-Work Checklist (All Agents)

Before any work, agents must:
1. ✅ Read `SESSION_LOG.md` - Check latest session and current state
2. ✅ Check `docs/specs/pending/INDEX.md` - Review planned features
3. ✅ Read relevant specifications before starting

## Session Hygiene (All Agents)

After completing work:
- Update `SESSION_LOG.md` with new entry
- Update `docs/specs/pending/INDEX.md` status
- Archive completed specs to `docs/specs/archive/`
- List all files modified

## Related Documentation

- **Project Instructions**: [.github/copilot-instructions.md](../copilot-instructions.md)
- **Pending Features**: [docs/specs/pending/INDEX.md](../docs/pending-updates/INDEX.md)
- **Session Log**: [SESSION_LOG.md](../SESSION_LOG.md)
- **Architecture**: [docs/development/ARCHITECTURE.md](../docs/development/ARCHITECTURE.md)
- **Knowledge Base**: [docs/articles/INDEX.md](../docs/articles/INDEX.md)

---

## 🎯 Agent Specialization Architecture

### Core Principles

1. **Each agent has a specific expertise domain**
   - Developer: Implementation and coding
   - Reviewer: Specifications and code review
   - Localization: Translation management
   - Manual Writer: User documentation for non-technical users
   - Spec Writer: Technical specifications and planning
   - Workflow: CI/CD and GitHub Actions
   - Researcher: Deep research and citation-backed synthesis

2. **Agents DO NOT call other agents** (delegation is forbidden)
   - Agents are EXECUTORS, not COORDINATORS
   - Only Main Copilot coordinates between agents
   - Prevents infinite recursion and circular delegation

3. **Agents trust their expertise**
   - Make decisions within their domain
   - Don't ask for permission, just do the work
   - Only escalate to user when genuinely blocked

### When to Use Which Agent

#### Implementation Tasks → Developer Agent
- Writing code for new features
- Fixing bugs
- Creating tests
- Database operations
- GUI development

#### Specification Tasks → Spec Writer Agent
- Creating feature specifications
- Designing database schemas
- Planning implementation phases
- Documenting requirements

#### Review Tasks → Reviewer Agent
- Code quality review
- Architecture validation
- Security review
- Creating high-level specifications (when explicitly requested)

#### Translation Tasks → Localization Agent
- Adding new languages
- Managing translation files
- Reviewing localization coverage
- Configuring regional formats

#### Documentation Tasks → Manual Writer Agent
- Creating user manuals for non-technical users
- Step-by-step guides
- FAQ sections
- Troubleshooting guides

#### CI/CD Tasks → Workflow Agent
- Creating GitHub Actions workflows
- Debugging workflow issues
- Fixing permissions problems
- Optimizing CI/CD pipelines

#### KB Article Review → Article Auditor Agent
- Auditing articles for thin content or missing sections
- Checking doc_type compliance (required sections per type)
- Finding duplicate or overlapping coverage before publishing

#### KB Article Creation → Article Writer Agent
- Writing a net-new KB article from scratch
- Do NOT use for user manuals (use Manual Writer Agent instead)

---

## 🔀 Multi-Agent Invocation Patterns

### Method 1: Task Tool (Recommended for Complex Work)

**When to use**: Large implementation (>500 lines), specialized expertise needed, batch processing

**Example**:
```
Use task tool to invoke Developer agent

[AGENT_CHAIN: main]
[INTENT: WORK]

Implement Phase 3 from docs/specs/pending/FEATURE_X_SPEC.md
```

### Method 2: Direct Agent Reference (Recommended for Simple Tasks)

**When to use**: Quick analysis (<5 min), simple edits, decision-making, context-rich tasks

**Copilot CLI**:
```bash
copilot --agent=developer-agent --prompt "Fix validation bug in src/services/user_service.py"
```

**In a running CLI session**:
```
/agent
# Select developer-agent from the picker, then type your prompt
```

### Decision Matrix: Task Tool vs Manual Reference

| Factor | Task Tool | Manual Reference |
|--------|-----------|------------------|
| **Time** | >20 min | <5 min |
| **Complexity** | High (500+ lines) | Low (1-5 lines) |
| **Specialization** | Needed | Not needed |
| **Context** | Self-contained | Already loaded |
| **User waiting** | No | Yes |

### Delegation Guidelines

**When to delegate** (use task tool):
- ✅ Large implementation (>500 lines)
- ✅ Specialized expertise required
- ✅ Batch processing (5+ similar tasks)
- ✅ Parallel exploration (multiple options)
- ✅ Research tasks (complex analysis)

**When NOT to delegate** (do it yourself):
- ❌ Quick analysis (<5 min)
- ❌ Simple edits (1-5 lines)
- ❌ Decision-making (gather info, present to user)
- ❌ Context-rich tasks (you already understand)
- ❌ User questions (use ask_user tool)

**Cost-Benefit Analysis**:
```
Delegation overhead: ~5 minutes (prompt writing + verification)
Break-even point: Task time > 20 minutes

Example:
- 500-line implementation: 2 hours - 5 min = 115 min saved ✅
- 5-line edit: 1 minute - 5 min = -4 min wasted ❌
```

### Verification After Delegation

**Always verify delegated work**:
- [ ] Files created (not just shown in response)?
- [ ] Code compiles/runs?
- [ ] Tests pass?
- [ ] Documentation updated?
- [ ] Matches specification?

**If agent fails**:
1. Review agent output for errors
2. Check if prompt was clear
3. Try refining prompt and delegating again
4. If fails repeatedly, do task yourself or ask user

**Reference**: See `docs/articles/COORDINATOR_AGENT_PATTERNS_COMPREHENSIVE.md` and `docs/articles/MULTI_AGENT_INVOCATION_PATTERNS.md` for complete patterns.
