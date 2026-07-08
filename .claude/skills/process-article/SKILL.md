---
description: Audit a new KB article or TM, fix quality issues, and implement any actionable rules or fixes in the repo
allowed-tools: Read Write Edit Glob Grep Bash
model: inherit
effort: medium
---

# Process Article

Run this skill after adding a new KB article or Teachable Moment. It audits the article, fixes quality issues, implements any actionable rules or changes in the repo, and commits everything.

Invoke: `/process-article`

---

## Step 1 — Locate

Run:
```bash
git status --short
```
Look for new (`??`) or modified (`M`) files under `docs/articles/` or `docs/teachable-moments/`.

- One candidate found → use it; print the path to confirm before proceeding
- Multiple candidates → ask the user which one to process before continuing
- No candidates → report "No new articles detected in git status" and stop

---

## Step 2 — Audit

Spawn the `article-auditor` agent on the file:

```
article-auditor [file-path]
```

The auditor is **read-only** — it returns a textual report with graded findings (Critical / Important / Low) and an overall grade (A–D). Print the full report to the user.

---

## Step 3 — Fix

The **main session** (not the auditor) applies fixes using the Edit tool.

- **Grade C or D** (Critical or Important findings present): apply each finding as a targeted edit to the article. Fix only what the auditor flagged — no scope creep.
- **Grade A or B** (Low findings only, or none): note the grade and skip — no edits needed.

After editing: re-read the changed sections to confirm each finding is resolved.

---

## Step 4 — Analyze

Read the (now-fixed) article. Extract:

1. **Doc type**: Teachable Moment / Pattern / Instruction / Guide
2. **What it establishes**: the rule, fix, behavior, or pattern documented
3. **What repo files need updating** — scan for these signals:
   - `"Applied to <file>"` or `"Fix applied"` → that file must contain the fix
   - A new behavioral rule described → may need a `.claude/rules/` file
   - An agent behavior described → may need `.github/agents/` update
   - A skill workflow described → may need `.claude/skills/` update
   - A session-critical rule → may need a pointer line in `CLAUDE.md §Core Conventions`

**Decision gate**: If nothing actionable is found — the article documents a past fix that is already in place, or is purely informational — state "Nothing to implement" and skip Steps 5 and 6. Jump directly to Step 7.

---

## Step 5 — Implement

Apply **only** changes explicitly identified in Step 4. Do not invent changes.

| Signal in article | Action |
|-------------------|--------|
| New behavioral rule (non-trivial, tech-specific) | Create `.claude/rules/<slug>.md` + `.github/instructions/<slug>.instructions.md` per `dedicated_rule_vs_amend.md` rule |
| Amendment to existing rule | Edit the relevant `.claude/rules/` file — one pointer line only if tech-specific |
| Agent Mistake / behavior update | Edit `.github/agents/<name>-agent.md` (and `.claude/agents/` wrapper if description changed) |
| Skill step correction | Edit `.claude/skills/<name>/SKILL.md` |
| `"Fix was applied to X"` | Read X, verify the fix is present — apply it if not |
| High-visibility / session-critical rule | Add one pointer line to `CLAUDE.md §Core Conventions` |

---

## Step 6 — Cross-link check (TM only)

For Teachable Moments: verify both paired files exist and reference each other.

- Full article: `docs/articles/teachable-moments/TM_NN_<SLUG>.md`
- Concise: `docs/teachable-moments/TM_NN_<SLUG>_CONCISE.md`

If either is missing, create it from the other's content (summarize for concise, expand for full). Both files must contain a link to the other.

Skip this step for non-TM doc types.

---

## Step 7 — Index

Add or update the article's row in `docs/articles/INDEX.md`:

- **Teachable Moments**: insert after the last TM row in the Teachable Moments section
- **Other doc types**: insert in the section matching the article's subdirectory / topic

If a row already exists (update case), replace it in place.

---

## Step 8 — Commit

1. Verify current branch is not `main` — if it is, create a branch first (`docs/process-article-<slug>`)
2. Stage all changed files: the article + every file modified in Steps 3, 5, 6, and 7
3. Commit with message:
   ```
   docs: process article [TM #NN / title] — audit + implementation
   ```
4. Push to remote
5. Open PR with `gh pr create`
