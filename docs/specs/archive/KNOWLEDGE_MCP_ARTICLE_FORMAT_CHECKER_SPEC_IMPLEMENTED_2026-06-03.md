# Knowledge MCP — Article Format Checker Spec

**Version**: v1.6.0
**Status**: Planned
**Estimated Effort**: ~3–4 days
**Prerequisites**: None (independent of v1.5.0)
**Target Component**: `knowledge-mcp-server/`

---

## 1. Overview & Motivation

Knowledge base articles are authored manually and uploaded through the UI or placed directly in
the watched directory. There is currently no validation that an article follows expected
structural or template conventions. This causes:

- Articles missing required sections (e.g. a TM without a `## Source` section)
- Articles absent from `INDEX.md` and therefore undiscoverable
- Inconsistent heading hierarchies that degrade readability
- Orphaned or mis-typed `doc_type` values that break MCP tool routing

The **Article Format Checker** introduces a four-tier validation system:

| Tier | Name | Requires Ollama |
|------|------|-----------------|
| A | Structural | No |
| B | Metadata / DB cross-reference | No |
| C | Template conformance per `doc_type` | No |
| D | Ollama-assisted suggestions | Yes (optional) |

Results are persisted in a new `format_issues` table, surfaced in a dedicated **Quality** tab
in the web UI, and automatically triggered after every article upload.

---

## 2. Prerequisites

This spec is **independent of v1.5.0** and can be implemented on any branch that includes
the base v1.4.0 server (admin token gate, upload endpoint, watchdog indexer). No database
migrations from v1.5.0 are required.

Minimum required baseline:
- `documents` table with `id`, `title`, `doc_type`, `tags`, `date_added`, `filepath`
- Watchdog live-reindex on file change
- Ollama optional-integration hooks (`OLLAMA_URL` env var)

---

## 3. Check Tier A — Structural

Tier A checks are **pure markdown parsing** — no database access, no network calls. They
operate on raw file content only and are therefore always available.

### Implementation notes

Use a single-pass line scanner. Track heading levels seen so far; no AST library required.
A minimal state machine is sufficient for all six checks.

### Check codes

| Code | Severity | Description |
|------|----------|-------------|
| `missing_h1` | WARNING | No H1 (`# …`) found as the first heading in the document |
| `heading_level_skip` | WARNING | An H3 appears without a preceding H2 at the same or higher nesting level |
| `deep_heading` | WARNING | H4 or deeper heading found anywhere in the document |
| `empty_section` | WARNING | A heading is immediately followed by another heading with no prose or list content between them |
| `unlabeled_code_block` | INFO | A fenced code block opening (` ``` `) with no language tag |
| `trailing_only_heading` | INFO | The last non-empty element in the document is a heading (implies missing content) |

### Detection rules — detail

**`missing_h1`**
Scan all lines; if no line matches `^# ` before any `## ` is encountered, emit issue at
`line_no=1`.

**`heading_level_skip`**
Maintain `max_heading_seen` integer. When an `###` line is encountered and `max_heading_seen < 2`
(i.e. no H2 yet seen), emit issue at the `###` line number.

**`deep_heading`**
Any line matching `^#### ` or deeper (`^#{4,} `) triggers this check.

**`empty_section`**
Track the most recently seen heading line. If the very next non-blank line is also a heading,
the section between them is empty. Emit against the first heading's line number.

**`unlabeled_code_block`**
Match lines that are exactly ` ``` ` (triple backtick, no trailing chars). Lines of the form
` ```python ` do NOT trigger.

**`trailing_only_heading`**
After full parse, if the last token with non-whitespace content is a heading line, emit at
that line number.

---

## 4. Check Tier B — Metadata

Tier B checks **cross-reference article metadata against the SQLite database and INDEX.md**.
They require a live DB connection and read the `documents` table.

### Check codes

| Code | Severity | Description |
|------|----------|-------------|
| `not_in_index` | ERROR | The article filepath is absent from `docs/articles/INDEX.md` |
| `missing_tags` | WARNING | `documents.tags` column is `NULL` or empty string for this `doc_id` |
| `doc_type_mismatch` | WARNING | Filename prefix implies a different `doc_type` than the stored value (see §13 for cross-version note) |
| `title_mismatch` | INFO | The document's H1 text differs from its `INDEX.md` title entry by a Levenshtein ratio > 0.4 |
| `missing_date` | INFO | `documents.date_added` is `NULL` or empty string |

### Detection rules — detail

**`not_in_index`**
Read `docs/articles/INDEX.md` once per validation run (cache result). Check that the article's
`filepath` (normalised to forward slashes, relative to the KB root) appears in the file.

**`missing_tags`**
`SELECT tags FROM documents WHERE id = ?`. Emit if result is `NULL` or `''`.

**`doc_type_mismatch`**
Apply the same prefix heuristics used in `indexer.py` (~lines 455–463):
- Filename starts with `TM_` → expected `doc_type = 'teachable_moment'`
- Filename starts with `HOW_TO_` → expected `doc_type = 'instruction'`
- Filename starts with `PATTERN_` → expected `doc_type = 'pattern'`
- All other filenames → expected `doc_type = 'knowledge'`

If stored `doc_type` differs from expected, emit WARNING. See §13 for interaction with the
v1.7.0 folder system.

**`title_mismatch`**
Extract H1 from content. Fetch the entry in INDEX.md that corresponds to this article's
filename. Compute `python-Levenshtein` ratio (or fallback `difflib.SequenceMatcher`). If
`ratio < 0.6` (i.e. edit distance > 0.4), emit INFO.

**`missing_date`**
`SELECT date_added FROM documents WHERE id = ?`. Emit if `NULL` or `''`.

---

## 5. Check Tier C — Template Conformance

Tier C checks validate that an article contains the **required sections for its `doc_type`**.
Each `doc_type` has its own checklist. Checks are heading-text matches (case-insensitive
substring matching against `## ` lines is sufficient).

### doc_type: `teachable_moment` (filename prefix `TM_`)

| Code | Severity | Required Section |
|------|----------|-----------------|
| `tm_missing_problem` | WARNING | Any `## ` heading containing: `problem`, `what happened`, or `issue` |
| `tm_missing_fix` | WARNING | Any `## ` heading containing: `fix`, `solution`, or `resolution` |
| `tm_missing_source` | WARNING | Exact heading `## Source` |
| `tm_missing_root_cause` | INFO | Any `## ` heading containing: `why` or `root cause` |

### doc_type: `instruction` (filename prefix `HOW_TO_`)

| Code | Severity | Required Section |
|------|----------|-----------------|
| `howto_no_steps` | WARNING | No ordered list found (no line matching `^\d+\. `; expected for HOW_TO articles) |
| `howto_no_prerequisites` | INFO | Any `## ` heading containing: `prerequisite` |

### doc_type: `pattern` (filename prefix `PATTERN_`)

| Code | Severity | Required Section |
|------|----------|-----------------|
| `pattern_no_implementation` | WARNING | Any `## ` heading containing: `pattern`, `implementation`, or `solution` |
| `pattern_no_when_to_use` | INFO | Any `## ` heading containing: `when to use` |

### doc_type: `knowledge` (all other filenames)

No template-conformance checks are defined for generic knowledge articles in v1.6.0.
Future versions may add checks (e.g. presence of a summary paragraph).

### Implementation notes

All Tier C checks for a given document are only run if the `doc_type` is one of the three
typed values above. A `doc_type` value not in `{teachable_moment, instruction, pattern}`
skips Tier C entirely with zero issues emitted.

---

## 6. Check Tier D — Ollama-Assisted Suggestions

Tier D is **optional and non-blocking**. It enriches existing Tier A/B/C issues with
natural-language fix suggestions generated by the local Ollama instance.

### Activation guard

Tier D only runs when ALL of the following are true:

1. `OLLAMA_URL` environment variable is set and non-empty
2. The Ollama server responds to a `/api/tags` health check within 2 seconds
3. The document has at least one `WARNING` or `ERROR` issue from Tiers A/B/C

### Safety limits

- **Max 3 Ollama calls per document** — only the first 3 issues with severity `warning` or
  `error` (sorted by `line_no` ascending, `None` last) receive a suggestion call
- Each call has a **15-second timeout**; on timeout the `ollama_suggestion` field is left `None`
- Ollama failures (network error, non-200 response) are caught silently; the validation result
  is returned without suggestions rather than raising an exception
- Suggestions are **stored only** — they are NEVER auto-applied (see §11 for apply safety)

### Prompt template

```
You are reviewing a knowledge base article for format issues.

Issue: {issue_code} ({severity})
Description: {description}
Line: {line_no or "unknown"}

Relevant excerpt (up to 20 lines around the issue):
---
{excerpt}
---

Provide a concise, concrete suggestion (2–4 sentences) for how to fix this specific issue.
Do not rewrite the entire article. Do not include explanations of why it matters.
```

### Storage

Suggestions are stored in `format_issues.ollama_suggestion` (TEXT column). A `NULL` value
means either Tier D did not run or the suggestion call failed/timed out.

---

## 7. New DB Schema — `format_issues` Table

Add to `schema.sql` (run at server startup via `CREATE TABLE IF NOT EXISTS`):

```sql
CREATE TABLE IF NOT EXISTS format_issues (
  id                 INTEGER PRIMARY KEY AUTOINCREMENT,
  doc_id             INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  check_type         TEXT    NOT NULL,   -- 'structural' | 'metadata' | 'template'
                                         -- Note: Tier D (Ollama) does NOT create new rows;
                                         -- it populates ollama_suggestion on existing rows
  severity           TEXT    NOT NULL CHECK(severity IN ('error','warning','info')),
  issue_code         TEXT    NOT NULL,
  line_no            INTEGER,            -- NULL if not line-specific
  description        TEXT    NOT NULL,
  ollama_suggestion  TEXT,               -- NULL until Tier D runs or if it fails
  suggestion_applied BOOL    NOT NULL DEFAULT 0,
  dismissed          BOOL    NOT NULL DEFAULT 0,
  checked_at         TEXT    NOT NULL DEFAULT (datetime('now','utc')),
  dismissed_at       TEXT                -- NULL until dismissed
);

CREATE INDEX IF NOT EXISTS idx_format_issues_doc  ON format_issues(doc_id, dismissed);
CREATE INDEX IF NOT EXISTS idx_format_issues_sev  ON format_issues(severity, dismissed);
CREATE INDEX IF NOT EXISTS idx_format_issues_code ON format_issues(issue_code);
```

### Migration note

On first startup after deploying v1.6.0, the `CREATE TABLE IF NOT EXISTS` guard ensures a
clean upgrade with no data loss. No down-migration is provided; roll back by removing the
table manually if needed.

### Cascade delete

`ON DELETE CASCADE` on `doc_id` means re-indexing a deleted document automatically removes
its format issues. When an article is re-indexed (file change detected by watchdog), the old
`format_issues` rows for that `doc_id` are deleted and replaced with fresh results.

---

## 8. Module: `format_checker.py`

Create `knowledge-mcp-server/format_checker.py` as a standalone module imported by `server.py`.

### Public interface

```python
from dataclasses import dataclass, field
from typing import Literal

CheckType = Literal['structural', 'metadata', 'template']
# Tier D (Ollama) enriches existing FormatIssue objects by setting ollama_suggestion;
# it does not create new FormatIssue instances with a distinct check_type.
Severity  = Literal['error', 'warning', 'info']

@dataclass
class FormatIssue:
    check_type:        CheckType
    severity:          Severity
    issue_code:        str
    line_no:           int | None
    description:       str
    ollama_suggestion: str | None = field(default=None)


def check_article(
    content:  str,
    doc_type: str,
    doc_id:   int,
    tags:     str,
    filepath: str,
) -> list[FormatIssue]:
    """Run Tiers A, B, C synchronously. Returns all issues found."""
    issues: list[FormatIssue] = []
    issues += _check_structural(content)
    issues += _check_metadata(doc_id, tags, filepath)
    issues += _check_template(content, doc_type)
    return issues


async def check_article_with_ollama(
    content:  str,
    doc_type: str,
    doc_id:   int,
    tags:     str,
    filepath: str,
) -> list[FormatIssue]:
    """Run Tiers A/B/C then optionally enrich top-3 WARNING/ERROR issues via Ollama."""
    issues = check_article(content, doc_type, doc_id, tags, filepath)
    critical = [i for i in issues if i.severity in ('error', 'warning')][:3]
    if critical and _ollama_configured():
        for issue in critical:
            issue.ollama_suggestion = await _ollama_suggest(issue, content)
    return issues
```

### Private helpers (internal, not exported)

| Function | Tier | Notes |
|----------|------|-------|
| `_check_structural(content) -> list[FormatIssue]` | A | Single-pass line scanner |
| `_check_metadata(doc_id, tags, filepath) -> list[FormatIssue]` | B | Reads DB; uses shared connection |
| `_check_template(content, doc_type) -> list[FormatIssue]` | C | Dispatches by `doc_type` |
| `_ollama_configured() -> bool` | D | Checks `OLLAMA_URL` env var + health ping |
| `_ollama_suggest(issue, content) -> str \| None` | D | Single async HTTP call, 15s timeout |
| `_extract_excerpt(content, line_no, window=20) -> str` | D | Returns ±10 lines around `line_no` |

### Persistence helper (in `server.py` or `db.py`)

```python
def save_format_issues(doc_id: int, issues: list[FormatIssue], db: sqlite3.Connection) -> None:
    """Delete existing issues for doc_id, then insert fresh results."""
    db.execute("DELETE FROM format_issues WHERE doc_id = ?", (doc_id,))
    db.executemany(
        """INSERT INTO format_issues
           (doc_id, check_type, severity, issue_code, line_no, description, ollama_suggestion)
           VALUES (?,?,?,?,?,?,?)""",
        [(doc_id, i.check_type, i.severity, i.issue_code, i.line_no,
          i.description, i.ollama_suggestion) for i in issues],
    )
    db.commit()
```

---

## 9. API Additions

All six endpoints are added to `server.py`. Admin endpoints require the
`X-Settings-Token` header (existing auth pattern).

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/validate-article?doc_id=X` | admin | Validate one article; store results; returns issue list |
| POST | `/validate-all` | admin | Queue all articles for background validation; returns `{"queued": N}` |
| GET | `/format-issues` | public | Fetch stored issues with optional filters |
| GET | `/format-summary` | public | Aggregate counts by severity and issue code |
| POST | `/format-issues/{id}/dismiss` | admin | Mark one issue dismissed |
| POST | `/format-issues/{id}/apply` | admin | Apply Ollama suggestion with safety guards (see §11) |

### GET `/format-issues` — query parameters

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `doc_id` | int | — | Filter to single document |
| `severity` | str | — | One of `error`, `warning`, `info` |
| `code` | str | — | Exact `issue_code` match |
| `dismissed` | bool | `false` | Include dismissed issues |

### GET `/format-summary` — response shape

```json
{
  "total_errors":   4,
  "total_warnings": 17,
  "total_infos":    9,
  "by_code": {
    "missing_h1":      2,
    "tm_missing_source": 5,
    "not_in_index":    1
  },
  "documents_with_errors":   3,
  "documents_with_warnings": 12
}
```

### POST `/validate-article` — response shape

```json
{
  "doc_id": 42,
  "issues_found": 3,
  "issues": [
    {
      "id": 101,
      "check_type": "template",
      "severity": "warning",
      "issue_code": "tm_missing_source",
      "line_no": null,
      "description": "No '## Source' section found in teachable_moment article.",
      "ollama_suggestion": null
    }
  ]
}
```

---

## 10. UI — New "Quality" Tab

Add a **Quality** tab to the web UI sidebar (between "Admin" and any future tabs).
The tab is visible to all users; dismiss and apply actions require admin token entry.

### Summary cards (top of page)

Three stat cards rendered in a row:

```
[ 🔴 4 Errors ]  [ 🟡 17 Warnings ]  [ ℹ️ 9 Infos ]
```

Cards show **total unresolved** counts across the entire corpus (source: `/format-summary`).
Clicking a card filters the article list to that severity.

### Filter bar

Dropdown / pill filters:
- **Severity**: All | Error | Warning | Info
- **Doc type**: All | teachable_moment | instruction | pattern | knowledge
- **Issue code**: free-text search against `issue_code`
- **Hide dismissed** toggle (default: ON)

### Article list

Articles grouped as collapsible rows. Expand to reveal per-issue detail rows.

Article row (collapsed): `[doc_type icon] Article Title — 2 errors, 5 warnings`

Per-issue detail row:

```
[🔴] tm_missing_source  (line: —)  No '## Source' section found.
     [Dismiss]  [Preview suggestion ▶]  [Apply ✓]
```

- **Dismiss**: POST `/format-issues/{id}/dismiss` — grays out row
- **Preview suggestion**: expand inline diff view (fetches `/format-issues/{id}/apply` without `?confirm=true`)
- **Apply**: POST `/format-issues/{id}/apply?confirm=true` with admin token — confirms after showing diff

### "Run checks on all" button

Located in the top-right of the Quality tab. Sends `POST /validate-all`.
While running: show a progress spinner with text "Validating N articles…" (poll
`/format-summary` every 3 seconds until count stabilises).

### Documents tab enhancement

Add a **Re-check** button to each article's row in the existing Documents tab.
Sends `POST /validate-article?doc_id=X`. Shows a toast with issue count on completion.

---

## 11. Apply Suggestion Safety (W3)

`POST /format-issues/{id}/apply` is a **write operation on source files**. The following
safety guards are mandatory and must all be implemented before this endpoint ships.

### Full flow

1. Fetch the `format_issues` row by `id`. Return **404** if not found.
2. Verify `ollama_suggestion IS NOT NULL`. Return **422** `"No suggestion available for this issue"` if null.
3. Read the current `.md` file content from `documents.filepath`.
4. **Size sanity check**: if `len(ollama_suggestion) < 0.5 * len(original_content)` →
   return **422** `"Suggestion too short — may have truncated content. Manual review required."`
5. **Without `?confirm=true`** (preview mode):
   - Compute unified diff between `original_content` and `ollama_suggestion`
   - Return **HTTP 200** `{"diff": "<unified diff string>"}` — **do NOT write to disk**
6. **With `?confirm=true`** (apply mode):
   a. Write backup: `open(filepath + '.bak', 'w').write(original_content)`
   b. Write new content: `open(filepath, 'w').write(ollama_suggestion)`
   c. Re-run `check_article()` on `ollama_suggestion`
   d. If the same `issue_code` is still present in the new results →
      **auto-restore**: `open(filepath, 'w').write(original_content)` then delete the `.bak` file →
      return **422** `"Suggestion did not fix the issue — original restored automatically."`
   e. On success: `UPDATE format_issues SET suggestion_applied = 1, dismissed = 1 WHERE id = ?`
   f. Return **200** `{"applied": true, "backup": "<filepath>.bak"}`
7. Watchdog detects the file change and re-indexes the article automatically; no manual
   trigger is needed.
8. Requires `X-Settings-Token` header — return **401** if missing or invalid.

### Important: `suggestion_applied` flag

Step 6e **MUST** set `suggestion_applied = 1`. This flag is the audit trail that distinguishes
"user intentionally applied AI suggestion" from "user manually edited the file". The UI uses
it to show a "AI-assisted" badge on the issue row.

---

## 12. Batch Validation

`POST /validate-all` enqueues all documents for background validation.

### Behaviour

1. Query `SELECT id, filepath, doc_type, tags FROM documents` — fetch all rows
2. Spawn a background thread (or `asyncio.to_thread`) to process sequentially
3. For each document: call `check_article_with_ollama()` then `save_format_issues()`
4. Return immediately: `{"queued": N, "status": "running"}` HTTP 202
5. Progress is observable by polling `GET /format-summary` — totals update in real time
   as each article is validated

### Concurrency guard

Only one batch run may be active at a time. If `/validate-all` is called while a run is
in progress, return **409** `{"error": "Validation already running"}`.

Implement with a module-level `asyncio.Event` or a simple boolean flag protected by a lock.

### Ollama rate limiting

When Ollama is configured, introduce a **0.5-second delay** between successive Tier D calls
to avoid saturating the local model server. The 3-calls-per-document cap (§6) still applies.

---

## 13. Cross-Version Note — `doc_type_mismatch` vs v1.7.0 Folder System

The `doc_type_mismatch` check (Tier B) compares the stored `doc_type` value against the
filename-derived type using the same prefix heuristics as `indexer.py` (~lines 455–463).

**v1.7.0 will introduce a `folder` field** on the `documents` table, assigned via either
Ollama classification or a `DOCTYPE_TO_FOLDER` mapping. These two systems are **intentionally
decoupled**:

- A document with `doc_type = 'knowledge'` and `folder = 'guides'` does **NOT** trigger
  `doc_type_mismatch`. The `folder` value is independent of `doc_type`.
- `doc_type_mismatch` exclusively compares `documents.doc_type` against the filename prefix.
- When v1.7.0 is implemented, the format checker may add a new Tier B check
  (`folder_unclassified`) for documents with a null `folder`. That check is out of scope
  for v1.6.0.

---

## 14. Auto-Check on Upload

After any article is successfully indexed (new upload or watchdog re-index), automatically
run Tier A + B + C validation. Tier D is skipped on auto-check to avoid blocking the
response and to conserve Ollama capacity.

### Integration point

In `server.py` (or `indexer.py`), after the existing `index_document()` call completes:

```python
# Auto-check: run synchronous tiers after indexing
issues = check_article(
    content=file_content,
    doc_type=doc_type,
    doc_id=new_doc_id,
    tags=tags,
    filepath=filepath,
)
save_format_issues(new_doc_id, issues, db)
```

The upload API response should include a brief summary:

```json
{
  "doc_id": 42,
  "indexed": true,
  "format_check": {
    "errors": 0,
    "warnings": 2,
    "infos": 1
  }
}
```

This gives the uploader immediate feedback without requiring a separate Quality tab visit.

---

## 15. Testing Checklist

### Unit tests (`test_format_checker.py`)

- [ ] `missing_h1` — article with no `# ` heading emits WARNING at line 1
- [ ] `missing_h1` — article starting with `# Title` does NOT emit
- [ ] `heading_level_skip` — `###` without preceding `##` emits WARNING
- [ ] `deep_heading` — `####` heading emits WARNING
- [ ] `empty_section` — two consecutive headings emit WARNING on first
- [ ] `unlabeled_code_block` — ` ``` ` alone emits INFO; ` ```python ` does NOT
- [ ] `trailing_only_heading` — last non-empty line is `## Foo` emits INFO
- [ ] `not_in_index` — filepath absent from INDEX.md emits ERROR
- [ ] `missing_tags` — null tags emits WARNING; non-empty tags does NOT
- [ ] `doc_type_mismatch` — `TM_FOO.md` with `doc_type='knowledge'` emits WARNING
- [ ] `doc_type_mismatch` — `TM_FOO.md` with `doc_type='teachable_moment'` does NOT
- [ ] `doc_type_mismatch` — `folder='guides'` does NOT affect result (decoupling)
- [ ] `title_mismatch` — H1 differs from INDEX.md title by ratio > 0.4 emits INFO
- [ ] `missing_date` — null `date_added` emits INFO
- [ ] TM: `tm_missing_source` — no `## Source` heading emits WARNING
- [ ] TM: `tm_missing_fix` — no fix/solution/resolution heading emits WARNING
- [ ] TM: `tm_missing_problem` — no problem/issue heading emits WARNING
- [ ] TM: `tm_missing_root_cause` — no why/root-cause heading emits INFO
- [ ] HOW_TO: `howto_no_steps` — no ordered list emits WARNING
- [ ] HOW_TO: `howto_no_prerequisites` — no prerequisites heading emits INFO
- [ ] PATTERN: `pattern_no_implementation` — no implementation heading emits WARNING
- [ ] PATTERN: `pattern_no_when_to_use` — no "when to use" heading emits INFO
- [ ] `doc_type='knowledge'` — zero Tier C issues emitted
- [ ] `check_article()` returns combined A+B+C results

### Ollama unit tests (mock Ollama)

- [ ] Tier D skipped when `OLLAMA_URL` not set
- [ ] Tier D skipped when document has zero WARNING/ERROR issues
- [ ] Max 3 Ollama calls made even when 5 WARNING issues exist
- [ ] Ollama timeout (mock 16s delay) → `ollama_suggestion = None`, no exception raised
- [ ] Ollama 500 response → `ollama_suggestion = None`, no exception raised

### API integration tests

- [ ] `POST /validate-article?doc_id=X` returns correct issue list
- [ ] `POST /validate-article` without admin token → 401
- [ ] `GET /format-issues?severity=error` returns only ERROR rows
- [ ] `GET /format-issues?dismissed=false` excludes dismissed rows
- [ ] `GET /format-summary` returns correct aggregated counts
- [ ] `POST /format-issues/{id}/dismiss` sets `dismissed=1` and `dismissed_at`
- [ ] `POST /format-issues/{id}/apply` without `?confirm=true` returns diff, no file write
- [ ] `POST /format-issues/{id}/apply?confirm=true` writes `.bak`, applies suggestion
- [ ] Apply with suggestion shorter than 50% of original → 422
- [ ] Apply when suggestion does not fix issue → 422, `.bak` exists
- [ ] `POST /validate-all` returns 202 with `queued` count
- [ ] Second `/validate-all` while first running → 409

### Upload integration tests

- [ ] Upload valid TM article → `format_check` in response shows 0 errors
- [ ] Upload TM article missing `## Source` → `format_check.warnings >= 1`
- [ ] Watchdog file change triggers re-check and updates `format_issues` rows

---

## 16. File Change Summary

| Action | File | Notes |
|--------|------|-------|
| CREATE | `knowledge-mcp-server/format_checker.py` | New module; all four tiers |
| MODIFY | `knowledge-mcp-server/schema.sql` | Add `format_issues` table + 3 indexes |
| MODIFY | `knowledge-mcp-server/server.py` | 6 new endpoints; auto-check on upload hook |
| MODIFY | `knowledge-mcp-server/indexer.py` | Call `check_article()` after `index_document()` |
| MODIFY | `knowledge-mcp-server/static/app.js` | Quality tab UI; Re-check button in Documents tab |
| MODIFY | `knowledge-mcp-server/static/index.html` | Quality tab nav entry |
| CREATE | `knowledge-mcp-server/tests/test_format_checker.py` | Unit + integration tests |

### Estimated effort

| Area | Days |
|------|------|
| Tier A + B + C checks (`format_checker.py`) | 1.0 |
| DB schema + persistence helpers | 0.25 |
| API endpoints (6) | 0.75 |
| Tier D (Ollama integration) + safety | 0.5 |
| Apply suggestion endpoint + safety guards | 0.5 |
| UI — Quality tab | 0.75 |
| Auto-check on upload + watchdog hook | 0.25 |
| Tests | 0.5 |
| **Total** | **~4.5 days** |

---

*Spec written by spec-writer agent — v1.6.0 — 2026-06-03*
