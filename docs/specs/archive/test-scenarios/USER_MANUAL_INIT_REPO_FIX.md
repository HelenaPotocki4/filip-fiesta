# User Manual: Testing Initialize Repository Workflow Fix

**Target Audience**: Non-technical users who want to use the repository initialization workflow  
**Purpose**: Step-by-step guide to configure repository settings and test the initialization workflow  
**Last Updated**: January 25, 2026

---

## Overview

This manual will guide you through:
1. **Configuring your repository** to allow GitHub Actions to create pull requests
2. **Running the initialization workflow** to set up your project
3. **Troubleshooting** if you encounter any issues

**What This Fixes**: The initialization workflow was failing with cryptic errors about "Resource not accessible by integration". This fix adds better error messages and ensures the workflow has the right permissions.

---

## Prerequisites

Before you start, make sure you have:
- ✅ A GitHub account with **admin or write access** to your repository
- ✅ A repository created from the New-Project-Template
- ✅ Access to the repository **Settings** page

**Time Required**: 5-10 minutes for setup, 2-3 minutes for each test run

---

## Part 1: Configure Repository Settings (One-Time Setup)

This step is **required once per repository**. Without this configuration, GitHub Actions cannot create pull requests.

### Step 1.1: Open Repository Settings

1. Go to your repository on GitHub
2. Click the **"Settings"** tab at the top of the page
   ```
   Code    Issues    Pull requests    Actions    [Settings]
                                                    ↑ Click here
   ```

**Troubleshooting**:
- ❌ **Don't see Settings tab?** → You need admin or write access to the repository
- ❌ **Settings is grayed out?** → Ask the repository owner to give you admin access

### Step 1.2: Navigate to Actions Settings

1. In the left sidebar, scroll down to the **"Code and automation"** section
2. Click **"Actions"** to expand it
3. Click **"General"**

**Visual Guide**:
```
Settings Sidebar:
┌──────────────────────────┐
│ General                  │
│ Access                   │
│ ...                      │
│ Code and automation      │  ← Scroll to this section
│   ▾ Actions              │  ← Click to expand
│     → General            │  ← Click here
│     → Runners            │
│     → Runner groups      │
│   → Secrets              │
└──────────────────────────┘
```

### Step 1.3: Configure Workflow Permissions

1. On the Actions → General page, **scroll down** to the **"Workflow permissions"** section
2. You'll see two radio button options:
   - ❌ "Read repository contents and packages permissions" (restrictive)
   - ✅ "Read and write permissions" (what we need)
3. Select **"Read and write permissions"**
4. **Check the box** for **"Allow GitHub Actions to create and approve pull requests"**
5. Click the **"Save"** button at the bottom

**Visual Guide**:
```
Workflow permissions
───────────────────────────────────────────────────────
( ) Read repository contents and packages permissions
    Read access to contents and packages, write access
    to Actions scopes
    
(•) Read and write permissions                    ← Select this
    Read and write permissions to all scopes
    
☑ Allow GitHub Actions to create and approve      ← Check this box
  pull requests
  
[Save]                                             ← Click Save
```

**Why This Matters**:
- Without these permissions, workflows can read files but can't create PRs
- The "create and approve pull requests" checkbox is essential for our workflow

**Troubleshooting**:
- ❌ **Don't see "Workflow permissions" section?** → Scroll all the way to the bottom of the page
- ❌ **Can't click Save?** → Make sure both options are selected as shown above
- ❌ **Page refreshed but changes not saved?** → Try again, sometimes GitHub UI needs a second click

### Step 1.4: Verify Configuration

After clicking Save:
1. The page should show a green checkmark or success message
2. Your settings should persist if you refresh the page
3. If you see the same settings when you come back, you're all set!

**Confirmation**: You've successfully configured your repository! This is a **one-time setup** and won't need to be repeated.

---

## Part 2: Run the Initialize Repository Workflow

Now that your repository is configured, let's test the initialization workflow.

### Step 2.1: Navigate to Actions Tab

1. Go to your repository on GitHub
2. Click the **"Actions"** tab at the top
   ```
   Code    Issues    Pull requests    [Actions]    Settings
                                        ↑ Click here
   ```

### Step 2.2: Find the Workflow

1. On the left sidebar, you'll see a list of workflows
2. Look for **"🚀 Initialize Repository"**
3. Click on it

**Visual Guide**:
```
All workflows
┌────────────────────────────────┐
│ 🚀 Initialize Repository       │ ← Click this
│ ➕ Add New AL App               │
│ 📋 Auto-Implementation          │
│ 🔄 Build Distributions          │
│ ... (other workflows)           │
└────────────────────────────────┘
```

**Troubleshooting**:
- ❌ **Don't see any workflows?** → Make sure you're in the Actions tab, not Issues or Pull requests
- ❌ **List is empty?** → The workflows might not have loaded yet, refresh the page

### Step 2.3: Run the Workflow

1. You'll see a message: "This workflow has a workflow_dispatch event trigger."
2. Click the **"Run workflow"** button (blue button on the right)
3. A form will appear with several input fields

**Visual Guide**:
```
This workflow has a workflow_dispatch event trigger.

[Run workflow ▼]  ← Click this button
```

### Step 2.4: Fill in the Form

**Required Fields** (must be filled):

1. **Use workflow from**: Keep "Branch: main" selected
2. **Project Name**: Enter your project name
   - Example: `"TaskMaster"`, `"InventoryPro"`, `"MyAwesomeApp"`
   - **No spaces allowed** (use PascalCase or underscores)
3. **Author**: Your name or company name
   - Example: `"John Smith"`, `"Acme Corp"`
4. **Primary programming language**: Select from dropdown
   - Options: Python, C#, Java, TypeScript, BC AL, Go, Rust, Other

**Optional Fields** (can leave as defaults):

5. **Project description**: Brief description of what your app does
6. **Technology stack**: Comma-separated list (e.g., "Flask, SQLAlchemy, PyQt6")
7. **Author email**: Your email (default: your.email@example.com)
8. **Database**: Database system (e.g., "SQLite", "PostgreSQL")
9. **Architecture pattern**: Choose from dropdown (default: "Layered Architecture")
10. **Initial version number**: Version string (default: "0.1.0")
11. Other fields as needed

**Example Form Completion**:
```
Use workflow from: Branch: main

Project Name:        TaskMaster
Project description: A professional task management application
Primary language:    Python
Author:              John Smith
Author email:        john@example.com
Database:            SQLite
Architecture:        Layered Architecture
Version:             0.1.0
```

### Step 2.5: Start the Workflow

1. Review your inputs
2. Click the green **"Run workflow"** button at the bottom of the form
3. The form will close and you'll return to the workflow runs list

**Visual Guide**:
```
[Cancel]  [Run workflow]
          ↑ Click this green button
```

### Step 2.6: Monitor Workflow Progress

1. You should see a new workflow run appear at the top of the list
2. Status will show as:
   - 🟡 **Yellow dot** = In progress (running)
   - ✅ **Green checkmark** = Completed successfully
   - ❌ **Red X** = Failed (see troubleshooting)

3. Click on the workflow run to see detailed logs

**What to Expect**:
- Workflow should take **1-3 minutes** to complete
- You'll see multiple steps executing
- Watch for the "Create Pull Request" step

**Visual Guide**:
```
All workflows
─────────────────────────────────────────────────────
🚀 Initialize Repository

🟡 Initialize Repository #123           ← Running
   main #123: @yourusername manually triggered
   
✅ Initialize Repository #122           ← Previous run (success)
   main #122: @yourusername manually triggered
```

---

## Part 3: Verify Success

### Step 3.1: Check for Success Message

If everything worked correctly, you should see:

**In the workflow log**:
```
✅ Pull request created successfully with labels
```

OR (if labels don't exist in your repo):
```
⚠️  Failed to create PR with labels, retrying without labels...
✅ Pull request created successfully (without labels)
```

**Both messages indicate success!** The label warning is harmless.

### Step 3.2: Find the Pull Request

1. Click the **"Pull requests"** tab at the top
2. You should see a new PR titled **"🚀 Initialize Repository: [YourProjectName]"**
3. Click on it to review the changes

**Visual Guide**:
```
Pull requests
─────────────────────────────────────────────────────
🚀 Initialize Repository: TaskMaster
   #1 opened by github-actions[bot]
   
   ✅ All template placeholders replaced
   ✅ Configuration applied for your project
```

### Step 3.3: Review the Changes

In the Pull Request, you should see:

1. **PR Description**: Summary of what was changed
2. **Files changed**: List of modified files (should be 30-50 files)
3. **Changes**: Template placeholders replaced with your project values

**Key files to check**:
- ✅ `README.md` - Should have your project name
- ✅ `.github/copilot-instructions.md` - Customized for your stack
- ✅ Documentation files - Updated with your info

### Step 3.4: Merge the Pull Request

If everything looks good:

1. Scroll to the bottom of the PR
2. Click **"Merge pull request"**
3. Click **"Confirm merge"**
4. Your repository is now initialized! 🎉

**After merging**:
- Your project is ready to use
- All template placeholders are replaced
- You can start coding!

---

## Part 4: Troubleshooting

### Error 1: "Resource not accessible by integration"

**Symptoms**:
```
❌ ERROR: Failed to create pull request

This usually means GitHub Actions doesn't have permission to create PRs.
```

**Solution**:
1. **Go back to Part 1** and verify repository settings
2. Make sure you selected **"Read and write permissions"**
3. Make sure you checked **"Allow GitHub Actions to create and approve pull requests"**
4. Click **"Save"**
5. **Re-run the workflow** (Part 2)

**Why This Happens**:
- Repository settings restrict what GitHub Actions can do
- The workflow needs explicit permission to create PRs

### Error 2: "could not add label: 'initialization' not found"

**Symptoms**:
```
could not add label: 'initialization' not found
⚠️  Failed to create PR with labels, retrying without labels...
✅ Pull request created successfully (without labels)
```

**Is This a Problem?**: **NO!** This is just a warning.

**What It Means**:
- Your repository doesn't have labels like "initialization" or "setup" created
- The workflow tried to add labels but couldn't
- It successfully created the PR without labels

**Solution**: Nothing! The workflow handled this automatically.

**Optional**: If you want to prevent this warning:
1. Go to your repository
2. Click **Issues** tab
3. Click **Labels** (on the right)
4. Create labels: "initialization", "setup", "automated"

### Error 3: Workflow Not Running

**Symptoms**:
- Clicked "Run workflow" but nothing happens
- No new workflow run appears

**Solution**:
1. **Refresh the page** (F5 or Ctrl+R)
2. Make sure you clicked the **green "Run workflow"** button (not Cancel)
3. Check that you filled in **required fields** (Project Name, Author, Primary language)
4. Try a different browser if the issue persists

### Error 4: Permission Denied When Pushing

**Symptoms**:
```
! [remote rejected] branch (permission denied)
```

**Solution**:
1. Check repository settings (Part 1)
2. Verify you have **write access** to the repository
3. Check if branch protection rules are enabled (Settings → Branches)

### Error 5: Files Not Modified

**Symptoms**:
- Workflow completed successfully
- PR created but files aren't updated with your project values

**Solution**:
1. Check that you entered values in the form correctly
2. Look at the workflow logs for the "Replace placeholders" step
3. Re-run the workflow with different values

---

## Part 5: Testing Checklist

Use this checklist to track your testing:

### Initial Setup
- [ ] Navigated to repository Settings
- [ ] Found Actions → General
- [ ] Selected "Read and write permissions"
- [ ] Checked "Allow GitHub Actions to create and approve pull requests"
- [ ] Clicked Save
- [ ] Verified settings persisted after page refresh

### Workflow Execution
- [ ] Navigated to Actions tab
- [ ] Found "🚀 Initialize Repository" workflow
- [ ] Clicked "Run workflow"
- [ ] Filled in required fields (Project Name, Author, Primary language)
- [ ] Filled in optional fields as desired
- [ ] Clicked green "Run workflow" button
- [ ] Saw workflow run appear in the list

### Monitoring
- [ ] Workflow status changed from yellow (in progress) to green (success)
- [ ] No red X (failure) appeared
- [ ] Reviewed workflow logs for errors
- [ ] Checked "Create Pull Request" step completed successfully

### Verification
- [ ] Found pull request in Pull requests tab
- [ ] PR title includes my project name
- [ ] PR description shows configuration summary
- [ ] Files changed (30-50 files expected)
- [ ] Checked key files (README.md, copilot-instructions.md)
- [ ] Template placeholders replaced with my values

### Completion
- [ ] Merged pull request
- [ ] Repository initialized successfully
- [ ] Ready to start coding!

---

## Part 6: FAQ

### Q1: Do I need to do Part 1 (repository settings) every time?

**A:** No! Part 1 is a **one-time setup per repository**. Once you configure the settings, they persist for all future workflow runs.

### Q2: Can I run the initialization workflow multiple times?

**A:** Yes! If you run it again with the same project name, the workflow will:
1. Overwrite the existing branch with new changes
2. Update the existing pull request (or create a new one if the old one was closed)

### Q3: What if I made a mistake in the form?

**A:** Just run the workflow again with the correct values. The workflow will overwrite previous changes.

### Q4: Can I customize the workflow after initialization?

**A:** Yes! After merging the PR:
1. Edit files directly in your repository
2. Customize as needed for your project
3. The initialization is just a starting point

### Q5: What if the workflow fails for a different reason?

**A:** Check the workflow logs:
1. Click on the failed workflow run
2. Click on the failed step (red X)
3. Read the error message
4. Look for specific error codes or messages

Common issues:
- Network problems (retry the workflow)
- GitHub API rate limits (wait 10 minutes, then retry)
- Invalid input format (check your inputs, especially Project Name)

### Q6: Is this fix backward compatible?

**A:** Yes! The fix:
- ✅ Works with both old and new repositories
- ✅ Doesn't break existing workflows
- ✅ Adds better error messages without changing functionality
- ✅ Gracefully handles missing labels

---

## Part 7: What Changed (Technical Summary)

For technical users who want to understand the fix:

### Changes Made

1. **Added `workflows: write` permission**:
   - Required for modifying files in `.github/` directory
   - Affects: `.github/copilot-instructions.md`, `.github/copilot-agents.yml`, `.github/agents/*.md`

2. **Improved error handling in PR creation**:
   - Fallback command now checks for failure
   - Shows clear error message with setup instructions
   - Exits with error code 1 instead of silently continuing

3. **Better error messages**:
   - Tells users exactly what went wrong
   - Provides step-by-step fix instructions
   - References documentation for detailed help

### Why This Was Needed

**Original Problem**:
- Workflows would fail with cryptic GraphQL error
- Users didn't know how to fix it
- Error messages didn't explain repository settings requirement

**Solution**:
- Added missing permission for `.github/` file modifications
- Added proper error handling in fallback code
- Provided actionable error messages with clear next steps

---

## Getting Help

If you're still stuck after following this manual:

1. **Check existing issues**: https://github.com/your-repo/issues
2. **Review logs**: Click on failed workflow run and read error messages
3. **Check documentation**: See `REPOSITORY_SETUP.md` for detailed setup guide
4. **Ask for help**: Open a new issue with:
   - What you tried
   - Error messages (paste from logs)
   - Screenshots if helpful

---

## Summary

**What You Learned**:
- ✅ How to configure repository settings for GitHub Actions
- ✅ How to run the initialization workflow
- ✅ How to verify successful initialization
- ✅ How to troubleshoot common errors
- ✅ What the fix actually changed

**Next Steps**:
- Start coding your project!
- Customize the initialized template
- Add your business logic

**Congratulations!** You've successfully configured and tested the initialize repository workflow. Your project is ready to go! 🎉
