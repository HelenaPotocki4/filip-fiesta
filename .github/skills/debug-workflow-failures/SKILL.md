---
name: debug-workflow-failures
description: |
  Guide for debugging failing GitHub Actions workflows. Use this skill when asked to
  investigate, diagnose, or fix a failing CI/CD workflow or a GitHub Actions run.
---

# Debugging Failing GitHub Actions Workflows

When asked to debug failing GitHub Actions workflows, follow this process using the
GitHub MCP server tools:

## Step 1 — Find the failing run

Use `list_workflow_runs` to look up recent workflow runs for the repository or pull request
and identify which run(s) are failing. The examples below show the tool arguments — use them
via MCP tool calls in your actual prompts:

```
# Pseudocode — invoke as an MCP tool call in Copilot CLI:
list_workflow_runs(owner, repo, status="failure")
```

## Step 2 — Get an AI summary of the failures

Use `get_job_logs` with `failed_only=true` to retrieve logs for all failed jobs, then look
for the root cause without filling your context window with thousands of lines.

```
get_job_logs(owner, repo, run_id=<id>, failed_only=true, return_content=true, tail_lines=200)
```

## Step 3 — Examine the workflow file

Read the failing workflow file to understand its structure, triggers, and job dependencies:

```
get_file_contents(owner, repo, path=".github/workflows/<workflow-file>.yml")
```

## Step 4 — Reproduce if possible

Attempt to reproduce the failure in a local environment before making changes.

## Step 5 — Fix and verify

- Make targeted changes to fix the root cause
- Do not add broad `|| true` workarounds unless the command is genuinely optional
- Check for permission issues — refer to `docs/domains/GITHUB_ACTIONS_GUIDE.md`
- After fixing, verify that the fix is logically sound before committing

## Common Failure Patterns

| Symptom | Likely Cause |
|---------|-------------|
| `Permission denied` on `git push` | Missing `contents: write` permission |
| `Resource not accessible by integration` | Missing `pull-requests: write` permission |
| Step silently skipped | Condition expression evaluates to false |
| Composite action inputs wrong | Missing `with:` block or wrong key name |
| Workflow not triggered | Branch filter or event type mismatch |

## References

- `docs/domains/GITHUB_ACTIONS_GUIDE.md` — workflow permissions guide
- `docs/articles/tools/` — additional CLI tool guides
