# KNOWLEDGE_MCP_SEARCH_QUALITY_SPEC.md

## Status: Planned — Research / Investigation Required
## Priority: High
## Estimated: ~6h (dedup fix ~2h, tag FTS fix ~4h)

---

## Problem Statement

Search returns demonstrably wrong results for specific queries. Confirmed example:

- `search_knowledge("AL interfaces")` → returns **AL Interface + Enum Polymorphism Pattern** (correct, rank #1)
- `search_knowledge("AL Language Interfaces")` → returns **AL Language Development Guide** and **CommitBehavior on Interfaces** ahead of the interface pattern (wrong priority)

Investigation traced this to **two independent root causes** of unequal severity.

---

## Root Cause 1 (PRIMARY) — Duplicate documents inflate RRF score

### Finding

At least 15 documents are indexed **twice** with different `doc_id`s but identical content and title:

| Title | Path A | Path B |
|-------|--------|--------|
| Test Scenario: AL Language Template Update | `docs/knowledge/TEST_SCENARIO_AL_TEMPLATE_UPDATE.md` | `docs/test-scenarios/TEST_SCENARIO_AL_TEMPLATE_UPDATE.md` |
| Verification Checklist: Test Enhancement | `docs/knowledge/VERIFICATION_CHECKLIST.md` | `docs/test-scenarios/VERIFICATION_CHECKLIST.md` |
| User Manual: [Feature Name] | `docs/knowledge/USER_MANUAL_TEMPLATE.md` | `docs/test-scenarios/USER_MANUAL_TEMPLATE.md` |
| [Feature Name] - Implementation Specification | `docs/knowledge/_SPEC_TEMPLATE.md` | `docs/specs/pending/_SPEC_TEMPLATE.md` |
| ... and ~12 more | `docs/knowledge/` | `docs/test-scenarios/` / `docs/patterns/` / `docs/` |

**Root cause**: `docs/knowledge/` is a mirror/copy directory. Both `docs/knowledge/` AND the original source directories are in the scan paths, so every file that lives in both is indexed twice.

### Impact on RRF

RRF scoring is per-chunk-id, then collapsed to doc level by summing. A document with two copies (doc A, doc B) accumulates **twice the RRF contribution** vs a unique document — regardless of BM25 score:

```
"AL Language Interfaces" RRF simulation (FTS only):
  #1 AL Language Development Guide         rrf=0.13030  (many chunks, likely duplicated)
  #2 CommitBehavior on Interfaces          rrf=0.11348  (correct)
  #5 AL Interface + Enum Polymorphism      rrf=0.01613  (correct but demoted)
  #6 Test Scenario: AL Language Template   rrf=0.01587  (doc 6773, duplicate A)
  #7 Test Scenario: AL Language Template   rrf=0.01562  (doc 7521, duplicate B)
```

If deduped: Template Update combined RRF = 0.03149, which would rank it above #5. Without dedup, two separate entries from the same content compete independently but still together outweigh the unique interface pattern at 0.01613.

### Relationship to existing similarity scanner

The v2.0.0 similarity scanner (`doc_similarities` table, cosine similarity) **does detect these duplicates** — same-content files produce cosine similarity ≈ 1.0 and appear in the Duplicates tab. However it acts **after indexing**, so both copies are already in `chunks_fts` and the RRF pipeline sees them both. The scanner is the right tool for semantically similar but distinct articles; it is the wrong tool for literal file duplicates.

### Fix: Content-hash deduplication at index time

At scan/indexing time, compute `SHA-256(file_content)`. If a document with the same hash already exists at a **different path**, skip indexing and record the skip in a new `skipped_duplicates` table (or a `meta`-style log):

```sql
-- new table (idempotent migration)
CREATE TABLE IF NOT EXISTS index_skipped (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    filepath     TEXT NOT NULL,
    skipped_at   TEXT DEFAULT (datetime('now','utc')),
    reason       TEXT NOT NULL,        -- 'duplicate_content'
    duplicate_of TEXT NOT NULL         -- path of the already-indexed file
);
```

### Migration Gate (REQUIRED for existing databases)

`_ensure_schema` in `server.py` exits immediately if the `chunks` table already exists. This means:
- The UNIQUE index on `sha256` will NOT be created on any existing live database via `_ensure_schema`.
- The `docs_fts` virtual table (RC2 fix) will NOT be created on any existing live database via `_ensure_schema`.

**Implementation rule**: Place all new schema additions (new index, new virtual table, new column) in a separate migration block keyed by a version number in the `meta` table:

```python
# In server.py _ensure_schema, after the early-exit guard:
_run_migration(conn, version=2, sql="CREATE UNIQUE INDEX IF NOT EXISTS idx_doc_hash ON documents(sha256)")
_run_migration(conn, version=3, sql="CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(...)")
```

Where `_run_migration(conn, version, sql)` checks `SELECT value FROM meta WHERE key='schema_version'`, runs `sql` if `version > current_version`, then updates `schema_version`. This is idempotent and safe on both fresh and existing databases.

The `sha256` column already exists on `documents` and already holds `SHA-256(file_content)` — do NOT add a new `content_hash` column. Instead, add a UNIQUE index on the existing column via a version-gated migration (see Migration Gate above): `CREATE UNIQUE INDEX IF NOT EXISTS idx_doc_hash ON documents(sha256);`. In `_insert_doc_and_chunks`, catch `IntegrityError` on the UNIQUE violation and record the skip in `index_skipped` rather than raising.

**UI**: add a "Skipped Files" section in the Documents tab (or Settings) showing the `index_skipped` table. User can see which files were excluded and why, without manual investigation.

**Scan path audit (immediate, no code)**: Verify whether `docs/knowledge/` contains any unique files not present elsewhere. If it is a pure mirror, removing it from scan paths resolves all 15+ existing duplicates. Trigger full re-index. The hash guard then prevents recurrence.

---

## Root Cause 2 (SECONDARY) — Tags and document title not indexed in FTS5

### Finding

The FTS5 virtual table only indexes chunk content:

```sql
CREATE VIRTUAL TABLE chunks_fts USING fts5(
    heading_path, chunk_text,      -- ← only these two columns
    content=chunks, content_rowid=id,
    tokenize='porter ascii'
);
```

Document `title` and `tags` columns from the `documents` table are fetched for display but **not used in BM25 scoring**. A document tagged "AL Language" gets no FTS5 boost when a user queries "AL Language", unless that exact phrase also appears in a chunk heading or body.

Concrete effect: "AL Interface + Enum Polymorphism Pattern" has tag `AL Language` — this is directly relevant to an "AL Language Interfaces" query but contributes 0 to its FTS5 rank.

### BM25 column weight analysis

Testing with weighted BM25 (`bm25(chunks_fts, 10, 1)` — heading 10x, content 1x):

```
Query "AL Language Interfaces" — heading-boosted:
  #3 AL Interface + Enum Polymorphism  heading_rank=-11.13  (better heading match)
  #4 Test Scenario: AL Language Tmpl   heading_rank=-11.90  (heading-heavy match)
```

Boosting heading_path already improves relative ranking between these two. The heading for the polymorphism article contains "Interface" (via `heading_path = "AL Interface + Enum Polymorphism Pattern"`), scoring well on the heading dimension.

### Fix

Add a **document-level FTS table** alongside the chunk FTS table:

```sql
CREATE VIRTUAL TABLE docs_fts USING fts5(
    title, tags,
    content=documents, content_rowid=id,
    tokenize='porter ascii'
);
```

**Sync requirement**: `docs_fts` is an external-content FTS5 table. FTS5 external-content tables require manual mirroring — every `INSERT`, `UPDATE`, and `DELETE` on `documents` must be reflected in `docs_fts` with a corresponding `INSERT INTO docs_fts(rowid, title, tags)`, `INSERT INTO docs_fts(docs_fts, rowid, title, tags) VALUES('delete', ...)` pair. Add these calls to `_insert_doc_and_chunks` (in `indexer.py`) and `_delete_doc` (in `server.py`). Without this, the virtual table index becomes stale and returns wrong results silently.

In `_fts_search`, run a parallel query against `docs_fts`, fetch the matching doc_ids, then include those doc_ids in the RRF pipeline with a score multiplier applied before accumulation: title hit → multiply the RRF score by 1.5; tag hit → multiply by 1.2. Standard RRF has no native per-source weight, so the multiplier is applied post-RRF-formula on the `docs_fts` leg before the scores are merged into the chunk-level accumulator. This is the concrete mechanism to implement.

Alternatively (simpler): use weighted BM25 `bm25(chunks_fts, 5.0, 1.0)` to boost heading_path over chunk_text. This partially compensates because headings are derived from document structure and often repeat the title.

---

## Root Cause 3 (TERTIARY) — Low-IDF terms in domain-specific corpus

### Finding

"Language" has near-zero discriminating power in an AL knowledge base — it appears in almost every article (`AL Language X`, `the AL language`, etc.). Adding it to a query adds query terms that match many documents broadly, diluting the specificity advantage of more targeted terms like "Interfaces".

BM25 IDF penalizes high-frequency terms, but they still contribute positively whenever they appear. For a 3-term query `al + languag + interfac`, a document heavy on "languag" can outscore one heavy on "interfac" if "languag" TF is high enough to compensate for the IDF penalty.

### Fix

Extend `_QUERY_STOPWORDS` (currently used only in the LIKE fallback, line 1550) to also be applied in `_sanitize_fts_query`. Add corpus-specific common terms: `{"language", "al", "bc", "microsoft", "development"}`. Note: `"guide"` and `"pattern"` are excluded — they appear in article titles that users search for by type (e.g. "singleton pattern", "getting started guide") and removing them would harm recall for those searches. The user's intent in "AL Language Interfaces" is almost entirely expressed by "Interfaces" — removing "Language" as a stop-word would make the query behave like "AL interfaces" (which returns the correct result).

**Stopword placement**: Stripping must happen inside `_sanitize_fts_query` BEFORE the early-exit guards for structured queries (those containing `AND`, `OR`, `NOT`, or balanced quotes). If stopword stripping runs after those guards, quoted phrases and boolean queries bypass it entirely.

**Caution**: this must be opt-in per-domain. "Python language" is different from "AL language" — the same term is high-IDF in a general KB but low-IDF in a domain-specific one.

---

## Recommended Implementation Order

1. **Immediate (no code)**: Audit `docs/knowledge/` vs other scan dirs. Remove from scan paths if it is a pure mirror, then trigger a full re-index. Verify duplicate count drops to 0.
2. **Short-term (~2h)**: Content-hash dedup guard in `indexer.py` using the existing `sha256` column (UNIQUE index + `IntegrityError` catch + `index_skipped` record). Migration gate in `_ensure_schema`. After implementing: trigger a full re-index to flush existing duplicates from `chunks_fts` via the normal delete-and-reinsert path. **This re-index MUST happen before Step 3.**
3. **Medium-term (~3h)**: Add `docs_fts` document-level FTS table via migration gate; add sync calls to `_insert_doc_and_chunks` and `_delete_doc`; include in `_fts_search` and RRF pipeline with the score-multiplier approach. Only run this after the Step 2 re-index — otherwise `docs_fts` will contain the same duplicate title/tag rows as `chunks_fts`.
4. **Medium-term (~1h)**: Apply `_QUERY_STOPWORDS` in `_sanitize_fts_query` for domain terms; make the list configurable from `meta` table so it can be tuned per-KB.

---

## Validation Queries (run after each fix)

```
search_knowledge("AL interfaces")
  → AL Interface + Enum Polymorphism Pattern must be rank #1

search_knowledge("AL Language Interfaces")
  → AL Interface + Enum Polymorphism Pattern must be rank #1 or #2

search_knowledge("CommitBehavior interfaces")
  → AL Language: CommitBehavior on Interfaces must be rank #1
```
