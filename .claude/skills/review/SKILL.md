---
description: Perform a structured code review on staged or recent changes
allowed-tools: Read Glob Grep Bash
model: sonnet
effort: high
argument-hint: <branch-or-file-path>
---

# Code Review

Review the specified changes using this checklist:

## Get the diff
!`git diff --stat $ARGUMENTS`
!`git diff $ARGUMENTS`

## Review Checklist

### 🔒 Security
- [ ] No hardcoded secrets, tokens, or credentials
- [ ] Input validation on external data
- [ ] Permission checks on sensitive operations
- [ ] No SQL injection vectors (parameterized queries used)

### 🐛 Correctness
- [ ] Logic handles edge cases (null, empty, boundary values)
- [ ] Error handling is appropriate (no swallowed exceptions)
- [ ] Resource cleanup (files closed, connections released)
- [ ] Concurrency safety where applicable

### 📐 Design
- [ ] Single responsibility (functions/classes do one thing)
- [ ] No unnecessary coupling between components
- [ ] Appropriate abstraction level (not over/under-engineered)
- [ ] Consistent with existing architecture patterns

### 🧪 Testing
- [ ] New behavior has corresponding tests
- [ ] Edge cases covered
- [ ] Existing tests still pass
- [ ] Mocks/stubs used appropriately

### 📝 Documentation
- [ ] Public APIs documented
- [ ] Complex logic has explanatory comments
- [ ] Breaking changes noted

## Output Format
For each issue found, provide:
- **Severity**: 🔴 Critical | 🟡 Warning | 🔵 Info
- **File:Line**: Location
- **Issue**: What's wrong
- **Fix**: Suggested resolution
