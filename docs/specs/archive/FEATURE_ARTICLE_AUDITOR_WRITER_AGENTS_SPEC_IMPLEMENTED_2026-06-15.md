# FEATURE: Article Auditor + Writer Agents

**Status**: Planned  
**Branch**: `feature/article-auditor-writer-agents`  
**Estimated effort**: ~2.5h  
**Created**: 2026-06-15

---

## Overview

Two new Claude Code / GitHub Copilot agents for KB article management:

1. **`article-auditor`** — read-only content-level reviewer; flags thin sections,
   structural gaps, doc_type compliance failures, and potential duplicates.
2. **`article-writer`** — creates a new KB article from a topic + doc_type input,
   routing to the correct subdirectory and enforcing template structure.

Also includes a one-line fix to `format_checker.py` to eliminate the
`empty_section` false positive that fires when a parent heading is followed
immediately by a deeper sub-heading (the parent is not empty — it has children).

Both agents are registered in three places:
`CLAUDE.md`, `.github/copilot-instructions.md`, `.github/agents/README.md`.

---

## Canonical doc_type Taxonomy

Source of truth: `knowledge-mcp-server/format_checker.py` `_LABEL_TO_DOCTYPE`.

| Display label | Internal key | Notes |
|---|---|---|
| `Knowledge` | `knowledge` | General KB article |
| `Instruction` | `instruction` | Step-by-step how-to |
| `Guide` | `guide` | Detailed guide |
| `Pattern` | `pattern` | Reusable pattern — needs `## When to Use` |
| `Teachable Moment` | `teachable_moment` | Lesson learned |
| `AL Language` | `al` | AL/BC language reference |
| `C# / .NET` | `csharp` | C# / .NET reference |
| `MAUI` | `maui` | .NET MAUI reference |
| `Python` | `python` | Python reference |
| `Dev Tools & MCP` | `dev_tool` | Tool/MCP documentation |

---

## Agent 1: `article-auditor`

### Files to create

| File | Role |
|---|---|
| `.github/agents/article-auditor-agent.md` | Full canonical definition |
| `.claude/agents/article-auditor.md` | Claude Code thin wrapper |

### Claude Code wrapper (`.claude/agents/article-auditor.md`)

```markdown
---
name: article-auditor
description: >
  Content-level auditor for KB articles. Flags thin sections, doc_type
  compliance failures, missing template sections, and duplicate coverage.
  Use for a single article or a directory. Read-only.
model: sonnet
permissionMode: plan
maxTurns: 50
effort: high
color: orange
memory: project
tools: [Read, Glob, Grep]
---

Read-only content auditor. Focus on content quality, not structure
(format_checker handles structural checks). Check doc_type template
compliance. Surface duplicates via search_knowledge.

@../../.github/agents/article-auditor-agent.md
```

### Full definition (`.github/agents/article-auditor-agent.md`)

#### Identity and scope

The article-auditor agent performs **content-level** quality review of KB
articles. It does **not** re-implement checks already handled by
`format_checker.py` (structural/metadata/template mechanical checks). Its
focus is:

- Content quality: thin sections, contradictory examples, missing context
- Doc_type compliance: mandatory sections per doc_type
- Duplicate coverage: overlap with existing articles via `search_knowledge`

#### Inputs

- **Single file**: `article-auditor docs/articles/SOME_ARTICLE.md`
- **Directory**: `article-auditor docs/articles/al/` — recurses all subdirs
- **Topic string**: `article-auditor "AL posting routines"` — locate file via Glob first

#### Workflow

1. **Locate the article(s)**
   - If given a file path: read directly
   - If given a directory: Glob `**/*.md`, exclude `INDEX.md` and `_KNOWLEDGE_TEMPLATE.md`
   - If given a topic string: `Glob("docs/articles/**/*.md")` + scan titles for match

2. **Duplicate check** (single-article mode only)
   - Call `search_knowledge(topic_derived_from_title)`
   - Exclude results whose filepath matches the article being audited (self-match)
   - If top result has a closely related title (judgment call: "would a reader
     looking for this topic reach the existing article instead?"): report as
     🟡 `DUPLICATE_RISK`

3. **Doc_type compliance** (must match what `format_checker.py` enforces)

   | doc_type | Required sections | Severity | Source check |
   |---|---|---|---|
   | `Pattern` | H2 containing "pattern", "implementation", or "solution" | WARNING | `_check_pattern` → `pattern_no_implementation` |
   | `Pattern` | H2 containing "when to use" | INFO | `_check_pattern` → `pattern_no_when_to_use` |
   | `Teachable Moment` | H2 containing "problem", "what happened", or "issue" | WARNING | `_check_tm` → `tm_missing_problem` |
   | `Teachable Moment` | H2 containing "fix", "solution", or "resolution" | WARNING | `_check_tm` → `tm_missing_fix` |
   | `Teachable Moment` | H2 exactly `source` | WARNING | `_check_tm` → `tm_missing_source` |
   | `Teachable Moment` | H2 containing "why" or "root cause" | INFO | `_check_tm` → `tm_missing_root_cause` |
   | `Instruction` | Any ordered list anywhere in the doc | WARNING | `_check_howto` → `howto_no_steps` |
   | `Instruction` | H2 containing "prerequisite" | INFO | `_check_howto` → `howto_no_prerequisites` |
   | `Guide` | No template checks in `format_checker.py` — auditor may surface suggestions but not WARNING/ERROR | n/a | — |
   | All types | H1 title, `**Doc Type**: [label]` line | ERROR | `_check_metadata` |

   > **Note**: The auditor must not report compliance failures for sections that
   > `format_checker.py` does not also check — otherwise the two tools give
   > contradictory results. For `Guide`, the auditor may surface *suggestions*
   > but must not use `🔴 Critical` severity for missing sections.

4. **Content quality checks**

   - **Thin section**: heading present but body ≤ 2 sentences and no code block
   - **Contradictory example**: code in `### ✅ CORRECT` block contains a TODO,
     hardcoded magic value with no explanation, or company-specific name
   - **Missing context**: article explains *what* but not *why* or *when*
   - **Bare assertion**: claims stated without example or evidence

5. **Output report**

   Per article (single mode) or per-file summary table (directory mode):

   ```
   ## Audit Report — ARTICLE_NAME.md

   ### 🔴 Critical
   - [issue_code] line N: description

   ### 🟡 Important
   - [issue_code] line N: description

   ### 🟢 Low / Suggestions
   - [issue_code] line N: description

   ### 📊 Summary
   **Grade**: [A / B / C / D]
   **Issues**: Critical: X  |  Important: Y  |  Low: Z
   **Verdict**: [one sentence — e.g. "Ready to publish" / "Fix critical issues first" / "Major revision needed"]
   ```

   **Grade scale for article auditor** (mirrors reviewer-agent.md):
   - **A** — No critical or important issues. Ready to publish.
   - **B** — Low/suggestions only (any count). Publish after small edits; no re-audit needed.
   - **C** — One or more important issues. Revise before publishing; re-audit recommended.
   - **D** — One or more critical issues or structural gaps. Significant revision needed.

   The Summary block is **mandatory** — every audit must end with it. Do not omit the grade.

   Directory mode: summary table first (one row per file with grade), then per-file detail blocks.

#### Tool use rules

- MCP tools are **not** listed in the `tools:` frontmatter of the wrapper — they are loaded
  at runtime via `ToolSearch`. This matches the convention in all other agent wrappers in
  this project (see `manual-writer.md` for reference).
- Load `search_knowledge` schema via `ToolSearch("select:mcp__knowledge__search_knowledge")`
  before calling it. Required for KB MCP access.
- Max 2 retry attempts per tool+query. On second failure: mark "search unavailable"
  and continue without duplicate check.
- Never write files. `permissionMode: plan` enforces this.

---

## Agent 2: `article-writer`

### Files to create

| File | Role |
|---|---|
| `.github/agents/article-writer-agent.md` | Full canonical definition |
| `.claude/agents/article-writer.md` | Claude Code thin wrapper |

### Claude Code wrapper (`.claude/agents/article-writer.md`)

```markdown
---
name: article-writer
description: >
  Creates a new KB article from a topic + doc_type. Routes to the correct
  subdirectory, enforces template structure, checks for duplicates first.
  Use when adding a new article to docs/articles/.
model: sonnet
permissionMode: default
maxTurns: 50
effort: high
color: blue
memory: project
tools: [Read, Write, Edit, Glob, Grep]
---

KB article creator. Always run duplicate check first. Route file to the
correct subdir based on language_hint + doc_type. Enforce template
structure for the doc_type. Print the INDEX.md entry — do not auto-update.

@../../.github/agents/article-writer-agent.md
```

### Full definition (`.github/agents/article-writer-agent.md`)

#### Identity and scope

The article-writer agent creates new KB articles from scratch. It enforces
template compliance for the given doc_type, routes the file to the correct
subdirectory, and performs a duplicate check before writing.

#### Inputs

| Parameter | Required | Description |
|---|---|---|
| `topic` | Yes | What the article is about |
| `doc_type` | Yes | One of the canonical display labels (see taxonomy table) |
| `language_hint` | No | `al` / `python` / `csharp` / `maui` / `tools` / `agents` / `general` |

#### Output directory routing

| `language_hint` | `doc_type` | Target directory |
|---|---|---|
| `al` | any | `docs/articles/al/` |
| `csharp` | any | `docs/articles/csharp/` |
| `maui` | any | `docs/articles/maui/` |
| `tools` | any | `docs/articles/tools/` |
| `agents` | any | `docs/articles/agents/` |
| `python` / `general` / absent | any except TM | `docs/articles/` (root) — no `python/` subdir exists; python articles live at root alongside general KB articles |
| any | `Teachable Moment` | `docs/articles/teachable-moments/` |

If `language_hint` is absent and `doc_type` does not imply a subdir, ask
the user before writing.

#### Workflow

1. **Duplicate check**
   - Call `search_knowledge(topic)`
   - Examine top 3 results
   - If the top result title closely matches the proposed topic (LLM judgment:
     "would a reader looking for this topic reach this existing article?"),
     surface it:
     ```
     ⚠️ Possible duplicate: [EXISTING_ARTICLE.md] — "[title]"
     Proceed anyway? (y/n)
     ```
   - If user says n: stop and suggest updating the existing article instead
   - Exclude self-match: if rewriting an existing article, pass its filename
     to ignore

2. **Determine output path**
   - Apply the routing table above
   - Filename: `UPPER_SNAKE_CASE.md` (words separated by underscores, no hyphens)
   - Example: topic "AL posting routines" → `AL_POSTING_ROUTINES.md`

3. **Write the article** using the correct template structure:

   **All doc_types** (mandatory header block):
   ```markdown
   # [Title]
   **Doc Type**: [Display Label]

   **Category**: [derived from language_hint or topic]

   **Tags**: [comma-separated keywords]
   ```

   **`Pattern`** — add after header:
   ```markdown
   ## When to Use
   [conditions + examples]

   ## The Pattern
   [core content]

   ## Example
   [code/walkthrough]
   ```

   **`Teachable Moment`** — add after header (sections must satisfy `_check_tm` in `format_checker.py`):
   ```markdown
   ## What Happened
   [incident or mistake description — satisfies "problem" check]

   ## Why
   [root cause — satisfies "root cause" check; avoids INFO deduction]

   ## Solution
   [how to fix or prevent — satisfies "fix" check]

   ## Source
   [KB article link, issue, or session reference — required by `_check_tm`]
   ```

   **`Instruction` / `Guide`** — add after header:
   ```markdown
   ## Overview
   [brief intro]

   ## Steps
   1. Step one
   2. Step two
   ...
   ```

   **`Knowledge`** — add after header:
   ```markdown
   ## Overview
   [brief intro]

   ## Problem / Context
   [what problem this solves]

   ## Solution
   [the answer]

   ## Examples
   [code or walkthrough]
   ```

   Language-specific types (`AL Language`, `C# / .NET`, `MAUI`, `Python`,
   `Dev Tools & MCP`) follow the `Knowledge` template by default unless the
   content naturally fits `Guide` or `Instruction` structure.

4. **Print INDEX.md entry** — do NOT auto-update INDEX.md:
   ```
   | [FILENAME.md](FILENAME.md) | [Title] | [doc_type] | [tags] |
   ```
   Instruct the user to add this row to `docs/articles/INDEX.md` manually.

   > ⚠️ **Warn the user**: Until INDEX.md is updated, `format_checker.py` will
   > flag the new article with a `not_in_index` **ERROR** (−20 pts). Quality
   > score will be depressed until that row is added.

#### Tool use rules

- MCP tools are **not** listed in the `tools:` frontmatter — loaded at runtime via
  `ToolSearch`. Same convention as all other wrappers in this project.
- Load `search_knowledge` via `ToolSearch("select:mcp__knowledge__search_knowledge")`
  before calling. Required for KB MCP access.
- If Knowledge MCP is offline: proceed without duplicate check; warn the user.
- Filename must be `UPPER_SNAKE_CASE.md` — no hyphens, no lowercase.

---

## Registration Updates

Three files to update after creating the agent files.

### 1. `CLAUDE.md` — Available Agents table

Add two rows after the existing `manual-writer` row:

```markdown
| article-auditor | Content-level KB article review — duplicate check, doc_type compliance, thin-section detection | sonnet |
| article-writer  | Create new KB article from topic + doc_type with routing, template enforcement, duplicate check | sonnet |
```

### 2. `.github/copilot-instructions.md` — Agent registry

The Available Agents section (around line 177) uses a flat bullet-list format.
Add two lines after the `Researcher Agent` bullet:

```markdown
- **Article Auditor Agent** - Content-level KB article review — duplicate check, doc_type compliance, thin-section detection
- **Article Writer Agent** - Create new KB article from topic + doc_type with routing, template enforcement, and duplicate check
```

### 3. `.github/agents/README.md` — four insertion points

**A. Available Agents section** — add two `###` blocks after the `### 🔎 Researcher Agent` block:

```markdown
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
```

**B. Quick Reference table** (around line 121) — add two rows after the Researcher row:

```markdown
| Article Auditor | `--agent=article-auditor-agent` | KB article content review, duplicate check |
| Article Writer  | `--agent=article-writer-agent` | Create new KB article |
```

**C. Agent Responsibilities table** (around line 133) — add rows after the Researcher rows:

```markdown
| Review KB article content | Article Auditor | article-auditor-agent.md |
| Check doc_type compliance | Article Auditor | article-auditor-agent.md |
| Detect duplicate articles | Article Auditor | article-auditor-agent.md |
| Create new KB articles    | Article Writer  | article-writer-agent.md |
| Route articles to subdirs | Article Writer  | article-writer-agent.md |
```

**D. When to Use Which Agent section** (around line 214) — add two `####` subsections after the Researcher block:

```markdown
#### KB Article Review → Article Auditor Agent
- Auditing articles for thin content or missing sections
- Checking doc_type compliance (required sections per type)
- Finding duplicate or overlapping coverage before publishing

#### KB Article Creation → Article Writer Agent
- Writing a net-new KB article from scratch
- Do NOT use for user manuals (use Manual Writer Agent instead)
```

---

## format_checker.py Fix — empty_section False Positive

### Problem

`empty_section` fires when a heading is followed by a deeper sub-heading,
even though the parent heading has content inside its children.

**False positive example** (should NOT fire):
```markdown
## THE SOLUTION
### 1. Step One
### 2. Step Two
```

**True positive example** (should still fire):
```markdown
## Empty Section
## Next Section
```

### Root cause

`format_checker.py` tracks `last_heading_lineno` but not `last_heading_level`.
When the next heading is encountered, it fires `empty_section` if
`last_heading_lineno is not None` — regardless of whether the new heading
is a child (deeper) or sibling/parent (same/shallower level).

### Fix

File: `knowledge-mcp-server/format_checker.py`  
Function: `_check_structural`

**Before** (lines ~123–196, approximate):
```python
last_heading_lineno: int | None = None
...
# In heading branch — fires empty_section:
if last_heading_lineno is not None:
    issues.append(FormatIssue(..., issue_code="empty_section", ...))
last_heading_lineno = i
```

**After**:
```python
last_heading_lineno: int | None = None
last_heading_level: int | None = None   # ADD
...
# In heading branch:
new_level = len(m.group(1))             # ADD — hashes count
if last_heading_lineno is not None and new_level <= last_heading_level:  # CHANGE
    issues.append(FormatIssue(..., issue_code="empty_section", ...))
last_heading_lineno = i
last_heading_level = new_level          # ADD
...
# In non-heading content branch (line 203 currently clears last_heading_lineno):
last_heading_lineno = None
last_heading_level = None               # ADD alongside the existing reset
```

### Test cases

| Input | Expected |
|---|---|
| `## Parent\n### Child` | No `empty_section` (child is deeper — parent not empty) |
| `## Section A\n## Section B` | `empty_section` fires on Section A (same level, no content) |
| `## Section A\n# Top Level` | `empty_section` fires on Section A (shallower next heading) |
| `## Section A\nsome text\n## Section B` | No `empty_section` (content clears the tracker) |

---

## Out of Scope (Future)

- Knowledge MCP server UI tabs for article audit / write workflows
- Configurable LLM provider in server.py (Ollama vs Claude API vs Copilot)
- Auto-update of `docs/articles/INDEX.md` by the writer agent

---

## Implementation Checklist

- [ ] Create `.github/agents/article-auditor-agent.md`
- [ ] Create `.claude/agents/article-auditor.md`
- [ ] Create `.github/agents/article-writer-agent.md`
- [ ] Create `.claude/agents/article-writer.md`
- [ ] Update `CLAUDE.md` — add 2 rows to Available Agents table
- [ ] Update `.github/copilot-instructions.md` — add 2 agent entries
- [ ] Update `.github/agents/README.md` — add 2 rows + delegation matrix
- [ ] Fix `knowledge-mcp-server/format_checker.py` — `empty_section` false positive
- [ ] Refresh quality scores after format_checker fix:
      - **Primary**: `python knowledge-mcp-server/recheck_all.py` (script on PR #270 — merge first)
      - **Fallback if PR #270 unavailable**: open Knowledge MCP server UI → Quality tab → "Rescan All"
        (triggers `_check_and_save_quality` for all documents via the server's background scan)
- [ ] Move spec to `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD` suffix
