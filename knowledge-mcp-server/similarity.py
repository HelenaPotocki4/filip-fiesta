"""similarity.py — Document-level similarity detection for knowledge-mcp-server.

Must NOT import from server.py. All server-side dependencies (_conn, _logger,
_sync_ollama_generate) are injected as parameters.
"""

from __future__ import annotations

SIM_LIKELY_DUPLICATE_DEFAULT = 0.92
SIM_SIMILAR_DEFAULT = 0.85


# ---------------------------------------------------------------------------
# Step 1 — mean-pool chunk embeddings into a single unit-normalized doc vector
# ---------------------------------------------------------------------------

def _compute_doc_embedding(doc_id: int, conn) -> None:
    """Mean-pool chunk embeddings and insert a unit-normalized doc embedding.

    Does NOT commit — caller is responsible for the transaction.
    conn must be opened with load_vec=True (vec0 extension needed for INSERT).
    """
    import numpy as np
    import sqlite_vec

    rows = conn.execute(
        "SELECT cv.embedding FROM chunks c "
        "JOIN chunks_vec cv ON cv.chunk_id = c.id "
        "WHERE c.doc_id = ?",
        (doc_id,)
    ).fetchall()

    if not rows:
        return

    vecs = [np.frombuffer(r["embedding"], dtype=np.float32) for r in rows]
    # Guard: skip zero-length blobs (corrupt or truncated embeddings)
    vecs = [v for v in vecs if v.size > 0]
    if not vecs:
        return

    mean_vec = np.mean(vecs, axis=0)
    norm = float(np.linalg.norm(mean_vec))
    unit_vec = mean_vec / norm if norm > 0 else mean_vec

    conn.execute(
        "INSERT OR REPLACE INTO doc_embeddings(doc_id, embedding) VALUES (?, ?)",
        (doc_id, sqlite_vec.serialize_float32(unit_vec.tolist()))
    )


# ---------------------------------------------------------------------------
# KNN + pair storage — shared inner function used by both incremental and full scan
# ---------------------------------------------------------------------------

def _run_knn_and_store(doc_id: int, conn, logger, sim_threshold: float = SIM_SIMILAR_DEFAULT) -> None:
    """KNN query for doc_id, threshold filter, INSERT OR IGNORE into doc_similarities.

    conn must be opened with load_vec=True.
    """
    import sqlite_vec

    # Fetch this document's embedding to use as the query vector
    row = conn.execute(
        "SELECT embedding FROM doc_embeddings WHERE doc_id = ?",
        (doc_id,)
    ).fetchone()
    if row is None:
        return  # no embedding yet — skip

    query_vec = row["embedding"]

    # KNN: returns up to k=10 nearest neighbours (includes self — excluded by id check below)
    neighbours = conn.execute(
        "SELECT doc_id, distance FROM doc_embeddings "
        "WHERE embedding MATCH ? AND k = 10",
        (query_vec,)
    ).fetchall()

    for nb in neighbours:
        other_id = nb["doc_id"]
        if other_id == doc_id:
            continue  # skip self

        distance = nb["distance"]
        # For unit-normalized vectors: cos_sim = 1 - (L2_distance^2) / 2
        similarity = 1.0 - (distance ** 2) / 2.0

        if similarity < sim_threshold:
            continue  # below threshold — discard

        # Guard: vec0 does not enforce FK — neighbour may be a stale embedding for a deleted doc.
        exists = conn.execute(
            "SELECT COUNT(*) as n FROM documents WHERE id = ?", (other_id,)
        ).fetchone()["n"]
        if exists == 0:
            continue  # stale vec0 row — skip silently

        # Canonical ordering invariant: always store (lo, hi)
        lo, hi = min(doc_id, other_id), max(doc_id, other_id)

        try:
            conn.execute(
                "INSERT OR IGNORE INTO doc_similarities "
                "(source_doc_id, similar_doc_id, similarity) VALUES (?, ?, ?)",
                (lo, hi, similarity)
            )
        except Exception as exc:
            logger.warning("KNN store: INSERT failed for pair (%s, %s): %s", lo, hi, exc)


# ---------------------------------------------------------------------------
# Incremental scan — triggered after each successful embedding
# ---------------------------------------------------------------------------

def _run_incremental_similarity_scan(doc_id: int, conn_factory, logger, sim_threshold: float = SIM_SIMILAR_DEFAULT) -> None:
    """Run KNN for a single newly embedded document. Catches all exceptions internally."""
    try:
        with conn_factory(load_vec=True) as conn:
            _run_knn_and_store(doc_id, conn, logger, sim_threshold=sim_threshold)
    except Exception as exc:
        logger.warning("Incremental similarity scan failed for doc_id=%s: %s", doc_id, exc)


# ---------------------------------------------------------------------------
# Full scan — triggered by POST /detect-similarities
# ---------------------------------------------------------------------------

def run_full_similarity_scan(conn_factory, logger, done_callback=None, sim_threshold: float = SIM_SIMILAR_DEFAULT, progress_callback=None) -> None:
    """Full corpus KNN rescan. Runs in a daemon thread spawned by the server.py route handler.

    done_callback: callable with no args — called in finally to clear _SIM_SCAN_RUNNING.
    similarity.py must NOT import server.py globals; the flag is cleared via this callback.
    """
    try:
        # Step 0 — remove stale doc_embeddings rows (vec0 has no FK enforcement;
        # documents deleted via the API may leave orphan embedding rows behind).
        # Single anti-join fetches all stale IDs atomically; avoids N round-trips.
        with conn_factory(load_vec=True) as conn:
            stale_ids = [r["doc_id"] for r in conn.execute(
                "SELECT doc_id FROM doc_embeddings "
                "WHERE doc_id NOT IN (SELECT id FROM documents)"
            ).fetchall()]
            for eid in stale_ids:
                conn.execute("DELETE FROM doc_embeddings WHERE doc_id = ?", (eid,))
            if stale_ids:
                conn.commit()
                logger.info(
                    "Full similarity scan: removed %d stale doc_embeddings", len(stale_ids)
                )

        # Step 1 — backfill doc_embeddings for embed_status='done' docs with no row (§3.4)
        with conn_factory(load_vec=True) as conn:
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
            logger.info("Full similarity scan: backfilled %d doc embeddings", len(missing))

        # Step 2 — fetch all doc_ids (must use load_vec=True — doc_embeddings is a vec0 virtual table)
        with conn_factory(load_vec=True) as conn:
            all_ids = [r["doc_id"] for r in conn.execute(
                "SELECT doc_id FROM doc_embeddings"
            ).fetchall()]

        logger.info("Full similarity scan: scanning %d documents", len(all_ids))
        total = len(all_ids)
        if progress_callback:
            progress_callback(0, total)

        # Step 3 — KNN for each doc_id
        for i, doc_id in enumerate(all_ids):
            try:
                with conn_factory(load_vec=True) as conn:
                    _run_knn_and_store(doc_id, conn, logger, sim_threshold=sim_threshold)
            except Exception as exc:
                logger.warning("Full scan: KNN failed for doc_id=%s: %s", doc_id, exc)
            if progress_callback:
                progress_callback(i + 1, total)
            if i % 50 == 49:
                logger.info("Full similarity scan: %d/%d done", i + 1, len(all_ids))

        logger.info("Full similarity scan: complete (%d documents scanned)", len(all_ids))

    finally:
        if done_callback:
            done_callback()
