---
applyTo: ".github/workflows/**"
---

# GitHub Actions Workflow Instructions

These instructions apply whenever you are reading, creating, or modifying files in `.github/workflows/`.

## Permissions (CRITICAL)

Always declare the **minimum required permissions** explicitly. Do **not** use `permissions: write-all`.

```yaml
permissions:
  contents: write          # Required for git push / creating commits
  pull-requests: write     # Required for creating or commenting on PRs
  issues: write            # Required for adding labels or comments to issues
  workflows: write         # ONLY when the workflow itself edits .github/workflows/ files
```

If the workflow only reads data, use `read` instead of `write`.

**Full reference**: `docs/domains/GITHUB_ACTIONS_GUIDE.md`

## Trigger Hygiene

- Prefer `workflow_dispatch` + scheduled triggers over always-on push triggers for
  maintenance workflows.
- Use `paths:` filters on `push` and `pull_request` triggers to avoid unnecessary runs.
- For PRs from forks, use `pull_request_target` only when you understand the security
  implications — it runs in the context of the base repo with full secrets access.

## Job Structure Best Practices

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read       # Declare per-job permissions when possible
    steps:
      - uses: actions/checkout@v4    # Always pin to a major version tag
```

- **Pin actions to a major version tag** (e.g., `@v4`), not `@main` or `@latest`.
- **Use `actions/checkout@v4`** (not v2 or v3) for new workflows.
- **Set `continue-on-error: false`** (the default) unless you explicitly want to ignore failures.

## Secrets and Variables

- **Never hardcode secrets** — always use `${{ secrets.SECRET_NAME }}`.
- **Never log secrets** — avoid `echo ${{ secrets.TOKEN }}` in run steps.
- Use `${{ vars.VAR_NAME }}` for non-sensitive configuration values.

## Conditional Steps

```yaml
# ✅ CORRECT — use explicit boolean functions
- if: ${{ github.event_name == 'push' && github.ref == 'refs/heads/main' }}

# ❌ AVOID — implicit string truthy checks are fragile
- if: github.event_name == 'push'
```

## Shell Commands in `run:` Steps

- Use `set -euo pipefail` in multi-line bash scripts to fail fast on errors.
- Only use `|| true` for genuinely optional commands (e.g., `git diff --exit-code || true`
  when you want to capture but not fail on a diff).
- Do NOT use broad `|| true` to silence errors — fix the root cause instead.

```yaml
- name: Build
  run: |
    set -euo pipefail
    npm ci
    npm run build
```

## Caching

```yaml
- uses: actions/cache@v4
  with:
    path: ~/.npm
    key: ${{ runner.os }}-npm-${{ hashFiles('**/package-lock.json') }}
    restore-keys: |
      ${{ runner.os }}-npm-
```

Cache keys should include a hash of the lock file so the cache is invalidated when
dependencies change.

## Workflow Anti-Patterns

| Anti-Pattern | Fix |
|-------------|-----|
| `permissions: write-all` | Declare only needed permissions |
| Pinning to `@main` or `@latest` | Pin to a major version tag (`@v4`) |
| Raw secrets in `echo` commands | Remove the echo; never log secrets |
| No `set -e` in multi-line scripts | Add `set -euo pipefail` |
| Force-push to protected branches | Use `--force-with-lease` on non-protected branches only |
| Checking out on `pull_request_target` without caution | Understand fork security before using |

## Testing Workflows Locally

Use [act](https://github.com/nektos/act) to run workflows locally before pushing:

```bash
act push --job build
```

## Related Documentation

- `docs/domains/GITHUB_ACTIONS_GUIDE.md` — full permissions reference
- `docs/articles/GIT_WORKFLOWS_GUIDE.md` — git operations in workflows
