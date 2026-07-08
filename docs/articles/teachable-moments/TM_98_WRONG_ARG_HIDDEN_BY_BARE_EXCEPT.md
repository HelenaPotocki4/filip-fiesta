# TM #98 — Wrong-Arg TypeError Hidden by Bare `except Exception` in Worker Loop

**Doc Type**: Teachable Moment
**Tags**: Debugging, Error Handling, Python, Bare Except, Silent Failure, Static Analysis, Reviewer Workflow, Code Review
**Date Added**: 2026-06-29

______________________________________________________________________

## What Happened

`_smart_reformat_all_worker` in `server.py` contained this call:

```python
_check_and_save_quality(row["id"], reformatted)
reformatted_count += 1
```

The function signature is:

```python
def _check_and_save_quality(row: dict) -> dict | None:
```

It takes **one** argument — a dict. The call passed two positional arguments (`int`, `str`).

Every reformatted article hit `TypeError: _check_and_save_quality() takes 1 positional argument but 2 were given`. The surrounding `except Exception` caught it, logged "write failed", and continued. The `reformatted_count += 1` line was never reached.

**Effect:**

- `_SMART_REFORMAT_PROGRESS["changed"]` was always 0
- Quality scores were never recalculated after batch reformat
- The UI completion message "N of M articles changed" was always "0 of M"
- No visible error — the batch appeared to run successfully

______________________________________________________________________

## Why Tests Didn't Catch It

There are no unit tests for `_smart_reformat_all_worker`. The code ran, files were reformatted and written to disk, the DB content was updated — the only failure was the quality recalculation and the counter. Both are silent by design when hidden inside a bare `except`.

______________________________________________________________________

## Why the Reviewer Caught It

The multi-agent workflow reviewer read the function signature of `_check_and_save_quality` and compared it to the call site. It flagged the arity mismatch as a CONFIRMED bug. This is a static analysis task — it doesn't require running the code, just reading two parts of the codebase simultaneously.

______________________________________________________________________

## Fix

Fetch the full document row from the DB after writing the reformatted content, then pass it as a dict:

```python
try:
    Path(row["filepath"]).write_text(reformatted, encoding="utf-8")
    with _conn(load_vec=False) as conn2:
        conn2.execute(
            "UPDATE documents SET content = ? WHERE id = ?",
            (reformatted, row["id"]),
        )
        full_row = conn2.execute(
            "SELECT * FROM documents WHERE id = ?", (row["id"],)
        ).fetchone()
    if full_row:
        _check_and_save_quality(dict(full_row))
    reformatted_count += 1
except Exception as exc:
    _logger.warning(f"smart-reformat-all: write failed '{row['filepath']}': {exc}")
```

______________________________________________________________________

## Companion Bug: `finally` Ordering Zeroed Results

The same worker had a `finally` block:

```python
finally:
    _SMART_REFORMAT_PROGRESS.update({"current": 0, "total": 0})
    with _smart_reformat_lock:
        _SMART_REFORMAT_RUNNING = False
```

`total` was zeroed before `RUNNING` was set to `False`. The UI completion poll saw `running=False, total=0` and displayed "no articles below threshold" for every completed run — even runs that changed hundreds of articles.

Fix: only reset `current` in `finally`; preserve `total` and `changed` for the completion poll.

```python
finally:
    _SMART_REFORMAT_PROGRESS["current"] = 0
    with _smart_reformat_lock:
        _SMART_REFORMAT_RUNNING = False
```

______________________________________________________________________

## General Pattern

**Bare `except Exception` in worker loops is a bug incubator.** Any wrong-arg call, attribute error, or type mismatch is silently swallowed. The function appears to succeed, counters are not updated, and there is no log entry unless logging is explicitly added to the except block.

Phase 3 of the Python improvement plan replaced 11 such bare except blocks with explicit logging — this is exactly the scenario that justifies that work. A bug that would have been a noisy `TypeError` in the logs became an invisible silent failure.

**Reviewer value**: Static arity checks (does the call match the signature?) are exactly what the reviewer workflow is good at. No test infrastructure needed — just reading two parts of the codebase simultaneously.

______________________________________________________________________

## Source

Session 2026-06-29 — Smart Reformat All bugfix (PR #361). Reviewer workflow finding #1 (CONFIRMED, CRITICAL).
