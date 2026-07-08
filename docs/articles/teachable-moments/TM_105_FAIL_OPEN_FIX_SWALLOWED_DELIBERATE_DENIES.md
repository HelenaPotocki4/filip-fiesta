# TM #105 — A "Fail Open on Crash" Fix Also Swallowed Every Deliberate Deny

**Doc Type**: Teachable Moment
**Severity**: High
**Date**: 2026-07-06

______________________________________________________________________

## What Happened

While porting a GitHub Copilot CLI `preToolUse` secret-scanning hook (`check-secrets.sh`) from a
downstream project, a genuine bug was found and fixed: the script ran its entire JSON-parse-and-scan
logic under `set -euo pipefail`, so a missing `python3` interpreter would abort the script before any
output was written — which, per the hook's own contract ("non-zero exit = deny"), silently denied
*every* tool call in the session, not just writes.

The fix removed `set -e` and added a `|| RESULT=""` fallback on the command substitution, intending
to make a missing/crashing `python3` fail open (allow) instead of denying everything. This looked
correct, passed a syntax check, and was described in the commit/changelog as fixing the fail-open bug.

An independent reviewer pass caught what the fix actually did: `|| RESULT=""` fires on *any* non-zero
exit from the subshell — and a deliberate deny (`sys.exit(1)` after printing the deny JSON) is also a
non-zero exit. The fallback could not distinguish "python3 is missing" from "python3 correctly found a
secret and said so." Proven empirically by piping a payload containing `password=supersecret123`
through the fixed script: `exit 0`, no output — the secret was silently allowed. The fix for the
fail-open bug had turned the entire scanner into a no-op for every real detection.

## Root Cause

The fix conflated two different questions using one signal (exit code):

1. "Did the interpreter/tooling fail to run at all?" (should fail open)
1. "Did the tooling run successfully and report a deny?" (must fail closed / propagate)

Both produce a non-zero exit status in bash. A `||` fallback keyed on exit code cannot tell them
apart — it will always catch case 2 along with case 1, because `sys.exit(1)` after a deliberate deny
and a missing-interpreter crash are indistinguishable from the calling shell's point of view.

This is the same class of mistake as writing `try { risky() } catch { return default }` where
`risky()` can raise for both "input truly unavailable" and "input was checked and found invalid" —
collapsing both into the same fallback path silences the case that was supposed to be surfaced.

## Why This Is Easy to Miss

The fix was locally correct-*looking*: it directly addressed the named bug (fail-closed on missing
python3), included updated comments describing the intent, and passed `bash -n` and a few manual
smoke tests of the "clean content" and "missing interpreter" paths — which both worked. The one path
that broke (a real secret, with python3 present and working) was never re-tested after the fix,
because the fix was mentally filed as "only touches the missing-interpreter case." Nothing about the
diff looked dangerous; the danger was in what the new fallback *also* caught, not in what it was
written to catch.

## Prevention

When fixing a "fails closed under condition A" bug by adding a broad `|| fallback` / `catch` /
`except`, explicitly ask: **what else produces the same signal (exit code, exception type) that this
fallback is keyed on?** If a deliberate, correct failure path (a real deny, a validation rejection,
an expected error) shares that same signal with the crash case being fixed, the fallback will
swallow both. The fix needs a signal that's specific to the crash case alone — e.g. checking
interpreter availability *before* invoking it (`command -v python3 || exit 0`), rather than
catching a broad exit-code range *after* invoking it and hoping to distinguish causes from effects.

After any fail-open/fail-closed fix, explicitly re-test **the deliberate-failure path** (not just the
crash path and the happy path) — the two are easy to conflate precisely because both "look like an
error" to the code around them.

## Fix Applied

`check-secrets.sh` now gates fail-open on `command -v python3 >/dev/null 2>&1 || exit 0`, checked
*before* the python3 invocation, with no `||` fallback on the invocation itself. Allow/deny is
decided purely by whether `$RESULT` (the captured stdout) is empty or contains JSON — never by the
subshell's exit code. Re-verified empirically: secret content → deny (exit 1, JSON present); clean
content → allow; missing python3 → allow (fails open); a broken python3 that errors to stderr only →
allow (fails open, since nothing reaches stdout).

## Source

Incident: 2026-07-06, Copilot-hooks port session (PR #404, New-Project-Template). Caught by an
independent `reviewer` agent pass — the same author who wrote the buggy fix would not have caught it
without a second set of eyes, since the diff looked complete and locally correct from the inside.

## Related

- Concise version: `docs/teachable-moments/TM_105_FAIL_OPEN_FIX_SWALLOWED_DELIBERATE_DENIES_CONCISE.md`
- `.claude/rules/review_mode_selection.md` §Model Tier for Independent Review Passes — the general
  case for why a second, independent pass catches what the original author's self-review won't
- `.github/hooks/scripts/check-secrets.sh` — the fixed file
