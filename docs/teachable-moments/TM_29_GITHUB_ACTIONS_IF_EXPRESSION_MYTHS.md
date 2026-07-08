# TM #29: Two GitHub Actions `if:` Expression Myths That Fool Code Reviewers

**Category**: 💡 Teachable Moment
**Tags**: Teachable Moment, GitHub Actions, Expression Syntax, if condition, Logical NOT, Dollar Braces, Code Review, Workflow, CI
**Date Added**: 2026-05-31

______________________________________________________________________

## The Lesson

Two widely-held beliefs about GitHub Actions `if:` expression syntax are wrong. Both caused a code reviewer to flag correct code as broken in the same review session.

______________________________________________________________________

## Myth 1 — "Bare `if:` conditions are literal strings, not expressions"

**The claim**: `if: steps.x.outputs.y == 'true'` (without `${{ }}`) is treated as a non-empty string, which is always truthy, so the condition never skips the step.

**The truth**: GitHub Actions evaluates ALL `if:` fields — both job-level and step-level — as expression contexts automatically. The `${{ }}` wrapper is optional, not required. Both forms are equivalent:

```yaml
# These are identical:
if: steps.init-check.outputs.initialized == 'true'
if: ${{ steps.init-check.outputs.initialized == 'true' }}
```

**How to confirm**: The [GitHub Actions expression documentation](https://docs.github.com/en/actions/writing-workflows/choosing-what-runs/expressions) explicitly states that `if` conditionals are evaluated as expressions without requiring the wrapper syntax.

______________________________________________________________________

## Myth 2 — "`!` is not a valid operator in GitHub Actions expressions"

**The claim**: `!github.event.pull_request.draft` causes a parse error or is silently ignored, so the draft-PR guard is broken.

**The truth**: `!` (logical NOT) is a documented, first-class operator in the GitHub Actions expression specification:

| Operator | Description |
| -------- | ----------- |
| `!`      | Not         |
| `&&`     | And         |
| `\|\|`   | Or          |

`!github.event.pull_request.draft` correctly handles all three cases:

- Non-PR events: `draft` is `null` → `!null` = `true` ✓
- Non-draft PRs: `draft` is `false` → `!false` = `true` ✓
- Draft PRs: `draft` is `true` → `!true` = `false` ✓

This is often preferred over `github.event.pull_request.draft == false` because the `== false` form fails when `draft` is `null` (GitHub uses strict comparison — `null == false` is `false`).

______________________________________________________________________

## Why These Myths Persist

Both myths originate from analogy with other templating systems (Jinja2, Handlebars, Liquid) where `{{ }}` IS required and bare expressions are literal strings. GitHub Actions deliberately chose a different model where `if:` is always an expression context — but developers carry over the wrong mental model.

______________________________________________________________________

## What Happened

During a code review of CI workflow changes, an automated reviewer flagged both of these as bugs:

1. "Step `if:` without `${{ }}` — condition always truthy"
1. "`!` operator invalid in GitHub Actions expression syntax"

Both were submitted as high-severity correctness findings. Both were REFUTED by a verification agent citing the GitHub Actions documentation. The review produced no actual correctness bugs; only these two false positives.

______________________________________________________________________

## Rule

Before flagging a GitHub Actions `if:` expression as broken:

1. Check whether the complaint involves `${{ }}` wrapping — the wrapper is optional on `if:` fields
1. Check whether the complaint involves `!` — it is a valid unary NOT operator
1. Cite the [GitHub Actions expression operator table](https://docs.github.com/en/actions/writing-workflows/choosing-what-runs/expressions#operators) rather than relying on analogy with other templating systems
