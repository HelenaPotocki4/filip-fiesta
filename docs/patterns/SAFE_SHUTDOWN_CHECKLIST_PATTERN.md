# Pattern: Safe Session Shutdown Checklist

## Category

Best Practice

## Problem

When ending a coding session (manual stop, context limit, or planned shutdown), uncommitted work can be silently lost or left in an ambiguous state, making it hard to resume later.

## Solution

Always run the **Safe Shutdown Checklist** before ending any session. This ensures work is preserved, the branch is pushed, and the next session can start cleanly.

## Safe Shutdown Checklist

### Step 1 — Check for Uncommitted Changes

```bash
git status
```

- If **clean** → proceed to Step 4
- If **dirty** → continue to Step 2

### Step 2 — Fix Any Linting Issues and Stage All Changes

```bash
git add .
```

Run pre-commit manually if needed:

```bash
pre-commit run --all-files
```

Fix any errors reported (e.g., unused variables, formatting), then re-stage.

### Step 3 — Commit With a Descriptive Message

```bash
git commit -m "type: short description" \
  -m "- Bullet summary of what changed
- Any important notes" \
  -m "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
```

### Step 4 — Push the Branch

```bash
git push origin <branch-name>
```

### Step 5 — Create or Update a PR (if not already open)

```bash
gh pr create --title "..." --body "..."
# or, if PR already exists, it's already updated by the push
```

### Step 6 — Update SESSION_LOG.md

Add a session entry with:

- Work completed
- Files created/modified
- Known issues
- Next steps

______________________________________________________________________

## Why This Matters

- **Uncommitted work is invisible** — no one (including the next AI session) can see or recover it
- **Pre-commit hooks catch issues** that would otherwise sneak into the repo
- **A pushed branch + PR** is the safe, recoverable state for any work
- **SESSION_LOG.md** ensures continuity across sessions

## When to Apply

- ✅ Planned session end
- ✅ Context limit approaching
- ✅ Stopping mid-feature (safe stop point)
- ✅ Any time the agent or user says "let's stop here"

## Anti-Pattern to Avoid

❌ Stopping without checking `git status`
❌ Assuming "nothing important changed"
❌ Leaving work only in the working directory (not committed/pushed)

## Related Patterns

- `GIT_BRANCH_FIRST_WORKFLOW_FOR_AI_AGENTS.md` — always branch before work
- `SESSION_LOG_COMPRESSION_WORKFLOW.md` — session log hygiene
- Pre-Work Checklist in `copilot-instructions.md` — what to do at session START
