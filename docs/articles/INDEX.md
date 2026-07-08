# Project Knowledge Base Index

**Last Updated**: 2026-07-07 (v2.49.53)

---

## 📊 Statistics

| Category | Count |
|----------|-------|
| 🎯 Patterns | 52 |
| 🔧 Workarounds | 4 |
| ✨ Solutions | 1 |
| ⭐ Best Practices | 116 |
| 🐛 Bug Fixes | 6 |
| 📚 Other | 59 |
| **Total** | **238** |

---

## About This Knowledge Base

This knowledge base captures project-specific patterns, workarounds, solutions, and learnings that help both developers and AI assistants (like GitHub Copilot) work more effectively.

### How to Use

- **Browse by Category**: Navigate to the category section below
- **Search**: Use browser's find function (Ctrl+F / Cmd+F) to search for keywords
- **Submit New Knowledge**: See [README.md](README.md) for the simple Copilot integration command

### Categories Explained

- 🎯 **Patterns**: Reusable design patterns discovered in this project
- 🔧 **Workarounds**: Solutions for known limitations or issues
- ✨ **Solutions**: Problem-solving approaches specific to this project
- ⭐ **Best Practices**: Recommended approaches based on project experience
- 🐛 **Bug Fixes**: Solutions for specific bugs encountered
- 📚 **Other**: Miscellaneous knowledge that doesn't fit other categories

---

## 🎯 Patterns

| Title | Tags | Date Added | Link |
|-------|------|------------|------|
| FastMCP: Serving Binary Static Files via Custom Routes | FastMCP, Starlette, Python, Static Files, Binary, Image, Dashboard, Response | 2026-06-01 | [FASTMCP_BINARY_STATIC_FILE_SERVING.md](FASTMCP_BINARY_STATIC_FILE_SERVING.md) |
| Token Validation Must Use an Authenticated Endpoint | Auth, Security, Session Token, initAdmin, JavaScript, Dashboard, FastMCP, localStorage, 401, Logic Error | 2026-06-02 | [TOKEN_VALIDATION_REQUIRES_AUTHENTICATED_ENDPOINT.md](TOKEN_VALIDATION_REQUIRES_AUTHENTICATED_ENDPOINT.md) |
| Set "Not Ready" State Before Destructive Operations, Not After | Concurrency, State Machine, _index_ready, Reset, Destructive Operation, Race Condition, Python, Guard Flag | 2026-06-02 | [SET_NOT_READY_BEFORE_DESTRUCTIVE_OPERATION.md](SET_NOT_READY_BEFORE_DESTRUCTIVE_OPERATION.md) |
| AL Language: Object ID Range Management Pattern | AL Language, Business Central, Object IDs, app.json, ID Ranges, Extension Development, Compilation | 2026-02-25 | [AL_OBJECT_ID_RANGE_MANAGEMENT.md](al/AL_OBJECT_ID_RANGE_MANAGEMENT.md) |
| AL Language: Page Object Required Structure Order | AL Language, Business Central, Page Objects, Compiler Rules, Code Style, Sections, Triggers | 2026-02-25 | [AL_PAGE_OBJECT_STRUCTURE_ORDER.md](al/AL_PAGE_OBJECT_STRUCTURE_ORDER.md) |
| AL Language: TempBlob Stream Creation Order | AL Language, Business Central, TempBlob, Streams, InStream, OutStream, Common Misconceptions | 2026-02-25 | [AL_TEMPBLOB_STREAM_ORDER.md](al/AL_TEMPBLOB_STREAM_ORDER.md) |
| AL Language: Codeunit.Run() and Transaction Commit Behavior | AL Language, Business Central, Transaction Management, Commit Behavior, Posting Patterns, Bulk Inserts, BC27 | 2026-02-07 | [AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md](al/AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md) |
| AL Language: Code Review — 7-Angle High-Recall Methodology | AL Language, Business Central, Code Review, Diff Review, Methodology, Multi-Angle, Quality, Recall | 2026-06-16 | [AL_CODE_REVIEW_7_ANGLE_METHODOLOGY.md](al/AL_CODE_REVIEW_7_ANGLE_METHODOLOGY.md) |
| Trust Platform Standards - Agnostic | Architecture Philosophy, Error Handling, Validation, Decision Making, Multi-Language | 2026-02-15 | [TRUST_PLATFORM_STANDARDS.md](TRUST_PLATFORM_STANDARDS.md) |
| Coordinator Delegation Hesitation (Anti-Pattern) | Multi-Agent Coordination, Delegation, Efficiency, Anti-Pattern, Time Management, Trust & Verify | 2026-02-15 | [COORDINATOR_DELEGATION_HESITATION.md](agents/COORDINATOR_DELEGATION_HESITATION.md) |
| Parallel Manual Work with Background Agents | Agent Architecture, Parallel Execution, Background Agents, Time Optimization, Multi-Agent Systems | 2026-03-21 | [PARALLEL_MANUAL_WORK_WITH_BACKGROUND_AGENTS.md](agents/PARALLEL_MANUAL_WORK_WITH_BACKGROUND_AGENTS.md) |
| Multi-App AL Build Chain for Delegation | AL Language, Business Central, Multi-App, Build Chain, Delegation, Compilation, Dependencies | 2026-03-21 | [MULTI_APP_BUILD_CHAIN_DELEGATION.md](agents/MULTI_APP_BUILD_CHAIN_DELEGATION.md) |
| Slow Agent vs Stuck Agent — Diagnostic Pattern | Agent Architecture, Delegation, Diagnostics, Performance, Background Agents, Decision Framework | 2026-03-21 | [SLOW_VS_STUCK_AGENT_DIAGNOSTIC.md](agents/SLOW_VS_STUCK_AGENT_DIAGNOSTIC.md) |
| Dual Serena MCP Instances — Parallel Project Setup | Serena, MCP, Parallel Projects, mcp-config.json, Multiple Ports, PowerShell, Session Initialization | 2026-03-25 | [DUAL_SERENA_PARALLEL_PROJECTS.md](tools/DUAL_SERENA_PARALLEL_PROJECTS.md) |
| Fleet Delegation: CWD Awareness Pattern | Agent Architecture, Fleet Delegation, Parallel Agents, Absolute Paths, CWD, File Creation | 2026-03-25 | [FLEET_DELEGATION_CWD_AWARENESS.md](agents/FLEET_DELEGATION_CWD_AWARENESS.md) |
| AL Language: CardPart Multi-Column Layout Patterns | AL Language, Business Central, CardPart, Layout, MultiColumn, GridLayout, group, UI Patterns, Web Client | 2026-04-17 | [AL_CARDPART_MULTICOLUMN_LAYOUT.md](al/AL_CARDPART_MULTICOLUMN_LAYOUT.md) |
| AL Language: Read Scale-Out with DataAccessIntent | AL Language, Business Central, DataAccessIntent, ReadOnly, Read Scale-Out, Performance, Query, Report, API Page | 2026-05-29 | [AL_PERFORMANCE_READ_SCALEOUT.md](al/AL_PERFORMANCE_READ_SCALEOUT.md) |
| AL Language: Actionable Errors — Fix-it and Show-it | AL Language, Business Central, ErrorInfo, Fix-it, Show-it, Actionable Errors, BC23, Error UX, Recommended Actions | 2026-05-29 | [AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md](al/AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md) |
| AL Language: SecretText — Sensitive Data Pattern | AL Language, Business Central, SecretText, Credentials, Security, NonDebuggable, SecretStrSubstNo, HttpClient, API Keys | 2026-05-31 | [AL_SECRETTEXT_SENSITIVE_DATA.md](al/AL_SECRETTEXT_SENSITIVE_DATA.md) |
| BC Test Isolation — Per-Method Rollback Patterns | AL Language, Business Central, test isolation, IsInitialized, per-method rollback, SingleInstance, posting setup, General Posting Setup, item journal, Test Runner | 2026-06-27 | [BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md](al/BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md) |
| AL Event Bridge Pattern | AL, Business Central, Interface, Events, IntegrationEvent, Extensibility, Decoupling, Event Bridge, Publisher, Subscriber | 2026-06-28 | [AL_PATTERN_EVENT_BRIDGE.md](al/AL_PATTERN_EVENT_BRIDGE.md) |
| AL Façade Pattern | AL, Business Central, Facade, Subsystem, Access Modifier, Public, Internal, Decoupling, Encapsulation, Architecture, Codeunit | 2026-06-28 | [AL_PATTERN_FACADE.md](al/AL_PATTERN_FACADE.md) |
| AL No. Series Pattern | AL, Business Central, No. Series, Numbering, Sequential, OnInsert, GetNextNo, NoSeriesManagement, Document Numbering | 2026-06-28 | [AL_PATTERN_NO_SERIES.md](al/AL_PATTERN_NO_SERIES.md) |
| AL Generic Method Pattern | AL, Business Central, Generic Method, Codeunit, One-Method-One-Codeunit, UI Layer, Event Layer, Method Layer, IsHandled, OnBefore, OnAfter, TableExtension | 2026-06-28 | [AL_PATTERN_GENERIC_METHOD.md](al/AL_PATTERN_GENERIC_METHOD.md) |
| AL Template Method Pattern | AL, Business Central, Template Method, Interface, Algorithm, Posting, Export, Readability, Extensibility, Codeunit, Polymorphism | 2026-06-28 | [AL_PATTERN_TEMPLATE_METHOD.md](al/AL_PATTERN_TEMPLATE_METHOD.md) |
| AL API Register Fieldset Pattern | AL, Business Central, API, API Page, Field Registration, OnValidate, TempField, POST, PATCH, Insert, Modify, Delegated Operations | 2026-06-28 | [AL_PATTERN_API_REGISTER_FIELDSET.md](al/AL_PATTERN_API_REGISTER_FIELDSET.md) |
| AL Command Queue Pattern | AL, Business Central, Command Queue, Interface, ICommand, Sequential Processing, Batch, Decoupling, Testability, In-Memory, Linked List | 2026-06-28 | [AL_PATTERN_COMMAND_QUEUE.md](al/AL_PATTERN_COMMAND_QUEUE.md) |
| AL Delegate API Operation Pattern | AL, Business Central, API, API Page, Delegate, OnInsertRecord, OnModifyRecord, OnDeleteRecord, Delayed Insert, Codeunit, Decoupling | 2026-06-28 | [AL_PATTERN_DELEGATE_API_OPERATION.md](al/AL_PATTERN_DELEGATE_API_OPERATION.md) |
| AL Error Handling Pattern | AL, Business Central, Error Handling, ErrorInfo, TryFunction, Error Collection, Collectible, Validation, User Experience, Posting | 2026-06-28 | [AL_PATTERN_ERROR_HANDLING.md](al/AL_PATTERN_ERROR_HANDLING.md) |
| AL Application Area Extension Pattern | AL, Business Central, ApplicationArea, Experience Tier, Application Area Setup, OnInstallAppPerCompany, OnGetEssentialExperienceAppAreas, OnValidateApplicationAreas, Application Area Mgmt, Custom Area, UI Visibility | 2026-06-28 | [AL_PATTERN_APPLICATION_AREA_EXTENSION.md](al/AL_PATTERN_APPLICATION_AREA_EXTENSION.md) |
| AL Language: BC Performance Toolkit (BCPT) | AL Language, Business Central, BCPT, BC Performance Toolkit, Performance Testing, Scenario Codeunit, Benchmark, Load Testing, Telemetry | 2026-07-02 | [AL_BCPT_PERFORMANCE_TOOLKIT_GUIDE.md](al/AL_BCPT_PERFORMANCE_TOOLKIT_GUIDE.md) |
| AL Language: SQL Bulk Insert Optimization | AL Language, Business Central, Performance, Bulk Insert, SQL, Insert Buffering, Posting Optimization, COMMIT, FINDLAST | 2026-07-02 | [AL_PERFORMANCE_BULK_INSERT_OPTIMIZATION.md](al/AL_PERFORMANCE_BULK_INSERT_OPTIMIZATION.md) |
| Agent Chain Tracking Pattern | Agent Architecture, Multi-Agent, Loop Detection, Chain Tracking, Recursion Prevention, Intent Detection | 2026-06-15 | [AGENT_CHAIN_TRACKING_PATTERN.md](agents/AGENT_CHAIN_TRACKING_PATTERN.md) |
| Agent CLI Command Validation Pattern | Agent Architecture, CLI Commands, Hallucination Prevention, Git, Flag Validation, AI Agents | 2026-06-15 | [AGENT_CLI_COMMAND_VALIDATION_PATTERN.md](agents/AGENT_CLI_COMMAND_VALIDATION_PATTERN.md) |
| Agent Delegation Pattern & Recursion Safeguards | Agent Architecture, Delegation, Recursion Prevention, Cross-Delegation, Safeguards, Multi-Agent | 2026-06-15 | [AGENT_DELEGATION_PATTERN.md](agents/AGENT_DELEGATION_PATTERN.md) |
| Agent Delegation Prompt Patterns | Agent Architecture, Copilot, Prompt Engineering, Delegation, Templates, Communication Patterns | 2026-06-15 | [AGENT_DELEGATION_PROMPT_PATTERNS.md](agents/AGENT_DELEGATION_PROMPT_PATTERNS.md) |
| Agent Focus Rules Pattern | Agent Architecture, Focus Rules, Anti-Pattern, Delegation, Git History, Decision-Making | 2026-06-15 | [AGENT_FOCUS_RULES_PATTERN.md](agents/AGENT_FOCUS_RULES_PATTERN.md) |
| Agent Knowledge Separation Pattern | Agent Architecture, Knowledge Separation, Recursion Prevention, File Separation, Copilot | 2026-06-15 | [AGENT_KNOWLEDGE_SEPARATION_PATTERN.md](agents/AGENT_KNOWLEDGE_SEPARATION_PATTERN.md) |
| Agent Specialization Pattern - Multi-Agent Architecture | Agent Architecture, Specialization, Tier Architecture, Delegation, Multi-Agent, Loop Prevention | 2026-06-15 | [AGENT_SPECIALIZATION_ARCHITECTURE_PATTERN.md](agents/AGENT_SPECIALIZATION_ARCHITECTURE_PATTERN.md) |
| BGE-M3 Multi-Retrieval Pattern | BGE, BGE-M3, Embeddings, Multi-Vector, Sparse Retrieval, Dense Retrieval, ColBERT, Hybrid Ranking, RAG | 2026-06-15 | [BGE_M3_MULTI_RETRIEVAL_PATTERN.md](agents/BGE_M3_MULTI_RETRIEVAL_PATTERN.md) |
| BGE v1.5 Asymmetric Retrieval Pattern | BGE, bge-small-en-v1.5, Embeddings, Asymmetric Retrieval, Vector Search, RAG, Query Prefix | 2026-06-15 | [BGE_V15_ASYMMETRIC_RETRIEVAL_PATTERN.md](agents/BGE_V15_ASYMMETRIC_RETRIEVAL_PATTERN.md) |
| Coordinator Agent Patterns - Comprehensive Guide | Agent Architecture, Coordination, Delegation, Verification, Failure Recovery, Prompt Engineering | 2026-06-15 | [COORDINATOR_AGENT_PATTERNS_COMPREHENSIVE.md](agents/COORDINATOR_AGENT_PATTERNS_COMPREHENSIVE.md) |
| Delegation Verification Patterns | Agent Architecture, Delegation, Verification, File Creation, Coordinator, Anti-Pattern | 2026-06-15 | [DELEGATION_VERIFICATION_PATTERNS.md](agents/DELEGATION_VERIFICATION_PATTERNS.md) |
| Knowledge MCP Server — Architecture Overview | MCP, knowledge-mcp-server, Architecture, Topic Cards, Ollama, BGE, FastMCP, Python | 2026-06-15 | [KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md](agents/KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md) |
| MCP Tool Description Routing Quality Pattern | MCP, Tool Routing, LLM, Description Quality, FastMCP, Collision Avoidance | 2026-06-15 | [MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md](agents/MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md) |
| AI Agent MCP Behavioral Enforcement Patterns | MCP, behavioral-inertia, task-assessment, CLAUDE.md, hooks, Claude-Code, enforcement, salience, description-routing | 2026-07-02 | [AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md](agents/AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md) |
| Multi-Agent Invocation Patterns | Agent Architecture, Multi-Agent, Invocation, Task Tool, Manual Invocation, Copilot | 2026-06-15 | [MULTI_AGENT_INVOCATION_PATTERNS.md](agents/MULTI_AGENT_INVOCATION_PATTERNS.md) |
| Parallel Task Delegation Pattern | Agent Architecture, Parallel Execution, Delegation, Time Optimization, Background Agents | 2026-06-15 | [PARALLEL_TASK_DELEGATION_PATTERN.md](agents/PARALLEL_TASK_DELEGATION_PATTERN.md) |
| Spine Concept Propagation Pattern | Architecture, Design Pattern, Multi-System Impact, Data Modeling, Taxonomy, Refactoring, Specification | 2026-06-15 | [SPINE_CONCEPT_PROPAGATION_PATTERN.md](agents/SPINE_CONCEPT_PROPAGATION_PATTERN.md) |
| Claude Code Session Recovery via Plan Files and Raw Transcripts | Claude Code, session recovery, plan file, transcript, jsonl, shutdown, SESSION_LOG, memory | 2026-07-05 | [CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md](tools/CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md) |
| Deterministic Context Injection via UserPromptSubmit Hooks | UserPromptSubmit, Hooks, Claude Code, Fail-Open, Behavioral Enforcement, Opt-In, Context Injection, Live State | 2026-07-06 | [DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md](tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md) |
| AL Pattern: Testing a StandardDialog Modal Page with TestPage + ModalPageHandler | AL Language, Business Central, Testing, TestPage, ModalPageHandler, StandardDialog, UI Testing | 2026-07-06 | [AL_TESTPAGE_MODALPAGEHANDLER_STANDARDDIALOG_PATTERN.md](al/AL_TESTPAGE_MODALPAGEHANDLER_STANDARDDIALOG_PATTERN.md) |

---

## 🔧 Workarounds

| Title | Tags | Date Added | Link |
|-------|------|------------|------|
| Qt Re-entrancy Fix via `QTimer.singleShot(0, fn)` | Python, PyQt6, Qt, QTimer, Re-entrancy, Workaround, Signal, RuntimeError | 2026-04-30 | [QTIMER_SINGLESHOT_REENTRANCY_FIX.md](QTIMER_SINGLESHOT_REENTRANCY_FIX.md) |
| AL Language: LC0020 — Redundant ApplicationArea | AL Language, Business Central, LinterCop, LC0020, ApplicationArea, Code Analyzer, Page Controls, Clean Code | 2026-04-17 | [AL_LC0020_APPLICATIONAREA_REDUNDANCY.md](al/AL_LC0020_APPLICATIONAREA_REDUNDANCY.md) |
| AL Language: AA0005 — Dangling Else False Positive | AL Language, Business Central, CodeCop, AA0005, Dangling Else, Code Analyzer, begin..end, Logic Bug | 2026-04-27 | [AL_AA0005_DANGLING_ELSE_FALSE_POSITIVE.md](al/AL_AA0005_DANGLING_ELSE_FALSE_POSITIVE.md) |
| AL Language: with Statement Deprecation and Migration | AL Language, Business Central, with Statement, Deprecated, Refactoring, Naming Ambiguity, AA0036 | 2026-05-29 | [AL_WITH_STATEMENT_DEPRECATION.md](al/AL_WITH_STATEMENT_DEPRECATION.md) |

---

## ✨ Solutions

| Title | Tags | Date Added | Link |
|-------|------|------------|------|
| AL Language: Package Cache Structure & Compilation Guide | AL Language, Business Central, Compilation, .alpackages, Multi-App | 2026-02-06 | [AL_PACKAGE_CACHE_STRUCTURE.md](al/AL_PACKAGE_CACHE_STRUCTURE.md) |

---

## ⭐ Best Practices

| Title | Tags | Date Added | Link |
|-------|------|------------|------|
| Ollama as a Windows Service with Centralized Model Storage | Ollama, Windows Service, NSSM, OLLAMA_MODELS, Centralized Storage, GPU, Session 0, AppEnvironmentExtra | 2026-06-05 | [OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md](OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md) |
| Rule: AI Agent — This Git Repo Is Your World | AI Agent Behaviour, Project Scope, Single-Project Rule, Git, Repository Boundaries | 2026-05-14 | [AI_AGENT_SINGLE_PROJECT_SCOPE_RULE.md](AI_AGENT_SINGLE_PROJECT_SCOPE_RULE.md) |
| Rule: Never Merge PRs Without User Confirmation | AI Agent Behaviour, Pull Requests, Merge Safety, User Confirmation, Git Workflow | 2026-05-15 | [PR_MERGE_REQUIRES_USER_CONFIRMATION.md](PR_MERGE_REQUIRES_USER_CONFIRMATION.md) |
| Guardrail: Session Summary ≠ Current State | AI Agent Behaviour, Anti-Hallucination, Session Summary, Context Compaction, Verification, State Drift | 2026-05-20 | [SESSION_SUMMARY_DRIFT_GUARDRAIL.md](SESSION_SUMMARY_DRIFT_GUARDRAIL.md) |
| AL Language: ALCops Compilation Rules for Test Apps | AL Language, Business Central, ALCops, Compilation, Test App, Ruleset, Analyzers, AA0021, AA0005, LC0019, LC0020 | 2026-05-16 | [AL_ALCOPS_COMPILATION_RULES.md](al/AL_ALCOPS_COMPILATION_RULES.md) |
| Markdown Fundamentals Guide | Markdown, Documentation, GitHub, GFM, CommonMark, Syntax, Writing, Formatting | 2026-06-04 | [MARKDOWN_FUNDAMENTALS_GUIDE.md](MARKDOWN_FUNDAMENTALS_GUIDE.md) |
| Rule: Git Root Is Your Project Boundary | Git, Project Boundaries, Multi-Repo Safety, Agent Rules, Repository Hygiene | 2026-05-01 | [GIT_ROOT_IS_PROJECT_BOUNDARY.md](GIT_ROOT_IS_PROJECT_BOUNDARY.md) |
| Best Practice: Never Assume CLI Flags or Script Parameters Exist | AI Agent Behaviour, Command Execution, Validation, Anti-Hallucination, CLI | 2026-05-01 | [NEVER_ASSUME_CLI_FLAGS_EXIST.md](NEVER_ASSUME_CLI_FLAGS_EXIST.md) |
| Pattern: No Hallucination — Verify Before Stating File State | AI Agent Behaviour, Anti-Hallucination, Verification, File State | 2026-05-01 | [NO_HALLUCINATION_VERIFY_BEFORE_STATING.md](NO_HALLUCINATION_VERIFY_BEFORE_STATING.md) |
| Copilot CLI — `/compact` Context Window Management | Copilot CLI, Context Management, /compact, /context, AI, Token Usage, Workflow | 2026-04-30 | [COPILOT_CLI_COMPACT_CONTEXT_MANAGEMENT.md](tools/COPILOT_CLI_COMPACT_CONTEXT_MANAGEMENT.md) |
| Downstream Sync Must Include Inactive Records | Sync, Replication, is_active, Deactivation, Master Data, Best Practice, Data Integrity | 2026-04-30 | [DOWNSTREAM_SYNC_INCLUDE_INACTIVE_RECORDS.md](DOWNSTREAM_SYNC_INCLUDE_INACTIVE_RECORDS.md) |
| Knowledge Audit: Cyclical Review Schedule | Knowledge Management, Maintenance, Audit, Copilot Instructions, Session Log, Meta-Process | 2026-04-30 | [KNOWLEDGE_AUDIT_CYCLICAL_REVIEW.md](KNOWLEDGE_AUDIT_CYCLICAL_REVIEW.md) |
| BaseFormDialog `_show_success` / `_build_success_message` Contract | Python, PyQt6, BaseFormDialog, Contract, Best Practice, GUI, Abstract Method, Code Review | 2026-04-30 | [BASEDIALOG_SHOW_SUCCESS_CONTRACT.md](BASEDIALOG_SHOW_SUCCESS_CONTRACT.md) |
| Abstract Method Contract in Mixin Chains (`_get_form_values`) | Python, PyQt6, Mixin, Abstract Method, Contract, Bug Fix Pattern, UnsavedChangesMixin, BaseFormDialog | 2026-04-30 | [BASE_FORM_DIALOG_GET_FORM_VALUES_CONTRACT.md](BASE_FORM_DIALOG_GET_FORM_VALUES_CONTRACT.md) |
| Compaction and STOP Signal Loss | AI Agents, Context Management, /compact, Paused Tasks, Session Management, STOP Protocol, Best Practices | 2026-06-03 | [COMPACTION_STOP_SIGNAL_LOSS.md](COMPACTION_STOP_SIGNAL_LOSS.md) |
| GitHub Copilot — Customization Quick Reference | Custom Instructions, Prompt Files, Custom Agents, Agent Skills, MCP Servers, Subagents, VS Code, GitHub.com | 2026-03-17 | [COPILOT_CUSTOMIZATION_CHEAT_SHEET.md](tools/COPILOT_CUSTOMIZATION_CHEAT_SHEET.md) |
| GitHub Copilot Chat — Quick Reference | Copilot Chat, Slash Commands, Chat Variables, Chat Participants, MCP Skills, `@workspace`, VS Code, GitHub.com | 2026-03-17 | [COPILOT_CHAT_CHEAT_SHEET.md](tools/COPILOT_CHAT_CHEAT_SHEET.md) |
| Serena MCP + Copilot CLI Setup (Windows) | Serena, MCP, Copilot CLI, Setup Guide, HTTP Transport, Windows, Streamable HTTP, Auto-Start | 2026-02-28 | [SERENA_MCP_COPILOT_CLI_SETUP.md](tools/SERENA_MCP_COPILOT_CLI_SETUP.md) |
| Serena MCP Server — Remote & Server Deployment Guide | Serena, MCP, Remote Server, Auto-Start, Multi-Project, Server Deployment, Boot | 2026-02-25 | [SERENA_SERVER_DEPLOYMENT_GUIDE.md](tools/SERENA_SERVER_DEPLOYMENT_GUIDE.md) |
| Ollama Local API Setup | Ollama, Local LLM, AI, OpenAI-compatible, Windows, Mac, Linux, Offline Inference | 2026-02-28 | [OLLAMA_LOCAL_API_SETUP.md](tools/OLLAMA_LOCAL_API_SETUP.md) |
| Code Index MCP Server | MCP, Code Indexing, Tree-sitter, AST, Symbol Search, Ripgrep, Local, Python, Multi-Language, File Watcher, VS Code, Copilot CLI | 2026-05-24 | [CODE_INDEX_MCP_SERVER.md](tools/CODE_INDEX_MCP_SERVER.md) |
| Knowledge MCP Server — When and How to Use It | MCP, Knowledge Base, Search, FTS5, Semantic Search, RRF, Hybrid Search, Tools, Session Init, Query Writing, Port 9130 | 2026-05-29 | [KNOWLEDGE_MCP_SERVER.md](tools/KNOWLEDGE_MCP_SERVER.md) |
| Tool-Routing Map — Local Per-User Enumeration + Per-Turn Injection (Stage Core) | Tool Routing, MCP, Claude Code, UserPromptSubmit, Hooks, Fail-Open, sync-tool-map, Behavioral Enforcement, Opt-In | 2026-07-05 | [TOOL_ROUTING_MAP.md](tools/TOOL_ROUTING_MAP.md) |
| Git-State Banner — Live Branch/Dirty/Ahead Injection (Opt-In) | UserPromptSubmit, Hooks, Fail-Open, Git, branch_before_edit, Opt-In | 2026-07-05 | [GIT_STATE_BANNER.md](tools/GIT_STATE_BANNER.md) |
| Halt-State and Version-Drift Banners — Two Pure-File-Read Injection Hooks (Opt-In) | UserPromptSubmit, Hooks, Fail-Open, Opt-In, SESSION_LOG, compaction_stop, Version Drift, Behavioral Enforcement | 2026-07-06 | [HALT_STATE_AND_VERSION_DRIFT_BANNERS.md](tools/HALT_STATE_AND_VERSION_DRIFT_BANNERS.md) |
| Knowledge-MCP Health Check — Reachability Banner (Opt-In) | UserPromptSubmit, Hooks, Fail-Open, Opt-In, Knowledge MCP, Reachability, tool_retry | 2026-07-06 | [KNOWLEDGE_MCP_HEALTH_CHECK.md](tools/KNOWLEDGE_MCP_HEALTH_CHECK.md) |
| Sequential Thinking + Knowledge MCP — Workflow Pattern | Knowledge MCP, Sequential Thinking, Workflow, Guardrail, AI Agent, Pattern Application, Consistency | 2026-05-29 | [SEQUENTIAL_THINKING_WITH_KNOWLEDGE_MCP.md](tools/SEQUENTIAL_THINKING_WITH_KNOWLEDGE_MCP.md) |
| AI Shortcut Prevention: TODO Elimination Pattern | AI Development, Code Quality, Best Practices, TODO Prevention, Thoroughness, Universal Principles, Test Quality | 2026-02-25 | [AI_SHORTCUT_PREVENTION_TODO_ELIMINATION.md](AI_SHORTCUT_PREVENTION_TODO_ELIMINATION.md) |
| NO SHORTCUTS MANTRA - Thoroughness Over Speed | AI Development, Quality Assurance, Best Practices, Thoroughness, Decision Framework, Rework Prevention | 2026-02-15 | [NO_SHORTCUTS_THOROUGHNESS_MANTRA.md](NO_SHORTCUTS_THOROUGHNESS_MANTRA.md) |
| Copilot CLI Agent Best Practices | Copilot, Agent Architecture, File Operations, Tool Usage, Verification, Context Management | 2026-02-10 | [COPILOT_CLI_AGENT_BEST_PRACTICES.md](agents/COPILOT_CLI_AGENT_BEST_PRACTICES.md) |
| Model Selection for Agent Delegation | Agent Architecture, Model Selection, Cost Optimization, Delegation, Spec Quality, AI Efficiency | 2026-03-21 | [MODEL_SELECTION_FOR_DELEGATION.md](agents/MODEL_SELECTION_FOR_DELEGATION.md) |
| AL Language: Permissions & Permission Sets Quick Reference | AL Language, Business Central, Permissions, PermissionSet, Direct/Indirect Access, Security, RIMD | 2026-03-25 | [AL_PERMISSIONS_AND_PERMISSION_SETS.md](al/AL_PERMISSIONS_AND_PERMISSION_SETS.md) |
| Delegation: Serena Tool Preference in Agent Prompts | Agent Architecture, Delegation, Serena, MCP, Tool Preference, Prompt Engineering, Code Navigation | 2026-03-25 | [DELEGATION_SERENA_TOOL_PREFERENCE.md](agents/DELEGATION_SERENA_TOOL_PREFERENCE.md) |
| Thoroughness Decision Framework | AI Development, Quality Assurance, Best Practices, Thoroughness, Decision Framework, No Shortcuts, Enterprise | 2026-02-13 | [THOROUGHNESS_DECISION_FRAMEWORK.md](THOROUGHNESS_DECISION_FRAMEWORK.md) |
| VS Code IDE Connection — Copilot CLI /ide Command | VS Code, Copilot CLI, IDE Integration, ide-get_diagnostics, Diagnostics, Real-Time Errors, AL Language | 2026-04-01 | [VSCODE_IDE_CONNECTION_COPILOT_CLI.md](tools/VSCODE_IDE_CONNECTION_COPILOT_CLI.md) |
| AL Language: Clean Code Checklist | AL Language, Business Central, Clean Code, CodeCop, Pre-Commit Checklist, Syntax Gotchas, Performance, Error Handling, Testing | 2026-04-17 | [AL_CLEAN_CODE_CHECKLIST.md](al/AL_CLEAN_CODE_CHECKLIST.md) |
| AL Language: ALCops Analyzer Compilation Pattern | AL Language, Business Central, ALCops, Analyzers, alc.exe, Compilation, Code Quality, LinterCop, ruleset.json | 2026-05-14 | [AL_ALCOPS_ANALYZER_COMPILATION.md](al/AL_ALCOPS_ANALYZER_COMPILATION.md) |
| AL Language: ApplicationArea Property — Reference and Usage Guide | AL Language, Business Central, ApplicationArea, UI Visibility, Experience Tier, UsageCategory, Page Controls, Page Fields, Actions, Application Area Setup, Inheritance, BC2022 | 2026-06-28 | [AL_APPLICATION_AREA_PROPERTY.md](al/AL_APPLICATION_AREA_PROPERTY.md) |
| MCP Servers Registry — Approved Server List | MCP, Security, Approved Servers, Registry, Risk Assessment, Zero-Risk, Deployment, Authorization | 2026-05-28 | [MCP_SERVERS_REGISTRY.md](MCP_SERVERS_REGISTRY.md) |
| Playwright MCP Server — Root Version (SUPERSEDED) | MCP, Playwright, Browser Automation, E2E Testing, Local, Microsoft | 2026-05-24 | [PLAYWRIGHT_MCP_SERVER.md](PLAYWRIGHT_MCP_SERVER.md) |
| Sequential Thinking MCP Server — Root Version (SUPERSEDED) | MCP, Sequential Thinking, Step-by-Step Reasoning, Problem Solving | 2026-05-24 | [SEQUENTIAL_THINKING_MCP_SERVER.md](SEQUENTIAL_THINKING_MCP_SERVER.md) |
| Serena Multi-Instance Map — Authoritative Port/Project Reference | Serena, MCP, Multi-Instance, Port Mapping, Project Reference, Single Source of Truth, mcp.json | 2026-05-28 | [SERENA_MULTI_INSTANCE_MAP.md](SERENA_MULTI_INSTANCE_MAP.md) |
| Template Patch — AI_INIT/AI_UPDATE v1.2.0 Windows StatusLine Guard | Template, Claude Code, AI_INIT, AI_UPDATE, Windows, StatusLine, Hooks, Settings JSON, Propagation | 2026-05-28 | [TEMPLATE_AI_INIT_UPDATE_V1_2_0_PATCH.md](TEMPLATE_AI_INIT_UPDATE_V1_2_0_PATCH.md) |
| AL Language: Modern Data Types Guide | AL Language, Business Central, TextBuilder, Dictionary, List, NumberSequence, Media, Modern AL, Performance | 2026-05-29 | [AL_MODERN_DATA_TYPES_GUIDE.md](al/AL_MODERN_DATA_TYPES_GUIDE.md) |
| AL Language: Event Subscription Performance Impact | AL Language, Business Central, Performance, Event Subscribers, ModifyAll, DeleteAll, Row-by-Row, Table Events | 2026-05-29 | [AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md](al/AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md) |
| AL Language: Table Extension SQL Join Impact | AL Language, Business Central, Performance, Table Extensions, SQL Joins, BC23, Companion Table, SetLoadFields | 2026-05-29 | [AL_PERFORMANCE_TABLE_EXTENSION_SQL.md](al/AL_PERFORMANCE_TABLE_EXTENSION_SQL.md) |
| AL Language: Telemetry — Session.LogMessage Guide | AL Language, Business Central, Telemetry, Session.LogMessage, Application Insights, DataClassification, Custom Dimensions, EventId | 2026-05-29 | [AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md](al/AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md) |
| AL Language: Error Message Voice Guidelines | AL Language, Business Central, Error Messages, UX Writing, Voice, Tone, Error Dialog, Labels | 2026-05-29 | [AL_ERROR_MESSAGE_VOICE_GUIDELINES.md](al/AL_ERROR_MESSAGE_VOICE_GUIDELINES.md) |
| AL Language: API Page Best Practices | AL Language, Business Central, API Page, OData, REST, EntityName, APIVersion, DelayedInsert, Web Services, Integration | 2026-05-29 | [AL_API_PAGE_BEST_PRACTICES.md](al/AL_API_PAGE_BEST_PRACTICES.md) |
| Python Language Fundamentals | Python, Core Language, Types, Control Flow, Functions, PEP 8, match/case, Scope | 2026-05-31 | [PYTHON_LANGUAGE_FUNDAMENTALS.md](PYTHON_LANGUAGE_FUNDAMENTALS.md) |
| Python Data Structures Guide | Python, Data Structures, List, Tuple, Set, Dict, Comprehension, Looping, collections, deque | 2026-05-31 | [PYTHON_DATA_STRUCTURES_GUIDE.md](PYTHON_DATA_STRUCTURES_GUIDE.md) |
| Python Modules & Imports Guide | Python, Modules, Imports, Packages, sys.path, __init__.py, relative imports, __name__, importlib | 2026-05-31 | [PYTHON_MODULES_IMPORTS_GUIDE.md](PYTHON_MODULES_IMPORTS_GUIDE.md) |
| Python: I/O, Formatting & Serialization — f-strings, File I/O, JSON | Python, f-strings, File I/O, JSON, Serialization, Formatting, Encoding, pickle, open, with | 2026-05-31 | [PYTHON_IO_FORMATTING_SERIALIZATION.md](PYTHON_IO_FORMATTING_SERIALIZATION.md) |
| Python OOP Guide | Python, OOP, Classes, Inheritance, MRO, super, dunder methods, dataclass, staticmethod, classmethod | 2026-05-31 | [PYTHON_OOP_GUIDE.md](PYTHON_OOP_GUIDE.md) |
| Python Iterators & Generators | Python, Iterators, Generators, yield, yield from, generator expressions, itertools, StopIteration, lazy evaluation | 2026-05-31 | [PYTHON_ITERATORS_AND_GENERATORS.md](PYTHON_ITERATORS_AND_GENERATORS.md) |
| Python Stdlib Reference | Python, Standard Library, os, pathlib, sys, argparse, re, json, datetime, logging, collections, decimal, threading, queue | 2026-05-31 | [PYTHON_STDLIB_REFERENCE.md](PYTHON_STDLIB_REFERENCE.md) |
| Python: Virtual Environments & Packaging — venv, pip, requirements.txt | Python, venv, pip, requirements.txt, virtual environment, packaging, pyproject.toml, dependencies | 2026-05-31 | [PYTHON_ENVIRONMENTS_AND_PACKAGING.md](PYTHON_ENVIRONMENTS_AND_PACKAGING.md) |
| Python Type Annotations Guide | Python, Type Hints, Annotations, typing, Optional, Union, TypeVar, Protocol, TypedDict, dataclass, mypy, Generic | 2026-05-31 | [PYTHON_TYPE_ANNOTATIONS_GUIDE.md](PYTHON_TYPE_ANNOTATIONS_GUIDE.md) |
| Python Exceptions Guide | Python, Exceptions, Error Handling, try/except, ExceptionGroup, Custom Exceptions, Context Manager, finally | 2026-05-31 | [PYTHON_EXCEPTIONS_GUIDE.md](PYTHON_EXCEPTIONS_GUIDE.md) |
| Python Gotchas & Pitfalls | Python, Gotchas, Pitfalls, float, is vs ==, late binding, closures, floor division, iteration, exception handling | 2026-05-31 | [PYTHON_GOTCHAS_AND_PITFALLS.md](PYTHON_GOTCHAS_AND_PITFALLS.md) |
| Python Async & Concurrency Guide | Python, asyncio, async/await, concurrency, event loop, Task, gather, aiofiles, concurrent.futures, threading, multiprocessing, GIL | 2026-05-31 | [PYTHON_ASYNC_CONCURRENCY_GUIDE.md](PYTHON_ASYNC_CONCURRENCY_GUIDE.md) |
| Python Decorators & Metaprogramming | Python, Decorators, Metaprogramming, @property, descriptors, functools.wraps, metaclasses, __init_subclass__, class decorators | 2026-05-31 | [PYTHON_DECORATORS_METAPROGRAMMING.md](PYTHON_DECORATORS_METAPROGRAMMING.md) |
| Python pytest Guide | Python, pytest, testing, fixtures, parametrize, markers, conftest.py, monkeypatch, test discovery, plugins, pytest-cov | 2026-05-31 | [PYTHON_PYTEST_GUIDE.md](PYTHON_PYTEST_GUIDE.md) |
| Python Context Managers Guide | Python, Context Managers, with statement, __enter__, __exit__, contextlib, @contextmanager, async context managers, __aenter__, __aexit__ | 2026-05-31 | [PYTHON_CONTEXT_MANAGERS_GUIDE.md](PYTHON_CONTEXT_MANAGERS_GUIDE.md) |
| Python Functional Programming | Python, Functional Programming, map, filter, reduce, functools, lru_cache, partial, operator, itertools, starmap, pairwise | 2026-05-31 | [PYTHON_FUNCTIONAL_PROGRAMMING.md](PYTHON_FUNCTIONAL_PROGRAMMING.md) |
| Python Performance & Profiling | Python, Performance, Profiling, cProfile, timeit, line_profiler, memory_profiler, optimization, __slots__, benchmarking | 2026-05-31 | [PYTHON_PERFORMANCE_PROFILING.md](PYTHON_PERFORMANCE_PROFILING.md) |
| Python: PyQt6 vs PySide6 — Library Selection & API Differences | Python, Qt, PyQt6, PySide6, GUI, Desktop, Licensing, Signals, Slots, Enums, Cross-Platform | 2026-05-31 | [PYTHON_PYQT6_PYSIDE6_GUIDE.md](PYTHON_PYQT6_PYSIDE6_GUIDE.md) |
| Python: Modern Typing Guide — Generics, Deferred Annotations & Advanced Type Features (3.12–3.15) | Python, Type Hints, Generics, Typing, PEP 695, PEP 649, TypeVar, TypedDict, Protocol, annotationlib, ReadOnly, TypeIs | 2026-05-31 | [PYTHON_MODERN_TYPING_GUIDE.md](PYTHON_MODERN_TYPING_GUIDE.md) |
| Python: T-strings (Template String Literals) — PEP 750 (3.14) | Python, t-strings, template strings, PEP 750, string.templatelib, f-strings, SQL injection, HTML escaping, security | 2026-05-31 | [PYTHON_TSTRINGS_GUIDE.md](PYTHON_TSTRINGS_GUIDE.md) |
| Python: Free-Threading, Subinterpreters & the GIL (3.13–3.14) | Python, GIL, Free Threading, Subinterpreters, concurrent.interpreters, InterpreterPoolExecutor, JIT, asyncio, multiprocessing, concurrency, PEP 703, PEP 734 | 2026-05-31 | [PYTHON_FREE_THREADING_GUIDE.md](PYTHON_FREE_THREADING_GUIDE.md) |
| Python: New Syntax Reference — 3.12 to 3.15 | Python, PEP 701, PEP 758, PEP 765, PEP 798, PEP 810, f-strings, lazy imports, comprehensions, pattern matching, syntax | 2026-05-31 | [PYTHON_NEW_SYNTAX_GUIDE.md](PYTHON_NEW_SYNTAX_GUIDE.md) |
| Python: New Standard Library Modules (3.13–3.15) | Python, Standard Library, annotationlib, compression, zstd, profiling, Tachyon, math.integer, concurrent.interpreters, asyncio, stdlib, 3.13, 3.14, 3.15 | 2026-05-31 | [PYTHON_NEW_STDLIB_MODULES.md](PYTHON_NEW_STDLIB_MODULES.md) |
| Python: pathlib Modern API — New Operations (3.13–3.14) | Python, pathlib, Path, file operations, copy, move, 3.13, 3.14, stdlib, filesystem | 2026-05-31 | [PYTHON_PATHLIB_MODERN_API.md](PYTHON_PATHLIB_MODERN_API.md) |
| AL Language: Interface and Enum Polymorphism Pattern | AL Interface, Polymorphism, Enum, Business Central, implements, is operator, as operator, List of Interface, Strategy Pattern, interfaceextension | 2026-06-15 | [AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md](al/AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md) |
| AL Language: System-Defined Variables | AL, Business Central, Rec, xRec, CurrPage, CurrReport, system variables, OnValidate, RequestOptionsPage, CurrFieldNo | 2026-06-15 | [AL_SYSTEM_DEFINED_VARIABLES.md](al/AL_SYSTEM_DEFINED_VARIABLES.md) |
| AL Language: Language Fundamentals | AL Language, Business Central, Control Flow, Loops, Operators, if-then-else, case, for, while, repeat, exit, break, continue, ternary | 2026-05-31 | [AL_LANGUAGE_FUNDAMENTALS.md](al/AL_LANGUAGE_FUNDAMENTALS.md) |
| AL Language: Data Types — Primitives Reference | AL Language, Business Central, Data Types, Integer, Decimal, Boolean, Date, DateTime, Time, Duration, Text, Code, Label, Option, Variant, RecordId | 2026-05-31 | [AL_DATA_TYPES_PRIMITIVES_GUIDE.md](al/AL_DATA_TYPES_PRIMITIVES_GUIDE.md) |
| AL Language: Procedures & Methods Guide | AL Language, Business Central, Procedures, Methods, Parameters, var, return types, local, global, scope, attributes, NonDebuggable, TryFunction | 2026-05-31 | [AL_PROCEDURES_METHODS_GUIDE.md](al/AL_PROCEDURES_METHODS_GUIDE.md) |
| AL Language: JSON Handling Guide | AL Language, Business Central, JSON, JsonObject, JsonArray, JsonToken, JsonValue, SelectToken, JPath, parsing, serialization, web services | 2026-05-31 | [AL_JSON_HANDLING_GUIDE.md](al/AL_JSON_HANDLING_GUIDE.md) |
| AL Language: HTTP Client Integration Guide | AL Language, Business Central, HttpClient, HttpRequestMessage, HttpResponseMessage, HttpContent, HttpHeaders, REST, GET, POST, PATCH, web services | 2026-05-31 | [AL_HTTP_CLIENT_INTEGRATION_GUIDE.md](al/AL_HTTP_CLIENT_INTEGRATION_GUIDE.md) |
| AL Language: XML Handling Guide | AL Language, Business Central, XML, XmlDocument, XmlElement, XmlNode, XmlNamespaceManager, XPath, InStream, OutStream, parsing, namespaces | 2026-05-31 | [AL_XML_HANDLING_GUIDE.md](al/AL_XML_HANDLING_GUIDE.md) |
| AL Language: Extension Objects Guide | AL Language, Business Central, Extension Objects, TableExtension, PageExtension, ReportExtension, EnumExtension, extensible, customization | 2026-05-31 | [AL_EXTENSION_OBJECTS_GUIDE.md](al/AL_EXTENSION_OBJECTS_GUIDE.md) |
| AL Language: Collections — Advanced Guide | AL Language, Business Central, List, Dictionary, Array, Collections, iteration, generic types, nested collections, performance | 2026-05-31 | [AL_COLLECTIONS_ADVANCED_GUIDE.md](al/AL_COLLECTIONS_ADVANCED_GUIDE.md) |
| AL Language: Notifications & Dialog Guide | AL Language, Business Central, Notification, Dialog, Message, Error, Confirm, Progress, non-intrusive UI, user communication | 2026-05-31 | [AL_NOTIFICATIONS_DIALOG_GUIDE.md](al/AL_NOTIFICATIONS_DIALOG_GUIDE.md) |
| C#: Language Fundamentals | C#, .NET, Value Types, Reference Types, Nullable, Operators, Control Flow, Pattern Matching, Loops, Casting, switch expression | 2026-05-31 | [CSHARP_LANGUAGE_FUNDAMENTALS.md](csharp/CSHARP_LANGUAGE_FUNDAMENTALS.md) |
| C#: Generics & Collections Guide | C#, .NET, Generics, Collections, List, Dictionary, HashSet, Queue, Stack, Array, IEnumerable, ICollection, IList, Constraints, Covariance | 2026-05-31 | [CSHARP_GENERICS_COLLECTIONS_GUIDE.md](csharp/CSHARP_GENERICS_COLLECTIONS_GUIDE.md) |
| C#: LINQ Guide | C#, .NET, LINQ, IEnumerable, IQueryable, Where, Select, GroupBy, Join, OrderBy, Aggregate, Deferred Execution | 2026-05-31 | [CSHARP_LINQ_GUIDE.md](csharp/CSHARP_LINQ_GUIDE.md) |
| C#: Async/Await Guide | C#, .NET, async, await, Task, ValueTask, CancellationToken, ConfigureAwait, IAsyncEnumerable, async streams | 2026-05-31 | [CSHARP_ASYNC_AWAIT_GUIDE.md](csharp/CSHARP_ASYNC_AWAIT_GUIDE.md) |
| C#: Exceptions Guide | C#, .NET, Exceptions, try, catch, finally, throw, IDisposable, using, custom exceptions, ExceptionDispatchInfo | 2026-05-31 | [CSHARP_EXCEPTIONS_GUIDE.md](csharp/CSHARP_EXCEPTIONS_GUIDE.md) |
| C#: I/O & Serialization Guide | C#, .NET, File I/O, StreamReader, StreamWriter, FileStream, Path, Directory, System.Text.Json, JsonSerializer, JsonDocument, JsonNode, Encoding | 2026-05-31 | [CSHARP_IO_SERIALIZATION_GUIDE.md](csharp/CSHARP_IO_SERIALIZATION_GUIDE.md) |
| C#: Delegates, Events & Lambda Expressions | C#, .NET, Delegates, Events, Lambda, Action, Func, Predicate, EventHandler, Closures, Multicast | 2026-05-31 | [CSHARP_DELEGATES_EVENTS_LAMBDAS.md](csharp/CSHARP_DELEGATES_EVENTS_LAMBDAS.md) |
| C#: Span\<T\> and Memory\<T\> Guide | C#, .NET, Span, Memory, ReadOnlySpan, ReadOnlyMemory, ref struct, stackalloc, MemoryMarshal, performance, zero-copy | 2026-05-31 | [CSHARP_SPAN_MEMORY_GUIDE.md](csharp/CSHARP_SPAN_MEMORY_GUIDE.md) |
| C#: Extension Methods Guide | C#, .NET, Extension Methods, this keyword, static class, extension blocks, C# 14, extension properties, fluent API | 2026-05-31 | [CSHARP_EXTENSION_METHODS_GUIDE.md](csharp/CSHARP_EXTENSION_METHODS_GUIDE.md) |
| C#: Nullable Reference Types Guide | C#, .NET, Nullable Reference Types, null safety, flow analysis, [NotNullWhen], [MaybeNull], [MemberNotNull], nullable context, NRT, null-forgiving operator | 2026-05-31 | [CSHARP_NULLABLE_REFERENCE_TYPES_GUIDE.md](csharp/CSHARP_NULLABLE_REFERENCE_TYPES_GUIDE.md) |
| C#: Attributes & Reflection Guide | C#, .NET, Attributes, Reflection, custom attributes, AttributeUsage, Type, Assembly, MethodInfo, caller info, [Obsolete], [Conditional] | 2026-05-31 | [CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md](csharp/CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md) |
| C#: Async Streams Guide | C#, .NET, IAsyncEnumerable, await foreach, async streams, IAsyncEnumerator, IAsyncDisposable, EnumeratorCancellation, WithCancellation, yield return | 2026-05-31 | [CSHARP_ASYNC_STREAMS_GUIDE.md](csharp/CSHARP_ASYNC_STREAMS_GUIDE.md) |
| C#: Operator Overloading Guide | C#, .NET, operator overloading, implicit conversion, explicit conversion, comparison operators, arithmetic operators, user-defined operators, C# 14, compound assignment | 2026-05-31 | [CSHARP_OPERATOR_OVERLOADING_GUIDE.md](csharp/CSHARP_OPERATOR_OVERLOADING_GUIDE.md) |
| C#: Source Generators Guide | C#, .NET, source generators, IIncrementalGenerator, Roslyn, code generation, analyzer, syntax tree, semantic model, interceptors | 2026-05-31 | [CSHARP_SOURCE_GENERATORS_GUIDE.md](csharp/CSHARP_SOURCE_GENERATORS_GUIDE.md) |
| C#: Unsafe Code Guide | C#, .NET, unsafe, pointers, fixed statement, stackalloc, function pointers, delegate*, GC pinning, memory management, AllowUnsafeBlocks | 2026-05-31 | [CSHARP_UNSAFE_CODE_GUIDE.md](csharp/CSHARP_UNSAFE_CODE_GUIDE.md) |
| C#: Interop Guide | C#, .NET, P/Invoke, DllImport, LibraryImport, COM interop, marshaling, MarshalAs, StructLayout, native, unmanaged, platform invoke | 2026-05-31 | [CSHARP_INTEROP_GUIDE.md](csharp/CSHARP_INTEROP_GUIDE.md) |
| C#: Expression Trees Guide | C#, .NET, Expression, expression trees, LINQ, IQueryable, ExpressionVisitor, System.Linq.Expressions, EF Core, dynamic queries | 2026-05-31 | [CSHARP_EXPRESSION_TREES_GUIDE.md](csharp/CSHARP_EXPRESSION_TREES_GUIDE.md) |
| .NET MAUI Shell Navigation Guide | .NET MAUI, Shell, Navigation, GoToAsync, Routes, TabBar, Flyout, QueryProperty | 2026-05-31 | [MAUI_SHELL_NAVIGATION_GUIDE.md](maui/MAUI_SHELL_NAVIGATION_GUIDE.md) |
| .NET MAUI XAML & Data Binding Guide | .NET MAUI, XAML, Data Binding, INotifyPropertyChanged, IValueConverter, Compiled Bindings, x:DataType, MultiBinding, ObservableCollection, StringFormat | 2026-05-31 | [MAUI_XAML_DATA_BINDING_GUIDE.md](maui/MAUI_XAML_DATA_BINDING_GUIDE.md) |
| .NET MAUI MVVM & CommunityToolkit.Mvvm Guide | .NET MAUI, MVVM, CommunityToolkit.Mvvm, ObservableObject, RelayCommand, Source Generators, ViewModel, ICommand | 2026-05-31 | [MAUI_MVVM_COMMUNITY_TOOLKIT_GUIDE.md](maui/MAUI_MVVM_COMMUNITY_TOOLKIT_GUIDE.md) |
| .NET MAUI Controls & Layouts Guide | .NET MAUI, Controls, Layouts, CollectionView, Grid, StackLayout, FlexLayout, Label, Button, Entry, Border | 2026-05-31 | [MAUI_CONTROLS_LAYOUTS_GUIDE.md](maui/MAUI_CONTROLS_LAYOUTS_GUIDE.md) |
| .NET MAUI Styles & Resources Guide | .NET MAUI, XAML, Styles, ResourceDictionary, StaticResource, DynamicResource, AppThemeBinding, Theming, BasedOn | 2026-05-31 | [MAUI_STYLES_RESOURCES_GUIDE.md](maui/MAUI_STYLES_RESOURCES_GUIDE.md) |
| .NET MAUI Platform Integration Guide | .NET MAUI, Platform, Android, iOS, Windows, macOS, Partial Classes, Essentials, Permissions, Conditional Compilation | 2026-05-31 | [MAUI_PLATFORM_INTEGRATION_GUIDE.md](maui/MAUI_PLATFORM_INTEGRATION_GUIDE.md) |
| .NET MAUI Data Storage Guide | .NET MAUI, SQLite, Preferences, SecureStorage, FileSystem, sqlite-net-pcl, Local Storage, Data Persistence | 2026-05-31 | [MAUI_DATA_STORAGE_GUIDE.md](maui/MAUI_DATA_STORAGE_GUIDE.md) |
| .NET MAUI Performance Guide | .NET MAUI, Performance, Compiled Bindings, x:DataType, CollectionView, Startup, Trimming, Hot Reload, Layout Optimization | 2026-05-31 | [MAUI_PERFORMANCE_GUIDE.md](maui/MAUI_PERFORMANCE_GUIDE.md) |
| .NET MAUI — Xamarin.Forms Migration Guide | .NET MAUI, Xamarin.Forms, Migration, Upgrade Assistant, Namespace Changes, Breaking Changes | 2026-05-31 | [MAUI_XAMARIN_MIGRATION_GUIDE.md](maui/MAUI_XAMARIN_MIGRATION_GUIDE.md) |
| Knowledge MCP Server — Copilot CLI Configuration | MCP, Copilot CLI, Knowledge Server, Configuration, mcp-config.json, HTTP Transport | 2026-05-31 | [KNOWLEDGE_MCP_COPILOT_CLI_CONFIG.md](KNOWLEDGE_MCP_COPILOT_CLI_CONFIG.md) |
| Language-Specific Placeholder Handling | Template, Initialization, Placeholders, Language-Specific, Python, C#, AL Language, TypeScript | 2026-06-15 | [LANGUAGE_SPECIFIC_PLACEHOLDERS.md](LANGUAGE_SPECIFIC_PLACEHOLDERS.md) |
| Quick Logging Reference | Python, Logging, Quick Reference, Logger, Log Levels, File Rotation | 2026-06-15 | [LOGGING_QUICK_REFERENCE.md](LOGGING_QUICK_REFERENCE.md) |
| MANDATORY READ — EXECUTE EVERY COMMAND BLOCK (not optional) | AI Agent Behaviour, Session Startup, Checklist, Serena, Git, Branch Safety | 2026-06-15 | [MANDATORY_READ_BEFORE_STARTING.md](MANDATORY_READ_BEFORE_STARTING.md) |
| Session Log Compression — Quick Reference | Session Management, SESSION_LOG.md, Compression, Archive, Quick Reference | 2026-06-15 | [SESSION_LOG_COMPRESSION_QUICK_REF.md](SESSION_LOG_COMPRESSION_QUICK_REF.md) |
| STOP Instruction Handling | AI Agent Behaviour, STOP Protocol, Halt, LLM Architecture, Context Management | 2026-06-15 | [STOP_INSTRUCTION_HANDLING.md](STOP_INSTRUCTION_HANDLING.md) |

---

## 🐛 Bug Fixes

| Title | Tags | Date Added | Link |
|-------|------|------------|------|
| Bug Fix: Template Script Path Resolution (`.github/scripts/`) | scripts, path-resolution, validate-template-config, CI | 2026-05-01 | [TEMPLATE_SCRIPT_PATH_RESOLUTION_BUG_FIX.md](TEMPLATE_SCRIPT_PATH_RESOLUTION_BUG_FIX.md) |
| Bug Fix: PowerShell Scripts with Unicode — Must Use UTF-8 BOM | PowerShell, UTF-8, BOM, Encoding, Unicode, ParseError, Windows | 2026-05-01 | [POWERSHELL_UTF8_BOM_SCRIPT_ENCODING.md](POWERSHELL_UTF8_BOM_SCRIPT_ENCODING.md) |
| `dict.get(key)` Silently Clears Nullable Fields on Upsert Update Path | Python, dict, upsert, update, sync, nullable, data-loss, Bug Fix | 2026-04-30 | [DICT_GET_SILENT_CLEAR_ON_UPSERT.md](DICT_GET_SILENT_CLEAR_ON_UPSERT.md) |
| Unguarded `_get_main_window()` Anti-Pattern | Python, PyQt6, GUI, Anti-Pattern, Crash, Bug Fix, Code Review, Critical | 2026-04-30 | [UNGUARDED_MAIN_WINDOW_ANTIPATTERN.md](UNGUARDED_MAIN_WINDOW_ANTIPATTERN.md) |
| AL Language: SourceTableTemporary + COPY Function Gotcha | AL Language, Business Central, SourceTableTemporary, COPY, Temporary Records, Runtime Error, Page, Bug Fix | 2026-04-14 | [AL_SOURCE_TABLE_TEMPORARY_COPY_GOTCHA.md](al/AL_SOURCE_TABLE_TEMPORARY_COPY_GOTCHA.md) |
| AL Temporary Record Copy(true) Chain — var vs By-Value Parameter Trap | AL Language, Business Central, Temporary Records, var Parameter, Copy, Shared Store, Bug Pattern, Debugging | 2026-04-27 | [AL_TEMP_RECORD_VAR_PARAMETER_COPY_CHAIN.md](al/AL_TEMP_RECORD_VAR_PARAMETER_COPY_CHAIN.md) |

---

## 📚 Other

| Title | Tags | Date Added | Link |
|-------|------|------------|------|
| Copilot Knowledge Integration Guide | Copilot, Knowledge Base, Integration, Workflow, Automation | 2026-02-06 | [COPILOT_INTEGRATION_GUIDE.md](agents/COPILOT_INTEGRATION_GUIDE.md) |
| Example: Knowledge Extraction Conversation | Meta-Example, Learning, Knowledge Management, Decision Making | 2026-02-06 | [EXAMPLE_KNOWLEDGE_EXTRACTION_CONVERSATION.md](agents/EXAMPLE_KNOWLEDGE_EXTRACTION_CONVERSATION.md) |
| AL Language: Page Types & Modal Dialog Guide | AL Language, Business Central, PageType, Modal, ConfirmationDialog, PromptDialog, NavigatePage, Page Types Reference | 2026-04-17 | [AL_PAGE_TYPES_MODAL_DIALOG_GUIDE.md](al/AL_PAGE_TYPES_MODAL_DIALOG_GUIDE.md) |
| AL Language: Reports Development Guide | AL Language, Business Central, Reports, Dataset, Layouts, Excel, RDLC, Word, Triggers, Best Practices | 2026-05-14 | [AL_REPORTS_DEVELOPMENT_GUIDE.md](al/AL_REPORTS_DEVELOPMENT_GUIDE.md) |
| TM #68: Knowledge MCP Uploads Are DB-Only — No File Written to Disk | Knowledge MCP, Upload, DB-only, server.py, _chunk_and_index_sync, raw_text, documents.content, Architecture | 2026-06-08 | [teachable-moments/TM_68_KNOWLEDGE_MCP_UPLOAD_IS_DB_ONLY.md](teachable-moments/TM_68_KNOWLEDGE_MCP_UPLOAD_IS_DB_ONLY.md) |
| AL Language Server MCP — Complete Tool Reference | AL MCP, Business Central, al_compile, al_symbolsearch, al_inspectpage, al_getdiagnostics, al_addproject, al_symbolrelations, al_build, al_publish, MCP Tools, Tool Reference | 2026-06-14 | [AL_LANGUAGE_SERVER_MCP.md](tools/AL_LANGUAGE_SERVER_MCP.md) |
| TM #04: Session Log Reading Failure — Wrong Status Report | session log, log reading, active work, log compression, status report, SESSION_LOG | 2026-02-11 | [teachable-moments/TM_04_SESSION_LOG_READING_FAILURE.md](teachable-moments/TM_04_SESSION_LOG_READING_FAILURE.md) |
| TM #11: Test Creation Without Understanding | AL Language, Business Central, test creation, LibraryRetail, referential integrity, test setup, testing | 2026-02-11 | [teachable-moments/TM_11_TEST_CREATION_WITHOUT_UNDERSTANDING.md](teachable-moments/TM_11_TEST_CREATION_WITHOUT_UNDERSTANDING.md) |
| TM #13: AL Codeunit Parameters Create Copies | AL Language, Business Central, codeunit, parameter, copy behavior, ErrorMessageMgt, stateful codeunit | 2026-02-13 | [teachable-moments/TM_13_AL_CODEUNIT_PARAMETER_COPIES.md](teachable-moments/TM_13_AL_CODEUNIT_PARAMETER_COPIES.md) |
| TM #57: AL Language Server MCP — Canonical Compile Invocation | AL Language, Business Central, MCP, al-language-server, al_compile, al_getdiagnostics, parameters wrapper, wrong params, API shape | 2026-06-14 | [teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION.md](teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION.md) |
| AL MCP & LSP Implementation Guide | AL LSP, AL Language Server, MCP, Business Central, v18 beta, file lock, al launchlspserver, al launchmcpserver, two-MCP, dotnet tool, Python bridge | 2026-06-23 | [AL_MCP_LSP_IMPLEMENTATION_GUIDE.md](tools/AL_MCP_LSP_IMPLEMENTATION_GUIDE.md) |
| AL LSP MCP Server — Complete Reference | AL LSP, MCP, Business Central, Language Server Protocol, Python Bridge, go-to-definition, find-references, hover, rename, type hierarchy, al launchlspserver, stdio | 2026-06-14 | [AL_LSP_MCP_SERVER.md](tools/AL_LSP_MCP_SERVER.md) |
| Publishing AL Apps to a BC Docker Container — Working Reference | AL Language, Business Central, BC Docker, al publishapp, al publish, tenant, ForceSync, schemaupdatemode, al-language-server MCP, NavUserPassword | 2026-06-26 | [AL_BC_DOCKER_PUBLISH_GUIDE.md](al/AL_BC_DOCKER_PUBLISH_GUIDE.md) |
| MCP Python SDK — Implementation Guide | MCP, Python SDK, FastMCP, Tool Server, Context, Lifespan, Transport, stdio, Streamable HTTP, OAuth, Structured Output, Testing, Python | 2026-06-16 | [MCP_PYTHON_SDK_GUIDE.md](tools/MCP_PYTHON_SDK_GUIDE.md) |
| Using .github/instructions/ for Copilot Behavioral Rules | GitHub Copilot, instructions, applyTo, behavioral rules, coding standards, workflow gates, custom instructions | 2026-06-24 | [GITHUB_COPILOT_INSTRUCTIONS_FOLDER.md](tools/GITHUB_COPILOT_INSTRUCTIONS_FOLDER.md) |
| TM #70: Agent `tools:` List Must Match What the Instructions Tell It to Do | Agent Architecture, Tools List, Bash, Git, Frontmatter, Claude Agents, Mismatch, Silent Failure | 2026-06-14 | [teachable-moments/TM_70_AGENT_TOOLS_LIST_MUST_MATCH_INSTRUCTIONS.md](teachable-moments/TM_70_AGENT_TOOLS_LIST_MUST_MATCH_INSTRUCTIONS.md) |
| TM #71: Parse the XUnit XML — Never Trust Streaming Test Output for Pass/Fail Verdict | AL Language, Business Central, Testing, BcContainerHelper, Run-TestsInBcContainer, XUnit, Streaming Output, Verification | 2026-06-14 | [teachable-moments/TM_71_AL_TEST_RESULTS_PARSE_XML_NOT_STREAMING_LOG.md](teachable-moments/TM_71_AL_TEST_RESULTS_PARSE_XML_NOT_STREAMING_LOG.md) |
| TM #72: CommonMark Closing Fences Must Match Opener Depth — Simple Toggle Is Wrong | Markdown, CommonMark, Format Checker, Code Fences, Backticks, Python, Parser Bug, format_checker | 2026-06-15 | [teachable-moments/TM_72_COMMONMARK_FENCE_DEPTH_AWARE_TRACKING.md](teachable-moments/TM_72_COMMONMARK_FENCE_DEPTH_AWARE_TRACKING.md) |
| TM #73: Rules Files Lose Salience Mid-Session — Behavioral SOPs Belong in CLAUDE.md | Claude Code, Rules Files, Behavioral SOP, CLAUDE.md, Session Context, MCP Tools, search_knowledge | 2026-06-16 | [teachable-moments/TM_73_RULES_FILES_LOSE_SALIENCE_MID_SESSION.md](teachable-moments/TM_73_RULES_FILES_LOSE_SALIENCE_MID_SESSION.md) |
| TM #74: AI_UPDATE.md Must Be Applied at Session Start, Not Mid-Session | AI_UPDATE, session-start, instruction-following, template-propagation, Claude, Copilot | 2026-06-16 | [teachable-moments/TM_74_AI_UPDATE_MID_SESSION_TIMING.md](teachable-moments/TM_74_AI_UPDATE_MID_SESSION_TIMING.md) |
| TM #75: Behavioral Default vs Specific Rules — General Gate Required | Claude Code, Rules Files, Behavioral SOP, CLAUDE.md, MCP Tools, Agents, Default Work Mode | 2026-06-16 | [teachable-moments/TM_75_BEHAVIORAL_DEFAULT_VS_SPECIFIC_RULES.md](teachable-moments/TM_75_BEHAVIORAL_DEFAULT_VS_SPECIFIC_RULES.md) |
| TM #76: Squash-Merge Deletes Base Branch and Auto-Closes Stacked PRs | GitHub, Pull Request, Squash Merge, Stacked PRs, Branch Cleanup, git rebase, PR workflow | 2026-06-23 | [teachable-moments/TM_76_SQUASH_MERGE_CLOSES_STACKED_PRS.md](teachable-moments/TM_76_SQUASH_MERGE_CLOSES_STACKED_PRS.md) |
| TM #77: Serena Update — Stop Full Process Tree Before git pull | Serena, PowerShell, Process Tree, Git, Update, File Lock, taskkill, Stop-Process | 2026-06-24 | [teachable-moments/TM_77_SERENA_UPDATE_STOP_PROCESS_TREE.md](teachable-moments/TM_77_SERENA_UPDATE_STOP_PROCESS_TREE.md) |
| TM #78: Branch Creation Skipped Mid-Conversation; Violation Response Was Shallow | git, branch, rule-violation, behavioral, session-management | 2026-06-24 | [teachable-moments/TM_78_BRANCH_BEFORE_EDIT_VIOLATION.md](teachable-moments/TM_78_BRANCH_BEFORE_EDIT_VIOLATION.md) |
| TM #79: Pre-Task Assessment Gate — enforcement gate fires at task start, not just documented defaults | task assessment, enforcement gate, MCP-first, pre-task check, mid-task escalation, agent delegation | 2026-06-24 | [teachable-moments/TM_79_PRE_TASK_ASSESSMENT_GATE.md](teachable-moments/TM_79_PRE_TASK_ASSESSMENT_GATE.md) |
| TM #80: Guardrail Extraction Pattern — extract inline copilot-instructions.md rules to .github/instructions/ files | GitHub Copilot, instructions files, guardrails, copilot-instructions.md, rule extraction, applyTo | 2026-06-24 | [teachable-moments/TM_80_GUARDRAIL_EXTRACTION_TO_INSTRUCTIONS_FILES.md](teachable-moments/TM_80_GUARDRAIL_EXTRACTION_TO_INSTRUCTIONS_FILES.md) |
| TM #81: MCP Tool Selection — Description-Based Routing Replaces Named-Tool Rules | MCP tools, task assessment, behavioral gate, tool routing, tool description, behavioral inertia, search_knowledge, Serena, sequential thinking | 2026-06-25 | [teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md](teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md) |
| TM #82: Cross-Repo Task Guard — absolute paths in a task don't uniquely identify the target repo | cross-repo, git, session, task-scope, path-ambiguity, repo-target, confirmation | 2026-06-25 | [teachable-moments/TM_82_CROSS_REPO_TASK_GUARD.md](teachable-moments/TM_82_CROSS_REPO_TASK_GUARD.md) |
| TM #83: Tech-Specific Exceptions Belong in Dedicated Rule Files — General-Purpose Rules Must Not Carry Tech Exceptions | rule design, sync failures, AL/BC, dedicated file, Copilot, claude-rules, reviewer, mirror divergence | 2026-06-26 | [teachable-moments/TM_83_TECH_SPECIFIC_EXCEPTIONS_DEDICATED_RULE_FILE.md](teachable-moments/TM_83_TECH_SPECIFIC_EXCEPTIONS_DEDICATED_RULE_FILE.md) |
| TM #84: Review Mode Selection — Workflow vs. Inline vs. Quick Check | review, code-review, inline review, workflow review, /review skill, pure-doc PR, review mode | 2026-06-26 | [teachable-moments/TM_84_REVIEW_MODE_SELECTION.md](teachable-moments/TM_84_REVIEW_MODE_SELECTION.md) |
| TM #85: Stale Plan File Re-execution Risk After CLI Crash | plan file, stale plan, CLI crash, session recovery, re-execution, git log check | 2026-06-26 | [teachable-moments/TM_85_STALE_PLAN_REEXECUTION_RISK.md](teachable-moments/TM_85_STALE_PLAN_REEXECUTION_RISK.md) |
| TM #86: BC "Duplicate Package ID" — Unpublish via Docker Before Republishing | BC, Business Central, AL, publish, duplicate package ID, Docker, NavAdminTool, packageId, republish, forceupgrade | 2026-06-27 | [teachable-moments/TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN.md](teachable-moments/TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN.md) |
| TM #87: KB Lookup and Code Navigation Are Complementary, Not Competing | task assessment, KB lookup, code navigation, behavioral gate, tool selection, implementation planning, tool categories, MCP tools, description-based routing | 2026-06-27 | [teachable-moments/TM_87_KB_LOOKUP_COMPLEMENTS_CODE_NAVIGATION.md](teachable-moments/TM_87_KB_LOOKUP_COMPLEMENTS_CODE_NAVIGATION.md) |
| TM #88: `IsInitialized` Stays True After Per-Method DB Rollback | AL Language, Business Central, test isolation, IsInitialized, per-method rollback, Test Runner, codeunit, SingleInstance, sentinel record | 2026-06-27 | [teachable-moments/TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md](teachable-moments/TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md) |
| TM #89: Test Setup Must Seed ALL No. Series Fields, Not Just the Ones You Know You Use | AL Language, Business Central, test isolation, No. Series, Initialize, seeding gap, ambient state, test order dependency, LibraryUtility | 2026-06-27 | [teachable-moments/TM_89_TEST_SETUP_NO_SERIES_GAPS.md](teachable-moments/TM_89_TEST_SETUP_NO_SERIES_GAPS.md) |
| TM #90: `git branch -r --merged main` Silently Misses Squash-Merged Branches | git, squash merge, rebase merge, stale branches, housekeeping, branch detection, gh pr list, git ls-remote | 2026-06-27 | [teachable-moments/TM_90_GIT_SQUASH_MERGE_BRANCH_DETECTION.md](teachable-moments/TM_90_GIT_SQUASH_MERGE_BRANCH_DETECTION.md) |
| TM #91: User Manuals Must Include Administrator Setup | user manual, documentation, administrator setup, role coverage, gift cards, feature gate, manual completeness | 2026-06-27 | [teachable-moments/TM_91_USER_MANUAL_MUST_INCLUDE_SETUP.md](teachable-moments/TM_91_USER_MANUAL_MUST_INCLUDE_SETUP.md) |
| TM #92: Article Intake Must Be a Structured Skill, Not Ad-Hoc Steps | article intake, process-article, knowledge management, TM workflow, audit, cross-link, index, automation | 2026-06-27 | [teachable-moments/TM_92_ARTICLE_INTAKE_MUST_BE_AUTOMATED.md](teachable-moments/TM_92_ARTICLE_INTAKE_MUST_BE_AUTOMATED.md) |
| TM #93: Combined Branch Not Pulled from Main After Merge — User Had to Prompt It | AI Agent Behaviour, Git Workflow, Branch Management, Combined Branch, Anti-Pattern, Checklist | 2026-06-28 | [teachable-moments/TM_93_COMBINED_BRANCH_NOT_PULLED_FROM_MAIN.md](teachable-moments/TM_93_COMBINED_BRANCH_NOT_PULLED_FROM_MAIN.md) |
| TM #94: Agent Reads Wrong Files During Review — Current Branch Context Lost | AI Agent Behaviour, Code Review, Branch Context, Context Drift, Long Sessions, Anti-Pattern | 2026-06-28 | [teachable-moments/TM_94_REVIEW_WRONG_FILES_BRANCH_CONTEXT_LOSS.md](teachable-moments/TM_94_REVIEW_WRONG_FILES_BRANCH_CONTEXT_LOSS.md) |
| TM #95: Apology Phrases Slip Through Despite Explicit Rules — Positive Framing Fixes This | AI Agent Behaviour, No-Apology Rule, Instruction Enforcement, Positive Framing, Anti-Pattern | 2026-06-28 | [teachable-moments/TM_95_NO_APOLOGY_POSITIVE_FRAMING_PATTERN.md](teachable-moments/TM_95_NO_APOLOGY_POSITIVE_FRAMING_PATTERN.md) |
| TM #96: Check the Existing Codebase Before Implementing Any AL Pattern | AI Agent Behaviour, AL Language, Business Central, Pattern Implementation, Codebase Search, Anti-Pattern, Serena | 2026-06-28 | [teachable-moments/TM_96_CHECK_CODEBASE_BEFORE_AL_PATTERN.md](teachable-moments/TM_96_CHECK_CODEBASE_BEFORE_AL_PATTERN.md) |
| TM #98: Wrong-Arg TypeError Hidden by Bare except in Worker Loop — Changed Counter Always 0 | AI Agent Behaviour, Code Review, Error Handling, Silent Failure, Worker Loop, Reviewer Workflow, Anti-Pattern | 2026-06-29 | [teachable-moments/TM_98_WRONG_ARG_HIDDEN_BY_BARE_EXCEPT.md](teachable-moments/TM_98_WRONG_ARG_HIDDEN_BY_BARE_EXCEPT.md) |
| TM #97: Session Summary Description Does Not Bypass the Pre-Task MCP Gate | AI Agent Behaviour, MCP, Pre-Task Gate, search_knowledge, Serena, Rule Violation, Workflow Discipline | 2026-06-28 | [teachable-moments/TM_97_SESSION_SUMMARY_DOES_NOT_BYPASS_MCP_GATE.md](teachable-moments/TM_97_SESSION_SUMMARY_DOES_NOT_BYPASS_MCP_GATE.md) |
| TM #99: Unfixed Review Findings Must Be Captured to PENDING_NOTES — Not Silently Dropped | AI Agent Behaviour, Code Review, Review Findings, PENDING_NOTES, Anti-Pattern, Process | 2026-07-02 | [teachable-moments/TM_99_REVIEW_FINDINGS_CAPTURE.md](teachable-moments/TM_99_REVIEW_FINDINGS_CAPTURE.md) |
| TM #100: A Skill's Own Completion Report Does Not Substitute for `list_pending_work.md` | AI Agent Behaviour, list_pending_work, skill report, pending work, SESSION_LOG, scope substitution | 2026-07-04 | [teachable-moments/TM_100_SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK.md](teachable-moments/TM_100_SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK.md) |
| TM #101: Confirming a User Statement That Your Own Tool Output Contradicts | AI Agent Behaviour, verification discipline, honesty, no_fabrication, tool evidence | 2026-06-30 | [teachable-moments/TM_101_CONFIRM_USER_STATEMENT_CONTRADICTED_BY_TOOL.md](teachable-moments/TM_101_CONFIRM_USER_STATEMENT_CONTRADICTED_BY_TOOL.md) |
| TM #102: "What is next?" Answered from Single Source, Missed User Task | AI Agent Behaviour, list_pending_work, pending work, SESSION_LOG, INDEX.md, verification | 2026-07-04 | [teachable-moments/TM_102_NEXT_STEPS_SINGLE_SOURCE_MISS.md](teachable-moments/TM_102_NEXT_STEPS_SINGLE_SOURCE_MISS.md) |
| TM #103: Sequentialthinking Judged as Fitting, Then Silently Replaced by Internal Reasoning | AI Agent Behaviour, task_assessment, sequentialthinking, tool invocation, behavioral inertia | 2026-07-05 | [teachable-moments/TM_103_TOOL_FIT_JUDGED_BUT_NOT_INVOKED.md](teachable-moments/TM_103_TOOL_FIT_JUDGED_BUT_NOT_INVOKED.md) |
| TM #104: Tool-Metadata Check Skipped Entirely — Prior Knowledge Substituted for the Look-Up Step | AI Agent Behaviour, task_assessment, MCP tools, tool selection, behavioral inertia | 2026-07-05 | [teachable-moments/TM_104_TOOL_METADATA_CHECK_SKIPPED_PRIOR_KNOWLEDGE_SUBSTITUTED.md](teachable-moments/TM_104_TOOL_METADATA_CHECK_SKIPPED_PRIOR_KNOWLEDGE_SUBSTITUTED.md) |
| TM #105: A "Fail Open on Crash" Fix Also Swallowed Every Deliberate Deny | Shell Scripting, Copilot Hooks, fail-open, error handling, code review, exit codes | 2026-07-06 | [teachable-moments/TM_105_FAIL_OPEN_FIX_SWALLOWED_DELIBERATE_DENIES.md](teachable-moments/TM_105_FAIL_OPEN_FIX_SWALLOWED_DELIBERATE_DENIES.md) |
| Copilot CLI Hooks — Real Schema and the preToolUse Decision Contract | Copilot CLI, Hooks, preToolUse, postToolUse, Schema, Decision Contract, Fail-Open | 2026-07-06 | [COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md](agents/COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md) |
| TM #106: Two Silent Fail-Open Traps in Copilot CLI preToolUse Hooks | Copilot CLI, Hooks, preToolUse, fail-open, exit codes, invocation, security | 2026-07-06 | [teachable-moments/TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md](teachable-moments/TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md) |
| TM #107: `asserterror` Rolls Back ALL Uncommitted Writes, Not Just the Failing Call's Own | AL Language, Business Central, Testing, asserterror, Commit, Transaction Rollback, Test Isolation | 2026-07-06 | [teachable-moments/TM_107_AL_ASSERTERROR_ROLLS_BACK_UNCOMMITTED_SETUP.md](teachable-moments/TM_107_AL_ASSERTERROR_ROLLS_BACK_UNCOMMITTED_SETUP.md) |
| TM #108: Claude Code UserPromptSubmit Hooks — Relative Script Paths Are CWD-Dependent, Use CLAUDE_PROJECT_DIR | Claude Code, Hooks, UserPromptSubmit, PowerShell, CLAUDE_PROJECT_DIR, Working Directory | 2026-07-06 | [teachable-moments/TM_108_CLAUDE_CODE_HOOK_RELATIVE_PATH_CWD.md](teachable-moments/TM_108_CLAUDE_CODE_HOOK_RELATIVE_PATH_CWD.md) |
| TM #109: An Auto-Reformat Pass Corrupted Markdown Into One-Sentence-Per-Paragraph — Caught Only By Reviewing the Diff Before Committing | Markdown, mdformat, Auto-Reformat, Data Integrity, Diff Review, Knowledge MCP, Quality Gate | 2026-07-07 | [teachable-moments/TM_109_AUTOREFORMAT_CORRUPTED_MARKDOWN_CAUGHT_BY_DIFF_REVIEW.md](teachable-moments/TM_109_AUTOREFORMAT_CORRUPTED_MARKDOWN_CAUGHT_BY_DIFF_REVIEW.md) |
| AL Language: Object Types Reference | AL Language, Business Central, Object Types, Codeunit SubTypes, Table, Page, Enum, Interface, Query, Reference | 2026-05-29 | [AL_OBJECT_TYPES_REFERENCE.md](al/AL_OBJECT_TYPES_REFERENCE.md) |
| AL Language: Event System Guide | AL Language, Business Central, Events, IntegrationEvent, BusinessEvent, EventSubscriber, Publisher, Subscriber, SkipOnMissingLicense | 2026-05-29 | [AL_EVENT_SYSTEM_GUIDE.md](al/AL_EVENT_SYSTEM_GUIDE.md) |
| AL Language: Query Object Guide | AL Language, Business Central, Query, OData, DataItemLink, SqlJoinType, DataAccessIntent, NCCI, SIFT, Performance, FlowField | 2026-05-29 | [AL_QUERY_OBJECT_GUIDE.md](al/AL_QUERY_OBJECT_GUIDE.md) |

---

## Contributing

To submit new knowledge to this knowledge base:

**Simple Method** (Recommended):
1. **Create file** in `docs/articles/` with any name and your notes
2. **Run**: `@workspace Integrate knowledge files from docs/articles/`
3. **Copilot handles**: Analysis, template formatting, INDEX.md update
4. **Review & commit**: Check changes and commit

For detailed instructions, see [README.md](README.md).

---

**Note**: This index is maintained through Copilot integration. The structure follows the template in `_KNOWLEDGE_TEMPLATE.md`.
