# TM #67: sqlite3.Row Has No `.get()` Method — Use Subscript Access

**Category**: 🐛 Bug Fixes\
**Tags**: Python, SQLite, sqlite3.Row, dict, AttributeError, filter, knowledge-mcp-server\
**Date Added**: 2026-06-07

---

## What Happened

All five language card MCP tools (`search_al_language`, `search_python`, `search_csharp_dotnet`, `search_maui`, `search_dev_tools`) crashed with:

```
'sqlite3.Row' object has no attribute 'get'
```

The post-fusion filter in `_make_card_tool()` was written as if `row` were a dict:

```python
fused = [
    (s, r) for s, r in fused
    if (tag_lower and r.get("tags") and tag_lower in r["tags"].lower())
    or (f_types and r.get("doc_type") in f_types)
]
```

`r.get("tags")` raises `AttributeError` — `sqlite3.Row` objects are not dicts and do not implement `.get()`.

---

## Root Cause

`sqlite3.Row` is a row factory that looks dict-like but is not. It supports:
- `row["col"]` — subscript access (returns `None` for NULL values)
- `row.keys()` — column names

It does NOT support:
- `row.get("col")` — raises `AttributeError`
- `dict(row)` is needed to get a real dict

Because `sqlite3.Row` looks and feels like a dict in most usage, `.get()` is a natural mistake when writing filter logic that needs null-safety.

---

## Fix

Replace `.get()` with direct subscript access. `sqlite3.Row` returns `None` for NULL column values, so the truthiness check still works:

```python
# WRONG — AttributeError
r.get("tags") and tag_lower in r["tags"].lower()

# CORRECT — row["col"] returns None for NULL, falsy check works
r["tags"] and tag_lower in r["tags"].lower()
```

For the `in f_types` check: `None in [...]` evaluates to `False`, so `r["doc_type"] in f_types` is safe even when `doc_type` is NULL.

---

## Rule

> **Never call `.get()` on a `sqlite3.Row`.** Use `row["col"]` directly. NULL → `None` → falsy. This is sufficient for null-guards in filters.

If you genuinely need a dict (e.g. to serialize or pass to another function that calls `.get()`), materialize with `dict(row)` at the call site. See also TM #61 for the related `sqlite3.Row` lifetime issue in async generators.

---

**Session**: 2026-06-07\
**Spotted in**: `knowledge-mcp-server/server.py` — `_make_card_tool()` post-fusion OR filter
