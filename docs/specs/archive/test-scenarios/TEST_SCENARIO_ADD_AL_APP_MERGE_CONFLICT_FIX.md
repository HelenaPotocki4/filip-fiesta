# Test Scenario: Add AL App Workflow - Merge Conflict Fix

**Test ID**: TEST-AL-APP-MERGE-FIX-001  
**Feature**: Add AL App GitHub Workflow  
**Test Type**: Integration Test  
**Priority**: Critical  
**Created**: January 23, 2026  
**Status**: Ready for Testing

---

## Overview

This test scenario validates the fix for the long-standing merge conflict issue in the "Add AL App" GitHub Actions workflow. The issue occurred when re-running the workflow with the same app name, causing `app.json` merge conflicts.

### Problem Being Fixed

**Original Issue**: [BUG] Add al App Action - Merge conflicts when re-running workflow

**Symptoms**:
```
CONFLICT (add/add): Merge conflict in BE-terna Retail/app.json
Automatic merge failed; fix conflicts and then commit the result.
❌ ERROR: Failed to merge remote changes
```

**Root Cause**: 
- Workflow used `git pull --no-rebase` to merge remote changes when branch exists
- This caused conflicts when `app.json` and other files had different content
- Common scenario: User re-runs workflow after closing/abandoning previous PR

---

## Solution Implemented

### Changes Made

**File**: `.github/workflows/add-al-app.yml`

**Key Changes**:

1. **Replaced `git pull` with `git push --force-with-lease`** (lines 884-937)
   - Removed problematic merge logic
   - Added force-push when remote branch exists
   - Added clear informational messages

2. **Added PR existence check and update logic** (lines 999-1036)
   - Check if PR already exists for the branch
   - Update existing PR instead of failing
   - Create new PR if none exists

### Why Force-Push is Safe Here

✅ **This is an automated workflow creating new resources**, not collaborative development  
✅ **Branch is temporary** - Will be merged via PR and deleted  
✅ **Creating new app files** - Not modifying existing shared code  
✅ **Force-with-lease** - Protects against unexpected race conditions  
✅ **Clear warnings** - Users are informed about the behavior  

---

## Test Cases

### Test Case 1: First-Time App Creation (Happy Path)

**Scenario**: User creates a new AL app for the first time

**Prerequisites**:
- Repository has no existing AL apps (or apps with different names)
- No branch named `feature/add-app-{app-name}` exists

**Steps**:
1. Navigate to Actions → "➕ Add New AL App"
2. Click "Run workflow"
3. Enter inputs:
   - App Name: `WarehouseExtension`
   - Description: `Warehouse management enhancements`
   - Publisher: (leave empty to inherit)
   - ID Range From: `50100`
   - ID Range To: `50199`
   - BC Version: `27.0 (BC 2025 Wave 1)`
   - Target: `Cloud`
   - Folder Structure: `By Module (custom folders)`
4. Click "Run workflow"
5. Wait for workflow to complete
6. Check the created PR

**Expected Results**:
- ✅ Workflow completes successfully
- ✅ Branch `feature/add-app-warehouseextension` created
- ✅ Files created:
  - `WarehouseExtension/app.json`
  - `WarehouseExtension/.vscode/launch.json`
  - `WarehouseExtension/README.md`
  - `WarehouseExtension/src/.examples/README.md`
- ✅ PR created with title "➕ Add AL App: WarehouseExtension (BC 27.0)"
- ✅ PR has labels: `al-app`, `enhancement`, `bc-27.0`
- ✅ Root README.md updated with app info
- ✅ Log shows: "📤 Pushing new branch to remote..." and "✅ Successfully pushed branch to remote"

**Validation Commands**:
```bash
# Check branch exists
git ls-remote --heads origin feature/add-app-warehouseextension

# Check files exist
ls -la WarehouseExtension/

# Check app.json content
cat WarehouseExtension/app.json | jq '.name, .id, .version'

# Check PR exists
gh pr list --head feature/add-app-warehouseextension
```

---

### Test Case 2: Re-Running Workflow with Same App Name (Main Fix)

**Scenario**: User re-runs workflow with same app name (simulates the original bug)

**Prerequisites**:
- Test Case 1 completed
- Branch `feature/add-app-warehouseextension` exists remotely
- PR #X exists for that branch

**Steps**:
1. Navigate to Actions → "➕ Add New AL App"
2. Click "Run workflow"
3. Enter **SAME** inputs as Test Case 1:
   - App Name: `WarehouseExtension`
   - ID Range From: `50100`
   - ID Range To: `50199`
   - BC Version: `27.0 (BC 2025 Wave 1)`
4. Click "Run workflow"
5. Wait for workflow to complete
6. Check the PR

**Expected Results**:
- ✅ Workflow completes successfully (NO MERGE CONFLICT!)
- ✅ Log shows:
  ```
  ⚠️  Remote branch 'feature/add-app-warehouseextension' already exists
  
  ℹ️  This usually means you previously ran this workflow with the same app name.
     Since this is an automated workflow creating new resources, we'll
     overwrite the remote branch with the new content.
  
  🔄 Using force-push to update remote branch...
  ✅ Successfully force-pushed branch to remote
     (Overwrote existing branch with new app configuration)
  ```
- ✅ Branch updated with new commit
- ✅ PR #X updated (not a new PR created)
- ✅ Log shows: "ℹ️  PR #X already exists for this branch" and "✅ Updated existing PR #X"
- ✅ No merge conflicts
- ✅ No "CONFLICT (add/add)" errors

**Validation Commands**:
```bash
# Check branch was force-pushed (commit hash changed)
git log --oneline origin/feature/add-app-warehouseextension -5

# Check PR still exists (same number)
gh pr list --head feature/add-app-warehouseextension

# Verify no merge commit exists
git log origin/feature/add-app-warehouseextension --merges
```

**CRITICAL**: This test case validates the main bug fix. If this fails with merge conflicts, the fix is not working.

---

### Test Case 3: Re-Running with Different Configuration

**Scenario**: User re-runs workflow with same app name but different ID range

**Prerequisites**:
- Test Case 1 and 2 completed
- Branch `feature/add-app-warehouseextension` exists

**Steps**:
1. Navigate to Actions → "➕ Add New AL App"
2. Click "Run workflow"
3. Enter inputs with **different ID range**:
   - App Name: `WarehouseExtension`
   - ID Range From: `50200` ← Changed
   - ID Range To: `50299` ← Changed
   - BC Version: `27.0 (BC 2025 Wave 1)`
4. Click "Run workflow"

**Expected Results**:
- ✅ Workflow completes successfully
- ✅ Branch force-pushed with new configuration
- ✅ app.json updated with new ID range (50200-50299)
- ✅ PR updated with new information
- ✅ No merge conflicts

**Validation Commands**:
```bash
# Checkout the branch and verify ID range
git checkout feature/add-app-warehouseextension
cat WarehouseExtension/app.json | jq '.idRanges[0]'
# Should show: {"from": 50200, "to": 50299}
```

---

### Test Case 4: Multiple Apps Without Conflicts

**Scenario**: Create multiple apps with different names (normal workflow usage)

**Prerequisites**:
- Test Case 1 completed (WarehouseExtension exists)

**Steps**:
1. Run workflow with different app name:
   - App Name: `SalesEnhancement`
   - ID Range From: `50200`
   - ID Range To: `50299`
2. Run workflow with third app:
   - App Name: `ReportingExtension`
   - ID Range From: `50300`
   - ID Range To: `50399`

**Expected Results**:
- ✅ Each workflow completes successfully
- ✅ Three separate branches created:
  - `feature/add-app-warehouseextension`
  - `feature/add-app-salesenhancement`
  - `feature/add-app-reportingextension`
- ✅ Three separate PRs created
- ✅ No conflicts between apps
- ✅ Root README.md lists all three apps

**Validation Commands**:
```bash
# List all app directories
ls -d */app.json

# Check all PRs
gh pr list --label al-app

# Verify no ID range conflicts
for app in */app.json; do
  echo "=== $app ==="
  jq '.name, .idRanges[0]' "$app"
done
```

---

### Test Case 5: ID Range Conflict Detection Still Works

**Scenario**: Ensure ID range validation wasn't broken by the fix

**Prerequisites**:
- Test Case 1 completed (WarehouseExtension with 50100-50199)

**Steps**:
1. Run workflow with overlapping ID range:
   - App Name: `ConflictingApp`
   - ID Range From: `50150` ← Overlaps with WarehouseExtension
   - ID Range To: `50250`

**Expected Results**:
- ❌ Workflow fails at validation step (BEFORE creating files)
- ✅ Error message shows:
  ```
  ❌ ID range conflict detected!
  
  💡 Suggestion: Use a different ID range. Common ranges:
     - 50100-50199 (first app)
     - 50200-50299 (second app)
     - 50300-50399 (third app)
  ```
- ✅ No branch created
- ✅ No PR created
- ✅ No files modified

**Validation Commands**:
```bash
# Verify branch doesn't exist
git ls-remote --heads origin feature/add-app-conflictingapp
# Should return empty

# Verify directory doesn't exist
ls -d ConflictingApp/
# Should show "No such file or directory"
```

---

### Test Case 6: Concurrent Workflow Runs

**Scenario**: Two users run workflow simultaneously with different apps

**Prerequisites**:
- Clean repository state

**Steps**:
1. User A starts workflow with `App1` (50100-50199)
2. User B starts workflow with `App2` (50200-50299) **while A is running**
3. Both workflows run concurrently

**Expected Results**:
- ✅ Both workflows complete successfully
- ✅ No race conditions
- ✅ Both branches created
- ✅ Both PRs created
- ✅ No ID range conflicts detected

---

### Test Case 7: Force-Push Protection (Race Condition Test)

**Scenario**: Remote branch updated between fetch and push

**Prerequisites**:
- This is difficult to test manually
- Requires simulating timing attack

**Steps**:
1. Run workflow with `TestApp`
2. While workflow is running (after commit, before push):
   - Manually push changes to `feature/add-app-testapp`
3. Workflow attempts force-push

**Expected Results**:
- ✅ `--force-with-lease` detects unexpected remote changes
- ❌ Workflow fails with clear error:
  ```
  ❌ ERROR: Failed to force-push branch to remote
  
  This can happen if:
  1. The remote branch was updated by another process during this workflow run
  2. There are permission issues with force-push
  ```
- ✅ User is given clear solutions

**Note**: This is a safety mechanism. In practice, this scenario is very rare.

---

## Performance Testing

### Test Case 8: Workflow Execution Time

**Objective**: Ensure fix doesn't significantly impact performance

**Steps**:
1. Measure execution time for Test Case 1 (new app)
2. Measure execution time for Test Case 2 (re-run)
3. Compare with historical runs (if available)

**Expected Results**:
- ✅ New app creation: < 60 seconds
- ✅ Re-run with force-push: < 60 seconds
- ✅ No significant performance degradation vs old logic

---

## Rollback Testing

### Test Case 9: Verify Fix is Backward Compatible

**Scenario**: Ensure existing repositories work with the fix

**Steps**:
1. Test in repository with existing AL apps
2. Run workflow to add new app
3. Verify no disruption to existing apps

**Expected Results**:
- ✅ Existing apps unaffected
- ✅ New app added successfully
- ✅ All existing PR workflows still work

---

## Edge Cases

### Test Case 10: Special Characters in App Name

**Scenario**: App name contains spaces and special characters

**Steps**:
1. Run workflow with:
   - App Name: `BE-terna Retail` (space and hyphen)
   - ID Range: 50100-50199

**Expected Results**:
- ✅ Workflow completes successfully
- ✅ Branch name sanitized: `feature/add-app-be-terna-retail`
- ✅ Directory created: `BE-terna Retail/`
- ✅ app.json name field: `"BE-terna Retail"`
- ✅ No issues with force-push

---

## Regression Testing

### Test Case 11: Verify All Workflow Steps Still Work

**Objective**: Ensure no steps were broken by the changes

**Steps**:
1. Run complete workflow
2. Verify all steps complete successfully:
   - ✅ Checkout repository
   - ✅ Validate inputs
   - ✅ Generate GUID
   - ✅ Set publisher
   - ✅ Parse BC version
   - ✅ Check ID range conflicts
   - ✅ Create app.json
   - ✅ Create launch.json
   - ✅ Create README
   - ✅ Create folder structure
   - ✅ Update root README
   - ✅ Ensure labels exist
   - ✅ Create Pull Request (with new logic)
   - ✅ Workflow Summary

**Expected Results**:
- ✅ All steps pass
- ✅ No steps skipped or failed
- ✅ Summary page shows all information

---

## Security Testing

### Test Case 12: Force-Push Permissions

**Scenario**: Verify workflow has correct permissions

**Steps**:
1. Check workflow permissions in YAML:
   ```yaml
   permissions:
     contents: write
     pull-requests: write
   ```
2. Verify force-push works with these permissions

**Expected Results**:
- ✅ Force-push succeeds
- ✅ No permission errors
- ✅ Minimal permissions (no admin/repo scope)

---

## Testing Recommendations

### Quick Test (5 minutes)
- Run Test Case 1 (new app creation)
- Run Test Case 2 (re-run with same app name) ← **Most Important**

### Thorough Test (20 minutes)
- Run Test Cases 1-5
- Verify all expected behaviors

### Full Regression Test (60 minutes)
- Run all test cases
- Test with multiple BC versions
- Test with different folder structures
- Test with different targets (Cloud/OnPrem)

---

## Expected Log Output Examples

### Successful New Branch Push
```
🔄 Pushing branch to remote...
📤 Pushing new branch to remote...
✅ Successfully pushed branch to remote
🔍 Checking if PR already exists for branch: feature/add-app-warehouseextension
📝 Creating new pull request...
✅ Pull request created successfully with labels
```

### Successful Force-Push (Re-run)
```
🔄 Pushing branch to remote...
⚠️  Remote branch 'feature/add-app-warehouseextension' already exists

ℹ️  This usually means you previously ran this workflow with the same app name.
   Since this is an automated workflow creating new resources, we'll
   overwrite the remote branch with the new content.

🔄 Using force-push to update remote branch...
✅ Successfully force-pushed branch to remote
   (Overwrote existing branch with new app configuration)
🔍 Checking if PR already exists for branch: feature/add-app-warehouseextension
ℹ️  PR #15 already exists for this branch
   Updating PR with latest changes (branch was force-pushed)...
✅ Updated existing PR #15
   URL: https://github.com/owner/repo/pull/15
```

---

## Success Criteria

The fix is considered successful if:

1. ✅ **Test Case 2 passes without merge conflicts** (primary objective)
2. ✅ All other test cases pass
3. ✅ No regression in existing functionality
4. ✅ Performance is acceptable (< 60 seconds)
5. ✅ Error messages are clear and actionable
6. ✅ Force-push safety mechanisms work (force-with-lease)
7. ✅ PR creation/update logic works correctly

---

## Troubleshooting

### If Test Case 2 Still Shows Merge Conflicts

**Check**:
1. Verify YAML syntax is correct: `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/add-al-app.yml'))"`
2. Verify workflow was updated on remote: `git pull origin main`
3. Check workflow logs for exact error message
4. Verify branch was force-pushed: Look for "force-pushed" in logs

**Possible Issues**:
- Workflow file not updated on main branch
- Permissions issue with force-push
- Race condition during push

### If Force-Push Fails

**Check**:
1. Workflow permissions include `contents: write`
2. Branch protection rules don't block force-push
3. Token has correct permissions

### If PR Creation Fails

**Check**:
1. `gh` CLI has correct token
2. Permissions include `pull-requests: write`
3. Labels exist in repository

---

## Related Documentation

- **Workflow File**: `.github/workflows/add-al-app.yml`
- **Previous Fix**: `docs/test-scenarios/TEST_SCENARIO_ADD_AL_APP_PUSH_FIX.md` (push rejection)
- **Session Log**: `SESSION_LOG.md` (see Jan 23, 2026 entries)
- **Issue**: GitHub Issue #[number] - [BUG] Add al App Action

---

## Test Execution Log

| Test Case | Date | Tester | Result | Notes |
|-----------|------|--------|--------|-------|
| TC1 | - | - | ⏳ Pending | - |
| TC2 | - | - | ⏳ Pending | **Critical - Main Fix** |
| TC3 | - | - | ⏳ Pending | - |
| TC4 | - | - | ⏳ Pending | - |
| TC5 | - | - | ⏳ Pending | - |
| TC6-12 | - | - | ⏳ Pending | Optional regression tests |

---

**Last Updated**: January 23, 2026  
**Test Scenario Version**: 1.0  
**Workflow Version**: Updated (merge conflict fix)
