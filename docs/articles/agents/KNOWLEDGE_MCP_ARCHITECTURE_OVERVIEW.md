# Knowledge MCP Server — Architecture Overview

**Category**: Best Practice\
**Doc Type**: Pattern
**Date Added**: 2026-06-07\
**Status**: Active\
**Tags**: MCP, knowledge-mcp-server, Architecture, Topic Cards, Ollama, Memory, BGE, FastMCP, Python

______________________________________________________________________

## When to Use

Read this article at the start of any session that touches the knowledge-mcp-server architecture — topic card structure, Ollama integration, memory design, or embedding pipeline. Answers the three architecture questions most commonly re-researched across sessions.

______________________________________________________________________

## Overview

Answers the three most common architecture questions about the knowledge-mcp-server so future sessions don't re-research them:

1. How are topic cards structured and how do they become MCP tool descriptions?
1. Does Ollama receive MCP context (session, conversation, tool history)?
1. Should we implement dedicated MCP memory?

______________________________________________________________________

## Topic Card Architecture

### Card Structure

Topic cards live in `DEFAULT_TOPIC_CARDS` (server.py ~line 272) and are seeded into the `topic_cards` SQLite table on first run. Each card:

```python
{
  "display_name":    "AL Language",
  "tool_name":       "al_language",          # becomes the MCP tool name
  "when_to_use":     "Use for AL/Business Central development...",
  "when_not_to_use": "Not for Python, C#, MAUI...",
  "description":     "<same as when_to_use>", # NOT NULL compat — legacy column
  "filter_types":    None,                    # doc_type filter e.g. ["knowledge"]
  "filter_path":     None,                    # filepath LIKE filter
}
```

### How Cards Become MCP Tools

`_make_card_tool()` (server.py ~line 2185) is called for each card at startup and after any card edit. It:

1. Composes the tool description from `when_to_use` + `when_not_to_use`:
   ```python
   card_desc = when_to_use
   if when_not_to_use:
       card_desc += f"\n\nNot for: {when_not_to_use}"
   ```
1. Sets `_fn.__doc__ = card_desc` — the FastMCP description injection point.
1. Registers the function as an MCP tool. The description string is verbatim what the LLM sees at tool-selection time.

**The tool description IS the routing signal.** Specific, corpus-aware descriptions with negative guidance improve routing accuracy from ~13% (generic) to ~43% (see `MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md`).

### Card Schema Migration Pattern

The `topic_cards` table is evolved via idempotent migrations (meta-key guarded). Each migration:

- Checks `SELECT value FROM meta WHERE key='migration_name'` before running
- Uses `try/except` around each `ALTER TABLE ADD COLUMN` (SQLite raises `OperationalError` if column exists)
- Writes a meta row on completion to prevent re-runs

Active migrations:

- `_migrate_card_filters()` — clears stale `filter_tags` data
- `_migrate_structured_description_v1()` — adds `when_to_use` / `when_not_to_use` columns, backfills from `description`

### UI Editing

Cards are editable via Settings → Cards. The UI sends `when_to_use` (required) and `when_not_to_use` (optional) to `POST /cards` or `PUT /cards/{id}`. The server double-writes: both the new structured column and `description` (to satisfy the NOT NULL constraint on the legacy column).

______________________________________________________________________

## Ollama Integration — Full Isolation

### Short Answer

Ollama receives **only isolated, stateless prompts**. It never sees MCP session IDs, conversation history, Claude's system prompt, tool call history, or user preferences.

### The 8 Ollama Use Cases

| Use Case                 | Endpoint                        | Context Sent                   | Timeout          |
| ------------------------ | ------------------------------- | ------------------------------ | ---------------- |
| Query expansion          | `/search`, `search_knowledge`   | Query string only              | 2–3 s            |
| Format issue suggestion  | `/quality-generate-suggestions` | Issue metadata + document      | 60 s             |
| Section suggestion       | `/doc-suggest-section`          | Doc content + KB examples      | 20 s             |
| Tags suggestion          | `/doc-suggest-tags`             | Doc type + first 2 000 chars   | 15 s             |
| Fence language detection | `/doc-suggest-fence-language`   | Code snippet (500 chars)       | 10 s             |
| Card description suggest | `/cards/suggest`                | Tool name + sample titles      | 15 s             |
| Document classify        | `/organize/classify`            | Title + tags + first 200 chars | 10 s             |
| Smart reformat           | `/document/{id}/smart-reformat` | Per-section Markdown text      | 30 s per section |

### Why Isolation Is Intentional

- **Determinism**: each call is reproducible; no conversation state can alter the output
- **Testability**: unit-testable with a fixed prompt and mocked Ollama response
- **Fallback safety**: query expansion timeout → base search runs anyway; no cascading failure
- **Security**: Claude's system prompt and session data never leave the local MCP process

### Model Configuration

One global model for all use cases:

```python
_OLLAMA_HOST  = os.environ.get("OLLAMA_HOST",  "http://localhost:11434")
_OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "")  # empty = disabled
```

Overridden at runtime via `POST /ollama/config` (saved to the `meta` DB table). Per-use-case model selection is not supported.

______________________________________________________________________

## Embedding: BGE v1.5 (fastembed) vs Ollama

| Aspect       | BGE v1.5 (fastembed)                                               | Ollama                                |
| ------------ | ------------------------------------------------------------------ | ------------------------------------- |
| Purpose      | Sentence embeddings for semantic search                            | Text generation (prompts → text)      |
| Model        | `BAAI/bge-small-en-v1.5` (384-dim ONNX)                            | Configurable (e.g. `phi3`, `mistral`) |
| Framework    | `fastembed` — ONNX, no PyTorch                                     | Ollama HTTP API                       |
| Latency      | ~5 ms per query (after warmup)                                     | 2–60 s per call                       |
| Used for     | Chunk embeddings (`chunks_vec`), doc embeddings (`doc_embeddings`) | Query expansion, generation tasks     |
| Query prefix | `"Represent this sentence for searching relevant passages: "`      | N/A                                   |

**Asymmetric retrieval fix (v1.8.0):** BGE v1.5 is an asymmetric model — query and document are embedded differently. Without the query prefix the query vector is in the wrong part of the embedding space, degrading semantic search quality. Always prepend the prefix to query embeddings; leave document chunk embeddings unchanged.

______________________________________________________________________

## Memory Model — Why No Dedicated MCP Memory

### What "MCP Memory" Would Mean

A dedicated MCP memory resource/tool pair that lets Claude store and retrieve notes across sessions — similar to how Claude's own memory works, but exposed as MCP tools.

### Why We Don't Need It

The knowledge base already functions as long-term memory:

- Persistent across all sessions (SQLite + raw Markdown files)
- Indexed and semantically searchable (`search_knowledge`, domain cards)
- Human-readable and version-controlled in `docs/articles/`

Session-level scratch memory is handled by Claude's context window (in-conversation working memory). There is no gap that a dedicated MCP memory layer would fill without duplicating the existing KB.

### The Two-Tier Memory Model

| Tier          | Storage                                                  | Scope                     | How to Use                                             |
| ------------- | -------------------------------------------------------- | ------------------------- | ------------------------------------------------------ |
| Long-term     | KB articles in `docs/articles/` (SQLite-indexed)         | Cross-session, permanent  | Write a KB article when something is worth remembering |
| Session-level | Claude Code auto-memory (`~/.claude/projects/…/memory/`) | Cross-session user prefs  | Handled by Claude Code's built-in memory system        |
| Working       | Claude's context window                                  | Current conversation only | Everything said in the session                         |

______________________________________________________________________

## Data Flow Summary

```text
Claude (session)
    │
    ├─ MCP tool call: search_knowledge("query")
    │       │
    │       ▼
    │   knowledge-mcp-server (FastMCP)
    │       ├─ FTS5 keyword search (SQLite)
    │       ├─ BGE v1.5 semantic search (sqlite-vec, fastembed)
    │       ├─ RRF fusion → top N results
    │       └─ Optional: Ollama query expansion (isolated HTTP, no MCP context)
    │
    └─ MCP tool call: search_al_language("query")  ← card tool
            │
            ▼
        knowledge-mcp-server — same pipeline, filtered to AL docs
```

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- ✅ Debugging why a domain tool is never called — check the card's `when_to_use` description quality
- ✅ Deciding whether to add MCP memory — answer is no; use KB articles instead
- ✅ Understanding why Ollama results are inconsistent — each call is stateless; no context carries over
- ✅ Adding a new Ollama use case — use `asyncio.to_thread` wrapper, isolated prompt, fixed timeout, fallback path

### When NOT to Apply This Knowledge

- ❌ Finding code symbols or function definitions — use Grep/Serena, not KB search
- ❌ Checking what KB articles exist on a topic — use `search_knowledge` MCP tool, not this article

______________________________________________________________________

## Implementation

The knowledge-mcp-server is implemented as a FastMCP Python server (`server.py`) backed by SQLite with FTS5 and `sqlite-vec`. Topic cards are seeded into the `topic_cards` table on first run; each card maps to one `@mcp.tool` function via `_make_card_tool()`. Ollama calls are wrapped in `asyncio.to_thread` to avoid blocking the async server. The BGE v1.5 embedding model is lazy-loaded on the first search call (not at startup) and unloaded after a configurable idle TTL; it is used for semantic search via cosine similarity; FTS5 handles keyword search with query expansion; results are merged via Reciprocal Rank Fusion (RRF).

______________________________________________________________________

## Related Articles

- `MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md` — why description quality matters for routing
- `BGE_V15_ASYMMETRIC_RETRIEVAL_PATTERN.md` — the query prefix fix in detail
- `FASTMCP_ASYNC_TO_THREAD_PATTERN.md` — how Ollama calls are wrapped in asyncio.to_thread
- `FASTMCP_DASHBOARD_SESSION_AUTH_PATTERN.md` — settings endpoint auth pattern
- `docs/specs/pending/KNOWLEDGE_MCP_TOPIC_CARD_CONSOLIDATION_SPEC.md` — planned card consolidation

______________________________________________________________________

## Version History

| Date       | Version | Changes                                                                   | Author            |
| ---------- | ------- | ------------------------------------------------------------------------- | ----------------- |
| 2026-06-07 | 1.0     | Initial creation — answers three architecture questions from GitHub issue | Claude Sonnet 4.6 |
