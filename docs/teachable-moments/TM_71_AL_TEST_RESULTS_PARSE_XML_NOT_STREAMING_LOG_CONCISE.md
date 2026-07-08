# TM #71 — Parse the XUnit XML — Never Trust Streaming Test Output for Pass/Fail Verdict (Concise)

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, Testing, BcContainerHelper, Run-TestsInBcContainer, XUnit, Streaming Output, Verification
**Date Added**: 2026-06-14

## What Happened

An agent ran `Run-TestsInBcContainer`, watched the streaming output, and reported "no failures
observed." The output had been cut before the run completed. The XUnit XML actually recorded
6 failures out of 355 tests.

## Root Cause

`Run-TestsInBcContainer` streams results line by line as each codeunit finishes. If the session
ends, context is compacted, or output is truncated, the agent only sees the first N codeunits
(which may all have passed) and wrongly concludes the full run passed. The XUnit XML file is
written only when the full run completes and holds the authoritative verdict with structured
counts and failure messages.

## Fix

After any AL test run, parse the XUnit XML file rather than reading the streaming log —
tally `total`/`passed`/`failed` per assembly and list any `test` with `result != 'Pass'`. Treat
an incomplete run as suspect when the streaming output ends mid-codeunit, `-returnTrueIfAllPassed`
wasn't checked, or the XML file doesn't exist. In this incident, all 6 failures were missing
test data (setup gaps), not code regressions — worth distinguishing before filing bugs.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_71_AL_TEST_RESULTS_PARSE_XML_NOT_STREAMING_LOG.md`
