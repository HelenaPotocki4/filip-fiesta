---
description: Debug failing GitHub Actions workflows — find the failing run, read logs, examine the workflow file, fix the root cause
allowed-tools: Read Glob Grep Bash
model: inherit
effort: medium
---

# Debugging Failing GitHub Actions Workflows

When asked to debug failing GitHub Actions workflows, follow this process:

## Step 1 — Find the failing run

List recent workflow runs for the repository and identify which run(s) are failing:

```bash
gh run list --limit 20
```

Or for a specific workflow:

```bash
gh run list --workflow <workflow-name>.yml --limit 10
```

## Step 2 — Get the failure logs

Retrieve logs for the failed job(s):

```bash
gh run view <run-id> --log-failed
```

Scan for the root-cause error — look for the first `Error:` or non-zero exit code.
Do not read thousands of log lines; focus on where the failure starts.

## Step 3 — Examine the workflow file

Read the failing workflow file:

```bash
cat .github/workflows/<workflow-file>.yml
```

Understand its structure: triggers, jobs, steps, permissions, environment variables.

## Step 4 — Reproduce if possible

Attempt to reproduce the failure locally before making changes. This prevents fixing
symptoms rather than causes.

## Step 5 — Fix and verify

- Make targeted changes to fix the root cause
- Do not add broad `|| true` workarounds unless the command is genuinely optional
- After fixing, verify the fix is logically sound before committing

## Common Failure Patterns

| Symptom | Likely Cause |
|---------|-------------|
| `Permission denied` on `git push` | Missing `contents: write` permission |
| `Resource not accessible by integration` | Missing `pull-requests: write` permission |
| Step silently skipped | Condition expression evaluates to false |
| Composite action inputs wrong | Missing `with:` block or wrong key name |
| Workflow not triggered | Branch filter or event type mismatch |
| `Error: Process completed with exit code 1` | Check the step immediately above for the actual error |

## References

- `docs/articles/tools/` — tool and workflow guides
- GitHub Actions docs: `https://docs.github.com/en/actions`
