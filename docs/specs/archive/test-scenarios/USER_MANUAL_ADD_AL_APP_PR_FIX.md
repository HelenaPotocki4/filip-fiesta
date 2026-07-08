# User Manual: Add AL App Workflow (PR Creation Fix)

**Created**: 2026-01-23  
**Version**: 1.0  
**For**: End Users (No Technical Knowledge Required)

---

## 📖 What This Feature Does

This feature allows you to automatically create a new Business Central AL (Application Language) app in your repository using GitHub Actions. It sets up all the necessary files and structure for you automatically.

**In Simple Terms**: It's like clicking a button that creates a complete starter project for your Business Central extension, with all the boring setup work done for you.

**Example Use Case**: You're a Business Central developer who wants to start a new extension project. Instead of manually creating folders, configuration files, and making sure everything is set up correctly, you just fill in a form, click a button, and the system creates everything for you.

---

## ✅ Before You Start

### What You'll Need:
- [ ] Access to a GitHub repository (the project where you want to add the AL app)
- [ ] Permission to run GitHub Actions workflows in that repository
- [ ] Basic information about your app (name, description, ID range)
- [ ] 5-10 minutes of time

### Prerequisites:
- You must have write access to the repository (or be an administrator)
- Your repository must have the "Add New AL App" workflow enabled
- You should understand what ID ranges are in Business Central (typically 50100-99999 for custom extensions)

**Don't worry if you don't have everything yet!** This manual will guide you through what you need.

---

## 🚀 Step-by-Step Instructions

### Step 1: Navigate to GitHub Actions

**What you're doing**: Opening the automation tool where you'll create your new AL app.

**How to do it**:
1. Open your web browser and go to your GitHub repository
2. Click on the "Actions" tab at the top of the page (between "Pull requests" and "Projects")
3. Look for the workflow named "➕ Add New AL App" in the left sidebar
4. Click on "➕ Add New AL App"

**What you should see**:
- A page showing the workflow with a blue "Run workflow" button on the right side
- The workflow description explaining what it does
- Previous runs of this workflow (if any)

**📸 Visual Guide**:
```
GitHub Repository
┌────────────────────────────────────────────────────────┐
│ Code  Issues  Pull requests  ►Actions◄  Projects      │
├────────────────────────────────────────────────────────┤
│ All workflows                                          │
│ ├─ ➕ Add New AL App         [Run workflow ▼]  ◄─ Click│
│ ├─ Build                                               │
│ └─ Test                                                │
└────────────────────────────────────────────────────────┘
```

**💡 Tip**: If you can't see the "Actions" tab, you might not have permission to run workflows. Contact your repository administrator.

**❓ If something goes wrong**:
- Problem: "Actions" tab is missing or disabled
  - Solution: The repository administrator needs to enable GitHub Actions in the repository settings

---

### Step 2: Start the Workflow

**What you're doing**: Opening the form where you'll enter details about your new AL app.

**How to do it**:
1. Click the blue "Run workflow" button on the right side
2. A dropdown form will appear
3. Make sure the "Branch" dropdown shows "main" (or your default branch)

**What you should see**:
- A form with several fields to fill in
- Fields like "App Name", "App Description", "ID Range From", etc.
- A green "Run workflow" button at the bottom of the form

**📸 Visual Guide**:
```
Run workflow
┌────────────────────────────────────────────────┐
│ Use workflow from: Branch: main ▼              │
├────────────────────────────────────────────────┤
│ App Name *                                     │
│ [_____________________________________]         │
│                                                │
│ App Description                                │
│ [_____________________________________]         │
│                                                │
│ ... more fields ...                            │
│                                                │
│           [Run workflow]  ◄──── We'll click this later
└────────────────────────────────────────────────┘
```

**💡 Tip**: Don't close this form yet! We'll fill it out in the next step.

**❓ If something goes wrong**:
- Problem: The "Run workflow" button is grayed out
  - Solution: Make sure you have write access to the repository

---

### Step 3: Fill in the App Details

**What you're doing**: Providing information about the new AL app you want to create.

**How to do it**:
1. **App Name**: Type a name for your app (e.g., "WarehouseExtension", "SalesEnhancement")
   - Use letters and numbers only (no spaces or special characters work best)
   - Use PascalCase (capitalize the first letter of each word)
   
2. **App Description**: Type a brief description (e.g., "Extension for warehouse management")
   - This is optional but recommended
   
3. **Publisher**: Leave this empty to use your existing publisher name
   - Only fill this if you want to override the default
   
4. **ID Range From**: Type the starting ID number (e.g., "50100")
   - Must be between 50100 and 99999
   - This should not overlap with other apps
   
5. **ID Range To**: Type the ending ID number (e.g., "50199")
   - Must be greater than "ID Range From"
   - Recommended: at least 100 IDs per app
   
6. **Business Central version**: Select from the dropdown (e.g., "27.0 (BC 2025 Wave 1)")
   
7. **Target**: Select "Cloud", "OnPrem", or "Extension" from the dropdown
   - If unsure, choose "Cloud"
   
8. **Folder Structure**: Select how you want to organize your code
   - "By Module" for business functionality folders (Posting, Documents, etc.)
   - "By Object Type" for AL object type folders (Tables, Pages, etc.)

**What you should see**:
- All fields filled in with your information
- No red error messages
- The green "Run workflow" button at the bottom is clickable

**📸 Visual Guide**:
```
Example filled form:
┌────────────────────────────────────────────────┐
│ App Name *                                     │
│ [WarehouseExtension]                           │
│                                                │
│ App Description                                │
│ [Extension for warehouse management]           │
│                                                │
│ ID Range From *                                │
│ [50100]                                        │
│                                                │
│ ID Range To *                                  │
│ [50199]                                        │
│                                                │
│ Business Central version *                     │
│ [27.0 (BC 2025 Wave 1) ▼]                     │
│                                                │
│ Target *                                       │
│ [Cloud ▼]                                      │
│                                                │
│           [Run workflow]                       │
└────────────────────────────────────────────────┘
```

**💡 Tip**: Write down your ID range somewhere safe! You'll need to remember it when creating AL objects later.

**❓ If something goes wrong**:
- Problem: Not sure what ID range to use
  - Solution: Check if other apps exist in your repository and what ranges they use. Then pick the next available range (e.g., if 50100-50199 is used, use 50200-50299)

---

### Step 4: Run the Workflow

**What you're doing**: Starting the automated process that creates your AL app.

**How to do it**:
1. Double-check all your information is correct
2. Click the green "Run workflow" button at the bottom of the form
3. The form will close automatically

**What you should see**:
- The form disappears
- A yellow progress bar appears at the top: "Workflow run queued"
- After a few seconds, a new workflow run appears in the list with a yellow dot (meaning it's running)

**📸 Visual Guide**:
```
After clicking Run workflow:
┌────────────────────────────────────────────────────────┐
│ ⚠ Workflow run queued                                  │
├────────────────────────────────────────────────────────┤
│ All workflows                                          │
│                                                        │
│ ⟳ Add AL App: WarehouseExtension (BC 27.0)    ◄─ New!│
│    #42 · Running · 10 seconds ago                     │
│                                                        │
│ ✓ Previous workflow run                               │
│    #41 · Completed · 2 days ago                       │
└────────────────────────────────────────────────────────┘
```

**💡 Tip**: The workflow typically takes 30-60 seconds to complete. Be patient!

**❓ If something goes wrong**:
- Problem: Nothing happens after clicking "Run workflow"
  - Solution: Refresh the page and look for a new workflow run in the list

---

### Step 5: Wait for Workflow to Complete

**What you're doing**: Letting the system do its work creating your app and pull request.

**How to do it**:
1. Click on the workflow run you just started (the one at the top with a yellow dot)
2. Watch as each step completes
3. Wait until all steps show green checkmarks

**What you should see**:
- A yellow spinning circle next to steps that are running
- Green checkmarks next to steps that completed successfully
- The workflow should complete in 30-90 seconds
- A final green checkmark appears with "Success" message

**📸 Visual Guide**:
```
Workflow running:
┌────────────────────────────────────────────────────────┐
│ Add AL App: WarehouseExtension (BC 27.0)              │
│ #42 · Running · 15 seconds ago                        │
├────────────────────────────────────────────────────────┤
│ ✓ Set up job                    2s                     │
│ ✓ Checkout repository          3s                     │
│ ✓ Validate inputs               1s                     │
│ ⟳ Create app structure         Running...    ◄─ Current│
│ ⊙ Create pull request          Pending                │
│ ⊙ Workflow summary              Pending                │
└────────────────────────────────────────────────────────┘

After completion:
┌────────────────────────────────────────────────────────┐
│ ✓ Add AL App: WarehouseExtension (BC 27.0)            │
│ #42 · Success · 1 minute ago                          │
├────────────────────────────────────────────────────────┤
│ ✓ All steps completed successfully                     │
└────────────────────────────────────────────────────────┘
```

**💡 Tip**: You can click on any step to see detailed logs if you're curious what's happening.

**❓ If something goes wrong**:
- Problem: A step shows a red X (failed)
  - Solution: Click on the failed step to see the error message. Common issues:
    - ID range conflicts with existing app
    - Invalid ID range (end less than start)
    - App name already exists

---

### Step 6: Review the Pull Request

**What you're doing**: Checking that your new app was created correctly.

**How to do it**:
1. After the workflow succeeds, click on "Pull requests" tab at the top
2. You should see a new pull request titled "➕ Add AL App: [YourAppName]"
3. Click on that pull request to open it
4. Review the files that were created

**What you should see**:
- A pull request with a detailed description
- A table showing your app's configuration (Name, Version, ID Range, etc.)
- Files changed: typically 4-5 files created
  - `[YourAppName]/app.json`
  - `[YourAppName]/.vscode/launch.json`
  - `[YourAppName]/README.md`
  - `[YourAppName]/src/.examples/README.md`
  - `README.md` (updated with app table)

**📸 Visual Guide**:
```
Pull Request:
┌────────────────────────────────────────────────────────┐
│ ➕ Add AL App: WarehouseExtension (BC 27.0)            │
│ #123 · Open · github-actions[bot] wants to merge      │
├────────────────────────────────────────────────────────┤
│ # New AL App: WarehouseExtension                      │
│                                                        │
│ ## Configuration                                       │
│ | Setting     | Value                    |            │
│ |-------------|--------------------------|            │
│ | App Name    | WarehouseExtension       |            │
│ | BC Version  | 27.0                     |            │
│ | ID Range    | 50100 - 50199            |            │
│                                                        │
│ Files changed: 5                                       │
│ ✓ WarehouseExtension/app.json                         │
│ ✓ WarehouseExtension/.vscode/launch.json              │
│ ✓ WarehouseExtension/README.md                        │
│ ✓ WarehouseExtension/src/.examples/README.md          │
│ ✓ README.md                                            │
│                                                        │
│ [Merge pull request ▼]                                │
└────────────────────────────────────────────────────────┘
```

**💡 Tip**: Click on the "Files changed" tab to see exactly what was created.

**❓ If something goes wrong**:
- Problem: Pull request wasn't created
  - Solution: Go back to the workflow run and check for errors. The "Create pull request" step likely failed. Common cause (now fixed): missing `--head` flag in PR creation command.

---

### Step 7: Merge the Pull Request

**What you're doing**: Accepting the changes and adding the new app to your repository.

**How to do it**:
1. On the pull request page, scroll to the bottom
2. Click the green "Merge pull request" button
3. Optionally, add a comment explaining why you're adding this app
4. Click "Confirm merge"
5. Optionally, click "Delete branch" to clean up

**What you should see**:
- "Pull request successfully merged and closed"
- Purple "Merged" badge on the PR
- The branch can be safely deleted (button appears)

**📸 Visual Guide**:
```
Before merge:
┌────────────────────────────────────────────────────────┐
│ This branch has no conflicts with the base branch      │
│ Merging can be performed automatically.                │
│                                                        │
│ [Merge pull request ▼]  ◄──── Click here              │
└────────────────────────────────────────────────────────┘

After merge:
┌────────────────────────────────────────────────────────┐
│ ✓ Pull request successfully merged and closed          │
│                                                        │
│ WarehouseExtension is ready to use!                   │
│                                                        │
│ [Delete branch]  ◄──── Optional: clean up             │
└────────────────────────────────────────────────────────┘
```

**💡 Tip**: You can always undo a merge if you made a mistake (use "Revert" button).

**❓ If something goes wrong**:
- Problem: "Merge pull request" button is grayed out
  - Solution: Check if there are merge conflicts or if branch protection rules require reviews

---

## 🎯 Complete Example Walkthrough

Let's walk through a complete example from start to finish:

**Scenario**: John is a Business Central developer who wants to create a new extension for managing warehouse operations.

### The Complete Process:

**Starting Point**: John is on his GitHub repository's main page.

**Step 1 - Opening the Workflow**:
- John clicks the "Actions" tab
- He finds "➕ Add New AL App" in the sidebar and clicks it
- He clicks the blue "Run workflow" button

**Step 2 - Filling the Form**:
- App Name: `WarehouseExtension`
- App Description: `Extension for warehouse management`
- Publisher: (left empty - uses existing)
- ID Range From: `50100` (he checked, no other apps exist yet)
- ID Range To: `50199` (100 IDs for flexibility)
- BC Version: `27.0 (BC 2025 Wave 1)`
- Target: `Cloud`
- Folder Structure: `By Module`

**Step 3 - Running the Workflow**:
- John clicks "Run workflow" at the bottom
- He waits 45 seconds watching the progress
- All steps complete successfully with green checkmarks

**Step 4 - Reviewing the PR**:
- John clicks "Pull requests" tab
- He sees PR #123: "➕ Add AL App: WarehouseExtension (BC 27.0)"
- He reviews the files: app.json, launch.json, README.md, etc.
- Everything looks correct

**Step 5 - Merging**:
- John scrolls to the bottom of the PR
- He clicks "Merge pull request"
- He clicks "Confirm merge"
- Success! The app is now in his repository

**Step 6 - Next Steps**:
- John clones the repository to his computer
- He opens the `WarehouseExtension` folder in VS Code
- He presses F5 to publish to his Business Central development environment
- He starts creating AL tables, pages, and codeunits using IDs 50100-50199

**Final Result**: John has successfully added a new AL app with proper structure, configuration, and is ready to start coding!

---

## 🔍 Frequently Asked Questions

### Q: What if I'm not sure what ID range to use?
**A**: Look at other apps in your repository to see what ranges are already used. If this is your first app, use 50100-50199. For your second app, use 50200-50299, and so on. Each app needs its own non-overlapping range.

**Example**: 
- First app: 50100-50199
- Second app: 50200-50299
- Third app: 50300-50399

### Q: How many IDs should I allocate to an app?
**A**: We recommend at least 100 IDs per app (e.g., 50100-50199). This gives you flexibility as your app grows. A small app might only need 20-30 IDs, but a large app could need 200+.

### Q: What if I make a mistake?
**A**: Don't worry! You have several options:
1. **Before merging**: Close the pull request and run the workflow again with correct values
2. **After merging**: You can manually edit the files or delete the app folder and start over
3. **If app name is wrong**: Rename the folder and update references in app.json

### Q: Can I add multiple apps to the same repository?
**A**: Yes! That's the whole point of this workflow. Just run it multiple times with different app names and non-overlapping ID ranges.

### Q: What does "PR creation fixed" mean in this manual's title?
**A**: There was a bug where the pull request creation would fail with error "you must first push the current branch to a remote, or use the --head flag". This has been fixed by adding the `--head` flag to the PR creation command. You should no longer see this error.

### Q: What if the workflow fails with "ID range conflicts with existing app"?
**A**: This means you tried to use an ID range that's already taken by another app. Check what ranges are in use and pick a different range that doesn't overlap.

---

## ⚠️ Common Problems & Solutions

### Problem 1: Pull Request Creation Failed (NOW FIXED)

**What it looked like** (before the fix):
- Workflow ran successfully through all steps
- Final step "Create pull request" failed
- Error message: "aborted: you must first push the current branch to a remote, or use the --head flag"
- Exit code: 1

**Why this happened**:
The `gh pr create` command wasn't told which branch to use as the head of the pull request. After pushing a new branch, GitHub's CLI needed the `--head` flag to specify the branch name.

**How it was fixed**:
The workflow now includes `--head "$BRANCH_NAME"` in the PR creation command, so it knows exactly which branch to create the PR from.

**✅ You'll know it's fixed when**: 
- The "Create Pull Request" step completes successfully with a green checkmark
- A new pull request appears in your repository's "Pull requests" tab
- No error messages about "--head flag"

---

### Problem 2: ID Range Validation Error

**What it looks like**:
- Workflow fails at "Validate inputs" step
- Error: "ID range end must be greater than start"
- Red X appears on the validation step

**Why this happens**:
You entered an ID Range To value that's less than or equal to the ID Range From value. For example, From: 50200, To: 50150.

**How to fix it**:
1. Go back to Actions tab
2. Click "Run workflow" again
3. Make sure "ID Range To" is greater than "ID Range From"
4. Example: From: 50100, To: 50199 ✅

**✅ You'll know it's fixed when**: 
- The "Validate inputs" step shows a green checkmark
- You see message "✅ Inputs validated"
- ID Range is shown correctly in logs

---

### Problem 3: App Name Already Exists

**What it looks like**:
- Workflow fails during app creation
- Error mentions a folder or file already exists
- Cannot create duplicate app

**Why this happens**:
You're trying to create an app with a name that already exists in your repository.

**How to fix it**:
1. Choose a different app name
2. Or delete the existing app folder if it was a mistake
3. Run the workflow again with the new name

**✅ You'll know it's fixed when**: 
- The workflow completes all steps successfully
- New PR is created with your app

---

## 💡 Tips & Best Practices

### Do's ✅
- ✅ **Do use descriptive app names**: Like "WarehouseExtension" or "SalesEnhancement"
  - Why: Makes it clear what the app does and keeps your repository organized
  
- ✅ **Do allocate at least 100 IDs per app**: Even if you think you'll only need 20
  - Why: Apps grow over time, and it's hard to expand ID ranges later
  
- ✅ **Do review the pull request before merging**: Check that all settings are correct
  - Why: It's easier to fix mistakes before merging than after
  
- ✅ **Do keep a list of your ID ranges**: Write them down or document them
  - Why: Prevents conflicts when adding more apps later

### Don'ts ❌
- ❌ **Don't use spaces in app names**: Use `SalesApp` not `Sales App`
  - Why: Spaces can cause issues with folder names and AL Language conventions
  
- ❌ **Don't reuse ID ranges**: Each app needs its own unique range
  - Why: ID conflicts will cause compilation errors and deployment failures
  
- ❌ **Don't start with IDs below 50100**: The range 1-50099 is reserved by Microsoft
  - Why: Microsoft uses these for base application objects
  
- ❌ **Don't merge without checking**: Always review what files were created
  - Why: Catching configuration errors early saves debugging time later

---

## 📚 Related Features

If you found this feature useful, you might also want to learn about:
- **AL Object Creation**: How to create tables, pages, and codeunits in your new app
- **VS Code AL Extension**: How to set up your development environment for Business Central
- **App Compilation and Publishing**: How to build and deploy your AL app to Business Central

---

## 🆘 Still Need Help?

If you're stuck or something doesn't work as described:

1. **Check the Workflow Logs**:
   - Go to Actions tab
   - Click on your failed workflow run
   - Click on the step that failed (red X)
   - Read the error message at the bottom

2. **Check GitHub Discussions or Issues**:
   - Go to repository's "Issues" tab
   - Search for similar problems
   - Create a new issue if your problem is new
   - Include: workflow run number, error message, what you entered

3. **Contact Repository Administrator**:
   - They can check permissions and settings
   - They can help resolve ID range conflicts
   - They can review your workflow logs

4. **Common Log Patterns to Look For**:
   - `❌ Error:` - Validation or processing errors
   - `exit code 1` - Command failed
   - `ID range conflicts` - Range already in use
   - `jq: parse error` - (Should not happen after fix, but indicates JSON issues)

---

## ✏️ Feedback

**Your feedback helps us improve!**

Did you find this manual helpful?
- Was anything confusing?
- Did you encounter problems not mentioned here?
- What could make this easier to understand?

Please share your feedback by creating an issue in the repository with label "documentation" or "user-manual-feedback".

---

## 📝 Testing Notes (For Development Team)

**Status**: ⏸️ Awaiting User Testing

### Testing Checklist:
- [ ] Non-technical user can complete all steps
- [ ] All screenshots/diagrams included (using ASCII art)
- [ ] Common problems addressed (especially the --head flag bug)
- [ ] Example walkthrough tested
- [ ] FAQ covers main questions

### User Tester Feedback:
- **Tested By**: _Awaiting user testing_
- **Date**: _TBD_
- **Result**: ⏸️ Pending
- **Comments**: _After user tests the workflow using this manual, feedback will be recorded here_
- **Suggestions**: _User suggestions for improvement_

### Test Validation Steps:
1. User follows manual to create a new AL app
2. User reports if PR is created successfully (the fix worked!)
3. User reports any confusion or missing information
4. Update manual based on feedback
5. Repeat until manual is crystal clear

---

## 📄 Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-23 | Initial manual created for --head flag bug fix |

---

**Remember**: This manual is written for YOU! If anything is unclear, it's our fault, not yours. Let us know and we'll make it better! 🎯
