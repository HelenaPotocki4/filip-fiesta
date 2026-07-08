# Pattern: CI Workflow Initialization Guard for Template Repositories

**Category**: 🔧 Pattern
**Tags**: GitHub Actions, Template, Initialization, CI, check-init, template-config.json, initialized, Workflow Guard, action_required
**Date Added**: 2026-05-31

______________________________________________________________________

## Problem

A repository created from a project template runs GitHub Actions CI workflows immediately — before any project-specific initialization has occurred. This causes:

- **`action_required` check status** — jobs that depend on language detection or `src/` directories find nothing and produce no conclusive results
- **Placeholder tokens in issue bodies** — auto-created issues contain `{{PROJECT_NAME}}` literal strings
- **Misleading security scan results** — security tools scan an empty template and report clean, giving false confidence
- **Noisy scheduled runs** — daily/weekly workflows create spurious GitHub issues on forks that haven't been set up yet

______________________________________________________________________

## Solution

Gate all CI jobs on `template-config.json`'s `initialized: false` flag. This flag is set to `true` by the init process (`.github/AI_INIT.md` Step 3b), so the guard activates automatically on first initialization with no additional configuration.

______________________________________________________________________

## Implementation

### For workflows with a single job

Add a `check-init` pre-job and make the main job depend on it:

```yaml
jobs:
  check-init:
    name: Check Template Initialization
    runs-on: ubuntu-latest
    outputs:
      initialized: ${{ steps.check.outputs.initialized }}
    steps:
      - uses: actions/checkout@v4
      - name: Check initialization status
        id: check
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
          if [ "$INITIALIZED" = "false" ]; then
            echo "## ⏭️ [Workflow Name] Skipped — Template Not Initialized" >> $GITHUB_STEP_SUMMARY
            echo "" >> $GITHUB_STEP_SUMMARY
            echo "This repository has not been initialized from the template yet." >> $GITHUB_STEP_SUMMARY
          fi

  my-main-job:
    needs: [check-init]
    if: needs.check-init.outputs.initialized == 'true'
    runs-on: ubuntu-latest
    steps:
      # ... existing steps unchanged ...
```

### For workflows with a language-detection fan-out

When a detect job feeds conditional downstream jobs, add the `initialized` check as an early step and expose it as a job output:

```yaml
jobs:
  detect-language:
    outputs:
      language: ${{ steps.detect.outputs.language }}
      initialized: ${{ steps.init-check.outputs.initialized }}   # add this
    steps:
      - uses: actions/checkout@v4

      - name: Check template initialization          # add this step first
        id: init-check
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
          if [ "$INITIALIZED" = "false" ]; then
            echo "## ⏭️ Skipped — Template Not Initialized" >> $GITHUB_STEP_SUMMARY
          fi

      - name: Detect primary language
        id: detect
        if: steps.init-check.outputs.initialized == 'true'    # add this guard
        run: |
          # ... existing detection logic ...

  python-quality:
    needs: detect-language
    if: >                                                      # add initialized guard
      needs.detect-language.outputs.initialized == 'true' &&
      needs.detect-language.outputs.language == 'Python'

  generic-quality:
    needs: detect-language
    if: >                                                      # add initialized guard
      needs.detect-language.outputs.initialized == 'true' &&
      needs.detect-language.outputs.language != 'Python'
```

______________________________________________________________________

## Behavior

| Repo state                           | check-init result                   | Downstream jobs | Workflow check status    |
| ------------------------------------ | ----------------------------------- | --------------- | ------------------------ |
| Uninitialized (`initialized: false`) | Runs, writes "skipped" summary      | All skipped     | ✅ Success (no failures) |
| Initialized (`initialized: true`)    | Runs, outputs `true`                | Run normally    | Depends on job results   |
| `template-config.json` missing       | Falls back to `false` via `except:` | All skipped     | ✅ Success               |

______________________________________________________________________

## Key Properties

**`initialized` output is always `'true'` or `'false'`** — never empty. The `init-check` step runs unconditionally (no `if:` guard on the step itself), so the job output is always set.

**`!github.event.pull_request.draft` handles null correctly** — for non-PR triggers (`push`, `schedule`, `workflow_dispatch`), `draft` is `null`. In GitHub Actions expressions, `!null` = `true`, so the condition passes. This is preferred over `draft == false` which fails on null.

**Skipped jobs satisfy required status checks** — in GitHub's current model (2024+), a job skipped via job-level `if:` shows as "skipped" in the check suite and does NOT block PR merges for required checks.

______________________________________________________________________

## Workflows Using This Pattern (in this template)

- `.github/workflows/code-quality.yml` — language-detection fan-out variant
- `.github/workflows/security-on-merge.yml` — single-job variant
- `.github/workflows/daily-manual-check.yml` — single-job variant

______________________________________________________________________

## When to Apply

Add this guard to any workflow that:

- Scans source code (`src/`, `lib/`, `app/`)
- Creates GitHub issues referencing the project name
- Runs security tools that expect an initialized project structure
- Would produce `action_required` status on a freshly-forked template

Do **not** apply to workflows that are intentionally template-level (e.g., `validate-template-config.yml` which specifically validates the template's own config).

______________________________________________________________________

## Duplication Note

The Python init-check snippet is currently repeated in each workflow. The canonical alternative is a composite action at `.github/actions/check-init/action.yml` — see `docs/specs/archive/REFACTOR_TEMPLATE_CHANGELOG_LOCATION_SPEC_IMPLEMENTED_2026-05-31.md` for the related (now implemented) refactor spec (the composite action could be added to a future scope).
