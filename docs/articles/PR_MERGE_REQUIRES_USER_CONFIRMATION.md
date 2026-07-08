# Rule: Never Merge PRs Without User Confirmation

**Category**: Best Practice\
**Doc Type**: Knowledge
**Applies To**: All projects\
**Created**: 2026-05-15

## Rule

**NEVER merge a Pull Request without explicit user confirmation.**

This applies to ALL merge methods: squash, rebase, merge commit.

## What "Explicit Confirmation" Means

The user must say something equivalent to:

- "ok merge this"
- "merge it"
- "go ahead and merge"
- "merge to main"

**Do NOT infer permission from context.** Even if the PR looks ready, reviewer approved, and all checks pass — wait for the user to say merge.

## What You SHOULD Do Instead

After creating and pushing a PR:

1. ✅ Report the PR URL and number
1. ✅ Summarize what the PR contains
1. ✅ Ask: "Ready to merge, or do you want to review first?"
1. ✅ Wait for explicit confirmation

## What NOT To Do

- ❌ Auto-merge after reviewer approval
- ❌ Merge because "the PR looks ready"
- ❌ Merge because it's a docs-only change
- ❌ Merge because the user said "ok" to something else in the same conversation

## Why This Rule Exists

The user wants to control when code enters `main`. They may want to:

- Review the diff themselves
- Run manual tests first
- Batch multiple PRs together
- Wait for CI/CD to complete
- Simply know what is in main at any given time

Merging without confirmation removes that control.

## Related

- `FEATURE_BRANCH_MERGE_COMPLETION_PATTERN.md` — sequence for merging and cleanup
- `GIT_BRANCH_FIRST_WORKFLOW_FOR_AI_AGENTS.md` — branch discipline rules
