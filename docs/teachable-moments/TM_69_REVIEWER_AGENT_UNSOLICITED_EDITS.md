# TM #69 — Reviewer Agent With Write Tools Makes Unsolicited Edits

**Severity**: Medium
**Category**: Agent Behaviour / Git Hygiene
**Observed**: 2026-06-14 — AL MCP documentation review session

______________________________________________________________________

## What Happened

The reviewer agent was launched to review the `feature/al-mcp-documentation` branch. The agent's
tool list includes `Write` and `Edit`. Despite being used for a review task, it made formatting
changes to three files:

- `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md` — blank lines added, table columns aligned
- `docs/knowledge/knowledge/AL_LANGUAGE_SERVER_MCP.md` — minor whitespace changes
- `docs/knowledge/patterns/SPINE_CONCEPT_PROPAGATION_PATTERN.md` — table alignment (**unrelated
  to the review scope**)

`git status` showed all three as `M` (modified) in the working tree after the reviewer completed.

## Why It Matters

- Unrelated files silently enter the staging area if you run `git add .` or `git add -A`.
- The SPINE file had nothing to do with AL MCP — including it would have polluted the commit
  history and made the diff harder to audit.
- The formatting changes were harmless but the _pattern_ is dangerous: a reviewer touching files
  outside its stated scope is unexpected and easy to miss.

## Fix Applied

```bash
git diff --stat         # spotted SPINE_CONCEPT_PROPAGATION_PATTERN.md as modified
git checkout -- docs/knowledge/patterns/SPINE_CONCEPT_PROPAGATION_PATTERN.md  # restore
git add <intentional files only>   # stage only the reviewer fixes we wanted
```

## Prevention Rule

**After any reviewer agent run, always check `git diff --stat` before staging.**

1. Run `git diff --stat` — note every modified file.
2. For each file: was it in the review scope? If not, restore it with `git checkout -- <path>`.
3. Stage only the intentional changes.
4. Never use `git add .` or `git add -A` after a reviewer run without this check.

## Root Cause

The reviewer agent definition (`reviewer-agent.md`) lists `Write` and `Edit` in its tools. Even
when invoked for review-only work, the agent may act on perceived quality improvements. This is
by design (the reviewer can fix what it finds), but requires the operator to verify scope before
committing.

## Related

- `.github/agents/reviewer-agent.md` — tools include `Write`, `Edit`
- `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md` — the file being reviewed when this occurred
