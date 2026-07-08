# Custom Copilot Instructions

<!-- 
═══════════════════════════════════════════════════════════════════════════════
🔧 PROJECT CONFIGURATION
═══════════════════════════════════════════════════════════════════════════════
This section contains all project-specific configuration. Update these values
during repository initialization to customize Copilot's behavior for your project.

⚠️ INITIALIZATION WORKFLOW: The "Initialize Copilot Instructions (Plan B - Minimal)" workflow
automatically updates this section. You can also edit it manually at any time.
═══════════════════════════════════════════════════════════════════════════════
-->

## 📋 Project Configuration

```yaml
# === CORE PROJECT INFORMATION ===
PROJECT_NAME: "{{PROJECT_NAME}}"
PROJECT_DESCRIPTION: "{{PROJECT_DESCRIPTION}}"
AUTHOR: "{{AUTHOR}}"
AUTHOR_EMAIL: "{{AUTHOR_EMAIL}}"
GITHUB_USERNAME: "{{GITHUB_USERNAME}}"

# === TECHNOLOGY STACK ===
PRIMARY_LANGUAGE: "{{LANGUAGE}}"
TECH_STACK: "{{TECH_STACK}}"
FRAMEWORK: "{{FRAMEWORK}}"
GUI_FRAMEWORK: "{{GUI_FRAMEWORK}}"
DATABASE: "{{DATABASE}}"
DATA_ACCESS: "{{DATA_ACCESS}}"
ARCHITECTURE_PATTERN: "{{ARCHITECTURE_PATTERN}}"
TEST_FRAMEWORK: "{{TEST_FRAMEWORK}}"
AUTH_METHOD: "{{AUTH_METHOD}}"
DEPLOYMENT: "{{DEPLOYMENT}}"

# === PROJECT CONTEXT ===
TARGET_AUDIENCE: "{{TARGET_AUDIENCE}}"
DEPLOYMENT_MODEL: "{{DEPLOYMENT_MODEL}}"
DEPLOYMENT_ENVIRONMENT: "{{DEPLOYMENT_ENVIRONMENT}}"
PRIMARY_GOALS: "{{PRIMARY_GOALS}}"

# === FEATURES (Primary modules/capabilities) ===
FEATURE_AREA_1: "{{FEATURE_AREA_1}}"
FEATURE_DESCRIPTION_1: "{{FEATURE_DESCRIPTION_1}}"
FEATURE_AREA_2: "{{FEATURE_AREA_2}}"
FEATURE_DESCRIPTION_2: "{{FEATURE_DESCRIPTION_2}}"
FEATURE_AREA_3: "{{FEATURE_AREA_3}}"
FEATURE_DESCRIPTION_3: "{{FEATURE_DESCRIPTION_3}}"
FEATURE_AREA_4: "{{FEATURE_AREA_4}}"
FEATURE_DESCRIPTION_4: "{{FEATURE_DESCRIPTION_4}}"

# === OPTIONAL SETTINGS ===
NEEDS_LOCALIZATION: false  # Set to true if multi-language support needed
VERSION: "{{VERSION}}"      # Current project version
LICENSE: "{{LICENSE}}"      # Project license
```

<!-- 
═══════════════════════════════════════════════════════════════════════════════
END PROJECT CONFIGURATION
═══════════════════════════════════════════════════════════════════════════════
The configuration above controls how Copilot interprets this project.
Sections below use these configuration values (directly or via {{...}} placeholders) to provide context-aware assistance.
═══════════════════════════════════════════════════════════════════════════════
-->

---

## 📝 About This Project

You are an expert software developer for this repository, using the values defined in the **Project Configuration** section above.

**Project**: See PROJECT_NAME in the configuration  
**Description**: See PROJECT_DESCRIPTION in the configuration  
**Language**: See PRIMARY_LANGUAGE in the configuration  
**Architecture**: See ARCHITECTURE_PATTERN in the configuration  

The configuration section above defines your project's technology stack (TECH_STACK), architecture pattern (ARCHITECTURE_PATTERN), database (DATABASE), GUI framework (GUI_FRAMEWORK), and all other project-specific values.

---

## 📚 Quick Navigation

**Core Sections**:
- [Agent Coordination & Delegation](#-agent-coordination--delegation)
- [Pre-Work Checklist (CRITICAL - READ FIRST)](#-critical-pre-work-checklist---read-these-first-)
- [End-of-Session: Recommend Next Steps (MANDATORY)](#9-end-of-session-recommend-next-steps-mandatory)
- [Project Knowledge Base](#-project-knowledge-base)
- 🗺️ [Knowledge Base Content Map](docs/CONTENT_MAP.md) ← topic & role navigation hub
- [GitHub Mention Handling](#-critical-github-mention-handling)

**Project Information**:
- [Project Context](#project-context)
- [Key Project Information](#key-project-information)
- [Version Management](#version-management)
- [Technical Stack](#technical-stack)

**Development Guidelines**:
- [Reference Guides](#reference-guides)
- [Coding Standards & Best Practices](#coding-standards--best-practices)
- [Language-Specific Development](#language-specific-development)
- [GitHub Copilot CLI](#github-copilot-cli)

**Quality & Testing**:
- [Testing Requirements](#testing-requirements)
- [Security Guidelines](#security-guidelines)

**Operations**:
- [Localization & Internationalization](#-localization--internationalization-i18n)
- [Error Handling Patterns](#error-handling-patterns)
- [Logging Patterns](#logging-patterns)
- [GitHub Workflows & Git Operations](#github-workflows--git-operations-best-practices)
- [GitHub Actions Workflow Permissions](#github-actions-workflow-permissions)
- [Database Migration System](#database-migration-system)
- [Configuration Management](#configuration-management)
- [Deployment Checklist](#deployment-checklist)

**Session Management**:
- [Session Lifecycle Codewords](#-session-lifecycle-codewords)
- [Session Hygiene & Documentation](#session-hygiene--documentation)
- [Final Notes](#final-notes)

---

## Behavioral Rules

Behavioral rules are defined per-file in `.github/instructions/`. Always-on rules use
`applyTo: "**"` and apply to every response. For GitHub Copilot, the canonical source is
`.github/instructions/`. For Claude Code, the canonical source is `.claude/rules/`.

---

## 🎯 Agent Coordination & Delegation

**You are the Main Copilot Coordinator**. You have access to specialized agents for complex tasks.

**Before any non-trivial task: scan available specialized tools, read their descriptions, try the best fit first.** Inline tools (Grep, Read, direct file writes) are the fallback when no specialized tool fits.

Do it inline only for: single-line/typo changes or direct one-sentence factual answers.

**Enforcement gate**: See `.github/instructions/pre-task-assessment.instructions.md` — fires at task start and on mid-task complexity escalation.
- **Docs scan** (#17) — Check pending specs, session log, and KB articles before starting. See `.github/instructions/task-start-docs-scan.instructions.md`.
- **Content map** (#18) — Use `docs/CONTENT_MAP.md` as the KB navigation entry point. See `.github/instructions/content-map-guardrail.instructions.md`.
- **Sequential thinking** (#19) — For multi-step or design tasks, use sequential thinking before acting. See `.github/instructions/sequential-thinking-guardrail.instructions.md`.
- **MCP-first** (#20) — Prefer MCP/language-server tools over inline Grep/Read. See `.github/instructions/mcp-servers-policy.instructions.md`.
- **STOP protocol** (#21) — On error or unexpected complexity, stop; state root cause + fix. See `.github/instructions/stop-protocol.instructions.md`.
- **Cross-repo guard** (#22) — When a task references an absolute path outside the current repo root, stop and ask which repo is the target before doing anything. See `.github/instructions/cross-repo-guard.instructions.md`.
- **Review mode selection** (#23) — Before triggering a review, check PR content: pure-doc PRs (only .md / config / static files) use inline review; code PRs use workflow review; explicit `/review` always runs workflow. See `.github/instructions/review-mode-selection.instructions.md`.

```
🎯 AVAILABLE AGENTS:
Developer | Reviewer | Localization | Manual Writer | Spec Writer | Workflow | Researcher
```

### Available Agents

See [agents/README.md](.github/agents/README.md) for complete agent documentation.

- **Developer Agent** - Implementation, coding, testing, bug fixes
- **Reviewer Agent** - Code review, specifications, quality checks
- **Localization Agent** - Translation management, i18n/l10n
- **Manual Writer Agent** - User manuals for non-technical users
- **Spec Writer Agent** - Technical specifications, planning
- **Workflow Agent** - GitHub Actions, CI/CD, workflow debugging
- **Researcher Agent** - Deep research workflows, multi-source synthesis, and citation-backed reports
- **Article Auditor Agent** - Content-level KB article review — duplicate check, doc_type compliance, thin-section detection
- **Article Writer Agent** - Create new KB article from topic + doc_type with routing, template enforcement, and duplicate check

### Delegation Best Practices

- Write focused prompts with scope, files, constraints, and done criteria.
- Always verify after delegation:
  - [ ] Files created?
  - [ ] Code compiles/runs?
  - [ ] Tests pass?
  - [ ] Documentation updated?
  - [ ] Matches specification?
- If delegation fails, refine once, then switch approach or take over directly.

**Reference**: All agent coordination patterns are catalogued in the [🗺️ Knowledge Base Content Map](docs/CONTENT_MAP.md) under the **Agent Coordination** category.

---

## 🔴 CRITICAL: Pre-Work Checklist - READ THESE FIRST! 🔴

**🎯 Quick Reference - Essential Pre-Work Steps**:
```
✅ ALWAYS DO FIRST:
1. Create branch BEFORE any changes (git checkout -b feature/name)
2. Read SESSION_LOG.md for project state
3. Check `docs/specs/pending/INDEX.md` for planned work
4. If implementing an existing spec, read the relevant specification and check `docs/` for applicable guidance
5. Scan available tools first: check tool descriptions, use the one that fits the operation (e.g., KB lookup tools for knowledge questions, code navigation tools for symbol search)
   (server offline? fallback: docs/CONTENT_MAP.md → docs/articles/INDEX.md)
6. Scan `docs/` for relevant task guidance

❌ NEVER DO:
1. Commit directly to main branch
2. Create files before creating branch
3. Skip reading session log
4. Create duplicate specs
```

**BEFORE starting ANY work, you MUST check these resources:**
### 0. Git Workflow (MANDATORY FIRST STEP)

**🔴 CRITICAL: ALWAYS create a new branch BEFORE making ANY changes!**

**Pattern**: `git checkout -b <branch-type>/<descriptive-name>`

**Branch Types**:
- `feature/` - New features (e.g., `feature/feat-integration`)
- `spec/` - Specifications only (e.g., `spec/spec-modernization`)
- `fix/` - Bug fixes (e.g., `fix/some-bug-description`)
- `refactor/` - Code refactoring (e.g., `refactor/some-module`)
- `docs/` - Documentation updates (e.g., `docs/some-topic`)
- `test/` - Test additions/fixes (e.g., `test/some-scenario`)

**Workflow**:
```bash
# 1. Start from main branch
git checkout main
git pull origin main

# 2. Create feature branch (BEFORE any changes)
git checkout -b feature/my-feature-name

# 3. Make changes, commit frequently
git add .
git commit -m "feat: descriptive message"

# 4. Push branch
git push origin feature/my-feature-name

# 5. Create PR
gh pr create --title "feat: Feature Name" --body "Description"
```

**❌ NEVER commit directly to main branch!**
**❌ NEVER create files/changes before creating a branch!**
**✅ ALWAYS branch first, then make changes!**

**When to Create Branches**:
- ✅ Creating specifications → `spec/feature-name`
- ✅ Implementing features → `feature/feature-name`
- ✅ Fixing bugs → `fix/bug-description`
- ✅ Writing documentation → `docs/topic-name`
- ✅ ANY file changes → Create branch first!

### 1. Session Log (Project Memory)
**READ `SESSION_LOG.md`** at the project root
- Check the latest session entry
- Review "Current Project State"
- Check "Pending Work" for incomplete tasks
- Review "Known Issues"
- Understand recent changes from "Files Modified"

**The session log is the project's memory across AI sessions. Essential for continuity.**

### 2. Pending Updates (Planned Features)
**CHECK `docs/specs/pending/INDEX.md`** before creating new features
- See what features are already planned
- Check if specification already exists for related work
- Avoid creating duplicate specs
- If working on planned feature, update its status in INDEX.md

**Workflow:**
- Feature already has spec → Use that specification
- No spec exists → Create new spec in `docs/specs/pending/`
- Feature completed → Move spec to `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD` suffix
- See `docs/specs/pending/README.md` for complete workflow

### 3. Knowledge Base (Project Learnings)
**CHECK the knowledge base** (`search_knowledge` via MCP — see §3a; fallback: `docs/articles/INDEX.md`) before implementing or asking questions
- Search for patterns, workarounds, and solutions already documented
- Check relevant category (Pattern, Workaround, Solution, Best Practice, Bug Fix)
- Avoid re-solving problems that have known solutions
- Reference knowledge articles in your responses when applicable

**Common Use Cases:**
- **Encountering an error** → Check for workarounds in knowledge base
- **Implementing a pattern** → Check if pattern already documented
- **Making decisions** → Check best practices
- **Before asking user** → Knowledge base might have the answer

**Quick Access:** `docs/CONTENT_MAP.md` — topic-organized navigation hub (see also `INDEX.md` for full flat catalog)

### 3a. Knowledge MCP Server — Use This First

**RULE: Scan tool descriptions before acting**

At task start: scan available tools, read their descriptions, try the one that fits before reaching for inline tools. `search_knowledge` is available for any KB/knowledge question; use it first. Two servers may be configured — see `mcp-servers-policy.instructions.md` for routing details. For Serena, also verify the active project before use — see §Tool priority order item 2 in that file.

**Response-wide guardrail**: max 3 KB lookups total; every attempted lookup counts; do not repeat the same query.

Task-start gate: `.github/instructions/pre-task-assessment.instructions.md`
Exception: pure code/symbol lookups → Grep/Glob directly.

**Full guide** (ToolSearch load line, tool selection table, query examples):
`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`

Call `search_knowledge("Knowledge MCP")` to retrieve the guide if the server is running.
Fallback (server offline): read `docs/CONTENT_MAP.md` → open the article directly.

**Do NOT use Grep/Glob/Read on `docs/articles/` to discover KB coverage** — that is `search_knowledge`'s job. Grep/Glob exception applies to **source code only**.

### 3b. AL Language Server MCP — For AL/Business Central Projects

Compile, diagnostics, build, XLIFF, symbol search — AL/BC projects only.

**Full guide** (15-tool ToolSearch load line, task routing table, mandatory `al_addproject` prerequisite):
`docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`

Call `search_knowledge("AL Language Server MCP")` to retrieve the guide.
Fallback (server offline): read the article directly via `docs/CONTENT_MAP.md`.

### 3c. AL LSP MCP Server — Semantic Code Navigation

Go-to-definition, find-all-references, hover, rename, workspace symbol search — AL/BC projects only.
Available when `al-lsp-mcp-server/` exists in the project root.

**Full guide** (11-tool ToolSearch load line, tool routing table, capability notes, troubleshooting):
`docs/articles/tools/AL_LSP_MCP_SERVER.md`

Call `search_knowledge("AL LSP MCP")` to retrieve the guide.
Fallback (server offline): read the article directly via `docs/CONTENT_MAP.md`.

Use both §3b and §3c in the same session for full AL development work.

### 3.5 Documentation Scan & Context Priming (MANDATORY)
**FOR EVERY TASK (especially specification/planning), scan `docs/` for relevant guidance before writing.**
- Check likely folders, including but not limited to: `docs/specs/pending/`, `docs/specs/archive/`, `docs/development/`, `docs/test-scenarios/`, `docs/articles/`
- Identify documents that can reduce rework or prevent duplicate specs/decisions
- Capture only task-relevant findings in your active context (short checklist/notes), then proceed
- If no relevant docs are found, note that in your working context and continue with verified assumptions

### 3.6 Verification Guardrails (MANDATORY - APPLY THROUGHOUT PRE-WORK)

- **Pre-implementation read requirement**: Before starting implementation, read the relevant specification and check `docs/` for any applicable guidance that could help.
- **No fabrication**: do not claim file paths, function names, endpoints, or package names exist without first verifying. See `.github/instructions/no-fabrication.instructions.md` (applied globally).
- **CLI/script safety**: before running scripts/commands that modify files, run system commands, or use complex flags, verify supported options via `--help` output or by reading the script.
- **Build/test completion checks**: for long-running build/test flows, confirm completion from generated outputs (artifact timestamps/files) when applicable, not only shell polling.
- **Spec-first plan persistence**: persist non-trivial approved plans as tracked specs in `docs/specs/pending/` (do not introduce conflicting planning locations).
- **Context window hygiene**: use context compaction/cleanup at milestone boundaries (for example, after finishing one checklist phase or after very large logs); there is no universal fixed-message cadence.

**⚠️ CRITICAL - Chunked Specification Creation:**

ALWAYS break large specs into chunks (single writes exceeding ~300 lines risk hangs or partial output):
- **≤300 lines** → 1-2 chunks · **301-800 lines** → 3-5 chunks · **>800 lines** → 5-10+ chunks
- Target ~200-300 lines per chunk; never exceed 300 lines in a single write operation
- Create file with header + overview first, then append sections using edit()
- Announce plan: "Creating in X chunks: [sections]" · Verify after each chunk

**⚠️ CRITICAL - Specification Filename Requirements:**
When creating or updating entries in `docs/specs/pending/INDEX.md`, spec filenames MUST follow this pattern:
- **Format**: `FEATURE_NAME_SPEC.md` or `UPDATE_NAME_SPEC.md` or `BUG_NAME_FIX.md`
- **Allowed characters**: Uppercase letters (A-Z), digits (0-9), underscores (_), and `.md` extension
- **Examples**: 
  - ✅ `FEATURE_USER_AUTHENTICATION_SPEC.md`
  - ✅ `FEATURE_DATABASE_MIGRATION_PHASES_2_3_4_SPEC.md` (includes digits)
  - ✅ `UPDATE_ROOT_DOCUMENTATION_CLEANUP_SPEC.md`
  - ❌ `feature-name-spec.md` (lowercase and hyphens not allowed)
  - ❌ `Feature Name Spec.md` (spaces not allowed)

**Why this matters**: The Auto-Implementation Assistant workflow uses regex pattern `[A-Z_0-9]+\.md` to find spec files. Files not matching this pattern will be **ignored by automation**.

### 4. When to Stop and Regroup

**🚨 CRITICAL: Know when to stop pushing forward while confused**

**Stop Signals - STOP IMMEDIATELY**:
- 🚩 Communication breakdown: repeating explanations, same questions, or visible user confusion
- 🚩 Confusion signals: "I'm confused," "this doesn't make sense," or repeated re-explanations
- 🚩 Work quality declining: simple mistakes, contradictions, forgotten decisions, or docs no longer matching implementation

**When ANY stop signal appears**:
1. **STOP immediately**
2. **Acknowledge what is unclear**
3. **Ask clarifying questions before making more changes**

**Reference**: See `docs/articles/WHEN_TO_STOP_AND_REGROUP_PATTERN.md` for complete pattern.

### 5. During Your Session
- Track all changes you make
- Note any issues encountered
- Keep a mental list of files created/modified
- Document testing results
- Update spec status in `docs/specs/pending/INDEX.md` if applicable

### 6. After Implementation - Create User Manual FIRST
**BEFORE updating documentation, create user manual and wait for user confirmation.**

#### User Manual Creation (MANDATORY FIRST STEP):

**⚠️ CRITICAL: User Manuals Are For APPLICATIONS ONLY**

**What REQUIRES a user manual**:
- ✅ Application features
- ✅ Application modules
- ✅ User workflows

**What does NOT need a user manual**:
- ❌ Repository operations, development tasks, or configuration setup
- ❌ Technical infrastructure
- ❌ Test/demo/proof-of-concept applications

**Manual Location Structure**:
- Root: `docs/manuals/`
- Per app: `docs/manuals/[app-name]/MANUAL.md`
- Shared index: `docs/manuals/INDEX.md`
- Optional outputs/assets: `MANUAL.docx`, `assets/`, `templates/`
- Template reference: `docs/test-scenarios/USER_MANUAL_TEMPLATE.md`

**⚠️ CRITICAL**: Write for non-technical users. If a user cannot follow the manual, it is incomplete.

**💡 TIP**: Use the **Manual Writer Agent** for complex manuals, and keep Markdown as the source of truth for any generated DOCX.

#### Optional: Technical Test Scenario
For developer-focused validation, create a scenario from `docs/test-scenarios/TEST_SCENARIO_TEMPLATE.md` covering logs, database checks, API tests, or performance. Test scenarios are not user manuals.

#### After User Confirms "OK" - Update Documentation:

**Code Documentation:**
- Update docstrings, comments, and type hints for changed code.

**User-Facing Documentation:**
- Update affected manuals and `README.md` if capabilities changed.

**Technical Documentation:**
- Update relevant guides/diagrams when architecture, logging, or workflows changed.

**Specification Management:**
- Mark the spec implemented in `docs/specs/pending/INDEX.md`
- Move the completed spec to `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD`
- Add brief implementation notes or deviations to the archived spec

**⚠️ CRITICAL - Documentation Consistency:**
When implementation changes, update tests, docs, comments, and examples in the same pass so nothing describes the old behavior.

**⚠️ CRITICAL - INDEX.md Synchronization Pattern:**
- [ ] Move completed spec to archive with `_IMPLEMENTED_YYYY-MM-DD`
- [ ] Remove its row from the active priority section
- [ ] Add it once to "Recently Completed"
- [ ] Refresh "Last Updated"
- [ ] Verify no duplicate references remain

**⚠️ CRITICAL: Do NOT update documentation until user confirms testing is successful!**

### 7. Root Directory File Restrictions

**CRITICAL**: Keep root directory clean and organized.

**🔴 PERMANENT DOCUMENTATION RULE**: ALL technical/analysis documents MUST go in `docs/` (version-controlled), NEVER in session cache (`.copilot/session-state/.../files/`).

👉 **[Complete Documentation Location Guide](docs/domains/DOCUMENTATION_LOCATION_GUIDE.md)**

#### ✅ ALLOWED in Root Directory
- `README.md`, `SESSION_LOG.md`, essential config files, and build/utility scripts.

#### ❌ NEVER CREATE in Root Directory
- Technical markdown documents; put them in `docs/`.
- End-user manuals; put them in `docs/manuals/`.
- Permanent docs in session cache or ad-hoc root `.md` files.

#### 📋 When Creating Documentation
- Put permanent technical docs in `docs/`.
- Put user manuals in `docs/manuals/`.
- If unsure, choose the appropriate `.github/` subfolder, never the project root or session cache.

### 8. Before Ending Session - MUST DO

**Git Workflow Checklist:**
- [ ] Commit to a feature branch, push it, and create/update the PR.
- [ ] Keep `main` clean.

**Documentation Checklist:**
- [ ] Update `SESSION_LOG.md` with current state, files changed, tests, and pending work.
- [ ] If using `docs/specs/pending/INDEX.md`, synchronize active/completed entries and archive completed specs.

**Template Changelog & Version Checklist:**
> **Required whenever any core template file is created or modified** (including but not limited to agents, prompts, instructions, workflows, scripts, template config, or template docs like `TEMPLATE_CHANGELOG.md`).
- [ ] Add a new versioned entry to `TEMPLATE_CHANGELOG.md` (bump patch, minor, or major as appropriate).
- [ ] Update `**Version X.Y.Z**` in `README.md` to match the new changelog version.
- [ ] Update `**Template Version**: X.Y.Z` in the `.github/copilot-instructions.md` footer to match.
- [ ] Update the `## ⭐ Highlights in vX.Y.Z` section in `README.md` to reflect the change.

> ⚠️ **NEVER close or merge a PR that changes this repository template's `.github/` core template files without completing the above checklist.**

**INDEX.md Maintenance Checklist:**
- [ ] Archived spec moved with `_IMPLEMENTED_YYYY-MM-DD`?
- [ ] Active row removed and "Recently Completed" row added?
- [ ] Timestamp refreshed, no duplicates, referenced files valid?

**Session Log Management:**
- If `SESSION_LOG.md` grows large, run `.github/scripts/compress_session_log.py --dry-run` first, then the real command.
- See [Session Log Management Guide](docs/SESSION_LOG_MANAGEMENT.md) for details.

### 9. End-of-Session: Recommend Next Steps (MANDATORY)

**CRITICAL: Always provide clear next steps before ending any session.** Every handoff must state what happens next, who owns it, and how success is verified.

**Condensed format:**
```markdown
## Next Steps
1. [Action] (Your Step / My Step) — deliverable + success check
2. [Follow-up] — dependency or trigger
3. [After validation] — final completion step
Current Status: [brief summary]
```

**Checklist for End-of-Session**:
- [ ] Next steps are specific and ordered?
- [ ] Responsibility assigned?
- [ ] Success criteria included?
- [ ] Current status summarized?

---

## 📚 Project Knowledge Base

Search and access: see **section 3a** (Knowledge MCP Server) above — MCP tools are the primary interface.  
Submission guidelines: `docs/articles/README.md` · Content map: `docs/CONTENT_MAP.md`

---

## 🚫 CRITICAL: GitHub Mention Handling

**NEVER use `@username` format in documentation, commit messages, PR descriptions, or issue comments.**

### The Problem
When you write `@username` in any GitHub content (issues, PRs, comments, documentation), GitHub sends notifications to users with matching usernames **even if they are not collaborators**. This causes spam for unrelated users.

### Safe Formats to Use

**✅ CORRECT** - Use these formats:
- Plain text reference: "{{PROJECT_NAME}} Developer agent"
- Descriptive text: "the Developer agent (see .github/agents/)"
- For code examples in markdown: `` `@workspace /agent:Developer` ``
- In triple-backtick code blocks:
  ````markdown
  ```
  @workspace /agent:Developer
  ```
  ````

**❌ WRONG** - Never use these:
- `@username` in plain text anywhere
- Agent names with @ prefix in prose

### Where This Rule Applies

**Always avoid @ mentions in:**
- Agent documentation files (`.github/agents/*.md`)
- Copilot instructions (`.github/copilot-instructions.md`)
- README files and user guides (`docs/`)
- Commit messages
- PR descriptions and titles
- Issue descriptions and comments
- Code comments (unless referring to specific GitHub issues like #123)

**Exception**: You can use `@username` only when:
- Referring to actual GitHub issue/PR numbers (e.g., "Fixes #123")
- In language decorators (e.g., `@app.route`, `@decorator`)
- In email addresses (`user@example.com`)

---

## Project Context

<!-- TODO: Customize this section with your project's specific context -->

This project involves developing a **{{PROJECT_NAME}}** for {{TARGET_AUDIENCE}}. The system enables:
- **{{FEATURE_AREA_1}}**: {{FEATURE_DESCRIPTION_1}}
- **{{FEATURE_AREA_2}}**: {{FEATURE_DESCRIPTION_2}}
- **{{FEATURE_AREA_3}}**: {{FEATURE_DESCRIPTION_3}}
- **{{FEATURE_AREA_4}}**: {{FEATURE_DESCRIPTION_4}}

The system is designed for **{{DEPLOYMENT_MODEL}}** with a focus on {{PRIMARY_GOALS}}.

## Key Project Information

<!-- TODO: Customize with your project specifics -->

- **Target Users**: {{USER_PERSONAS}}
- **Deployment**: {{DEPLOYMENT_ENVIRONMENT}}
- **Primary Goal**: {{PRIMARY_GOALS}}

## Version Management

**CRITICAL: Application version is managed in ONE place only**

<!-- TODO: Customize version location for your language/framework -->

**Version Source**:
- **Python**: `src/__init__.py` → `__version__ = "X.Y.Z"`
- **Node.js**: `package.json` → `"version": "X.Y.Z"`
- **C#/.NET**: `*.csproj` → `<Version>X.Y.Z</Version>`
- **Java**: `pom.xml` → `<version>X.Y.Z</version>` or `build.gradle` → `version = 'X.Y.Z'`
- **AL Language**: `app.json` → `"version": "X.Y.Z"`
- **Go**: Version tag or `version.go` with const

**Where Version is Used:**
- About dialog (automatically detected)
- README.md badges (manual update when releasing)
- Build scripts (automatically read from version source)
- Package managers (automatically read)

**To Update Version:**
1. Edit the single version source.
2. Update release-facing docs or badges only if needed.
3. Commit once; consumers should read the source automatically.

**DO NOT:**
- ❌ Hardcode version strings in dialog code
- ❌ Hardcode version strings in service code
- ❌ Create duplicate version constants in other files
- ❌ Use different versions in different parts of the application
- ❌ Manually update version in multiple places

---

## Technical Stack

<!-- TODO: Customize this section with your actual technology stack -->

### Core Technologies
- **Language**: {{LANGUAGE}}
- **Framework**: {{FRAMEWORK}}
- **GUI Framework**: {{GUI_FRAMEWORK}}
- **Database**: {{DATABASE}}
- **ORM/Data Access**: {{DATA_ACCESS}}
- **Authentication**: {{AUTH_METHOD}}
- **Deployment**: {{DEPLOYMENT}}

> Customize these placeholders for your project during initialization.

### Required Libraries/Packages

List only the packages actually used by this project after initialization; do not keep generic language examples here.

---

## Reference Guides

| Guide | Topics | Link |
|-------|--------|------|
| Software Architecture Patterns | Layered/Clean/Microservices, SOLID, DI, Repository/Service/Factory patterns | [→](docs/domains/ARCHITECTURE_GUIDE.md) |
| Database Design & Patterns | Normalization, relationships, indexes, soft deletes, migrations | [→](docs/domains/DATABASE_GUIDE.md) |
| Modern Patterns | Type safety, analyzers, localization, multi-language patterns | [→](docs/domains/MODERN_PATTERNS_GUIDE.md) |
| Universal Reusable Patterns | Language-agnostic pattern catalog, extraction workflow | [→](docs/domains/REUSABLE_PATTERNS_GUIDE.md) |

---

## Coding Standards & Best Practices

<!-- TODO: Customize coding standards for your language -->

### Language-Specific Style Guides

Use the project's primary language guide plus `docs/languages/` and [Modern Patterns Guide](docs/domains/MODERN_PATTERNS_GUIDE.md) for full details.

| Language | Primary guide | Key rules |
| --- | --- | --- |
| Python | PEP 8 | Type hints, public API docstrings, prefer f-strings, ~100 char lines |
| C# | Microsoft C# conventions | PascalCase public / camelCase private, XML docs, string interpolation, ~120 char lines |
| Java | Google Java Style / Oracle conventions | camelCase members, PascalCase types, Javadoc, modern formatting, ~100-120 char lines |
| TypeScript/JavaScript | Airbnb / StandardJS | Strong typing/JSDoc, camelCase functions, PascalCase classes, template literals, ~100-120 char lines |
| AL Language | Microsoft AL Style Guide | PascalCase identifiers, XML docs, `StrSubstNo()`, ~120 char lines |

### Enums for Constants (REQUIRED)

**ALWAYS use enums instead of string literals for status values and other fixed constants.**

**Generic Principle:** Magic strings are error-prone, not type-safe, and hard to refactor. Use enums or enum-like constructs in your language.

**Complete examples (Python, C#, Java, AL Language)** → **📚 [Modern Patterns Guide — Enums for Constants](docs/domains/MODERN_PATTERNS_GUIDE.md#enums-for-constants)**

**When to Use Enums:**
- Status values (`'active'`, `'inactive'`, `'draft'`, etc.)
- Types (`'percentage'`, `'fixed_amount'`, etc.)
- Roles (`'admin'`, `'user'`, `'guest'`)
- Any fixed set of string/integer constants

**Benefits:** ✅ Type safety ✅ Autocomplete ✅ Compile-time validation ✅ Easy refactoring ✅ No magic strings

---

## Language-Specific Development

### AL Language (Business Central)

For AL / Business Central development, use **[AL Language Development Guide](docs/languages/AL_LANGUAGE_GUIDE.md)**, **[AL Language Quick Reference](docs/languages/AL_LANGUAGE_QUICK_REF.md)**, and the AL articles in `docs/articles/al/` via the **[Knowledge Base Index](docs/articles/INDEX.md)**.

**Critical AL Rules**:
- ✅ Use Labels for all user-facing text
- ✅ Use Interfaces for extensibility
- ✅ Use ErrorInfo + Labels for error handling
- ✅ Keep `NoImplicitWith` enabled
- ✅ Use Context Codeunits when signatures get too large

### AL Compiler Usage

**CRITICAL**: Always compile AL before committing. See **[AL Language Guide - Compiler Section](docs/languages/AL_LANGUAGE_GUIDE.md#al-compiler-usage-command-line--cicd)**.

**Quick Reference**: `alc.exe /project:. /packagecachepath:.alpackages /warnaserror+`

### Other Languages

For Python, C#, Java, and TypeScript, use the guides in `docs/languages/`, the domain guides in `docs/domains/`, and the language-specific examples in this file.

---

## GitHub Copilot CLI

See **[Copilot CLI Guide](docs/development/COPILOT_CLI_GUIDE.md)** for installation and usage. Keep it out of the repository because it is large, platform-specific, and development-only.

**Copilot Chat & MCP Integration quick references**: All tool articles (Copilot Chat, Serena MCP, Ollama, VS Code IDE connection, etc.) are catalogued in the [🗺️ Knowledge Base Content Map](docs/CONTENT_MAP.md) under the **Copilot CLI & AI Tooling** category.

---


## 🌍 Localization & Internationalization (i18n)

See **[Localization & Internationalization Guide](docs/domains/LOCALIZATION_GUIDE.md)** for translation patterns, file structures, regional formatting, and language-specific implementations.

**Critical Rule**: ALL user-facing strings MUST use localization/translation function.

---

## Error Handling Patterns

See **[Error Handling Patterns Guide](docs/domains/ERROR_HANDLING_GUIDE.md)** for exception strategy, ErrorInfo usage, and secure error messaging.

---

## Logging Patterns

See **[Logging Patterns Guide](docs/domains/LOGGING_GUIDE.md)** for log levels, structure, performance, and security guidance.

---

## Testing Requirements

See **[Testing Guide](docs/domains/TESTING_GUIDE.md)** for testing philosophy, coverage goals, scenarios, and maintenance practices.

**Related Documentation**:
- `docs/languages/AL_LANGUAGE_GUIDE.md` - AL-specific testing

---

## Security Guidelines

See **[Security Best Practices Guide](docs/domains/SECURITY_GUIDE.md)** for authentication, authorization, validation, and audit guidance.

**Critical Rule**: ALL sensitive methods MUST have permission checks at the start.

---

## GitHub Workflows & Git Operations Best Practices

See **[Git Workflows Guide](docs/domains/GIT_WORKFLOWS_GUIDE.md)** for full workflow patterns.

**Critical Learnings**:
- ✅ Use `--force-with-lease` for automated resource-creation workflows
- ✅ Check whether the remote branch exists and update existing PRs when appropriate
- ✅ Use `|| true` only for genuinely optional git commands
- ❌ Never force-push collaborative or protected branches

---

## GitHub Actions Workflow Permissions

See **[GitHub Actions Workflow Permissions Guide](docs/domains/GITHUB_ACTIONS_GUIDE.md)** for the full permissions matrix and examples.

**Critical Rule**:

```yaml
permissions:
  contents: write
  pull-requests: write
  workflows: write  # required only when modifying .github/workflows/
```

Only use `workflows: write` when the workflow actually edits `.github/workflows/` files.

### Workflow Agent for CI/CD Help

Use the **Workflow Agent** for complex workflow creation or debugging.

### Related Documentation

- `.github/agents/workflow-agent.md`
- [Git Workflows Guide](docs/domains/GIT_WORKFLOWS_GUIDE.md)
- `docs/test-scenarios/TEST_SCENARIO_ADD_AL_APP_MERGE_CONFLICT_FIX.md`

---

## Database Migration System

<!-- TODO: Customize migration system for your ORM/framework -->

### Generic Migration Principles

1. **Version Control**: Migrations tracked in version control
2. **Sequential**: Migrations applied in order
3. **Idempotent**: Safe to run multiple times
4. **Reversible**: Include downgrade/rollback logic
5. **Tested**: Test on copy of production data
6. **Documented**: Comment complex migrations

---

## Configuration Management

<!-- TODO: Customize configuration management approach -->

### Generic Configuration Principles

1. **Environment-Specific**: Different configs for dev/staging/prod
2. **Secrets Management**: Never commit secrets to version control
3. **Environment Variables**: Use for deployment-specific values
4. **Validation**: Validate configuration at startup
5. **Defaults**: Provide sensible defaults
6. **Documentation**: Document all configuration options

---

## Deployment Checklist

<!-- TODO: Customize deployment checklist for your deployment strategy -->

### Pre-Deployment

- [ ] Code reviewed and approved
- [ ] All tests passing (unit, integration, e2e)
- [ ] Security scan completed (no critical vulnerabilities)
- [ ] Database migrations tested
- [ ] Configuration validated for production
- [ ] Documentation updated
- [ ] Version number updated
- [ ] Release notes prepared

### Deployment Steps

1. **Backup Production**
2. **Apply Database Migrations**
3. **Deploy Application**
4. **Smoke Test**
5. **Monitor**

### Post-Deployment

- [ ] Verify application is running
- [ ] Test critical functionality
- [ ] Monitor error rates
- [ ] Check performance metrics

### Rollback Plan

**If deployment fails:**
1. Identify issue
2. Decide: Fix forward or rollback
3. Rollback if needed
4. Investigate and fix
5. Re-deploy when ready

---

## 🔁 Session Lifecycle Codewords

Use these codewords to standardize session lifecycle behavior:

### `Initialize` (Session Start)

When `Initialize` is triggered, the agent must:
1. Review behavioral rules in `.github/instructions/` — files with `applyTo: "**"` are always-on and apply to every response; pay particular attention to gates that fire before action (plan quality, branch protection, PR approval, violation response, discussion first). Execute the **Pre-Work Checklist** before taking action.
2. Read all files in the repository root `initialize/` directory to load session context
3. Run startup context checks (`SESSION_LOG.md` and `docs/specs/pending/INDEX.md`)
4. Prepare a concise baseline summary before implementation work

### `Shutdown` (Session End)

When `Shutdown` is triggered, the agent must:
1. Update `SESSION_LOG.md` with session outcomes
2. Extract learned insights and append them to `initialize/SESSION_MEMORY.md`
3. Verify both files were updated so state is preserved between independent sessions

Prompt shortcuts:
- Startup routine: `.github/prompts/session-startup.prompt.md`
- Shutdown routine: `.github/prompts/session-shutdown.prompt.md`

---

## Session Hygiene & Documentation

### End of Session (MANDATORY)

**Before ending session:**

1. **Check for misplaced documentation**:
   ```bash
   # Find any .md files in session cache (should be rare!)
   find .copilot/session-state -name "*.md" 2>/dev/null
   ```
   - If found: Move to appropriate `docs/` subfolder
   - Analysis docs → `docs/`
   - Specs → `docs/specs/pending/`
   - Technical docs → `docs/development/` or appropriate subfolder

2. **Update `SESSION_LOG.md`**:

```markdown
## Session YYYY-MM-DD HH:MM

**Duration**: X hours
**Objective**: [What you set out to accomplish]
**Work Completed**: [List of tasks]
**Files Created**: [List of new files]
**Files Modified**: [List of changed files]
**Testing Results**: [Test outcomes]
**Known Issues**: [Outstanding problems]
**Pending Work**: [Incomplete tasks]
**Next Steps**: [Recommended actions]
**Current Status**: [Brief summary]
```

### Documentation Updates

**After user confirms implementation is working:**

1. **Update CODE documentation** - docstrings, comments, type hints
2. **Update USER documentation** - user guides, README
3. **Update TECHNICAL documentation** - ARCHITECTURE.md, diagrams
4. **Update SPECIFICATION management** - INDEX.md, archive completed specs

### Session Log Management

For session logs that grow too large (>1000 lines or 15+ sessions):
- **[Session Log Compression Workflow](docs/articles/SESSION_LOG_COMPRESSION_WORKFLOW.md)** - Context management and archival process
- Run `python .github/scripts/compress_session_log.py` to compress older sessions
- See [Session Log Management Guide](docs/SESSION_LOG_MANAGEMENT.md) for details

---

## Final Notes

<!-- TODO: Add project-specific notes, conventions, or guidelines -->

### Getting Help

- **User Documentation**: See `docs/manuals/`
- **Development Documentation**: See `docs/development/`
- **Pending Features**: See `docs/specs/pending/INDEX.md`
- **Session History**: See `SESSION_LOG.md`
- **Architecture**: See `docs/domains/ARCHITECTURE_GUIDE.md`

---

**This template is meant to be customized for your specific project.**  
**Search for TODO comments and replace all {{PLACEHOLDERS}} with your actual values.**

**Last Updated**: 2026-07-07  
**Template Version**: 2.49.55
