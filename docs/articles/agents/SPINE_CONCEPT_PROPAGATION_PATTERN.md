# Spine Concept Propagation Pattern

**Category**: Pattern (Agnostic)\
**Doc Type**: Pattern
**Date Added**: 2026-06-07\
**Status**: Active\
**Tags**: Architecture, Design Pattern, Multi-System Impact, Data Modeling, Taxonomy, Refactoring, Specification, Knowledge Management

______________________________________________________________________

## When to Use

Apply before changing any field whose values drive behavior across more than one subsystem. See `## Problem & When to Apply` for the full trigger checklist.

______________________________________________________________________

## Overview

When a single data field acts as a classification axis across multiple subsystems, **any change to its taxonomy must be audited across ALL consumers before implementation.**

This pattern prevents silent failures where a feature appears to work but produces wrong results because a subsystem was missed during planning.

______________________________________________________________________

## Problem & When to Apply

**When you see:**

- A field whose values drive behavior in switch/elif statements across multiple files
- A field mapped to external resources (file paths, database categories, API enums)
- A field used in both queries AND generation (search filtering AND Ollama prompts)
- A field that seeds initial data and requires migrations
- A field with hardcoded lists in UI fallback constants

**Do this:** Before changing its taxonomy, enumerate all consumers and assess impact for each.

**Why it matters:** Without enumeration, you miss subsystems that produce silent failures:

- Search filters return zero results (wrong doc_type in WHERE clause)
- New data organizes to wrong folders (mapping not updated)
- Classification produces wrong values (Ollama prompt lists stale values)
- Quality checks pass when they should fail (validation rules outdated)
- UI dropdowns show wrong options (fallback constants not refreshed)

These failures don't crash — they produce wrong behavior silently.

______________________________________________________________________

## The Pattern (Step-by-Step)

### Step 1: Identify the Spine Field

A field is a "spine" if it appears in multiple of these categories:

| Category               | Examples                                                      |
| ---------------------- | ------------------------------------------------------------- |
| **Query filters**      | WHERE clauses, search filters, range checks                   |
| **Route logic**        | if/elif/switch/case chains that route to different code paths |
| **Mappings**           | `{value: target}` dicts (e.g., `DOC_TYPE_TO_FOLDER`)          |
| **Seed/generation**    | Hardcoded lists in `__init__`, seed functions, migrations     |
| **LLM/external calls** | Values passed to Ollama prompts, API calls, classification    |
| **Validation rules**   | Quality checks, template validation, pattern matching         |
| **UI presentation**    | Dropdown lists, filter toggles, fallback constants            |

If a field appears in **3+ categories**, it's a spine. If it appears in 5+, plan carefully.

### Step 2: Enumerate ALL Consumers

Create a table like this:

| Subsystem       | File/Function                    | Type         | Impact if Not Updated                       |
| --------------- | -------------------------------- | ------------ | ------------------------------------------- |
| FTS Search      | `server.py:_fts_search()`        | Query        | Returns zero results; filter is ineffective |
| Semantic Search | `server.py:_semantic_search()`   | Query        | RRF fusion includes unwanted docs           |
| Quality Check   | `formatter.py:_check_type()`     | Validation   | Invalid docs pass quality gate              |
| Folder Org      | `folders.py:PATH_MAPPING`        | Mapping      | Docs organize to wrong folder               |
| Ollama Classify | `server.py:/classify`            | Generation   | New docs get misclassified                  |
| Seed Data       | `server.py:_seed_initial()`      | Seed         | Old constant propagates to DB               |
| Migration       | `server.py:_migrate_v1()`        | Migration    | Existing data left in inconsistent state    |
| UI Dropdown     | `dashboard.html:filterOptions()` | Presentation | User sees stale/wrong options               |

### Step 3: For Each Consumer, Assess the Risk

Ask three questions for each row:

1. **Does this subsystem consume (read) the field?**

   - If yes: Does its logic depend on knowing all possible values?
   - Risk: Missing a new value → wrong behavior

1. **Does this subsystem produce (write/classify) the field?**

   - If yes: Does it generate values based on a hardcoded list?
   - Risk: Stale list → new values never generated

1. **Does this subsystem validate against the field?**

   - If yes: Do validation rules enumerate all valid values?
   - Risk: Missing rule → invalid data passes through

### Step 4: Document Required Changes

For each consumer, document:

- Current implementation (code snippet or logic description)
- Required change (specific line/function to modify)
- Fallback/default behavior if missed
- Test case to verify the change works

### Step 5: Plan Migrations

If the field is in the database:

- How do existing rows behave with the new taxonomy?
- Are backfills required?
- Can the old and new values coexist, or is a migration mandatory?
- Seed function: Does it need to update existing rows or just new ones?

### Step 6: Write the Spec

The spec must include a section: **"Spine Field Impact Audit"** documenting:

- All affected subsystems
- Changes required in each
- Rationale: why each change is necessary
- Migration plan: how to handle existing data
- Test plan: how to verify all subsystems work together

______________________________________________________________________

## Signs a Field Is a Spine Concept

Before you miss a consumer, watch for these signs:

1. **The field appears in WHERE clauses** → search/filter subsystem depends on it
1. **The field appears in mapping dicts** → folder/routing subsystem depends on it
1. **The field appears in prompt strings** → LLM subsystem depends on it
1. **The field appears in switch/elif chains** → behavior routing depends on it
1. **The field appears in seed/migration code** → data initialization depends on it
1. **The field appears in validation rules** → quality subsystem depends on it
1. **The field appears in UI constants/dropdowns** → UI subsystem depends on it
1. **The field has a comment like "MUST match X"** → tight coupling to another system

If 3+ of these apply, treat it as a spine. **Never change its taxonomy without enumeration.**

______________________________________________________________________

## Example: Knowledge MCP `doc_type` Field

This real example illustrates why spine enumeration matters.

### The Change Request

"Add a new `doc_type` value: `'python'` to support Python-specific documentation."

### Naive Approach (Incomplete)

- Add `'python'` to database enum/constraint
- Update the schema
- Commit

### Result: Silent Failures

- User creates a Python article, flags it as `doc_type='python'`
- Search for Python articles returns zero results (filter still says WHERE `doc_type IN ('knowledge', 'guide', 'pattern')`)
- Articles organize to wrong folder (mapping dict has no entry for 'python')
- Ollama's classify endpoint never generates 'python' (prompt lists old values)

### Spine Enumeration Approach (Complete)

**Step 1: Identify it's a spine** — `doc_type` appears in: WHERE clauses (FTS, semantic), mappings (folders), validation (quality grader), seed (database), Ollama prompts (classify), UI (fallback list). → 7 subsystems. Clear spine.

**Step 2: Enumerate consumers:**

| Subsystem       | File                                  | Type         | Change Required                 |
| --------------- | ------------------------------------- | ------------ | ------------------------------- |
| FTS Search      | `server.py:_fts_search()`             | Query        | Add 'python' to WHERE filter    |
| Semantic Search | `server.py:_semantic_search()`        | Query        | Add 'python' to chunk filter    |
| Quality Grader  | `format_checker.py:_check_template()` | Validation   | Add 'python-' prefix rule       |
| Folder Org      | `folders.py:DOCTYPE_TO_FOLDER`        | Mapping      | Add `'python': 'kb_python/'`    |
| Folder Valid    | `folders.py:VALID_FOLDERS`            | Enum         | Add 'kb_python/'                |
| Ollama Classify | `server.py:/organize/classify`        | Generation   | Add 'python' to prompt list     |
| Database Seed   | `server.py:_seed_initial()`           | Seed         | Ensure no hardcoded old values  |
| Migration       | `server.py:_migrate_v1()`             | Migration    | Verify existing rows unaffected |
| UI Fallback     | `ui.html:DOCTYPE_FALLBACK`            | Presentation | Add 'python' to list            |

### Risk Assessment and Documentation (Steps 3–6)

**Step 3: Assess risk for each:**

- FTS Search: **CRITICAL** — missing this breaks search; users notice immediately
- Semantic Search: **CRITICAL** — embedding filter silent failure; users get wrong results
- Quality Grader: **HIGH** — validation rules incomplete; bad docs pass through
- Folder Org: **HIGH** — silent organize to wrong folder
- Ollama Classify: **HIGH** — new docs never get classified
- UI Fallback: **MEDIUM** — UI shows stale options; users confused
- Database Seed: **LOW** → **HIGH** (if old code propagates)
- Migration: **LOW** → **CRITICAL** (if existing data gets corrupted)

**Step 4: Document changes:**

- FTS: Add `'python'` to the filter condition
- Semantic: Add to chunk table WHERE clause
- Quality: Add `elif doc_type.startswith('python-'): check_python_template(doc)`
- Folders: Add `'python': 'kb_python/'` to `DOCTYPE_TO_FOLDER`
- Ollama: Update prompt: `"Valid doc types are: knowledge, guide, pattern, python"`
- UI: Add `'python'` to `DOCTYPE_FALLBACK` list
- Seed: Verify no hardcoded old-value constants
- Migration: Declare: "Existing articles retain their `doc_type`; no backfill needed"

**Step 5: Plan migrations:**

- Existing rows keep their old `doc_type` values
- New rows can be `'python'`
- No backfill needed; old and new coexist
- Future deprecation: if we remove an old value, that requires a separate migration

**Step 6: Write spec with audit section:**

```yaml
## Spine Field Impact: doc_type

Adding value: 'python'

Affected subsystems:
- [9 rows of the enumeration table]

Changes required:
- [9 specific code locations and changes]

Risk if missed:
- FTS: Search returns empty (critical)
- Semantic: Wrong results included (critical)
- [...]

Migration: Backward compatible; no backfill required.
```

### Result: Complete Change

All 9 subsystems updated. Feature works end-to-end. No silent failures.

______________________________________________________________________

## Related Patterns & Articles

- `[[TM_1_RESEARCH_SPINE_BEFORE_SPEC]]` — the lesson form of this pattern
- `KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md` — system architecture where this pattern applies
- `.claude/rules/plan_quality_gate.md` — plan quality gate should include spine enumeration check
- `.claude/rules/specification.md` — spec structure and completeness criteria

______________________________________________________________________

## How to Apply in Code Review

When reviewing a spec that modifies a field appearing in multiple subsystems:

**Checklist:**

- [ ] Does the spec explicitly state "this is a spine field"?
- [ ] Are ALL consumers of the field enumerated in a table?
- [ ] For each consumer, is the required change described?
- [ ] Are migration implications discussed?
- [ ] Is there a test plan covering all subsystems?

If any checkbox is unchecked: **This is a C-grade plan. Block it.**

______________________________________________________________________

## Anti-Pattern: "Just Add the Column"

**What it looks like:**
"Let me just add the field to the database schema and the query. The rest will sort itself out."

**Why it fails:**

- Seed function still uses old values → DB gets inconsistent data
- Ollama still classifies with old list → new values never generated
- UI still shows old options → user confusion
- Quality checks still validate against old rules → bad data passes
- Folder logic ignores new values → org logic fails silently

**The cost:**

- Hours of debugging "why does it work for new data but not search?"
- Data quality issues that propagate to production
- Test suite passes (new code path was tested) but production fails (old code path wasn't updated)

**The fix:**
Enumerate all consumers before writing a single line of code.

______________________________________________________________________

## Version History

| Date       | Version | Changes                                                                         | Author           |
| ---------- | ------- | ------------------------------------------------------------------------------- | ---------------- |
| 2026-06-07 | 1.0     | Initial creation — agnostic form of TM #1, with full example from Knowledge MCP | Claude Haiku 4.5 |
