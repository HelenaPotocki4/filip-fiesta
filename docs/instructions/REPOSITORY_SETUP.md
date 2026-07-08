# 🔧 Repository Setup Guide (For Administrators)

**Complete guide for setting up a repository from this template**

______________________________________________________________________

## 📋 Overview

This guide walks repository administrators through the **one-time setup** required after creating a repository from this template. These settings cannot be automated and must be configured manually.

**Who needs this guide:**

- ✅ Repository administrators
- ✅ Organization owners
- ✅ Anyone with "Admin" access to the repository

**When to use this guide:**

- ✅ Right after creating a repository from the template
- ✅ When workflows fail with "permission denied" errors
- ✅ Before team members start using GitHub Actions

### ⚡ Quick Alternative: Plan B (Minimal Permissions) ⭐ NEW

**Don't want to configure permissions?** Use **Plan B initialization**:

- ✅ **No additional permissions usually needed** - Designed to work with default settings (subject to org and branch protection policies)
- ✅ **No PR creation** - Commits directly to the repository's default branch (if direct pushes are allowed)
- ✅ **Avoids common permission issues** - Minimizes configuration-related failures but still respects organization and branch rules
- ✅ **Simple & fast** - Configure in 1 minute

**Workflow**: `🔧 Initialize Copilot Instructions (Plan B - Minimal)`

**What you lose**: PR review step for initialization (changes go directly to the repository's default branch)\
**What you gain**: Simplicity, speed, fewer permission-related issues

**When to use Plan B:**

- You can't or don't want to configure workflow permissions
- You prefer direct commits over pull requests
- You want the simplest possible setup
- You've had permission issues with other workflows

**Note**: Direct pushes can still be blocked by branch protection rules requiring pull requests. If your default branch is protected, you may need to adjust branch protection settings or use the legacy workflow that creates a PR.

**See**: `docs/test-scenarios/USER_MANUAL_PLAN_B_INITIALIZATION.md` for complete guide

______________________________________________________________________

**Below**: Traditional setup instructions (required for PR-creating workflows)

______________________________________________________________________

## 🚨 Critical: GitHub Actions Permissions

**REQUIRED for workflows to function properly**

### Why This Matters

Several workflows in this template create pull requests automatically:

- ➕ **Add New AL App** - Creates PR with new AL extension
- 🚀 **Initialize Repository** - Creates PR with project setup
- 📝 **Initialize Copilot Instructions** - Creates PR with customized instructions
- 🤖 **Auto-Implementation** - Creates PRs with automated feature implementations

**Without proper permissions**, these workflows will fail with errors like:

```
❌ Error: Resource not accessible by integration
❌ Permission denied when creating pull request
```

### How to Fix (Required Setup)

Follow these steps **once per repository**:

#### Step 1: Navigate to Repository Settings

1. Go to your repository on GitHub
1. Click **"Settings"** tab (top right - requires admin access)

```
Repository Navigation Bar:
┌─────────────────────────────────────────────────┐
│ Code  Issues  Pull requests  Actions  [Settings] │ ◄─── Click here
└─────────────────────────────────────────────────┘
```

#### Step 2: Open Actions Settings

1. In the left sidebar, scroll to **"Code and automation"** section
1. Click **"Actions"** to expand
1. Click **"General"**

```
Settings Sidebar:
┌──────────────────────────┐
│ Code and automation      │
│   ▾ Actions              │ ◄─── Expand this
│     • General            │ ◄─── Click here
│     • Runners            │
│     • Runner groups      │
└──────────────────────────┘
```

#### Step 3: Configure Workflow Permissions

1. Scroll down to **"Workflow permissions"** section (near bottom of page)
1. Select **"Read and write permissions"** (instead of "Read repository contents and packages permissions")
1. Check ✅ **"Allow GitHub Actions to create and approve pull requests"**
1. Click **"Save"** button

```
Workflow Permissions Section:
┌────────────────────────────────────────────────────────┐
│ Workflow permissions                                    │
│                                                         │
│ Choose the permissions granted to GITHUB_TOKEN         │
│                                                         │
│ ◉ Read and write permissions                           │ ◄─── SELECT THIS
│   Allow GitHub Actions to create and modify content    │
│                                                         │
│ ○ Read repository contents and packages permissions    │
│   Default GitHub token permissions                      │
│                                                         │
│ ☑ Allow GitHub Actions to create and approve pull      │ ◄─── CHECK THIS
│   requests                                              │
│                                                         │
│ [Save]  ◄───────────────────────────────────────────── │ CLICK SAVE
└────────────────────────────────────────────────────────┘
```

#### Step 4: Verify Configuration

After clicking Save, the page should show:

- ✅ "Read and write permissions" selected
- ✅ "Allow GitHub Actions to create and approve pull requests" checked

**✅ Done! Workflows can now create pull requests.**

______________________________________________________________________

## 🔐 Security Considerations

### What These Permissions Allow

With these settings enabled, workflows can:

- ✅ Create branches
- ✅ Commit files to those branches
- ✅ Create pull requests
- ✅ Add labels and assignees to PRs
- ✅ Update PR descriptions

### What These Permissions DO NOT Allow

Workflows **CANNOT**:

- ❌ Directly merge code to default branch
- ❌ Delete branches containing commits
- ❌ Bypass branch protection rules
- ❌ Modify repository settings
- ❌ Add/remove collaborators
- ❌ Access secrets outside their workflow

### Branch Protection (Recommended)

For additional security, configure branch protection on your default branch:

1. Go to **Settings** → **Branches**
1. Click **"Add rule"** (or edit existing rule)
1. Set branch name pattern: `main` (or your default branch)
1. Enable these protections:
   - ☑ **Require pull request reviews before merging**
   - ☑ **Require status checks to pass before merging**
   - ☑ **Require linear history** (optional)
   - ☑ **Include administrators** (recommended)

**With branch protection enabled:**

- ✅ Workflows can create PRs but cannot merge them
- ✅ All code changes require human review
- ✅ Status checks (tests, linting) must pass
- ✅ Administrators are not exempt from rules

______________________________________________________________________

## 🎯 Workflows Affected by Permissions

### Workflows That Create Pull Requests

These workflows **require** the permissions configured above:

| Workflow                           | File                                  | Purpose                                         |
| ---------------------------------- | ------------------------------------- | ----------------------------------------------- |
| ➕ Add New AL App                  | `add-al-app.yml`                      | Creates PR with new AL extension structure      |
| 🚀 Initialize Repository           | `initialize-repository.yml`           | Creates PR with initial project setup           |
| 📝 Initialize Copilot Instructions | `initialize-copilot-instructions.yml` | Creates PR with customized Copilot instructions |

### Workflows That Don't Create PRs

These workflows work without the above permissions:

- ✅ Code Quality checks
- ✅ Build workflows
- ✅ Test workflows
- ✅ Security scans

______________________________________________________________________

## ❌ Troubleshooting

### Problem: "Settings" Tab Not Visible

**Cause**: You don't have admin access to the repository.

**Solution**:

1. Ask repository owner to add you as admin, OR
1. Ask repository owner to configure permissions (share this guide with them)

### Problem: Cannot Change Workflow Permissions

**Cause**: Organization-level restrictions may be preventing changes.

**Solution**:

1. Contact your organization administrator
1. They need to allow "Read and write permissions" at organization level
1. Path: Organization Settings → Actions → General → Workflow permissions

### Problem: Workflows Still Failing After Configuration

**Possible causes:**

1. **Settings not saved**: Double-check Save button was clicked
1. **Browser cache**: Refresh the page and verify settings
1. **Workflow re-run needed**: Re-run the failed workflow from Actions tab
1. **Branch restrictions**: Check if branch protection is too restrictive

**How to verify:**

1. Go to Actions tab
1. Find a workflow that creates PRs (e.g., "Add New AL App")
1. Run it with test inputs
1. Check if PR is created successfully

### Problem: "Actions are not allowed" or "Action not permitted"

**What you see:**

```
❌ The action 'actions/checkout@v4' is not allowed in this repository
❌ The action 'peter-evans/create-pull-request@v5' is not allowed
❌ All actions must be from a repository owned by [your-org]
```

**Cause**: Your organization has security policies restricting which GitHub Actions can be used.

**This is an organization-level security policy** that restricts actions to:

- Only actions from repositories owned by your organization
- Only explicitly allowed third-party actions
- Actions from a specific allowlist

**Solution (Organization Admin Required):**

1. **Contact your organization administrator** - Only org admins can change this
1. **They need to allow the required actions** in organization settings:

**Path**: Organization Settings → Actions → General → Policies

**Option A: Allow Specific Actions** (Recommended for security)

```
Allow select actions and reusable workflows:
  ✓ actions/checkout@*
  ✓ actions/setup-python@*
  ✓ actions/upload-artifact@*
  ✓ actions/github-script@*
  ✓ peter-evans/create-pull-request@*
```

**Option B: Allow All Actions** (Less secure, not recommended)

```
Allow all actions and reusable workflows
```

**Required Actions for This Template:**

| Action                               | Used In         | Purpose                   |
| ------------------------------------ | --------------- | ------------------------- |
| `actions/checkout@v4`                | All workflows   | Check out repository code |
| `actions/setup-python@v5`            | Build workflows | Set up Python environment |
| `actions/upload-artifact@v4`         | Build workflows | Upload build artifacts    |
| `actions/github-script@v7`           | Auto workflows  | Run GitHub API scripts    |
| `peter-evans/create-pull-request@v5` | 3 workflows     | Create pull requests      |

**Alternative: Fork Actions to Your Organization**

If your organization policy is very strict and cannot be changed, you can:

1. Fork the required actions to your organization
1. Update workflow files to use your forked versions
1. Example: Change `actions/checkout@v4` to `your-org/checkout@v4`

**Note**: This requires maintenance as you'll need to keep forks updated with upstream changes.

**See Also**: `HOW_TO_PREVENT_WORKFLOW_SPAM.md` for related action security considerations.

______________________________________________________________________

## 📚 Additional Setup (Optional)

### 1. Configure Notifications

By default, GitHub sends email notifications for all workflow runs. To reduce noise:

**See**: `HOW_TO_PREVENT_WORKFLOW_SPAM.md` for detailed instructions.

**Quick summary:**

- Configure GitHub notification settings
- Use workflow filters
- Set up custom notification rules

### 2. Set Up Secrets (If Needed)

Some workflows may require secrets for external services:

1. Go to **Settings** → **Secrets and variables** → **Actions**
1. Click **"New repository secret"**
1. Add secrets as needed (check workflow documentation)

**Common secrets:**

- `DEPLOYMENT_KEY` - For automated deployments
- `AZURE_CREDENTIALS` - For Azure deployments
- `NPM_TOKEN` - For npm package publishing

### 3. Configure Environments (For Production)

For workflows that deploy to production:

1. Go to **Settings** → **Environments**
1. Click **"New environment"**
1. Name it (e.g., "production")
1. Add protection rules:
   - ☑ Required reviewers
   - ☑ Wait timer
   - ☑ Deployment branches

______________________________________________________________________

## ✅ Setup Checklist

Use this checklist to verify your repository is properly configured:

### Essential Setup

- [ ] GitHub Actions permissions set to "Read and write"
- [ ] "Allow GitHub Actions to create and approve pull requests" enabled
- [ ] Branch protection configured on main branch
- [ ] Test workflow run successful (created a PR)

### Optional Setup

- [ ] Notification settings configured
- [ ] Secrets added (if needed)
- [ ] Environments configured (for deployments)
- [ ] Team members added with appropriate access levels

### Documentation Review

- [ ] Team aware of permission requirements
- [ ] Development workflow documented
- [ ] Troubleshooting guide shared

______________________________________________________________________

## 🆘 Getting Help

### Resources

- **This Template's Documentation**:

  - `HOW_TO_ADD_NEW_AL_APP.md` - Add AL apps (includes permission troubleshooting)
  - `HOW_TO_USE.md` - Complete template usage guide
  - `HOW_TO_PREVENT_WORKFLOW_SPAM.md` - Notification management

- **GitHub Documentation**:

  - [Workflow permissions](https://docs.github.com/en/actions/security-guides/automatic-token-authentication#permissions-for-the-github_token)
  - [Branch protection rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
  - [Managing Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)

### Common Questions

**Q: Can regular users change these settings?**
A: No, only repository administrators can modify workflow permissions.

**Q: Will these settings affect all workflows?**
A: Yes, workflow permissions apply to all GitHub Actions in the repository.

**Q: Can I restrict specific workflows?**
A: No, permissions are repository-wide. Use branch protection and required reviews for security.

**Q: What if my organization doesn't allow "Read and write"?**
A: Contact your organization administrator. Workflows that create PRs won't work without these permissions.

**Q: Are these settings permanent?**
A: Yes, until changed. They persist across repository lifetime.

**Q: Can workflows still read private data?**
A: Workflows can read repository contents. Never commit secrets to the repository. Use GitHub Secrets instead.

______________________________________________________________________

## 📖 Related Documentation

- **[README.md](README.md)** - Template overview and quick start
- **[QUICK_START.md](QUICK_START.md)** - Getting started guide
- **[HOW_TO_USE.md](HOW_TO_USE.md)** - Complete usage guide
- **[HOW_TO_ADD_NEW_AL_APP.md](HOW_TO_ADD_NEW_AL_APP.md)** - Add AL apps workflow
- **[HOW_TO_PREVENT_WORKFLOW_SPAM.md](HOW_TO_PREVENT_WORKFLOW_SPAM.md)** - Notification management

______________________________________________________________________

**Last Updated**: January 23, 2026\
**Target Audience**: Repository Administrators\
**Difficulty**: ⭐ Beginner Friendly\
**Time Required**: 5-10 minutes (one-time setup)

**Need help?** Open an issue in the template repository or contact your organization administrator.
