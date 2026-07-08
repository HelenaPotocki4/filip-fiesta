# BGE-M3 Multi-Retrieval Pattern

**Category**: 🎯 Patterns
**Doc Type**: Pattern
**Tags**: BGE, BGE-M3, Embeddings, Multi-Vector, Sparse Retrieval, Dense Retrieval, ColBERT, Hybrid Ranking, RAG, Multilingual, FlagEmbedding, Python
**Date Added**: 2026-06-05

______________________________________________________________________

## 📋 Summary

BGE-M3 is a 569M-parameter embedding model supporting three simultaneous retrieval modes: dense (semantic), sparse (lexical), and multi-vector (ColBERT-style late interaction). It handles 100+ languages and documents up to 8192 tokens, making it the natural upgrade path from bge-small-en-v1.5 for multilingual, long-document, or hybrid-retrieval scenarios.

______________________________________________________________________

## 1. Three Retrieval Modes

| Mode             | Mechanism                                             | Best for                                |
| ---------------- | ----------------------------------------------------- | --------------------------------------- |
| **Dense**        | Normalised [CLS] token embedding, cosine similarity   | Semantic matching, paraphrase retrieval |
| **Sparse**       | ReLU-weighted token importance scores, term overlap   | Keyword precision, domain vocabulary    |
| **Multi-vector** | Full token embeddings + learnable projection, max-sim | Complex reasoning, long documents       |

All three can run simultaneously in a single forward pass. The hybrid score is:

```text
score = w1 * dense_score + w2 * sparse_score + w3 * multivec_score
```

Weights (w1, w2, w3) are tunable per use case. A common starting point is (1.0, 0.3, 0.3).

______________________________________________________________________

## 2. Implementation Pattern

```python
from FlagEmbedding import BGEM3FlagModel

model = BGEM3FlagModel('BAAI/bge-m3')

# Encode — returns all three modes
output = model.encode(
    sentences,
    return_dense=True,
    return_sparse=True,
    return_colbert_vecs=True,
)

dense_vecs   = output['dense_vecs']      # shape: (N, 1024)
sparse_vecs  = output['lexical_weights'] # dict: token_id → weight
colbert_vecs = output['colbert_vecs']    # shape: (N, seq_len, 1024)
```

For pure dense retrieval (drop-in replacement for bge-small-en-v1.5):

```python
output = model.encode(sentences, return_dense=True)
dense_vecs = output['dense_vecs']
```

______________________________________________________________________

## 3. Key Specifications

| Property                    | Value                           |
| --------------------------- | ------------------------------- |
| Parameters                  | 569M (2.27 GB)                  |
| Embedding dimension (dense) | 1024                            |
| Max input tokens            | 8192                            |
| Languages                   | 100+ (XLM-RoBERTa base)         |
| Query prefix required       | No — M3 uses symmetric encoding |

Unlike BGE v1.5, **M3 does not require an asymmetric query prefix**. The model's training handles query/passage matching without instruction strings.

______________________________________________________________________

## When to Use BGE-M3

| Use case                                       | Recommendation                          |
| ---------------------------------------------- | --------------------------------------- |
| English only, short docs (\<400 words/section) | Stay with bge-small-en-v1.5 (33M, fast) |
| Documents >512 tokens that must not be chunked | Upgrade to M3 (8192-token limit)        |
| Multilingual content                           | Upgrade to M3 (100+ languages)          |
| Need exact keyword matching alongside semantic | Use M3 sparse mode or add BM25          |
| Production latency-sensitive, CPU-only         | Stay with bge-small-en-v1.5             |
| GPU available, quality matters more than speed | Consider M3                             |

______________________________________________________________________

## 5. Sparse Retrieval Detail

The sparse mode assigns importance weights to input tokens. Relevance is computed as the sum of weights for co-occurring terms between query and passage — similar to BM25 but learned rather than formula-driven. This means:

- Unknown vocabulary terms get low weight (no out-of-vocabulary hard failures)
- Frequent meaningless words are naturally downweighted
- Domain-specific terms that appear in both query and passage score high

This mode complements dense retrieval: dense catches paraphrases, sparse catches exact terminology.

______________________________________________________________________

## 6. Multi-Vector (ColBERT-style) Scoring

Instead of compressing the passage to a single vector, multi-vector mode keeps per-token embeddings. The query–passage score is the sum of maximum cosine similarities between each query token and all passage tokens:

```text
score(q, p) = Σ_i max_j(cos(q_token_i, p_token_j))
```

This is computationally heavier at retrieval time but captures fine-grained token-level relevance — especially useful for long documents or queries requiring multi-hop reasoning.

______________________________________________________________________

## 7. Sources

- BGE-M3 documentation: bge-model.com/bge/bge_m3.html
- FlagEmbedding library: github.com/FlagOpen/FlagEmbedding
- Related article: `BGE_V15_ASYMMETRIC_RETRIEVAL_PATTERN.md`
