# Knowledge MCP Content Management Spec

**Version**: v2.0.0
**Status**: Planned
**Created**: June 3, 2026
**Prerequisite**: Background embedding (v1.6.0) already deployed — `embed_status` column and `embed_queue` table exist in `server.py`

---

## 1. Overview & Scope

This spec covers two complementary content management features for the knowledge-mcp-server. Both features share a `doc_embeddings` virtual table (mean-pooled, unit-normalized document embedding per document) that is populated by the v1.5.0 background embedding worker.

### Feature 1: Duplicate/Similar Article Detection

Surface document pairs that are semantically similar using vector KNN search over `doc_embeddings`. Pairs above configurable thresholds are stored for admin review. Admins can dismiss pairs or delete one article from a duplicate pair.

### Feature 2: Auto-Organization (Virtual Folders)

Classify knowledge base articles into logical virtual folders (patterns, instructions, teachable-moments, guides, knowledge) using a 3-level cascade: filename pattern → doc_type lookup → Ollama fallback. Phase 1 is DB-only — folder assignments are stored on the `documents` table but no filesystem changes are made.

### Shared Infrastructure

Both features consume the `doc_embeddings` sqlite-vec virtual table, which is written by the v1.5.0 embedding worker immediately after marking `embed_status='done'`.

---

## 2. Prerequisites

### 2.1 Background Embedding Already Deployed

Background embedding (v1.6.0) is fully deployed. `embed_status` column, `embed_queue` table, and `_fetch_and_embed_one()` in `server.py` all exist.

- All documents must have `embed_status='done'` before similarity detection is meaningful.
- The `_compute_doc_embedding` function (see section 5) must be integrated into `_fetch_and_embed_one()` in `server.py` (after the `conn.commit()` call at completion).
- Attempting a similarity scan while any document has `embed_status != 'done'` will silently undercount pairs. The `/detect-similarities` endpoint should surface a warning if `embed_status != 'done'` rows exist.
- On first deploy, all existing `embed_status='done'` documents lack `doc_embeddings` rows. The `/detect-similarities` full scan must backfill `doc_embeddings` for these docs before running KNN (see §3.4).

### 2.2 sqlite-vec Extension

Both `doc_embeddings` (this spec) and `chunks_vec` (v1.5.0) depend on the sqlite-vec extension being loaded at connection time. No new dependency is introduced.

---

## 3. Part 1: Duplicate/Similar Article Detection

### 3.1 Algorithm Overview

1. For each document with `embed_status='done'`, retrieve its unit-normalized mean embedding from `doc_embeddings`.
2. Run a KNN query (k=10) against all other documents.
3. Convert the L2 distance returned by sqlite-vec to cosine similarity using the unit-vector identity.
4. Apply threshold filtering: store only pairs with `similarity >= 0.75`.
5. Enforce a canonical pair ordering invariant: always store `(lo_id, hi_id)` where `lo_id < hi_id`.
6. Use `INSERT OR IGNORE` to avoid re-inserting already-known pairs on incremental rescans.

### 3.2 Step-by-Step Implementation

#### Step 1: Mean-pool chunk embeddings, normalize, insert

```python
def _compute_doc_embedding(doc_id: int, conn) -> None:
    import numpy as np
    import sqlite_vec
    rows = conn.execute(
        "SELECT cv.embedding FROM chunks c JOIN chunks_vec cv ON cv.chunk_id=c.id WHERE c.doc_id=?",
        (doc_id,)
    ).fetchall()
    if not rows:
        return
    # sqlite_vec has no deserialize_float32 — unpack bytes with numpy directly
    vecs = [np.frombuffer(r['embedding'], dtype=np.float32) for r in rows]
    # Guard: skip zero-length blobs (corrupt or truncated embeddings); np.mean raises on empty arrays
    vecs = [v for v in vecs if v.size > 0]
    if not vecs:
        return
    mean_vec = np.mean(vecs, axis=0)
    norm = np.linalg.norm(mean_vec)
    unit_vec = mean_vec / norm if norm > 0 else mean_vec
    conn.execute(
        "INSERT OR REPLACE INTO doc_embeddings(doc_id, embedding) VALUES (?, ?)",
        (doc_id, sqlite_vec.serialize_float32(unit_vec.tolist()))
    )
```

Called by the v1.5.0 worker inside the same transaction as setting `embed_status='done'`.

#### Step 2: KNN query (BLOCKER B1 — must use virtual table)

```python
# embed_dim must be read from embedder.MODEL_DIM — NOT hardcoded to 384
# chunks_vec uses the same dynamic dimension via indexer.py/_check_model_identity()
import embedder
embed_dim = embedder.MODEL_DIM  # currently 384, but must follow the model

conn.execute(
    f"CREATE VIRTUAL TABLE IF NOT EXISTS doc_embeddings "
    f"USING vec0(doc_id INTEGER PRIMARY KEY, embedding FLOAT[{embed_dim}])"
)
```

```sql
-- KNN query:
SELECT doc_id, distance FROM doc_embeddings WHERE embedding MATCH ? AND k = 10
```

Do NOT use a regular SQLite table with a `FLOAT[N]` column — that syntax is invalid and the `MATCH` operator will not work. Do NOT hardcode `384` — if the embedding model changes, `chunks_vec` is recreated at the new dimension by `indexer.py/_check_model_identity()`; `doc_embeddings` must be handled the same way (see §5.3).

#### Step 3: Convert distance to cosine similarity (BLOCKER B2 — correct formula)

Vectors must be L2-normalized before insertion. sqlite-vec returns L2 distance. For unit vectors:

```python
# CORRECT: for unit-normalized vectors
similarity = 1.0 - (distance ** 2) / 2.0

# WRONG: do not use this
# similarity = 1 - distance
```

#### Step 4: Apply thresholds

| Range | Label | Action |
|-------|-------|--------|
| `similarity >= 0.92` | Likely Duplicate | Store; surface prominently |
| `0.75 <= similarity < 0.92` | Similar | Store; surface for review |
| `< 0.75` | Not related | Discard |

#### Step 5: Store pairs with ordering invariant

```python
lo, hi = min(current_doc_id, other_doc_id), max(current_doc_id, other_doc_id)
conn.execute(
    "INSERT OR IGNORE INTO doc_similarities (source_doc_id, similar_doc_id, similarity) VALUES (?,?,?)",
    (lo, hi, similarity)
)
```

The `CHECK(source_doc_id < similar_doc_id)` constraint on the table enforces this at the DB level.

### 3.3 Database Schema

```sql
-- doc_embeddings virtual table (shared with Part 2)
-- embed_dim must match embedder.MODEL_DIM — do NOT hardcode 384
-- Created in Python as: f"USING vec0(doc_id INTEGER PRIMARY KEY, embedding FLOAT[{embed_dim}])"
CREATE VIRTUAL TABLE IF NOT EXISTS doc_embeddings
  USING vec0(doc_id INTEGER PRIMARY KEY, embedding FLOAT[{embed_dim}]);

-- Similarity pair storage
CREATE TABLE IF NOT EXISTS doc_similarities (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  source_doc_id  INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  similar_doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  similarity     FLOAT NOT NULL,
  detected_at    TEXT NOT NULL DEFAULT (datetime('now','utc')),
  dismissed      BOOL NOT NULL DEFAULT 0,
  dismissed_at   TEXT,
  UNIQUE(source_doc_id, similar_doc_id),
  CHECK(source_doc_id < similar_doc_id)   -- always store lo < hi
);

CREATE INDEX IF NOT EXISTS idx_doc_sim_sim
  ON doc_similarities(similarity DESC) WHERE dismissed = 0;

-- Covers ON DELETE CASCADE for similar_doc_id direction (UNIQUE on source+similar covers source direction)
CREATE INDEX IF NOT EXISTS idx_doc_sim_similar_doc
  ON doc_similarities(similar_doc_id);
```

### 3.4 Trigger Conditions

| Trigger | When | Notes |
|---------|------|-------|
| Auto (incremental) | After `_fetch_and_embed_one()` commits `embed_status='done'` | Run KNN for the newly embedded doc only; `INSERT OR IGNORE` deduplicates |
| Manual full rescan | Admin POSTs `/detect-similarities` | Backfills `doc_embeddings` for already-embedded docs, then iterates all; background task; returns 202 Accepted |
| On doc delete | `ON DELETE CASCADE` on `doc_similarities` | DB handles pair cleanup automatically |

The auto-trigger runs in the background embedding worker thread after `_compute_doc_embedding` completes. It should not block the embedding pipeline — catch and log exceptions without re-raising.

**Full rescan backfill**: On first deploy, all existing `embed_status='done'` docs have no row in `doc_embeddings`. The `/detect-similarities` handler must begin with a batched backfill (single connection to avoid O(N) sqlite-vec extension load overhead):

```python
# Backfill doc_embeddings for already-embedded docs (idempotent — INSERT OR REPLACE)
# Single connection for all backfill work — avoids per-row extension reload overhead
with _conn(load_vec=True) as conn:
    missing = conn.execute(
        """SELECT d.id FROM documents d
           LEFT JOIN doc_embeddings de ON de.doc_id = d.id
           WHERE d.embed_status = 'done' AND de.doc_id IS NULL"""
    ).fetchall()
    for i, row in enumerate(missing):
        _compute_doc_embedding(row["id"], conn)
        if i % 50 == 49:   # commit in batches of 50 to bound WAL growth
            conn.commit()
    conn.commit()  # final partial batch
```

This runs before the KNN scan and is safe on repeated calls (INSERT OR REPLACE).

### 3.5 API Endpoints

**Auth note**: All `admin` routes require a valid `X-Settings-Token` header (obtained via `POST /auth`). Implementation pattern: `if not _check_session_token(request): return JSONResponse({"error": "Unauthorized"}, status_code=401)` — identical to all existing admin routes (e.g. `_route_quality_threshold`, `_route_admin_deep_reset`).

> **Implementation note — asyncio.to_thread**: All route handlers are `async def`. Any `conn.execute(...)` call inside an async handler blocks the event loop. Wrap all DB reads in `asyncio.to_thread(_sync)` — identical to every existing read-only handler in `server.py` (e.g. `_route_quality_threshold`). The background scan threads (`threading.Thread`) call DB functions directly with no wrapping needed — they are already off the event loop.

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/similarities` | public | List all pairs. Query params: `?min_similarity=0.75`, `?dismissed=false`. Returns array of `{id, source_doc, similar_doc, similarity, label, dismissed, detected_at}`. |
| GET | `/similarities/summary` | public | Returns `{likely_duplicates, similar, total_pairs, dismissed_total}` counts. |
| POST | `/detect-similarities` | admin | Trigger full corpus KNN rescan as background task. Returns `{status: "started", message: "..."}` with HTTP 202. Returns 409 if a scan is already running (use `_SIM_SCAN_RUNNING` boolean + `_sim_scan_lock` threading lock — same pattern as `_QUALITY_SCAN_RUNNING`). Includes warning if any `embed_status != 'done'` docs exist. |
| POST | `/similarities/{id}/dismiss` | admin | Set `dismissed=1`, `dismissed_at=now`. Returns updated pair object. 404 if not found. |
| DELETE | `/similarities/{id}/delete-one?keep=source\|similar` | admin | Delete the document NOT named in `keep`. Parse body with `await request.json()` inside a `try/except` returning 400 on malformed input. Require `{confirm: true}` — return 400 if absent. Returns 400 if `keep` is absent or not one of `source`/`similar` (`{error: "keep must be source or similar"}`). Cascades: FK cascade removes `doc_similarities` and `folder_suggestions` rows automatically. Handler must **also** execute `DELETE FROM doc_embeddings WHERE doc_id = ?` explicitly — `vec0` virtual tables ignore FK cascade (same pattern as `indexer.py/_delete_doc()`; see §4.7 note). Body parsing pattern: `try: body = await request.json() \| except Exception: return JSONResponse({"error": "Request body must be JSON"}, status_code=400)` |

#### Response shape for pair objects

```json
{
  "id": 42,
  "source_doc": {"id": 10, "title": "Article A", "doc_type": "pattern", "tags": "python, async"},
  "similar_doc": {"id": 15, "title": "Article B", "doc_type": "pattern", "tags": "python"},
  "similarity": 0.94,
  "label": "likely_duplicate",
  "dismissed": false,
  "detected_at": "2026-06-03T10:00:00Z"
}

`tags` is the raw string from the `documents.tags` column (comma-separated or space-separated as stored by the indexer — do not parse or split). This matches how existing search endpoints return the field.
```

`label` values: `"likely_duplicate"` (>= 0.92), `"similar"` (0.75–0.92).

### 3.6 UI — "Similar Articles" Section

Location: Collapsible section at the bottom of the Documents tab. Only rendered when `total_pairs > 0` (from `/similarities/summary`).

**Summary bar** (always visible when section is open):

```
3 likely duplicates (≥0.92)  ·  7 similar pairs (0.75–0.92)  [Re-scan corpus]
```

"Re-scan corpus" button (admin-only) triggers `POST /detect-similarities` and shows a spinner.

**Pairs table columns**:

| Column | Notes |
|--------|-------|
| Article A | Linked title |
| Article B | Linked title |
| Similarity | Percentage, e.g. "94.2%" |
| Badge | Red badge "Likely Duplicate" (≥0.92) or yellow badge "Similar" (0.75–0.92) |
| Actions | [View both] [Dismiss] [Delete…] (admin-only for Dismiss/Delete) |

**"View both" modal**: Side-by-side panel showing for each article: title, doc_type, tags, first 300 characters of content. No editing from this modal.

**"Delete…" flow**:
1. Click "Delete…" → confirmation dialog opens.
2. Dialog shows both article titles and asks: "Which article do you want to keep?"
3. Radio buttons: "Keep Article A" / "Keep Article B".
4. Confirm button sends `DELETE /similarities/{id}/delete-one?keep=source|similar` with `{confirm: true}`.
5. On success: row is removed from table; summary counts update.

**"Dismiss" flow**: POST `/similarities/{id}/dismiss`. Row either disappears (if filter is `dismissed=false`) or shows greyed out with "Dismissed" label. Default filter hides dismissed pairs.

---

## 4. Part 2: Auto-Organization (Virtual Folders)

### 4.1 Motivation

The knowledge base currently has a flat document structure. While `doc_type` already classifies articles semantically (pattern, instruction, teachable_moment, guide, knowledge), this is not surfaced in the UI as a navigable hierarchy. Virtual folders provide:

- A folder tree sidebar for quick filtering
- Grouped document views
- A foundation for future physical file organization (Phase 2)
- A consistent taxonomy that maps existing doc_type values to slug-based folder names

### 4.2 Phase 1 Scope — Virtual Only

Phase 1 stores folder assignments in the database only. No filesystem changes are made. Articles remain at their current file paths.

- `documents.folder` column stores the assigned folder slug
- `documents.folder_confidence` stores classification confidence
- `folder_suggestions` table tracks pending/applied suggestions

### 4.3 Phase 2 Out-of-Scope

Physical file moves (renaming files into subdirectories) and link rewriting (updating internal cross-references) are explicitly out of scope for this spec. A future spec will cover:

- Filesystem reorganization with rollback support
- Cross-reference link rewriting in article content
- Watchdog path reconfiguration after moves

### 4.4 Folder Taxonomy

#### Canonical folder slugs

```python
VALID_FOLDERS = {'patterns', 'instructions', 'teachable-moments', 'guides', 'knowledge'}
```

#### Explicit doc_type mapping (avoids string mismatch bugs)

```python
DOCTYPE_TO_FOLDER: dict[str, str] = {
    'pattern':          'patterns',
    'instruction':      'instructions',
    'teachable_moment': 'teachable-moments',   # underscore in doc_type, hyphen+plural in folder slug
    'guide':            'guides',
    'knowledge':        'knowledge',
}
```

#### Folder criteria table

| Folder slug | Filename pattern match | doc_type value |
|-------------|------------------------|----------------|
| `patterns` | `*_PATTERN*`, `*_WORKFLOW*`, `*_PRINCIPLE*`, `*_ARCHITECTURE*` | `pattern` |
| `instructions` | `HOW_TO_*` | `instruction` |
| `teachable-moments` | `TM_*` | `teachable_moment` |
| `guides` | (none) | `guide` |
| `knowledge` | (fallback) | `knowledge` |

> **Note**: `doc_type='guide'` is only assigned to documents from forced-type scan paths (`docs/domains/`, `docs/languages/`, `docs/development/`, `docs/reference/`). The `guides` folder will be sparsely populated — primarily from those directories. All other articles that miss Level 1 and Level 2 fall through to the Ollama Level 3 classifier.

### 4.5 Classification Algorithm (3-Level Cascade)

Evaluate each document in order. Stop at the first match.

**Level 1 — Filename pattern match** (confidence=1.0, reason='filename_pattern')

```python
import re
from pathlib import Path

FILENAME_PATTERNS: list[tuple[re.Pattern, str]] = [
    # TM_ and HOW_TO_ checked first — they are unambiguous prefixes.
    # PATTERN/WORKFLOW/etc. checked last to avoid misclassifying e.g. TM_65_SOME_PATTERN.md → patterns.
    (re.compile(r'^TM_', re.IGNORECASE), 'teachable-moments'),
    (re.compile(r'^HOW_TO_', re.IGNORECASE), 'instructions'),
    (re.compile(r'(^|_)(PATTERN|WORKFLOW|PRINCIPLE|ARCHITECTURE)(_|$)', re.IGNORECASE), 'patterns'),
]

def _classify_by_filename(filename: str) -> str | None:
    stem = Path(filename).stem.upper()
    for pattern, folder in FILENAME_PATTERNS:
        if pattern.search(stem):
            return folder
    return None
```

**Level 2 — doc_type lookup** (confidence=0.8, reason='doc_type')

```python
def _classify_by_doc_type(doc_type: str | None) -> str | None:
    if doc_type is None:
        return None
    return DOCTYPE_TO_FOLDER.get(doc_type.lower())
```

**Level 3 — Ollama fallback** (confidence=Ollama-reported, reason='ollama')

Only reached when Levels 1 and 2 both return `None`. See section 4.6.

**Full cascade**:

```python
def classify_document(doc: dict, ollama_fn, logger) -> tuple[str, float, str] | None:
    """Returns (folder_slug, confidence, reason) or None if unclassifiable.
    ollama_fn: callable matching _sync_ollama_generate(prompt, timeout_s) -> str | None
    logger: standard logger instance
    """
    folder = _classify_by_filename(doc['filename'])
    if folder:
        return folder, 1.0, 'filename_pattern'
    folder = _classify_by_doc_type(doc.get('doc_type'))
    if folder:
        return folder, 0.8, 'doc_type'
    return _classify_by_ollama(doc, ollama_fn, logger)  # returns tuple or None
```

### 4.6 Ollama Fallback — Prompt and Error-Safe Parser

```python
OLLAMA_FOLDER_PROMPT = """Classify this knowledge base article into exactly one folder.
Article title: "{title}"
Tags: "{tags}"
First 200 characters: "{excerpt}"
Available folders: patterns, instructions, teachable-moments, guides, knowledge
Respond with ONLY: folder_slug|confidence_0.0_to_1.0
Example: patterns|0.85"""

def _parse_ollama_folder(response: str) -> tuple[str, float] | None:
    """Returns (folder_slug, confidence) or None if parse fails."""
    try:
        parts = response.strip().split('|')
        if len(parts) != 2:
            return None
        slug, conf = parts[0].strip(), float(parts[1].strip())
        if slug not in VALID_FOLDERS or not (0.0 <= conf <= 1.0):
            return None
        return slug, conf
    except (ValueError, AttributeError):
        return None
    # If returns None: log raw response at WARNING level, do not store suggestion

def _classify_by_ollama(doc: dict, ollama_fn, logger) -> tuple[str, float, str] | None:
    """ollama_fn and logger are injected — folders.py must NOT import server.py."""
    excerpt = (doc.get('content') or '')[:200]
    prompt = OLLAMA_FOLDER_PROMPT.format(
        title=doc.get('title', ''),
        tags=doc.get('tags', ''),
        excerpt=excerpt
    )
    response = ollama_fn(prompt, timeout_s=10.0)
    if response is None:
        logger.warning("Ollama folder classification returned None for doc %s", doc['id'])
        return None
    result = _parse_ollama_folder(response)
    if result is None:
        logger.warning("Ollama folder parse failed for doc %s. Raw: %r", doc['id'], response)
        return None
    slug, conf = result
    return slug, conf, 'ollama'
```

Ollama errors are non-fatal: the document is left without a folder assignment. It will appear in the "N articles have no folder" counter.

### 4.7 Database Schema

```sql
-- Folder columns on documents table (applied via migration)
ALTER TABLE documents ADD COLUMN folder TEXT;
ALTER TABLE documents ADD COLUMN folder_confidence FLOAT;

-- Index for folder-filtered queries
CREATE INDEX IF NOT EXISTS idx_documents_folder ON documents(folder) WHERE folder IS NOT NULL;

-- Suggestion tracking table
CREATE TABLE IF NOT EXISTS folder_suggestions (
  id               INTEGER PRIMARY KEY AUTOINCREMENT,
  doc_id           INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  suggested_folder TEXT NOT NULL,
  confidence       FLOAT NOT NULL,
  reason           TEXT NOT NULL CHECK(reason IN ('filename_pattern','doc_type','ollama')),
  created_at       TEXT NOT NULL DEFAULT (datetime('now','utc')),
  applied          BOOL NOT NULL DEFAULT 0,
  applied_at       TEXT,
  UNIQUE(doc_id)   -- one active suggestion per document; enforces the DELETE+INSERT replace pattern
);

CREATE INDEX IF NOT EXISTS idx_folder_suggestions_applied
  ON folder_suggestions(applied, confidence DESC);
```

> **Note — vec0 and document deletion**: The `doc_embeddings` virtual table uses sqlite-vec `vec0` which does not support `ON DELETE CASCADE` foreign key constraints. When a document is deleted, application code **must** explicitly run `DELETE FROM doc_embeddings WHERE doc_id = ?`. The correct place to add this is `indexer.py/_delete_doc()` — the existing function already handles `chunks_vec` deletion for the same reason. Add `conn.execute("DELETE FROM doc_embeddings WHERE doc_id = ?", (doc_id,))` alongside the existing `chunks_vec` deletion.

### 4.8 Suggestion Review Flow

1. Admin triggers `POST /organize/classify` → background task runs cascade classifier for all documents where `folder IS NULL`.
2. Results are written to `folder_suggestions`. The replace pattern is `DELETE FROM folder_suggestions WHERE doc_id = ?` (ALL rows — both applied and unapplied) followed by INSERT. This clears any prior applied row to avoid a UNIQUE constraint violation on re-classify. Applied history is not preserved across re-classify runs — this is intentional (a new scan produces a fresh suggestion).
3. Admin reviews via `GET /folders/suggestions?min_confidence=0.80`.
4. Admin applies individual suggestions via `POST /organize/apply/{suggestion_id}`.
5. Admin may batch-apply via `POST /organize/apply-batch?min_confidence=0.80`.
6. Dismissed suggestions (admin declines without applying) are deleted from `folder_suggestions`. The document keeps `folder=NULL` and will not be re-suggested until a new classify scan is run.

### 4.9 Apply Flow (DB-Only, No Filesystem Changes)

```sql
-- Apply a single suggestion
UPDATE documents SET
  folder = :folder,
  folder_confidence = :confidence
WHERE id = :doc_id;

UPDATE folder_suggestions SET
  applied = 1,
  applied_at = datetime('now','utc')
WHERE id = :suggestion_id;
```

Phase 1 makes **no filesystem changes**. Articles remain in their current paths. `folder` is a display/filter attribute only.

Batch apply executes the same two-statement pair in a single transaction for all suggestions matching the confidence threshold.

### 4.10 API Endpoints

**Auth note**: All `admin` routes require a valid `X-Settings-Token` header (obtained via `POST /auth`). Implementation pattern: `if not _check_session_token(request): return JSONResponse({"error": "Unauthorized"}, status_code=401)` — identical to all existing admin routes.

> **Implementation note — asyncio.to_thread**: All route handlers are `async def`. Any `conn.execute(...)` call inside an async handler blocks the event loop. Wrap all DB reads in `asyncio.to_thread(_sync)` — identical to every existing read-only handler in `server.py` (e.g. `_route_quality_threshold`). The background scan threads (`threading.Thread`) call DB functions directly with no wrapping needed — they are already off the event loop.

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/folders` | public | List folder slugs with doc counts. Returns `[{slug, label, count}]` sorted by count DESC. Only slugs with at least one assigned document are returned. |
| GET | `/folders/suggestions` | admin | List unresolved suggestions. Query params: `?min_confidence=0.80`. Returns `[{id, doc, suggested_folder, confidence, reason, created_at}]`. |
| POST | `/organize/classify` | admin | Run full classification scan for all docs where `folder IS NULL`. Background task; returns HTTP 202 with `{status: "started", queued: N}`. `N` = `COUNT(*) FROM documents WHERE folder IS NULL` — requires `asyncio.to_thread` for the DB call (same pattern as quality scan count at server.py lines 2266–2275). Returns 409 if already running (use `_CLASSIFY_RUNNING` boolean + lock — same pattern as `_QUALITY_SCAN_RUNNING`). |
| POST | `/organize/apply/{suggestion_id}` | admin | Apply one suggestion. Returns updated document object with new `folder` value. 404 if suggestion not found. 409 if already applied. |
| POST | `/organize/apply-batch?min_confidence=0.80` | admin | Apply all suggestions at or above confidence threshold. Returns `{applied: N, skipped: 0}`. Runs in a single transaction. Wrap the DB work in `asyncio.to_thread(_sync)` — a batch UPDATE across many suggestions blocks the event loop if called inline in the async handler. |
| DELETE | `/folders/suggestions/{suggestion_id}` | admin | Dismiss a suggestion without applying it. Deletes the row from `folder_suggestions`. Document keeps `folder=NULL` and will not be re-suggested until the next classify scan. 404 if not found. |

### 4.11 UI — Folder Tree, Group Toggle, Auto-Organize

#### Folder Tree Sidebar (Documents tab, left panel)

- Visible to all users; collapsed by default on first load (localStorage key: `kb_folder_tree_open`).
- Renders the list from `GET /folders`:
  ```
  All documents (232)
  ├── patterns (87)
  ├── instructions (41)
  ├── teachable-moments (28)
  ├── guides (19)
  └── knowledge (57)
  ```
- Clicking a folder applies a filter to the documents list. "All documents" clears the filter.
- Unassigned count shown as "No folder (N)" at the bottom (always visible to admins).

#### Group-by-Folder Toggle

- Toggle button in the Documents tab toolbar: "Group by folder" (off by default; localStorage key: `kb_group_by_folder`).
- When on: documents list is rendered as collapsible groups, one per folder slug, with documents alphabetically sorted within each group. Documents with `folder IS NULL` are collected into a trailing group labelled "No folder" — this group is hidden for non-admin users.
- When off: flat list (current behaviour).

#### Auto-Organize Section (admin-gated, collapsible)

Rendered below the folder tree sidebar, visible only to admins.

**Header row**:
```
Auto-Organize  [Run classification]  [spinner when running]
N articles have no folder assigned
```

**Suggestions table** (shown when unresolved suggestions exist):

| Column | Notes |
|--------|-------|
| Article | Linked title |
| Current folder | "None" if unassigned |
| Suggested folder | Folder slug |
| Confidence | Percentage, e.g. "95%" |
| Reason | "Filename pattern" / "doc_type" / "Ollama" |
| Actions | [Apply] [Dismiss] |

**Batch action bar** (shown when suggestions exist):
```
[Apply all ≥ 0.80 confidence (N suggestions)]
```

---

## 5. Shared Infrastructure

### 5.1 doc_embeddings Virtual Table

`doc_embeddings` is the sole shared dependency between Part 1 and Part 2.

- Created once at DB migration time (alongside `doc_similarities` and `folder_suggestions`).
- Written by `_fetch_and_embed_one()` in `server.py`: after marking `embed_status='done'` and calling `conn.commit()`, calls `_compute_doc_embedding(doc_id, conn)` in a new connection.
- Read by the similarity detection scan (KNN queries).
- Read by nothing in Part 2 directly — Part 2 uses only the cascade classifier (filename/doc_type/Ollama).

### 5.2 Integration with Embedding Worker

`_fetch_and_embed_one()` in `server.py` is the integration point. It is a **sync function running in a daemon thread** — `asyncio.create_task()` is not available here.

Extend `_fetch_and_embed_one()` by replacing the `return True` at line 906 (the line immediately after `conn.commit()` that marks `embed_status='done'`) with the following. The new blocks must be **outside** the inner `try/except` that guards chunk embedding — so a failure here does not trigger `_handle_embed_failure` for a doc already marked `done`.

The outer `_fetch_and_embed_one` body is nested inside a `try:` (line 860) → `with _conn(load_vec=True) as conn:` (line 861). The new blocks must sit **inside that outer `with` block but outside the inner `try/except`**. In the actual file this is 12-space indent: 4 (outer try) + 4 (with) + 4 (code). The code sample below uses a structural comment to show this; follow the comment markers, not the displayed indentation in isolation.

```python
# Shown with correct indentation inside _fetch_and_embed_one.
# Outer structure (abridged for clarity):
#
#   try:
#       with _conn(load_vec=True) as conn:    ← outer with (conn still open below)
#           ...
#           try:                              ← inner try (guards chunk embed)
#               ...
#               conn.commit()                ← line 905 (marks embed_status='done')
#               # DELETE the `return True` that was here (line 906)
#           except Exception as exc:
#               _handle_embed_failure(...)
#               return True
#           # ↓ NEW CODE HERE — 8-space indent, inside outer with, outside inner try
#           try:
#               ...
#           ...
#           return True                      ← moved here from line 906
#   except sqlite3.OperationalError:
#       return False

            # Both blocks below are outside the inner try/except.
            # Failures here do not re-mark an already-done doc as failed.

            # Compute mean-pooled doc embedding in a fresh connection.
            # The outer conn is still open but has committed — a second writer is safe in WAL mode.
            # _conn context manager auto-commits on clean exit.
            try:
                with _conn(load_vec=True) as embed_conn:
                    from similarity import _compute_doc_embedding
                    _compute_doc_embedding(row["doc_id"], embed_conn)
            except Exception as exc:
                _logger.warning(
                    f"Embed worker: doc_embedding failed doc_id={row['doc_id']}: {exc}"
                )
                # Non-fatal — doc stays embed_status='done'; rescan will backfill later

            # Spawn incremental similarity scan in a daemon thread.
            # Pass _conn and _logger to avoid circular import (similarity.py cannot import server.py).
            # Add `from similarity import _run_incremental_similarity_scan` at server.py module level.
            try:
                threading.Thread(
                    target=_run_incremental_similarity_scan,
                    args=(row["doc_id"], _conn, _logger),
                    daemon=True
                ).start()
            except Exception as exc:
                _logger.warning(
                    f"Embed worker: similarity scan spawn failed doc_id={row['doc_id']}: {exc}"
                )

            return True   # ← replaces the original line 906 `return True`
```

`_run_incremental_similarity_scan(doc_id, conn_factory, logger)` is a **sync** function — it opens its own connection via `conn_factory(load_vec=True)` internally and must never reuse the embedding worker's `conn`. It performs a KNN query for the single newly embedded document, applies thresholds, and inserts new pairs. It must catch all exceptions internally and log them without re-raising.

**Note on write contention**: the `embed_conn` block opens a second write connection while the outer `conn` is still open. Additionally, each successive doc in the queue spawns a new `_run_incremental_similarity_scan` daemon thread, so multiple similarity-scan threads may be writing to `doc_similarities` concurrently with the next embedding iteration's `embed_conn` write. In WAL mode with `busy_timeout=5000`, this is safe — the 5-second retry window covers all concurrent write contention. `busy_timeout` is configured in `server.py` at line 632 (`c.execute("PRAGMA busy_timeout = 5000")`). No code change is needed; this note is for implementer awareness.

**Incremental scan vs. full scan**: incremental scan threads spawned by `_fetch_and_embed_one` do **not** check `_SIM_SCAN_RUNNING` before spawning. `INSERT OR IGNORE` handles any duplicates that arise when both a full scan and an incremental thread scan the same document. No coordination logic needed.

### 5.3 Migration Strategy

**Call site**: `_ensure_content_management_schema()` must be called in `_run_initial_index` **before** `build_index(...)` and before `_embed_schema_ready.set()`. Placing it before `build_index` (alongside `_ensure_embed_schema` and `_ensure_quality_schema`) ensures the schema is created even if indexing fails — matching the established pattern. If placed after `build_index` (inside the try block), a `build_index` exception skips schema creation but `_embed_schema_ready.set()` still fires in the `finally`, causing the embedding worker to attempt writes to a non-existent `doc_embeddings` table.

```python
_ensure_embed_schema()
_ensure_quality_schema()
_ensure_content_management_schema()   # ← add here, BEFORE build_index
build_index(REPO_ROOT, DB_PATH, ...)
# ...
_embed_schema_ready.set()             # signal embed worker only after all schema migrations done
```

**Two-connection pattern**: `_ensure_content_management_schema()` needs two separate internal connections — `load_vec=False` for the normal SQLite DDL steps, and `load_vec=True` for the `CREATE VIRTUAL TABLE ... USING vec0(...)` step (the vec0 extension must be loaded for that statement to succeed):

```python
def _ensure_content_management_schema() -> None:
    import embedder
    embed_dim = embedder.MODEL_DIM
    vec0_available = False  # initialized here — avoids UnboundLocalError if an unexpected exception
                            # escapes the with-block before the try/else sets it

    # Step 1 — Create doc_embeddings virtual table (requires vec0 extension)
    with _conn(load_vec=True) as conn:
        # Dimension mismatch guard: if stored embed_dim differs from current model,
        # the existing table has the wrong slot width — drop it so it is recreated below.
        # On first install meta may not exist yet (build_index creates it) — guard with try/except.
        try:
            stored = conn.execute("SELECT value FROM meta WHERE key = 'embed_dim'").fetchone()
        except sqlite3.OperationalError:
            stored = None  # meta not yet created — fresh install, skip mismatch check
        if stored and stored["value"] != str(embed_dim):
            conn.execute("DROP TABLE IF EXISTS doc_embeddings")
        try:
            conn.execute(
                f"CREATE VIRTUAL TABLE IF NOT EXISTS doc_embeddings "
                f"USING vec0(doc_id INTEGER PRIMARY KEY, embedding FLOAT[{embed_dim}])"
            )
        except sqlite3.OperationalError as e:
            # sqlite-vec extension not installed or failed to load — degrade gracefully.
            # Similarity detection will be unavailable until the extension is present.
            _logger.warning("doc_embeddings table creation failed (sqlite-vec not available?): %s", e)
            vec0_available = False
        else:
            vec0_available = True

    # Steps 2–6 — Normal SQLite DDL (no vec0 needed)
    # folder_suggestions, ALTER TABLE columns, and indexes proceed regardless of vec0 availability.
    # doc_similarities is gated: it is semantically tied to doc_embeddings and not useful without it.
    with _conn(load_vec=False) as conn:
        # ALTER TABLE does not support IF NOT EXISTS — mirror _ensure_embed_schema pattern
        for col_ddl in [
            "ALTER TABLE documents ADD COLUMN folder TEXT",
            "ALTER TABLE documents ADD COLUMN folder_confidence FLOAT",
        ]:
            try:
                conn.execute(col_ddl)
            except sqlite3.OperationalError as e:
                if "duplicate column" not in str(e).lower():
                    raise

        if vec0_available:
            conn.execute("""
            CREATE TABLE IF NOT EXISTS doc_similarities (
              id             INTEGER PRIMARY KEY AUTOINCREMENT,
              source_doc_id  INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
              similar_doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
              similarity     FLOAT NOT NULL,
              detected_at    TEXT NOT NULL DEFAULT (datetime('now','utc')),
              dismissed      BOOL NOT NULL DEFAULT 0,
              dismissed_at   TEXT,
              UNIQUE(source_doc_id, similar_doc_id),
              CHECK(source_doc_id < similar_doc_id)
            )""")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS folder_suggestions (
              id               INTEGER PRIMARY KEY AUTOINCREMENT,
              doc_id           INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
              suggested_folder TEXT NOT NULL,
              confidence       FLOAT NOT NULL,
              reason           TEXT NOT NULL CHECK(reason IN ('filename_pattern','doc_type','ollama')),
              created_at       TEXT NOT NULL DEFAULT (datetime('now','utc')),
              applied          BOOL NOT NULL DEFAULT 0,
              applied_at       TEXT,
              UNIQUE(doc_id)
            )""")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_documents_folder ON documents(folder) WHERE folder IS NOT NULL"
        )
        if vec0_available:
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_doc_sim_sim ON doc_similarities(similarity DESC) WHERE dismissed = 0"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_doc_sim_similar_doc ON doc_similarities(similar_doc_id)"
            )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_folder_suggestions_applied ON folder_suggestions(applied, confidence DESC)"
        )
```

**Model change handling**: `indexer.py/_check_model_identity()` already DROPs and recreates `chunks_vec` when the embedding model changes (line ~328). Extend it to also execute `conn.execute("DROP TABLE IF EXISTS doc_embeddings")` alongside the `chunks_vec` drop — `_ensure_content_management_schema()` will recreate it at the correct dimension on the next startup. Failure to do this causes a silent dimension mismatch: 768-float vectors inserted into a 384-slot table raise a sqlite-vec error, silently caught by the embedding worker, leaving `doc_embeddings` forever empty after a model upgrade.

---

## 6. Testing Checklist

### 6.1 Similarity Detection

- [ ] `_compute_doc_embedding` produces unit-normalized vector (L2 norm ≈ 1.0 after normalization)
- [ ] KNN query returns at most k=10 results per document
- [ ] Distance-to-similarity formula: known L2 distance inputs produce correct cosine similarity output
- [ ] Pair ordering invariant: all stored pairs have `source_doc_id < similar_doc_id`
- [ ] `INSERT OR IGNORE` prevents duplicate pairs on repeated scans
- [ ] `similarity >= 0.92` rows labelled `likely_duplicate` in API response
- [ ] `0.75 <= similarity < 0.92` rows labelled `similar`
- [ ] Pairs below 0.75 are not stored
- [ ] `ON DELETE CASCADE`: deleting a document removes its pairs from `doc_similarities`
- [ ] `GET /similarities?dismissed=false` excludes dismissed pairs
- [ ] `GET /similarities/summary` counts match unfiltered table
- [ ] `POST /similarities/{id}/dismiss` sets dismissed=1, dismissed_at is set
- [ ] `DELETE /similarities/{id}/delete-one?keep=source` deletes the `similar_doc_id` document
- [ ] `DELETE /similarities/{id}/delete-one?keep=similar` deletes the `source_doc_id` document
- [ ] `/detect-similarities` returns 202 and runs in background
- [ ] Warning surfaced when `embed_status != 'done'` docs exist at scan time
- [ ] GET /similarities with concurrent requests does not block — asyncio.to_thread used

### 6.2 Auto-Organization

- [ ] Filename pattern match returns confidence=1.0, reason='filename_pattern'
- [ ] `TM_SOME_ARTICLE.md` classifies to `teachable-moments`
- [ ] `TM_65_SOME_PATTERN.md` classifies to `teachable-moments` (TM_ prefix wins over PATTERN keyword — order matters)
- [ ] `HOW_TO_INSTALL.md` classifies to `instructions`
- [ ] `SOME_PATTERN_EXAMPLE.md` classifies to `patterns`
- [ ] `doc_type='teachable_moment'` with no filename match → `teachable-moments` (underscore/hyphen mapping)
- [ ] `doc_type='guide'` → `guides` (no filename patterns exist for guides)
- [ ] Unknown doc_type + no filename match → Ollama called
- [ ] Ollama parse failure → no suggestion stored; WARNING logged
- [ ] Ollama invalid slug → no suggestion stored
- [ ] Ollama confidence out of range → no suggestion stored
- [ ] `POST /organize/apply/{id}` updates `documents.folder` and marks suggestion applied
- [ ] `POST /organize/apply-batch?min_confidence=0.80` applies all qualifying suggestions atomically
- [ ] Batch apply is transactional: partial failure rolls back entire batch
- [ ] `GET /folders` excludes slugs with 0 assigned documents
- [ ] `GET /folders/suggestions?min_confidence=0.80` filters by confidence
- [ ] Folder tree sidebar renders correct counts from `/folders`
- [ ] Group-by-folder toggle persists to localStorage
- [ ] "No folder (N)" counter reflects documents with `folder IS NULL`
- [ ] Re-running classify does not create duplicate suggestions (existing unapplied entries are replaced)
- [ ] `DELETE /folders/suggestions/{id}` removes the row; doc keeps `folder=NULL`
- [ ] Dismissed suggestion does not reappear in `GET /folders/suggestions` (row deleted)
- [ ] GET /folders/suggestions with concurrent requests does not block — asyncio.to_thread used

### 6.3 Integration Tests

- [ ] Full pipeline: embed doc → `_compute_doc_embedding` called → `doc_embeddings` row created
- [ ] Full pipeline: two near-identical docs → similarity pair stored → appears in `/similarities`
- [ ] Full pipeline: classify doc → suggestion created → apply → `documents.folder` updated
- [ ] Deleting a document cascades (via FK) to: `doc_similarities`, `folder_suggestions` (normal tables — cascade works)
- [ ] Deleting a document removes `doc_embeddings` row via explicit application-code delete in `indexer.py/_delete_doc()` (vec0 ignores FK cascade)

---

## 7. File Change Summary

**Architecture note**: `server.py` is a monolithic FastMCP server (~5,800 lines). All routes and migration helpers live there. `ui.html` contains the complete UI (embedded JS + CSS). New logic modules follow the pattern of `embedder.py`, `indexer.py`, and `format_checker.py` — separate `.py` files imported by `server.py`.

**New module-level globals** (add in `server.py` at lines ~137–138, after `_smart_reformat_lock` in the existing globals block):

```python
_SIM_SCAN_RUNNING  = False              # True while /detect-similarities full scan is active
_sim_scan_lock     = threading.Lock()   # guards _SIM_SCAN_RUNNING
_CLASSIFY_RUNNING  = False              # True while /organize/classify batch is active
_classify_lock     = threading.Lock()   # guards _CLASSIFY_RUNNING
```

**Dependency injection (REQUIRED — prevents circular import)**: `similarity.py` and `folders.py` must NOT import from `server.py`. Symbols such as `_conn`, `_logger`, and `_sync_ollama_generate` that are needed inside these modules must be **passed as parameters** — matching the `indexer.py` pattern where `conn` is passed to every function. Specifically:
- `_compute_doc_embedding(doc_id, conn)` — `conn` passed in; numpy/sqlite_vec imported locally. **Does not commit** — caller is responsible for committing the transaction.
- `_run_incremental_similarity_scan(doc_id, conn_factory, logger)` — receives `_conn` (the server's connection factory) and `_logger`; opens its own `conn_factory(load_vec=True)` internally; never reuses the embedding worker's connection
- `classify_document(doc, ollama_fn, logger)` — receives the Ollama callable (`_sync_ollama_generate`) and logger; no DB access needed

**`run_full_similarity_scan(conn_factory, logger)` — implementation spec**:

This is the function called by `POST /detect-similarities`. It runs as a `threading.Thread` target (sync, no event loop). The route handler sets `_SIM_SCAN_RUNNING = True` before spawning; the function must clear it in a `finally` block:

```python
def run_full_similarity_scan(conn_factory, logger, done_callback=None) -> None:
    """Full corpus KNN rescan. Runs in a daemon thread spawned by the server.py route handler.
    done_callback: callable with no args — called in finally to clear _SIM_SCAN_RUNNING.
    similarity.py must NOT import server.py globals; the flag is cleared via this callback.
    """
    # See Recommended pattern below for how the route handler wires done_callback.
    ...
```

**Recommended pattern** (avoids circular import for flag management):

```python
# In server.py route handler for POST /detect-similarities:
global _SIM_SCAN_RUNNING
with _sim_scan_lock:
    if _SIM_SCAN_RUNNING:
        return JSONResponse({"error": "Scan already running"}, status_code=409)
    _SIM_SCAN_RUNNING = True

def _done():
    global _SIM_SCAN_RUNNING
    with _sim_scan_lock:
        _SIM_SCAN_RUNNING = False

from similarity import run_full_similarity_scan
threading.Thread(
    target=run_full_similarity_scan,
    args=(_conn, _logger, _done),   # _conn is the server's connection factory
    daemon=True
).start()

# In similarity.py:
def run_full_similarity_scan(conn_factory, logger, done_callback=None) -> None:
    try:
        # 1. Backfill doc_embeddings for embed_status='done' docs with no row (§3.4 backfill pattern)
        # 2. Fetch all doc_ids from doc_embeddings
        # 3. For each doc_id: KNN query (k=10), threshold filter, INSERT OR IGNORE into doc_similarities
        # 4. Log progress every 50 docs
        with conn_factory(load_vec=True) as conn:
            # backfill (§3.4 code block)
            ...
        # doc_embeddings is a vec0 virtual table — must use load_vec=True to query it
        with conn_factory(load_vec=True) as conn:
            all_ids = [r["doc_id"] for r in conn.execute("SELECT doc_id FROM doc_embeddings").fetchall()]
        for doc_id in all_ids:
            try:
                with conn_factory(load_vec=True) as conn:
                    _run_knn_and_store(doc_id, conn, logger)
            except Exception as exc:
                logger.warning("Full scan: KNN failed for doc_id=%s: %s", doc_id, exc)
    finally:
        if done_callback:
            done_callback()
```

`_run_knn_and_store(doc_id, conn, logger)` is the shared inner function also used by `_run_incremental_similarity_scan`. It performs the KNN query (k=10), converts distance → cosine similarity (formula in §3.2 Step 3), filters by threshold, and executes `INSERT OR IGNORE` for qualifying pairs. This avoids code duplication between incremental and full scan paths.

| File | Change |
|------|--------|
| `knowledge-mcp-server/similarity.py` | **NEW module** (imported by `server.py`): `_compute_doc_embedding(doc_id, conn)`, `_run_incremental_similarity_scan(doc_id, conn_factory, logger)`, `run_full_similarity_scan(conn_factory, logger, done_callback=None)`, `_run_knn_and_store(doc_id, conn, logger)`, `SIM_LIKELY_DUPLICATE=0.92`, `SIM_SIMILAR=0.75` threshold constants |
| `knowledge-mcp-server/folders.py` | **NEW module** (imported by `server.py`): `DOCTYPE_TO_FOLDER`, `VALID_FOLDERS`, `FILENAME_PATTERNS`, `classify_document(doc, ollama_fn, logger)`, `_classify_by_filename`, `_classify_by_doc_type`, `_classify_by_ollama(doc, ollama_fn, logger)`, `_parse_ollama_folder`, `OLLAMA_FOLDER_PROMPT` |
| `knowledge-mcp-server/indexer.py` | Extend `_check_model_identity()` to also DROP/recreate `doc_embeddings` alongside `chunks_vec` on model change |
| `knowledge-mcp-server/server.py` | Extend `_fetch_and_embed_one()` with `_compute_doc_embedding` + thread spawn; add DB migration for 3 new tables + 2 `ALTER TABLE` columns; add 11 new routes (similarities + folders); add `_ensure_content_management_schema()` |
| `knowledge-mcp-server/ui.html` | Add Similar Articles section (Documents tab); folder tree sidebar; group-by-folder toggle; Auto-Organize admin section (embedded JS + CSS in existing `<script>` and `<style>` blocks) |

---

## 8. Effort Estimate

| Area | Estimated Hours |
|------|----------------|
| DB migration + schema | 2h |
| `_compute_doc_embedding` + embedding worker integration | 3h |
| Similarity scan + pair storage | 4h |
| Similarity API (5 endpoints) | 3h |
| Folder classification (3-level cascade + Ollama) | 4h |
| Folder API (6 endpoints) | 3h |
| UI — Similar Articles section | 4h |
| UI — Folder tree + group toggle + Auto-Organize | 5h |
| Tests (unit + integration) | 5h |
| **Total** | **~33h** |
```
