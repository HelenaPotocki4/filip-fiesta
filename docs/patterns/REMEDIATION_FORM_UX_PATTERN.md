# Remediation Form UX Pattern — Show Only What Needs Fixing

**Tags**: UX, forms, quality, admin tools, progressive disclosure\
**Category**: Patterns

______________________________________________________________________

## Pattern

When surfacing quality or validation issues for a user to fix, show **only the inputs for issues that actually exist** — one field per issue type. Do not show the full object model with missing fields highlighted.

This is a **remediation form**, not a creation form. The distinction determines the correct design.

______________________________________________________________________

## When to Use

| Context                                                 | Correct form type                                    |
| ------------------------------------------------------- | ---------------------------------------------------- |
| User is creating a new record from scratch              | Full form — show all fields, highlight required ones |
| System detected N specific problems; user must fix them | Remediation form — show only the N problem fields    |
| User wants to review the entire object                  | Full form (or read-only detail view)                 |

A quality pipeline surfacing missing tags, a missing section, and an unlabeled code fence is a remediation context. Rendering the entire article metadata + all 8 possible section types + every code block in a single form is cognitive overload for a task with 3 defined gaps.

______________________________________________________________________

## Implementation

````
issues = [missing_tags, tm_missing_source, unlabeled_code_block@line37]

Render:
  ┌─────────────────────────────────────────┐
  │ Tags  [               ] ✦ Suggest       │  ← metadata input
  │ Source section                           │
  │ [                     ] ✦ Suggest       │  ← section textarea
  │ Code fence (line 37)                     │
  │ ```al                                    │  ← preview
  │ if Customer.Get(CustomerNo) then ...     │
  │ Language: [python    ] ✦ Suggest        │  ← language input
  │                                          │
  │ [Save Fixes]  [Full Editor ▶]            │
  └─────────────────────────────────────────┘

Do NOT render:
  ┌─────────────────────────────────────────┐
  │ Title:    [pre-filled         ]         │
  │ Date:     [2026-06-03         ]         │
  │ Doc type: [teachable_moment   ]         │
  │ Tags:     [                   ] ← empty  │
  │ Problem:  [                   ]         │
  │ Fix:      [                   ]         │
  │ Source:   [                   ] ← empty  │
  │ Why:      [                   ]         │
  │ ...8 more sections...                   │
  └─────────────────────────────────────────┘
````

______________________________________________________________________

## Field Type Map

Each issue code maps to a fix type that determines what to render:

| Fix type             | Render                                | When                                              |
| -------------------- | ------------------------------------- | ------------------------------------------------- |
| `metadata`           | Text input, pre-filled where possible | Tags, date, title mismatch                        |
| `metadata` + confirm | Read-only value + confirm checkbox    | doc_type mismatch (safety gate)                   |
| `section`            | Labeled textarea in monospace         | Missing named sections (## Problem, ## Fix, etc.) |
| `empty_section`      | Textarea with heading name in label   | Existing heading with no body                     |
| `code_fence`         | Small language input + code preview   | Unlabeled \`\`\` fences                           |
| `guidance`           | Read-only text with line number       | Structural issues requiring Full Editor           |

______________________________________________________________________

## Escape Hatch

Always provide a **Full Editor** toggle that exposes the raw file. Some issues (heading level skips, deep headings) cannot be fixed via structured inputs — they need free-form editing.

The toggle should:

- Lazy-load file content (only fetch on first click)
- Warn if the user has filled in fields before switching ("field values will not be saved unless you switch back")
- Change the Save button label to distinguish modes ("Save Fixes" vs "Save & Re-check")

______________________________________________________________________

## Auto-Suggest Integration

Each editable field should have an "✦ Suggest" button when an LLM is available. A "✦ Suggest All" button at the top fires all empty fields in parallel.

Suggest strategy by field type:

| Field type              | Suggest source                                                                    |
| ----------------------- | --------------------------------------------------------------------------------- |
| Tags                    | LLM reads full article → returns comma-separated tags                             |
| Section / Empty section | RAG finds same-type articles with that heading → LLM drafts with few-shot context |
| Code fence language     | LLM reads code preview → returns language name                                    |
| Guidance                | No suggest — requires structural edit                                             |

______________________________________________________________________

## Partial Save

When a remediation form posts to multiple endpoints (metadata + sections + code fences), run them sequentially and name what succeeded on failure:

```
"Metadata saved. Section write failed: permission denied"
```

Do not rollback a successful partial write to present a clean error. The user loses real work for no benefit. Invalidate the issue cache immediately on any partial failure so reopening the form reflects server state.

______________________________________________________________________

## Source

Implemented in `knowledge-mcp-server/ui.html` — `_buildFixFields`, `saveArticleFixes`.\
UX research: NN/G Cognitive Load Principles; GitHub Primer Saving Patterns; Adrian Roselli on disabled buttons.\
See also: `TM_63_OLLAMA_SUGGESTION_APPLY_CONTRACT_MISMATCH_CONCISE.md`
