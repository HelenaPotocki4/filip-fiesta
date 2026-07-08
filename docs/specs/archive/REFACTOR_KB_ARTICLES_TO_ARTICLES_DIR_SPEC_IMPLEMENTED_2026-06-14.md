# Refactor: Move KB Article Files from docs/knowledge/knowledge/ to docs/articles/

**Version**: 1.0
**Date**: 2026-06-14
**Status**: Planned
**Priority**: High
**Estimated Effort**: 3–5 hours (manual file operations + verification)

---

## Key Features Summary

### Core Change

Move ~155 indexed KB article files from the flat `docs/knowledge/knowledge/` directory
into the subdirectory structure already declared by `docs/articles/INDEX.md`. Fix all
resulting broken cross-references. Remove stale duplicates and dangling INDEX rows.

### Why This Matters

- `docs/articles/INDEX.md` lists 280 articles with subdirectory links (`al/`, `csharp/`,
  `maui/`, `agents/`, `tools/`) — **every subdirectory link is currently broken** because
  the files live in `docs/knowledge/knowledge/` instead.
- The Knowledge MCP server `config.json` already has `"articles_dir": "docs/articles"`.
  Once files land there, the watchdog picks them up automatically — no server config change
  is needed.
- `docs/articles/tools/` already exists with 3 files (canonical MCP references). The
  remaining subdirs (`al/`, `agents/`, `csharp/`, `maui/`) must be created.

### Non-Goals

- Do not change the INDEX.md link structure (subdirectory paths stay as declared)
- Do not create new articles or change article content (except the one merge in Phase 1)
- Do not modify the Knowledge MCP server code or config
- Do not touch `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`,
  `docs/articles/tools/AL_LSP_MCP_SERVER.md`, or
  `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` except for the cross-reference fix in
  Phase 9 and the content merge in Phase 1

---

## Overview

`docs/articles/INDEX.md` is the authoritative catalog of the project knowledge base. It
currently declares 280 entries, the majority linking to subdirectory paths that do not
exist (`al/AL_CLEAN_CODE_CHECKLIST.md`, `csharp/CSHARP_LINQ_GUIDE.md`, etc.). The actual
files are flat in `docs/knowledge/knowledge/` (176 files). This refactor corrects that
by moving files to match what INDEX already declares.

After the move, the MCP watchdog re-indexes automatically and all INDEX links resolve.

---

## Current State

### What Exists

- `docs/knowledge/knowledge/` — 176 flat `.md` files (all KB articles mixed together)
- `docs/articles/INDEX.md` — 280 entries, most with broken relative links
- `docs/articles/tools/` — 3 files: `KNOWLEDGE_MCP_SERVER.md`, `AL_LANGUAGE_SERVER_MCP.md`,
  `AL_LSP_MCP_SERVER.md` (canonical, written as authoritative references)
- `docs/articles/teachable-moments/` — 2 files (recently added TMs 68 and 70)
- `docs/articles/` root — ~15 files: `INDEX.md`, `README.md`, `_KNOWLEDGE_TEMPLATE.md`,
  2 template-specific articles

### What's Missing / Broken

- `docs/articles/al/` — does not exist; INDEX links 55+ articles there
- `docs/articles/agents/` — does not exist; INDEX links ~12 articles there
- `docs/articles/csharp/` — does not exist; INDEX links 20 articles there
- `docs/articles/maui/` — does not exist; INDEX links 9 articles there (1 genuinely missing)
- ~94 INDEX entries link to files that do not exist anywhere (no source in knowledge/ either)

---

## Requirements

### FR-1: Create Missing Subdirectories

Create: `docs/articles/al/`, `docs/articles/agents/`, `docs/articles/csharp/`,
`docs/articles/maui/`

Note: `docs/articles/tools/` already exists — do not recreate.

### FR-2: Resolve the KNOWLEDGE_MCP_SERVER.md Conflict (BLOCKER B2)

Two copies exist with non-overlapping content:

- `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` (117 lines) — condensed how-to with
  ToolSearch load line. This is the **canonical** version that agents load via MCP rules.
- `docs/knowledge/knowledge/KNOWLEDGE_MCP_SERVER.md` (176 lines) — contains config.json
  block, startup protocol, server operation scripts section — content NOT in the tools/ copy.

Resolution: merge unique sections from the `knowledge/` version into
`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`, then delete the `knowledge/` copy.

The same risk applies to `AL_LANGUAGE_SERVER_MCP.md` and `AL_LSP_MCP_SERVER.md` — verify
these two before deleting the `knowledge/` copies: if the `tools/` versions are strict
supersets, delete the `knowledge/` originals without merge.

### FR-3: Define Disposition for Unindexed Files (BLOCKER B3)

These 5 files exist in `docs/knowledge/knowledge/` but have NO entry in
`docs/articles/INDEX.md`. They are internal meta-files, not KB articles:

| File | Keep In |
|------|---------|
| `KNOWLEDGE_MCP_COPILOT_CLI_CONFIG.md` | `docs/knowledge/knowledge/` (keep) |
| `STOP_INSTRUCTION_HANDLING.md` | `docs/knowledge/knowledge/` (keep) |
| `LOGGING_QUICK_REFERENCE.md` | `docs/knowledge/knowledge/` (keep) |
| `SESSION_LOG_COMPRESSION_QUICK_REF.md` | `docs/knowledge/knowledge/` (keep) |
| `SESSION_LOG_MANAGEMENT.md` | `docs/knowledge/knowledge/` (keep) |

These 5 files are NOT moved. They remain in `docs/knowledge/knowledge/` as internal
project meta-files. Do not add them to INDEX.

Two AL files ARE in INDEX (pointing to `al/`) but were missing from initial planning:
`AL_ALCOPS_ANALYZER_COMPILATION.md` and `AL_ALCOPS_COMPILATION_RULES.md` — include these
in the Phase 2 al/ batch.

### FR-4: Handle SUPERSEDED Root Copies (WARNING W1)

INDEX has three SUPERSEDED entries pointing to bare filenames at the `docs/articles/` root:

| Filename | INDEX entry target |
|----------|--------------------|
| `PLAYWRIGHT_MCP_SERVER.md` | `PLAYWRIGHT_MCP_SERVER.md` (root) |
| `SEQUENTIAL_THINKING_MCP_SERVER.md` | `SEQUENTIAL_THINKING_MCP_SERVER.md` (root) |
| `MCP_WORKFLOW_OPERATIONAL_GUARDRAILS.md` | `MCP_WORKFLOW_OPERATIONAL_GUARDRAILS.md` (root) |

These files exist in `docs/knowledge/knowledge/` (non-`_1` versions). Move them to
`docs/articles/` root (satisfying the SUPERSEDED links). Delete the `_1` duplicates
(`PLAYWRIGHT_MCP_SERVER_1.md`, `SEQUENTIAL_THINKING_MCP_SERVER_1.md`).

### FR-5: Update Cross-Reference in KNOWLEDGE_MCP_SERVER.md (WARNING W2)

`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` line ~114 contains:
```
**Related**: docs/knowledge/knowledge/KNOWLEDGE_MCP_SERVER.md (quick-reference card)
```
After Phase 1 merge and deletion, this path no longer exists. Remove or update this line.

### FR-6: Audit and Clean INDEX.md (WARNING W4)

After all moves: remove INDEX.md rows where the target file does not exist in
`docs/articles/<target>` and the source never existed in `docs/knowledge/knowledge/`.
Approximately 94 such rows are expected. Each removal must be verified — do not bulk-delete
without confirming the file is absent from both locations.

---

## Implementation Plan

### Phase 0: Create Subdirectories

Create the four missing subdirectories by placing a `.gitkeep` placeholder (or the first
moved file will create them implicitly via `git mv`):

```
docs/articles/al/
docs/articles/agents/
docs/articles/csharp/
docs/articles/maui/
```

Note: `docs/articles/tools/` already exists — skip.

---

### Phase 1: Merge Conflicting MCP Server Files

**Before moving any files, resolve the content conflict.**

#### 1.1 Merge KNOWLEDGE_MCP_SERVER.md

1. Read `docs/knowledge/knowledge/KNOWLEDGE_MCP_SERVER.md` in full.
2. Identify sections present in `knowledge/` but absent from `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`:
   - `config.json` block
   - Startup protocol / server operation scripts section
   - Any other unique content
3. Append unique sections to `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`.
4. Remove the stale Related link on line ~114 (FR-5, WARNING W2).
5. Delete `docs/knowledge/knowledge/KNOWLEDGE_MCP_SERVER.md`.

#### 1.2 Verify AL_LANGUAGE_SERVER_MCP.md

1. Diff `docs/knowledge/knowledge/AL_LANGUAGE_SERVER_MCP.md` against
   `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`.
2. If the `tools/` version is a strict superset: delete `knowledge/` copy.
3. If `knowledge/` has unique content: merge into `tools/` version, then delete.

#### 1.3 Verify AL_LSP_MCP_SERVER.md

Same procedure as 1.2 for `AL_LSP_MCP_SERVER.md`.

---

### Phase 2: Move al/ Batch

Move these files from `docs/knowledge/knowledge/` to `docs/articles/al/`.

Use `git mv` for each file to preserve history.

**File list** (all AL_*.md files that INDEX maps to `al/`):

```
AL_AA0005_DANGLING_ELSE_FALSE_POSITIVE.md
AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md
AL_ALCOPS_ANALYZER_COMPILATION.md        ← was missing from initial plan; add it
AL_ALCOPS_COMPILATION_RULES.md           ← was missing from initial plan; add it
AL_ALGUIDELINES_DESIGN_PATTERNS.md
AL_ALLOW_IN_CUSTOMIZATIONS_PATTERN.md
AL_API_PAGE_BEST_PRACTICES.md
AL_APP_ARTIFACT_DISCOVERY_PATTERN.md
AL_APPLICATIONAREA_CUSTOM_TAG_PATTERN.md
AL_CARDPART_MULTICOLUMN_LAYOUT.md
AL_CLEAN_CODE_CHECKLIST.md
AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md
AL_COLLECTIONS_ADVANCED_GUIDE.md
AL_COMMITBEHAVIOR_INTERFACE_WRAPPER_PATTERN.md
AL_CONFIRM_MANAGEMENT_PATTERN.md
AL_DATA_TYPES_PRIMITIVES_GUIDE.md
AL_DIRECT_CALLS_VS_EVENTSUBSCRIBERS_PATTERN.md
AL_DOCUMENT_TABLE_PK_PATTERN.md
AL_ERROR_COLLECTION_PATTERN.md
AL_ERROR_HANDLING_ERRORINFO_BC27_PATTERN.md
AL_ERROR_MESSAGE_VOICE_GUIDELINES.md
AL_EVENT_SYSTEM_GUIDE.md
AL_EXTENSION_OBJECTS_GUIDE.md
AL_HTTP_CLIENT_INTEGRATION_GUIDE.md
AL_INIT_VS_CLEAR_AUTOINCREMENT_PATTERN.md
AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md
AL_JSON_HANDLING_GUIDE.md
AL_LANGUAGE_FUNDAMENTALS.md
AL_LC0020_APPLICATIONAREA_REDUNDANCY.md
AL_LOCKING_PATTERNS.md
AL_MANAGER_AUTH_PATTERNS.md
AL_MODERN_DATA_TYPES_GUIDE.md
AL_NAVX_APP_EXTRACTION_PATTERN.md
AL_NOTIFICATIONS_DIALOG_GUIDE.md
AL_OBJECT_ID_RANGE_MANAGEMENT.md
AL_OBJECT_TYPES_REFERENCE.md
AL_PACKAGE_CACHE_STRUCTURE.md
AL_PAGE_COLLAPSIBLE_GROUP_TOGGLE_PATTERN.md
AL_PAGE_GROUP_EDITABLE_PATTERN.md
AL_PAGE_OBJECT_STRUCTURE_ORDER.md
AL_PAGE_TYPES_MODAL_DIALOG_GUIDE.md
AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md
AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md
AL_PERFORMANCE_PAGE_PATTERNS.md
AL_PERFORMANCE_READ_SCALEOUT.md
AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md
AL_PERFORMANCE_TABLE_EXTENSION_SQL.md
AL_PERMISSIONS_AND_PERMISSION_SETS.md
AL_PROCEDURES_METHODS_GUIDE.md
AL_QUERY_OBJECT_GUIDE.md
AL_READISOLATION_PATTERN.md
AL_RECORD_FIND_METHOD_PATTERNS.md
AL_REPORTS_DEVELOPMENT_GUIDE.md
AL_ROBUST_CODING_PRINCIPLES.md
AL_SECRETTEXT_SENSITIVE_DATA.md
AL_SOURCE_TABLE_TEMPORARY_COPY_GOTCHA.md
AL_TABLERELATION_VALIDATION_PATTERN.md
AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md
AL_TEMPBLOB_STREAM_ORDER.md
AL_TEMP_RECORD_VAR_PARAMETER_COPY_CHAIN.md
AL_TEST_HANDLER_FUNCTIONS_PATTERN.md
AL_TEST_PATTERNS_FROM_MICROSOFT.md
AL_TEST_VALIDATE_VS_ASSIGN_PATTERN.md
AL_TOOLTIP_PATTERN.md
AL_TRY_FUNCTION_PATTERNS.md
AL_UPGRADE_CODEUNIT_DATA_MIGRATION_PATTERN.md
AL_WITH_STATEMENT_DEPRECATION.md
AL_XML_HANDLING_GUIDE.md
```

Before moving each file: confirm it exists in `docs/knowledge/knowledge/`. Skip silently
if not found (those are the ~94 INDEX entries with no source file — handled in Phase 10).

---

### Phase 3: Move agents/ Batch

Move these files from `docs/knowledge/knowledge/` to `docs/articles/agents/`.

```
AGENT_CHAIN_TRACKING_PATTERN.md
AGENT_CLI_COMMAND_VALIDATION_PATTERN.md
AGENT_DELEGATION_PATTERN.md
AGENT_DELEGATION_PROMPT_PATTERNS.md
AGENT_FOCUS_RULES_PATTERN.md
AGENT_KNOWLEDGE_SEPARATION_PATTERN.md
AGENT_SPECIALIZATION_ARCHITECTURE_PATTERN.md
COPILOT_CLI_AGENT_BEST_PRACTICES.md
COORDINATOR_AGENT_PATTERNS_COMPREHENSIVE.md
COORDINATOR_DELEGATION_HESITATION.md
DELEGATION_SERENA_TOOL_PREFERENCE.md
DELEGATION_VERIFICATION_PATTERNS.md
EXAMPLE_KNOWLEDGE_EXTRACTION_CONVERSATION.md
FLEET_DELEGATION_CWD_AWARENESS.md
MODEL_SELECTION_FOR_DELEGATION.md
MULTI_AGENT_INVOCATION_PATTERNS.md
MULTI_APP_BUILD_CHAIN_DELEGATION.md
PARALLEL_MANUAL_WORK_WITH_BACKGROUND_AGENTS.md
PARALLEL_TASK_DELEGATION_PATTERN.md
SLOW_VS_STUCK_AGENT_DIAGNOSTIC.md
COPILOT_INTEGRATION_GUIDE.md
```

Note: INDEX maps `COPILOT_INTEGRATION_GUIDE.md` to `agents/COPILOT_INTEGRATION_GUIDE.md`.

Apply the same "skip if not found" rule as Phase 2.

---

### Phase 4: Move csharp/ Batch

Move these files from `docs/knowledge/knowledge/` to `docs/articles/csharp/`.

```
CSHARP_ASYNC_AWAIT_GUIDE.md
CSHARP_ASYNC_STREAMS_GUIDE.md
CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md
CSHARP_DELEGATES_EVENTS_LAMBDAS.md
CSHARP_EXCEPTIONS_GUIDE.md
CSHARP_EXPRESSION_TREES_GUIDE.md
CSHARP_EXTENSION_METHODS_GUIDE.md
CSHARP_GENERICS_COLLECTIONS_GUIDE.md
CSHARP_INTEROP_GUIDE.md
CSHARP_IO_SERIALIZATION_GUIDE.md
CSHARP_LANGUAGE_FUNDAMENTALS.md
CSHARP_LINQ_GUIDE.md
CSHARP_MODERN_FEATURES_GUIDE.md
CSHARP_NULLABLE_REFERENCE_TYPES_GUIDE.md
CSHARP_OOP_GUIDE.md
CSHARP_OPERATOR_OVERLOADING_GUIDE.md
CSHARP_SOURCE_GENERATORS_GUIDE.md
CSHARP_SPAN_MEMORY_GUIDE.md
CSHARP_STRING_HANDLING_GUIDE.md
CSHARP_UNSAFE_CODE_GUIDE.md
```

All 20 C# files. Apply the same "skip if not found" rule.

---

### Phase 5: Move maui/ Batch

Move these files from `docs/knowledge/knowledge/` to `docs/articles/maui/`.

```
MAUI_CONTROLS_LAYOUTS_GUIDE.md
MAUI_DATA_STORAGE_GUIDE.md
MAUI_MVVM_COMMUNITY_TOOLKIT_GUIDE.md
MAUI_PERFORMANCE_GUIDE.md
MAUI_PLATFORM_INTEGRATION_GUIDE.md
MAUI_SHELL_NAVIGATION_GUIDE.md
MAUI_STYLES_RESOURCES_GUIDE.md
MAUI_XAMARIN_MIGRATION_GUIDE.md
MAUI_XAML_DATA_BINDING_GUIDE.md
```

**Note**: `MAUI_APP_ARCHITECTURE_GUIDE.md` is listed in INDEX (pointing to
`maui/MAUI_APP_ARCHITECTURE_GUIDE.md`) but does NOT exist in `docs/knowledge/knowledge/`.
It is genuinely missing — skip it. This becomes a dangling INDEX entry resolved in Phase 10.

Apply the same "skip if not found" rule for all 9 listed files.

---

### Phase 6: Move tools/ Batch

Move these files from `docs/knowledge/knowledge/` to `docs/articles/tools/`.

**Exclude** the 3 conflict files already handled in Phase 1:
- `KNOWLEDGE_MCP_SERVER.md` — deleted in Phase 1
- `AL_LANGUAGE_SERVER_MCP.md` — deleted in Phase 1
- `AL_LSP_MCP_SERVER.md` — deleted in Phase 1

Files to move:

```
COPILOT_CHAT_CHEAT_SHEET.md
COPILOT_CLI_COMPACT_CONTEXT_MANAGEMENT.md
COPILOT_CUSTOMIZATION_CHEAT_SHEET.md
DUAL_SERENA_PARALLEL_PROJECTS.md
OLLAMA_LOCAL_API_SETUP.md
PATTERN_CI_TEMPLATE_INITIALIZATION_GUARD.md
PATTERN_NSSM_WINDOWS_SERVICE_FOR_MCP_SERVERS.md
SERENA_FIRST_OBJECT_NAVIGATION_PATTERN.md
SERENA_INTER_PROJECT_MEMORY_SYNC_PATTERN.md
SERENA_MEMORY_SESSION_PATTERN.md
SERENA_MCP_COPILOT_CLI_SETUP.md
SERENA_SERVER_DEPLOYMENT_GUIDE.md
SERENA_SETUP.md
SEQUENTIAL_THINKING_WITH_KNOWLEDGE_MCP.md
SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md
VSCODE_IDE_CONNECTION_COPILOT_CLI.md
COPILOT_HOOKS_PATTERN.md
```

Also check: `CODE_INDEX_MCP_SERVER.md` — INDEX maps it to `tools/CODE_INDEX_MCP_SERVER.md`
but INDEX also has a root-level entry `CODE_INDEX_MCP_SERVER.md` (bare path). The bare-path
entry (line 227 of INDEX) is a duplicate/superseded entry. Move the file to `tools/` to
match the authoritative entry. The bare-path INDEX row is removed in Phase 10.

Apply the same "skip if not found" rule.

---

### Phase 7: Move Root Batch

Move these files from `docs/knowledge/knowledge/` to `docs/articles/` root. These are
files INDEX maps with a bare filename (no subdirectory).

**Sub-batch 7a — SUPERSEDED files (WARNING W1)**: These three must come from
`docs/knowledge/knowledge/` (non-`_1` versions) and land at `docs/articles/` root to
satisfy the SUPERSEDED INDEX entries:

```
PLAYWRIGHT_MCP_SERVER.md           → docs/articles/PLAYWRIGHT_MCP_SERVER.md
SEQUENTIAL_THINKING_MCP_SERVER.md  → docs/articles/SEQUENTIAL_THINKING_MCP_SERVER.md
MCP_WORKFLOW_OPERATIONAL_GUARDRAILS.md → docs/articles/MCP_WORKFLOW_OPERATIONAL_GUARDRAILS.md
```

**Sub-batch 7b — all remaining root-mapped files**:

```
AGNOSTIC_INSTRUCTIONS_WORKFLOW_PATTERN.md
AI_AGENT_SINGLE_PROJECT_SCOPE_RULE.md
AI_SHORTCUT_PREVENTION_TODO_ELIMINATION.md
ASYNCIO_BACKGROUND_WORKER_ATOMIC_PATTERN.md
BGE_M3_MULTI_RETRIEVAL_PATTERN.md
BGE_V15_ASYMMETRIC_RETRIEVAL_PATTERN.md
BUILD_COMPLETION_TIMESTAMP_CHECK_PATTERN.md
BUILD_VENV_HANG_WINDOWS_PATTERN.md
CHECKPOINT_PUSH_PATTERN.md
CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md
COMPACTION_STOP_SIGNAL_LOSS.md
CONTENT_MAP.md
DICT_GET_SILENT_CLEAR_ON_UPSERT.md
DOWNSTREAM_SYNC_INCLUDE_INACTIVE_RECORDS.md
ERROR_COLLECTION_WRAPPER_PATTERN.md
ERP_APPLICATION_SYNC_ARCHITECTURE_PATTERN.md
EXAMPLE_KNOWLEDGE_EXTRACTION_CONVERSATION.md
FASTMCP_ASYNC_TO_THREAD_PATTERN.md
FASTMCP_BACKGROUND_INDEX_STARTUP_PATTERN.md
FASTMCP_BINARY_STATIC_FILE_SERVING.md
FASTMCP_DASHBOARD_SESSION_AUTH_PATTERN.md
FASTMCP_NDJSON_STREAMING_PATTERN.md
FASTMCP_REMOTE_ACCESS_WINDOWS_PATTERN.md
FASTMCP_TOOL_CONCURRENCY_PATTERN.md
FEATURE_BRANCH_MERGE_COMPLETION_PATTERN.md
FILE_REPLACEMENT_PATTERN_TEACHABLE_MOMENT.md
GIT_BRANCH_FIRST_WORKFLOW_FOR_AI_AGENTS.md
GIT_ROOT_DISCOVERY_PATTERN.md
GIT_ROOT_IS_PROJECT_BOUNDARY.md
INSTRUCTIONS_COMPRESSION_WORKFLOW.md
KNOWLEDGE_AUDIT_CYCLICAL_REVIEW.md
KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md
LANGUAGE_SPECIFIC_PLACEHOLDERS.md
LLM_SMART_REFORMAT_PIPELINE_PATTERN.md
MANDATORY_READ_BEFORE_STARTING.md
MARKDOWN_FUNDAMENTALS_GUIDE.md
MCP_SERVERS_REGISTRY.md
MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md
MODEL_SELECTION_ANALYSIS_IMPLEMENTATION_PATTERN.md
NEGATIVE_FINANCIAL_VALUE_GUARD_PATTERN.md
NEVER_ASSUME_CLI_FLAGS_EXIST.md
NO_HALLUCINATION_VERIFY_BEFORE_STATING.md
NO_SHORTCUTS_THOROUGHNESS_MANTRA.md
OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md
PLACEHOLDER_REFERENCE.md
PLAN_AS_SPEC_PERSISTENCE_PATTERN.md
PLAN_PERSISTENCE_PATTERN.md
PR_MERGE_REQUIRES_USER_CONFIRMATION.md
PRE_PLAN_REVIEWER_PATTERN.md
PRESERVE_EXISTING_STATE_BACK_CALC_PATTERN.md
PYTHON_ASYNC_CONCURRENCY_GUIDE.md
PYTHON_CONTEXT_MANAGERS_GUIDE.md
PYTHON_DATA_STRUCTURES_GUIDE.md
PYTHON_DECORATORS_METAPROGRAMMING.md
PYTHON_ENVIRONMENTS_AND_PACKAGING.md
PYTHON_EXCEPTIONS_GUIDE.md
PYTHON_FREE_THREADING_GUIDE.md
PYTHON_FUNCTIONAL_PROGRAMMING.md
PYTHON_GOTCHAS_AND_PITFALLS.md
PYTHON_IO_FORMATTING_SERIALIZATION.md
PYTHON_ITERATORS_AND_GENERATORS.md
PYTHON_LANGUAGE_FUNDAMENTALS.md
PYTHON_MODEL_TTL_UNLOAD_PATTERN.md
PYTHON_MODERN_TYPING_GUIDE.md
PYTHON_MODULES_IMPORTS_GUIDE.md
PYTHON_NEW_STDLIB_MODULES.md
PYTHON_NEW_SYNTAX_GUIDE.md
PYTHON_OOP_GUIDE.md
PYTHON_PATHLIB_MODERN_API.md
PYTHON_PERFORMANCE_PROFILING.md
PYTHON_PYQT6_PYSIDE6_GUIDE.md
PYTHON_PYTEST_GUIDE.md
PYTHON_STDLIB_REFERENCE.md
PYTHON_TSTRINGS_GUIDE.md
PYTHON_TYPE_ANNOTATIONS_GUIDE.md
PYTHON_WATCHDOG_COALESCING_REBUILD_PATTERN.md
QTIMER_SINGLESHOT_REENTRANCY_FIX.md
QUALITY_LOOP_FIX_TEST_REVIEWER_PATTERN.md
REMEDIATION_FORM_UX_PATTERN.md
SAFE_SHUTDOWN_CHECKLIST_PATTERN.md
SAVE_PATTERN_STANDARD.md
SERENA_MULTI_INSTANCE_MAP.md
SESSION_LOG_COMPRESSION_WORKFLOW.md
SESSION_SUMMARY_DRIFT_GUARDRAIL.md
SET_NOT_READY_BEFORE_DESTRUCTIVE_OPERATION.md
SPINE_CONCEPT_PROPAGATION_PATTERN.md
SQLALCHEMY_NOT_NULL_BYPASS_KWARGS_PATTERN.md
SQLITE_VEC_EMBEDDING_PATTERNS.md
STOP_AND_WAIT_USER_COMMAND_PATTERN.md
TEACHABLE_MOMENT_COMPRESSION_PATTERN.md
TEST_CREATION_WITHOUT_UNDERSTANDING_PATTERN.md
TEST_DATA_SETUP_VERIFICATION_PATTERN.md
THIN_INTERFACE_PRINCIPLE.md
THOROUGHNESS_DECISION_FRAMEWORK.md
TOKEN_VALIDATION_REQUIRES_AUTHENTICATED_ENDPOINT.md
TRUST_PLATFORM_STANDARDS.md
UNGUARDED_MAIN_WINDOW_ANTIPATTERN.md
VALIDATION_BEFORE_TRANSACTION_PATTERN.md
VANILLA_JS_MARKDOWN_RENDERER_PATTERN.md
VERIFICATION_CHECKLIST.md
WHEN_TO_STOP_AND_REGROUP_PATTERN.md
```

Also the large set of teachable-moment files that INDEX maps under `teachable-moments/`:

```
TM_01_AGENT_FALSE_SUCCESS_CONCISE.md              → teachable-moments/
TM_18_DELEGATION_HESITATION_CONCISE.md            → teachable-moments/
TM_19_CHECK_INSTRUCTIONS_FIRST_CONCISE.md         → teachable-moments/
TM_25_READ_EXECUTE_NOT_OBSERVE_CONCISE.md         → teachable-moments/
TM_26_WATCHDOG_DEBOUNCE_TOO_SHORT_FREEZE.md       → teachable-moments/
TM_27_POWERSHELL_STOP_KILLS_EXTERNAL_PROCESS_CHECK.md → teachable-moments/
TM_28_DOUBLE_PROMPT_UNINSTALL_ANTI_PATTERN.md     → teachable-moments/
TM_29_GITHUB_ACTIONS_IF_EXPRESSION_MYTHS.md       → teachable-moments/
TM_30_PLACEHOLDER_IN_WORKFLOW_NOT_REPLACED_BY_INIT.md → teachable-moments/
TM_31_XAML_MARKUP_EXTENSION_ATTRIBUTE_ONLY.md     → teachable-moments/
TM_32_MERGE_WITHOUT_PERMISSION.md                 → teachable-moments/
TM_33_POWERSHELL_PID_AUTOMATIC_VARIABLE.md        → teachable-moments/
TM_34_JSON_STRINGIFY_IN_ONCLICK_ATTRIBUTE.md      → teachable-moments/
TM_35_SERVER_RESTART_OLD_PROCESS_TRAP.md          → teachable-moments/
```

TMs 36–70 with `teachable-moments/` prefix in INDEX already exist or will have been
created in `docs/articles/teachable-moments/`. Do not re-move those.

Apply the same "skip if not found" rule for all files in Phase 7.

---

### Phase 8: Delete Stale and Duplicate Files

Delete these files from `docs/knowledge/knowledge/` — they are either duplicates of
moved files or orphaned non-article files:

| File | Reason |
|------|--------|
| `CODE_INDEX_MCP_SERVER_1.md` | Duplicate of `CODE_INDEX_MCP_SERVER.md` (moved to tools/ in Phase 6) |
| `PLAYWRIGHT_MCP_SERVER_1.md` | Duplicate of `PLAYWRIGHT_MCP_SERVER.md` (moved to articles/ root in Phase 7a) |
| `SEQUENTIAL_THINKING_MCP_SERVER_1.md` | Duplicate of `SEQUENTIAL_THINKING_MCP_SERVER.md` (moved in Phase 7a) |
| `Quality spec.md` | Stale spec draft (has spaces in name; not an article) |
| `Implement Centralized Local AI.md` | Stale draft (has spaces in name; not an article) |
| `_SPEC_TEMPLATE.md` | Spec template placed in wrong directory; canonical copy is `docs/specs/pending/_SPEC_TEMPLATE.md` |
| `KNOWLEDGE_MCP_SERVER_MANUAL.md` | Superseded by `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`; verify content before deletion |

For `KNOWLEDGE_MCP_SERVER_MANUAL.md`: confirm its content is covered by the merged
`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` before deleting.

---

### Phase 9: Update Cross-Reference in KNOWLEDGE_MCP_SERVER.md

**File**: `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`

Find the line (~114) containing:
```
**Related**: docs/knowledge/knowledge/KNOWLEDGE_MCP_SERVER.md (quick-reference card)
```

Remove this line entirely. After Phase 1, the `knowledge/` copy no longer exists and the
`tools/` version is now the single authoritative reference. No replacement link is needed.

---

### Phase 10: Audit and Clean docs/articles/INDEX.md

After all moves are complete, perform a final audit pass on `docs/articles/INDEX.md`.

**Procedure** for each INDEX row:
1. Parse the link target (e.g., `al/AL_CLEAN_CODE_CHECKLIST.md`)
2. Check if the file exists at `docs/articles/<target>`
3. If the file exists: row is valid — leave it
4. If the file does NOT exist: row is a dangling reference — remove the row

**Expected outcome**: approximately 94 rows removed. The known missing files include
`MAUI_APP_ARCHITECTURE_GUIDE.md` and all files that were referenced in INDEX but never
existed in `docs/knowledge/knowledge/`.

**Do not** remove SUPERSEDED rows unless their target file is also missing.

After removals, update the Statistics table at the top of INDEX.md to reflect the new
article count.

---

## Files to KEEP in docs/knowledge/knowledge/ (Do Not Move)

These files remain in `docs/knowledge/knowledge/` permanently. They are internal
project meta-files, not KB articles, and have no INDEX entry:

| File | Purpose |
|------|---------|
| `KNOWLEDGE_MCP_COPILOT_CLI_CONFIG.md` | MCP server config reference for Copilot CLI setup |
| `STOP_INSTRUCTION_HANDLING.md` | Internal agent instruction handling reference |
| `LOGGING_QUICK_REFERENCE.md` | Internal quick-reference (not indexed) |
| `SESSION_LOG_COMPRESSION_QUICK_REF.md` | Internal session log reference |
| `SESSION_LOG_MANAGEMENT.md` | Internal session log management reference |
| `CONTENT_MAP.md` | Knowledge directory content map (internal to knowledge/ dir) |
| `USER_MANUAL_PLAN_B_INITIALIZATION.md` | Internal init reference (verify INDEX status) |
| `USER_MANUAL_TEMPLATE.md` | Template file, not an article |
| `PLACEHOLDER_REFERENCE.md` | Template placeholder reference |
| `LANGUAGE_SPECIFIC_PLACEHOLDERS.md` | Template placeholder reference |
| `MANDATORY_READ_BEFORE_STARTING.md` | Internal session startup checklist |
| `VERIFICATION_CHECKLIST.md` | Internal checklist |
| `TEST_SCENARIO_*.md` (all ~12 files) | Internal test scenarios for template testing |

If any of these turn out to have INDEX entries, they should be moved instead of kept.
Verify against INDEX before keeping.

---

## Testing and Verification

### After Phase 0
- [ ] `docs/articles/al/`, `docs/articles/agents/`, `docs/articles/csharp/`, `docs/articles/maui/` exist

### After Phase 1
- [ ] `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` contains the config.json block and startup protocol section
- [ ] The stale Related link on line ~114 has been removed
- [ ] `docs/knowledge/knowledge/KNOWLEDGE_MCP_SERVER.md` no longer exists
- [ ] `docs/knowledge/knowledge/AL_LANGUAGE_SERVER_MCP.md` no longer exists
- [ ] `docs/knowledge/knowledge/AL_LSP_MCP_SERVER.md` no longer exists

### After Each Move Phase (2–7)
- [ ] Pick 5 random files from each batch and verify they now exist at the new path
- [ ] Verify the old paths (`docs/knowledge/knowledge/<filename>`) no longer exist for moved files
- [ ] `git status` shows renames (not add+delete), confirming `git mv` was used

### After Phase 8
- [ ] `docs/knowledge/knowledge/CODE_INDEX_MCP_SERVER_1.md` deleted
- [ ] `docs/knowledge/knowledge/PLAYWRIGHT_MCP_SERVER_1.md` deleted
- [ ] `docs/knowledge/knowledge/SEQUENTIAL_THINKING_MCP_SERVER_1.md` deleted
- [ ] `docs/knowledge/knowledge/Quality spec.md` deleted
- [ ] `docs/knowledge/knowledge/Implement Centralized Local AI.md` deleted
- [ ] `docs/knowledge/knowledge/_SPEC_TEMPLATE.md` deleted

### After Phase 9
- [ ] `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` no longer contains `docs/knowledge/knowledge/` in any link

### After Phase 10
- [ ] All links in INDEX.md resolve to files that exist on disk
- [ ] Statistics table in INDEX.md reflects the updated count
- [ ] Spot-check 10 INDEX links: open each file and confirm it loads

### MCP Server Verification
- [ ] Start Knowledge MCP server (`knowledge-mcp-server/start.ps1`)
- [ ] Run `search_knowledge("AL clean code")` — confirm it returns AL article results from `docs/articles/al/`
- [ ] Run `search_knowledge("MAUI shell navigation")` — confirm MAUI articles are indexed
- [ ] Run `search_knowledge("CSHARP LINQ")` — confirm C# articles are indexed
- [ ] Confirm the watchdog picked up new files (check server logs for re-index event)

---

## Files Modified / Created Summary

| Category | Action | Count (approx.) |
|----------|--------|-----------------|
| `docs/articles/al/` | New directory + ~67 files moved in | 67 |
| `docs/articles/agents/` | New directory + ~21 files moved in | 21 |
| `docs/articles/csharp/` | New directory + 20 files moved in | 20 |
| `docs/articles/maui/` | New directory + 9 files moved in (1 missing) | 8 |
| `docs/articles/tools/` | 1 file updated (merge), ~17 files moved in | 18 |
| `docs/articles/` root | ~100+ files moved in (root batch + SUPERSEDED) | ~100 |
| `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` | Merge + cross-ref fix | 1 |
| `docs/articles/INDEX.md` | ~94 rows removed + stats updated | 1 |
| `docs/knowledge/knowledge/` | ~7 files deleted (stale/dup) + 5 files kept | net -155 |
| `docs/specs/pending/INDEX.md` | New entry added | 1 |

---

## Acceptance Criteria

### AC-1: All INDEX Links Resolve

After the refactor, every link in `docs/articles/INDEX.md` that has a corresponding
source file resolves to a real file on disk. No 404s on links that were previously
populated in `docs/knowledge/knowledge/`.

### AC-2: No Content Lost

Every file that existed in `docs/knowledge/knowledge/` and had an INDEX entry is now
reachable at its declared INDEX path. Files without INDEX entries either remain in
`docs/knowledge/knowledge/` (keep list) or are deleted with confirmed content coverage.

### AC-3: KNOWLEDGE_MCP_SERVER.md Completeness

`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` contains all unique content from both
the original `tools/` version and the now-deleted `docs/knowledge/knowledge/` version.

### AC-4: MCP Server Indexes New Paths

The Knowledge MCP server successfully returns results from the new `docs/articles/`
subdirectory paths (`al/`, `csharp/`, `maui/`, `agents/`) after restart.

### AC-5: No Stale Paths Remain

No file in `docs/articles/` contains a reference to `docs/knowledge/knowledge/` for
any file that has been moved or deleted.

---

## Dependencies

- `docs/knowledge/knowledge/` must be readable (it is — no lock or server dependency)
- Knowledge MCP server should be stopped before Phase 10 audit to avoid re-indexing
  partial state; restart after Phase 10 for clean re-index

---

## Estimated Effort

| Phase | Task | Estimated Hours |
|-------|------|-----------------|
| 0 | Create 4 subdirs | 0.1h |
| 1 | Merge 3 MCP server files | 0.5h |
| 2 | Move al/ batch (~67 files) | 0.5h |
| 3 | Move agents/ batch (~21 files) | 0.25h |
| 4 | Move csharp/ batch (20 files) | 0.25h |
| 5 | Move maui/ batch (8 files) | 0.1h |
| 6 | Move tools/ batch (~17 files) | 0.25h |
| 7 | Move root batch (~100 files) | 0.75h |
| 8 | Delete 7 stale files | 0.1h |
| 9 | Update cross-reference | 0.1h |
| 10 | Audit + clean INDEX.md (~94 rows) | 0.5h |
| — | Verification and MCP test | 0.5h |
| **Total** | | **~3.9 hours** |

---

## Questions and Decisions

### Q1: Why not just fix INDEX links to point to docs/knowledge/knowledge/?

The MCP server `config.json` has `"articles_dir": "docs/articles"` — the server only
indexes `docs/articles/`. Fixing INDEX links to point at `knowledge/` would fix the
Markdown navigation but not the MCP search. Moving the files is the correct fix.

### Q2: Why keep the 5 unindexed files in knowledge/?

They are internal meta-files (CLI config, session management references, stop
instruction handling). Moving them to `docs/articles/` would cause the MCP server to
index them as KB articles, polluting search results with internal operational references.

### Q3: What about files currently in docs/articles/ root that also exist in knowledge/?

Those files were already moved or are authoritative at their current location. For any
case where a file exists in both locations, treat `docs/articles/` as authoritative and
delete the `docs/knowledge/knowledge/` copy without merge (unless a content diff shows
the `knowledge/` copy is newer — resolve case by case in Phase 1).

---

## End of Specification

**Next Steps**:
1. Review and approve this specification
2. Begin Phase 1 (merge) — highest risk, do this first
3. Execute Phases 2–7 using `git mv` for each file
4. Execute Phase 8–10
5. Restart Knowledge MCP server and run verification queries
6. Commit with message: `refactor: move KB articles from knowledge/ to articles/ subdirs`
7. Archive this spec after completion
