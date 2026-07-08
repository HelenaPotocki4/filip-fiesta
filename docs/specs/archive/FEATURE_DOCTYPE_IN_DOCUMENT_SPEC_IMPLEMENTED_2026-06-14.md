# Feature Spec: Doc Type Field In Document

**Date**: 2026-06-08  
**Author**: Filip Morić  
**Status**: Implemented  
**Branch**: `feature/doctype-in-document`

---

## Overview

### Problem

Doc type classification is currently invisible inside article files. It is inferred at index time from filename prefixes (`AL_` → `al`, `CSHARP_` → `csharp`, etc.) or assigned by Ollama after upload. This means:

- You cannot tell an article's doc type by reading the file
- Ollama can silently re-classify on rescan
- Adding a new doc type requires adding a new filename prefix rule
- Authors have no direct control over classification

### Goal

Move doc type to an explicit `**Doc Type**:` field in the article header, with a human-readable label. Classification becomes visible, stable, and author-controlled.

### Non-Goals

- Changing the internal `doc_type` key values stored in the DB (they remain `al`, `csharp`, etc.)
- Changing the search API or MCP tool interfaces
- Adding new doc types (out of scope)

---

## Label Mapping

Human-readable labels used in article files, mapped to internal DB keys:

| `**Doc Type**:` value in file | Internal DB key |
|---|---|
| `AL Language` | `al` |
| `C# / .NET` | `csharp` |
| `MAUI` | `maui` |
| `Python` | `python` |
| `Dev Tools & MCP` | `dev_tool` |
| `Teachable Moment` | `teachable_moment` |
| `Instruction` | `instruction` |
| `Pattern` | `pattern` |
| `Knowledge` | `knowledge` |
| `Guide` | `guide` |

This mapping lives in `indexer.py` as `_LABEL_TO_DOCTYPE` and in `format_checker.py` as `_VALID_DOC_TYPE_LABELS`.

---

## Requirements

### Functional

1. Article files contain a `**Doc Type**: <label>` header field with a valid human-readable label.
2. The indexer reads the field from file content and maps it to the internal key; filename prefix rules are removed.
3. A one-time migration writes the current DB doc_type (as human-readable label) back into every article file that does not already have the field.
4. The upload flow presents a doc type picker pre-populated with Ollama's suggestion; the user confirms before the file is saved. The saved file includes the `**Doc Type**:` field.
5. The format checker reports an ERROR for any article missing the `**Doc Type**:` field, and a WARNING if the value is not in the known label list.

### Non-Functional

6. Migration runs at server startup, is idempotent, and completes silently (no user-visible output unless a file cannot be written).
7. Articles updated by migration are re-indexed so the DB reflects the file change.

---

## Technical Design

### 1. Label mapping constants

**`indexer.py`** — add after `_classify_doc_type`:

```python
_LABEL_TO_DOCTYPE: dict[str, str] = {
    "AL Language":       "al",
    "C# / .NET":         "csharp",
    "MAUI":              "maui",
    "Python":            "python",
    "Dev Tools & MCP":   "dev_tool",
    "Teachable Moment":  "teachable_moment",
    "Instruction":       "instruction",
    "Pattern":           "pattern",
    "Knowledge":         "knowledge",
    "Guide":             "guide",
}
_DOCTYPE_TO_LABEL: dict[str, str] = {v: k for k, v in _LABEL_TO_DOCTYPE.items()}
```

**`format_checker.py`** — replace `_PREFIX_TO_DOCTYPE` with a duplicate of the mapping (do NOT import from `indexer.py` — it pulls in sqlite3, embedder, and other DB dependencies; `format_checker.py` must stay standalone):

```python
_LABEL_TO_DOCTYPE: dict[str, str] = {
    "AL Language":       "al",
    "C# / .NET":         "csharp",
    "MAUI":              "maui",
    "Python":            "python",
    "Dev Tools & MCP":   "dev_tool",
    "Teachable Moment":  "teachable_moment",
    "Instruction":       "instruction",
    "Pattern":           "pattern",
    "Knowledge":         "knowledge",
    "Guide":             "guide",
}
_VALID_DOC_TYPE_LABELS: frozenset[str] = frozenset(_LABEL_TO_DOCTYPE.keys())
```

### 2. Indexer changes (`indexer.py`)

Add `_read_doc_type_from_content(raw: str) -> str | None`:

```python
_DOC_TYPE_FIELD_RE = re.compile(r'^\*\*Doc Type\*\*\s*:\s*(.+)$', re.MULTILINE)

def _read_doc_type_from_content(raw: str) -> str | None:
    m = _DOC_TYPE_FIELD_RE.search(raw)
    if not m:
        return None
    label = m.group(1).strip()
    return _LABEL_TO_DOCTYPE.get(label)  # None if unrecognised label
```

Change `_insert_doc_and_chunks` line 498:

```python
# Before:
doc_type = forced_type or _classify_doc_type(path)

# After:
doc_type = forced_type or _read_doc_type_from_content(raw) or "knowledge"
```

Remove `_classify_doc_type()` and `_PREFIX_TO_DOCTYPE` entirely.

`folders.py` `FILENAME_PATTERNS` list still exists for folder routing (not doc_type) — leave it unchanged.

### 3. Format checker changes (`format_checker.py`)

In `_check_metadata()`, add after the Tags check:

```python
# Check **Doc Type** field
doc_type_match = re.search(r'^\*\*Doc Type\*\*\s*:\s*(.+)$', content, re.MULTILINE)
if not doc_type_match:
    issues.append(FormatIssue(
        check_type=CheckType.METADATA, severity=Severity.ERROR,
        issue_code="missing_doc_type", line_no=None,
        description='Article is missing **Doc Type**: field — required for classification. '
                    f'Valid labels: {", ".join(sorted(_VALID_DOC_TYPE_LABELS))}',
    ))
else:
    label = doc_type_match.group(1).strip()
    if label not in _VALID_DOC_TYPE_LABELS:
        issues.append(FormatIssue(
            check_type=CheckType.METADATA, severity=Severity.WARNING,
            issue_code="unknown_doc_type_label", line_no=None,
            description=f'Unknown Doc Type label "{label}". '
                        f'Valid labels: {", ".join(sorted(_VALID_DOC_TYPE_LABELS))}',
        ))
```

Remove the `_PREFIX_TO_DOCTYPE` dict and any code that uses it.

### 4. Migration (`server.py`)

New shared helper (used by both migration and upload):

```python
_DOC_TYPE_FIELD_RE = re.compile(r'^\*\*Doc Type\*\*\s*:', re.MULTILINE)
_CATEGORY_FIELD_RE = re.compile(r'^(\*\*Category\*\*\s*:.+)$', re.MULTILINE)

def _inject_doc_type_field(raw: str, label: str) -> str:
    """Insert **Doc Type**: <label> after **Category**: line, or after first blank line."""
    if _DOC_TYPE_FIELD_RE.search(raw):
        return raw  # already present
    new_field = f"**Doc Type**: {label}"
    if _CATEGORY_FIELD_RE.search(raw):
        return _CATEGORY_FIELD_RE.sub(r'\1\n' + new_field, raw, count=1)
    return raw.replace('\n\n', f'\n{new_field}\n\n', 1)
```

New function `_migrate_doctype_to_file()`, called at startup alongside other migrations:

```python
def _migrate_doctype_to_file() -> None:
    """Write **Doc Type** field into article files that don't have it yet."""
    with _conn(load_vec=False) as conn:
        if conn.execute("SELECT value FROM meta WHERE key='migration_doctype_in_file_v1'").fetchone():
            return
        rows = conn.execute("SELECT filepath, doc_type FROM documents").fetchall()

    repo_root = Path(_REPO_ROOT)
    updated_paths = []
    for row in rows:
        path = repo_root / row["filepath"]
        if not path.exists():
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        label = _DOCTYPE_TO_LABEL.get(row["doc_type"], "Knowledge")
        new_raw = _inject_doc_type_field(raw, label)
        if new_raw is raw:
            continue  # already had the field — _inject_doc_type_field returned same object
        path.write_text(new_raw, encoding="utf-8")
        updated_paths.append(path)

    with _conn(load_vec=False) as conn:
        conn.execute("INSERT INTO meta (key, value) VALUES ('migration_doctype_in_file_v1', '1')")

    if updated_paths:
        _logger.info(f"migration_doctype_in_file_v1: wrote **Doc Type** to {len(updated_paths)} articles")
        _trigger_reindex()  # see note below
```

**`_trigger_reindex()` is new code** — no such helper exists today. Extract it from the inline
`threading.Thread` / `_do_reindex` closure pattern used at `server.py` lines 3950–3973. Creating
this shared helper is part of Phase 4 work.

### 5. Upload flow (`server.py` + `ui.html`)

**Server side** — in `_route_upload`, after `raw_text = await asyncio.to_thread(_extract_text_from_bytes, ...)` and before `_chunk_and_index_sync(...)`:

```python
label = _DOCTYPE_TO_LABEL.get(doc_type, "Knowledge")
raw_text = _inject_doc_type_field(raw_text, label)
```

This embeds the field in `documents.content` (uploaded articles are DB-only; there is no file write to disk — `_chunk_and_index_sync` stores `raw_text` directly as the `content` column). The `doc_type` column is still set correctly from the picker value.

**UI side** — new `POST /api/classify-preview` endpoint (Phase 7, ~1h):
- Accepts `{"title": "...", "tags": "...", "excerpt": "..."}` (first 200 chars of extracted text)
- Calls Ollama via `_classify_by_ollama(doc, ollama_fn=_sync_ollama_generate, logger=_logger)` (from `folders.py`), parses output through `_parse_ollama_classify()` 
- Returns `{"label": "Dev Tools & MCP", "doc_type": "dev_tool", "confidence": 0.87}`
- Falls back to `{"label": "Knowledge", "doc_type": "knowledge", "confidence": 0.0}` if Ollama unavailable
- Called client-side (JS) when the user selects a file — pre-populates the doc_type picker before submit

---

## Article Header Format (after migration)

```markdown
# Article Title

**Category**: Other
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Events, ...
```

`**Doc Type**:` is inserted immediately after the `**Category**:` line by `_inject_doc_type_field`. Article header field order varies across the corpus — `**Category**:` is always the first metadata field and is the reliable anchor. If absent, the field is inserted after the first blank line following the title.

---

## Testing Strategy

1. **Migration idempotency**: Run migration twice on same DB — second run is a no-op (meta key guard).
2. **Indexer reads field**: Create a test article with `**Doc Type**: Dev Tools & MCP` → confirm DB stores `dev_tool`.
3. **Unknown label fallback**: Article with `**Doc Type**: Nonsense` → DB stores `"knowledge"` (fallback).
4. **Missing field**: Article with no `**Doc Type**:` → format checker reports ERROR.
5. **Upload with Ollama suggestion**: Upload a new article → confirm saved file contains `**Doc Type**:` field matching the confirmed picker value.
6. **Forced-type scan paths** (e.g., `.github/` → `instruction`): `forced_type` still takes priority — article in `.github/` gets `instruction` regardless of field content.

---

## Implementation Plan

| Phase | Work | Files |
|---|---|---|
| 1 | Add `_LABEL_TO_DOCTYPE` / `_DOCTYPE_TO_LABEL` constants | `indexer.py` |
| 2 | Add `_read_doc_type_from_content()`, update `_insert_doc_and_chunks`, remove `_classify_doc_type` | `indexer.py` |
| 3 | Duplicate label mapping, add `**Doc Type**` check in `_check_metadata()`, remove `_PREFIX_TO_DOCTYPE` | `format_checker.py` |
| 4 | Extract `_trigger_reindex()` helper; add `_inject_doc_type_field()`; add `_migrate_doctype_to_file()` | `server.py` |
| 5 | Call `_inject_doc_type_field()` on `raw_text` in `_route_upload` before `_chunk_and_index_sync` | `server.py` |
| 6 | Add `POST /api/classify-preview` endpoint using `_classify_by_ollama` + `_parse_ollama_classify` | `server.py` |
| 7 | JS: on file select → call `/api/classify-preview` → pre-populate doc_type picker | `ui.html` (~1h) |

**Estimated effort**: ~5h  
**Version bump**: v2.3.0
