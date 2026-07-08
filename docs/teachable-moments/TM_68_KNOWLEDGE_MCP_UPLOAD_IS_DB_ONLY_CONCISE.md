# TM #68 — Knowledge MCP Server Uploads Are DB-Only — No File Is Written to Disk (Concise)

**Doc Type**: Teachable Moment
**Tags**: Knowledge MCP, Upload, DB-only, server.py, \_chunk_and_index_sync, raw_text, documents.content, Architecture
**Date Added**: 2026-06-08

## What Happened

A spec described injecting a `**Doc Type**:` field into an uploaded article "before writing
the file to disk." A reviewer caught this: uploaded articles are never written to disk — the
spec was wrong about the architecture.

## Root Cause

`_route_upload` in `server.py` extracts text from the uploaded bytes into `raw_text`, then
passes it straight to `_chunk_and_index_sync`, which inserts it into the DB as
`documents.content`, with `documents.filepath` set to a virtual `_uploaded/{filename}` path.
There is no `path.write_text()` call — that filepath exists only in the DB, never on the
filesystem. This contrasts with scanned articles (e.g. `docs/knowledge/knowledge/`), which are
real files that the indexer reads from disk.

## Fix

Inject any field into the `raw_text` string before it is passed to `_chunk_and_index_sync`,
not into a file:

```python
raw_text = _inject_doc_type_field(raw_text, label)
chunk_count, cap_warning, quality_info = await asyncio.to_thread(
    _chunk_and_index_sync, filename, title, doc_type, tags, raw_text
)
```

For scanned articles, inject into the real `.md` file instead — the DB content there is
derived from the file, not the reverse.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_68_KNOWLEDGE_MCP_UPLOAD_IS_DB_ONLY.md`
