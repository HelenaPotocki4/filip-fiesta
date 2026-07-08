# TM #98: Wrong-Arg TypeError Hidden by Bare `except Exception` (June 2026)

**Doc Type**: Teachable Moment
**Tags**: Debugging, Error Handling, Python, Bare Except, Silent Failure, Static Analysis, Reviewer Workflow, Code Review
**Date Added**: 2026-06-29

## What Happened

`_smart_reformat_all_worker` in `server.py` called `_check_and_save_quality(row["id"], reformatted)`
with two positional arguments, but the function signature takes a single `dict`. Every call
raised `TypeError`, which a surrounding bare `except Exception` swallowed and logged as "write
failed." As a result `reformatted_count` was never incremented, quality scores were never
recalculated, and the UI completion message always showed "0 of M articles changed" with no
visible error. A companion bug in the `finally` block zeroed `total` before `RUNNING` was set
to `False`, so the completion poll also misreported "no articles below threshold" even on
runs that changed hundreds of articles.

## Root Cause

No unit tests covered `_smart_reformat_all_worker`; files were still written and DB content
still updated, so the only failure (quality recalculation + counter) was silently absorbed by
the bare `except Exception`. The bug was only caught because the multi-agent reviewer
statically compared the call site's argument count against the function signature.

## Fix

Fetch the full document row from the DB after writing the reformatted content and pass it as
a dict to `_check_and_save_quality(dict(full_row))`, only then increment `reformatted_count`.
In the `finally` block, reset only `current` (not `total`/`changed`) so the completion poll
still reports the real counts:

```python
finally:
    _SMART_REFORMAT_PROGRESS["current"] = 0
    with _smart_reformat_lock:
        _SMART_REFORMAT_RUNNING = False
```

## Links

- Full article: `docs/articles/teachable-moments/TM_98_WRONG_ARG_HIDDEN_BY_BARE_EXCEPT.md`
