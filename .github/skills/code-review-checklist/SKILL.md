---
name: code-review-checklist
description: |
  Structured code review checklist for pull requests. Use this skill when asked to
  review code changes, perform a PR review, or check code quality.
---

# Code Review Checklist

When asked to review code changes, work through the following checklist systematically.
Report findings in the standard review format at the end.

## 1. Understand the Change

- Read the PR description and linked issue (if any)
- Identify the type of change: feature, bug fix, refactor, docs, config
- Check what files were modified using `get_files` or `get_diff`

## 2. Code Quality

- [ ] Follows the project's style guide (see `.github/copilot-instructions.md`)
- [ ] Type hints / annotations present where the language supports them
- [ ] Public methods and classes have docstrings
- [ ] No code duplication (DRY principle)
- [ ] Descriptive variable and function names
- [ ] No magic strings — enums or constants used instead

## 3. Architecture

- [ ] Follows the project's architecture pattern (layered / clean / etc.)
- [ ] No business logic in the presentation layer
- [ ] Services / business logic are testable and properly separated

## 4. Security

- [ ] No credentials, tokens, or secrets committed
- [ ] User input is validated before use
- [ ] Permission checks present on sensitive operations (RBAC)
- [ ] No SQL injection risk (ORM used, no raw SQL)
- [ ] Sensitive data not logged

## 5. Testing

- [ ] Unit tests added for new business logic
- [ ] Tests cover happy path, error cases, and edge cases
- [ ] AAA pattern used: Arrange → Act → Assert
- [ ] Coverage meets project standard (≥ 80% for services)

## 6. Database (if applicable)

- [ ] Migrations included for schema changes
- [ ] Foreign keys have correct ON DELETE behaviour
- [ ] No N+1 query problems
- [ ] Indexes added for performance-critical query columns

## 7. Documentation

- [ ] README updated if user-facing behaviour changed
- [ ] Code comments explain *why*, not *what*
- [ ] API docs / docstrings updated

## Output Format

Provide your review in the following structure:

```markdown
## Code Review: [Feature / PR Name]

### ✅ Strengths
- ...

### ⚠️ Issues Found

#### Critical (Must Fix)
- file.py:42 — ...

#### Important (Should Fix)
- file.py:10 — ...

#### Minor (Nice to Have)
- ...

### ✓ Checklist Summary
- [x] Code quality
- [x] Architecture
- [ ] Security — issue found (see above)
- [x] Tests
- [x] Documentation
```
