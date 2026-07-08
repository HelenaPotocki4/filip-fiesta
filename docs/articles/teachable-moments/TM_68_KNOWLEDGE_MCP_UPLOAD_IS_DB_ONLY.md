# TM #68: Knowledge MCP Server Uploads Are DB-Only — No File Is Written to Disk

**Category**: 🐛 Bug Fixes
**Doc Type**: Teachable Moment
**Date Added**: 2026-06-08
**Status**: Active
**Tags**: Knowledge MCP, Upload, DB-only, server.py, \_chunk_and_index_sync, raw_text, documents.content, Architecture

______________________________________________________________________

## What Happened

A spec described injecting a `**Doc Type**:` field into an uploaded article "before writing the file to disk." A reviewer caught this: uploaded articles are never written to disk. The spec was wrong about the architecture.

## The Actual Upload Flow

`_route_upload` in `server.py`:

1. Receives file bytes from the multipart form
1. Extracts text: `raw_text = await asyncio.to_thread(_extract_text_from_bytes, filename, content)`
1. Passes text directly to `_chunk_and_index_sync(filename, title, doc_type, tags, raw_text)`
1. `_chunk_and_index_sync` inserts into DB: `documents.content = raw_text`, `documents.filepath = "_uploaded/{filename}"`

**There is no `path.write_text()` call.** The filepath `_uploaded/{filename}` is a virtual path — it exists only in the DB, not on the filesystem.

## Solution: Inject into raw_text, Not a File

When injecting content into an uploaded article, you must inject into the **`raw_text` string** before passing it to `_chunk_and_index_sync` — not into a file:

```python
# CORRECT — inject into raw_text before DB insert
raw_text = _inject_doc_type_field(raw_text, label)
chunk_count, cap_warning, quality_info = await asyncio.to_thread(
    _chunk_and_index_sync, filename, title, doc_type, tags, raw_text
)

# WRONG — there is no file to write to
path = Path(_REPO_ROOT) / f"_uploaded/{filename}"
path.write_text(raw_text)  # This path doesn't exist
```

## Contrast With Scanned Articles

Articles in scan paths (e.g. `docs/knowledge/knowledge/`) **do** exist as real files. The indexer reads them from disk. Injecting a field into a scanned article requires writing to the actual `.md` file — the DB content is derived from the file, not the other way around.

| Article type            | Where content lives               | How to inject a field                            |
| ----------------------- | --------------------------------- | ------------------------------------------------ |
| Uploaded via UI         | `documents.content` (DB only)     | Modify `raw_text` before `_chunk_and_index_sync` |
| Scanned from filesystem | Real `.md` file → indexed into DB | Write to the `.md` file; re-index picks it up    |

## Why It's Easy to Miss

The variable is named `raw_text` and passed as a string — nothing in the call site suggests it becomes the permanent content record. The `filepath` column stores `_uploaded/filename.md` which looks like a real path. Specs and instructions that say "write the field into the file" make sense for scanned articles but silently fail for uploads — there is no file to write. The abstraction leak is that both article types share the same `documents` table but have fundamentally different content lifecycles: uploads are immutable DB rows; scanned articles are live files.

## Source

Knowledge MCP v2.3.0 spec review — 2026-06-08. Caught during reviewer pass on `FEATURE_DOCTYPE_IN_DOCUMENT_SPEC.md` implementation.
