# TM #105 — A "Fail Open on Crash" Fix Also Swallowed Every Deliberate Deny (Concise)

**What happened**: Fixing a Copilot hook (`check-secrets.sh`) that failed closed (denied
everything) when `python3` was missing, the fix added `|| RESULT=""` on the command substitution
to fail open instead. An independent reviewer pass proved this also fails open on a **genuine
secret detection** — `sys.exit(1)` after a deliberate deny is a non-zero exit too, indistinguishable
from a crash by exit code alone. The scanner silently allowed a payload containing
`password=supersecret123` through.

**Root cause**: one signal (exit code) was used to answer two different questions — "did the
tool fail to run?" vs. "did the tool run and report a deny?" — and a broad `||` fallback caught
both, silencing the one that needed to propagate.

**Prevention**: when adding a fail-open fallback for a crash case, ask what else shares that same
signal. If a legitimate failure path (a real deny, a validation rejection) produces the same
exit code/exception as the crash, the fallback will eat both. Check for the crash condition
*before* invoking (`command -v python3 || exit 0`), not by catching a broad range *after* and
hoping to distinguish cause from effect. Always re-test the deliberate-failure path after such a
fix, not just the crash path and the happy path.

**Full version**: `docs/articles/teachable-moments/TM_105_FAIL_OPEN_FIX_SWALLOWED_DELIBERATE_DENIES.md`
