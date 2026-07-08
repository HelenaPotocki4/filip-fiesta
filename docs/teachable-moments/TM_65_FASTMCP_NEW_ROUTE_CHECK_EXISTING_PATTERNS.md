# TM #65: Read One Adjacent Route Before Writing a New FastMCP Route

**Category**: ⭐ Best Practices\
**Tags**: FastMCP, Python, Code Review, Planning, Route Development\
**Date Added**: 2026-06-05

---

## What Happened

Three plan-review BLOCKERs were found because the plan was written from memory instead of reading the existing codebase first:

1. **`_json()` does not exist** — the plan used `_json({...}, status=400)`. Every route in the file uses `JSONResponse({...}, status_code=400)` (Starlette). Wrong helper name + wrong kwarg name.
2. **`_check_session_token` returns `bool`, not a response** — the plan called it as a bare statement. The correct pattern (from adjacent route `/auto-format-all`) is `if not _check_session_token(request): return JSONResponse({"error": "Unauthorized"}, status_code=401)`.
3. **`applyFormatDoc()` does not read `_formatPreviewContent`** — a variable that doesn't exist in `ui.html`. The plan assumed it existed because it felt like it should. The actual apply path calls `/doc-format-apply` and ignores any client-side content variable.

---

## Root Cause

The plan was written based on general knowledge of FastMCP / Starlette conventions rather than the actual conventions in *this* codebase. Codebases drift from defaults.

---

## Fix

Before writing any new route or UI function, spend 30 seconds reading **one adjacent existing implementation** that does the same category of thing:

| You're adding... | Read one existing... |
|---|---|
| New POST route with auth | Adjacent `@mcp.custom_route` POST handler |
| New apply/save UI path | `applyFormatDoc()` or `_doSaveArticlePost()` |
| New batch worker | `_auto_format_all_worker()` |
| New modal mode | The `_formatPreviewMode` branch in `applyFormatDoc()` |

Reading one function answers: response helper name, auth check pattern, kwarg spelling, variable names already in use.

---

## Checklist for New FastMCP Routes

```
[ ] Auth: if not _check_session_token(request): return JSONResponse({...}, status_code=401)
[ ] Response: JSONResponse({...}, status_code=N)  — NOT _json(), NOT Response()
[ ] Blocking Ollama: await asyncio.to_thread(_sync_ollama_generate, prompt, timeout_s)
[ ] mdformat optional: try: import mdformat / except ImportError: return JSONResponse(..., status_code=501)
[ ] Query params: request.query_params.get("key", "") — NOT request.params
[ ] Body: body = await request.json() — no Content-Type check needed (Starlette parses anyway)
```

---

## Source

Observed: June 2026 — Smart Reformat plan review. Three BLOCKERs caught by reviewer agent, all fixable by reading `/auto-format-all` and `applyFormatDoc()` for 30 seconds before planning.
