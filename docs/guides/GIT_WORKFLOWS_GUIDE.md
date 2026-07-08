# Git Workflows & Operations Best Practices

**Last Updated**: 2026-02-10\
**Status**: Active Reference\
**Audience**: DevOps engineers, workflow authors, developers automating git operations

______________________________________________________________________

## Overview

This guide documents critical learnings and best practices for git operations in automated workflows, particularly GitHub Actions. It covers force-push patterns, PR handling, common pitfalls, and testing strategies.

**Key Topics**:

- Force-push patterns for automated workflows
- Handling existing PRs in automation
- Common git pitfalls and solutions
- Testing git operations
- Workflow best practices

______________________________________________________________________

## Table of Contents

1. [Critical Learnings from Production](#critical-learnings-from-production)
1. [Force-Push Pattern for Automated Workflows](#force-push-pattern-for-automated-workflows)
1. [Handling Existing PRs](#handling-existing-prs-in-automated-workflows)
1. [Common Git Pitfalls](#common-git-pitfalls-in-workflows)
1. [Testing Git Operations](#testing-git-operations-in-workflows)
1. [Checklist](#checklist-for-git-operations-in-workflows)

______________________________________________________________________

## Critical Learnings from Production

### The Add AL App Workflow Issue

**Context**: The Add AL App workflow had a long-standing merge conflict issue when re-running with the same app name. This section documents the solution and lessons learned.

#### The Problem

**Original Issue** ([BUG] Add AL App Action - Merge conflicts):

```
CONFLICT (add/add): Merge conflict in app.json
Automatic merge failed; fix conflicts and then commit the result.
❌ ERROR: Failed to merge remote changes
```

#### Root Cause

- Workflow used `git pull --no-rebase` to merge remote changes when branch exists
- This caused conflicts when files had different content
- Common scenario: User re-runs workflow after closing/abandoning previous PR

#### The Solution

Use force-push for automated resource creation workflows (details in next section).

______________________________________________________________________

## Force-Push Pattern for Automated Workflows

### When to Use Force-Push

Force-push is appropriate for:

✅ **Automated workflows creating new resources** (not collaborative development)\
✅ **Branch is temporary** (will be merged via PR and deleted)\
✅ **Creating new files**, not modifying existing shared code\
✅ **No human collaboration on the branch**

### Implementation Pattern

```bash
# Check if remote branch exists
git fetch origin "$BRANCH_NAME" 2>/dev/null || true

if git ls-remote --heads origin "$BRANCH_NAME" | grep -q "refs/heads/${BRANCH_NAME}$"; then
  echo "⚠️  Remote branch already exists"
  echo "ℹ️  Since this is an automated workflow creating new resources,"
  echo "   we'll overwrite the remote branch with the new content."
  
  # Use force-with-lease for safety (protects against race conditions)
  if git push --force-with-lease origin "$BRANCH_NAME"; then
    echo "✅ Successfully force-pushed branch to remote"
  else
    echo "❌ ERROR: Failed to force-push branch to remote"
    echo "This can happen if the remote branch was updated during this workflow run"
    exit 1
  fi
else
  # New branch - normal push
  if git push origin "$BRANCH_NAME"; then
    echo "✅ Successfully pushed branch to remote"
  else
    echo "❌ ERROR: Failed to push branch to remote"
    exit 1
  fi
fi
```

### Why `--force-with-lease` is Safer than `--force`

- ✅ **Protects against unexpected remote changes** (race conditions)
- ✅ **Fails if remote was updated by another process**
- ✅ **Safer than blind `--force`** which overwrites everything
- ❌ **Still destructive** (by design for this use case)

### When NOT to Use Force-Push

❌ **Collaborative development branches** - Multiple people working\
❌ **Long-lived feature branches** - Shared work in progress\
❌ **Main/protected branches** - Production code\
❌ **Branches with PR reviews** - After reviewers have commented

### Alternative for Collaborative Work

Use proper merge/rebase strategies:

```bash
# For collaborative branches
git pull --rebase origin "$BRANCH_NAME"
# Or
git pull --no-rebase origin "$BRANCH_NAME"  # But handle conflicts!
```

______________________________________________________________________

## Handling Existing PRs in Automated Workflows

### The Problem

`gh pr create` fails if PR already exists for the branch.

### The Solution

Check for existing PR and update it instead:

```bash
# Check if PR already exists
EXISTING_PR=$(gh pr list --head "$BRANCH_NAME" --json number --jq '.[0].number' 2>/dev/null || echo "")

if [ -n "$EXISTING_PR" ]; then
  echo "ℹ️  PR #$EXISTING_PR already exists for this branch"
  echo "   Updating PR with latest changes..."
  
  # Update existing PR
  gh pr edit "$EXISTING_PR" --body-file /tmp/pr-body.md
  echo "✅ Updated existing PR #$EXISTING_PR"
else
  # Create new PR
  gh pr create \
    --head "$BRANCH_NAME" \
    --title "Your PR Title" \
    --body-file /tmp/pr-body.md
  echo "✅ Pull request created successfully"
fi
```

______________________________________________________________________

## Common Git Pitfalls in Workflows

### 1. Not Checking if Remote Branch Exists

#### ❌ Bad

```bash
git checkout -b "$BRANCH_NAME"
git commit -m "Changes"
git push origin "$BRANCH_NAME"  # Fails if branch exists with different commits
```

#### ✅ Good

```bash
git checkout -b "$BRANCH_NAME"
git commit -m "Changes"

# Check and handle remote branch
git fetch origin "$BRANCH_NAME" 2>/dev/null || true
if git ls-remote --heads origin "$BRANCH_NAME" | grep -q "$BRANCH_NAME"; then
  # Handle existing branch (force-push, merge, or fail with clear message)
  git push --force-with-lease origin "$BRANCH_NAME"
else
  git push origin "$BRANCH_NAME"
fi
```

### 2. Using `git pull` Without Handling Merge Conflicts

#### ❌ Bad

```bash
git pull origin "$BRANCH_NAME"  # Can fail with conflicts, no error handling
git push origin "$BRANCH_NAME"
```

#### ✅ Good

```bash
if git pull origin "$BRANCH_NAME" --no-rebase; then
  echo "✅ Successfully merged remote changes"
else
  echo "❌ ERROR: Failed to merge remote changes"
  echo "This usually means there are conflicts."
  echo "💡 Solutions:"
  echo "1. Delete the remote branch and re-run"
  echo "2. Manually resolve conflicts"
  exit 1
fi
```

### 3. Not Using `|| true` for Optional Commands

#### ❌ Bad

```bash
set -e  # Exit on any error
git fetch origin "$BRANCH_NAME"  # Fails if branch doesn't exist, stops workflow
```

#### ✅ Good

```bash
set -e  # Exit on any error
git fetch origin "$BRANCH_NAME" 2>/dev/null || true  # Continues even if branch doesn't exist
```

______________________________________________________________________

## Testing Git Operations in Workflows

### Test Scenarios

Always test these scenarios:

1. **First time** - Branch doesn't exist (happy path)
1. **Re-run** - Branch exists with same content (idempotent)
1. **Re-run** - Branch exists with different content (conflict scenario)
1. **Concurrent** - Two workflows running simultaneously
1. **Race condition** - Remote updated between fetch and push

### Example Test Case

From TEST_SCENARIO_ADD_AL_APP_MERGE_CONFLICT_FIX.md:

```markdown
### Test Case 2: Re-Running Workflow with Same App Name

**Steps**:
1. Run workflow with app "WarehouseExtension"
2. PR created successfully
3. Re-run SAME workflow with SAME inputs
4. Verify: No merge conflicts, branch force-pushed, PR updated

**Expected**:
✅ Workflow completes successfully (NO MERGE CONFLICT!)
✅ Log shows: "force-pushed branch to remote"
✅ PR updated (not new PR created)
✅ No "CONFLICT (add/add)" errors
```

______________________________________________________________________

## Checklist for Git Operations in Workflows

Before committing workflow changes:

- [ ] Check if remote branch exists before pushing
- [ ] Handle case where branch already exists
- [ ] Use `--force-with-lease` for automated resource creation workflows
- [ ] Add clear error messages for all failure scenarios
- [ ] Handle existing PRs (update instead of failing to create)
- [ ] Test with branch already existing remotely
- [ ] Test with PR already existing
- [ ] Use `|| true` for optional git commands
- [ ] Add informational messages explaining what's happening
- [ ] Validate YAML syntax before committing

______________________________________________________________________

## Related Documentation

- **Test Scenario**: `docs/test-scenarios/TEST_SCENARIO_ADD_AL_APP_MERGE_CONFLICT_FIX.md`
- **Session Log**: See Jan 23, 2026 sessions in `SESSION_LOG.md`
- **Affected Workflow**: `.github/workflows/add-al-app.yml`
- **Workflow Permissions Guide**: See copilot-instructions.md for `workflows: write` requirements

______________________________________________________________________

## Additional Best Practices

### Git Configuration in Workflows

Always configure git identity:

```bash
git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
```

### Branch Naming Conventions

Use consistent branch naming in workflows:

- `workflow/feature-name` - For workflow-created features
- `auto/resource-name` - For automated resource creation
- `bot/task-name` - For bot-initiated changes

### Logging and Debugging

Add informative messages:

```bash
echo "ℹ️  Checking if branch exists..."
echo "✅ Branch created successfully"
echo "❌ ERROR: Operation failed"
echo "⚠️  Warning: Proceeding with caution"
```

Use different prefixes for visibility:

- ℹ️ (Information)
- ✅ (Success)
- ❌ (Error)
- ⚠️ (Warning)

______________________________________________________________________

## Git Root Discovery Pattern

**Problem**: Multi-computer development with different repository paths breaks code.

**Solution**: Use `.git` as guiding star - dynamically discover repository root on ANY computer.

### The Problem

```
Developer Laptop:     C:\Development\GitHub\MyProject
Developer Desktop:    D:\Code\Projects\MyProject
CI/CD Server:         /home/runner/work/MyProject
Colleague's Machine:  /Users/john/workspace/MyProject
```

**Traditional Approach (FAILS)**:

```bash
# ❌ Hardcoded path - only works on one computer
file_path="C:/Development/GitHub/MyProject/src/main.py"

# ❌ Assumes current directory - fragile
file_path="../src/main.py"
```

### The Solution

**Universal Pattern** (works on ANY computer):

#### PowerShell

```powershell
# STEP 1: Discover repository root dynamically
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')  # Convert to Windows paths

# STEP 2: Build ALL paths from git root
$srcPath = Join-Path $gitRoot "src"
$filePath = Join-Path $gitRoot "src\main.py"
$testPath = Join-Path $gitRoot "tests\test_main.py"

# STEP 3: Use these paths - they work EVERYWHERE
Get-Content $filePath
```

#### Bash/Linux

```bash
# STEP 1: Discover repository root
GIT_ROOT=$(git rev-parse --show-toplevel)

# STEP 2: Build paths
SRC_PATH="$GIT_ROOT/src"
FILE_PATH="$GIT_ROOT/src/main.py"
TEST_PATH="$GIT_ROOT/tests/test_main.py"

# STEP 3: Use paths
cat "$FILE_PATH"
```

#### Python

```python
import subprocess
from pathlib import Path

# STEP 1: Discover repository root
git_root = subprocess.check_output(
    ['git', 'rev-parse', '--show-toplevel'],
    text=True
).strip()
git_root = Path(git_root)

# STEP 2: Build paths
src_path = git_root / "src"
file_path = git_root / "src" / "main.py"

# STEP 3: Use paths
with open(file_path) as f:
    content = f.read()
```

### Benefits

- ✅ **Works on ANY computer** (laptop, desktop, CI/CD, colleague's machine)
- ✅ **No hardcoded paths** - dynamically discovered
- ✅ **Session-independent** - doesn't rely on stale session context
- ✅ **Reliable** - based on git's own path resolution

**Reference**: See `docs/articles/GIT_ROOT_DISCOVERY_PATTERN.md` for complete pattern.

______________________________________________________________________

## Feature Branch Merge Completion Pattern

**Problem**: Agents declare work "complete" when changes exist only on feature branches, not merged to main.

### The Problem

**Symptom**: Agent reports "✅ Done!" but user cannot see the changes.

**Pattern**:

1. Agent creates feature branch
1. Agent makes changes, commits
1. Agent pushes to remote
1. Agent declares "DONE! Ready for testing!"
1. User looks at main branch → **Changes not visible**
1. User: "Where is that? I don't see it."

**Why This Happens**:

- Push to remote ≠ Changes on main
- Incomplete mental model
- Missing merge step
- No verification

### The Solution

**Complete Feature Branch Workflow**:

```bash
# Step 1: Create feature branch
git checkout main
git pull origin main
git checkout -b feature/my-feature

# Step 2: Make changes
# ... edit files ...
git add .
git commit -m "feat: My feature"

# Step 3: Push to remote
git push origin feature/my-feature

# Step 4: MERGE TO MAIN (method depends on branch protection)
# 
# Method A: If main is protected (requires PR) - RECOMMENDED
gh pr create --title "feat: My feature" --body "Description"
gh pr merge --merge  # Or use GitHub UI to merge PR

# Method B: If main is NOT protected (direct push allowed)
git checkout main
git pull origin main              # Get latest main
git merge feature/my-feature --no-ff  # Merge with merge commit
git push origin main              # Push merged main

# Step 5: VERIFY changes on main
git log --oneline -1              # Confirm merge commit on local main
git fetch origin                  # Update remote refs
git rev-parse main origin/main    # SHAs should match if remote main has the merge
git log --oneline -1 origin/main  # Confirm merge commit visible on remote main
```

### Completion Checklist

**Before declaring "DONE", agent MUST verify:**

- [ ] Changes committed to feature branch?
- [ ] Feature branch pushed to remote?
- [ ] Feature branch merged to main?
- [ ] Main branch pushed to remote?
- [ ] Changes visible on remote main branch?
- [ ] Merge commit visible in git log?

**🔴 CRITICAL - User's Rule**:

> "Always when things are done I want to check it"
> → User can't check if not pushed to remote!
> → **ALWAYS push to remote before declaring "done"**

### When to Merge

**Merge immediately for:**

- ✅ Small features (1-2 commits)
- ✅ Documentation updates
- ✅ Bug fixes
- ✅ Independent changes

**Use PR for:**

- ⚠️ Large features (>5 commits)
- ⚠️ Breaking changes
- ⚠️ Team collaboration needed
- ⚠️ Code review required

**Reference**: See `docs/articles/FEATURE_BRANCH_MERGE_COMPLETION_PATTERN.md` for complete pattern.

______________________________________________________________________

**End of Git Workflows Guide**
