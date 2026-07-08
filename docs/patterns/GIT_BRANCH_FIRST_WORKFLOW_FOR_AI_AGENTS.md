# Git Branch-First Workflow for AI Agents

**Pattern Category**: Development Workflow\
**Applies To**: Any AI agent system performing code changes via git\
**Risk Level**: CRITICAL - Direct main branch commits violate best practices\
**Date Established**: February 11, 2026

______________________________________________________________________

## 🎯 Purpose

This pattern ensures AI agents **ALWAYS create feature branches BEFORE making code changes**, preventing accidental commits directly to protected branches (main/master).

______________________________________________________________________

## ❌ The Problem

**Scenario**: AI agent receives implementation task and starts coding immediately.

**What Goes Wrong**:

1. Agent checks out repository (defaults to `main` branch)
1. Agent modifies files directly on `main`
1. Agent commits changes to `main` branch
1. Changes pushed to remote `main` (bypassing PR review)
1. Violates team workflow and git best practices

**Real Incident** (Feb 11, 2026):

- BC27 Phase A implementation (~650 lines) committed directly to `main`
- Should have been on `feature/bc27-phase-a` branch
- No PR review, no CI/CD checks
- Discovered only after push to remote

______________________________________________________________________

## ✅ The Solution: Branch-First Workflow

**MANDATORY PATTERN**: Check branch → Create feature branch if needed → Then code

### Implementation for AI Agents

**Step 1: FIRST command in ANY implementation task**

```bash
# Check current branch
git branch --show-current
```

**Step 2: If on main/master → CREATE FEATURE BRANCH**

```bash
# Bash/Linux
if [ "$(git branch --show-current)" = "main" ]; then
  git checkout -b feature/descriptive-name
  echo "✅ Created feature branch"
fi

# PowerShell
if ((git branch --show-current) -eq "main") {
  git checkout -b feature/descriptive-name
  Write-Host "✅ Created feature branch"
}
```

**Step 3: ONLY THEN proceed with coding**

______________________________________________________________________

## 🔧 Pattern Integration

### For Custom AI Agents

**In agent system prompt/instructions**:

```markdown
BEFORE making ANY code changes:

1. Check current branch: `git branch --show-current`
2. If on `main` or `master`:
   - Create feature branch: `git checkout -b feature/<descriptive-name>`
   - Verify: `git branch --show-current`
3. ONLY THEN modify files

NEVER commit directly to main/master branch!
```

### For Task Delegation Systems

**When delegating implementation tasks**:

```markdown
YOUR TASK: [Implementation details]

CRITICAL - FIRST STEP (before any code):
1. Run: git branch --show-current
2. If result is "main" or "master":
   - Create branch: git checkout -b feature/[task-name]
3. Verify branch created
4. THEN proceed with implementation
```

______________________________________________________________________

## 📋 Branch Naming Conventions

**Pattern**: `<type>/<descriptive-name>`

**Types**:

- `feature/` - New features (e.g., `feature/user-authentication`)
- `fix/` - Bug fixes (e.g., `fix/login-validation`)
- `docs/` - Documentation (e.g., `docs/api-guide`)
- `test/` - Test additions (e.g., `test/auth-scenarios`)
- `refactor/` - Code refactoring (e.g., `refactor/database-layer`)
- `spec/` - Specifications (e.g., `spec/payment-integration`)

**Examples**:

```bash
git checkout -b feature/shopping-cart
git checkout -b fix/payment-timeout
git checkout -b docs/deployment-guide
```

______________________________________________________________________

## 🛡️ Prevention Strategies

### 1. Automatic Branch Verification

**Add to agent's first tool call**:

```python
def verify_branch_before_coding():
    current_branch = subprocess.check_output(
        ["git", "branch", "--show-current"], 
        text=True
    ).strip()
    
    if current_branch in ["main", "master"]:
        # Create feature branch
        branch_name = f"feature/{task_name}"
        subprocess.run(["git", "checkout", "-b", branch_name])
        print(f"✅ Created {branch_name}")
    
    return current_branch
```

### 2. Pre-Commit Hook

**Warn if committing to main**:

```bash
#!/bin/bash
# .git/hooks/pre-commit

BRANCH=$(git branch --show-current)

if [ "$BRANCH" = "main" ] || [ "$BRANCH" = "master" ]; then
  echo "❌ ERROR: Direct commits to $BRANCH are not allowed!"
  echo "Create a feature branch first: git checkout -b feature/name"
  exit 1
fi
```

### 3. Branch Protection Rules

**GitHub/GitLab settings**:

- Require pull requests for `main`
- Require status checks before merging
- Require code review approvals
- Prevent force-pushes to `main`

______________________________________________________________________

## 📊 Verification Checklist

**Before AI agent starts coding**:

- [ ] Agent checks current branch
- [ ] If on main → Creates feature branch
- [ ] Verifies branch created successfully
- [ ] ONLY THEN modifies files

**After AI agent completes work**:

- [ ] Changes committed to feature branch (NOT main)
- [ ] Feature branch pushed to remote
- [ ] Pull request created for review
- [ ] Main branch remains unchanged

______________________________________________________________________

## 🎓 Teachable Moments

### What Can Go Wrong

**Symptom**: "I committed to main by accident"

**Root Causes**:

1. Agent didn't check branch before coding
1. Repository cloned with `main` checked out by default
1. Agent assumed current branch was correct
1. No verification step in workflow

**Prevention**: Make branch verification THE FIRST STEP (not optional)

______________________________________________________________________

## 🔄 Standard Workflow

**Complete branch-first workflow**:

```bash
# 1. Start from main
git checkout main
git pull origin main

# 2. Create feature branch (BEFORE changes)
git checkout -b feature/my-feature

# 3. Verify
git branch --show-current  # Should show: feature/my-feature

# 4. Make changes
[modify files]

# 5. Commit frequently
git add .
git commit -m "feat: descriptive message"

# 6. Push feature branch
git push origin feature/my-feature

# 7. Create PR
gh pr create --title "feat: Feature Name" --body "Description"
```

**NEVER**:

```bash
# ❌ WRONG - No branch created
git checkout main
[modify files]
git commit -m "changes"
git push origin main  # Direct push to main!
```

______________________________________________________________________

## 🌍 Applies To

**Platforms**:

- GitHub
- GitLab
- Bitbucket
- Azure DevOps
- Any git-based version control

**Agent Types**:

- Code generation agents
- Refactoring agents
- Bug fix agents
- Documentation agents
- Test creation agents

**Languages**: Universal (all programming languages using git)

______________________________________________________________________

## 📚 Related Patterns

- **AGENT_DELEGATION_PROMPT_PATTERNS.md** - How to delegate tasks to agents
- **COPILOT_CLI_AGENT_BEST_PRACTICES.md** - General agent best practices
- **PR Review Workflow** - After branch created, how to review
- **Git Hooks Pattern** - Automated enforcement

______________________________________________________________________

## 🔍 Testing the Pattern

**Verification Test**:

1. Agent receives implementation task
1. Agent's FIRST command should be: `git branch --show-current`
1. If response is "main" → Agent MUST create feature branch
1. Agent should announce: "Working on branch: feature/xyz"
1. User verifies: `git branch --show-current` shows feature branch

**Success Criteria**:

- ✅ No commits on main branch after agent starts work
- ✅ All changes on feature branch
- ✅ PR created (not direct push to main)

______________________________________________________________________

## 💡 Key Takeaway

> **"Check branch FIRST, code SECOND"**
>
> One simple command prevents major workflow violations:
> `git branch --show-current`
>
> If result is "main" → Create feature branch\
> If result is feature branch → Proceed with coding

**This is NOT optional. This is MANDATORY for all AI agents making code changes.**

______________________________________________________________________

**Pattern Status**: ✅ **Production Ready**\
**Last Updated**: February 11, 2026\
**Maintenance**: Review when git workflow tools change (GitHub CLI, GitLab CLI, etc.)
