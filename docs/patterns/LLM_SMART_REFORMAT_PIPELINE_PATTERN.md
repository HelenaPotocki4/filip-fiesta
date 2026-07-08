# LLM Smart Reformat Pipeline Pattern

**Category**: ⭐ Best Practices\
**Tags**: LLM, Ollama, Markdown, mdformat, FastMCP, Python, Refactoring, Single-Point-of-Code\
**Date Added**: 2026-06-05

______________________________________________________________________

## Overview

A hybrid pipeline for fixing structurally broken Markdown documents: rule-based formatter first (instant, handles syntax), then LLM structural linter per-section (fixes heading hierarchy, bullet nesting). A single sync helper function is shared between the interactive preview route and the batch worker — no pipeline duplication.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Rule-based Markdown formatters (e.g. `mdformat`) fix syntax issues (whitespace, code fences, tables) but cannot fix semantic structure problems: wrong heading hierarchy, scrambled section order, fragmented paragraphs broken across bad headings. An LLM can fix these, but sending a full article to an LLM risks context overflow, hallucination of content, and slow response times.

### When Does This Problem Occur?

- KB articles edited manually in source with inconsistent heading levels
- Documents imported from other systems with broken structure
- Auto-generated content with correct facts but poor Markdown organization

### Impact

- Articles fail quality checks despite correct content
- Readers see malformed heading trees and unreadable outline flow
- Rule-based auto-format scores plateau; articles stay below threshold indefinitely

______________________________________________________________________

## Solution

### Approach

Chain three steps, each doing what it does best:

1. **`mdformat` pre-clean** — handles 80% of mechanical issues in milliseconds (code fences, GFM tables, whitespace, list markers). Output is normalized Markdown.
1. **Header-split section rolling** — split the pre-cleaned document on H1/H2 boundaries using a zero-width lookahead regex. Each section fits in the LLM's context window.
1. **Ollama structural pass per section** — strict "Structural Linter" prompt that fixes heading levels and list nesting while preserving every word, URL, code block, and technical term exactly.
1. **Stitch + final mdformat pass** — rejoin sections, run mdformat again for final consistency.

### Single Point of Code

Extract the pipeline into one sync function. Call it via `asyncio.to_thread()` from async routes (for per-article preview) and call it directly from background worker threads (for batch processing). No duplication.

```python
def _run_smart_reformat(doc_id: int) -> tuple[str, str] | None:
    """Single point of code for the smart-reformat pipeline."""
    import re
    try:
        import mdformat as _mdformat
    except ImportError:
        return None

    # Read from disk (fallback to DB)
    with _conn() as conn:
        row = conn.execute("SELECT filepath, content FROM documents WHERE id = ?", (doc_id,)).fetchone()
    if not row:
        return None
    try:
        original = Path(row["filepath"]).read_text(encoding="utf-8")
    except OSError:
        original = row["content"] or ""

    # Step 1: pre-clean
    try:
        pre_cleaned = _mdformat.text(original, extensions=["gfm"], options={"wrap": "keep"})
    except Exception:
        pre_cleaned = original

    # Step 2: split by H1/H2 — lookahead keeps delimiter on right side
    parts = re.split(r"(?=^#{1,2}\s)", pre_cleaned, flags=re.MULTILINE)
    sections = [p for p in parts if p.strip()] or [pre_cleaned]

    # Step 3: Ollama structural pass per section
    reformatted_sections = []
    for section in sections:
        result = _sync_ollama_generate(STRUCTURAL_PROMPT + section, 30.0)
        reformatted_sections.append(result if result else section)  # fallback: keep pre-cleaned

    # Step 4: stitch + final mdformat
    stitched = "\n\n".join(reformatted_sections)
    try:
        reformatted = _mdformat.text(stitched, extensions=["gfm"], options={"wrap": "keep"})
    except Exception:
        reformatted = stitched

    return original, reformatted
```

### Callers

**Async per-article route** (returns diff for UI preview):

```python
@mcp.custom_route("/smart-reformat", methods=["POST"])
async def _route_smart_reformat(request: Request) -> JSONResponse:
    result = await asyncio.to_thread(_run_smart_reformat, doc_id)
    if result is None:
        return JSONResponse({"error": "Not found or failed."}, status_code=404)
    original, reformatted = result
    return JSONResponse({"original": original, "reformatted": reformatted})
```

**Sync batch worker** (saves directly):

```python
def _smart_reformat_all_worker() -> None:
    for row in below_threshold_articles:
        result = _run_smart_reformat(row["id"])
        if result:
            original, reformatted = result
            if reformatted != original:
                Path(row["filepath"]).write_text(reformatted, encoding="utf-8")
                # update DB + re-check quality
```

### Strict Structural Linter Prompt

The prompt must prevent LLM content rewriting while allowing structural fixes:

```python
STRUCTURAL_PROMPT = (
    "You are a Structural Linter for Markdown documents. "
    "Fix ONLY the heading hierarchy (#, ##, ###) and bullet/numbered list nesting. "
    "You MUST preserve all original words, URLs, code blocks, and technical terms "
    "exactly as written. Do not add metadata, introductions, or conclusions. "
    "Do not rephrase, summarise, or improve any sentence. "
    "Output ONLY the corrected Markdown with no commentary.\n\n"
)
```

Key phrases that constrain the model:

- "Fix ONLY" — limits scope
- "You MUST preserve all original words" — prevents hallucination / rewrites
- "Output ONLY the corrected Markdown with no commentary" — prevents preamble text

______________________________________________________________________

## UI Safety Gate

Always show a diff preview before applying LLM-generated changes. Use a warning banner:

> ⚠ Smart Reformat uses a local AI model. Verify that technical commands, code snippets, and links were not altered before saving.

Provide two views:

- **Unified diff** — highlights what changed (good for spotting unexpected edits)
- **Split view** — original | reformatted side-by-side in `<pre>` (good for reading new structure)

Apply via POST to the standard `/article-content` save endpoint (same as manual save) — reuses history tracking and quality re-check.

______________________________________________________________________

## Key Points

- **mdformat is idempotent**: running it twice (pre-clean + post-stitch) produces the same output as running it once on already-clean content — no data loss.
- **Section fallback**: if Ollama returns empty for a section, the mdformat-cleaned section is kept. The pipeline degrades gracefully — never loses content.
- **`asyncio.to_thread` is mandatory**: `_sync_ollama_generate` is a blocking call. Calling it directly in an async FastMCP route blocks the event loop for the duration of all Ollama calls. Always wrap in `asyncio.to_thread()`.
- **Batch worker uses direct call**: worker runs in a `threading.Thread` (daemon), so it calls `_run_smart_reformat()` directly — no `asyncio.to_thread` needed.
- **Do not set Content-Type header** on the apply POST: `adminFetch` with `body: JSON.stringify({content})` works without it — Starlette's `request.json()` parses regardless.

______________________________________________________________________

## Use Cases

- ✅ **Use when**: Article is structurally broken (wrong heading levels, inconsistent nesting)
- ✅ **Use when**: `mdformat` alone doesn't raise quality score above threshold
- ✅ **Use when**: Batch processing many articles overnight with Ollama running
- ❌ **Don't use when**: Article just has syntax issues — `mdformat` (auto-format) is faster and deterministic
- ❌ **Don't use when**: Ollama is not configured — feature should be hidden from UI
- ❌ **Don't use when**: Article content must not be touched at all — even a structural-only prompt can occasionally reorder sentences within a paragraph

______________________________________________________________________

## Related Knowledge

- `FASTMCP_ASYNC_TO_THREAD_PATTERN.md` — `asyncio.to_thread` for blocking Ollama calls in async routes
- `FASTMCP_DASHBOARD_SESSION_AUTH_PATTERN.md` — session token auth pattern used by `/smart-reformat`
- `ASYNCIO_BACKGROUND_WORKER_ATOMIC_PATTERN.md` — daemon thread pattern for batch workers

______________________________________________________________________

## Version History

| Date       | Version | Changes                                                                     | Author            |
| ---------- | ------- | --------------------------------------------------------------------------- | ----------------- |
| 2026-06-05 | 1.0     | Initial creation — hybrid pipeline + section rolling + single-point-of-code | Claude Sonnet 4.6 |
