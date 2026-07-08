# TM #30: `{{PLACEHOLDER}}` Tokens in Workflow YAML Files Are Not Replaced During Initialization

**Category**: 💡 Teachable Moment
**Tags**: Teachable Moment, Template, Placeholder, Initialization, GitHub Actions, Workflow, AI_INIT, Copilot Instructions, Anti-Pattern
**Date Added**: 2026-05-31

______________________________________________________________________

## The Lesson

Template initialization (`.github/AI_INIT.md`, `.claude/AI_INIT.md`) only replaces `{{PLACEHOLDER}}` tokens in a fixed set of config files. Placeholder tokens embedded in GitHub Actions workflow YAML files are **never touched** by the init process and will remain as literal strings — potentially appearing in auto-created GitHub issues, commit messages, or PR bodies.

______________________________________________________________________

## What Happened

`daily-manual-check.yml` contained this in its issue-creation script:

```javascript
@workspace Act as {{PROJECT_NAME}} Manual Writer agent from .github/agents/manual-writer-agent.md
```

This `{{PROJECT_NAME}}` token had been in the file since the workflow was written. The template was initialized for real projects, but `daily-manual-check.yml` was never listed as a file for placeholder replacement. Every GitHub issue auto-created by this workflow contained the literal string `{{PROJECT_NAME}}`.

The bug was undetected for months because the workflow only fires on a `schedule` trigger (daily at 2 AM UTC) and the resulting issues look plausible at a glance.

______________________________________________________________________

## Why It Happens

The init instructions replace placeholders in:

- `.github/copilot-instructions.md` — the YAML config block
- `.github/template-config.json` — structured config
- `CLAUDE.md` — Claude Code project memory
- `SESSION_LOG.md` — reset with real values

Workflow YAML files are **not** in this list. They contain executable CI logic, not configuration. The assumption is that workflow files are language-agnostic and need no customization — but this breaks down when a workflow embeds user-facing text that references the project name.

______________________________________________________________________

## The Fix

Two complementary approaches:

**1. Add initialization guard (preferred)** — gate the workflow on `template-config.json`'s `initialized: false` flag. The workflow simply skips cleanly until the project is set up, so the placeholder text never fires:

```yaml
jobs:
  check-init:
    outputs:
      initialized: ${{ steps.check.outputs.initialized }}
    steps:
      - uses: actions/checkout@v4
      - id: check
        run: |
          INITIALIZED=$(python3 -c "
          import json
          try:
              c = json.load(open('.github/template-config.json'))
              print('true' if c.get('template', {}).get('initialized', False) else 'false')
          except:
              print('false')
          " 2>/dev/null || echo "false")
          echo "initialized=$INITIALIZED" >> $GITHUB_OUTPUT

  my-job:
    needs: [check-init]
    if: needs.check-init.outputs.initialized == 'true'
    ...
```

**2. Eliminate the placeholder** — replace `{{PROJECT_NAME}}` with a dynamic read from `template-config.json` or `copilot-instructions.md` at runtime. This is more complex and fragile.

Approach 1 is simpler and solves the broader problem: any other undetected placeholder tokens also stop firing.

______________________________________________________________________

## Rule

When adding any user-facing text to a GitHub Actions workflow file (issue bodies, PR titles, commit messages, Slack notifications), ask: **does this text contain a project-specific value that should be customized per project?**

If yes, either:

- Read the value dynamically at runtime from `template-config.json` or `copilot-instructions.md`, OR
- Add an `initialized` guard so the workflow doesn't fire until the project is configured

Do NOT embed `{{PLACEHOLDER}}` tokens in workflow YAML files expecting the init process to replace them — it does not scan workflow files.
