# FEATURE_ANALYTICS_PAGINATION_SPEC

**Status**: Planned  
**Estimated Effort**: ~2h  
**Branch**: `feature/analytics-pagination`  
**Files**: `knowledge-mcp-server/ui.html`, `knowledge-mcp-server/server.py`

---

## Overview

The analytics tab in the knowledge MCP server dashboard has three sortable/filterable tables (Top Articles by Hits, Zero-Result Queries, Semantic-Only Queries) that grow unbounded. As knowledge bases scale, these tables become unusable. This feature adds client-side pagination (15 rows/page) while preserving the existing client-side sort and filter behavior.

**Core invariant**: sort and filter always apply to the full dataset first, then pagination slices the result. Pagination never runs before sort or filter.

---

## Scope

| Table | Paginate | Sort | Filter |
|-------|----------|------|--------|
| Top Articles by Hits | ✅ 15/page | ✅ client-side (existing) | ✅ text only (existing) |
| Zero-Result Queries | ✅ 15/page | ✅ client-side (existing) | ✅ text + source (existing) |
| Semantic-Only Queries | ✅ 15/page | ✅ client-side (existing) | ✅ text + source (existing) |
| Query Expansions | ❌ | ❌ | ❌ |
| Hit Timeline (chart) | ❌ | ❌ | ❌ |

Query Expansions are excluded — the server controls how many "recent" entries are returned. The timeline chart is excluded by definition.

---

## Technical Design

### 1. Server — `knowledge-mcp-server/server.py`

`GET /analytics` hard-codes `LIMIT 50` in its SQL queries. Raise all **three** occurrences to `LIMIT 500`:

- Line ~1746: `top_docs` query
- Line ~1760: primary `failed_queries` query (inside `try` block)
- Line ~1774: fallback `failed_queries` query (inside `except sqlite3.OperationalError` — old databases without the `quality` column)

Search for `LIMIT 50` inside the `_route_analytics` function body (~lines 1732–1849). There are exactly 3. Change all three:

```python
LIMIT 50  →  LIMIT 500
```

500 is sufficient for any realistic local knowledge server. If a database ever exceeds this, proper server-side pagination is a separate follow-up.

---

### 2. CSS — `knowledge-mcp-server/ui.html` `<style>` block

Add after the existing `.copy-btn` rules (~line 135):

```css
.pg-btn { background:none; border:1px solid var(--border); border-radius:4px;
          color:var(--muted); cursor:pointer; padding:3px 9px;
          font-size:.78rem; min-width:28px; transition:border-color .1s,color .1s; }
.pg-btn:hover:not(:disabled) { border-color:var(--accent); color:var(--text); }
.pg-btn.active { background:#102040; color:var(--accent); border-color:var(--accent); }
.pg-btn:disabled { opacity:.35; cursor:default; }
```

---

### 3. New state variables — `ui.html`

Place **alongside** the existing analytics sort/filter state block (~line 3439, where `_topDocSort`, `_failedSort`, `_semSort`, `_analyticsSource`, `_analyticsFilter` are declared). Do not place after function bodies — TDZ risk in this large inline script (see §TDZ Note).

```js
const ANALYTICS_PAGE_SIZE = 15;
let _topDocPage = 1;
let _failedPage  = 1;
let _semPage     = 1;
```

---

### 4. New functions — `ui.html`

Insert the three functions after `sortAnalytics()` (~line 3266).

#### `goToPage(tableKey, n)`

Dispatcher for page button `onclick`. Does not bounds-check `n` — relies on `renderPageControls` only emitting valid page numbers and on the `Math.min(currentPage, totalPages)` clamp inside each render function as the safety net.

```js
function goToPage(tableKey, n) {
  if      (tableKey === 'topDoc') _topDocPage = n;
  else if (tableKey === 'failed') _failedPage = n;
  else if (tableKey === 'sem')    _semPage    = n;
  renderAnalytics();
}
```

#### `buildPageRange(current, total)`

Returns a `(number | '…')[]` array for button rendering. Always includes page 1, last page, and current ±1; inserts `'…'` string where consecutive gaps exist.

```js
function buildPageRange(current, total) {
  const show = new Set([1, total, current-1, current, current+1]
    .filter(p => p >= 1 && p <= total));
  const sorted = [...show].sort((a, b) => a - b);
  const result = [];
  let prev = 0;
  for (const p of sorted) {
    if (p - prev > 1) result.push('…');
    result.push(p);
    prev = p;
  }
  return result;
}
```

#### `renderPageControls(tableKey, currentPage, totalPages, totalRows)`

Returns an HTML string. Returns `''` when `totalPages <= 1` (hides controls for small datasets).

Structure:
- `‹` Prev button — `disabled` at page 1
- Numbered buttons from `buildPageRange(currentPage, totalPages)` — active page uses `class="pg-btn active"`; `'…'` entries render as a `<span>` separator
- `›` Next button — `disabled` at last page
- `"X–Y of N"` counter, e.g. `"16–30 of 87"`, in a muted `<span>`

Wrap everything in:
```html
<div style="display:flex;align-items:center;gap:4px;margin-top:10px;flex-wrap:wrap">
  ...buttons...
  <span style="margin-left:8px;font-size:.72rem;color:var(--muted)">X–Y of N</span>
</div>
```

X = `(currentPage - 1) * ANALYTICS_PAGE_SIZE + 1`  
Y = `Math.min(currentPage * ANALYTICS_PAGE_SIZE, totalRows)`

---

### 5. Modified functions — `ui.html`

#### `renderAnalytics()` — Top Articles section (~line 3192)

After `docs = sortRows(docs, _topDocSort)`, insert the slice logic:

```js
const totalTopDocs  = docs.length;
const totalTopPages = Math.max(1, Math.ceil(totalTopDocs / ANALYTICS_PAGE_SIZE));
_topDocPage = Math.min(_topDocPage, totalTopPages);           // clamp on filter shrink
const topDocSlice = docs.slice(
  (_topDocPage - 1) * ANALYTICS_PAGE_SIZE,
  _topDocPage * ANALYTICS_PAGE_SIZE
);
```

- Replace `docs.map((doc, i) => ...)` with `topDocSlice.map((doc, i) => ...)`
- **Required code change at the row-number cell**: the current `${i + 1}` in the `#` column must become `${(_topDocPage - 1) * ANALYTICS_PAGE_SIZE + i + 1}`. Forgetting this change will reset the row counter to 1 on every page — it is not automatic.
- After the closing `</table>`, append `renderPageControls('topDoc', _topDocPage, totalTopPages, totalTopDocs)`

#### `renderFailedTable(el, rows, emptyMsg, countColor, sortState, tableKey, currentPage)`

Add `currentPage` as the last parameter. The clamping guarantee depends on `rows` being the already-filtered-and-sorted array from `renderAnalytics()` — `rows.length` therefore always reflects post-mutation state, so `totalPages` is current and `Math.min(currentPage, totalPages)` correctly handles page-emptying.

```js
// Inside renderFailedTable, after the existing empty-check:
const totalRows  = rows.length;
const totalPages = Math.max(1, Math.ceil(totalRows / ANALYTICS_PAGE_SIZE));
const page       = Math.min(currentPage, totalPages);
const slice      = rows.slice((page - 1) * ANALYTICS_PAGE_SIZE, page * ANALYTICS_PAGE_SIZE);
// Build <tr> rows from `slice`, not `rows`
// After </table>:
// el.innerHTML = `<table>...</table>` + renderPageControls(tableKey, page, totalPages, totalRows);
```

**No `#` row-number column** on Zero-Result or Semantic-Only tables — these have no `#` header in the current schema; do not add one.

**Two call sites in `renderAnalytics()`** — append the page argument to the existing calls at lines ~3233–3234. The `sortRows()` calls stay at the call site; do not move them inside `renderFailedTable`:

```js
// Before:
renderFailedTable(document.getElementById('failedQueriesTable'), sortRows(misses, _failedSort), ..., 'failed');
renderFailedTable(document.getElementById('semanticOnlyTable'),  sortRows(semOnly, _semSort),  ..., 'sem');

// After:
renderFailedTable(document.getElementById('failedQueriesTable'), sortRows(misses, _failedSort), ..., 'failed', _failedPage);
renderFailedTable(document.getElementById('semanticOnlyTable'),  sortRows(semOnly, _semSort),  ..., 'sem',    _semPage);
```

#### `sortAnalytics(tableKey, col)` (~line 3259)

After toggling sort state, reset the page for the affected table:

```js
if (tableKey === 'topDoc') _topDocPage = 1;
if (tableKey === 'failed') _failedPage = 1;
if (tableKey === 'sem')    _semPage    = 1;
```

#### `toggleAnalyticsSource(src)` (~line 3268)

Add `_topDocPage = _failedPage = _semPage = 1;` before `renderAnalytics()`.

#### Filter `oninput` on `#analyticsFilterInput` (~line 410)

Prepend `_topDocPage=_failedPage=_semPage=1;` before `renderAnalytics()` in the `oninput` attribute.

#### Clear filters `onclick` button (~line 411)

Add `_topDocPage=_failedPage=_semPage=1;` before `renderAnalytics()` in the `onclick` attribute.

#### `dismissFailedQuery(btn, query, quality)` (~line 3341)

**Breaking change**: add `quality` as third parameter. Update the row template to pass it:

```js
// In renderFailedTable row template:
onclick="dismissFailedQuery(this, ${JSON.stringify(q.query)}, ${JSON.stringify(q.quality)})"
```

Replace the current DOM-only `tr.remove()` with array mutation + full re-render:

```js
async function dismissFailedQuery(btn, query, quality) {
  try {
    const r = await fetch(BASE + `/failed-query?q=${encodeURIComponent(query)}`, { method: 'DELETE' });
    const result = await r.json();
    if (r.ok && result.deleted >= 0) {
      if (_analyticsData) {
        _analyticsData.failed_queries = _analyticsData.failed_queries.filter(
          q => !(q.query === query && q.quality === quality)
        );
      }
      renderAnalytics();
    }
  } catch(e) {
    alert(`Failed to dismiss: ${e.message}`);
  }
}
```

The existing implementation alerts on network failure — preserve this behavior. The `catch` block must not be silently swallowed.

Filter on both `query` AND `quality` — both Zero-Result (`miss`) and Semantic-Only (`semantic_only`) rows source from the same `_analyticsData.failed_queries` array. Filtering on query text alone would remove the wrong entry if the same query text appears in both tables with different quality values.

This is an **optimistic UI update** — the server `DELETE` is authoritative. If the user navigates away and back, `loadAnalytics()` re-fetches and overwrites `_analyticsData`; since the `DELETE` already ran, the dismissed row will not reappear.

---

## Edge Cases

| Scenario | Handling |
|----------|----------|
| Filter/sort → 0 results | `if (!rows.length)` early-return fires; no page controls rendered |
| Entire dataset fits on 1 page | `totalPages <= 1` → `renderPageControls` returns `''`; controls invisible |
| Dismiss last row on current page | `Math.min(currentPage, totalPages)` clamps to new last page — works because `rows` is post-mutation |
| Background `loadAnalytics()` refresh | `loadAnalytics()` sets `_analyticsData = d` then calls `renderAnalytics()` directly. Page variables are **not** reset — `renderAnalytics()` runs with current page state, which is the intended behavior. |
| Filter narrows results below current page | `_topDocPage = Math.min(...)` clamp before slice |
| Tab re-visit after dismiss | `loadAnalytics()` re-fetches; row stays gone (server `DELETE` is authoritative) |
| Open expand-subrow on page change | `renderAnalytics()` replaces the entire table `innerHTML`; open subrow collapses. This is **correct behavior** — do not attempt to preserve expand state across page navigation. |

---

## TDZ Note

`ANALYTICS_PAGE_SIZE`, `_topDocPage`, `_failedPage`, `_semPage` are `const`/`let` declarations and are subject to the Temporal Dead Zone in this ~3500-line inline script. The binding constraint is a `setTimeout(fn, 0)` at line ~1388 that defers the initial tab-load call so all top-level `let`/`const` declarations are initialized first — this is an explicit TDZ guard already in the file. Declare the new variables **alongside the existing `_topDocSort` / `_failedSort` / `_semSort` / `_analyticsFilter` block** (~line 3439); this is well after line 1388 and safe. Do not place them after the function definitions. Reference: TM #36 (JS TDZ in Large Inline Scripts).

---

## Verification

1. Open dashboard → Analytics tab → Top Articles shows max 15 rows with page controls below
2. Click page 2 → row numbers continue from 16, not 1
3. Sort by "Document" column → page resets to 1; all rows re-sorted before slicing
4. Type in filter field → all three table pages reset to 1; filter applies globally (not just current page)
5. Toggle a source pill → all three tables reset to page 1
6. Dismiss a row on the last page (single row) → table re-renders on previous page; no empty-page state
7. Dataset with ≤15 rows → page controls not visible
8. Check `GET /analytics` response: `top_docs` and `failed_queries` arrays contain up to 500 entries (not capped at 50)
