# Guardrail: Session Summary ≠ Current State

**Category**: Bug Fix / Anti-Pattern\
**Doc Type**: Knowledge
**Severity**: High\
**Applies To**: All sessions, especially after context compaction or `/compact`

______________________________________________________________________

## Problem

After context compaction or across sessions, agents receive summaries of prior work. These summaries describe what was true *at the time of compaction* — **not necessarily now**.

An agent that trusts summary statements as current truth will assert stale state without verifying. This is a hallucination — confident, plausible, and wrong.

### Trigger phrases (danger signals)

If you hear yourself saying any of these **without having run a fresh tool call**, stop:

- "the file still has..."
- "it should still be..."
- "as we left it last session..."
- "based on the summary, the code currently..."
- "from prior context, X is set to..."
- "it was X last session, so it's still X"
- "the branch is still on commit..."
- "the PR is still open..."

______________________________________________________________________

## Rule

> **Never assert current file, code, config, git, or PR state based solely on session summary or checkpoint data.**

| Source                                                    | What it proves                        |
| --------------------------------------------------------- | ------------------------------------- |
| Session summary / checkpoint                              | What was true *at time of compaction* |
| Fresh tool call (`view`, `grep`, `git status`, `git log`) | What is true **right now**            |

______________________________________________________________________

## Required Behavior

Before asserting ANY current state claim:

1. Run a fresh tool call to verify
1. Base the assertion on the tool result — not on what the summary says

### Examples

**Wrong** (trusting summary without verification):

> "Based on last session, the branch `docs/user-manual-and-tech-spec` is still on commit `9744e55`."

**Right** (fresh verification):

```powershell
git log --oneline -1
# → 9744e55 docs: add user manual and tech spec
```

Now the assertion is grounded.

______________________________________________________________________

## Exception: Historical claims are fine

Summary data is reliable for describing *past events*, not *current state*.

- ✅ `"We created file X in session 10"` — historical fact, OK from summary
- ✅ `"PR #8 was opened last session"` — past event, OK from summary
- ❌ `"PR #8 is currently open"` — current state, must verify with `gh pr view 8`
- ❌ `"File X currently contains Y"` — current state, must verify with `view`

______________________________________________________________________

## Why This Matters

- Session summaries are compressed snapshots — a file may have been edited between sessions or even between turns
- This is the **weakest link** in hallucination prevention because the information feels authoritative (it came from a prior session)
- The existing `NO_HALLUCINATION_VERIFY_BEFORE_STATING.md` guardrail covers the general case; this doc covers the specific failure mode of trusting compressed session history

______________________________________________________________________

## Incident That Prompted This

The user correctly identified that the agent was asserting PR status, branch state, and commit hashes from the session summary without re-running `git status` or `gh pr view`. The claims were accurate by coincidence — but not by verification. That coincidence is not a guardrail.

______________________________________________________________________

## Related Guardrails

- `NO_HALLUCINATION_VERIFY_BEFORE_STATING.md` — never assert file state without checking
- `NEVER_ASSUME_CLI_FLAGS_EXIST.md` — verify CLI flags/script params before use
- `MANDATORY_READ_BEFORE_STARTING.md` — initialize checklist forces fresh git + file reads at session start
