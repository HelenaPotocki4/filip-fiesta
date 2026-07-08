# User Manual: Initializing Your Project with Plan B
**Doc Type**: Knowledge

## What This Feature Does

The "Plan B" initialization approach allows you to quickly customize your repository's Copilot instructions **without dealing with pull request permission issues**. Instead of replacing placeholders throughout the entire repository, Plan B:

1. **Updates ONE section** in one file (`.github/copilot-instructions.md`)
1. **Commits directly** to your default branch (no PR needed)
1. **Works reliably** - no permission configuration required

## Who Should Use This

✅ **Use Plan B if:**

- You want the simplest, fastest initialization
- You've had PR permission issues with other workflows
- You prefer direct commits over pull requests
- You want to customize Copilot without touching other template files

❌ **Use the standard workflow if:**

- You prefer PR review process
- Your repository has strict branch protection
- You want to customize all template files at once

## Prerequisites

- Repository created from this template
- GitHub Actions enabled
- No special permissions needed! (Just default repository access)

## Step-by-Step Instructions

### Step 1: Trigger the Workflow

1. Go to your repository on GitHub
1. Click the **Actions** tab at the top
1. In the left sidebar, find and click **"🔧 Initialize Copilot Instructions (Plan B - Minimal)"**
1. Click the **"Run workflow"** dropdown button
1. You'll see a form with several fields (see next step)

### Step 2: Fill In the Form

Fill in the following information about your project:

#### Required Fields

**Project Name** (e.g., "TaskMaster", "InventoryPro")

- Your project's name
- Will be used throughout the Copilot instructions
- Example: `MyAwesomeApp`

**Author** (e.g., "John Doe", "Acme Corp")

- Your name or organization name
- Example: `Jane Smith`

**Primary Language**

- Select from dropdown:
  - Python
  - C#
  - Java
  - TypeScript
  - BC AL
  - Go
  - Rust
  - Other

**Tech Stack** (comma-separated)

- Describe your technology stack
- Example: `Python, PyQt6, SQLAlchemy, PostgreSQL`
- Example: `C#, .NET 8, WPF, Entity Framework`

**Architecture**

- Select from dropdown:
  - Layered Architecture
  - Clean Architecture
  - MVC
  - MVVM
  - Microservices
  - Hexagonal

#### Optional Fields

**Project Description**

- Brief description of what your project does
- Example: `A task management system for teams`
- Default: "A professional application built with best practices"

**Author Email**

- Your email address
- Default: `your.email@example.com`

**GitHub Username**

- Your GitHub username
- Can be left empty

**Database**

- Database system you're using
- Example: `PostgreSQL`, `SQLite`, `SQL Server`
- Default: `SQLite`

**Multi-language Support**

- Check this box if your app needs localization (multiple languages)
- Leave unchecked for single-language apps

### Step 3: Run the Workflow

1. After filling in the form, click the **"Run workflow"** button (green button at bottom of form)
1. The workflow will start running - you'll see it appear in the list
1. Click on the running workflow to watch its progress
1. Wait for it to complete (usually takes 30-60 seconds)

### Step 4: Review the Changes

1. Once complete, you'll see a ✅ green checkmark

1. Click on the workflow run to see the summary

1. The summary shows:

   - What was changed
   - Your configuration values
   - Next steps

1. Go to your repository's main page

1. You'll see a new commit with message like:

   ```
   🔧 Initialize Copilot Instructions: MyAwesomeApp
   ```

1. Click on the commit to see what changed

### Step 5: Verify the Configuration

1. Open `.github/copilot-instructions.md` in your repository

1. Scroll to the top - you'll see a **PROJECT CONFIGURATION** section

1. Verify your values are correct:

   ```yaml
   PROJECT_NAME: "MyAwesomeApp"
   PRIMARY_LANGUAGE: "Python"
   TECH_STACK: "Python, PyQt6, SQLAlchemy"
   # ... etc
   ```

1. If you need to change anything:

   - **Recommended**: Edit the file directly on GitHub or locally. This immediately updates Copilot's configuration.
   - **Alternative**: You can re-run the workflow with corrected values. The workflow will update all configuration fields with the new values you provide.

## What Happens Behind the Scenes

When you run the Plan B workflow:

1. ✅ Checks out your repository
1. ✅ Creates a backup (`.github/copilot-instructions.md.backup` - snapshot before changes)
1. ✅ Updates the CONFIGURATION section using bash/sed (no Python required!)
1. ✅ Commits the change directly to your default branch (if direct pushes are allowed)
1. ✅ Shows you a summary of what was done

**No pull request is created** - changes go directly to your default branch.

**No special dependencies** - Uses only bash/sed (available on all systems).

**Works for ALL language types** - Python, C#, Java, TypeScript, BC AL, Go, Rust, etc.

**Note**: Direct pushes can still be blocked by branch protection rules requiring pull requests. If your default branch is protected, you may need to adjust branch protection settings or use the legacy workflow that creates a PR.

## Understanding the Configuration

The configuration section looks like this:

```yaml
# === CORE PROJECT INFORMATION ===
PROJECT_NAME: "Your Project"          # Used throughout instructions
PROJECT_DESCRIPTION: "What it does"   # Brief description
AUTHOR: "Your Name"                   # Developer/org name

# === TECHNOLOGY STACK ===
PRIMARY_LANGUAGE: "Python"            # Main programming language
TECH_STACK: "Python/PyQt6/SQLAlchemy" # Full stack description
DATABASE: "PostgreSQL"                # Database system
ARCHITECTURE_PATTERN: "3-Layer"       # Architecture pattern

# ... and more
```

Each value controls how Copilot interprets your project.

## Troubleshooting

### "File not found" Error

**Problem**: Workflow says `.github/copilot-instructions.md not found`

**Solution**:

- Make sure you created your repository from this template
- Don't delete the `.github/copilot-instructions.md` file
- If deleted, restore it from the template

### Workflow Fails to Start

**Problem**: "Run workflow" button doesn't do anything

**Solution**:

- Make sure GitHub Actions is enabled (Settings → Actions → General)
- Check that workflows are allowed to run

### Wrong Values in Configuration

**Problem**: The configuration has incorrect values

**Solution**:

1. **Quick fix**: Edit `.github/copilot-instructions.md` directly

   - Go to the file on GitHub
   - Click the pencil icon (Edit)
   - Update the YAML values
   - Commit your changes

1. **Re-run workflow**: Run the workflow again with correct values

   - It will overwrite the previous configuration

### Want to Restore Previous Version

**Problem**: Want to undo the initialization

**Solution**:

1. A backup is created at `.github/copilot-instructions.md.backup` (snapshot taken immediately before the workflow applies changes)
1. You can restore it:
   ```bash
   cp .github/copilot-instructions.md.backup .github/copilot-instructions.md
   git add .github/copilot-instructions.md
   git commit -m "Restore previous copilot instructions"
   git push
   ```

**Note**: The backup is overwritten each time you run the workflow, so it represents the state immediately before the most recent run, not necessarily the original template.

## Frequently Asked Questions

### Why is this called "Plan B"?

Plan B was created as an alternative to the original initialization workflow, which had PR permission issues. Plan B uses direct commits instead, making it more reliable and simpler.

### Do I still need to replace other placeholders?

No! That's the beauty of Plan B. All project-specific configuration is now in ONE place - the configuration section at the top of copilot-instructions.md.

Other template files (like agents, README, etc.) still have `{{PLACEHOLDERS}}`, but they're optional. You can:

- Leave them as-is (Copilot reads from the config section)
- Replace them manually if you want customized files
- Use the full initialization workflow if you want everything replaced

### Can I edit the configuration manually?

Yes! Absolutely. The configuration is just a YAML block in a markdown file. You can:

- Edit it directly on GitHub
- Edit it in your IDE/editor
- Run the workflow again with new values (it will update the configuration block)

### What if I need different values later?

Just edit `.github/copilot-instructions.md` directly, or run the workflow again with updated values. The workflow can be re-run to update the configuration with new values.

### Does this affect my code?

No. This only updates the configuration that GitHub Copilot reads. Your actual project code (src/, etc.) is not touched.

### Is this better than the original workflow?

For most users, yes:

- ✅ Simpler (one file vs. dozens)
- ✅ More reliable (no PR permission issues)
- ✅ Faster (less processing)
- ✅ Easier to maintain (edit one section)

The original workflow is still available if you want to customize everything.

## Next Steps After Initialization

1. ✅ **Review the configuration** - Make sure all values are correct
1. ✅ **Start using Copilot** - It now knows about your project
1. ✅ **Optional**: Customize other template files with placeholders if needed
1. ✅ **Optional**: Set up your development environment
1. ✅ **Optional**: Run other workflows (add AL app, etc.)

## Need More Help?

- See `REPOSITORY_SETUP.md` for full setup guide
- See `HOW_TO_USE.md` for template usage
- Check `.github/workflows/initialize-copilot-instructions-plan-b.yml` for workflow details
- Review the workflow run summary for specific errors

______________________________________________________________________

**Last Updated**: January 25, 2026\
**Workflow**: Initialize Copilot Instructions (Plan B - Minimal)\
**Difficulty**: ⭐ Beginner-friendly
