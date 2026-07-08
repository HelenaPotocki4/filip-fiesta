---
applyTo: "**"
---

# Complete the Full Lifecycle

## Rule

Do not stop halfway through a task and do not use shortcuts to finish early.

For any implementation task, the full lifecycle is:
1. **Implement** — write the code, config, or content
2. **Test** — run tests or validate; fix failures before proceeding
3. **Document** — update docstrings, comments, and any affected docs in the same pass
4. **Update specs/indexes** — if a spec was the source, update its status; if an article was added, update INDEX.md

All steps must be complete before declaring success. "Works in isolation" is not done. "Tests
pass locally" without checking other affected tests is not done.

## What NOT to do

- Stop after writing code and declare "implementation complete" without updating tests
- Stop after tests pass without updating documentation
- Declare a spec implemented without moving it to archive
- Skip the last 20% because the first 80% is working

## Quality Loop for Non-Trivial Changes

For any change touching more than ~3 files or involving logic changes, repeat this cycle
until all gates pass:

**fix → validate/test → security gate → repeat until green**

- "Validate/test" means run the relevant test suite and confirm no regressions
- "Security gate" means check: missing RBAC guards, hardcoded credentials, unvalidated input, incorrect datetime comparisons
- Declare done only after the full loop passes — not after tests alone

## Why

Partial completion creates technical debt that compounds. The "last 20%" (updating docs,
indexes, specs) is what makes work findable and maintainable by the next person — or the next
AI session.
