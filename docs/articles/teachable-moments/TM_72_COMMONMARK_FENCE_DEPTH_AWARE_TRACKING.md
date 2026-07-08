# TM #72: CommonMark Closing Fences Must Match Opener Depth — Simple Toggle Is Wrong

**Doc Type**: Teachable Moment
**Tags**: Markdown, CommonMark, Format Checker, Code Fences, Backticks, Python, Parser Bug, format_checker
**Date Added**: 2026-06-15

______________________________________________________________________

## When to Use

Read before writing any Markdown parser, linter, or format checker that tracks code fence state. The simple toggle pattern looks correct but silently breaks on 4-backtick wrapper blocks.

______________________________________________________________________

## What Happened

The `knowledge-mcp-server/format_checker.py` used a simple toggle to track whether a line was inside a code fence:

````python
_CODE_FENCE_RE = re.compile(r"^```")

# In the per-line loop:
if _CODE_FENCE_RE.match(line):
    in_code_block = not in_code_block  # WRONG — simple toggle
````

This worked fine for the common case (```` ```python ```` … ```` ``` ````). It silently failed for 4-backtick wrapper blocks used in KB articles to show Markdown examples:

`````markdown
````markdown
This is an example markdown block.
```python
code here
```
`````

`````

**What happened**:

1. Line `` ````markdown `` — `_CODE_FENCE_RE` matches (starts with 3+ backticks) → `in_code_block = True` ✅
2. Line `` ```python `` — `_CODE_FENCE_RE` matches (starts with 3+ backticks) → `in_code_block = False` ❌ WRONG
3. Line `` ``` `` — toggles → `in_code_block = True` ❌ WRONG
4. Line `` ```` `` — toggles → `in_code_block = False`

After step 2, ALL remaining state is inverted. The inner 3-backtick fence was incorrectly treated as the closer of the 4-backtick block. Every fence that followed in the file was misread.

## Why

From the CommonMark spec:

> A closing code fence is a sequence of at least as many backticks (`) as the opening fence.

A 4-backtick opener (```` ```` ````) can **only** be closed by a 4-backtick or longer fence. A 3-backtick fence inside it is **content**, not a closer.

## The Fix

Track the backtick depth of the opening fence and only close when the closing line has ≥ that depth:

```python
fence_depth = 0  # backtick count of the opening fence

# In the per-line loop:
m = _CODE_FENCE_RE.match(line)
if m:
    line_depth = len(m.group(0))  # count leading backticks
    if not in_code_block:
        # Opening fence
        fence_depth = line_depth
        in_code_block = True
    elif line_depth >= fence_depth:
        # Closing fence — must have >= backtick count of opener
        in_code_block = False
        fence_depth = 0
    # else: inner fence (fewer backticks) = content, no state change
    continue
```

## Cascading Effect: Orphaned Stray Fences

After the fix, two articles (`COPILOT_INTEGRATION_GUIDE.md` and `MULTI_AGENT_INVOCATION_PATTERNS.md`) showed NEW errors for bare ```` ``` ```` lines with no matching opener. These were **artifacts of the old parser's misalignment** — the broken parser had been treating them as "closers" of incorrectly-toggled state, masking the problem for months. With the correct parser they were exposed as orphaned fences. Deleting them fixed the downstream fence chain in both files.

## Lesson

The simple toggle (`in_code_block = not in_code_block`) is wrong for any Markdown parser that must handle 4-backtick wrapper blocks. Always track the opening depth and require `line_depth >= fence_depth` to close.

When the correct parser exposes new errors in files that previously passed, treat them as **pre-existing latent bugs**, not regressions from the fix.

______________________________________________________________________

## Source

Session 2026-06-15C — depth-aware fence tracking fix in `knowledge-mcp-server/format_checker.py` during article quality push to score 100. Orphaned fences in `COPILOT_INTEGRATION_GUIDE.md` and `MULTI_AGENT_INVOCATION_PATTERNS.md` were the first real-world evidence of the parser misalignment.

______________________________________________________________________

## Related Articles

- `MARKDOWN_FUNDAMENTALS_GUIDE.md` — explains the 4-backtick wrapper block pattern

______________________________________________________________________

| Date       | Version | Changes         | Author            |
| ---------- | ------- | --------------- | ----------------- |
| 2026-06-15 | 1.0     | Initial capture | Claude Sonnet 4.6 |
`````
