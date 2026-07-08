# Knowledge MCP v2.2.0 — Language-Aware Classification + Card Filtering

**Spec file**: `KNOWLEDGE_MCP_TOPIC_CARD_CONSOLIDATION_SPEC.md`
**Version**: v2.2.0
**Status**: Planned
**Priority**: Medium
**Estimated effort**: ~18h
**Author**: Spec Writer Agent
**Created**: 2026-06-06
**Revised**: 2026-06-07
**Target branch**: `feature/mcp-language-classification`

---

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Goals and Non-Goals](#2-goals-and-non-goals)
3. [Architecture Overview](#3-architecture-overview)
4. [Part A — Language-Aware doc_types](#4-part-a--language-aware-doc_types)
5. [Part B — filter_tags Wired Up](#5-part-b--filter_tags-wired-up)
6. [Part C — Ollama Co-Classification](#6-part-c--ollama-co-classification)
7. [Part D — doc_type Picker in UI](#7-part-d--doc_type-picker-in-ui)
8. [Part E — Language Card Defaults Updated](#8-part-e--language-card-defaults-updated)
9. [Migrations](#9-migrations)
10. [API Reference](#10-api-reference)
11. [UI Changes](#11-ui-changes)
12. [Test Strategy](#12-test-strategy)
13. [Effort Estimate](#13-effort-estimate)

---

## 1. Problem Statement

### 1.1 Current state of language topic cards

The server currently registers the following dynamic card tools by default:

| Tool name | Display name | Filter applied |
|---|---|---|
| `search_al_language` | AL Language | none |
| `search_python` | Python | none |
| `search_csharp_dotnet` | C# & .NET | none |
| `search_maui` | .NET MAUI | none |
| `search_dev_tools` | Dev Tools & MCP | `filter_path = docs/articles/tools/` |
| `search_teachable_moments` | Teachable Moments | none |

The four language tools share the same internal search logic — FTS + semantic + RRF fusion with
no filter applied. They are description-only routing aliases: the LLM routes to them by name but
the underlying query is identical to `search_knowledge`. Articles tagged `python` appear in
`search_al_language` results and vice versa.

### 1.2 Root causes

Two compounding problems:

1. **No doc_type for languages** — `doc_type` has no language-specific values. Articles written
   about Python are filed as `knowledge` or `pattern`, not `python`. There is nothing to filter on
   even if the card tried.

2. **filter_tags ignored** — The `filter_tags` column exists in the `topic_cards` table and is
   populated by default cards, but `_make_card_tool()` reads and discards it. The filter has
   never been applied.

### 1.3 Solution approach

This spec establishes a proper doc_type classification system as the spine of the fix. New
language doc_type values (`python`, `al`, `csharp`, `maui`, `dev_tool`) flow through:
- the indexer's `_classify_doc_type()` to auto-detect at index time
- `DOCTYPE_TO_FOLDER` for physical organization
- the quality checker's `_PREFIX_TO_DOCTYPE` to suppress false mismatch warnings
- a new `GET /doc-types` endpoint powering dynamic UI pickers
- `_make_card_tool()` now applying `filter_tags` for a second filter axis
- the Ollama classify pipeline, which gains co-classification of folder + doc_type together
- the card defaults, which are updated to set `filter_types` and `filter_tags` for language cards

`filter_tags` is wired as an OR axis alongside `filter_types` — an article passes the card's
filter if it matches either. This avoids aggressive AND filtering during the transition period
while articles are being reclassified.

---

## 2. Goals and Non-Goals

### Goals

1. Add language-specific `doc_type` values: `python`, `al`, `csharp`, `maui`, `dev_tool`.
2. Auto-detect language doc_type from filename prefix in `_classify_doc_type()`.
3. Wire up `filter_tags` in `_make_card_tool()` so tag-based filtering actually executes.
4. Add `GET /doc-types` endpoint returning all distinct doc_type values from the DB.
5. Replace hardcoded `_docTypes` list in `ui.html` with dynamic fetch from `/doc-types`.
6. Add `filter_tags` to card create/edit UI and `POST /cards` / `PUT /cards/{id}` endpoints.
7. Extend Ollama `/organize/classify` to co-classify folder + doc_type in a single prompt.
8. Add inline `doc_type` picker to article metadata panel, upload form, and edit form.
9. Update language card defaults (`filter_types` + `filter_tags`) and seed migration.
10. Preserve "Suggest Cards" and "Refresh Description" features from the prior spec — no changes
    needed; they are fully implemented.

### Non-Goals

- Removing or modifying user-created custom cards.
- Changing FTS/semantic search internals or the RRF fusion pipeline.
- Introducing `search_by_domain(query, domain)` — this approach has been dropped.
- Adding a new DB table (beyond the `doc_type_suggestion` column on `folder_suggestions`).
- Modifying the 5 built-in MCP tools.
- Bulk-reclassifying existing articles automatically — that is a manual editorial task.

---

## 3. Architecture Overview

```
filename prefix (PYTHON_, AL_, CSHARP_, MAUI_)
        │
        ▼
_classify_doc_type()  ──►  doc_type stored in documents table
        │
        ├──► DOCTYPE_TO_FOLDER  ──►  physical folder routing
        │
        ├──► _PREFIX_TO_DOCTYPE  ──►  quality checker (no false warnings)
        │
        ├──► GET /doc-types  ──►  UI pickers (metadata panel, upload, edit, card filters)
        │
        └──► _make_card_tool(filter_types + filter_tags)  ──►  card search results

Ollama /organize/classify:
  prompt → folder_slug|doc_type|confidence  (3-part, replaces 2-part)
        │
        ├──► doc_type_suggestion column in folder_suggestions
        └──► /organize/apply  ──►  sets folder + doc_type together
```

All five parts (A–E) are independent changes that converge on the `doc_type` field as the
common data spine. They can be implemented sequentially in any order.

---

## 4. Part A — Language-Aware doc_types

New first-class `doc_type` values: `python`, `al`, `csharp`, `maui`, `dev_tool`.

These values are parallel to the existing `pattern`, `knowledge`, `teachable_moment`,
`instruction`, and `guide` values. They label an article's primary language domain, not its
structural type. An AL pattern file is `doc_type=al` (not `pattern`), because the language
affiliation is more useful for card filtering than the structural category.

**Naming note**: `dev_tool` (singular) is the doc_type value. `search_dev_tools` (plural) is
the MCP tool name. The asymmetry is intentional — tool names reflect user-facing phrasing;
doc_type values follow a normalized singular convention.

---

### A1. `_classify_doc_type()` in `indexer.py`

**Location**: The function that maps a document's filename to its `doc_type` at index time.

**Change**: Add language filename prefixes to the prefix-to-doc_type mapping table:

| Filename prefix | doc_type assigned |
|---|---|
| `PYTHON_` | `python` |
| `AL_` | `al` |
| `CSHARP_` | `csharp` |
| `MAUI_` | `maui` |

These are inserted before the catch-all branch. Existing prefixes (`PATTERN_`, `TM_`,
`HOW_TO_`, `GUIDE_`) are unchanged.

**Precedence rule**: Filename prefix match wins over folder-path heuristics. If a file is named
`AL_TABLE_EXTENSIONS.md` but lives in `docs/articles/csharp/`, the doc_type is `al`, not
`csharp`. The filename is the authoritative signal.

**Fallback**: Files with no recognized prefix retain the existing fallback logic (folder-path
heuristics, then `knowledge`).

---

### A2. `DOCTYPE_TO_FOLDER` in `folders.py`

**Location**: The dict mapping doc_type values to their canonical folder slugs.

**Change**: Add entries for the five new doc_type values:

```python
DOCTYPE_TO_FOLDER = {
    # existing entries (unchanged)
    "pattern":          "patterns/",
    "teachable_moment": "teachable-moments/",
    "instruction":      "instructions/",
    "guide":            "guides/",
    "knowledge":        "knowledge/",
    # new entries
    "python":           "python/",
    "al":               "al/",
    "csharp":           "csharp/",
    "maui":             "maui/",
    "dev_tool":         "dev-tools/",
}
```

**`VALID_FOLDERS` update**: The constant `VALID_FOLDERS` (or equivalent set used for folder
validation) must also be extended with: `python/`, `al/`, `csharp/`, `maui/`, `dev-tools/`.
This prevents the quality checker from flagging articles in these folders as
`unknown_folder` violations.

---

### A3. Quality checker — `_PREFIX_TO_DOCTYPE` in `format_checker.py`

**Location**: The dict used by the format checker to verify that an article's filename prefix
matches its declared `doc_type` field.

**Change**: Add entries for the four language prefixes:

```python
_PREFIX_TO_DOCTYPE = {
    # existing entries (unchanged)
    "PATTERN_":  "pattern",
    "TM_":       "teachable_moment",
    "HOW_TO_":   "instruction",
    "GUIDE_":    "guide",
    # new entries
    "PYTHON_":   "python",
    "AL_":       "al",
    "CSHARP_":   "csharp",
    "MAUI_":     "maui",
}
```

**Effect**: Articles with these prefixes that declare the correct language doc_type will no
longer receive a `doc_type_mismatch` WARNING. Before this change, `PYTHON_ASYNCIO.md` with
`doc_type: python` was flagged because `python` was not a recognized doc_type value.

**Tier assignment**: Language doc_type articles fall through to the "knowledge" tier (Tier C)
for template checks. No new template variants are required — the existing knowledge-article
template is appropriate for all language articles.

**`dev_tool` prefix**: There is no `DEV_TOOL_` filename prefix convention. Articles in
`docs/articles/tools/` continue to be classified by folder path. The `dev_tool` doc_type is
therefore assigned via folder heuristic, not prefix match. No prefix entry is added for it.

---

### A4. `GET /doc-types` endpoint (new)

**Purpose**: Returns the complete set of distinct `doc_type` values currently present in the
`documents` table, merged with a static fallback list. Used by all UI pickers that display
or filter by doc_type.

**Route**: `GET /doc-types`

**Auth**: None (read-only, no sensitive data).

**Implementation**:

`_FALLBACK_DOC_TYPES` must be a **module-level constant** in `server.py` (not a local inside
the handler) so it can be referenced by migrations and any other server code that needs the
canonical type list without an HTTP round-trip:

```python
# Module-level constant — canonical set of recognized doc_type values.
# Extend this list when new language doc_types are added.
_FALLBACK_DOC_TYPES = [
    "al", "csharp", "dev_tool", "guide", "instruction",
    "knowledge", "maui", "pattern", "python", "teachable_moment",
]

@app.route("/doc-types", methods=["GET"])
def get_doc_types():
    try:
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                "SELECT DISTINCT doc_type FROM documents ORDER BY doc_type"
            ).fetchall()
        db_types = [r["doc_type"] for r in rows if r["doc_type"]]
        merged = sorted(set(_FALLBACK_DOC_TYPES) | set(db_types))
        return jsonify({"doc_types": merged})
    except Exception as exc:
        _logger.warning(f"GET /doc-types failed: {exc}")
        return jsonify({"doc_types": _FALLBACK_DOC_TYPES})
```

**Response** (HTTP 200):
```json
{
  "doc_types": ["al", "csharp", "dev_tool", "guide", "instruction", "knowledge",
                "maui", "pattern", "python", "teachable_moment"]
}
```

The response is always sorted alphabetically. The fallback list ensures the endpoint returns
useful data even when the DB has no indexed documents yet (e.g., fresh install).

**`_FALLBACK_DOC_TYPES` in `ui.html`**: The UI keeps a local fallback constant under the same
name. It must include all nine values listed above so the UI degrades gracefully if the endpoint
is unreachable:

```javascript
const _FALLBACK_DOC_TYPES = [
    'al', 'csharp', 'dev_tool', 'guide', 'instruction',
    'knowledge', 'maui', 'pattern', 'python', 'teachable_moment'
];
```

---

### A5. Card filter_types toggles — dynamic from `/doc-types`

**Location**: The Settings → Topic Cards section in `ui.html`, where card filter toggles are
rendered.

**Current state**: A hardcoded `_docTypes` array lists the allowed filter_types values.
Adding a new doc_type requires editing the array in `ui.html`.

**Change**: On page load (alongside other config fetches), call `GET /doc-types` and store the
result in a module-level variable. Use that variable when rendering filter toggle checkboxes
for card create/edit forms.

```javascript
let _docTypes = _FALLBACK_DOC_TYPES;   // populated on load

async function loadDocTypes() {
    try {
        const resp = await fetch('/doc-types');
        if (resp.ok) {
            const data = await resp.json();
            _docTypes = data.doc_types || _FALLBACK_DOC_TYPES;
        }
    } catch (_) {
        // retain fallback
    }
}
```

Call `loadDocTypes()` in the page initialization sequence (alongside `loadSuggestConfig()` or
similar). All code that currently iterates `_docTypes` to render checkboxes or `<select>`
options continues to work unchanged — only the data source changes.

---

## 5. Part B — filter_tags Wired Up

The `filter_tags` column has existed in `topic_cards` since v2.0.0 but has never been applied
during search. This part wires it into `_make_card_tool()` and exposes it in the card UI.

---

### B1. `_make_card_tool()` in `server.py`

**Location**: The factory function that creates a per-card search tool closure.

**Current behavior**: `filter_types` is read and passed to `_fts_search` / `_semantic_search`
as `doc_types`. `filter_tags` is read but assigned to a variable that is never used.

**Change**: Restructure filter application so that when `filter_tags` is set, the OR logic
operates correctly at the post-fusion step. The key issue: `doc_types=f_types` passed to
`_fts_search` / `_semantic_search` pre-excludes articles with non-matching doc_type, so a
post-fusion OR that rescues tag-matching articles with wrong doc_type would never see those
articles — they are gone before fusion. To make OR work, when `f_tags` is set we skip the
doc_types search-layer filter and apply both axes together in a single post-fusion step:

```python
f_tags  = card.get("filter_tags") or None
f_types = card.get("filter_types") or []

# When f_tags is set, do NOT pre-filter by doc_types — the OR post-filter handles both axes.
# When only f_types is set, keep the search-layer filter (more efficient — fewer rows in fusion).
search_doc_types = f_types if (f_types and not f_tags) else None

fts_rows = _fts_search(query, doc_types=search_doc_types, ...)
sem_rows = _semantic_search(query, doc_types=search_doc_types, ...)
fused    = _rrf_fuse(fts_rows, sem_rows)

# Post-fusion OR filter: article passes if it matches filter_tags OR filter_types.
if f_tags or f_types:
    tag_lower = f_tags.lower() if f_tags else None
    fused = [
        (s, r) for s, r in fused
        if (f_tags and r.get("tags") and tag_lower in r["tags"].lower())
        or (f_types and r.get("doc_type") in f_types)
    ]
```

**Behaviour by filter combination**:
- `f_types` only → search pre-filtered (efficient); post-filter applied (catches any stragglers missed by search layer)
- `f_tags` only → search unfiltered; post-filter by tag only
- Both set → search unfiltered; post-filter OR: tag match OR type match
- Neither set → no filter applied at either layer

**OR logic rationale**: During the transition period while existing articles are being
reclassified to new language doc_types, many articles will have the correct tag (`al`,
`python`, etc.) but the old doc_type (`knowledge`). AND logic would silently drop these.
OR logic keeps them visible until reclassification is complete.

**Null guard**: `f_tags` is `None` when the DB column is NULL or empty string. The post-filter
branch is only entered when `f_tags or f_types` is truthy, so cards with no filters at all
pass through unchanged — preserving existing behavior for cards without filters.

**`filter_path` interaction**: `filter_path` continues to be applied as an independent
post-filter after `filter_tags`. The order is: RRF fusion → filter_tags/filter_types OR
filter → filter_path AND filter. Path filtering is always an AND (it restricts to a physical
folder regardless of tag or doc_type match).

---

### B2. Card create/edit UI + endpoints

**`POST /cards` and `PUT /cards/{id}`** — both already accept a JSON body. Add `filter_tags`
to the field extraction:

```python
filter_tags = body.get("filter_tags") or None
```

Include `filter_tags` in the `INSERT` and `UPDATE` SQL statements. No schema migration needed
— the column already exists.

**Card create/edit form in `ui.html`**: Add a `filter_tags` text input adjacent to the
existing `filter_types` checkboxes:

```html
<label style="font-size:.78rem;font-weight:600;display:block;margin-bottom:4px">
    Filter tags (optional)
</label>
<input type="text" id="cardFilterTags" placeholder="e.g. al, python"
    style="width:100%;font-size:.8rem;padding:4px 8px;margin-bottom:10px;
    background:var(--bg);border:1px solid var(--border);color:var(--text);
    border-radius:4px">
<p style="font-size:.73rem;color:var(--muted);margin-top:-6px;margin-bottom:10px">
    Articles matching this tag are included (OR with filter types above).
</p>
```

The `saveCard()` JavaScript function must include `filter_tags` in its request body:

```javascript
filter_tags: document.getElementById('cardFilterTags').value.trim() || null,
```

When loading an existing card for editing, populate `cardFilterTags.value` from the card's
`filter_tags` field (same pattern used for other fields).

---

## 6. Part C — Ollama Co-Classification

Extends the existing `/organize/classify` endpoint so that each article suggestion carries
both a folder recommendation and a doc_type recommendation in a single Ollama call.

---

### C1. DB migration — `doc_type_suggestion` column on `folder_suggestions`

**Table**: `folder_suggestions` (existing).

**Change**: Add a nullable `doc_type_suggestion TEXT` column.

**Migration**:

```python
def _migrate_folder_suggestions_doctype() -> None:
    """Add doc_type_suggestion column to folder_suggestions if absent."""
    meta_key = 'migration_folder_suggestions_doctype_v1'
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute(
                "SELECT value FROM meta WHERE key=?", (meta_key,)
            ).fetchone():
                return
            conn.execute(
                "ALTER TABLE folder_suggestions ADD COLUMN doc_type_suggestion TEXT"
            )
            conn.execute("INSERT OR IGNORE INTO meta VALUES (?, '1')", (meta_key,))
            _logger.info("Added doc_type_suggestion column to folder_suggestions")
    except Exception as exc:
        _logger.warning(f"folder_suggestions doctype migration failed: {exc}")
```

**Meta key**: `'migration_folder_suggestions_doctype_v1'`

Call this function in `main()` alongside other migration calls, before the registration loop.

---

### C2. Updated Ollama prompt + new parser

**Current `/organize/classify` behavior**: Ollama is prompted for a `folder_slug|confidence`
(2-part) response. The parser `_parse_ollama_folder` splits on `|` and returns
`(folder_slug, confidence_float)`.

**Change**: Update the prompt to request `folder_slug|doc_type|confidence` (3-part).

**Updated prompt fragment** (replace the relevant section in the classify prompt):

```
Output exactly one line in this format:
  <folder_slug>|<doc_type>|<confidence>

Where:
  folder_slug  — one of the valid folder slugs listed above
  doc_type     — one of: pattern, knowledge, teachable_moment, instruction, guide,
                 python, al, csharp, maui, dev_tool
  confidence   — a float between 0.0 and 1.0

Example:
  al|al|0.92
  python|python|0.88
  teachable-moments|teachable_moment|0.95
```

Note: Do NOT include the filepath in the output line. The filepath is already known from the
document record being processed. Including it creates a 4-part line that breaks the parser.

**`_parse_ollama_classify(response: str)` — new 3-part parser**:

```python
def _parse_ollama_classify(response: str) -> tuple[str | None, str | None, float]:
    """Parse a 3-part Ollama classify response: folder_slug|doc_type|confidence.
    Returns (folder_slug, doc_type, confidence). On parse failure returns (None, None, 0.0).
    folder_slug is validated against VALID_FOLDERS; invalid slug → folder returned as None."""
    try:
        parts = [p.strip() for p in response.strip().split("|")]
        if len(parts) != 3:          # != 3 catches both short and hallucinated extra parts
            return None, None, 0.0
        folder   = parts[0] if parts[0] and parts[0] in VALID_FOLDERS else None
        doc_type = parts[1] if parts[1] else None
        conf     = float(parts[2])
        return folder, doc_type, conf
    except (ValueError, IndexError):
        return None, None, 0.0
```

**`_parse_ollama_folder` is preserved**: The existing 2-part parser remains unchanged. It is
still used by any call sites that have not been migrated to the 3-part format, and for
backward compatibility with older Ollama response formats during a mixed rollout.

**Fallback behavior**: If `_parse_ollama_classify` returns `(None, None, 0.0)`, the
suggestion row is stored with `doc_type_suggestion=NULL` and `confidence=0`. The UI treats
`confidence < CLASSIFY_NEEDS_REVIEW_THRESHOLD` as "Needs Review" regardless of whether
doc_type is NULL.

---

### C3. `/organize/apply` applies both folder and doc_type

**Current behavior**: `/organize/apply` moves the article to the suggested folder by calling
the physical move logic and updating the `documents` table `filepath`.

**Helper extraction (required before C3 can be implemented)**:

`_route_doc_metadata` is a full HTTP handler — it cannot be called as an internal helper.
Its core logic (update frontmatter + re-run quality checker + update `documents` row) must be
extracted into a standalone helper function before `/organize/apply` can reuse it:

```python
def _update_doc_and_recheck(conn, filepath: str, doc_type: str | None = None,
                             folder: str | None = None) -> None:
    """Apply doc_type and/or folder to an article's frontmatter and DB row,
    then re-run the quality checker. Extracted from _route_doc_metadata."""
    # 1. Read current frontmatter from filepath
    # 2. If doc_type is not None: update `doc_type:` field in frontmatter, write file
    # 3. If folder is not None: update folder in DB (filepath already updated by move logic)
    # 4. UPDATE documents SET doc_type=? WHERE filepath=?  (if doc_type provided)
    # 5. Call _check_and_save_quality(conn, filepath) to refresh quality score
```

This helper is called from two places:
- `_route_doc_metadata` — refactored to delegate to `_update_doc_and_recheck`
- `/organize/apply` — calls after the folder move, passing `doc_type_suggestion` if non-NULL

**Change to `/organize/apply`**:

```python
if suggestion.get("doc_type_suggestion"):
    _update_doc_and_recheck(conn, filepath,
                            doc_type=suggestion["doc_type_suggestion"])
```

**Independence**: Folder and doc_type can be applied independently. The UI "Apply" button for
a suggestion applies both. A future "Apply folder only" or "Apply doc_type only" UI action
is not in scope for this spec but is not precluded by the implementation.

---

### C4. Uncertain articles — inline picker

**`CLASSIFY_NEEDS_REVIEW_THRESHOLD`**: Add as a named constant in `server.py`:

```python
CLASSIFY_NEEDS_REVIEW_THRESHOLD = 0.6
```

**Async endpoint behavior**: `POST /organize/classify` is an async endpoint — it returns HTTP
202 immediately (`{"status": "started", "queued": N}`) and runs classification in a background
thread. It does NOT return suggestion objects directly. The suggestion results are stored in
`folder_suggestions` and retrieved later by `GET /folders/suggestions`. The `needs_review`
field and `doc_type_suggestion` column must be added to the **`GET /folders/suggestions`
response**, not to the 202 body. The UI already polls `GET /folders/suggestions` to display
results — no change to the polling pattern is required.

**Updated `GET /folders/suggestions` response shape** — each row now includes:

```json
{
  "filepath":            "docs/articles/PYTHON_ASYNCIO.md",
  "folder_suggestion":   "python",
  "doc_type_suggestion": "python",
  "confidence":          0.42,
  "needs_review":        true,
  "current_folder":      "knowledge"
}
```

`needs_review` is computed when building the response: `confidence < CLASSIFY_NEEDS_REVIEW_THRESHOLD`.
The background thread stores `doc_type_suggestion` and `confidence` in `folder_suggestions`;
`needs_review` is derived at response-build time, not stored.

**UI — flagged rows**: In the organize/classify results table, rows with `needs_review=true`
display an inline combo picker for doc_type (populated from `/doc-types`) alongside the
folder suggestion. The picker is a `<select>` + free-text `<input>` combo following the same
pattern used in the article metadata panel (see Part D). The user can override the suggestion
before applying.

**Batch-apply behavior**: The "Apply All" batch action skips rows where `needs_review=true`.
These rows must be reviewed and applied individually. A counter ("3 items need review") is
shown above the batch button when any rows are flagged.

---

## 7. Part D — doc_type Picker in UI

All three article-editing surfaces (metadata panel, upload form, edit form) gain a `doc_type`
combo picker. The picker is a `<select>` pre-populated from `/doc-types` with a free-text
fallback `<input>` for custom values not yet in the list.

**Combo picker pattern** (reused across D1–D3):

```html
<label style="font-size:.78rem;font-weight:600;display:block;margin-bottom:4px">
    Doc type
</label>
<div style="display:flex;gap:6px;margin-bottom:10px">
    <select id="{context}DocTypeSelect" onchange="onDocTypeSelect(this, '{context}')"
        style="font-size:.8rem;padding:4px 6px;background:var(--bg);
        border:1px solid var(--border);color:var(--text);border-radius:4px;flex:1">
        <option value="">— select —</option>
        <!-- populated by loadDocTypes() -->
    </select>
    <input type="text" id="{context}DocTypeCustom" placeholder="or type custom"
        style="font-size:.8rem;padding:4px 8px;background:var(--bg);
        border:1px solid var(--border);color:var(--text);border-radius:4px;flex:1"
        oninput="onDocTypeCustomInput(this, '{context}')">
</div>
```

`{context}` is `metadata`, `upload`, or `edit` depending on the surface.

**JavaScript helpers**:

```javascript
function populateDocTypeSelect(selectEl, currentValue) {
    selectEl.innerHTML = '<option value="">— select —</option>';
    for (const dt of _docTypes) {
        const opt = document.createElement('option');
        opt.value = dt;
        opt.textContent = dt;
        if (dt === currentValue) opt.selected = true;
        selectEl.appendChild(opt);
    }
}

function onDocTypeSelect(sel, ctx) {
    if (sel.value) document.getElementById(ctx + 'DocTypeCustom').value = '';
}

function onDocTypeCustomInput(inp, ctx) {
    if (inp.value) document.getElementById(ctx + 'DocTypeSelect').value = '';
}

function getDocTypeValue(ctx) {
    return document.getElementById(ctx + 'DocTypeCustom').value.trim()
        || document.getElementById(ctx + 'DocTypeSelect').value
        || '';
}
```

`getDocTypeValue(ctx)` is called when building the request body for any save action.

---

### D1. Article metadata panel

**Location**: The article detail/edit panel in the Articles tab.

**Change**: Replace the existing plain `<span>` or read-only `doc_type` display with the
combo picker pattern above (context: `metadata`).

**Quality score refresh**: After the user saves a doc_type change via `PUT /doc-metadata`,
the quality score badge in the metadata panel must refresh inline. The existing
`refreshQualityScore(filepath)` call (or equivalent) handles this — it is already triggered
by `/doc-metadata` saves and requires no additional change.

---

### D2. Upload form

**Location**: The Upload Article page / modal in `ui.html`.

**Current state**: The `doc_type` field is a plain `<input type="text">` with no suggestions.

**Change**: Replace with the combo picker pattern (context: `upload`). Call
`populateDocTypeSelect()` on the upload form's doc_type select when the form is opened or
reset (same point where other selects are initialized).

**`tags` field**: Verify the upload form has a `tags` field that is clearly labelled. If it
exists but has no label, add one. No behavior change — tags are already saved correctly.

---

### D3. Article edit form

**Location**: The inline edit form that appears when editing an already-indexed article.

**Change**: Replace the `doc_type` text input (if present) with the combo picker (context:
`edit`). If the current edit form does not have a `doc_type` field at all, add it.

The `tags` field must also be editable inline. If it is already present and editable, no
change is needed. If it is read-only or absent, add an editable `<input>` for it alongside
the `doc_type` picker.

---

## 8. Part E — Language Card Defaults Updated

---

### E1. `DEFAULT_TOPIC_CARDS` in `server.py`

Update the default card definitions to include both `filter_types` and `filter_tags`:

| Tool name | filter_types | filter_tags |
|---|---|---|
| `search_al_language` | `["al"]` | `"al"` |
| `search_python` | `["python"]` | `"python"` |
| `search_csharp_dotnet` | `["csharp"]` | `"csharp"` |
| `search_maui` | `["maui"]` | `"maui"` |
| `search_dev_tools` | `["dev_tool"]` | `"mcp"` |
| `search_teachable_moments` | `["teachable_moment"]` | _(no change)_ |

Notes:
- `search_dev_tools` uses `filter_tags="mcp"` because existing dev tool articles are tagged
  `mcp` rather than `dev_tool`. The `filter_types=["dev_tool"]` handles newly classified
  articles; `filter_tags="mcp"` handles the existing corpus. Both together give full coverage
  via OR logic.
- `search_teachable_moments` already has `filter_types=["teachable_moment"]` and functions
  correctly. No change needed.

---

### E2. `_seed_default_cards` INSERT extended to include `filter_tags`

**Current behavior**: The INSERT statement in `_seed_default_cards` omits the `filter_tags`
column, so new installs silently drop the `filter_tags` value from `DEFAULT_TOPIC_CARDS`.

**Change**: Add `filter_tags` to the INSERT column list and VALUES placeholder.

The updated INSERT statement (illustrative):

```python
conn.execute(
    """INSERT OR IGNORE INTO topic_cards
       (display_name, tool_name, description, filter_types, filter_tags, filter_path)
       VALUES (?, ?, ?, ?, ?, ?)""",
    (card["display_name"], card["tool_name"], card["description"],
     json.dumps(card.get("filter_types") or []),
     card.get("filter_tags"),
     card.get("filter_path"))
)
```

**Migration for existing installs**: Existing installs already have the 6 default cards
seeded (with `filter_tags=NULL`). A separate migration must update them:

```python
def _migrate_language_card_filters() -> None:
    """Update language card filter_types and filter_tags for existing installs."""
    meta_key = 'migration_language_card_filters_v2'
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute(
                "SELECT value FROM meta WHERE key=?", (meta_key,)
            ).fetchone():
                return
            for card in DEFAULT_TOPIC_CARDS:
                if card.get("filter_tags") is None:
                    continue
                conn.execute(
                    """UPDATE topic_cards
                       SET filter_types=?, filter_tags=?
                       WHERE tool_name=? AND filter_types IS NULL""",
                    (json.dumps(card.get("filter_types") or []),
                     card.get("filter_tags"),
                     card["tool_name"])
                )
            conn.execute("INSERT OR IGNORE INTO meta VALUES (?, '1')", (meta_key,))
            _logger.info("Language card filter_types and filter_tags updated")
    except Exception as exc:
        _logger.warning(f"Language card filters migration failed: {exc}")
```

**Meta key**: `'migration_language_card_filters_v2'` (distinct from the prior
`'cards_filters_migrated_v1'` key which handled an earlier, different migration).

**`tool_name` column stores bare names (no `search_` prefix)**: The `topic_cards.tool_name`
DB column stores bare names such as `al_language`, `python`, `csharp_dotnet`, `maui`,
`dev_tools`, `teachable_moments`. The `search_` prefix is added by `_make_card_tool()` at
MCP registration time and does not appear in the DB. `DEFAULT_TOPIC_CARDS` must use these
same bare names so `card["tool_name"]` in the migration WHERE clause matches DB rows. Do NOT
use `search_al_language` — the migration silently no-ops if the prefix is present.

The E1 table above shows MCP tool names (user-facing) for human readability. The migration
uses `card["tool_name"]` from `DEFAULT_TOPIC_CARDS` — that dict must use the bare DB names.

**Condition `filter_types IS NULL`**: Only updates cards that have never had `filter_types`
set. Cards the user has manually configured are left untouched. Consequence: if a user
previously set `filter_types` manually on a language card, the new `filter_tags` is also not
populated by this migration — the card will have OR logic but incomplete tag coverage. This
is the intended behavior (user config is preserved) and need not be fixed automatically.

---

### E3. Suggest Cards + Refresh Description — no changes needed

These two features were fully implemented in a prior session. They remain as-is. This spec
does not modify `POST /cards/suggest-domains` or `PUT /cards/{id}/refresh-description`.

---

## 9. Migrations

### 9.1 Complete migration sequence

All migration functions run at startup in `main()` after `DB_PATH.exists()` passes:

```python
_ensure_topic_cards_table()
_seed_default_cards()
_migrate_card_filters()                   # existing (cards_filters_migrated_v1)
_migrate_language_card_filters()          # new (migration_language_card_filters_v2)
_migrate_folder_suggestions_doctype()     # new (migration_folder_suggestions_doctype_v1)
```

They also run inside `_run_initial_index()` (fresh installs) in the same order, after
`_ensure_topic_cards_table()` and `_seed_default_cards()`.

### 9.2 Migration guard keys summary

| Meta key | Written by | Purpose |
|---|---|---|
| `cards_filters_migrated_v1` | `_migrate_card_filters()` | Existing migration — unchanged |
| `migration_language_card_filters_v2` | `_migrate_language_card_filters()` | Updates language card filter_types + filter_tags on existing installs |
| `migration_folder_suggestions_doctype_v1` | `_migrate_folder_suggestions_doctype()` | Adds doc_type_suggestion column to folder_suggestions |

### 9.3 DB schema changes summary

| Table | Change |
|---|---|
| `folder_suggestions` | ADD COLUMN `doc_type_suggestion TEXT` (nullable) |
| `topic_cards` | No schema change; `filter_tags` column already exists |
| `documents` | No schema change; `doc_type` column already exists |
| `meta` | 2 new rows inserted by migrations |

### 9.4 Rollback

All migrations are guarded by meta keys and use `INSERT OR IGNORE` / `ALTER TABLE ... ADD COLUMN`
(idempotent operations). To roll back:

1. Delete the relevant meta key rows.
2. Restart the server — migration re-runs if meta key is absent.

For `doc_type_suggestion` column: SQLite does not support `DROP COLUMN` in older versions.
If the column must be removed, recreate the table without it (rare; the column is nullable
and has no impact on existing queries that do not reference it).

### 9.5 Thread safety

All migration functions use `INSERT OR IGNORE` and `ALTER TABLE ... ADD COLUMN`, both of
which are atomic at the SQLite level. Even if called from two threads simultaneously (e.g.,
`main()` and `_run_initial_index()`), SQLite's write serialization ensures exactly one
execution succeeds. The `_conn(load_vec=False)` helper manages connection lifecycle.

---

## 10. API Reference

### 10.1 New endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/doc-types` | None | Distinct doc_type values from DB merged with fallback list |

### 10.2 Modified endpoints

| Method | Path | Change |
|---|---|---|
| `POST` | `/cards` | Add `filter_tags` to field extraction and INSERT |
| `PUT` | `/cards/{id}` | Add `filter_tags` to field extraction and UPDATE |
| `PUT` | `/doc-metadata` | No change to endpoint; called by `/organize/apply` for doc_type application |
| `POST` | `/organize/classify` | Updated Ollama prompt (3-part); new `doc_type_suggestion` + `needs_review` fields in response |
| `POST` | `/organize/apply` | Apply `doc_type_suggestion` after folder move |

### 10.3 `GET /doc-types`

**Request**: `GET /doc-types` (no auth, no body)

**Success response** (HTTP 200):
```json
{
  "doc_types": [
    "al", "csharp", "dev_tool", "guide", "instruction",
    "knowledge", "maui", "pattern", "python", "teachable_moment"
  ]
}
```

**Error response** (HTTP 200 with fallback — endpoint never returns 4xx/5xx):
```json
{
  "doc_types": ["al", "csharp", "dev_tool", "guide", "instruction",
                "knowledge", "maui", "pattern", "python", "teachable_moment"]
}
```

The endpoint swallows DB errors and returns the fallback list. This ensures the UI always
has something to populate pickers with, even during startup or DB unavailability.

### 10.4 `POST /organize/classify` — updated response shape

Each suggestion object now includes two new fields:

```json
{
  "filepath":            "docs/articles/PYTHON_ASYNCIO.md",
  "title":               "Python Async/Await Patterns",
  "folder_suggestion":   "python",
  "doc_type_suggestion": "python",
  "confidence":          0.42,
  "needs_review":        true,
  "current_folder":      "knowledge"
}
```

Existing fields (`filepath`, `title`, `folder_suggestion`, `confidence`, `current_folder`)
are unchanged. The two new fields are additive — existing consumers that ignore unknown
fields continue to work.

### 10.5 Existing endpoints unchanged

- `GET /cards` — returns card list including existing `filter_tags` column (already present)
- `PUT /cards/{id}/refresh-description` — no change
- `POST /cards/suggest-domains` — no change
- All 5 built-in MCP tools — no change

---

## 11. UI Changes

### 11.1 Change inventory

| Location | Change | Part |
|---|---|---|
| Settings → Topic Cards — card table rows | Add `filter_tags` text input to create/edit form | B2 |
| Settings → Topic Cards — filter_types toggles | Load from `GET /doc-types` instead of hardcoded list | A5 |
| Articles tab — article metadata panel | Replace doc_type display with combo picker | D1 |
| Upload Article form | Replace doc_type text input with combo picker | D2 |
| Article edit form | Replace/add doc_type field with combo picker; ensure tags editable | D3 |
| Organize → Classify results table | Add doc_type_suggestion column + inline picker for needs_review rows | C4 |

### 11.2 Shared JavaScript functions to add or update

| Function | Purpose | Part |
|---|---|---|
| `loadDocTypes()` | Fetch `/doc-types`, populate `_docTypes` | A5 |
| `populateDocTypeSelect(el, val)` | Fill a `<select>` with `_docTypes` options | D1–D3 |
| `onDocTypeSelect(sel, ctx)` | Clear custom input when select changes | D1–D3 |
| `onDocTypeCustomInput(inp, ctx)` | Clear select when custom input changes | D1–D3 |
| `getDocTypeValue(ctx)` | Read effective doc_type from picker (custom > select) | D1–D3 |
| `saveCard()` | Add `filter_tags` to request body | B2 |
| `renderClassifyRow(row)` | Add `doc_type_suggestion` cell + inline picker if `needs_review` | C4 |
| `applyOrganizeSuggestion(filepath)` | Pass `doc_type_suggestion` to apply endpoint | C3 |

### 11.3 Load order

`loadDocTypes()` must be called during page initialization, after DOM is ready and before
any picker is rendered. Recommended placement: alongside `loadSuggestConfig()` or in the
main `init()` function that fires on `DOMContentLoaded`.

### 11.4 No new CSS framework

All new UI elements use the existing inline style pattern (`style="..."`) consistent with
the rest of `ui.html`. No new CSS classes, no new stylesheet imports.

---

## 12. Test Strategy

### 12.1 Unit tests — indexer and classification

| Test | Description |
|---|---|
| `test_classify_python_prefix` | File `PYTHON_ASYNCIO.md` → `doc_type=python` |
| `test_classify_al_prefix` | File `AL_TABLE_EXTENSIONS.md` → `doc_type=al` |
| `test_classify_csharp_prefix` | File `CSHARP_LINQ.md` → `doc_type=csharp` |
| `test_classify_maui_prefix` | File `MAUI_SHELL_NAV.md` → `doc_type=maui` |
| `test_classify_prefix_wins_over_folder` | `AL_FOO.md` in `csharp/` → `doc_type=al` |
| `test_classify_no_prefix_fallback` | File with no prefix in `docs/articles/` → `doc_type=knowledge` |
| `test_doctype_folder_mapping_complete` | All 9 doc_types have entries in `DOCTYPE_TO_FOLDER` |
| `test_valid_folders_includes_language_slugs` | `python/`, `al/`, `csharp/`, `maui/`, `dev-tools/` all in `VALID_FOLDERS` |

### 12.2 Unit tests — format checker

| Test | Description |
|---|---|
| `test_prefix_to_doctype_no_mismatch_al` | `AL_FOO.md` with `doc_type: al` → no `doc_type_mismatch` warning |
| `test_prefix_to_doctype_no_mismatch_python` | `PYTHON_FOO.md` with `doc_type: python` → no warning |
| `test_prefix_to_doctype_mismatch_detected` | `AL_FOO.md` with `doc_type: csharp` → `doc_type_mismatch` warning |
| `test_language_doctype_tier_c` | Language doc_type articles pass Tier C (no template check) |

### 12.3 Unit tests — filter_tags in `_make_card_tool`

| Test | Description |
|---|---|
| `test_filter_tags_matches_article` | Card with `filter_tags="al"`, article with `tags="al,bc"` → included |
| `test_filter_tags_no_match` | Card with `filter_tags="python"`, article with `tags="al"` → excluded |
| `test_filter_tags_or_filter_types_type_wins` | Both filters set; article matches `filter_types` but has no matching tag → included (OR logic) |
| `test_filter_tags_or_filter_types_tag_wins` | Both filters set; article has `tags="al"` but `doc_type="knowledge"` → included (tag-side OR rescues it) |
| `test_filter_tags_none_skipped` | Card with `filter_tags=None` → filter branch not applied |
| `test_filter_path_still_and` | `filter_path` applied as AND after tag/type OR filter |

### 12.4 API endpoint tests

| Test | Endpoint | Description |
|---|---|---|
| `test_get_doc_types_empty_db` | `GET /doc-types` | No documents indexed → returns fallback list |
| `test_get_doc_types_with_documents` | `GET /doc-types` | DB has `python`, `knowledge` → both in response |
| `test_get_doc_types_sorted` | `GET /doc-types` | Response is alphabetically sorted |
| `test_post_cards_with_filter_tags` | `POST /cards` | `filter_tags` in body → stored in DB |
| `test_put_cards_with_filter_tags` | `PUT /cards/{id}` | `filter_tags` updated correctly |
| `test_organize_classify_has_doctype` | `POST /organize/classify` | Response includes `doc_type_suggestion` + `needs_review` |
| `test_organize_classify_needs_review_low_conf` | `POST /organize/classify` | `confidence < 0.6` → `needs_review=true` |
| `test_organize_apply_sets_doctype` | `POST /organize/apply` | `doc_type_suggestion` applied to article frontmatter |

### 12.5 Migration tests

| Test | Description |
|---|---|
| `test_migrate_folder_suggestions_doctype_idempotent` | Run twice → column added once, meta key written once |
| `test_migrate_language_card_filters_updates_null_only` | Cards with existing `filter_types` are not overwritten |
| `test_migrate_language_card_filters_idempotent` | Run twice → second run is a no-op |

### 12.6 Manual UI smoke tests

1. Upload a new article named `AL_TEST_SPEC.md` — verify `doc_type=al` in metadata panel.
2. Open Settings → Topic Cards → create a new card — verify filter_types checkboxes load from
   `/doc-types` (inspect network tab to confirm the fetch).
3. Create a card with `filter_tags="python"` — save — reload — verify tag is displayed.
4. Search via a card with `filter_tags="al"` — verify AL articles appear even if `doc_type`
   is still `knowledge` on those articles.
5. Open Organize → Classify — verify suggestions include `doc_type_suggestion` column.
6. Classify a low-confidence article — verify inline combo picker appears in the row.
7. Apply a low-confidence row individually — verify doc_type updates in the metadata panel.
8. Open article metadata panel — verify doc_type combo picker is present and populated.
9. Open Upload form — verify doc_type is a combo picker, not a plain text input.

---

## 13. Effort Estimate

| Component | Estimate |
|---|---|
| **Part A — Language-Aware doc_types** | |
| A1: `_classify_doc_type()` prefix additions | 0.5h |
| A2: `DOCTYPE_TO_FOLDER` + `VALID_FOLDERS` extensions | 0.5h |
| A3: `_PREFIX_TO_DOCTYPE` in format_checker.py | 0.5h |
| A4: `GET /doc-types` endpoint | 1h |
| A5: Dynamic filter_types toggles from `/doc-types` | 1h |
| **Part B — filter_tags Wired Up** | |
| B1: `_make_card_tool()` filter_tags OR logic | 1h |
| B2: Card create/edit UI + endpoint field additions | 1.5h |
| **Part C — Ollama Co-Classification** | |
| C1: DB migration — `doc_type_suggestion` column | 0.5h |
| C2: Updated Ollama prompt + `_parse_ollama_classify()` | 1.5h |
| C3: `/organize/apply` applies doc_type via `/doc-metadata` | 1h |
| C4: Uncertain articles — inline picker + batch-apply skip | 1.5h |
| **Part D — doc_type Picker in UI** | |
| D1: Article metadata panel combo picker | 1h |
| D2: Upload form combo picker + tags label verify | 0.5h |
| D3: Article edit form combo picker + tags editable | 1h |
| **Part E — Language Card Defaults** | |
| E1: `DEFAULT_TOPIC_CARDS` filter_types + filter_tags updates | 0.5h |
| E2: `_seed_default_cards` INSERT + `_migrate_language_card_filters()` | 1h |
| **Tests** | |
| Unit + API + migration tests | 2h |
| Manual smoke testing + bug fixes | 1h |
| **Total** | **~18h** |

---

## Appendix — File Change Map

| File | Change |
|---|---|
| `knowledge-mcp-server/indexer.py` | A1: add language prefixes to `_classify_doc_type()` |
| `knowledge-mcp-server/folders.py` | A2: extend `DOCTYPE_TO_FOLDER` and `VALID_FOLDERS` |
| `knowledge-mcp-server/format_checker.py` | A3: extend `_PREFIX_TO_DOCTYPE` |
| `knowledge-mcp-server/server.py` | A4: `GET /doc-types`; B1: `_make_card_tool()`; B2: card endpoints; C1–C4: classify/apply; E1–E2: defaults + migration; `CLASSIFY_NEEDS_REVIEW_THRESHOLD` constant |
| `knowledge-mcp-server/ui.html` | A5: dynamic doc_types; B2: filter_tags input; C4: classify UI; D1–D3: combo pickers; JS helpers |
| `knowledge-mcp-server/tests/` | All new unit, API, and migration tests |
