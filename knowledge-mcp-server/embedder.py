"""Shared embedding helpers for the knowledge MCP server.

Uses FlagEmbedding (BAAI/bge-m3) for dense + sparse embeddings.
The model is loaded lazily on first use. Call unload_model() to release RAM.
"""

from __future__ import annotations

import threading
from pathlib import Path

import numpy as np

MODEL_NAME = "BAAI/bge-m3"
_CACHE_DIR = str(Path(__file__).resolve().parent / "model_cache")
MODEL_DIM = 1024

_model = None
_FTS_ONLY = False
_model_lock = threading.Lock()


def _get_model():
    global _model
    if _FTS_ONLY:
        raise RuntimeError("Semantic search disabled (--fts-only mode).")
    with _model_lock:
        if _model is None:
            from FlagEmbedding import BGEM3FlagModel
            print(f"  Loading embedding model '{MODEL_NAME}'...")
            _model = BGEM3FlagModel(MODEL_NAME, use_fp16=True, cache_dir=_CACHE_DIR)
        return _model


def unload_model() -> None:
    """Release the embedding model from RAM. Thread-safe."""
    global _model
    if _FTS_ONLY:
        return
    with _model_lock:
        if _model is not None:
            print("  Embedding model unloaded.")
            _model = None


def embed(texts: list[str]) -> list[np.ndarray]:
    """Return a float32 dense embedding vector for each text (corpus encoding).
    Returns empty list in fts-only mode."""
    if _FTS_ONLY:
        return []
    model = _get_model()
    output = model.encode(
        texts,
        batch_size=12,
        max_length=8192,
        return_dense=True,
        return_sparse=False,
        return_colbert_vecs=False,
    )
    return [np.array(v, dtype=np.float32) for v in output["dense_vecs"]]


def embed_one(text: str) -> np.ndarray:
    """Return a single float32 dense embedding vector (corpus encoding).
    Returns zero vector in fts-only mode."""
    if _FTS_ONLY:
        return np.zeros(MODEL_DIM, dtype=np.float32)
    return embed([text])[0]


def embed_both(texts: list[str]) -> tuple[list[np.ndarray], list[dict[str, float]]]:
    """Single forward pass returning (dense_vecs, sparse_weights).
    Use for indexing — avoids running the model twice per batch."""
    if _FTS_ONLY:
        return [], []
    model = _get_model()
    output = model.encode(
        texts,
        batch_size=12,
        max_length=8192,
        return_dense=True,
        return_sparse=True,
        return_colbert_vecs=False,
    )
    dense = [np.array(v, dtype=np.float32) for v in output["dense_vecs"]]
    sparse = output["lexical_weights"]
    return dense, sparse


def embed_one_query(text: str) -> np.ndarray:
    """Dense embedding for a search query (symmetric — no instruction prefix needed for M3).
    Returns zero vector in fts-only mode."""
    if _FTS_ONLY:
        return np.zeros(MODEL_DIM, dtype=np.float32)
    model = _get_model()
    output = model.encode_queries(
        [text],
        batch_size=1,
        max_length=512,
        return_dense=True,
        return_sparse=False,
        return_colbert_vecs=False,
    )
    return np.array(output["dense_vecs"][0], dtype=np.float32)


def embed_sparse_one(text: str) -> dict[str, float]:
    """Sparse lexical weights for a single search query.
    Returns empty dict in fts-only mode."""
    if _FTS_ONLY:
        return {}
    model = _get_model()
    output = model.encode_queries(
        [text],
        batch_size=1,
        max_length=512,
        return_dense=False,
        return_sparse=True,
        return_colbert_vecs=False,
    )
    return dict(output["lexical_weights"][0])
