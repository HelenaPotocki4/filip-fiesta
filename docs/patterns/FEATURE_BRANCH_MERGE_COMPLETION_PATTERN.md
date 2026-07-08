# Feature Branch Merge Completion Pattern

**Reusable Pattern for AI Agents Working with Git Feature Branches**

## 🎯 Purpose

Prevent agents from declaring work "complete" when changes exist only on feature branches and are not yet merged to main branch.

**Applies To**: Any AI agent system working with git feature branch workflows

______________________________________________________________________

## 🚨 The Problem

### Symptom

Agent reports "✅ Done!" but user cannot see the changes.

### Pattern

1. Agent creates feature branch
1. Agent makes changes, commits
1. Agent pushes to remote
1. Agent declares "DONE! Ready for testing!"
1. User looks at main branch → **Changes not visible**
1. User: "Where is that? I don't see it."
1. Agent realizes: "Oh, I didn't merge to main!"

### Why This Happens

- **Feature branch workflow confusion** - Push to remote ≠ Changes on main
- **Incomplete mental model** - Thinks "pushed = available"
- **Missing completion step** - Forgets merge is required
- **No verification** - Doesn't check if changes visible on main

______________________________________________________________________

## ✅ The Solution

### Complete Feature Branch Workflow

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

# Step 4: MERGE TO MAIN (critical - don't skip!)
git checkout main
git pull origin main              # Get latest main
git merge feature/my-feature --no-ff  # Merge with merge commit
git push origin main              # Push merged main

# Step 5: VERIFY changes on main
git log --oneline -1              # Confirm merge commit
git branch --contains HEAD        # Verify main contains changes
```

### PowerShell Equivalent

```powershell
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

# Step 4: MERGE TO MAIN
git checkout main
git pull origin main
git merge feature/my-feature --no-ff
git push origin main

# Step 5: VERIFY
git log --oneline -1
```

______________________________________________________________________

## 📋 Completion Checklist

**Before declaring "DONE", agent MUST verify:**

**🔴 CRITICAL - User's Rule**:

> "Always when things are done I want to check it"
> → User can't check if not pushed to remote!
> → **ALWAYS push to remote before declaring "done"**

```markdown
- [ ] Changes committed to feature branch
- [ ] **Feature branch pushed to remote** ← User wants to check!
- [ ] **Merged to main branch** ← CRITICAL
- [ ] **Main branch pushed to remote** ← User needs to see it!
- [ ] **Verified changes visible on main**
```

### Verification Commands

**Verify Locally**:

```bash
# Verify current branch
git branch --show-current
# Expected: main

# Verify changes exist on main
git log --oneline -5
# Expected: See your commit/merge in recent history

# Verify file exists/modified
git diff HEAD~1 HEAD -- path/to/modified/file.md
# Expected: See your changes
```

**Verify on Remote** (CRITICAL - User wants to check!):

```bash
# Verify feature branch on remote
git ls-remote --heads origin feature/my-feature
# Expected: Should return SHA if pushed

# Verify main on remote
git fetch origin main
git log origin/main --oneline -5
# Expected: See your merge commit

# Alternative: Check on GitHub
# https://github.com/org/repo/tree/feature/my-feature
```

**🔴 RULE**: If user can't see it on GitHub, it's NOT done!

______________________________________________________________________

## 🔍 Decision Matrix

### When to Merge Immediately

✅ **YES - Merge right away:**

- Small documentation fixes
- Bug fixes (non-controversial)
- Urgent hotfixes
- Solo development (no review needed)
- Agent-generated content (specs, docs)

### When to Create PR Instead

✅ **YES - Create PR, don't merge yet:**

- Large features requiring human review
- Breaking changes
- Architecture modifications
- Team collaboration (multiple people involved)
- Changes needing approval

### Communication Pattern

**If NOT merging immediately:**

```
"✅ Changes complete and pushed to feature/my-feature branch.

⚠️ NOT YET on main - PR created for review:
https://github.com/org/repo/pull/123

Will be available on main after PR approval and merge."
```

**If merging immediately:**

```
"✅ Changes complete:
- Committed to feature/my-feature
- Merged to main
- Pushed to remote
- Verified on main

Changes now visible on main branch ✅"
```

______________________________________________________________________

## ⚠️ Common Mistakes

### Mistake #1: Assuming Push = Done

❌ **WRONG**:

```bash
git push origin feature/my-feature
echo "✅ Done!"
```

✅ **CORRECT**:

```bash
git push origin feature/my-feature
git checkout main
git merge feature/my-feature --no-ff
git push origin main
echo "✅ Done and merged to main!"
```

### Mistake #2: Saying "Done" Without Verification

❌ **WRONG**:

```
Agent: "Pushed to remote, done!"
User: "Where is it? I don't see it."
Agent: "Oh, it's on feature branch, not main."
```

✅ **CORRECT**:

```
Agent: "Merged to main and verified. Changes visible at:"
- File: path/to/file.md (lines 100-150)
- Commit: abc1234 on main branch
```

### Mistake #3: Incomplete Workflow Documentation

❌ **WRONG** (in agent instructions):

```markdown
Workflow:
1. Create branch
2. Commit changes
3. Push to remote
```

✅ **CORRECT**:

```markdown
Workflow:
1. Create feature branch
2. Commit changes
3. Push to remote
4. **Merge to main** ← Don't forget!
5. Verify changes on main
```

______________________________________________________________________

## 🧪 Testing Pattern

### Manual Test: Feature Branch Workflow

```bash
# Test 1: Create feature branch
git checkout -b test/feature-branch-test
echo "test" > test.txt
git add test.txt
git commit -m "test: Feature branch workflow"

# Test 2: Push to remote
git push origin test/feature-branch-test

# Test 3: Check main (should NOT have test.txt yet)
git checkout main
ls test.txt
# Expected: File not found (not on main yet)

# Test 4: Merge to main
git merge test/feature-branch-test --no-ff
git push origin main

# Test 5: Verify on main
ls test.txt
# Expected: File found! ✅

# Cleanup
git branch -d test/feature-branch-test
git push origin --delete test/feature-branch-test
rm test.txt
git add test.txt
git commit -m "test: Cleanup"
git push origin main
```

______________________________________________________________________

## 🤖 AI Agent Implementation

### Pre-Completion Check (Pseudocode)

```python
def declare_task_complete():
    """Before declaring task complete, verify workflow complete."""
    
    # Get current branch
    current_branch = run_command("git branch --show-current")
    
    # If on feature branch, warn!
    if current_branch != "main":
        return f"⚠️ Still on {current_branch} branch. Merge to main first!"
    
    # Verify changes exist on main
    recent_commits = run_command("git log --oneline -5")
    
    if expected_commit_message not in recent_commits:
        return "⚠️ Changes not found in main branch history!"
    
    # All checks passed
    return "✅ Task complete and verified on main branch!"
```

### Agent Instruction Template

````markdown
## Feature Branch Workflow

When completing work:

1. **Create feature branch**: `git checkout -b feature/name`
2. **Make changes**: Edit, add, commit
3. **Push to remote**: `git push origin feature/name`
4. **MERGE TO MAIN**:
   ```bash
   git checkout main
   git pull origin main
   git merge feature/name --no-ff
   git push origin main
````

5. **VERIFY on main**: Check changes visible

**BEFORE declaring "done":**

- [ ] On main branch (not feature branch)
- [ ] Changes visible in `git log`
- [ ] Files modified/created exist on main
- [ ] Main pushed to remote

**Only then** report: "✅ Task complete and merged to main"

````

---

## 📊 Real-World Example

**From**: BE-terna Retail project (Feb 11, 2026)

### What Happened

**Agent work**:
1. Created `docs/agent-selection-clarity` branch
2. Added Teachable Moments #5 & #6 to copilot-instructions.md
3. Committed and pushed to remote
4. Declared: "✅ ALL STEPS COMPLETED - READY FOR TESTING!"

**User response**:
> "I don't see agent selection, where is that?"

**Root cause**: Changes on feature branch, not merged to main.

### What Should Have Happened

```bash
# After push
git checkout main
git pull origin main
git merge docs/agent-selection-clarity --no-ff -m "Merge: Add Teachable Moments #5 & #6"
git push origin main

# Then verify
git log --oneline -1
# Output: "Merge: Add Teachable Moments #5 & #6"

# THEN declare done
echo "✅ Changes merged to main and pushed to remote"
````

______________________________________________________________________

## 🎓 Learning Outcomes

After implementing this pattern, agents will:

1. ✅ **Understand** - Push to feature branch ≠ Changes on main
1. ✅ **Remember** - Merge step is NOT optional in feature branch workflow
1. ✅ **Verify** - Always check changes visible on main before "done"
1. ✅ **Communicate** - Set correct expectations about where changes are

______________________________________________________________________

## 📚 Related Patterns

- **BRANCH_SCOPE_CREEP_PATTERN.md** - One branch = one concern
- **GIT_BRANCH_FIRST_WORKFLOW_FOR_AI_AGENTS.md** - Check branch before coding
- **AGENT_SELECTION_DECISION_MATRIX.md** - Choose right agent for task

______________________________________________________________________

## 🔖 Summary

**Problem**: Agent declares "done" but changes not on main branch.

**Solution**: Complete feature branch workflow includes merge to main.

**Checklist**:

1. Create feature branch
1. Commit changes
1. Push to remote
1. **MERGE to main** ← Critical step!
1. Push main to remote
1. **Verify on main** ← Before "done"

**Remember**: `git push` alone is NOT completion. Merge + Verify = Done! ✅

______________________________________________________________________

**Applies To**: Git feature branch workflows in any language/framework\
**Created**: February 11, 2026\
**Source Project**: BE-terna Retail (Business Central AL)\
**License**: Reusable pattern for any AI agent system
