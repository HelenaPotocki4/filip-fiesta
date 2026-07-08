# sqlite-vec: Correct Embedding Table and Similarity Patterns

**Category**: Pattern
**Date Added**: 2026-06-03
**Status**: Active
**Tags**: sqlite-vec, vec0, embedding, cosine similarity, KNN, Python, knowledge-mcp-server, virtual table

______________________________________________________________________

## Overview

sqlite-vec's `vec0` extension has several non-obvious constraints that cause silent failures or incorrect results when misused. This article covers the three most critical: virtual table requirement for KNN queries, missing FK cascade support, and the correct cosine similarity formula from L2 distance.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Three distinct failure modes arise when using sqlite-vec incorrectly:

1. **Regular table + FLOAT[384]**: Using a normal SQLite table with a `FLOAT[384]` typed column is invalid — `FLOAT[384]` is not a standard SQLite type, and the `WHERE embedding MATCH ? AND k = N` KNN syntax only works on `vec0` virtual tables.

1. **ON DELETE CASCADE on vec0**: `vec0` virtual tables do not support foreign key constraints or triggers. Declaring `REFERENCES documents(id) ON DELETE CASCADE` on a vec0 table is silently ignored — stale vectors accumulate when parent rows are deleted.

1. **`similarity = 1 - distance` for L2**: sqlite-vec's default distance metric is L2 (Euclidean), not cosine. The formula `similarity = 1 - distance` is only valid for cosine distance. Applied to L2 distance, it produces nonsensical negative values for moderately distant vectors.

### When Does This Problem Occur?

When adding document-level embeddings (e.g., mean-pooled chunk vectors) to a knowledge base server using sqlite-vec for chunk-level KNN search.

### Impact

- KNN queries fail with `sqlite3.OperationalError` if using a regular table
- Deleted documents leave ghost vectors in the embedding table, appearing as false KNN matches
- Similarity thresholds are meaningless if the formula is wrong (e.g., threshold 0.92 maps to wrong L2 range)

______________________________________________________________________

## Solution

### 1. Always use `USING vec0` for embedding tables

```sql
-- CORRECT: vec0 virtual table — supports MATCH KNN syntax
CREATE VIRTUAL TABLE IF NOT EXISTS doc_embeddings
  USING vec0(doc_id INTEGER PRIMARY KEY, embedding FLOAT[384]);

-- WRONG: regular table — MATCH won't work
CREATE TABLE IF NOT EXISTS doc_embeddings (
  doc_id    INTEGER PRIMARY KEY,
  embedding FLOAT[384]   -- invalid column type
);
```

KNN query (only works on vec0 tables):

```sql
SELECT doc_id, distance
  FROM doc_embeddings
 WHERE embedding MATCH ?   -- ? = sqlite_vec.serialize_float32(query_vec)
   AND k = 10
 ORDER BY distance;
```

### 2. Handle doc_embeddings deletion in application code

Since `vec0` ignores FK cascade, explicitly delete from the virtual table in the document-deletion path:

```python
def delete_document(doc_id: int, conn) -> None:
    conn.execute("DELETE FROM doc_embeddings WHERE doc_id = ?", (doc_id,))
    conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    conn.commit()
```

Do this before deleting from `documents` to avoid FK violation on other child tables.

### 3. Correct cosine similarity from L2 distance

For unit-normalized vectors, L2 distance and cosine similarity are related by:

```
L2_distance² = 2 × (1 − cosine_similarity)
→ cosine_similarity = 1 − (L2_distance² / 2)
```

This requires vectors to be L2-normalized (unit length) before insertion:

```python
import numpy as np

def insert_doc_embedding(doc_id: int, chunk_vecs: list, conn) -> None:
    # Mean-pool chunk embeddings
    mean_vec = np.mean(chunk_vecs, axis=0)
    # L2-normalize to unit length
    norm = np.linalg.norm(mean_vec)
    unit_vec = mean_vec / norm if norm > 0 else mean_vec
    # Insert
    conn.execute(
        "INSERT OR REPLACE INTO doc_embeddings(doc_id, embedding) VALUES (?, ?)",
        (doc_id, sqlite_vec.serialize_float32(unit_vec.tolist()))
    )

def l2_distance_to_cosine_similarity(distance: float) -> float:
    """Convert sqlite-vec L2 distance to cosine similarity.
    Only valid when both vectors are L2-normalized to unit length."""
    return 1.0 - (distance ** 2) / 2.0
```

### 4. Complete setup checklist

```python
# Always load extension per connection
def _conn(load_vec: bool = True):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    if load_vec:
        conn.load_extension(sqlite_vec.find())  # or _load_sqlite_vec(conn)
    return conn
```

sqlite-vec must be loaded on every new connection — it is not persisted in the DB file.

______________________________________________________________________

## Key Points

| Constraint                                 | Effect if violated                                 |
| ------------------------------------------ | -------------------------------------------------- |
| Must use `vec0` virtual table              | KNN queries fail with OperationalError             |
| No FK cascade on vec0                      | Ghost embeddings accumulate; stale KNN results     |
| Vectors must be unit-normalized for cosine | Wrong similarity values; threshold matching broken |
| Extension loaded per connection            | `OperationalError: no such table: <vec_table>`     |

______________________________________________________________________

## Source

`knowledge-mcp-server/` — discovered during spec review for `KNOWLEDGE_MCP_CONTENT_MANAGEMENT_SPEC.md` (v1.7.0). Reviewer caught 2 BLOCKERs: regular table usage and wrong similarity formula.
