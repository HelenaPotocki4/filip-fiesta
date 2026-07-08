# TM #109: An Auto-Reformat Pass Corrupted Markdown Into One-Sentence-Per-Paragraph — Caught Only By Reviewing the Diff Before Committing

**Doc Type**: Teachable Moment
**Tags**: Markdown, mdformat, Auto-Reformat, Data Integrity, Diff Review, Knowledge MCP, Quality Gate
**Date Added**: 2026-07-07

______________________________________________________________________

## What Happened

While fixing 2 KB articles flagged below the Knowledge MCP quality threshold (unlabeled code
fences), `git status` showed several *other* recently-added articles as modified too — files that
hadn't been touched in this turn at all. Most of those extra diffs were harmless (list
renumbering, a missing trailing newline, an `---` → `___` hr-style normalization) and matched a
pattern already explicitly flagged as intentional in prior turns.

One of them, `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md`, was not harmless. Reading the diff showed
every normally-wrapped line of prose had been split into its own paragraph (a blank line inserted
after every ~90-character line instead of only between actual paragraphs), and several mid-sentence
`**bold**` markers had been escaped to `\*\*bold\*\*` — which renders as literal asterisks instead
of bold. The file still parsed as valid Markdown and still passed the quality gate (structural
checks don't catch "too many paragraphs" or "escaped emphasis markers" as errors), so nothing
would have flagged this automatically before commit.

## Root Cause

A background process — most likely the Knowledge MCP dashboard's watchdog re-index combined with
an automated formatting/normalization pass, though the exact trigger wasn't confirmed — ran a
reformat operation against this file that went wrong in a way its own author (or whatever last
touched it) apparently didn't review before it landed on disk. The corruption was silent: no error,
no warning, a fully well-formed Markdown file — just semantically wrong (broken prose flow,
visibly wrong emphasis rendering).

This is the same class of risk documented more generally elsewhere in this repo (structural
linters catch malformed syntax, not semantically-wrong-but-syntactically-valid output) — the
specific new information here is that it applies to *content mutation by tooling*, not just to
content authored by an agent or a human.

## Why This Is Easy to Miss

`git status` reporting a file as modified is routine and easy to skim past, especially when
several other files in the same listing are legitimately, harmlessly modified by the same kind of
background process. The corrupted file was not visually distinguishable from the harmless ones at
the `git status`/`--stat` level — both showed as "modified," and the corrupted file's diff had to
actually be read to notice the difference between "renumbered a list" (2 lines changed) and
"destroyed paragraph structure across the whole file" (268 lines changed, but still syntactically
valid Markdown throughout).

## Prevention

- **Never assume a batch of "modified" files from a background/automated process are uniformly
  safe just because a few of them were confirmed harmless.** Check the diff *stat* (lines
  changed) for each file, not just the file list — a 2-line diff and a 268-line diff sitting next
  to each other in the same `git status` output are not the same kind of event, even if both come
  from "the same" background process.
- **Read the actual diff content for any surprisingly large change from an unattended process**,
  not just its line count. A large diff from a legitimate reformatter (e.g., consistent list
  renumbering across a long file) looks different in kind from paragraph-structure corruption —
  but only reading the content, not just the stat, reveals that.
- **A file passing structural/quality checks does not mean its content is intact.** Format
  checkers validate syntax and template compliance; they do not (and cannot, without much more
  specific rules) detect "every line became its own paragraph" or "an emphasis marker got
  escaped and now renders wrong."
- **When in doubt, restore from the last committed-good version** (`git restore -- <file>`)
  rather than trying to hand-patch a corrupted reformat — the committed version is a known-good
  baseline; reconstructing intent from a corrupted diff is unnecessary and risky when a clean
  restore is available.

## Signals This Is Present

- `git status` shows a file as modified that you did not intentionally edit.
- The diff line count for that file is disproportionately large relative to what you'd expect
  from a cosmetic reformat (e.g. hundreds of lines changed for what should be a trivial
  normalization).
- Reading the diff shows blank lines inserted between sentences/clauses that were previously one
  paragraph, or escaped Markdown emphasis markers (`\*\*`, `\*`, `\_`) that weren't there before.

## Fix Applied

Restored `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md` to its last committed-good version via
`git restore -- docs/articles/teachable-moments/TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md`,
discarding the corrupted reformat rather than hand-patching a diff that had scrambled the
whole file's paragraph structure. A subsequent independent reviewer pass re-verified the
restored file's prose was normal and the revert held.

## Source

Session 2026-07-06/07 — while fixing 2 below-quality-threshold articles (TM #107, TM #108) via
`git status` review, `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md` was found corrupted by an
unconfirmed background process. Caught by reading its diff (not just its stat) before staging;
restored via `git restore` to the last committed-good version before committing the legitimate
fixes. Re-verified in a subsequent reviewer pass, which independently confirmed the restored
file's prose was normal and the revert held.

## Related

- TM #106, #107, #108 — the same session's other new Teachable Moments (unrelated content, same
  batch of new articles this corruption was discovered alongside).
- `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` — a different discipline
  (verify the actual mechanism, not the summary) in the same general family of "don't trust that
  a process did what it claims without checking its actual output."
