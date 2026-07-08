# GitHub Actions Workflow Permissions Guide

**Last Updated**: 2026-05-16\
**Status**: Active Reference\
**Audience**: Workflow authors, DevOps engineers, developers adding CI/CD automation

______________________________________________________________________

## Overview

This guide covers critical patterns for GitHub Actions workflow permissions, with emphasis on the `workflows: write` permission required when workflows modify files inside `.github/workflows/`.

**Key Topics**:

- `workflows: write` permission — when required and why
- Complete permissions reference table
- Pre-commit checklist for workflow changes
- Example: fully-configured initialization workflow

______________________________________________________________________

## Table of Contents

1. [Critical: `workflows: write` Permission](#critical-workflows-write-permission)
1. [Complete Permissions Reference](#complete-permissions-reference)
1. [Best Practices](#best-practices)
1. [When NOT to Use `workflows: write`](#when-not-to-use-workflows-write)
1. [Testing Workflow Permissions](#testing-workflow-permissions)
1. [Checklist for Workflow Permissions](#checklist-for-workflow-permissions)
1. [Example: Complete Initialization Workflow](#example-complete-initialization-workflow)
1. [Workflow Agent](#workflow-agent-for-cicd-help)
1. [Related Documentation](#related-documentation)

______________________________________________________________________

## Critical: `workflows: write` Permission

**⚠️ CRITICAL BUG PATTERN**: Workflows that modify files in `.github/workflows/` directory MUST have `workflows: write` permission.

### The Problem

When a GitHub Actions workflow attempts to commit and push changes that include workflow files, it will fail with:

```
! [remote rejected] branch -> branch (refusing to allow a GitHub App to create or update workflow `.github/workflows/xxx.yml` without `workflows` permission)
error: failed to push some refs to 'https://github.com/...'
```

### Root Cause

GitHub requires explicit `workflows: write` permission to modify workflow files for security reasons. This prevents workflows from accidentally or maliciously modifying CI/CD pipelines.

### Solution: Add `workflows: write` Permission

**Affected workflows** (those that modify `.github/workflows/` files):

- ✅ Repository initialization workflows (replace template placeholders)
- ✅ Workflows that create new workflows dynamically
- ✅ Workflows that update workflow configurations
- ✅ Meta-workflows that manage other workflows

**Example fix:**

```yaml
name: 🚀 Initialize Repository

on:
  workflow_dispatch:

permissions:
  contents: write
  pull-requests: write
  workflows: write  # ← REQUIRED when modifying .github/workflows/ files

jobs:
  initialize-repo:
    runs-on: ubuntu-latest
    steps:
      # Your workflow steps...
```

______________________________________________________________________

## Complete Permissions Reference

| Permission               | Required For     | Example                        |
| ------------------------ | ---------------- | ------------------------------ |
| `contents: write`        | Repository files | Code changes, file updates     |
| `pull-requests: write`   | Pull Requests    | Creating/updating PRs          |
| `workflows: write`       | Workflow files   | Modifying `.github/workflows/` |
| `issues: write`          | Issues           | Creating/commenting on issues  |
| `security-events: write` | Security alerts  | Code scanning results          |
| `packages: write`        | Packages         | Publishing packages            |
| `contents: read`         | Reading files    | CI/CD builds, tests            |

______________________________________________________________________

## Best Practices

1. **Principle of Least Privilege**: Only grant permissions actually needed
1. **Be Explicit**: Always declare permissions, don't rely on defaults
1. **Use `read` when possible**: Only use `write` when necessary
1. **Audit Regularly**: Review workflow permissions periodically

**Examples of well-configured permissions:**

```yaml
# ❌ BAD - Too permissive
permissions: write-all

# ✅ GOOD - Explicit minimal permissions
permissions:
  contents: read        # Only read repository files
  pull-requests: write  # Can create/update PRs
  issues: write         # Can comment on issues

# ✅ GOOD - Template initialization workflow
permissions:
  contents: write      # Modify repository files
  pull-requests: write # Create PR with changes
  workflows: write     # Update workflow files during init
```

______________________________________________________________________

## When NOT to Use `workflows: write`

❌ Regular CI/CD workflows (build, test, lint)\
❌ Issue/PR automation (labeling, commenting)\
❌ Code scanning workflows\
❌ Deployment workflows (unless deploying workflow changes)\
❌ Scheduled maintenance tasks

**Only use `workflows: write` when the workflow actually modifies `.github/workflows/` files.**

______________________________________________________________________

## Testing Workflow Permissions

**Before committing workflow changes:**

1. **Identify what the workflow modifies**:

   ```bash
   # Check if workflow commits include workflow files
   grep -r "git add\|git commit" .github/workflows/my-workflow.yml
   # If commits include .github/workflows/, needs workflows: write
   ```

1. **Validate permissions are sufficient**:

   - Does it modify repository files? → `contents: write`
   - Does it create/update PRs? → `pull-requests: write`
   - Does it modify `.github/workflows/`? → `workflows: write`
   - Does it create/comment issues? → `issues: write`

1. **Test in a fork or test repository first** if possible

1. **Check GitHub Actions run logs** for permission errors

______________________________________________________________________

## Checklist for Workflow Permissions

Before committing workflow changes:

- [ ] Permissions block is explicitly declared
- [ ] Only necessary permissions granted
- [ ] `workflows: write` added if modifying `.github/workflows/` files
- [ ] `contents: write` added if modifying repository files
- [ ] `pull-requests: write` added if creating/updating PRs
- [ ] No `write-all` or overly broad permissions
- [ ] Tested that workflow has sufficient permissions
- [ ] Documented why each permission is needed (in workflow comments)

______________________________________________________________________

## Example: Complete Initialization Workflow

```yaml
name: 🚀 Initialize Repository

# This workflow replaces template placeholders with project-specific values
# It modifies multiple files including workflows, requiring workflows: write

on:
  workflow_dispatch:
    inputs:
      project_name:
        description: 'Project Name'
        required: true
        type: string

# CRITICAL: workflows: write required because we modify .github/workflows/ files
permissions:
  contents: write       # Modify repository files (README, source files, etc.)
  pull-requests: write  # Create PR with all changes
  workflows: write      # Modify .github/workflows/ files during initialization

jobs:
  initialize-repo:
    name: Initialize Repository
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4
      
      - name: Replace placeholders
        env:
          PROJECT_NAME: ${{ inputs.project_name }}
        run: |
          # Pass input via env var and escape for safe use as a sed replacement
          # (escapes backslash, ampersand, and the / delimiter)
          ESCAPED_NAME=$(printf '%s\n' "$PROJECT_NAME" | sed 's/[\\&/]/\\&/g')
          # Replace {{PROJECT_NAME}} in all text/template files
          # Prune .git and common binary types to avoid corrupting the checkout
          find . -type f \
            -not -path './.git/*' \
            -not -name '*.png' -not -name '*.jpg' -not -name '*.jpeg' \
            -not -name '*.ico' -not -name '*.gif' -not -name '*.bin' \
            -exec sed -i "s/{{PROJECT_NAME}}/${ESCAPED_NAME}/g" {} +
      
      - name: Commit and push
        env:
          PROJECT_NAME: ${{ inputs.project_name }}
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          # Sanitize to a branch-safe slug (lowercase, consecutive non-alphanumeric → single hyphen, trim leading/trailing hyphens)
          BRANCH_SLUG=$(printf '%s' "$PROJECT_NAME" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]\+/-/g;s/^-\+//;s/-\+$//')
          git checkout -b "init/${BRANCH_SLUG}"
          git add .
          git commit -m "Initialize repository for ${PROJECT_NAME}"
          git push origin "init/${BRANCH_SLUG}"
      
      - name: Create PR
        env:
          GH_TOKEN: ${{ github.token }}
          PROJECT_NAME: ${{ inputs.project_name }}
        run: |
          gh pr create \
            --title "🚀 Initialize Repository: ${PROJECT_NAME}" \
            --body "Automated repository initialization"
```

______________________________________________________________________

## Workflow Agent for CI/CD Help

For complex workflow issues or when creating new workflows, use the **Workflow Agent**:

```
@workspace Act as {{PROJECT_NAME}} Workflow agent from .github/agents/workflow-agent.md

Fix workflow permissions issue in .github/workflows/my-workflow.yml
```

The Workflow Agent specializes in:

- Debugging GitHub Actions workflows
- Fixing permission issues
- Optimizing CI/CD pipelines
- Security best practices
- Git operations in workflows

______________________________________________________________________

## Related Documentation

- **Git Workflows Guide**: `GIT_WORKFLOWS_GUIDE.md` — force-push patterns, PR handling, git pitfalls
- **Workflow Agent**: `.github/agents/workflow-agent.md`
- **Test Scenarios**: `docs/test-scenarios/TEST_SCENARIO_ADD_AL_APP_MERGE_CONFLICT_FIX.md`

______________________________________________________________________

**End of GitHub Actions Workflow Permissions Guide**
