# Test Scenario: Remove peter-evans Action and Improve Error Messaging

**Date Created**: 2026-01-25  
**Created By**: GitHub Copilot AI Assistant  
**Related Issue**: [BUG] Ad Al App - peter-evans action not allowed and initialization error  

---

## What Was Changed

Fixed two critical issues in GitHub Actions workflows:

### Issue 1: peter-evans Action Removal
**Files Modified**:
- `.github/workflows/initialize-repository.yml`
- `.github/workflows/initialize-copilot-instructions.yml`

**Changes**:
- Removed `peter-evans/create-pull-request@v5` action (violates repository security policy)
- Replaced with native git commands: `git add`, `git commit`, `git push`
- Added `gh pr create` and `gh pr edit` for PR management
- Implemented `--force-with-lease` for safe re-runs
- Handles existing PRs gracefully (updates instead of failing)

### Issue 2: Enhanced Error Messaging
**Files Modified**:
- `.github/workflows/add-al-app.yml`

**Changes**:
- Improved error message clarity for repositories created from template
- Added visual emphasis ("↑↑↑ FILL THIS IN! ↑↑↑") to highlight required inputs
- Restructured message to emphasize SOLUTION 1 (easiest approach)
- Made it explicit that repository was created from template

---

## Test Steps

### Test 1: Initialize Repository Workflow (No peter-evans)

**Action**: Run "Initialize Repository" workflow on a fresh repository  
**Expected**: 
- Workflow completes successfully
- Creates PR using native git commands and `gh pr create`
- PR contains initialization summary
- No errors about peter-evans action

**Verify**:
1. Go to Actions → "🚀 Initialize Repository" → Run workflow
2. Fill in all required fields:
   - Project Name: TestProject
   - Author: Test User
   - Primary Language: Python
3. Wait for workflow to complete
4. Check workflow logs for:
   - ✅ "Committing and pushing changes..."
   - ✅ "Successfully pushed branch to remote"
   - ✅ "Pull request created successfully"
5. Verify PR was created with title "🚀 Initialize Repository: TestProject"

**Log Patterns to Check**:
```
✅ Successfully pushed branch to remote
📝 Creating pull request...
✅ Pull request created successfully with labels
```

### Test 2: Initialize Repository Workflow (Re-run Scenario)

**Action**: Re-run "Initialize Repository" workflow with same project name  
**Expected**:
- Workflow detects existing branch
- Uses force-push with `--force-with-lease`
- Updates existing PR or creates new one
- No merge conflicts

**Verify**:
1. Re-run workflow with same project name: TestProject
2. Check workflow logs for:
   - ⚠️ "Remote branch already exists"
   - 🔄 "Using force-push to update remote branch"
   - ✅ "Successfully force-pushed branch to remote"
3. Check if PR was updated or new PR created
4. No errors or conflicts

**Log Patterns to Check**:
```
⚠️  Remote branch 'init/repository-testproject' already exists
🔄 Using force-push to update remote branch...
✅ Successfully force-pushed branch to remote
```

### Test 3: Initialize Copilot Instructions Workflow (No peter-evans)

**Action**: Run "Initialize Copilot Instructions" workflow  
**Expected**:
- Workflow completes successfully
- Creates PR using native git commands
- No errors about peter-evans action

**Verify**:
1. Go to Actions → "🔧 Initialize Copilot Instructions" → Run workflow
2. Fill in all fields:
   - Project Name: TestProject
   - Primary Language: Python
   - Tech Stack: Django, SQLAlchemy
   - Database: PostgreSQL
   - Architecture: Clean Architecture
3. Check workflow logs for git operations and PR creation
4. Verify PR was created with title "🔧 Initialize Copilot Instructions for TestProject"

### Test 4: Add AL App Workflow - Clear Error Message

**Action**: Run "Add AL App" workflow on uninitialized repository WITHOUT filling [INIT] fields  
**Expected**:
- Workflow fails with clear, helpful error message
- Error explicitly states repository was created from template
- Shows visual emphasis on required fields
- Provides clear solution steps

**Verify**:
1. Create NEW repository from template
2. Do NOT initialize it first
3. Go to Actions → "➕ Add New AL App" → Run workflow
4. Fill ONLY app-specific fields (NOT the [INIT] fields):
   - App Name: TestApp
   - ID Range: 50100..50199
   - BC Version: 27.0
5. Do NOT fill:
   - 🆕 [INIT] Project Name: (leave empty)
   - 🆕 [INIT] Author: (leave empty)
6. Run workflow
7. Verify workflow fails with improved error message

**Expected Error Message Pattern**:
```
❌ ERROR: Repository has NOT been initialized!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 CRITICAL: Repository needs initialization!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 Diagnostic Information:
   Repository: fmoricchatgpt/[repo-name]
   Placeholders found: Yes ({{PROJECT_NAME}} detected)
   Repository created from template: Yes
   Initialization inputs: NOT provided

⚠️  YOUR REPOSITORY WAS CREATED FROM THE TEMPLATE

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 SOLUTION 1 (EASIEST): Initialize AND add app in ONE step
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   📝 🆕 [INIT] Project Name: YourProjectName
      ↑↑↑ FILL THIS IN! ↑↑↑

   📝 🆕 [INIT] Author name: Your Name
      ↑↑↑ FILL THIS IN! ↑↑↑
```

### Test 5: Add AL App Workflow - With Initialization Inputs

**Action**: Run "Add AL App" workflow on uninitialized repository WITH [INIT] fields filled  
**Expected**:
- Workflow succeeds
- Initializes repository AND creates app in one step
- No errors

**Verify**:
1. Create NEW repository from template
2. Go to Actions → "➕ Add New AL App" → Run workflow
3. Fill ALL fields including [INIT] fields:
   - App Name: TestApp
   - ID Range: 50100..50199
   - BC Version: 27.0
   - 🆕 [INIT] Project Name: MyALProject
   - 🆕 [INIT] Author: John Doe
   - 🆕 [INIT] Author email: john@example.com
4. Run workflow
5. Verify workflow succeeds
6. Check logs for:
   - "✅ INITIALIZATION INPUTS PROVIDED!"
   - "🔧 AUTO-INITIALIZATION MODE ENABLED"
   - "Will replace all template placeholders"
7. Verify PR was created

**Log Patterns to Check**:
```
✅ INITIALIZATION INPUTS PROVIDED!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔧 AUTO-INITIALIZATION MODE ENABLED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Placeholders detected: Will be replaced automatically
✅ Initialization inputs provided:
   - Project Name: MyALProject
   - Author: John Doe

⏭️  Workflow will:
   1. Replace all template placeholders with your values
   2. Create the AL app

This combines initialization + app creation in one step!
```

---

## Log Analysis Points

### Workflow Log Files to Check:
- GitHub Actions workflow run logs (in browser)
- Look for step outputs in "Commit and Push Changes" step
- Look for step outputs in "Create Pull Request" step

### What to Look For:

#### Success Indicators:
- ✅ "Successfully pushed branch to remote"
- ✅ "Pull request created successfully"
- ✅ "Updated existing pull request"
- ✅ "INITIALIZATION INPUTS PROVIDED!"

#### Error Indicators (Expected in Test 4):
- ❌ "ERROR: Repository has NOT been initialized!"
- ⚠️ "YOUR REPOSITORY WAS CREATED FROM THE TEMPLATE"

#### Force-Push Indicators (Expected in Test 2):
- ⚠️ "Remote branch already exists"
- 🔄 "Using force-push to update remote branch"
- ✅ "Successfully force-pushed branch to remote"

---

## Test Commands

### Verify No peter-evans Actions Remain:
```bash
# Search all workflow files for peter-evans
grep -r "peter-evans" .github/workflows/

# Expected output: (empty - no results)
```

### Validate YAML Syntax:
```bash
# Check initialize-repository.yml
python3 -c "import yaml; yaml.safe_load(open('.github/workflows/initialize-repository.yml'))"

# Check initialize-copilot-instructions.yml
python3 -c "import yaml; yaml.safe_load(open('.github/workflows/initialize-copilot-instructions.yml'))"

# Check add-al-app.yml
python3 -c "import yaml; yaml.safe_load(open('.github/workflows/add-al-app.yml'))"

# Expected: No output (means valid YAML)
```

### Check Git Operations in Workflows:
```bash
# Find all git operations
grep -n "git checkout\|git add\|git commit\|git push" .github/workflows/*.yml

# Find all PR operations
grep -n "gh pr create\|gh pr edit" .github/workflows/*.yml
```

---

## Success Criteria

- [ ] Test 1: Initialize Repository workflow completes without peter-evans errors
- [ ] Test 2: Re-running Initialize Repository uses force-push successfully
- [ ] Test 3: Initialize Copilot Instructions workflow completes successfully
- [ ] Test 4: Add AL App shows clear error when [INIT] fields not filled
- [ ] Test 5: Add AL App succeeds when [INIT] fields ARE filled
- [ ] No peter-evans actions remain in any workflow
- [ ] All YAML files are syntactically valid
- [ ] PRs are created successfully with native commands
- [ ] Error messages are clear and actionable

---

## If Issues Found

### Issue: Workflow fails with permission error

**Symptoms**: "Failed to push branch to remote"

**Diagnosis**:
Check workflow logs for:
```
❌ ERROR: Failed to push branch to remote

This can happen if:
1. There are permission issues
```

**Solution**:
1. Go to repository Settings → Actions → General
2. Under "Workflow permissions", select "Read and write permissions"
3. Check ✅ "Allow GitHub Actions to create and approve pull requests"
4. Click Save
5. Re-run workflow

### Issue: Workflow still shows peter-evans action error

**Symptoms**: Error about peter-evans action not allowed

**Diagnosis**:
```bash
grep -r "peter-evans" .github/workflows/
```

**Solution**:
If any results found, those files need to be updated with the same pattern:
1. Remove `uses: peter-evans/create-pull-request@v5` step
2. Add "Commit and Push Changes" step with git operations
3. Add "Create Pull Request" step with gh pr commands

### Issue: Force-push fails with "failed to push some refs"

**Symptoms**: Force-push attempt fails

**Diagnosis**:
Check if remote branch was updated by another process during workflow run

**Solution**:
1. Delete remote branch manually: `git push origin --delete branch-name`
2. Re-run workflow

---

## Test Results

**Status**: ⏸️ Awaiting User Testing

### User Testing Results:
- **Tested By**: [User Name]
- **Test Date**: YYYY-MM-DD
- **Result**: ✅ PASS / ❌ FAIL / ⚠️ NEEDS WORK
- **Comments**: 

### Tests Completed:
- [ ] Test 1: Initialize Repository workflow
- [ ] Test 2: Initialize Repository re-run
- [ ] Test 3: Initialize Copilot Instructions workflow
- [ ] Test 4: Add AL App error message
- [ ] Test 5: Add AL App with initialization

### Issues Found:
- None / List issues

### Workflow Log Excerpts:
```
[Paste relevant log entries here if issues found]
```

---

## After User Confirms "OK"

Once user says: **"ok"**, **"looks good"**, **"approved"**, or **"works"**

**then proceed to:**
1. ✅ Mark test as PASSED in this document
2. ✅ Update SESSION_LOG.md with test results
3. ✅ Consider any additional documentation updates
4. ✅ Close related issues

**This is a workflow fix - no user-facing documentation changes needed unless issues are found during testing.**

---

## Notes

### Technical Implementation Notes:

**Git Operations Pattern**:
All three workflows now use consistent git operations:
1. Configure git with github-actions[bot] identity
2. Sanitize names for branch names (lowercase, remove special chars)
3. Create and checkout branch
4. Stage and commit changes with detailed commit messages
5. Check if remote branch exists
6. If exists: force-push with `--force-with-lease`
7. If not exists: normal push

**PR Operations Pattern**:
All three workflows now use consistent PR operations:
1. Check if PR already exists using `gh pr list`
2. If exists: update with `gh pr edit`
3. If not exists: create with `gh pr create`
4. Fallback: try without labels if label creation fails
5. Assign to workflow actor

**Security Considerations**:
- `--force-with-lease` is safe for automated workflows because:
  - Protects against race conditions
  - Only overwrites if no unexpected changes
  - Appropriate for temporary branches that will be merged via PR
  - Not used on main/protected branches

### Related Documentation:
- `HOW_TO_ADD_NEW_AL_APP.md` - Explains initialization options
- `.github/workflows/add-al-app.yml` - Workflow implementation
- `.github/workflows/initialize-repository.yml` - Workflow implementation
- `.github/workflows/initialize-copilot-instructions.yml` - Workflow implementation
- `docs/test-scenarios/TEST_SCENARIO_ADD_AL_APP_MERGE_CONFLICT_FIX.md` - Related fix
