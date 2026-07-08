# TM #72 — CommonMark Closing Fences Must Match Opener Depth — Simple Toggle Is Wrong (Concise)

**Doc Type**: Teachable Moment
**Tags**: Markdown, CommonMark, Format Checker, Code Fences, Backticks, Python, Parser Bug, format_checker
**Date Added**: 2026-06-15

## What Happened

`knowledge-mcp-server/format_checker.py` tracked code-fence state with a simple boolean toggle
on any line starting with 3+ backticks. This worked for ordinary fences but broke on 4-backtick
wrapper blocks used to show Markdown examples in KB articles: the inner 3-backtick fence
toggled the state incorrectly, inverting all fence tracking for the rest of the file.

## Root Cause

CommonMark requires a closing fence to have at least as many backticks as its opener. A
4-backtick opener can only be closed by a 4-or-more-backtick line — a 3-backtick line inside it
is content, not a closer. The simple toggle didn't track opening depth, so it treated that
inner fence as a closer.

## Fix

Track the backtick count of the opening fence (`fence_depth`) and only close the block when a
later fence line has `line_depth >= fence_depth`; a fence line with fewer backticks while inside
a block is content and causes no state change. After applying this fix, two previously-passing
articles surfaced pre-existing orphaned stray fences that the old, misaligned parser had been
masking — these were latent bugs exposed by the fix, not regressions caused by it.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_72_COMMONMARK_FENCE_DEPTH_AWARE_TRACKING.md`
