# TM #108 — Claude Code `UserPromptSubmit` Hooks: Relative Script Paths Are CWD-Dependent, Use `${CLAUDE_PROJECT_DIR}` (Concise)

**What happened**: Five personal `UserPromptSubmit` hooks, each invoking a PowerShell script via
a relative `-File` path, had been firing successfully earlier in the session. Later in the same
session, every one of them started failing with "the argument '...' to the -File parameter does
not exist" — even though running the same script directly from the project root succeeded.

**Root cause**: the hook subprocess's current working directory is **not guaranteed to be the
project root**. PowerShell resolves a relative `-File` path against whatever cwd the hook was
actually spawned with, which can differ from — or become inconsistent with — the directory the
user launched `claude` from. A hook that works once and then fails later in the same session is
the signature symptom: the path was never anchored to anything guaranteed.

**Fix**: Claude Code sets `CLAUDE_PROJECT_DIR` in every hook subprocess's environment specifically
so hook commands don't have to guess at cwd. Anchor every relative hook path to it —
`powershell -NoProfile -File "${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-x.ps1"` — for every hook
command that references a repo-relative path, not just the one that failed first. Settings
changes don't hot-reload; the fix only takes effect after relaunching `claude`.

**Full version**: `docs/articles/teachable-moments/TM_108_CLAUDE_CODE_HOOK_RELATIVE_PATH_CWD.md`
