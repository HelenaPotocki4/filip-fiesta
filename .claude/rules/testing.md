---
globs:
  - "**/*.test.*"
  - "**/test_*"
  - "tests/**"
  - "**/*_test.*"
  - "**/test/**"
---

# Testing Standards

## Test Requirements
- Write tests for all new functionality
- Tests must pass before committing
- Cover happy path, error cases, and edge cases
- Use descriptive test names that explain the scenario

## Test Structure
- Unit tests: Test individual functions/methods in isolation
- Integration tests: Test component interactions
- Use mocks/stubs for external dependencies
- Follow Arrange-Act-Assert pattern

## Quality Gates
- Run existing test suites before and after changes
- Don't skip or disable existing tests without documenting why
- Fix broken tests caused by your changes in the same commit
- For non-trivial changes: fix → test → review → repeat until green

## Framework Usage
- Use the project's established test framework
- Follow existing test file naming conventions
- Place tests near the code they test (or in established test directories)
