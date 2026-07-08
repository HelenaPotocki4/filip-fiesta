# How to Prevent GitHub Workflow Spam

This document explains the workflow spam prevention measures built into this project template.

## Background

GitHub Actions workflows can create unwanted notifications and spam issues when configured with:

- **Scheduled triggers** (cron jobs) that run automatically
- **Automatic issue triggers** that respond to labels/events
- **Auto-assignment** that assigns issues to repository owners
- **Auto-commenting** that posts to issues without user request

This template has been configured to prevent all of these issues while preserving functionality for manual use.

## What Was Fixed

### 1. Auto-Implementation Workflow

**File**: `.github/workflows/auto-implementation.yml`

**Removed:**

- ❌ Scheduled trigger (`cron: '0 */6 * * *'`) - was creating issues every 6 hours
- ❌ Issue trigger (`on: issues: types: [opened, labeled]`) - was auto-commenting on labeled issues
- ❌ Auto-comment job (`comment-on-issue`) - was spamming issues with automatic comments
- ❌ Weekly summary job (`weekly-summary`) - was creating weekly report issues automatically
- ❌ Auto-assignment (`assignees: [context.repo.owner]`) - was spamming owner with notifications

**Kept:**

- ✅ `workflow_dispatch` trigger - Manual invocation via Actions tab
- ✅ `check-pending-updates` job - Summary of pending work (manual only)
- ✅ `auto-implement-next` job - Create implementation issue (manual only)

### 2. Session Reminder Workflow

**File**: `.github/workflows/session-reminder.yml`

**Removed:**

- ❌ Scheduled trigger (`cron: '0 18 * * *'`) - was creating reminder issues daily at 6 PM

**Kept:**

- ✅ `workflow_dispatch` trigger - Manual invocation via Actions tab
- ✅ Session reminder job - Create reminder checklist (manual only)

## Current Configuration

### Safe Workflow Triggers

**Spam-prone workflows** (those that create issues/comments/assignments) use **manual invocation only**:

```yaml
on:
  workflow_dispatch:
    inputs:
      # ... optional inputs ...
```

**CI/CD workflows** (code quality checks, tests) may still run automatically on PR/push events. They may create check runs or a single automated PR comment on the pull request, but they **do not** auto-create issues, auto-assign users, or generate recurring notification spam.

### No Spam-Causing Actions

- ✅ No scheduled triggers (cron jobs) that create issues
- ✅ No automatic issue triggers that create comments
- ✅ No automatic issue triggers that create new issues
- ✅ No auto-assignment to repository owners
- ✅ No auto-commenting on labeled issues

### CI/CD Workflows (Non-Spam)

The following workflows run automatically but **do not create spam**:

- `code-quality.yml` - Runs on pull requests (code checks only, PR comments escaped to prevent mentions)
- `test-simple.yml` - Runs on push to main/master (tests only)

These are **legitimate CI/CD workflows** that provide feedback on code changes without creating unwanted issues or assignments. Note: Any @-mentions in CI/CD workflow comments must be escaped (in code blocks) to prevent notification spam.

### Manual Usage

Users can run workflows when needed via:

1. Navigate to GitHub → Actions tab
1. Select desired workflow
1. Click "Run workflow"
1. Choose options if applicable
1. Click "Run workflow" button

## Verification

You can verify no spam triggers exist by running these commands:

```bash
# Check for scheduled triggers (should find none)
grep -r "schedule:" .github/workflows/*.yml

# Check for auto-assignment (should find none)
grep -r "assignees:" .github/workflows/*.yml

# Check for automatic issue triggers (should find none)
grep -A 2 "on:" .github/workflows/*.yml | grep -A 1 "issues:"

# Verify workflow_dispatch exists (should find several)
grep -r "workflow_dispatch:" .github/workflows/*.yml
```

## Best Practices for New Workflows

When creating new GitHub Actions workflows:

### ✅ DO

- Use `workflow_dispatch` for manual invocation
- Require explicit user action to run workflows
- Let users assign themselves to issues
- Provide clear documentation on how to use workflows
- Test workflows thoroughly before enabling

### ❌ DON'T

- Use scheduled triggers without explicit user consent
- Auto-assign issues to repository owners
- Create issues automatically without user request
- Auto-comment on issues
- Run workflows on every label addition
- Use aggressive automation that feels like spam

## Impact Summary

### Before Fix (Causing Spam)

- ❌ 1 issue created every 6 hours (auto-implementation)
- ❌ 1 issue created daily at 6 PM (session reminder)
- ❌ Auto-comments on every labeled issue
- ❌ All issues auto-assigned to repo owner
- **Total spam**: Up to 10+ automatic issues per week

### After Fix (User Control)

- ✅ Zero automatic issue creation
- ✅ Zero automatic notifications
- ✅ Zero auto-assignment
- ✅ User runs workflows manually when needed
- ✅ All functionality preserved for manual use
- **Total spam**: 0 issues per week

## Related Documentation

- **Original Bug Fix**: `docs/specs/archive/BUG_FIX_COPILOT_BOT_SPAM_ARCHIVED_2026-01-13.md` (in main project)
- **GitHub Actions Documentation**: https://docs.github.com/en/actions

## Conclusion

This template prioritizes **user control over automation**. All spam-prone workflows (issue creation, auto-commenting, auto-assignment, scheduled bots) are now **manual-only**, while CI/CD and quality-check workflows may still run automatically on pull requests or pushes as usual.

Automatic workflows that remain enabled are limited to build/test checks and do **not** create issues, comments, or other unsolicited notifications beyond standard status checks. **Remember**: Less unnecessary automation = Better UX
