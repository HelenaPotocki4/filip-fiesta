# Knowledge Base Content Map

> **For AI Agents & Human Navigators** — Use this file as your primary entry point to find procedures, patterns, and guidelines in this repository. Follow the three-step navigation rule: (1) pick a category below, (2) open the linked document, (3) read the "When to Use" section.

**Last Updated**: 2026-07-05
**Maintained By**: Reviewer Agent / Copilot\
**Full Index**: [new-knowledge/INDEX.md](articles/INDEX.md)

> ⚠️ **Maintenance guardrail**: Whenever a new knowledge article is added to `new-knowledge/INDEX.md`, this file **must also be updated** — add the article to the relevant category table (or create a new category if needed) and update the "Last Updated" date. This keeps the content map and the full index in sync.

______________________________________________________________________

## 🗺️ How to Navigate This Repository (AI Agent Instructions)

### Three-Step Rule

1. **Identify your need** — scan the category headings below.
1. **Open the linked document** — each entry has a brief execution context.
1. **Apply the guidance** — follow the "When to Use" or "Rule" section in the article.

### Parsing Hints for LLM Agents

- Category headings (`##`) group documents by purpose.
- Each row contains: `Document title | When to use it | Link`.
- Tags in `INDEX.md` enable keyword search across all 234 articles.
- When uncertain, start with **[🔴 Non-Negotiable Rules](#-non-negotiable-rules-read-first)** — those apply in all contexts.

______________________________________________________________________

## 🔴 Non-Negotiable Rules (Read First)

> **Use when**: Starting any session, before making any change.\
> These rules override convenience and must never be skipped.

| Document                                                         | When to Use                                                                                              | Link                                                     |
| ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| Git Branch-First Workflow for AI Agents                          | Before making ANY file change — always branch first                                                      | [→](articles/GIT_BRANCH_FIRST_WORKFLOW_FOR_AI_AGENTS.md) |
| Rule: Git Root Is Your Project Boundary                          | When tempted to reference or edit files outside this repo                                                | [→](articles/GIT_ROOT_IS_PROJECT_BOUNDARY.md)            |
| Rule: AI Agent — This Git Repo Is Your World                     | When wondering whether to look at another project on disk                                                | [→](articles/AI_AGENT_SINGLE_PROJECT_SCOPE_RULE.md)      |
| Rule: Never Merge PRs Without User Confirmation                  | Before merging any pull request (always wait for explicit approval)                                      | [→](articles/PR_MERGE_REQUIRES_USER_CONFIRMATION.md)     |
| Mandatory Read Before Starting — Session Startup Checklist       | At the very start of every work session                                                                  | [→](articles/MANDATORY_READ_BEFORE_STARTING.md)          |
| Safe Session Shutdown Checklist Pattern                          | Before ending any session — prevent uncommitted-work loss                                                | [→](articles/SAFE_SHUTDOWN_CHECKLIST_PATTERN.md)         |
| No Hallucination — Verify Before Stating File State              | Before asserting that a file exists or contains something                                                | [→](articles/NO_HALLUCINATION_VERIFY_BEFORE_STATING.md)  |
| Best Practice: Never Assume CLI Flags or Script Parameters Exist | Before running any script or CLI command with untested flags                                             | [→](articles/NEVER_ASSUME_CLI_FLAGS_EXIST.md)            |
| Guardrail: Session Summary ≠ Current State                       | Before asserting file/git/PR state from a session summary or checkpoint                                  | [→](articles/SESSION_SUMMARY_DRIFT_GUARDRAIL.md)         |
| Stop-and-Wait Pattern: When Telling the User to Run a Command    | When telling the user to run a command or perform any action — stop completely and wait for their return | [→](articles/STOP_AND_WAIT_USER_COMMAND_PATTERN.md)      |
| STOP Instruction Handling                                        | When an agent must handle "stop", "pause", or "halt" signals — architectural constraints and prompt-level rules         | [→](articles/STOP_INSTRUCTION_HANDLING.md)               |

______________________________________________________________________

## 🤖 AI Agent Architecture & Multi-Agent Coordination

> **Use when**: Designing, delegating, or debugging multi-agent workflows.

| Document                                            | When to Use                                                       | Link                                                                |
| --------------------------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| Coordinator Agent Patterns — Comprehensive Guide    | Designing a coordinator that manages multiple sub-agents          | [→](articles/agents/COORDINATOR_AGENT_PATTERNS_COMPREHENSIVE.md)    |
| Multi-Agent Invocation Patterns                     | Invoking more than one agent for parallel or sequential work      | [→](articles/agents/MULTI_AGENT_INVOCATION_PATTERNS.md)             |
| Agent Specialization Architecture Pattern           | Deciding how to split responsibilities across agent roles         | [→](articles/agents/AGENT_SPECIALIZATION_ARCHITECTURE_PATTERN.md)   |
| Agent Chain Tracking Pattern                        | Preventing infinite delegation loops in multi-agent chains        | [→](articles/agents/AGENT_CHAIN_TRACKING_PATTERN.md)                |
| Agent Knowledge Separation Pattern                  | Keeping agent instruction files isolated to prevent recursion     | [→](articles/agents/AGENT_KNOWLEDGE_SEPARATION_PATTERN.md)          |
| Agent Focus Rules Pattern                           | Keeping agents action-oriented — avoid over-exploration           | [→](articles/agents/AGENT_FOCUS_RULES_PATTERN.md)                   |
| Agent Delegation Pattern & Recursion Safeguards     | Safely delegating tasks without causing infinite loops            | [→](articles/agents/AGENT_DELEGATION_PATTERN.md)                    |
| Agent Delegation Prompt Patterns                    | Writing clear delegation prompts with correct context             | [→](articles/agents/AGENT_DELEGATION_PROMPT_PATTERNS.md)            |
| Coordinator Delegation Hesitation (Anti-Pattern)    | When you notice a coordinator stalling instead of delegating      | [→](articles/agents/COORDINATOR_DELEGATION_HESITATION.md)           |
| Parallel Task Delegation Pattern                    | Launching multiple agents simultaneously for 3x–5x speedup        | [→](articles/agents/PARALLEL_TASK_DELEGATION_PATTERN.md)            |
| Parallel Manual Work with Background Agents         | Running your own tasks while agents work in the background        | [→](articles/agents/PARALLEL_MANUAL_WORK_WITH_BACKGROUND_AGENTS.md) |
| Fleet Delegation: CWD Awareness Pattern             | Using absolute paths when delegating to fleet agents              | [→](articles/agents/FLEET_DELEGATION_CWD_AWARENESS.md)              |
| Slow Agent vs Stuck Agent — Diagnostic Pattern      | Deciding whether to wait for or abort a running agent             | [→](articles/agents/SLOW_VS_STUCK_AGENT_DIAGNOSTIC.md)              |
| Model Selection for Agent Delegation                | Choosing the right model tier (reasoning vs execution) for a task | [→](articles/agents/MODEL_SELECTION_FOR_DELEGATION.md)              |
| Model Selection: Analysis vs Implementation Pattern | Selecting model based on analysis-heavy vs execution-heavy work   | [→](articles/MODEL_SELECTION_ANALYSIS_IMPLEMENTATION_PATTERN.md)    |
| Agent CLI Command Validation Pattern                | Validating CLI commands before running to prevent hallucination   | [→](articles/agents/AGENT_CLI_COMMAND_VALIDATION_PATTERN.md)        |
| Delegation: Serena Tool Preference in Agent Prompts | Instructing delegated agents to prefer Serena for code navigation | [→](articles/agents/DELEGATION_SERENA_TOOL_PREFERENCE.md)           |
| Multi-App AL Build Chain for Delegation             | Delegating multi-app AL build chains efficiently                  | [→](articles/agents/MULTI_APP_BUILD_CHAIN_DELEGATION.md)            |
| Delegation Verification Patterns                    | Verifying that delegated work actually produced files/output      | [→](articles/agents/DELEGATION_VERIFICATION_PATTERNS.md)            |
| Spine Concept Propagation Pattern                   | When a data field drives behavior across 3+ subsystems — audit all consumers before changing its taxonomy | [→](articles/agents/SPINE_CONCEPT_PROPAGATION_PATTERN.md) |
| Copilot CLI Agent Best Practices                    | File operations, verification, and context management in agents   | [→](articles/agents/COPILOT_CLI_AGENT_BEST_PRACTICES.md)            |
| Copilot Knowledge Integration Guide                 | Integrating new knowledge articles into the knowledge base index  | [→](articles/agents/COPILOT_INTEGRATION_GUIDE.md)                   |
| Example: Knowledge Extraction Conversation          | Meta-example showing how to extract and document knowledge        | [→](articles/agents/EXAMPLE_KNOWLEDGE_EXTRACTION_CONVERSATION.md)   |
| AI Agent MCP Behavioral Enforcement Patterns        | Choosing the enforcement layer (rules-file, salience placement, hooks) for making an agent actually use MCP tools | [→](articles/agents/AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md) |

______________________________________________________________________

## 🔧 Development Workflow & Git

> **Use when**: Managing branches, sessions, merges, or planning work.

| Document                                                   | When to Use                                                               | Link                                                       |
| ---------------------------------------------------------- | ------------------------------------------------------------------------- | ---------------------------------------------------------- |
| Feature Branch Merge Completion Pattern                    | Merging and cleaning up feature branches correctly                        | [→](articles/FEATURE_BRANCH_MERGE_COMPLETION_PATTERN.md)   |
| Git Root Discovery Pattern                                 | Reliably locating repo root across machines                               | [→](articles/GIT_ROOT_DISCOVERY_PATTERN.md)                |
| Session Log Compression Workflow                           | Archiving old sessions when SESSION_LOG.md grows too large                | [→](articles/SESSION_LOG_COMPRESSION_WORKFLOW.md)          |
| Session Log Compression — Quick Reference                  | Quick command reference for compressing SESSION_LOG.md via script         | [→](articles/SESSION_LOG_COMPRESSION_QUICK_REF.md)         |
| Session Log Management                                     | Full guide to SESSION_LOG.md lifecycle — when and how to compress         | [→](SESSION_LOG_MANAGEMENT.md)                             |
| Language-Specific Placeholder Handling                     | How the Initialize workflow adapts placeholders for each language/stack   | [→](articles/LANGUAGE_SPECIFIC_PLACEHOLDERS.md)            |
| Plan Persistence Pattern                                   | Committing approved plans before implementation starts                    | [→](articles/PLAN_PERSISTENCE_PATTERN.md)                  |
| Plan-as-Spec Persistence Pattern                           | Persisting non-trivial plans as tracked spec files                        | [→](articles/PLAN_AS_SPEC_PERSISTENCE_PATTERN.md)          |
| When to Stop and Regroup Pattern                           | Recognizing confusion signals and stopping before making things worse     | [→](articles/WHEN_TO_STOP_AND_REGROUP_PATTERN.md)          |
| Agnostic Instructions Workflow: Knowledge Staging Pipeline | Workflow for managing knowledge staging in instruction files              | [→](articles/AGNOSTIC_INSTRUCTIONS_WORKFLOW_PATTERN.md)    |
| Instructions File Compression Workflow                     | Compressing large instruction files to reduce token usage                 | [→](articles/INSTRUCTIONS_COMPRESSION_WORKFLOW.md)         |
| Teachable Moment Compression Pattern                       | Compressing verbose teachable-moment sections                             | [→](articles/TEACHABLE_MOMENT_COMPRESSION_PATTERN.md)      |
| File Replacement Safety Pattern                            | Safely replacing files without data loss                                  | [→](articles/FILE_REPLACEMENT_PATTERN_TEACHABLE_MOMENT.md) |
| Knowledge Audit: Cyclical Review Schedule                  | Keeping the knowledge base current via regular audits                     | [→](articles/KNOWLEDGE_AUDIT_CYCLICAL_REVIEW.md)           |
| Checkpoint & Push Pattern                                  | Committing and pushing progress at regular intervals to prevent work loss | [→](articles/CHECKPOINT_PUSH_PATTERN.md)                   |

______________________________________________________________________

## 🧪 Testing & Quality

> **Use when**: Writing tests, reviewing test coverage, or enforcing quality loops.

| Document                                                  | When to Use                                                                                             | Link                                                         |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| Quality Loop: Reviewer After Every Fix AND Every Test Run | Ensuring reviewer runs after every fix/test cycle                                                       | [→](articles/QUALITY_LOOP_FIX_TEST_REVIEWER_PATTERN.md)      |
| Pre-Plan Reviewer Pattern                                 | Running a reviewer on the plan before spawning writing agents — catches API errors before they multiply | [→](articles/PRE_PLAN_REVIEWER_PATTERN.md)                   |
| Test Creation Without Understanding Pattern               | Avoiding tests that just mirror the framework, not the code                                             | [→](articles/TEST_CREATION_WITHOUT_UNDERSTANDING_PATTERN.md) |
| Test Data Setup Verification Pattern                      | Verifying test data is set up before asserting results                                                  | [→](articles/TEST_DATA_SETUP_VERIFICATION_PATTERN.md)        |
| NO SHORTCUTS MANTRA — Thoroughness Over Speed             | Choosing accuracy over speed for AI-generated work                                                      | [→](articles/NO_SHORTCUTS_THOROUGHNESS_MANTRA.md)            |
| AI Shortcut Prevention: TODO Elimination Pattern          | Eliminating TODO stubs — always complete implementations fully                                          | [→](articles/AI_SHORTCUT_PREVENTION_TODO_ELIMINATION.md)     |
| Thoroughness Decision Framework                           | Deciding between speed and thoroughness for a given task                                                | [→](articles/THOROUGHNESS_DECISION_FRAMEWORK.md)             |
| Verification Checklist                                    | Pre-commit verification checklist for AL language test enhancement — files modified, compilation, tests | [→](articles/VERIFICATION_CHECKLIST.md)                      |

______________________________________________________________________

## 🏗️ Architecture & Design Principles

> **Use when**: Designing services, interfaces, error handling, or validation flows.

| Document                                                       | When to Use                                                                                                                           | Link                                                              |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| Error Collection Wrapper Pattern                               | Collecting multiple errors before surfacing them to the user                                                                          | [→](articles/ERROR_COLLECTION_WRAPPER_PATTERN.md)                 |
| Thin Interface Principle                                       | Keeping interfaces single-purpose; avoid mixing concerns                                                                              | [→](articles/THIN_INTERFACE_PRINCIPLE.md)                         |
| Trust Platform Standards                                       | Trusting platform error handling over defensive over-validation                                                                       | [→](articles/TRUST_PLATFORM_STANDARDS.md)                         |
| ERP ↔ Application Sync Architecture Pattern                    | Three-tier bidirectional sync for ERP integrations                                                                                    | [→](articles/ERP_APPLICATION_SYNC_ARCHITECTURE_PATTERN.md)        |
| Preserve Existing State via Back-Calculation                   | Using None default + back-calc to preserve existing field values                                                                      | [→](articles/PRESERVE_EXISTING_STATE_BACK_CALC_PATTERN.md)        |
| Token Validation Must Use an Authenticated Endpoint            | When verifying tokens — never validate against an unauthenticated endpoint or local-only check                                        | [→](articles/TOKEN_VALIDATION_REQUIRES_AUTHENTICATED_ENDPOINT.md) |
| Set "Not Ready" State Before Destructive Operations, Not After | When performing destructive ops (delete, overwrite) — flip the ready flag before, not after, to prevent inconsistent state on failure | [→](articles/SET_NOT_READY_BEFORE_DESTRUCTIVE_OPERATION.md)       |
| Vanilla JS Inline Markdown Renderer — CDN-Free Pattern         | Rendering Markdown in browser without a CDN dependency — lightweight inline renderer using regex                                      | [→](articles/VANILLA_JS_MARKDOWN_RENDERER_PATTERN.md)             |
| asyncio Background Worker: Atomic Fetch-and-Process Pattern    | Preventing duplicate processing in background workers — fetch and mark as in-progress atomically                                      | [→](articles/ASYNCIO_BACKGROUND_WORKER_ATOMIC_PATTERN.md)          |
| Pattern: Remediation Form UX — Show Only What Needs Fixing     | UX principle: surface only the fields/sections that require user action, not the entire form                                          | [→](articles/REMEDIATION_FORM_UX_PATTERN.md)                       |

______________________________________________________________________

## 📊 Database & Data Patterns

> **Use when**: Writing ORM models, handling upserts, or managing nullable fields.

| Document                                                  | When to Use                                                  | Link                                                       |
| --------------------------------------------------------- | ------------------------------------------------------------ | ---------------------------------------------------------- |
| Validation Before Transaction Pattern                     | Validate before opening any DB transaction                   | [→](articles/VALIDATION_BEFORE_TRANSACTION_PATTERN.md)     |
| `dict.get(key)` Silently Clears Nullable Fields on Upsert | Avoiding silent data loss when using dict.get on update path | [→](articles/DICT_GET_SILENT_CLEAR_ON_UPSERT.md)           |
| SQLAlchemy NOT NULL Bypass: Use kwargs Pattern            | Skipping NOT NULL fields on create vs update in SQLAlchemy   | [→](articles/SQLALCHEMY_NOT_NULL_BYPASS_KWARGS_PATTERN.md) |
| Negative Financial Value Guard (clamp to zero)            | Preventing negative values in financial calculations         | [→](articles/NEGATIVE_FINANCIAL_VALUE_GUARD_PATTERN.md)    |
| Downstream Sync Must Include Inactive Records             | Data integrity for sync pipelines                            | [→](articles/DOWNSTREAM_SYNC_INCLUDE_INACTIVE_RECORDS.md)  |
| sqlite-vec: Correct Embedding Table and Similarity Patterns | Setting up vec0 virtual tables, KNN queries, and cosine similarity with sqlite-vec          | [→](articles/SQLITE_VEC_EMBEDDING_PATTERNS.md)             |

______________________________________________________________________

## 🖥️ GUI & Application Patterns (Python / PyQt6)

> **Use when**: Building or reviewing PyQt6 dialogs, save flows, or widget interactions.

| Document                                                           | When to Use                                                     | Link                                                       |
| ------------------------------------------------------------------ | --------------------------------------------------------------- | ---------------------------------------------------------- |
| Save Pattern Standard (GUI Applications)                           | Standard save flow for GUI dialogs                              | [→](articles/SAVE_PATTERN_STANDARD.md)                     |
| BaseFormDialog `_show_success` / `_build_success_message` Contract | Implementing success messages in BaseFormDialog subclasses      | [→](articles/BASEDIALOG_SHOW_SUCCESS_CONTRACT.md)          |
| Abstract Method Contract in Mixin Chains (`_get_form_values`)      | Every BaseFormDialog subclass must implement `_get_form_values` | [→](articles/BASE_FORM_DIALOG_GET_FORM_VALUES_CONTRACT.md) |
| Unguarded `_get_main_window()` Anti-Pattern                        | Guarding main-window access to prevent crashes on dialog close  | [→](articles/UNGUARDED_MAIN_WINDOW_ANTIPATTERN.md)         |
| Qt Re-entrancy Fix via `QTimer.singleShot(0, fn)`                  | Deferring slot execution to avoid Qt re-entrancy RuntimeErrors  | [→](articles/QTIMER_SINGLESHOT_REENTRANCY_FIX.md)          |

______________________________________________________________________

## 🔨 Build, Scripting & CI/CD

> **Use when**: Running builds, writing PowerShell/Bash scripts, or configuring CI pipelines.

| Document                                                      | When to Use                                                                               | Link                                                        |
| ------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| Build Completion Timestamp Check Pattern                      | Confirming build finished via artifact timestamps                                         | [→](articles/BUILD_COMPLETION_TIMESTAMP_CHECK_PATTERN.md)   |
| Build Script Hang: Fresh Venv on Windows                      | Diagnosing PyQt6/pip hangs on Windows                                                     | [→](articles/BUILD_VENV_HANG_WINDOWS_PATTERN.md)            |
| Bug Fix: PowerShell Scripts with Unicode — Must Use UTF-8 BOM | Saving Unicode PowerShell scripts with UTF-8 BOM encoding                                 | [→](articles/POWERSHELL_UTF8_BOM_SCRIPT_ENCODING.md)        |
| Bug Fix: Template Script Path Resolution (`.github/scripts/`) | Fixing path resolution for scripts run from repo root                                     | [→](articles/TEMPLATE_SCRIPT_PATH_RESOLUTION_BUG_FIX.md)    |
| Python: Large Model TTL Unload Pattern                        | Auto-unloading heavy ML models from RAM after idle timeout in long-running Python servers | [→](articles/PYTHON_MODEL_TTL_UNLOAD_PATTERN.md)            |
| Python: Watchdog Coalescing Rebuild Pattern                   | Non-blocking lock + dirty-bit pattern for watchdog-triggered rebuild jobs                 | [→](articles/PYTHON_WATCHDOG_COALESCING_REBUILD_PATTERN.md) |
| Markdown Fundamentals Guide                                   | Headings, lists, links, code blocks, tables — quick reference for writing and reviewing Markdown documents        | [→](articles/MARKDOWN_FUNDAMENTALS_GUIDE.md)                |
| Quick Logging Reference                                       | Quick reference for Python logging: get_logger, log levels, file locations, structured logging                   | [→](articles/LOGGING_QUICK_REFERENCE.md)                    |

______________________________________________________________________

## 🤝 Copilot CLI & AI Tooling

> **Use when**: Setting up or using Copilot CLI, Serena MCP, Sequential Thinking MCP, Code Index MCP, Playwright MCP, Knowledge MCP, Ollama, or VS Code integration.

| Document                                                                    | When to Use                                                                                                                         | Link                                                                |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| GitHub Copilot Chat — Quick Reference                                       | Slash commands, chat variables, participants, MCP skills                                                                            | [→](articles/tools/COPILOT_CHAT_CHEAT_SHEET.md)                     |
| GitHub Copilot — Customization Quick Reference                              | Custom instructions, prompt files, agents, MCP servers                                                                              | [→](articles/tools/COPILOT_CUSTOMIZATION_CHEAT_SHEET.md)            |
| GitHub Copilot Instructions Folder — HOW_TO                                 | Using `.github/instructions/` for behavioral rules — applyTo: syntax, two-system architecture, naming convention, "2-page myth"     | [→](articles/tools/GITHUB_COPILOT_INSTRUCTIONS_FOLDER.md)           |
| Copilot CLI Usage Guide                                                     | Installation, interactive mode, slash commands, plan mode, agents, hooks, prompts                                                   | [→](development/COPILOT_CLI_GUIDE.md)                               |
| Copilot CLI — `/compact` Context Window Management                          | Managing token usage with /compact and /context commands                                                                            | [→](articles/tools/COPILOT_CLI_COMPACT_CONTEXT_MANAGEMENT.md)       |
| Copilot Hooks Pattern                                                       | Automating quality checks with post-file-edit / pre-tool-call hooks                                                                 | [→](articles/tools/COPILOT_HOOKS_PATTERN.md)                        |
| Copilot Hooks — Security Implementation                                     | Blocking credential leaks with preToolUse hook in `.github/hooks/`                                                                  | [→](../.github/hooks/README.md)                                     |
| Copilot CLI Hooks — Real Schema and the preToolUse Decision Contract        | Actual bash/powershell field format (full command string, not a path), stdin/stdout decision contract, exit-0-vs-crash rules       | [→](articles/agents/COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md)       |
| Copilot Prompt Files — Reusable Templates                                   | Session startup, spec creation, and code review prompt templates                                                                    | [→](../.github/prompts/README.md)                                   |
| VS Code IDE Connection — Copilot CLI /ide Command                           | Connecting VS Code diagnostics to Copilot CLI                                                                                       | [→](articles/tools/VSCODE_IDE_CONNECTION_COPILOT_CLI.md)            |
| Serena MCP + Copilot CLI Setup (Windows)                                    | Complete Serena HTTP MCP server setup for Copilot CLI                                                                               | [→](articles/tools/SERENA_MCP_COPILOT_CLI_SETUP.md)                 |
| Serena Memory — Session Continuity Pattern                                  | Cross-session AI context continuity via Serena memory                                                                               | [→](articles/tools/SERENA_MEMORY_SESSION_PATTERN.md)                |
| Serena MCP Server — Remote & Server Deployment Guide                        | Remote/server deployment with auto-start                                                                                            | [→](articles/tools/SERENA_SERVER_DEPLOYMENT_GUIDE.md)               |
| Dual Serena MCP Instances — Parallel Project Setup                          | Two Serena instances on separate ports for parallel projects                                                                        | [→](articles/tools/DUAL_SERENA_PARALLEL_PROJECTS.md)                |
| Serena-First Object Navigation Pattern                                      | Using Serena symbol search before file browsing                                                                                     | [→](articles/tools/SERENA_FIRST_OBJECT_NAVIGATION_PATTERN.md)       |
| Serena Inter-Project Memory Sync Pattern                                    | Master-replica memory sync across multiple Serena projects                                                                          | [→](articles/tools/SERENA_INTER_PROJECT_MEMORY_SYNC_PATTERN.md)     |
| Serena vs Explore Agents: Investigation Strategy Pattern                    | Choosing between Serena and explore agents for code investigation                                                                   | [→](articles/tools/SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md)      |
| Ollama Local API Setup                                                      | Running local LLM inference with Ollama (OpenAI-compatible)                                                                         | [→](articles/tools/OLLAMA_LOCAL_API_SETUP.md)                       |
| Sequential Thinking MCP Server                                              | Step-by-step structured reasoning via MCP — setup for VS Code, Copilot CLI, Claude Desktop                                          | [→](articles/tools/SEQUENTIAL_THINKING_MCP_SERVER.md)               |
| Code Index MCP Server                                                       | Local AST/symbol indexing for 50+ file types — for AL, use it as `.al` text/regex search only and use Serena for symbol-level work  | [→](articles/tools/CODE_INDEX_MCP_SERVER.md)                        |
| Playwright MCP Server                                                       | Local browser automation for E2E verification — accessibility tree, console logs, no vision model needed                            | [→](articles/tools/PLAYWRIGHT_MCP_SERVER.md)                        |
| MCP Workflow Operational Guardrails                                         | Approved stack config, stage-based execution hierarchy, token limits, security rules, GitHub Actions/Codespaces setup               | [→](articles/tools/MCP_WORKFLOW_OPERATIONAL_GUARDRAILS.md)          |
| Knowledge MCP Server — When and How to Use It                               | What the server is for, 5 tools, when to call each, query writing, result interpretation, startup protocol                          | [→](articles/tools/KNOWLEDGE_MCP_SERVER.md)                         |
| Tool-Routing Map — Local Enumeration + Per-Turn Injection (Stage Core)      | `/sync-tool-map` skill, fail-open `UserPromptSubmit` hook, opt-in settings.local.json registration, example map                    | [→](articles/tools/TOOL_ROUTING_MAP.md)                             |
| Git-State Banner — Live Branch/Dirty/Ahead Injection (Opt-In)              | Opt-in fail-open `UserPromptSubmit` hook injecting a live git-state banner (protected branch/dirty/ahead/detached), silent when clean | [→](articles/tools/GIT_STATE_BANNER.md)                             |
| Deterministic Context Injection via UserPromptSubmit Hooks (Pattern)       | Generalizes the tool-routing-map and git-state-banner hooks: presence-not-obedience, mandatory fail-open, subprocess-timeout gotcha, injection budget, live-vs-stale-snapshot | [→](articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md) |
| Halt-State and Version-Drift Banners (Opt-In)                              | Two pure-file-read `UserPromptSubmit` hooks — unresolved `⏸ PAUSED:` task reminder, and drift check across the 5 changelog_version_update.md-tracked files | [→](articles/tools/HALT_STATE_AND_VERSION_DRIFT_BANNERS.md)         |
| Knowledge-MCP Health Check — Reachability Banner (Opt-In)                  | Opt-in `UserPromptSubmit` hook reading probe target(s) from `.mcp.json`; probes each knowledge server's `/about` with a 1s timeout; warns on unreachable (inverted silence policy) | [→](articles/tools/KNOWLEDGE_MCP_HEALTH_CHECK.md)                   |
| Knowledge MCP Server — Copilot CLI Configuration                            | Adding knowledge MCP server to Copilot CLI's user-level mcp-config.json — project .mcp.json is not read by Copilot CLI             | [→](articles/KNOWLEDGE_MCP_COPILOT_CLI_CONFIG.md)                   |
| AL Language Server MCP — Complete Tool Reference                            | When working with AL symbols, diagnostics, page inspection, or build/publish via AI agent — 15 tools, session setup, workflows      | [→](articles/tools/AL_LANGUAGE_SERVER_MCP.md)                       |
| AL LSP MCP Server — Complete Reference                                      | Python bridge for `al launchlspserver` — go-to-definition, find-references, hover, rename, type hierarchy, inlay hints — 11 tools  | [→](articles/tools/AL_LSP_MCP_SERVER.md)                            |
| AL MCP & LSP Implementation Guide                                           | Step-by-step guide to implementing the AL Language Server MCP and LSP bridge from scratch in a new project                         | [→](articles/tools/AL_MCP_LSP_IMPLEMENTATION_GUIDE.md)              |
| MCP Python SDK — Implementation Guide                                       | Building MCP servers with the Python SDK — server setup, tool registration, transport modes, testing patterns                       | [→](articles/tools/MCP_PYTHON_SDK_GUIDE.md)                         |
| Sequential Thinking + Knowledge MCP — Workflow Pattern                      | Combined usage pattern: search-first → think → plan flow, when to chain both tools                                                  | [→](articles/tools/SEQUENTIAL_THINKING_WITH_KNOWLEDGE_MCP.md)       |
| NSSM Windows Service for Persistent Local Servers                           | Service vs Task Scheduler decision, AppParameters forwarding, NSSM install via winget                                               | [→](articles/tools/PATTERN_NSSM_WINDOWS_SERVICE_FOR_MCP_SERVERS.md) |
| CI Workflow Initialization Guard for Template Repositories                  | check-init job pattern using template-config.json initialized flag; prevents action_required on uninitialized forks                 | [→](articles/tools/PATTERN_CI_TEMPLATE_INITIALIZATION_GUARD.md)     |
| MCP Servers Registry — Approved Server List                                 | Authoritative list of zero/low-risk approved MCP servers; any server not on this list is not approved                               | [→](articles/MCP_SERVERS_REGISTRY.md)                               |
| Code Index MCP Server — Session Initialization Protocol                     | Required set_project_path + build_deep_index call sequence to unlock AST/symbol-level queries each session                          | [→](articles/CODE_INDEX_MCP_SERVER.md)                              |
| Serena Multi-Instance Map — Authoritative Port/Project Reference            | Single source of truth for port-to-project mapping when running multiple Serena instances                                           | [→](articles/SERENA_MULTI_INSTANCE_MAP.md)                          |
| Claude Code Status Line on Windows — Configuration Pattern                  | Configuring hooks-based status line in Claude Code on Windows (PowerShell + Git Bash + ANSI)                                        | [→](articles/CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md)             |
| Claude Code Session Recovery via Plan Files and Raw Transcripts             | Recovering full session/plan detail from `~/.claude/plans/*.md` and per-session `.jsonl` transcripts when SESSION_LOG.md's summary isn't enough | [→](articles/tools/CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md) |
| Compaction and STOP Signal Loss                                            | Writing paused-task state to disk before `/compact` — halt state is conversational and does not survive compaction                 | [→](articles/COMPACTION_STOP_SIGNAL_LOSS.md)                        |
| Template Patch — AI_INIT/AI_UPDATE v1.2.0 Windows StatusLine Guard          | Propagating the Windows StatusLine Guard patch to downstream projects via AI_INIT/AI_UPDATE                                         | [→](articles/TEMPLATE_AI_INIT_UPDATE_V1_2_0_PATCH.md)               |
| FastMCP Background Index Startup Pattern                                    | Starting a background index/embed job when a FastMCP server starts up                                                               | [→](articles/FASTMCP_BACKGROUND_INDEX_STARTUP_PATTERN.md)           |
| FastMCP Remote Access on Windows                                            | Exposing a FastMCP server to remote clients on Windows (firewall, binding, NSSM)                                                    | [→](articles/FASTMCP_REMOTE_ACCESS_WINDOWS_PATTERN.md)              |
| FastMCP: Serving Binary Static Files via Custom Routes                      | Serving images, fonts, or other binary assets through FastMCP custom HTTP routes                                                    | [→](articles/FASTMCP_BINARY_STATIC_FILE_SERVING.md)                 |
| FastMCP Dashboard: Lightweight Session Token Auth for Protected Endpoints   | In-memory session tokens for protecting FastMCP dashboard mutating endpoints (password hash, hmac.compare_digest, auto-lock on 401) | [→](articles/FASTMCP_DASHBOARD_SESSION_AUTH_PATTERN.md)             |
| FastMCP: Calling Blocking Libraries from Async Routes (`asyncio.to_thread`) | Wrapping sync I/O (SQLite, file ops) inside FastMCP async routes using asyncio.to_thread                                            | [→](articles/FASTMCP_ASYNC_TO_THREAD_PATTERN.md)                    |
| FastMCP NDJSON 2-Phase Streaming Pattern                                    | Streaming search results as NDJSON (newline-delimited JSON) from a FastMCP endpoint                                                 | [→](articles/FASTMCP_NDJSON_STREAMING_PATTERN.md)                   |
| FastMCP Tool Concurrency Pattern                                            | Preventing event-loop blocking when ≥3 MCP tools run in parallel — asyncio.to_thread + Semaphore                                    | [→](articles/FASTMCP_TOOL_CONCURRENCY_PATTERN.md)                   |
| Knowledge MCP Server — Architecture Overview                                | Understanding the full architecture: indexing pipeline, FTS5+vec0+RRF fusion, Ollama integration, all API endpoints    | [→](articles/agents/KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md)          |
| Ollama as Windows Service with Centralized Model Storage                    | Setting up Ollama as an NSSM Windows service with shared C:\OllamaCentralModels storage across projects                | [→](articles/OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md)           |
| MCP Tool Description Routing Quality Pattern                                | Writing MCP tool descriptions that route correctly — specificity rules, collision avoidance, test queries              | [→](articles/agents/MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md) |
| BGE v1.5 Asymmetric Retrieval Pattern                                       | Using BGE v1.5 correctly: query prefix for asymmetric retrieval, passage embedding, cosine similarity                  | [→](articles/agents/BGE_V15_ASYMMETRIC_RETRIEVAL_PATTERN.md)         |
| BGE-M3 Multi-Retrieval Pattern                                              | Using BGE-M3 for dense + sparse + ColBERT multi-retrieval; when to upgrade from BGE v1.5                               | [→](articles/agents/BGE_M3_MULTI_RETRIEVAL_PATTERN.md)               |
| LLM Smart Reformat Pipeline Pattern                                         | Pipeling LLM calls for document reformatting: generate → diff → confirm → apply; avoiding silent overwrites            | [→](articles/LLM_SMART_REFORMAT_PIPELINE_PATTERN.md)                 |

______________________________________________________________________

## 📦 BC AL Language (Business Central)

> **Use when**: Developing, reviewing, or debugging Business Central AL extensions.

### AL Language Architecture & Modern Patterns

| Document                                              | When to Use                                                                                       | Link                                                       |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| AL Language: Interface + Enum Polymorphism Pattern    | Replacing if/case dispatch chains with extensible polymorphism                                    | [→](articles/al/AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md) |
| AL Language: Object Types Reference                   | Quick reference for all AL object types, SubTypes, and key properties                             | [→](articles/al/AL_OBJECT_TYPES_REFERENCE.md)              |
| AL Language: Modern Data Types Guide                  | TextBuilder, Dictionary, List, NumberSequence — when to use modern types over older ones          | [→](articles/al/AL_MODERN_DATA_TYPES_GUIDE.md)             |
| AL Language: with Statement Deprecation and Migration | Refactoring `with` statements before the compiler error arrives                                   | [→](articles/al/AL_WITH_STATEMENT_DEPRECATION.md)          |
| AL Language: Language Fundamentals                    | Control flow (if/else/case), loops, operators, exit/break/continue, ternary                       | [→](articles/al/AL_LANGUAGE_FUNDAMENTALS.md)               |
| AL Language: Data Types — Primitives Reference        | Integer, Decimal, Date, DateTime, Boolean, Text, Code, Label, Option, Variant, RecordId           | [→](articles/al/AL_DATA_TYPES_PRIMITIVES_GUIDE.md)         |
| AL Language: Procedures & Methods Guide               | Procedure syntax, by-value vs var, return types, local/global scope, method attributes            | [→](articles/al/AL_PROCEDURES_METHODS_GUIDE.md)            |
| AL Language: Extension Objects Guide                  | TableExtension, PageExtension, ReportExtension, EnumExtension — syntax, constraints, naming       | [→](articles/al/AL_EXTENSION_OBJECTS_GUIDE.md)             |
| AL Language: Collections — Advanced Guide             | List/Dictionary/Array full method reference, iteration, nested collections, performance           | [→](articles/al/AL_COLLECTIONS_ADVANCED_GUIDE.md)          |

### AL Patterns & Architecture

| Document                                                           | When to Use                                                        | Link                                                            |
| ------------------------------------------------------------------ | ------------------------------------------------------------------ | --------------------------------------------------------------- |
| AL Language: CommitBehavior on Interfaces — Orchestrator Wrapper   | Managing transaction commit behavior on AL interfaces              | [→](articles/al/AL_COMMITBEHAVIOR_INTERFACE_WRAPPER_PATTERN.md) |
| AL Language: Codeunit.Run() and Transaction Commit Behavior        | Understanding commit semantics for Codeunit.Run vs Try             | [→](articles/al/AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md)         |
| AL Language: TryFunction vs Codeunit.Run — Error Handling Patterns | Choosing between TryFunction and Codeunit.Run for error handling   | [→](articles/al/AL_TRY_FUNCTION_PATTERNS.md)                    |
| AL Error Handling Pattern (ErrorInfo, TryFunction, Error Collection) | Collecting multiple validation errors, ErrorInfo structure, TryFunction restrictions | [→](articles/al/AL_PATTERN_ERROR_HANDLING.md)               |
| AL Language: Error Handling with ErrorInfo (BC27+)                 | Using ErrorInfo with Labels for structured error messages          | [→](articles/al/AL_ERROR_HANDLING_ERRORINFO_BC27_PATTERN.md)    |
| AL Language: ReadIsolation Pattern (BC27+ Modernization)           | Replacing LockTable() with ReadIsolation property                  | [→](articles/al/AL_READISOLATION_PATTERN.md)                    |
| AL Language: Upgrade Codeunit Data Migration Pattern               | Data migration in upgrade codeunits                                | [→](articles/al/AL_UPGRADE_CODEUNIT_DATA_MIGRATION_PATTERN.md)  |
| AL Language: Direct Calls vs EventSubscribers — Same App Rule      | Choosing between direct calls and event subscribers within one app | [→](articles/al/AL_DIRECT_CALLS_VS_EVENTSUBSCRIBERS_PATTERN.md) |
| AL Language: Manager Authorization Patterns                        | Authorization override, manager self-auth, dialog-in-transaction   | [→](articles/al/AL_MANAGER_AUTH_PATTERNS.md)                    |
| AL Event Bridge Pattern          | Preserving events across multiple interface implementations — centralized publisher codeunit  | [→](articles/al/AL_PATTERN_EVENT_BRIDGE.md)              |
| AL Façade Pattern                | Public/Internal codeunit pair — hide subsystem complexity behind a clean API surface          | [→](articles/al/AL_PATTERN_FACADE.md)                    |
| AL No. Series Pattern            | Automatic sequential document and record numbering — modern (BC v24+) and legacy APIs        | [→](articles/al/AL_PATTERN_NO_SERIES.md)                 |
| AL Generic Method Pattern        | One-method-one-codeunit with UI/Event/Method layers and IsHandled override                   | [→](articles/al/AL_PATTERN_GENERIC_METHOD.md)            |
| AL Template Method Pattern       | Shared algorithm skeleton via interface — separates workflow from implementation              | [→](articles/al/AL_PATTERN_TEMPLATE_METHOD.md)           |
| AL API Register Fieldset Pattern | Track which JSON fields were explicitly sent in a POST/PATCH — enables operation-aware logic  | [→](articles/al/AL_PATTERN_API_REGISTER_FIELDSET.md)     |
| AL Command Queue Pattern         | In-memory FIFO queue of ICommand objects for sequential batch operations                      | [→](articles/al/AL_PATTERN_COMMAND_QUEUE.md)             |
| AL Delegate API Operation Pattern | Move insert/modify/delete logic out of API page triggers into a dedicated codeunit           | [→](articles/al/AL_PATTERN_DELEGATE_API_OPERATION.md)   |

### AL UI & Page Patterns

| Document                                            | When to Use                                                                                    | Link                                                         |
| --------------------------------------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| AL Language: Page Object Required Structure Order   | Ensuring page sections appear in compiler-required order                                       | [→](articles/al/AL_PAGE_OBJECT_STRUCTURE_ORDER.md)           |
| AL Language: Page Types & Modal Dialog Guide        | Reference for all PageType values and modal dialog usage                                       | [→](articles/al/AL_PAGE_TYPES_MODAL_DIALOG_GUIDE.md)         |
| AL Language: Page Collapsible Group Toggle Pattern  | Toggling collapsible groups with keyboard navigation                                           | [→](articles/al/AL_PAGE_COLLAPSIBLE_GROUP_TOGGLE_PATTERN.md) |
| AL Language: CardPart Multi-Column Layout Patterns  | Multi-column GridLayout in CardPart pages                                                      | [→](articles/al/AL_CARDPART_MULTICOLUMN_LAYOUT.md)           |
| AL Language: Custom ApplicationArea Tag Pattern     | Setting up custom ApplicationArea tags for extension patterns                                  | [→](articles/al/AL_APPLICATIONAREA_CUSTOM_TAG_PATTERN.md)    |
| AL Language: AllowInCustomizations Property Pattern | AllowInCustomizations for table field personalization                                          | [→](articles/al/AL_ALLOW_IN_CUSTOMIZATIONS_PATTERN.md)       |
| AL Language: ToolTip Property Best Practices        | ToolTip requirements for BC Runtime 13.0+                                                      | [→](articles/al/AL_TOOLTIP_PATTERN.md)                       |
| AL Language: LC0020 — Redundant ApplicationArea     | Fixing LC0020 LinterCop warnings on page controls                                              | [→](articles/al/AL_LC0020_APPLICATIONAREA_REDUNDANCY.md)     |
| AL Language: Page Group-Level Editable Pattern      | Setting Editable on a group to propagate to all child fields; field-level override when needed | [→](articles/al/AL_PAGE_GROUP_EDITABLE_PATTERN.md)           |
| AL Language: Notifications & Dialog Guide           | Notification (non-intrusive), Dialog (progress), Message/Error/Confirm — when to use each      | [→](articles/al/AL_NOTIFICATIONS_DIALOG_GUIDE.md)            |

### AL Data & Records

| Document                                                      | When to Use                                                                    | Link                                                        |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------ | ----------------------------------------------------------- |
| AL Language: Record.Find() Method Patterns                    | Choosing between Get, Find, FindFirst, FindSet                                 | [→](articles/al/AL_RECORD_FIND_METHOD_PATTERNS.md)          |
| AL Language: TempBlob Stream Creation Order                   | Correct InStream/OutStream creation order for TempBlob                         | [→](articles/al/AL_TEMPBLOB_STREAM_ORDER.md)                |
| AL Language: Init() vs Clear() for AutoIncrement Primary Keys | Avoiding duplicate-key errors with AutoIncrement fields                        | [→](articles/al/AL_INIT_VS_CLEAR_AUTOINCREMENT_PATTERN.md)  |
| AL Language: Temporary Record `var` Parameter Copy Chain Trap | Diagnosing bugs when passing temp records through call chains                  | [→](articles/al/AL_TEMP_RECORD_VAR_PARAMETER_COPY_CHAIN.md) |
| AL Language: SourceTableTemporary + COPY Function Gotcha      | Avoiding runtime errors with SourceTableTemporary COPY                         | [→](articles/al/AL_SOURCE_TABLE_TEMPORARY_COPY_GOTCHA.md)   |
| AL Performance: SetLoadFields & SetBaseLoadFields Patterns    | Optimizing database reads with partial record loading                          | [→](articles/al/AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md)   |
| AL Language: Object ID Range Management Pattern               | Managing app.json ID ranges for extension development                          | [→](articles/al/AL_OBJECT_ID_RANGE_MANAGEMENT.md)           |
| AL Language: TableRelation as Sole Field Validation           | Using TableRelation with where() filter instead of redundant OnValidate checks | [→](articles/al/AL_TABLERELATION_VALIDATION_PATTERN.md)     |

### AL Testing

| Document                                                     | When to Use                                                                                               | Link                                                       |
| ------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| AL Language: Test Handler Functions Pattern                  | Writing ConfirmHandler, MessageHandler and other test handlers                                            | [→](articles/al/AL_TEST_HANDLER_FUNCTIONS_PATTERN.md)      |
| AL Language: Validate() vs Direct Assignment (:=) in Tests   | Choosing assignment style for test isolation                                                              | [→](articles/al/AL_TEST_VALIDATE_VS_ASSIGN_PATTERN.md)     |
| AL Language: Test Patterns from Microsoft Standard Libraries | Microsoft-style test codeunit patterns and LibraryERM usage                                               | [→](articles/al/AL_TEST_PATTERNS_FROM_MICROSOFT.md)        |
| AL Language: AA0005 — Dangling Else False Positive           | Suppressing CodeCop AA0005 when it conflicts with program logic                                           | [→](articles/al/AL_AA0005_DANGLING_ELSE_FALSE_POSITIVE.md) |
| AL Language: Confirm Management — Safe Confirmation Pattern  | Using ConfirmManagement.GetResponseOrDefault() instead of bare Confirm() to prevent test-blocking dialogs | [→](articles/al/AL_CONFIRM_MANAGEMENT_PATTERN.md)          |
| AL Pattern: Testing a StandardDialog Modal Page with TestPage + ModalPageHandler | Proving a page action's dialog wiring, not just the underlying codeunit procedure, via TestPage.Invoke() + [ModalPageHandler] | [→](articles/al/AL_TESTPAGE_MODALPAGEHANDLER_STANDARDDIALOG_PATTERN.md) |

### AL Build, Compilation & Quality

| Document                                                      | When to Use                                                                                                                                      | Link                                                   |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| AL Language: Clean Code Checklist                             | Pre-commit checklist for AL code quality                                                                                                         | [→](articles/al/AL_CLEAN_CODE_CHECKLIST.md)            |
| AL Language: ALCops Analyzer Compilation Pattern              | Installing and running ALCops extended analyzers                                                                                                 | [→](articles/al/AL_ALCOPS_ANALYZER_COMPILATION.md)     |
| AL Language: ALCops Compilation Rules for Test Apps           | Six rules for using ALCops with test apps: dedicated ruleset, regex filter, analyzer path, var ordering, if-block style, no redundant properties | [→](articles/al/AL_ALCOPS_COMPILATION_RULES.md)        |
| AL Language: Package Cache Structure & Compilation Guide      | Setting up .alpackages for multi-app BC compilation                                                                                              | [→](articles/al/AL_PACKAGE_CACHE_STRUCTURE.md)         |
| AL Language: App Artifact Discovery — Fallback Search Pattern | Locating .app artifacts in automated build pipelines                                                                                             | [→](articles/al/AL_APP_ARTIFACT_DISCOVERY_PATTERN.md)  |
| AL Language: .app File Extraction (NAVX Format)               | Extracting AL source from .app packages (ZIP/NAVX)                                                                                               | [→](articles/al/AL_NAVX_APP_EXTRACTION_PATTERN.md)     |
| AL Language: Permissions & Permission Sets Quick Reference    | Direct/Indirect access, RIMD, PermissionSet syntax                                                                                               | [→](articles/al/AL_PERMISSIONS_AND_PERMISSION_SETS.md) |
| AL Language: Reports Development Guide                        | Report object structure, dataset, layouts, triggers                                                                                              | [→](articles/al/AL_REPORTS_DEVELOPMENT_GUIDE.md)       |

### AL Performance

| Document                                                   | When to Use                                                                                       | Link                                                         |
| ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| AL Performance: SetLoadFields & SetBaseLoadFields Patterns | Optimizing database reads with partial record loading                                             | [→](articles/al/AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md)    |
| AL Language: Async Execution Patterns                      | Choosing between Page Background Task, Session.StartSession, TaskScheduler, and Job Queue         | [→](articles/al/AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md)  |
| AL Language: Event Subscription Performance Impact         | Understanding how table event subscriptions degrade ModifyAll/DeleteAll to row-by-row             | [→](articles/al/AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md) |
| AL Language: Page Performance Patterns                     | Fixing hidden FlowFields, CalcFields in OnAfterGetRecord, synchronous cue calculations            | [→](articles/al/AL_PERFORMANCE_PAGE_PATTERNS.md)             |
| AL Language: Read Scale-Out with DataAccessIntent          | Routing query/report/API reads to a read-only replica                                             | [→](articles/al/AL_PERFORMANCE_READ_SCALEOUT.md)             |
| AL Language: Table Extension SQL Join Impact               | Understanding the pre/post-BC23 companion table model and join elimination with SetLoadFields     | [→](articles/al/AL_PERFORMANCE_TABLE_EXTENSION_SQL.md)       |
| AL Language: Database Locking Patterns                     | LockTable timing, Tri-state Locking, NumberSequence, ReadIsolation, parallel insert deadlock trap | [→](articles/al/AL_LOCKING_PATTERNS.md)                      |

### AL Observability, Telemetry & Robustness

| Document                                            | When to Use                                                                                      | Link                                                      |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------ | --------------------------------------------------------- |
| AL Language: Telemetry — Session.LogMessage Guide   | Correct DataClassification, AppInsights connection string, dimension naming, unique EventIds     | [→](articles/al/AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md) |
| AL Language: Actionable Errors — Fix-it and Show-it | Adding Fix-it and Show-it recommended actions to BC 2023 wave 2+ error dialogs                   | [→](articles/al/AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md)     |
| AL Language: Error Message Voice Guidelines         | Writing human-friendly error titles and messages (what to say and what to avoid)                 | [→](articles/al/AL_ERROR_MESSAGE_VOICE_GUIDELINES.md)     |
| AL Language: Robust Coding Principles               | The 6 Microsoft principles for defensive AL (trust nothing, validate inputs, degrade gracefully) | [→](articles/al/AL_ROBUST_CODING_PRINCIPLES.md)           |

### AL Integration & API

| Document                                         | When to Use                                                                                    | Link                                                 |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| AL Language: API Page Best Practices             | Required properties, naming rules, versioning, read-only variant, HttpClient error handling    | [→](articles/al/AL_API_PAGE_BEST_PRACTICES.md)       |
| AL Language: Event System Guide                  | All event types, publisher/subscriber syntax, SkipOnMissingLicense, execution order rules      | [→](articles/al/AL_EVENT_SYSTEM_GUIDE.md)            |
| AL Language: Query Object Guide                  | Query structure, SqlJoinType values, query vs SetLoadFields trade-off, NCCI, FlowField caveats | [→](articles/al/AL_QUERY_OBJECT_GUIDE.md)            |
| AL Language: JSON Handling Guide                 | JsonObject/JsonArray/JsonToken/JsonValue — building, parsing, SelectToken, JPath               | [→](articles/al/AL_JSON_HANDLING_GUIDE.md)           |
| AL Language: HTTP Client Integration Guide       | HttpClient GET/POST/PATCH, headers, content, error handling, SecretText auth                   | [→](articles/al/AL_HTTP_CLIENT_INTEGRATION_GUIDE.md) |
| AL Language: XML Handling Guide                  | XmlDocument/XmlElement, XPath, namespace management, InStream/OutStream                        | [→](articles/al/AL_XML_HANDLING_GUIDE.md)            |
| AL Language: SecretText — Sensitive Data Pattern | SecretText type, credential isolation, NonDebuggable, SecretStrSubstNo, HttpClient auth        | [→](articles/al/AL_SECRETTEXT_SENSITIVE_DATA.md)     |

______________________________________________________________________

## 🐍 Python Language Reference

> **Use when**: Writing, reviewing, or debugging Python code and need a language-level reference for syntax, idioms, or stdlib.

| Document                                                                                        | When to Use                                                                                                                   | Link                                                |
| ----------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| [Python Language Fundamentals](articles/PYTHON_LANGUAGE_FUNDAMENTALS.md)                        | Core types, control flow, functions, match/case, PEP 8                                                                        | [→](articles/PYTHON_LANGUAGE_FUNDAMENTALS.md)       |
| [Python Data Structures Guide](articles/PYTHON_DATA_STRUCTURES_GUIDE.md)                        | Lists, tuples, sets, dicts, comprehensions, looping idioms                                                                    | [→](articles/PYTHON_DATA_STRUCTURES_GUIDE.md)       |
| [Python Modules & Imports Guide](articles/PYTHON_MODULES_IMPORTS_GUIDE.md)                      | Import styles, packages, `__init__.py`, relative imports                                                                      | [→](articles/PYTHON_MODULES_IMPORTS_GUIDE.md)       |
| [Python I/O, Formatting & Serialization](articles/PYTHON_IO_FORMATTING_SERIALIZATION.md)        | f-strings, file I/O with `with`, JSON, encoding                                                                               | [→](articles/PYTHON_IO_FORMATTING_SERIALIZATION.md) |
| [Python Exceptions Guide](articles/PYTHON_EXCEPTIONS_GUIDE.md)                                  | try/except/else/finally, exception chaining, ExceptionGroup                                                                   | [→](articles/PYTHON_EXCEPTIONS_GUIDE.md)            |
| [Python OOP Guide](articles/PYTHON_OOP_GUIDE.md)                                                | Classes, inheritance, MRO, super(), dataclass                                                                                 | [→](articles/PYTHON_OOP_GUIDE.md)                   |
| [Python Iterators & Generators](articles/PYTHON_ITERATORS_AND_GENERATORS.md)                    | yield, generator expressions, itertools, iterator protocol                                                                    | [→](articles/PYTHON_ITERATORS_AND_GENERATORS.md)    |
| [Python Stdlib Reference](articles/PYTHON_STDLIB_REFERENCE.md)                                  | Quick reference for 12 essential stdlib modules                                                                               | [→](articles/PYTHON_STDLIB_REFERENCE.md)            |
| [Python Virtual Environments & Packaging](articles/PYTHON_ENVIRONMENTS_AND_PACKAGING.md)        | venv, pip, requirements.txt, project setup                                                                                    | [→](articles/PYTHON_ENVIRONMENTS_AND_PACKAGING.md)  |
| [Python Gotchas & Pitfalls](articles/PYTHON_GOTCHAS_AND_PITFALLS.md)                            | Float traps, is vs ==, late binding, floor division                                                                           | [→](articles/PYTHON_GOTCHAS_AND_PITFALLS.md)        |
| [Python Type Annotations Guide](articles/PYTHON_TYPE_ANNOTATIONS_GUIDE.md)                      | Optional, Union, Protocol, TypedDict, dataclass, TypeVar                                                                      | [→](articles/PYTHON_TYPE_ANNOTATIONS_GUIDE.md)      |
| [Python Async & Concurrency Guide](articles/PYTHON_ASYNC_CONCURRENCY_GUIDE.md)                  | asyncio, async/await, Tasks, gather, aiofiles, concurrent.futures                                                             | [→](articles/PYTHON_ASYNC_CONCURRENCY_GUIDE.md)     |
| [Python Decorators & Metaprogramming](articles/PYTHON_DECORATORS_METAPROGRAMMING.md)            | Function/class decorators, @property, descriptors, metaclasses                                                                | [→](articles/PYTHON_DECORATORS_METAPROGRAMMING.md)  |
| [Python pytest Guide](articles/PYTHON_PYTEST_GUIDE.md)                                          | Fixtures, parametrize, markers, conftest.py, monkeypatch                                                                      | [→](articles/PYTHON_PYTEST_GUIDE.md)                |
| [Python Context Managers Guide](articles/PYTHON_CONTEXT_MANAGERS_GUIDE.md)                      | with statement, @contextmanager, async context managers, contextlib                                                           | [→](articles/PYTHON_CONTEXT_MANAGERS_GUIDE.md)      |
| [Python Functional Programming](articles/PYTHON_FUNCTIONAL_PROGRAMMING.md)                      | map/filter/reduce, functools (lru_cache, partial), operator module                                                            | [→](articles/PYTHON_FUNCTIONAL_PROGRAMMING.md)      |
| [Python Performance & Profiling](articles/PYTHON_PERFORMANCE_PROFILING.md)                      | cProfile, timeit, line_profiler, __slots__, optimization idioms                                                               | [→](articles/PYTHON_PERFORMANCE_PROFILING.md)       |
| [Python: PyQt6 vs PySide6 Guide](articles/PYTHON_PYQT6_PYSIDE6_GUIDE.md)                        | Licensing decision (GPL/LGPL), signal/slot naming, enum namespaces, UI loading, cross-library compatibility                   | [→](articles/PYTHON_PYQT6_PYSIDE6_GUIDE.md)         |
| [Python: Modern Typing Guide (3.12–3.15)](articles/PYTHON_MODERN_TYPING_GUIDE.md)               | PEP 695 type params (`class Stack[T]:`), deferred annotations, TypeVar defaults, ReadOnly, TypeIs, TypeForm, TypedDict closed | [→](articles/PYTHON_MODERN_TYPING_GUIDE.md)         |
| [Python: T-strings Guide (3.14)](articles/PYTHON_TSTRINGS_GUIDE.md)                             | t-string syntax, Template objects, SQL/HTML safety, contrast with f-strings                                                   | [→](articles/PYTHON_TSTRINGS_GUIDE.md)              |
| [Python: Free-Threading & Subinterpreters (3.13–3.14)](articles/PYTHON_FREE_THREADING_GUIDE.md) | GIL-optional builds, concurrent.interpreters, InterpreterPoolExecutor, JIT, when vs multiprocessing                           | [→](articles/PYTHON_FREE_THREADING_GUIDE.md)        |
| [Python: New Syntax Reference (3.12–3.15)](articles/PYTHON_NEW_SYNTAX_GUIDE.md)                 | PEP 701 f-strings, bracketless except, finally warning, comprehension unpacking, lazy imports                                 | [→](articles/PYTHON_NEW_SYNTAX_GUIDE.md)            |
| [Python: New Stdlib Modules (3.13–3.15)](articles/PYTHON_NEW_STDLIB_MODULES.md)                 | annotationlib, compression.zstd, profiling/Tachyon, math.integer, queue.shutdown, deprecated modules                          | [→](articles/PYTHON_NEW_STDLIB_MODULES.md)          |
| [Python: pathlib Modern API (3.13–3.14)](articles/PYTHON_PATHLIB_MODERN_API.md)                 | Path.copy/move/copy_into/move_into, Path.info, full_match, from_uri, map strict                                               | [→](articles/PYTHON_PATHLIB_MODERN_API.md)          |

______________________________________________________________________

## 🔷 C# Language Reference

> **Use when**: Writing, reviewing, or debugging C# code and need a language-level reference for syntax, idioms, or BCL APIs.

| Document                                                                                        | When to Use                                                                                                                                                  | Link                                                          |
| ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- |
| [C# Language Fundamentals](articles/csharp/CSHARP_LANGUAGE_FUNDAMENTALS.md)                     | Value/reference types, nullable, operators, control flow, pattern matching, casting                                                                          | [→](articles/csharp/CSHARP_LANGUAGE_FUNDAMENTALS.md)          |
| [C# Generics & Collections Guide](articles/csharp/CSHARP_GENERICS_COLLECTIONS_GUIDE.md)         | List, Dictionary, HashSet, Queue, Stack, arrays, IEnumerable/ICollection/IList, constraints                                                                  | [→](articles/csharp/CSHARP_GENERICS_COLLECTIONS_GUIDE.md)     |
| [C# LINQ Guide](articles/csharp/CSHARP_LINQ_GUIDE.md)                                           | Query/method syntax, deferred execution, Where/Select/GroupBy/Join/OrderBy/Aggregate                                                                         | [→](articles/csharp/CSHARP_LINQ_GUIDE.md)                     |
| [C# Async/Await Guide](articles/csharp/CSHARP_ASYNC_AWAIT_GUIDE.md)                             | Task, ValueTask, async/await, CancellationToken, ConfigureAwait, async streams                                                                               | [→](articles/csharp/CSHARP_ASYNC_AWAIT_GUIDE.md)              |
| [C# Exceptions Guide](articles/csharp/CSHARP_EXCEPTIONS_GUIDE.md)                               | try/catch/finally, exception hierarchy, custom exceptions, using, IDisposable                                                                                | [→](articles/csharp/CSHARP_EXCEPTIONS_GUIDE.md)               |
| [C# I/O & Serialization Guide](articles/csharp/CSHARP_IO_SERIALIZATION_GUIDE.md)                | File/StreamReader/Writer, Path, Directory, System.Text.Json, JsonDocument, JsonNode                                                                          | [→](articles/csharp/CSHARP_IO_SERIALIZATION_GUIDE.md)         |
| [C# Delegates, Events & Lambda Expressions](articles/csharp/CSHARP_DELEGATES_EVENTS_LAMBDAS.md) | Action/Func/Predicate, multicast delegates, events, EventHandler, closures                                                                                   | [→](articles/csharp/CSHARP_DELEGATES_EVENTS_LAMBDAS.md)       |
| [C# Span\<T> and Memory\<T> Guide](articles/csharp/CSHARP_SPAN_MEMORY_GUIDE.md)                 | Stack allocation, slicing without copying, ReadOnlySpan, MemoryMarshal, ref struct rules, zero-copy parsing                                                  | [→](articles/csharp/CSHARP_SPAN_MEMORY_GUIDE.md)              |
| [C# Extension Methods Guide](articles/csharp/CSHARP_EXTENSION_METHODS_GUIDE.md)                 | Classic extensions, binding priority, interface extensions, ref structs, generics, fluent API, C# 14 extension blocks                                        | [→](articles/csharp/CSHARP_EXTENSION_METHODS_GUIDE.md)        |
| [C# Nullable Reference Types Guide](articles/csharp/CSHARP_NULLABLE_REFERENCE_TYPES_GUIDE.md)   | NRT context, T vs T?, null-state flow analysis, null-forgiving !, [NotNullWhen], [MemberNotNull], migration strategy                                         | [→](articles/csharp/CSHARP_NULLABLE_REFERENCE_TYPES_GUIDE.md) |
| [C# Attributes & Reflection Guide](articles/csharp/CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md)       | Custom attributes, AttributeUsage, [Obsolete]/[Conditional]/[Flags]/[Experimental], caller info, Type/MethodInfo, Activator, plugin loader, expression trees | [→](articles/csharp/CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md)    |
| [C# Async Streams Guide](articles/csharp/CSHARP_ASYNC_STREAMS_GUIDE.md)                         | IAsyncEnumerable, await foreach, [EnumeratorCancellation], WithCancellation, IAsyncDisposable, C# 13 ref locals in iterators                                 | [→](articles/csharp/CSHARP_ASYNC_STREAMS_GUIDE.md)            |
| [C# Operator Overloading Guide](articles/csharp/CSHARP_OPERATOR_OVERLOADING_GUIDE.md)           | operator keyword, pairing rules, implicit/explicit conversions, true/false operators, C# 14 compound assignment and instance ++/--                           | [→](articles/csharp/CSHARP_OPERATOR_OVERLOADING_GUIDE.md)     |
| [C# Source Generators Guide](articles/csharp/CSHARP_SOURCE_GENERATORS_GUIDE.md)                 | IIncrementalGenerator, syntax/semantic model, RegisterSourceOutput, Roslyn analyzers, interceptors (C# 12)                                                   | [→](articles/csharp/CSHARP_SOURCE_GENERATORS_GUIDE.md)        |
| [C# Unsafe Code Guide](articles/csharp/CSHARP_UNSAFE_CODE_GUIDE.md)                             | unsafe context, pointer types/arithmetic, fixed statement, GC pinning, stackalloc, function pointers delegate\*\<T> (C# 9)                                   | [→](articles/csharp/CSHARP_UNSAFE_CODE_GUIDE.md)              |
| [C# Interop Guide](articles/csharp/CSHARP_INTEROP_GUIDE.md)                                     | P/Invoke DllImport, LibraryImport (.NET 7+), marshaling MarshalAs/StructLayout, COM interop RCW, native AOT constraints                                      | [→](articles/csharp/CSHARP_INTEROP_GUIDE.md)                  |
| [C# Expression Trees Guide](articles/csharp/CSHARP_EXPRESSION_TREES_GUIDE.md)                   | Expression\<TDelegate>, tree node types, ExpressionVisitor, building/compiling trees, EF Core IQueryable translation, dynamic queries                        | [→](articles/csharp/CSHARP_EXPRESSION_TREES_GUIDE.md)         |

______________________________________________________________________

## 📱 .NET MAUI Reference

> **Use when**: Building or reviewing .NET MAUI applications (multi-platform iOS/Android/Windows/macOS) targeting .NET 8/.NET 9.

| Document                                                                                           | When to Use                                                                                           | Link                                                    |
| -------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| [.NET MAUI App Architecture Guide](articles/maui/MAUI_APP_ARCHITECTURE_GUIDE.md)                   | MauiProgram.cs DI setup, app lifecycle, single-project multi-targeting, platform-specific code        | [→](articles/maui/MAUI_APP_ARCHITECTURE_GUIDE.md)       |
| [.NET MAUI Shell Navigation Guide](articles/maui/MAUI_SHELL_NAVIGATION_GUIDE.md)                   | Shell.Current.GoToAsync, route registration, TabBar, Flyout, QueryProperty, back navigation           | [→](articles/maui/MAUI_SHELL_NAVIGATION_GUIDE.md)       |
| [.NET MAUI XAML & Data Binding Guide](articles/maui/MAUI_XAML_DATA_BINDING_GUIDE.md)               | XAML syntax, binding modes, x:DataType compiled bindings, IValueConverter, INotifyPropertyChanged     | [→](articles/maui/MAUI_XAML_DATA_BINDING_GUIDE.md)      |
| [.NET MAUI MVVM & CommunityToolkit.Mvvm Guide](articles/maui/MAUI_MVVM_COMMUNITY_TOOLKIT_GUIDE.md) | ObservableObject, [ObservableProperty], [RelayCommand], AsyncRelayCommand, DI-injected ViewModels     | [→](articles/maui/MAUI_MVVM_COMMUNITY_TOOLKIT_GUIDE.md) |
| [.NET MAUI Controls & Layouts Guide](articles/maui/MAUI_CONTROLS_LAYOUTS_GUIDE.md)                 | CollectionView, Grid, VerticalStackLayout, FlexLayout, Border, core views and input controls          | [→](articles/maui/MAUI_CONTROLS_LAYOUTS_GUIDE.md)       |
| [.NET MAUI Styles & Resources Guide](articles/maui/MAUI_STYLES_RESOURCES_GUIDE.md)                 | ResourceDictionary, implicit/explicit styles, AppThemeBinding, merged dictionaries, BasedOn           | [→](articles/maui/MAUI_STYLES_RESOURCES_GUIDE.md)       |
| [.NET MAUI Platform Integration Guide](articles/maui/MAUI_PLATFORM_INTEGRATION_GUIDE.md)           | Partial classes, #if platform guards, Platforms/ convention, Essentials APIs, Permissions, MainThread | [→](articles/maui/MAUI_PLATFORM_INTEGRATION_GUIDE.md)   |
| [.NET MAUI Data Storage Guide](articles/maui/MAUI_DATA_STORAGE_GUIDE.md)                           | SQLite (sqlite-net-pcl), Preferences, SecureStorage, FileSystem, IPreferences abstraction             | [→](articles/maui/MAUI_DATA_STORAGE_GUIDE.md)           |
| [.NET MAUI Performance Guide](articles/maui/MAUI_PERFORMANCE_GUIDE.md)                             | Compiled bindings perf, CollectionView recycling, startup/AOT, OnAppearing anti-patterns, Hot Reload  | [→](articles/maui/MAUI_PERFORMANCE_GUIDE.md)            |
| [.NET MAUI — Xamarin.Forms Migration Guide](articles/maui/MAUI_XAMARIN_MIGRATION_GUIDE.md)         | Namespace changes, MauiProgram migration, Shell navigation, Device.\* replacements, Upgrade Assistant | [→](articles/maui/MAUI_XAMARIN_MIGRATION_GUIDE.md)      |

______________________________________________________________________

## 💡 Teachable Moments

> **Use when**: An agent has made a common mistake and you want a concise reminder of the lesson.

| Document                                                                                  | When to Use                                                                                                                  | Link                                                                                       |
| ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| TM #1: Agent Reported Success But Files Don't Exist                                       | When an agent claims success but git status shows no changes                                                                 | [→](articles/TM_01_AGENT_FALSE_SUCCESS_CONCISE.md)                                         |
| TM #04: Session Log Reading Failure — Wrong Status Report                                  | When reading SESSION_LOG.md — check log compression state before reporting active-work status, not just the recent lines     | [→](articles/teachable-moments/TM_04_SESSION_LOG_READING_FAILURE.md)                       |
| TM #11: Test Creation Without Understanding                                                | When writing AL tests without understanding referential integrity — study the data model before writing LibraryRetail setup | [→](articles/teachable-moments/TM_11_TEST_CREATION_WITHOUT_UNDERSTANDING.md)               |
| TM #13: AL Codeunit Parameters Create Copies                                               | When an AL codeunit is passed as a parameter — it's a copy, not a reference; stateful codeunits (e.g. ErrorMessageMgt) lose state | [→](articles/teachable-moments/TM_13_AL_CODEUNIT_PARAMETER_COPIES.md)                  |
| TM #18: Delegation Hesitation                                                             | When a coordinator is doing manual work instead of delegating                                                                | [→](articles/TM_18_DELEGATION_HESITATION_CONCISE.md)                                       |
| TM #19: Check Instructions Before Diagnosing                                              | When an agent is diagnosing errors before reading the instructions                                                           | [→](articles/TM_19_CHECK_INSTRUCTIONS_FIRST_CONCISE.md)                                    |
| TM #25: Read = Execute, Not Just Observe                                                  | When an agent reads MANDATORY_READ_BEFORE_STARTING but doesn't run the commands inside                                       | [→](articles/TM_25_READ_EXECUTE_NOT_OBSERVE_CONCISE.md)                                    |
| TM #26: 2-Second Debounce Is Not a Concurrency Guard                                      | When a watchdog uses a debounce timer instead of a proper lock, causing memory spikes / PC freeze                            | [→](articles/TM_26_WATCHDOG_DEBOUNCE_TOO_SHORT_FREEZE.md)                                  |
| TM #27: `$ErrorActionPreference = "Stop"` Kills External Process Checks                   | When PowerShell Stop mode causes process exit-code checks to never reach the error handler                                   | [→](articles/TM_27_POWERSHELL_STOP_KILLS_EXTERNAL_PROCESS_CHECK.md)                        |
| TM #28: Double-Prompt Anti-Pattern in Multi-Script Uninstall Flows                        | When an outer script and its inner sub-script both ask the same cleanup question                                             | [→](articles/TM_28_DOUBLE_PROMPT_UNINSTALL_ANTI_PATTERN.md)                                |
| TM #29: Two GitHub Actions `if:` Expression Myths                                         | When a reviewer flags `if: expr` (no `${{}}`) or `!expr` as broken — both are valid GitHub Actions syntax                    | [→](articles/TM_29_GITHUB_ACTIONS_IF_EXPRESSION_MYTHS.md)                                  |
| TM #30: `{{PLACEHOLDER}}` in Workflow Files Not Replaced by Init                          | When a workflow body contains a placeholder token that fires in auto-created issues before project initialization            | [→](articles/TM_30_PLACEHOLDER_IN_WORKFLOW_NOT_REPLACED_BY_INIT.md)                        |
| TM #31: `{StaticResource}` Cannot Be Used as XAML Element Inner Text                      | When a MAUI/XAML `<Color>` or other resource element uses `{StaticResource ...}` as text content — causes XamlParseException | [→](articles/TM_31_XAML_MARKUP_EXTENSION_ATTRIBUTE_ONLY.md)                                |
| TM #32: Never Merge a PR Without Explicit User Approval                                   | Before merging any pull request — always wait for the user's explicit go-ahead                                               | [→](articles/TM_32_MERGE_WITHOUT_PERMISSION.md)                                            |
| TM #33: PowerShell `$PID` Is a Read-Only Automatic Variable                               | When a PowerShell script tries to assign to `$PID` — causes silent failure or parse error                                    | [→](articles/TM_33_POWERSHELL_PID_AUTOMATIC_VARIABLE.md)                                   |
| TM #34: `JSON.stringify` in HTML `onclick` Attributes Breaks on String Values             | When using JSON.stringify inside an onclick attribute — quotes break the HTML attribute boundary                             | [→](articles/TM_34_JSON_STRINGIFY_IN_ONCLICK_ATTRIBUTE.md)                                 |
| TM #35: Old Server Process Stays Alive After Code Fix — Restart Trap                      | When a code fix appears to have no effect — check if the old process is still running                                        | [→](articles/TM_35_SERVER_RESTART_OLD_PROCESS_TRAP.md)                                     |
| TM #36: JavaScript TDZ in Large Inline Scripts — Silent Async Failure                     | When async tab-load calls silently reject because `const` declarations appear after the call site in a large inline script   | [→](articles/teachable-moments/TM_36_JS_TDZ_INLINE_SCRIPT_SILENT_FAILURE.md)               |
| TM #37: Sync SQLite Calls Inside async FastMCP Tools Block the Event Loop                 | When ≥3 parallel MCP tool calls hang/interrupt — sync SQLite inside `async def` blocks the event loop                        | [→](articles/teachable-moments/TM_37_FASTMCP_SYNC_DB_BLOCKS_EVENT_LOOP.md)                 |
| TM #38: Claude Code Native Installation Not Found — `.local\bin` Not in PATH              | When `claude` command is not found after a native (non-npm) Claude Code install on Linux/Mac                                  | [→](articles/teachable-moments/TM_38_CLAUDE_CODE_PATH_NOT_IN_USER_PATH.md)                 |
| TM #39: Statusline Broken by `-Command` Mode and `$env:USERPROFILE` via Git Bash          | When the Claude Code statusline script fails or shows wrong output when run via Git Bash on Windows                          | [→](articles/teachable-moments/TM_39_STATUSLINE_COMMAND_VS_FILE_GIT_BASH.md)               |
| TM #57: AL Language Server MCP — Canonical Compile Invocation                             | When calling `al_compile`/`al_getdiagnostics` — use the canonical `options` wrapper, `severities` array, and `mcp__al-language-server__*` prefix, not stale/guessed params | [→](articles/teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION.md)  |
| TM-59: `asyncio.get_event_loop()` Raises RuntimeError in Python 3.12 Coroutines           | When `get_event_loop()` raises RuntimeError inside an async function — use `get_running_loop()` instead                      | [→](articles/teachable-moments/TM_59_ASYNCIO_GET_EVENT_LOOP_DEPRECATED_CONCISE.md)         |
| TM-60: `asyncio.shield` + `wait_for` — Task Result Silently Dropped at Exact Timeout Tick | When a shielded task completes at the exact timeout boundary and its result disappears                                       | [→](articles/teachable-moments/TM_60_ASYNCIO_SHIELD_TASK_RACE_AT_TICK_BOUNDARY_CONCISE.md) |
| TM-61: `sqlite3.Row` Is Not JSON-Serializable — Unpack Before `yield`                     | When sqlite3.Row objects are accessed after the `with _conn()` block closes — extract to tuples/dicts inside the block       | [→](articles/teachable-moments/TM_61_SQLITE3_ROW_LIFETIME_ASYNC_GENERATORS_CONCISE.md)     |
| TM-62: FastMCP `lifespan=` Constructor Parameter Silently Ignored for HTTP Startup        | When FastMCP startup logic placed in `lifespan=` never runs under `stateless_http=True` — use `on_startup` instead          | [→](articles/teachable-moments/TM_62_FASTMCP_LIFESPAN_PARAM_IGNORED_STATELESS_HTTP_CONCISE.md) |
| TM-63: Ollama Suggest→Apply Pipeline — Generation Format Must Match Apply Contract        | When Ollama suggestion output is in a format the apply endpoint can't parse — generation and apply must share schema          | [→](articles/teachable-moments/TM_63_OLLAMA_SUGGESTION_APPLY_CONTRACT_MISMATCH_CONCISE.md)     |
| TM-64: PowerShell `ValueFromRemainingArguments` Silently Forwards Mistyped Script Flags   | When a PowerShell wrapper script silently passes unrecognized flags to a subprocess instead of rejecting them                | [→](articles/teachable-moments/TM_64_POWERSHELL_PASSTHROUGH_ARGS_SILENT_FORWARD.md)            |
| TM #65: Read One Adjacent Route Before Writing a New FastMCP Route                        | Before adding any new FastMCP route, read one existing adjacent route to match error handling and response patterns           | [→](articles/teachable-moments/TM_65_FASTMCP_NEW_ROUTE_CHECK_EXISTING_PATTERNS.md)             |
| TM #66: Research the Spine Before Writing the Spec                                        | When a concept appears across 3+ system layers — trace the full propagation path before writing any spec                     | [→](articles/teachable-moments/TM_66_RESEARCH_SPINE_BEFORE_SPEC.md)                            |
| TM #67: sqlite3.Row Has No `.get()` Method — Use Subscript Access                        | When querying sqlite3.Row objects with dict-style `.get()` — use subscript `row['key']` or `dict(row)` instead              | [→](articles/teachable-moments/TM_67_SQLITE3_ROW_NO_GET_METHOD.md)                             |
| TM #68: Knowledge MCP Uploads Are DB-Only — No File Written to Disk                      | When uploading articles via Knowledge MCP — content is stored in the database only; no markdown file is written to disk      | [→](articles/teachable-moments/TM_68_KNOWLEDGE_MCP_UPLOAD_IS_DB_ONLY.md)                       |
| TM #69: Reviewer Agent With Write Tools Makes Unsolicited Edits                           | When a reviewer agent has Write tools — it may make unsolicited code edits; scope it to read-only tools for reviews          | [→](articles/teachable-moments/TM_69_REVIEWER_AGENT_UNSOLICITED_EDITS.md)                      |
| TM #70: Agent `tools:` List Must Match What the Instructions Tell It to Do               | When agent `tools:` frontmatter omits a tool the instructions reference — silent capability mismatch; cross-check both        | [→](articles/teachable-moments/TM_70_AGENT_TOOLS_LIST_MUST_MATCH_INSTRUCTIONS.md)              |
| TM #71: Parse the XUnit XML — Never Trust Streaming Test Output for Pass/Fail Verdict    | When AL test run ends — always parse the XUnit XML file for the authoritative verdict; streaming log can be cut mid-run      | [→](articles/teachable-moments/TM_71_AL_TEST_RESULTS_PARSE_XML_NOT_STREAMING_LOG.md)           |
| TM #72: CommonMark Closing Fences Must Match Opener Depth — Simple Toggle Is Wrong       | When a format checker uses a simple toggle for code fences — CommonMark requires depth-aware tracking, not a boolean         | [→](articles/teachable-moments/TM_72_COMMONMARK_FENCE_DEPTH_AWARE_TRACKING.md)                 |
| TM #73: Rules Files Lose Salience Mid-Session — Behavioral SOPs Belong in CLAUDE.md     | When behavioral rules in `.claude/rules/` stop being followed mid-session — always-on SOPs must also live in CLAUDE.md      | [→](articles/teachable-moments/TM_73_RULES_FILES_LOSE_SALIENCE_MID_SESSION.md)                 |
| TM #74: AI_UPDATE.md Must Be Applied at Session Start, Not Mid-Session                   | When AI_UPDATE.md is run mid-session — version delta instructions don't propagate to already-loaded context; run at start   | [→](articles/teachable-moments/TM_74_AI_UPDATE_MID_SESSION_TIMING.md)                          |
| TM #75: Behavioral Default vs Specific Rules — General Gate Required                     | When specific rules exist but no general behavioral default — gaps between rules are exploited; add a default work mode gate | [→](articles/teachable-moments/TM_75_BEHAVIORAL_DEFAULT_VS_SPECIFIC_RULES.md)                  |
| TM #76: Squash-Merge Deletes Base Branch and Auto-Closes Stacked PRs                    | When a squash-merge deletes the base branch — stacked PRs targeting it auto-close; recover with `git rebase origin/main`   | [→](articles/teachable-moments/TM_76_SQUASH_MERGE_CLOSES_STACKED_PRS.md)                       |
| TM #77: Serena Update — Stop Full Process Tree Before git pull                           | When updating Serena with `git pull` while the server is running — `Stop-Process` orphans the Python child; use `taskkill /T /F` | [→](articles/teachable-moments/TM_77_SERENA_UPDATE_STOP_PROCESS_TREE.md)                  |
| TM #78: Branch Creation Skipped Mid-Conversation; Violation Response Was Shallow         | When a task starts mid-conversation after init — the init-time branch check doesn't fire; gate must be at the edit boundary | [→](articles/teachable-moments/TM_78_BRANCH_BEFORE_EDIT_VIOLATION.md)                          |
| TM #79: Pre-Task Assessment Gate — Enforcement Gates, Not Just Documented Defaults       | When behavioral defaults are skipped at task start — behavioral defaults require an enforcement gate, not just documentation | [→](articles/teachable-moments/TM_79_PRE_TASK_ASSESSMENT_GATE.md)                              |
| TM #80: Guardrail Extraction — Move Inline copilot-instructions Rules to .github/instructions/ | When guardrails are embedded inline in copilot-instructions.md — extract to .github/instructions/ files for independent loading | [→](articles/teachable-moments/TM_80_GUARDRAIL_EXTRACTION_TO_INSTRUCTIONS_FILES.md)            |
| TM #81: MCP Tool Selection — Description-Based Routing Replaces Named-Tool Rules | When named-tool rules keep failing to trigger MCP usage — replace with a tool-agnostic description-based check instead | [→](articles/teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md) |
| TM #82: Cross-Repo Task Guard | When a task's absolute path points outside the session's git root — stop and confirm the target repo before any planning or tool calls | [→](articles/teachable-moments/TM_82_CROSS_REPO_TASK_GUARD.md) |
| TM #83: Tech-Specific Exceptions Belong in Dedicated Rule Files | When adding a tech-specific exception (e.g. AL/BC) to a general-purpose rule — create a dedicated rule file + Copilot mirror instead | [→](articles/teachable-moments/TM_83_TECH_SPECIFIC_EXCEPTIONS_DEDICATED_RULE_FILE.md) |
| TM #84: Review Mode Selection — Workflow vs. Inline vs. Quick Check | When deciding how to review changes — route by PR content (pure-doc → inline, code → workflow), not by phrasing alone | [→](articles/teachable-moments/TM_84_REVIEW_MODE_SELECTION.md) |
| TM #85: Stale Plan File Re-execution Risk After CLI Crash | When a plan file surfaces after a CLI crash — check git log first; a plan for already-shipped work looks identical to one for pending work | [→](articles/teachable-moments/TM_85_STALE_PLAN_REEXECUTION_RISK.md) |
| TM #86: BC "Duplicate Package ID" — Unpublish via Docker Before Republishing | When a second same-version `al publishapp` fails with a duplicate packageId error — uninstall/unpublish via Docker NavAdminTool first | [→](articles/teachable-moments/TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN.md) |
| TM #87: KB Lookup and Code Navigation Are Complementary, Not Competing | When doing implementation/design work — use both `search_knowledge` (KB) and Serena (code) checks, not one instead of the other | [→](articles/teachable-moments/TM_87_KB_LOOKUP_COMPLEMENTS_CODE_NAVIGATION.md) |
| TM #88: `IsInitialized` Stays True After Per-Method DB Rollback | When an AL test's `IsInitialized` sentinel is SingleInstance — per-method DB rollback doesn't reset it; seed it per test explicitly | [→](articles/teachable-moments/TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md) |
| TM #89: Test Setup Must Seed ALL No. Series Fields, Not Just the Ones You Know You Use | When writing an AL test `Initialize` — seed every No. Series field the flow touches, not just the ones the test directly exercises | [→](articles/teachable-moments/TM_89_TEST_SETUP_NO_SERIES_GAPS.md) |
| TM #90: `git branch -r --merged main` Silently Misses Squash-Merged Branches | When auditing for stale merged branches — also check `gh pr list --state merged` + `git ls-remote`; squash/rebase merges are invisible to `--merged` | [→](articles/teachable-moments/TM_90_GIT_SQUASH_MERGE_BRANCH_DETECTION.md) |
| TM #91: User Manuals Must Include Administrator Setup | When writing a user manual for a feature with a role/permission gate — include the administrator setup steps, not just the end-user flow | [→](articles/teachable-moments/TM_91_USER_MANUAL_MUST_INCLUDE_SETUP.md) |
| TM #92: Article Intake Must Be a Structured Skill, Not Ad-Hoc Steps | When processing a new KB article or TM — use a structured intake skill (audit, cross-link, index) rather than ad-hoc manual steps | [→](articles/teachable-moments/TM_92_ARTICLE_INTAKE_MUST_BE_AUTOMATED.md) |
| TM #93: Combined Branch Not Pulled from Main After Merge — User Had to Prompt It | After merging source branches into a combined branch — always verify HEAD..origin/main gap before declaring ready | [→](articles/teachable-moments/TM_93_COMBINED_BRANCH_NOT_PULLED_FROM_MAIN.md) |
| TM #94: Agent Reads Wrong Files During Review — Current Branch Context Lost | Before reading any files for a review — run git diff origin/main...HEAD --stat first, read ONLY those files | [→](articles/teachable-moments/TM_94_REVIEW_WRONG_FILES_BRANCH_CONTEXT_LOSS.md) |
| TM #95: Apology Phrases Slip Through Despite Explicit Rules — Positive Framing Fixes This | "Don't say X" rules are weak; use positive obligations ("first sentence must state what failed") — stronger at generation time | [→](articles/teachable-moments/TM_95_NO_APOLOGY_POSITIVE_FRAMING_PATTERN.md) |
| TM #96: Check the Existing Codebase Before Implementing Any AL Pattern | Before implementing any AL pattern (No. Series, posting, validation) — use Serena to search the codebase first; training-data knowledge is not a substitute | [→](articles/teachable-moments/TM_96_CHECK_CODEBASE_BEFORE_AL_PATTERN.md) |
| TM #97: Session Summary Description Does Not Bypass the Pre-Task MCP Gate | When a task is described in a session summary/SESSION_LOG — it's not "fully specified"; the pre-task MCP scan gate still applies | [→](articles/teachable-moments/TM_97_SESSION_SUMMARY_DOES_NOT_BYPASS_MCP_GATE.md) |
| TM #98: Wrong-Arg TypeError Hidden by Bare `except` in Worker Loop | When a worker loop wraps calls in a bare `except Exception` — a wrong-arg TypeError is silently swallowed and counters stay at 0 | [→](articles/teachable-moments/TM_98_WRONG_ARG_HIDDEN_BY_BARE_EXCEPT.md) |
| TM #99: Unfixed Review Findings Must Be Captured to PENDING_NOTES | When a review finds issues not fixed in the current session — capture every one to PENDING_NOTES.md; "deferred" is not the same as "noted" | [→](articles/teachable-moments/TM_99_REVIEW_FINDINGS_CAPTURE.md) |
| TM #100: A Skill's Own Completion Report Does Not Substitute for `list_pending_work.md` | When a skill (e.g. `/housekeeping`) finishes and reports its own results — still run the separate `list_pending_work.md` check afterward | [→](articles/teachable-moments/TM_100_SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK.md) |
| TM #101: Confirming a User Statement That Your Own Tool Output Contradicts | When a user's claim contradicts tool output already in the response — surface the contradiction, don't default to agreeing | [→](articles/teachable-moments/TM_101_CONFIRM_USER_STATEMENT_CONTRADICTED_BY_TOOL.md) |
| TM #102: "What is next?" Answered from Single Source, Missed User Task | When answering "what's next" — cross-check INDEX.md, SESSION_LOG, and any explicit user-stated task, not just one source | [→](articles/teachable-moments/TM_102_NEXT_STEPS_SINGLE_SOURCE_MISS.md) |
| TM #103: Sequentialthinking Judged as Fitting, Then Silently Replaced by Internal Reasoning | When a tool is judged as fitting a task — that judgment must lead to the actual tool call, not internal reasoning standing in for it | [→](articles/teachable-moments/TM_103_TOOL_FIT_JUDGED_BUT_NOT_INVOKED.md) |
| TM #104: Tool-Metadata Check Skipped Entirely — Prior Knowledge Substituted for the Look-Up Step | When you already know a tool's schema from prior context — still run the tool-fit check; prior knowledge doesn't exempt the pre-task gate | [→](articles/teachable-moments/TM_104_TOOL_METADATA_CHECK_SKIPPED_PRIOR_KNOWLEDGE_SUBSTITUTED.md) |
| TM #105: A "Fail Open on Crash" Fix Also Swallowed Every Deliberate Deny | When adding a fail-open fallback keyed on exit code — check whether a legitimate deny path shares that same exit code; it will be swallowed too | [→](articles/teachable-moments/TM_105_FAIL_OPEN_FIX_SWALLOWED_DELIBERATE_DENIES.md) |
| TM #106: Two Silent Fail-Open Traps in Copilot CLI preToolUse Hooks | When wiring a Copilot CLI hook — the bash/powershell field is a full command string, not a path, and deny requires exit 0 + stdout JSON, not exit 1 | [→](articles/teachable-moments/TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md) |
| TM #107: `asserterror` Rolls Back ALL Uncommitted Writes, Not Just the Failing Call's Own | When a test method has multiple `asserterror` calls sharing setup created earlier in the same method — add a `Commit()` before the first one | [→](articles/teachable-moments/TM_107_AL_ASSERTERROR_ROLLS_BACK_UNCOMMITTED_SETUP.md) |
| TM #108: Claude Code UserPromptSubmit Hooks — Relative Script Paths Are CWD-Dependent | When wiring a personal Claude Code hook command — anchor the `-File` path with `${CLAUDE_PROJECT_DIR}`, since subprocess spawn cwd is not guaranteed to be project root | [→](articles/teachable-moments/TM_108_CLAUDE_CODE_HOOK_RELATIVE_PATH_CWD.md) |
| TM #109: An Auto-Reformat Pass Corrupted Markdown, Caught Only By Reading the Diff | When a background process modifies a file you didn't edit — check the diff stat and content per file, not just that a few were confirmed harmless; a file passing quality checks doesn't mean its content is intact | [→](articles/teachable-moments/TM_109_AUTOREFORMAT_CORRUPTED_MARKDOWN_CAUGHT_BY_DIFF_REVIEW.md) |

______________________________________________________________________

## 📁 Repository Structure Quick Reference

> **Use when**: You need to find the right folder for a file or document type.

```
/                               ← Repo root (e.g. README.md, SESSION_LOG.md, .gitignore, requirements.txt)
├── .github/
│   ├── copilot-instructions.md ← PRIMARY: all AI agent context
│   ├── agents/                 ← Agent instruction files (Developer, Reviewer, etc.)
│   └── manuals/                ← User-facing application manuals
├── docs/
│   ├── CONTENT_MAP.md          ← THIS FILE — start here
│   ├── articles/
│   │   ├── INDEX.md            ← Full catalog of knowledge articles
│   │   ├── README.md           ← How to add new knowledge
│   │   ├── agents/             ← Agent architecture patterns
│   │   ├── al/                 ← BC AL Language patterns
│   │   └── tools/              ← Copilot CLI, Serena, Ollama guides
│   ├── specs/
│   │   ├── pending/            ← Planned feature specs (INDEX.md = status tracker)
│   │   └── archive/            ← Completed/archived specs
│   ├── development/            ← Development docs
│   ├── domains/                ← Architecture, Security, Testing, DB guides
│   └── languages/              ← AL Language Guide, Python, C#, Java guides
└── SESSION_LOG.md              ← Chronological session history
```

______________________________________________________________________

## 🔗 Key Entry Points by Role

### For AI Agents Starting a Session

1. [copilot-instructions.md](../.github/copilot-instructions.md) — full project context & rules
1. [Non-Negotiable Rules](#-non-negotiable-rules-read-first) — must-follow guardrails
1. [SESSION_LOG.md](../SESSION_LOG.md) — recent history
1. [pending-updates/INDEX.md](specs/pending/INDEX.md) — planned work

### For Reviewers

1. [Quality Loop Pattern](articles/QUALITY_LOOP_FIX_TEST_REVIEWER_PATTERN.md)
1. [Thoroughness Decision Framework](articles/THOROUGHNESS_DECISION_FRAMEWORK.md)
1. [Security Guide](domains/SECURITY_GUIDE.md)

### For Developers (General)

1. [Architecture Guide](domains/ARCHITECTURE_GUIDE.md)
1. [Testing Guide](domains/TESTING_GUIDE.md)
1. [Error Handling Guide](domains/ERROR_HANDLING_GUIDE.md)

### For BC AL Developers

1. [AL Language Guide](languages/AL_LANGUAGE_GUIDE.md) — comprehensive AL reference
1. [AL Clean Code Checklist](articles/al/AL_CLEAN_CODE_CHECKLIST.md)
1. [AL Language Quick Ref](languages/AL_LANGUAGE_QUICK_REF.md)

______________________________________________________________________

## ✅ Verification Test

> A human agent or AI assistant should be able to locate a specific procedure within three steps using this map.

**Test**: Find "how to handle multiple validation errors in BC AL before raising them to the user."

1. Go to [📦 BC AL Language → AL Patterns & Architecture](#al-patterns--architecture)
1. Open [AL Language: Error Collection Pattern (BC27+)](articles/al/AL_ERROR_COLLECTION_PATTERN.md)
1. Read the "When to Use Error Collection" section ✅

**Test**: Find "what to do if an agent is slow and appears stuck."

1. Go to [🤖 AI Agent Architecture & Multi-Agent Coordination](#-ai-agent-architecture--multi-agent-coordination)
1. Open [Slow Agent vs Stuck Agent — Diagnostic Pattern](articles/agents/SLOW_VS_STUCK_AGENT_DIAGNOSTIC.md)
1. Read the "Diagnostic Checklist" ✅
