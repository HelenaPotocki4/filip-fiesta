---
name: process-article
description: |
  Process a new KB article or Teachable Moment end-to-end: audit for quality issues,
  apply fixes, implement any actionable rules in the repo, cross-link paired files,
  update the index, and commit. Use after adding a new article to docs/articles/.
---

# Process Article

Run this skill after adding a new KB article or Teachable Moment. It audits the article,
fixes quality issues, implements any actionable rules or changes in the repo, and commits
everything in one pass.

---

## Step 1 — Locate

```
git status --short
```

Look for new (`??`) or modified (`M`) files under `docs/articles/` or `docs/teachable-moments/`.

- One candidate found → use it; print the path to confirm before proceeding
- Multiple candidates → ask the user which one to process
- No candidates → report "No new articles detected in git status" and stop

---

## Step 2 — Audit

Read the article and check for quality issues:

**Required metadata** (all must be present at the top):
- `**Doc Type**:` — one of: Teachable Moment, Pattern, Instruction, Guide, How-To
- `**Tags**:` — at least one tag
- `**Date Added**:`

**Required sections** (vary by doc type):

For **Teachable Moments**:
- `## What Happened`
- `## Root Cause`
- `## Rule` (or `## Fix`)
- `## Source` (or `## Links`)

For **Patterns / Guides**:
- `## Overview` or `## Context`
- `## Rule` or main content section
- At least one code example if the pattern is technical

**Common issues to flag**:
- Missing or wrong `**Doc Type**:`
- Thin sections (fewer than 2 sentences)
- Missing `## Source` / `## Links` on a TM
- H1 title that doesn't include the TM number (for TMs)

Report findings with severity: **Critical** / **Important** / **Low**.

---

## Step 3 — Fix

Apply each Critical and Important finding as a targeted edit to the article.
Fix only what the audit flagged — no scope creep.

---

## Step 4 — Analyze

Read the (now-fixed) article and extract:

1. **What it establishes** — the rule, fix, behavior, or pattern documented
2. **What repo files need updating** — look for these signals:
   - A new behavioral rule described → may need a `.claude/rules/` file
   - An agent behavior described → may need `.github/agents/` update
   - A skill workflow described → may need `.claude/skills/` or `.github/skills/` update
   - `"Applied to <file>"` or `"Fix applied"` → verify that file contains the fix

If nothing actionable is found — the article documents a past fix already in place,
or is purely informational — state "Nothing to implement" and skip Step 5.

---

## Step 5 — Implement

Apply only changes explicitly identified in Step 4:

| Signal in article | Action |
|---|---|
| New behavioral rule (non-trivial) | Create `.claude/rules/<slug>.md` + `.github/instructions/<slug>.instructions.md` |
| Amendment to existing rule | Edit the relevant `.claude/rules/` file |
| Agent behavior update | Edit `.github/agents/<name>-agent.md` |
| Skill step correction | Edit `.claude/skills/<name>/SKILL.md` and `.github/skills/<name>/SKILL.md` |
| `"Fix was applied to X"` | Read X, verify the fix is present — apply it if not |

---

## Step 6 — Cross-link check (TM only)

For Teachable Moments: verify both paired files exist and reference each other.

- Full article: `docs/articles/teachable-moments/TM_NN_<SLUG>.md`
- Concise: `docs/teachable-moments/TM_NN_<SLUG>_CONCISE.md`

If either is missing, create it from the other's content. Both must contain a `## Links`
section pointing to the other.

Skip this step for non-TM doc types.

---

## Step 7 — Index

Add or update the article's row in `docs/articles/INDEX.md`:
- Insert after the last row in the matching section (Teachable Moments, Patterns, etc.)
- If a row already exists (update case), replace it in place

---

## Step 8 — Commit

1. Verify current branch is not `main` — if it is, create a branch first
2. Stage all changed files: the article + every file modified in Steps 3, 5, 6, and 7
3. Commit:
   ```
   docs: process article [TM #NN / title] — audit + implementation
   ```
4. Push and open a PR
