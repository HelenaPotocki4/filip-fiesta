# BGE v1.5 Asymmetric Retrieval Pattern

**Category**: 🎯 Patterns
**Doc Type**: Pattern
**Tags**: BGE, bge-small-en-v1.5, Embeddings, Asymmetric Retrieval, Vector Search, RAG, Semantic Search, Query Prefix, knowledge-mcp-server, Python
**Date Added**: 2026-06-05

______________________________________________________________________

## 📋 Summary

BAAI/bge-small-en-v1.5 uses *asymmetric retrieval* — queries and passages are embedded differently. Queries must be prefixed with an instruction string; passages must be stored raw. Omitting the query prefix embeds queries in the wrong vector space, degrading recall across all searches. This is the single highest-impact tuning available for the model.

______________________________________________________________________

## 1. The Asymmetric Retrieval Rule

BGE v1.5 is trained with a bi-encoder architecture. During training, queries and passages were embedded with different strategies:

| Operation         | Input to model                  |
| ----------------- | ------------------------------- |
| **Index passage** | Raw text — no prefix            |
| **Search query**  | Instruction prefix + query text |

The prefix that bge-small-en-v1.5 expects:

```text
"Represent this sentence for searching relevant passages: "
```

Note the trailing space — the instruction and query text are concatenated directly.

**What happens without it**: The query embedding lands in a different region of the 384-dimensional vector space than where the matching passages are clustered. Cosine similarity scores drop, and semantically correct passages rank below irrelevant ones.

______________________________________________________________________

## 2. Implementation Pattern (Python / knowledge-mcp-server)

```python
from embedder import embed_one

# CORRECT — asymmetric: query gets prefix, passage does not
def _semantic_search(query: str, ...) -> list:
    qvec = embed_one("Represent this sentence for searching relevant passages: " + query)
    # ... cosine similarity search against stored passage embeddings ...

def _index_passage(text: str) -> np.ndarray:
    return embed_one(text)  # raw — no prefix
```

The prefix must be applied at the **search call site only**. Document embedding during indexing must not receive the prefix.

______________________________________________________________________

## 3. The 512-Token Hard Ceiling

bge-small-en-v1.5 has a strict 512-token context window (~400 words / ~2000 characters of prose). Content exceeding this is **silently truncated** — the model does not error; it just stops encoding at token 512.

**Effect on chunks**: If a section of an article is longer than ~2000 characters, the indexer splits it into overlapping chunks. The second chunk does not include the section heading, so its embedding has no context about what section it belongs to.

**Mitigation**:

- Keep individual `##` sections under ~2000 characters of prose
- Configure chunk overlap (`chunk_overlap_chars`) to preserve some cross-chunk context
- The `format_checker.py` quality checker emits a `chunk_too_large` WARNING for oversized sections

______________________________________________________________________

## When to Use BGE v1.5 — Model Families

| Variant           | Params | Embedding Dim | Notes                           |
| ----------------- | ------ | ------------- | ------------------------------- |
| bge-small-en-v1.5 | 33M    | 384           | Used in knowledge-mcp-server    |
| bge-base-en-v1.5  | 109M   | 768           | Higher quality, more memory     |
| bge-large-en-v1.5 | 335M   | 1024          | Best quality in the v1.5 family |

v1.5 specifically improved retrieval-without-instruction performance for symmetric tasks while preserving instruction-based asymmetric retrieval for query/passage workloads.

Use BGE v1.5 when: English-only content, documents fit within 512 tokens per section, CPU-only deployment, or latency is critical. Upgrade to BGE-M3 for multilingual content or documents exceeding the token ceiling.

______________________________________________________________________

## 5. Common Failure Modes

| Symptom                                                     | Root cause                        | Fix                                                                  |
| ----------------------------------------------------------- | --------------------------------- | -------------------------------------------------------------------- |
| Search returns vaguely relevant but not best-match articles | Query prefix missing              | Add instruction prefix to `embed_one()` call in `_semantic_search()` |
| Long article sections never return as top hits              | Section split mid-text by indexer | Break section into smaller `##` subsections                          |
| Vocabulary-specific queries miss exact-match content        | Vector search; no FTS5 match      | Check if FTS5 is also enabled (hybrid search)                        |

______________________________________________________________________

## 6. Relationship to Other Search Strategies

BGE v1.5 dense retrieval pairs well with BM25/FTS5 keyword search via Reciprocal Rank Fusion (RRF). The hybrid approach compensates for the model's domain vocabulary gaps while benefiting from semantic generalisation.

For multilingual needs or documents >512 tokens, consider BGE-M3 (see `BGE_M3_MULTI_RETRIEVAL_PATTERN.md`).

______________________________________________________________________

## 7. Sources

- BAAI BGE model documentation: bge-model.com
- MTEB benchmark evaluation framework
- Quality spec: `docs/specs/Quality spec.md`
- Implementation: `knowledge-mcp-server/server.py` → `_semantic_search()`
