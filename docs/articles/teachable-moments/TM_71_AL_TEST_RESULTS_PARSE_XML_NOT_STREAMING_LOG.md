# TM #71: Parse the XUnit XML — Never Trust Streaming Test Output for Pass/Fail Verdict

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, Testing, BcContainerHelper, Run-TestsInBcContainer, XUnit, Streaming Output, Verification
**Date Added**: 2026-06-14

______________________________________________________________________

## What Happened

An agent ran `Run-TestsInBcContainer` against a BC container, observed the streaming
output during execution, and reported "no failures observed." The prior agent's
output was cut before the run completed. The actual XUnit XML contained 6 failures
out of 355 tests.

## Root Cause

`Run-TestsInBcContainer` streams test results line by line as each codeunit completes.
If the session ends, context is compacted, or output is truncated, the agent sees only
the first N codeunits — all of which may have passed — and concludes the full run passed.

The XUnit XML file is written **only when the full run completes**. It contains the
authoritative pass/fail verdict with structured data (counts, failure messages, timings).

## Fix: Parse the XUnit XML, Not the Streaming Log

**After any AL test run: read the XUnit XML file, not the streaming log.**

```python
import xml.etree.ElementTree as ET
tree = ET.parse(r'C:\ProgramData\BcContainerHelper\Extensions\<container>\my\results.xml')
root = tree.getroot()
total = passed = failed = 0
for asm in root.findall('assembly'):
    total  += int(asm.get('total', 0))
    passed += int(asm.get('passed', 0))
    failed += int(asm.get('failed', 0))
print(f'TOTAL: {total}  PASSED: {passed}  FAILED: {failed}')
for asm in root.findall('assembly'):
    for col in asm.findall('collection'):
        for test in col.findall('test'):
            if test.get('result') != 'Pass':
                msg = test.find('failure/message')
                print(f'FAIL: {test.get("name")}')
                if msg is not None: print(f'  {msg.text[:200]}')
```

## Signals That the Run Was Incomplete

- Streaming output ends mid-codeunit or the last line is not a summary
- `-returnTrueIfAllPassed` return value was not captured / not checked
- XUnit XML file does not exist (run was interrupted before completion)
- Agent says "no failures observed" but only listed the first 3–4 codeunits

## What the 6 Failures Were (for context)

All were **missing test data**, not code defects:

- CU 90949 (Retail Audit Log) — missing Inventory Posting Setup + Unit of Measure
- CU 90956 (Quote Expiry) — `Quote Nos.` not set in Retail Setup; `Gen. Prod. Posting Group GU00000004` missing

These are environment/setup gaps, not regressions. The distinction matters before filing bugs.

## Related

- `docs/articles/al/AL_TEST_PATTERNS_FROM_MICROSOFT.md`
- `docs/articles/al/AL_ALCOPS_COMPILATION_RULES.md`

## Source

Session 2026-06-14 — AL test run for template v2.15.1. Agent reported pass based on streaming output; XUnit XML revealed 6 failures. Captured as TM #71.
