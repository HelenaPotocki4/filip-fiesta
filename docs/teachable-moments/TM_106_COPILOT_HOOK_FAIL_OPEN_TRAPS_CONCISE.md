# TM #106 — Two Silent Fail-Open Traps in Copilot CLI preToolUse Hooks (Concise)

**What happened**: A merged secrets-scanning `preToolUse` hook was proven to load successfully at
session start yet never actually block a write containing a secret. Bug #1: the hook JSON's
`powershell`/`bash` field held a bare script path; under `-Command`, a bare relative path is a
silent no-op that exits 0 with empty stdout — which reads as "no decision" — so the hook
approved every write. Bug #2: after fixing invocation, the deny path emitted correct
`permissionDecision` JSON but then `exit 1`, which the CLI treats as a **crash** (fail-closed
deny with a generic "hook errored" message, stdout discarded) rather than the deny channel.

**Root cause**: both bugs share a shape — a hook that *appears* to run (no visible error) while
its actual decision signal is lost. The `powershell`/`bash` field is a full command string, not a
script path (a bare path silently no-ops). The real decision contract is **exit 0 + stdout
`permissionDecision` JSON**; non-zero exit is the crash channel, not the deny channel.

**Prevention**: always use explicit invocation (`powershell -NoProfile -File "<path>"`,
`bash "<path>"`), never a bare path. Deny by emitting JSON on stdout and `exit 0` — reserve
non-zero exit for genuine crashes. Always test the actual blocking path (a payload that should
be denied), not just "does my session still work."

**Full version**: `docs/articles/teachable-moments/TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md`
