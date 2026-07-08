# Test Scenario: Branch Name Sanitization in Add AL App Workflow

**Created**: January 23, 2026  
**Purpose**: Verify that the Add AL App workflow correctly sanitizes branch names to prevent git errors when app names contain spaces or special characters.

---

## Bug Context

**Original Issue**: Users could not create apps with names containing spaces because the workflow would fail with:
```
fatal: 'feature/add-app-BE-terna Retail' is not a valid branch name
```

**Root Cause**: The workflow constructed branch names directly from user input without sanitization:
```bash
BRANCH_NAME="feature/add-app-${{ inputs.app_name }}"
```

**Fix**: Added sanitization to convert spaces and special characters to hyphens:
```bash
APP_NAME_SANITIZED=$(echo "${{ inputs.app_name }}" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9-]/-/g' | sed 's/--*/-/g' | sed 's/^-//' | sed 's/-$//')
BRANCH_NAME="feature/add-app-${APP_NAME_SANITIZED}"
```

---

## Test Cases

### Test Case 1: App Name with Space (Original Bug)
**Input**: `app_name = "BE-terna Retail"`  
**Expected Branch**: `feature/add-app-be-terna-retail`  
**Expected Result**: ✅ Workflow succeeds, branch created successfully

### Test Case 2: Simple App Name
**Input**: `app_name = "retail"`  
**Expected Branch**: `feature/add-app-retail`  
**Expected Result**: ✅ Workflow succeeds, branch created successfully

### Test Case 3: CamelCase App Name
**Input**: `app_name = "WarehouseExtension"`  
**Expected Branch**: `feature/add-app-warehouseextension`  
**Expected Result**: ✅ Workflow succeeds, branch normalized to lowercase

### Test Case 4: Multiple Spaces
**Input**: `app_name = "Sales   Reports"`  
**Expected Branch**: `feature/add-app-sales-reports`  
**Expected Result**: ✅ Workflow succeeds, multiple spaces collapsed to single hyphen

### Test Case 5: Special Characters
**Input**: `app_name = "My@App#2024"`  
**Expected Branch**: `feature/add-app-my-app-2024`  
**Expected Result**: ✅ Workflow succeeds, special chars converted to hyphens

### Test Case 6: Leading/Trailing Hyphens
**Input**: `app_name = "-TestApp-"`  
**Expected Branch**: `feature/add-app-testapp`  
**Expected Result**: ✅ Workflow succeeds, leading/trailing hyphens removed

---

## Manual Testing Steps

### Option 1: Unit Test the Sanitization Logic (Quickest)

1. **Run the sanitization test script**:
   ```bash
   cd /tmp
   cat > test_sanitization.sh << 'EOF'
   #!/bin/bash
   
   test_sanitization() {
     local input="$1"
     local expected="$2"
     local result=$(echo "$input" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9-]/-/g' | sed 's/--*/-/g' | sed 's/^-//' | sed 's/-$//')
     
     if [ "$result" = "$expected" ]; then
       echo "✅ PASS: '$input' → '$result'"
     else
       echo "❌ FAIL: '$input' → '$result' (expected: '$expected')"
     fi
   }
   
   echo "Testing branch name sanitization:"
   echo ""
   
   # Test cases from issue
   test_sanitization "BE-terna Retail" "be-terna-retail"
   test_sanitization "retail" "retail"
   test_sanitization "Retail" "retail"
   
   # Additional test cases
   test_sanitization "WarehouseExtension" "warehouseextension"
   test_sanitization "Sales   Reports" "sales-reports"
   test_sanitization "My@App#2024" "my-app-2024"
   test_sanitization "-TestApp-" "testapp"
   test_sanitization "Custom_Pricing" "custom-pricing"
   
   echo ""
   echo "All tests completed!"
   EOF
   
   chmod +x test_sanitization.sh
   ./test_sanitization.sh
   ```

2. **Expected Output**:
   ```
   Testing branch name sanitization:
   
   ✅ PASS: 'BE-terna Retail' → 'be-terna-retail'
   ✅ PASS: 'retail' → 'retail'
   ✅ PASS: 'Retail' → 'retail'
   ✅ PASS: 'WarehouseExtension' → 'warehouseextension'
   ✅ PASS: 'Sales   Reports' → 'sales-reports'
   ✅ PASS: 'My@App#2024' → 'my-app-2024'
   ✅ PASS: '-TestApp-' → 'testapp'
   ✅ PASS: 'Custom_Pricing' → 'custom-pricing'
   
   All tests completed!
   ```

### Option 2: Full Workflow Test (Most Thorough)

**⚠️ Note**: This requires running the actual GitHub Actions workflow.

1. **Go to your repository on GitHub**
2. **Navigate to Actions tab**
3. **Select "➕ Add New AL App" workflow**
4. **Click "Run workflow"**
5. **Fill in the form with test data**:
   - App Name: `Test Retail App` (contains spaces)
   - App Description: `Test app for branch name sanitization`
   - Publisher: (leave empty)
   - ID Range From: `50100..50199`
   - ID Range To: (leave empty)
   - BC Version: `27.0 (BC 2025 Wave 1)`
   - App Minor Version: `0`
   - Target: `Cloud`
   - Folder Structure: `Flat (all in src/)`
6. **Click "Run workflow"**

7. **Verify the results**:
   - ✅ Workflow completes successfully (no "fatal: not a valid branch name" error)
   - ✅ Branch created: `feature/add-app-test-retail-app`
   - ✅ Pull request created with title: "Add new AL app: Test Retail App"
   - ✅ Commit message uses original name: "Add new AL app: Test Retail App"
   - ✅ App folder created with original name: `Test Retail App/` or sanitized name

8. **Clean up**:
   - Close the PR without merging (this was just a test)
   - Delete the test branch

---

## Expected Behavior After Fix

### Before Fix
- ❌ App names with spaces cause workflow failure
- ❌ Error: `fatal: 'feature/add-app-App Name' is not a valid branch name`
- ❌ User must manually edit app name to remove spaces

### After Fix
- ✅ App names with spaces work correctly
- ✅ Branch names are automatically sanitized
- ✅ Original app name preserved in commits and PR titles
- ✅ Branch name follows git conventions (lowercase, hyphens)

---

## Verification Checklist

After running tests, verify:

- [ ] Sanitization logic handles spaces correctly
- [ ] Sanitization logic handles special characters
- [ ] Sanitization logic handles uppercase letters
- [ ] Multiple consecutive spaces/chars collapse to single hyphen
- [ ] Leading/trailing hyphens are removed
- [ ] Original app name still appears in commit messages
- [ ] Original app name still appears in PR title
- [ ] Branch name is valid according to git

---

## Notes

- The fix is minimal and non-breaking - existing valid app names continue to work
- Branch names are normalized to lowercase for consistency
- User-facing display (commits, PRs) still shows the original app name
- This prevents both accidental typos and intentional use of spaces

---

**Test Status**: ✅ Unit tests pass  
**Integration Test**: Pending (requires GitHub Actions run)  
**Last Updated**: January 23, 2026
