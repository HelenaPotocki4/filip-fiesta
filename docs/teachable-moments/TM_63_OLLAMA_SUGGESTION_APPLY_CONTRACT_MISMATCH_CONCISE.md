# TM #63: Ollama Suggest→Apply Pipeline — Generation Format Must Match Apply Contract

**Tags**: Python, Ollama, LLM, API design, prompt engineering, FastMCP, quality pipeline\
**Date**: 2026-06-03\
**Severity**: High — apply silently always fails; user sees a misleading "too short" error

______________________________________________________________________

## Problem

A quality pipeline had two independently-built parts:

1. `_ollama_suggest_issue()` — generates a suggestion for a format issue and stores it in the DB
1. `POST /format-issues/apply` — reads the stored suggestion and writes it to disk as the corrected file

Every "Preview & Apply" attempt returned:

```
422 Suggestion too short — may have truncated content. Manual review required.
```

The suggestion was not truncated. Ollama had generated it successfully.

______________________________________________________________________

## Root Cause

The two sides were designed with **incompatible assumptions about what "suggestion" means**:

| Side                           | Assumption                                                                                   |
| ------------------------------ | -------------------------------------------------------------------------------------------- |
| `_ollama_suggest_issue` prompt | "Provide a concise, concrete suggestion (2–4 sentences). Do not rewrite the entire article." |
| `POST /format-issues/apply`    | Writes `suggestion` directly to disk: `filepath.write_text(suggestion)`                      |
| Length guard                   | `len(suggestion) < 0.5 * len(original)` → 422                                                |

A 3-sentence advisory tip is always shorter than a full article. The guard rejected 100% of suggestions.

Neither side was wrong in isolation — the generation prompt was reasonable, the apply logic was reasonable. The contract between them was never defined.

______________________________________________________________________

## Fix

**Change the generation prompt to match what apply actually does** — request a complete corrected file:

```python
# Before (advisory text — incompatible with apply)
prompt = (
    "Provide a concise, concrete suggestion (2-4 sentences) for how to fix this issue. "
    "Do not rewrite the entire article."
)

# After (full file — matches apply's write_text call)
prompt = (
    f"Full article:\n---\n{content}\n---\n\n"
    "Return the COMPLETE corrected article with ONLY the above issue fixed. "
    "Do not add, remove, or change any other content. "
    "Return only the raw file content — no explanation, no code fences, no preamble."
)
```

Also lower the length floor to accommodate fixes that legitimately shorten the file (removing a duplicate heading, collapsing empty sections):

```python
# Before
if len(suggestion) < 0.5 * len(original):

# After
if len(suggestion) < 0.3 * len(original):
```

Increase timeout — generating a full file takes longer than a short tip:

```python
client = _ollama.Client(host=_OLLAMA_HOST, timeout=60)  # was 15
```

______________________________________________________________________

## Prevention Rule

**When building a generate → store → apply pipeline, define the contract once.**

Before writing either side, answer:

- What format does the stored value take? (advisory text / full file / diff / JSON patch)
- What does apply do with it? (display to user / write to disk / merge / execute)
- Does the length/shape of generated output match what apply expects?

If these answers live in different functions written at different times, the mismatch will not surface until a user clicks Apply.

| Pipeline design         | Apply writes to disk    | Apply displays to user |
| ----------------------- | ----------------------- | ---------------------- |
| Generation must produce | Complete corrected file | Short advisory text    |
| Length guard            | `> 0.3 * original`      | N/A                    |
| Timeout                 | 30–60s                  | 10–15s                 |

______________________________________________________________________

## Warning Signs

- Apply endpoint always returns 4xx regardless of suggestion quality
- Error message mentions size/length but the suggestion looks fine
- The generate and apply functions were written in different sessions or by different authors

______________________________________________________________________

## Source

`knowledge-mcp-server/server.py` — `_ollama_suggest_issue`, `_route_format_issues_apply`\
Observed: 2026-06-03. Every apply attempt rejected until prompt was changed to produce a full file.
