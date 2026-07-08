# TM #38: Multi-App Build Chain Must Be in Delegation Prompts

**Date**: 2026-03-21
**Impact**: Agent stuck 40+ minutes in compilation loop
**Category**: Delegation / Build Chain

## Problem

Delegated Tier 2 implementation to developer-agent. Agent created main app code (compiled ✅), then created test files. Test app compilation failed because agent didn't copy the fresh main `.app` to `Be-Terna Retail.Test\.alpackages`. Agent tried to "fix" the test code instead of the build chain → infinite loop.

## Root Cause

Multi-app AL projects have a **build dependency chain**: test app depends on main app symbols. After main app changes, the compiled `.app` must be copied to the test app's `.alpackages` before test compilation. This step was:

1. Not in the delegation prompt
1. Not in the al-compile skill (at the time)
1. Only in a repository memory that agents don't automatically read

## Solution

1. **Updated al-compile skill** — Added explicit 3-step build chain (compile main → copy .app → compile test)
1. **Delegation prompts** — Must include build chain instructions when delegating work that spans main + test apps

## Pattern

```
❌ WRONG delegation prompt:
"Implement these features and write tests. Compile both apps."

✅ CORRECT delegation prompt:
"Implement these features and write tests.
Build chain: After compiling main app, copy the output .app file to
Be-Terna Retail.Test\.alpackages\ BEFORE compiling test app.
Test app needs fresh main app symbols to resolve references."
```

## Prevention Checklist

When delegating work that touches BOTH main and test app:

- [ ] Include build chain steps in prompt
- [ ] Mention the `.app` copy requirement explicitly
- [ ] Reference al-compile skill if agent has access

## DO / DON'T

✅ **DO:** Include multi-app build chain in every delegation that creates new objects
✅ **DO:** Explain WHY (test app needs fresh symbols from main app)
✅ **DO:** Give exact copy command in delegation prompt

❌ **DON'T:** Assume agents know about multi-project dependencies
❌ **DON'T:** Let agents "fix" test code when the real issue is stale symbols
❌ **DON'T:** Skip build chain even if "it compiled last time"
