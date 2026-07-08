# knowledge-mcp-server v1.8.0 — Editor & Quality of Life

**Version**: 1.0
**Date**: 2026-06-04
**Status**: Planned
**Priority**: High
**Estimated Effort**: ~38 hours
**Target Branch**: `feature/knowledge-mcp-v1.8.0-editor-qol`

---

## Key Features Summary

### Bugs Fixed (2)
1. **BUG-1** — Ghost article after edit: stale DOM state after save causes quality actions to break without rescanning
2. **BUG-2** — Ollama toggle labels unclear: both toggles say only "Enable"/"Disable" with no feature name context

### New Features (7)
1. **FEAT-1** — Save diff approval (always-on): preview changes before committing a save
2. **FEAT-2** — Progress bars for Scan All + Auto-Format All with live percentage
   - Auto-Format All now targets only articles below the quality threshold (quality_score IS NULL OR quality_score < threshold); already-passing articles are skipped
3. **FEAT-3** — Batch result summary after Scan All / Auto-Format All completes
4. **FEAT-4** — Article change history (last 10 saves per article, diff view)
5. **FEAT-5** — Line numbers in the full article editor (pure CSS/JS, no new dependencies)
6. **FEAT-6** — Quality tab redesign: score summary cards, score bars on article list, collapsible issue groups, inline context text

### DB Schema Changes (version bump justification)
- New column: `format_issues.context_text TEXT`
- New table: `article_history` + supporting index

### Files to Modify
- `knowledge-mcp-server/server.py` — progress globals, workers, history table/endpoints, context_text in checkers
- `knowledge-mcp-server/ui.html` — all frontend changes

---

## Overview

v1.8.0 is a quality-of-life and editor experience release. It does not change the core indexing, search, or embedding pipeline. The changes fall into three categories:

1. **Safety** (BUG-1, FEAT-1): prevent data loss / silent corruption from stale DOM after save and give users a diff preview before any write is committed.
2. **Observability** (FEAT-2, FEAT-3): show real progress and post-run summaries for long-running bulk operations that currently give no feedback.
3. **Editor depth** (FEAT-4, FEAT-5, FEAT-6, BUG-2): make the embedded article editor a capable first-class tool — history, line numbers, and a substantially richer quality display.

---

## Current State

### What Exists
- Article editor modal with fields panel and full-editor (textarea) toggle
- `POST /article-content` save endpoint with optional mdformat on upload
- Quality scan worker (`_quality_scan_all_worker`) with single `_QUALITY_SCAN_RUNNING` bool
- Auto-format worker (`_auto_format_all_worker`) with single `_AUTO_FORMAT_RUNNING` bool
- Existing `_index_progress` dict pattern `{phase, current, total, detail}` in `server.py`
- `#progressBar` in Status tab with full bar structure (width, phase, detail, pct sub-elements)
- `#formatPreviewModal` with Before/After/Diff tab rendering (used for format preview)
- `format_issues` table: `id, doc_id, check_type, severity, issue_code, line_no, description, ollama_suggestion, suggestion_applied, dismissed, checked_at, dismissed_at`
- Ollama panel with two separate toggle buttons ("Enable"/"Disable" only)
- `GET /quality-summary` returns scanning bool; `GET /auto-format-status` returns running bool
- Quality article list: flat list with score number, no bars, no grouping, no context text

### What's Missing
- `format_issues.context_text` column — not present, checking functions do not capture it
- `article_history` table — does not exist; no history tracking in save handler
- `_editOriginalContent` variable in `ui.html` — content not captured before user edits
- Progress counters for quality scan and auto-format workers
- Last-results accumulators for bulk operations
- Line number gutter in the full editor
- Score summary cards and score bars in Quality tab
- Collapsible issue grouping by `check_type`
- Clear feature-name labels on Ollama toggle buttons

---

## Database Requirements

### Schema Changes

All migrations run at startup via `CREATE TABLE IF NOT EXISTS` / `ALTER TABLE ... ADD COLUMN` guarded patterns.

#### 1. Add column: `format_issues.context_text`

```sql
-- Run at startup (SQLite allows ADD COLUMN safely)
ALTER TABLE format_issues ADD COLUMN context_text TEXT;
```

Guard in Python before executing:
```python
cols = [r[1] for r in db.execute("PRAGMA table_info(format_issues)").fetchall()]
if "context_text" not in cols:
    db.execute("ALTER TABLE format_issues ADD COLUMN context_text TEXT")
```

#### 2. New table: `article_history`

```sql
CREATE TABLE IF NOT EXISTS article_history (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_id         INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    changed_at     TEXT    NOT NULL DEFAULT (datetime('now','utc')),
    content_before TEXT    NOT NULL,
    content_after  TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_article_history_doc
    ON article_history (doc_id, changed_at DESC);
```

#### 3. Pruning rule (enforced after every insert)

```sql
DELETE FROM article_history
WHERE doc_id = ?
  AND id NOT IN (
      SELECT id FROM article_history
      WHERE doc_id = ?
      ORDER BY id DESC
      LIMIT 10
  );
```

### New Module-Level Globals (`server.py`)

Follow existing `_index_progress` dict pattern:

```python
_QUALITY_SCAN_PROGRESS: dict  = {"current": 0, "total": 0}
_AUTO_FORMAT_PROGRESS: dict   = {"current": 0, "total": 0}
_QUALITY_SCAN_LAST_RESULTS: list = []   # populated after each scan run
_AUTO_FORMAT_LAST_RESULTS: list  = []   # populated after each format run
_QUALITY_SCAN_RAN_AT: str | None = None    # ISO 8601 UTC timestamp of last completed scan
_AUTO_FORMAT_RAN_AT: str | None  = None    # ISO 8601 UTC timestamp of last completed auto-format
```

---

## BUG-1: Ghost Article After Edit (Stale DOM)

**Effort**: ~2 hours (frontend only)

### Root Cause

After `saveEditArticle()` calls `loadQualityArticles()`, the quality list re-renders. However, `_check_and_save_quality` in the backend deletes and re-inserts all `format_issues` rows for the saved document — generating new `id` values. Any expanded quality detail panels (`qDetail-*`) that were open before the save still reference the old issue IDs. Attempting to act on them (edit/dismiss/suggest) hits the server with stale IDs and gets "not found" errors.

The data on the server is always correct after save. Only the DOM is stale.

### Fix (frontend-only, `ui.html`)

**After `POST /article-content` resolves successfully in `saveEditArticle()`:**

1. Call `closeEditArticle()` (already exists — closes the edit modal).
2. Reset all expanded quality detail panel state:
   ```js
   // Close every open qDetail-* element
   document.querySelectorAll('[id^="qDetail-"]').forEach(el => {
       el.style.display = 'none';
   });
   // Clear any open-state tracking variable (e.g., _openQDetailId)
   _openQDetailId = null;
   ```
3. Call `loadQualityArticles()` — this already does a full list re-render (no incremental update path exists), so a clean render is guaranteed after the reset above.
4. After the list reloads, find the saved article's row by `doc_id` and briefly highlight it:

   The correct DOM attribute for quality article rows is `data-quality-doc`, not `data-doc-id`. Use:
   ```js
   const row = document.querySelector(`[data-quality-doc="${docId}"]`);
   if (row) {
     row.scrollIntoView({ behavior: 'smooth', block: 'center' });
     row.classList.add('highlight-flash');
     setTimeout(() => row.classList.remove('highlight-flash'), 1500);
   }
   ```
5. Add CSS for `.highlight-flash`: a brief yellow-to-transparent background transition.

**Optional hardening** — wrap quality action buttons in try/catch to show inline stale-data error:
```js
// If an action returns 404 / "not found":
showInlineError(issueEl, 'Data stale — <a href="#" onclick="loadQualityArticles()">Refresh</a>');
```
No backend changes required.

---

## BUG-2: Ollama Toggle Labels Unclear

**Effort**: ~1 hour (frontend only)

### Root Cause

Both Ollama feature toggles render their `<button>` element with only "Enable" or "Disable" as text. When both are visible simultaneously there is no persistent label identifying which toggle controls which feature.

### Fix (frontend-only, `ui.html`)

**In `_renderQueryExpansionRow()` and the AI Suggestions section rendering:**

Change button text from:
- `"Enable"` → `"Query Expansion: OFF — Enable"` (when disabled)
- `"Disable"` → `"Query Expansion: ON — Disable"` (when enabled)

And for AI Suggestions:
- `"Enable"` → `"AI Suggestions: OFF — Enable"`
- `"Disable"` → `"AI Suggestions: ON — Disable"`

Add a persistent `<h4>` sub-heading above each toggle section that is always visible regardless of state:
```html
<h4 class="ollama-section-label">Query Expansion</h4>
<!-- toggle button here -->

<h4 class="ollama-section-label">AI Suggestions (Quality Issues)</h4>
<!-- toggle button here -->
```

Routes remain unchanged: `POST /search/expansion-enabled` and `POST /cards/suggest-enabled`.

---

## FEAT-1: Save Diff Approval (Always-On)

**Effort**: ~5 hours (frontend only)

### Overview

Currently `saveEditArticle()` fires a `POST` immediately on click with no preview. This feature always shows a unified diff before committing the write. If there are no changes, the POST is suppressed entirely.

### Frontend Changes (`ui.html`)

#### 1. Capture original content

Add module-level variable:
```js
let _editOriginalContent = '';
```

Set it when content is loaded in `toggleFullEditor()` (currently loads lazily when textarea is blank):
```js
// After fetching/setting textarea.value:
_editOriginalContent = textarea.value;
```

If the content fetch fails (HTTP error or network failure), set `_editOriginalContent = ''` and disable the "Preview & Save" button (set `disabled = true`, show tooltip "Content failed to load — cannot preview changes"). The button remains disabled until the user re-triggers the load (re-toggles the editor) and a successful response sets a non-empty `_editOriginalContent`.

Also set it when the edit modal opens in fields mode and content is available.

#### 2. Change button label

In the full editor panel, rename the save button from "Save" to "Preview & Save".

#### 3. Save button handler — new flow

```
User clicks "Preview & Save"
    │
    ├─ Compute diff: _editOriginalContent vs textarea.value
    │
    ├─ No changes? → Show toast "No changes to save" → return (no POST)
    │
    └─ Changes exist? → Open #formatPreviewModal in "save preview" mode
           │
           ├─ Title: "Review Changes — [Article Title]"
           ├─ Tabs: Diff (default) / Before / After
           ├─ Note banner if auto-format on: "Auto-format will also apply on save"
           ├─ Button: "Approve & Save" → fires existing POST /article-content
           └─ Button: "Cancel" → close modal, editor stays open with edits intact
```

#### 4. Client-side diff function

Implement `_computeUnifiedDiff(before, after)` in pure JS (no external libraries):
- Split both strings by `\n`
- Run a simplified Myers LCS line diff
- Output: array of `{type: '+' | '-' | ' ', text: string}` objects
- Reuse the existing diff renderer (colored `+`/`-`/` ` prefixed spans) already used by the format preview modal

The diff function must handle:
- Empty `before` (new article edge case — treat all lines as `+`)
- Empty `after` (content cleared — treat all lines as `-`)
- Large articles: limit display to first 500 diff lines with "… N more lines" footer; full content still POSTed

#### 5. Reuse `#formatPreviewModal`

The modal already supports Before/After/Diff tabs and a title. Add a mode flag:
```js
let _formatPreviewMode = 'format' | 'save';
```

When `_formatPreviewMode === 'save'`:
- Render diff/before/after from `_editOriginalContent` and current textarea value
- Show "Approve & Save" + "Cancel" in the footer instead of "Apply Format"
- On "Approve & Save": close modal, execute the POST, then run the existing post-save flow (BUG-1 fix applies here too)

**Mode isolation (`_formatPreviewMode`):**
Add a module-level JS variable `let _formatPreviewMode = 'format' | 'save'` (default `'format'`). Set to `'save'` when opening from the save-diff flow, `'format'` for all existing format-preview flows.

`closeFormatPreview()` must check `_formatPreviewMode`: if `'save'`, do NOT call `closeEditArticle()` — only close the modal and restore focus to the editor textarea. If `'format'`, behave as today.

`applyFormatDoc()` must check `_formatPreviewMode`: if `'save'`, call the existing `saveEditArticle()` POST flow. If `'format'`, call the existing format-apply flow.

`previewFormatDoc()` (called from quality issue fix buttons) always sets `_formatPreviewMode = 'format'` before opening the modal. This prevents cross-mode interference.

#### 6. Backend — no changes

`POST /article-content` is unchanged. The diff approval is entirely client-side gatekeeping before the POST fires.

### User Flow

```
┌─────────────────────────────────────────────────────┐
│ 1. USER EDITS ARTICLE IN FULL EDITOR                │
│    Textarea loaded — _editOriginalContent captured  │
└─────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────┐
│ 2. USER CLICKS "Preview & Save"                     │
│    Client computes diff (pure JS LCS)               │
└─────────────────────────────────────────────────────┘
                         ↓
           ┌─────────────┴─────────────┐
           │ No changes               │ Changes exist
           ↓                          ↓
  Toast: "No changes        #formatPreviewModal opens
   to save" (no POST)       Title: "Review Changes"
                            Tabs: Diff / Before / After
                                         ↓
                          ┌──────────────┴──────────────┐
                          │ Cancel                      │ Approve & Save
                          ↓                             ↓
                   Modal closes              POST /article-content
                   Editor stays open        BUG-1 cleanup + list refresh
```

---

## FEAT-2: Progress Bars for Scan All + Auto-Format All

**Effort**: ~4 hours (backend 2h + frontend 2h)

### Backend Changes (`server.py`)

#### Worker updates

**`_quality_scan_all_worker`:**
```python
global _QUALITY_SCAN_PROGRESS
_QUALITY_SCAN_PROGRESS = {"current": 0, "total": 0}
try:
    rows = db.execute("SELECT id FROM documents").fetchall()
    _QUALITY_SCAN_PROGRESS["total"] = len(rows)
    for i, row in enumerate(rows):
        # ... existing per-doc scan logic ...
        _QUALITY_SCAN_PROGRESS["current"] = i + 1
finally:
    _QUALITY_SCAN_RUNNING = False
    # Reset in-place (not via reassignment) to avoid stale references in the HTTP handler:
    _QUALITY_SCAN_PROGRESS.update({"current": 0, "total": 0})
    _AUTO_FORMAT_PROGRESS.update({"current": 0, "total": 0})
```

> Do NOT reassign the dict with `=` — the HTTP handler holds a reference to the original dict object and rebinding the name in the worker will not update what the handler sees.

**`_auto_format_all_worker`:** Same pattern using `_AUTO_FORMAT_PROGRESS` (only reset `_AUTO_FORMAT_PROGRESS` in its own `finally`).

#### Endpoint changes

`GET /quality-summary` — add to existing response JSON:
```json
{
  "scanning": true,
  "scan_current": 7,
  "scan_total": 23,
  ...existing fields...
}
```

`GET /auto-format-status` — extend from `{"running": bool}` to:
```json
{
  "running": true,
  "current": 4,
  "total": 23
}
```

### Frontend Changes (`ui.html`)

#### Quality tab — below "Scan All" button

Add a `<progress>` element (hidden by default):
```html
<div id="scanProgressWrap" style="display:none;margin-top:8px;">
  <progress id="scanProgressBar" value="0" max="100" style="width:100%"></progress>
  <span id="scanProgressLabel" style="font-size:.8rem;color:var(--muted)">0 / 0</span>
</div>
```

When the existing quality-summary poll detects `scanning: true`:
- Show `#scanProgressWrap`
- Set `scanProgressBar.value = scan_current`, `scanProgressBar.max = scan_total`
- Update label: `"${scan_current} / ${scan_total}"`

When `scanning` goes `false`: hide the bar, trigger FEAT-3 summary fetch.

#### Auto-Format section — same pattern

Add `<div id="formatProgressWrap">` below the Auto-Format All button.
Driven by `GET /auto-format-status` poll (already exists) — extend to read `current`/`total`.

---

## FEAT-3: Batch Result Summary (Auto-Format + Scan)

**Effort**: ~4 hours (backend 2h + frontend 2h)

### Backend Changes (`server.py`)

#### Result accumulators

Workers populate before `finally`:

**`_quality_scan_all_worker`:**
```python
_QUALITY_SCAN_LAST_RESULTS = [
    {
        "doc_id": row["id"],
        "title": row["title"],
        "score_before": score_before,
        "score_after": score_after,
        "changed": score_before != score_after
    }
    for row in processed_rows
]
_QUALITY_SCAN_RAN_AT = datetime.utcnow().isoformat() + "Z"
```

**`_auto_format_all_worker`:**
```python
_AUTO_FORMAT_LAST_RESULTS = [
    {"doc_id": doc_id, "title": title, "filepath": filepath}
    for doc_id, title, filepath in reformatted_docs
]
_AUTO_FORMAT_RAN_AT = datetime.utcnow().isoformat() + "Z"
```

#### New endpoints (no auth required — read-only aggregates)

```
GET /quality-scan-last-results
Response: {
  "results": [{"doc_id", "title", "score_before", "score_after", "changed"}],
  "ran_at": "2026-06-04T12:00:00Z" | null
}

GET /auto-format-last-results
Response: {
  "results": [{"doc_id", "title", "filepath"}],
  "ran_at": "2026-06-04T12:00:00Z" | null
}
```

### Frontend Changes (`ui.html`)

After scan or auto-format poll detects the worker has stopped (transition from `running: true` to `false`):

1. Fetch the relevant last-results endpoint.
2. Render a collapsible `<details>` summary panel below the progress bar area.

**Auto-format summary example:**
```html
<details id="autoFormatSummary">
  <summary>Auto-format complete: 7 of 23 articles reformatted.</summary>
  <table>
    <thead><tr><th>Title</th><th>Path</th></tr></thead>
    <tbody><!-- one row per result --></tbody>
  </table>
</details>
```

**Quality scan summary example:**
```html
<details id="scanSummary">
  <summary>Scan complete: 12 articles changed score.</summary>
  <table>
    <thead><tr><th>Title</th><th>Before</th><th>After</th></tr></thead>
    <tbody><!-- rows where changed: true --></tbody>
  </table>
</details>
```

The `<details>` panel replaces its previous content on each new run. It persists until the next run starts.

### Auto-Format Scope Filter (FEAT-3 / FEAT-2 sub-requirement)

**User request:** Auto-format should only format articles that are below the quality threshold, not ALL articles.

#### Backend change — `_auto_format_all_worker` query filter

Instead of fetching all `.md` documents, the worker reads the configured threshold and filters to documents that need improvement:

```python
# Fetch threshold
threshold = int(conn.execute(
    "SELECT value FROM meta WHERE key='quality_threshold'"
).fetchone()["value"] or 70)

rows = conn.execute(
    "SELECT id, filepath, filename, title, content, doc_type, tags, date_added, quality_score "
    "FROM documents "
    "WHERE LOWER(filepath) LIKE '%.md' "
    "AND filepath NOT LIKE '_uploaded/%' "
    "AND (quality_score IS NULL OR quality_score < ?)",
    (threshold,)
).fetchall()
```

#### `POST /auto-format-all` response — `queued` count

The `queued` field in the 202 response must reflect the filtered count (below-threshold `.md` documents only), not the total `.md` count.

**Concrete implementation for `queued` count in `POST /auto-format-all`:**
Do NOT modify the existing `_count_md()` helper (which is used by other callers). Instead, in `_route_auto_format_all`, compute the filtered count inline before launching the worker:
```python
threshold = int(conn.execute(
    "SELECT value FROM meta WHERE key='quality_threshold'"
).fetchone()["value"] or 70)
count = conn.execute(
    "SELECT COUNT(*) FROM documents "
    "WHERE LOWER(filepath) LIKE '%.md' "
    "AND filepath NOT LIKE '_uploaded/%' "
    "AND (quality_score IS NULL OR quality_score < ?)",
    (threshold,)
).fetchone()[0]
```
Return `{"queued": count, "status": "running"}` in the 202 response.

#### Frontend change — button label/tooltip

Add a `<span>` with muted helper text directly below the Auto-Format All button:

```html
<span style="font-size:.75rem;color:var(--muted)">Only targets articles below threshold</span>
```

The button tooltip (if present) should also read: "Formats .md articles below the quality threshold."

#### Rationale

Auto-format rewrites file content on disk. Applying it to articles that already meet or exceed the quality threshold risks disrupting content the user has carefully crafted. Below-threshold articles have already been identified as needing improvement and are the correct target population.

---

## FEAT-4: Article Change History

**Effort**: ~6 hours (backend 3h + frontend 3h)

### Backend Changes (`server.py`)

#### DB setup (at startup — see DB Requirements section above)

Table `article_history` and its index are created with `IF NOT EXISTS` guards.

#### Write history on save

In `_write_and_check()` (called inside `asyncio.to_thread` from `_route_article_content_post`), before overwriting the file/DB content:

```python
# 1. Read current content from DB
current_row = db.execute(
    "SELECT content FROM documents WHERE id = ?", (doc_id,)
).fetchone()
content_before = current_row["content"] if current_row else ""

# 2. Insert history row
db.execute(
    """INSERT INTO article_history (doc_id, content_before, content_after)
       VALUES (?, ?, ?)""",
    (doc_id, content_before, new_content)
)

# 3. Prune to last 10 per doc
db.execute(
    """DELETE FROM article_history
       WHERE doc_id = ?
         AND id NOT IN (
             SELECT id FROM article_history
             WHERE doc_id = ?
             ORDER BY id DESC LIMIT 10
         )""",
    (doc_id, doc_id)
)
db.commit()
```

History insert happens BEFORE the file write so that `content_before` reflects the true prior state.

> **Scope note:** History is recorded only in `_write_and_check()` (the shared write path called from `POST /article-content`). The three fields-mode save routes do not pass through `_write_and_check()` and are out of scope for v1.8.0 history tracking.

#### New endpoints

```
GET /article-history?doc_id=<id>
  No auth required.
  Returns last 10 entries (newest first), diff stats only:
  [
    {
      "id": 42,
      "changed_at": "2026-06-04T11:30:00",
      "diff_lines_added": 3,
      "diff_lines_removed": 1
    },
    ...
  ]
  Diff stats computed server-side by line-splitting before/after and counting.

GET /article-history/<hid>
  No auth required.
  Returns full entry for one history ID:
  {
    "id": 42,
    "changed_at": "2026-06-04T11:30:00",
    "content_before": "...",
    "content_after": "..."
  }
```

Diff stats computation (server-side, used for list view):
```python
def _diff_stats(before: str, after: str) -> tuple[int, int]:
    before_lines = set(before.splitlines())
    after_lines  = set(after.splitlines())
    added   = len([l for l in after.splitlines() if l not in before_lines])
    removed = len([l for l in before.splitlines() if l not in after_lines])
    return added, removed
```
Note: this is a fast approximation (set-based), not a true LCS diff. Sufficient for the summary display.

### Frontend Changes (`ui.html`)

#### History tab in edit modal

In the article edit modal header (where "Fields" / "Editor" toggle exists), add a "History" button:
```html
<button onclick="_showArticleHistory()" id="btnArticleHistory">History</button>
```

`_showArticleHistory()`:
1. Fetches `GET /article-history?doc_id=<_editArticleDocId>`
2. Renders a side panel or sub-section within the edit modal:
   - Heading: "Last 10 Changes"
   - List: each entry shows `changed_at` (formatted as local datetime) + `+N / -N lines`
   - Each row is clickable
3. On row click: fetch `GET /article-history/<hid>`, then open `#formatPreviewModal` in read-only diff mode:
   - Title: "History — [Article Title] — [changed_at]"
   - Tabs: Diff / Before / After
   - Footer: "Close" button only (no Apply/Save)
   - Diff rendered using existing diff renderer with `content_before` and `content_after`

No restore functionality in v1.8.0 (out of scope — see Future Enhancements).

---

## FEAT-5: Line Numbers in Full Editor

**Effort**: ~3 hours (frontend only, no new dependencies)

### Overview

The full editor textarea (`#editArticleContent`) currently has no line-number gutter. This feature adds a synchronized line-number column using pure CSS + JS — no CodeMirror, no external library, no new `<script>` tags.

### Frontend Changes (`ui.html`)

#### Layout change

`#editArticleEditorPanel` currently wraps only the textarea. Change to flex-row:
```css
#editArticleEditorPanel {
    display: flex;
    flex-direction: row;
    gap: 0;
    overflow: hidden;   /* clip the gutter overflow */
}
```

#### New gutter element

Insert before `#editArticleContent` inside `#editArticleEditorPanel`:
```html
<div id="editLineNumbers"
     aria-hidden="true"
     style="
       font-family: monospace;
       font-size: .82rem;
       line-height: 1.5;          /* must match textarea line-height */
       overflow: hidden;
       user-select: none;
       pointer-events: none;
       color: var(--muted);
       text-align: right;
       padding: 8px 8px 8px 4px;
       min-width: 36px;
       flex-shrink: 0;
       border-right: 1px solid var(--border);
       background: var(--surface-alt, #f7f7f7);
     ">
</div>
```

The textarea retains `flex: 1; overflow-y: auto;` so it fills remaining width.

#### JS: line number renderer

```js
let _lineNumberDebounce = null;

function _updateLineNumbers() {
    const ta  = document.getElementById('editArticleContent');
    const gut = document.getElementById('editLineNumbers');
    if (!ta || !gut) return;
    const count = (ta.value.match(/\n/g) || []).length + 1;
    let html = '';
    for (let i = 1; i <= count; i++) {
        html += `<div>${i}</div>`;
    }
    gut.innerHTML = html;
    gut.scrollTop = ta.scrollTop;   // sync scroll position
}

function _scheduleLineNumberUpdate() {
    clearTimeout(_lineNumberDebounce);
    _lineNumberDebounce = setTimeout(_updateLineNumbers, 50);
}
```

#### Event wiring

Attach in the existing code that initializes the full editor (after `toggleFullEditor()` sets textarea value):
```js
const ta = document.getElementById('editArticleContent');
ta.addEventListener('input',  _scheduleLineNumberUpdate);
ta.addEventListener('scroll', () => {
    const gut = document.getElementById('editLineNumbers');
    if (gut) gut.scrollTop = ta.scrollTop;
});
// Initial render after content load:
_updateLineNumbers();
```

#### Edge cases
- Empty textarea (0 lines): render "1" (one empty line).
- Very large articles (5000+ lines): `innerHTML` rebuild on every keystroke is acceptable at this size; if profiling shows jank, debounce can be increased to 100ms.
- Gutter must not affect textarea `value` or form submission.

---

## FEAT-6: Quality Tab Redesign

**Effort**: ~8 hours (backend 3h context_text + frontend 5h redesign)

This feature covers four pain points selected by the user: score summary cards, score bars on article rows, collapsible issue groups, and inline context text.

### A. Score Summary Cards

**At the top of the Quality tab**, above the article list, add a horizontal card strip:

```html
<div id="qualitySummaryCards" class="summary-card-row">
  <div class="summary-card">
    <span class="card-value" id="qCardTotal">—</span>
    <span class="card-label">Articles Scanned</span>
  </div>
  <div class="summary-card" id="qCardAvgWrap">
    <span class="card-value" id="qCardAvg">—</span>
    <span class="card-label">Avg Score</span>
  </div>
  <div class="summary-card summary-card-error">
    <span class="card-value" id="qCardErrors">—</span>
    <span class="card-label">Errors</span>
  </div>
  <div class="summary-card summary-card-warn">
    <span class="card-value" id="qCardWarnings">—</span>
    <span class="card-label">Warnings</span>
  </div>
  <div class="summary-card summary-card-info">
    <span class="card-value" id="qCardInfo">—</span>
    <span class="card-label">Info</span>
  </div>
</div>
```

Populated from `GET /quality-summary` (existing endpoint). Add aggregate issue counts to that endpoint's response:
```json
{
  "error_count": 14,
  "warning_count": 31,
  "info_count": 8,
  ...existing fields...
}
```
Server computes these with:
```sql
SELECT severity, COUNT(*) FROM format_issues
WHERE dismissed = 0
GROUP BY severity
```

Average score computed client-side from the article list data already fetched.
Avg score chip: green if `avg >= threshold`, red if below.

### B. Article List Score Bars

Replace the plain score number with a mini bar + badge. Each article row:

```html
<div class="quality-article-row" data-quality-doc="123">
  <span class="q-status-dot q-dot-pass"></span>  <!-- or q-dot-fail -->
  <span class="q-title">Article Title</span>
  <div class="q-score-bar-wrap">
    <div class="q-score-bar" style="width:72%;background:var(--green)"></div>
  </div>
  <span class="q-score-label">72</span>
  <span class="q-issue-badge">3 errors · 2 warnings</span>
</div>
```

CSS:
```css
.q-score-bar-wrap { width: 80px; height: 8px; background: var(--border); border-radius: 4px; display:inline-block; }
.q-score-bar      { height: 8px; border-radius: 4px; transition: width .3s; }
.q-dot-pass       { background: var(--green); }
.q-dot-fail       { background: var(--red);   }
.q-status-dot     { width: 8px; height: 8px; border-radius: 50%; display:inline-block; margin-right: 6px; }
```

Score color thresholds (follow existing threshold value from `GET /quality-summary`):
- `score >= threshold` → green bar, green dot
- `score < threshold` → red bar, red dot

### C. Collapsible Issue Groups

Issues within each article's expanded panel are currently a flat list. Group by `check_type` (`structural`, `metadata`, `format`, `template`).

Each group rendered as:
```html
<details class="issue-group" open>
  <summary class="issue-group-header">
    Structural <span class="issue-group-count">2</span>
  </summary>
  <div class="issue-list">
    <!-- individual issue rows -->
  </div>
</details>
```

Groups default to `open`. User can collapse individually. Group headers show count of non-dismissed issues.
Groups with zero non-dismissed issues: render collapsed and visually muted.
Group order: `structural` → `metadata` → `format` → `template` → any unknown.

### D. Inline Context Text

#### Backend — add context_text to checkers (`server.py`)

The individual check functions (called from `_check_and_save_quality`) currently insert into `format_issues` without `context_text`. For each check that identifies a `line_no`, extract that line (and optionally 1 line above/below) from the article content and pass it to the insert:

```python
def _extract_context(content: str, line_no: int, radius: int = 1) -> str:
    lines = content.splitlines()
    start = max(0, line_no - 1 - radius)
    end   = min(len(lines), line_no + radius)
    return "\n".join(lines[start:end])
```

Pass `context_text=_extract_context(content, line_no)` into every `INSERT INTO format_issues` call.
For issues without a specific `line_no` (document-level checks), `context_text` is `NULL`.

The `ALTER TABLE` migration (see DB Requirements) adds the column; existing rows keep `NULL`.

**Backend: update `GET /format-issues` SELECT**
The format-issues route (`_route_format_issues`) currently selects: `id, check_type, severity, issue_code, line_no, description, ollama_suggestion, suggestion_applied, dismissed`. After the `ALTER TABLE` migration adds `context_text`, update this SELECT to include `context_text`:
```sql
SELECT id, check_type, severity, issue_code, line_no, description,
       ollama_suggestion, suggestion_applied, dismissed, context_text
FROM format_issues WHERE doc_id = ? AND dismissed = 0
ORDER BY severity DESC, id ASC
```
This is a required step — if omitted, the `context_text` column will be populated in the DB but never sent to the frontend.

#### Frontend — render context text

Below each issue's description line, if `context_text` is non-null:
```html
<pre class="issue-context">{{ context_text }}</pre>
```

CSS:
```css
.issue-context {
    font-size: .78rem;
    background: var(--surface-alt, #f4f4f4);
    border-left: 3px solid var(--border);
    padding: 4px 8px;
    margin: 4px 0 0 0;
    white-space: pre-wrap;
    word-break: break-word;
    color: var(--muted);
}
```

`GET /quality-articles` (or whichever endpoint returns issue detail) must include `context_text` in each issue object. Verify the SQL SELECT includes the new column.

---

## Implementation Plan

### Phase 1 — Bug Fixes (unblock users immediately)

| # | Task | File | Est |
|---|------|------|-----|
| 1.1 | BUG-1: DOM reset + highlight after save | `ui.html` | 2h |
| 1.2 | BUG-2: Ollama toggle label text + h4 headings | `ui.html` | 1h |

### Phase 2 — DB Migrations + Backend Plumbing

| # | Task | File | Est |
|---|------|------|-----|
| 2.1 | Startup: `ALTER TABLE format_issues ADD COLUMN context_text` guard | `server.py` | 0.5h |
| 2.2 | Startup: `CREATE TABLE IF NOT EXISTS article_history` + index | `server.py` | 0.5h |
| 2.3 | Add `_QUALITY_SCAN_PROGRESS`, `_AUTO_FORMAT_PROGRESS` globals; wire into workers | `server.py` | 1h |
| 2.4 | Add `_QUALITY_SCAN_LAST_RESULTS`, `_AUTO_FORMAT_LAST_RESULTS` globals; populate in workers | `server.py` | 1h |
| 2.5 | Extend `GET /quality-summary` + `GET /auto-format-status` with progress fields | `server.py` | 0.5h |
| 2.6 | Add `GET /quality-scan-last-results` + `GET /auto-format-last-results` | `server.py` | 0.5h |
| 2.7 | History write in `_write_and_check()` + prune logic | `server.py` | 1h |
| 2.8 | Add `GET /article-history` + `GET /article-history/<hid>` endpoints | `server.py` | 1h |
| 2.9 | Add `context_text` to all checker `INSERT` calls; add `_extract_context()` helper | `server.py` | 2h |
| 2.10 | Add aggregate issue counts (`error_count`, `warning_count`, `info_count`) to `GET /quality-summary` | `server.py` | 0.5h |

### Phase 3 — Frontend Features

| # | Task | File | Est |
|---|------|------|-----|
| 3.1 | `_editOriginalContent` capture + "Preview & Save" button label | `ui.html` | 0.5h |
| 3.2 | `_computeUnifiedDiff()` pure-JS LCS implementation | `ui.html` | 2h |
| 3.3 | Reuse `#formatPreviewModal` for save-preview mode (mode flag + footer swap) | `ui.html` | 1.5h |
| 3.4 | "No changes to save" toast path + `_formatPreviewMode` wiring | `ui.html` | 0.5h |
| 3.5 | Progress bar elements for scan + auto-format; poll integration | `ui.html` | 1.5h |
| 3.6 | Batch summary `<details>` panels for scan + auto-format | `ui.html` | 1.5h |
| 3.7 | History button in edit modal + `_showArticleHistory()` list panel | `ui.html` | 1.5h |
| 3.8 | History diff view in `#formatPreviewModal` read-only mode | `ui.html` | 1h |
| 3.9 | Line number gutter: HTML + CSS + `_updateLineNumbers()` + event wiring | `ui.html` | 2h |
| 3.10 | Quality tab: score summary cards HTML + CSS + data binding | `ui.html` | 1.5h |
| 3.11 | Quality tab: score bar + status dot + issue badge on article rows | `ui.html` | 1.5h |
| 3.12 | Quality tab: collapsible `<details>` issue groups by `check_type` | `ui.html` | 1.5h |
| 3.13 | Quality tab: `context_text` `<pre>` render in issue rows | `ui.html` | 0.5h |

### Phase 4 — Integration Testing

| # | Task | Est |
|---|------|-----|
| 4.1 | Full save-diff flow (edit → preview → approve → refresh) | 1h |
| 4.2 | Ghost article regression: save → all quality actions work without rescan | 0.5h |
| 4.3 | Scan All progress bar + summary on small + large corpus | 0.5h |
| 4.4 | Auto-Format All progress bar + summary | 0.5h |
| 4.5 | History: 11 saves → only 10 retained; diff view shows correct before/after | 0.5h |
| 4.6 | Line numbers scroll sync (long article, keyboard nav) | 0.5h |
| 4.7 | Quality tab cards + bars + groups + context text with mixed issue types | 0.5h |
| 4.8 | Ollama toggle labels correct in both enabled and disabled states | 0.25h |

---

## Testing Checklist

### Unit / Isolated Tests

- [ ] `_computeUnifiedDiff('')` vs `after` → all `+` lines
- [ ] `_computeUnifiedDiff(before, '')` → all `-` lines
- [ ] `_computeUnifiedDiff(x, x)` → empty diff (no POST triggered)
- [ ] `_extract_context(content, line_no, radius=1)` — start/end boundary clamping
- [ ] `_diff_stats(before, after)` — correct added/removed counts
- [ ] History prune: insert 11 rows for same `doc_id`, verify only 10 remain after prune SQL

### Integration Tests

- [ ] `POST /article-content` → `article_history` row inserted with correct `content_before`
- [ ] `GET /article-history?doc_id=X` returns max 10 entries, newest first
- [ ] `GET /article-history/<hid>` returns full `content_before` + `content_after`
- [ ] `GET /quality-summary` includes `scan_current`, `scan_total`, `error_count`, `warning_count`, `info_count`
- [ ] `GET /auto-format-status` includes `current`, `total`
- [ ] `GET /quality-scan-last-results` returns `[]` before first scan, populated after
- [ ] `GET /auto-format-last-results` returns `[]` before first run, populated after
- [ ] `format_issues` rows include `context_text` after quality scan on an article with line-specific issues
- [ ] `ALTER TABLE` guard: running startup twice does not error if column already exists

### Manual Testing

- [ ] Edit article → "Preview & Save" → diff modal shows correct diff
- [ ] Edit article → make no changes → toast "No changes to save", no POST fired
- [ ] Edit article → approve → quality list refreshes, all actions (edit/dismiss/suggest) work without rescan
- [ ] Run "Scan All" → progress bar appears → reaches 100% → summary panel shows
- [ ] Run "Auto-Format All" → same progress + summary
- [ ] History button shows last 10 saves; click entry → diff view with before/after
- [ ] Full editor: line numbers appear, gutter scrolls in sync with textarea
- [ ] Quality tab: summary cards update after scan; score bars colored correctly
- [ ] Quality tab: issues collapsed by group; group with 0 issues is muted/collapsed
- [ ] Context text appears below issue description where available
- [ ] Ollama panel: both section headings visible; button text includes feature name + state

### Security Testing

- [ ] History endpoints are read-only (GET only); verify no mutation possible
- [ ] `doc_id` and `hid` path parameters validated as integers; reject non-numeric input
- [ ] `context_text` rendered via `textContent` (not `innerHTML`) to prevent XSS from article content

---

## Acceptance Criteria

### AC-1: Ghost Article Fix
- After saving an article, every quality action (dismiss, edit, AI suggest) works immediately without a manual rescan.
- The saved article's row is highlighted briefly in the quality list after refresh.

### AC-2: Ollama Label Clarity
- Both Ollama toggle buttons show the feature name and current state in their text at all times.
- Each toggle section has a persistent `<h4>` heading regardless of enabled/disabled state.

### AC-3: Save Diff Approval
- Clicking "Preview & Save" with unchanged content shows toast "No changes to save" and does not POST.
- Clicking "Preview & Save" with changes opens the diff modal showing a correct unified diff.
- "Cancel" in the modal returns the editor to the unsaved state without data loss.
- "Approve & Save" fires the POST and completes the save flow (including BUG-1 refresh).

### AC-4: Progress Bars
- While Scan All is running, a progress bar is visible with `current / total` label updating every poll cycle.
- While Auto-Format All is running, a progress bar is visible with `current / total` label.
- Both bars disappear when the operation completes.

### AC-5: Batch Result Summaries
- After Scan All completes, a collapsible summary shows count of articles whose score changed.
- After Auto-Format All completes, a collapsible summary shows count of reformatted articles.
- Both summaries persist until the next run starts.

### AC-6: Article History
- Every successful **full-editor** save (via `POST /article-content`) writes a history row with correct `content_before` and `content_after`. Fields-panel saves (`POST /doc-metadata`, `POST /doc-fix-sections`, `POST /doc-fix-code-fence`) do NOT write history in v1.8.0 — this is an explicit scope decision, not an oversight.
- Only the 10 most recent history rows are retained per article.
- The History panel lists up to 10 entries with timestamps and ±N line stats.
- Clicking a history entry shows a read-only Before/After/Diff view.

### AC-7: Line Numbers
- The full editor displays a synchronized line number gutter to the left of the textarea.
- Scrolling the textarea scrolls the gutter in sync.
- No new JavaScript libraries are added.

### AC-8: Quality Tab Redesign
- Summary cards at top show total articles, average score, error/warning/info counts.
- Each article row shows a colored score bar and issue count badge.
- Issues are grouped by `check_type` in collapsible `<details>` sections.
- Issues with a `context_text` value show it in a `<pre>` block below the description.

---

## Dependencies

### Existing (no changes)
- FastMCP Python framework (`server.py`)
- SQLite with WAL mode (existing DB file)
- `mdformat` (existing auto-format dependency)
- `#formatPreviewModal` (existing modal — reused for FEAT-1 and FEAT-4)
- `_index_progress` pattern (existing — followed for FEAT-2 globals)
- `GET /quality-summary` polling loop (existing — extended for FEAT-2/FEAT-3)
- `GET /auto-format-status` polling (existing — extended for FEAT-2/FEAT-3)

### No New Dependencies
All frontend features use pure JS/CSS/HTML. No new npm packages, no new Python packages, no CDN imports.

---

## Estimated Effort Summary

| Phase | Description | Hours |
|-------|-------------|-------|
| Phase 1 | Bug fixes (BUG-1, BUG-2) | 3h |
| Phase 2 | DB migrations + backend plumbing | 8h |
| Phase 3 | Frontend features (FEAT-1 through FEAT-6) | 17.5h |
| Phase 4 | Integration testing | 4.25h |
| Buffer | Review + polish | 5h |
| **Total** | | **~38h** |

Per-feature breakdown:

| Feature | Est |
|---------|-----|
| BUG-1: Ghost article | 2h |
| BUG-2: Ollama labels | 1h |
| FEAT-1: Save diff approval | 5h |
| FEAT-2: Progress bars | 4h |
| FEAT-3: Batch result summaries | 4h |
| FEAT-4: Article history | 6h |
| FEAT-5: Line numbers | 3h |
| FEAT-6: Quality tab redesign | 8h |
| **Total (features only)** | **33h** |

---

## Questions & Decisions

### Q1: Should diff approval be optionally bypassable (e.g., hold Shift to save directly)?
**Decision**: No — always-on as specified by user. The diff modal adds one click; it is not a significant friction. A bypass would undermine the safety guarantee.

### Q2: Should `context_text` be stored for document-level issues (no `line_no`)?
**Decision**: `context_text = NULL` for document-level issues. The UI renders nothing for null context. Attempting to extract "context" for document-level checks (e.g., missing front-matter) would produce misleading snippets.

### Q3: Should history rows store full content or diffs?
**Decision**: Full content (`content_before`, `content_after`). Diff recomputation is fast enough client-side and server-side for articles of typical size (<500KB). Storing diffs would complicate restore logic (if added in v1.9+) and full-content storage is simpler to reason about.

### Q4: Should `GET /article-history` require auth?
**Decision**: No auth — consistent with other read-only content endpoints. The history content is no more sensitive than the article content itself, which is also readable without auth.

### Q5: Can the LCS diff in `_computeUnifiedDiff` handle 5000-line articles without blocking the UI?
**Decision**: Cap the diff display at 500 rendered lines with a "… N more lines not shown" footer. The full `content_after` is always POSTed regardless of truncation. A 5000-line JS LCS will run in <200ms in a modern browser — acceptable for a one-time-per-save operation.

---

## Success Metrics

- Zero reports of "ghost article" broken actions after save
- Users do not need to rescan after every edit to restore quality panel functionality
- Progress bars visible within one poll cycle (default ~2s) of starting Scan All or Auto-Format All
- History panel loads within 500ms for any article
- No new JS library bundle size added (dependency count unchanged)
- Quality tab redesign: average score card reflects actual DB state within one poll cycle after scan

---

## Future Enhancements (Out of Scope for v1.8.0)

- **History restore**: "Restore to this version" button in the history diff view (would require a new `POST /article-history/<hid>/restore` endpoint and a save-with-history-tracking chain)
- **True LCS diff for server-side `_diff_stats`**: replace set-approximation with an actual Myers diff for accurate ±N line counts
- **Persistent group collapse state**: remember which `check_type` groups the user collapsed in localStorage
- **Line number click-to-issue navigation**: clicking a line number in the editor could highlight the corresponding quality issue in the panel
- **Batch history purge**: UI action to clear history for all articles (admin operation)

---

## Documentation Updates Required

- `SESSION_LOG.md` — log this spec creation and the v1.8.0 branch target
- After implementation: update `knowledge-mcp-server/README.md` or server docs to document the two new endpoints (`/article-history`, `/quality-scan-last-results`, `/auto-format-last-results`)

---

## End of Specification

**Next Steps**:
1. Review and approve this specification
2. Create branch `feature/knowledge-mcp-v1.8.0-editor-qol` from current HEAD
3. Begin Phase 1 (bug fixes) — unblocks users immediately
4. Phase 2 DB migrations must land before Phase 3 frontend changes reference new API fields
5. Run integration tests after Phase 2 and Phase 3
6. Create PR against `main` when all acceptance criteria pass
7. Archive spec as `KNOWLEDGE_MCP_V180_SPEC_IMPLEMENTED_YYYY-MM-DD.md`
