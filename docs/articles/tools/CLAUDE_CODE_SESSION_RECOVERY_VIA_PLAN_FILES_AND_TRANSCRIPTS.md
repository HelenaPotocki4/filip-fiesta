# Claude Code Session Recovery via Plan Files and Raw Transcripts

**Doc Type**: Pattern
**Date Added**: 2026-07-05
**Status**: Active
**Tags**: Claude Code, session recovery, plan file, transcript, jsonl, shutdown, SESSION_LOG, memory

______________________________________________________________________

## Overview

When a user worries that a prior session's work (e.g. a multi-hour design discussion) was
"lost" after a `/shutdown`, `SESSION_LOG.md` is not the only — or most complete — source of
truth. Claude Code persists two other artifacts that retain full fidelity: the plan-mode plan
file and the raw per-session JSONL transcript. Checking these before concluding anything is
lost avoids false alarms and recovers detail `SESSION_LOG.md`'s deliberately-compressed summary
never captured.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

A user asks something like "you're telling me a 3-hour plan is lost?" after a shutdown sequence
seemed not to "register." `SESSION_LOG.md` only holds a short prose summary written by the
agent at shutdown time — it is not the session's full record, and re-reading it cannot answer
questions about implementation-level detail (exact file paths, JSON schemas, line numbers) that
were worked out but summarized away.

### When Does This Problem Occur?

- The user references specifics from a previous session ("what was the idea of it", "what does
  the JSON look like") that a `SESSION_LOG.md` entry only mentions in passing.
- The user expresses concern that a `/shutdown` "didn't register" or that work is "lost,"
  usually because they're looking at the current session/branch and don't see the expected
  artifact yet.
- A plan produced during Plan Mode (`EnterPlanMode`/`ExitPlanMode`) was approved and the session
  ended before every design detail made it into a committed file.

### Impact

Without checking these sources, the agent either (a) incorrectly tells the user detailed design
work is unrecoverable, causing unnecessary alarm, or (b) has to ask the user to re-explain a
design that was already fully worked out, wasting the time the original discussion took.

______________________________________________________________________

## Solution

### Approach

Before concluding anything is lost, check three sources in order of completeness, not just
`SESSION_LOG.md`:

1. **Git evidence** — is the commit pushed to origin? Is there an open PR? (`git log origin/<branch> -1`, `git branch -r --contains <sha>`, `gh pr view`). This proves whether a
   shutdown's commit/push step actually completed, independent of what any doc says.
1. **Plan files** — `~/.claude/plans/*.md` (Windows: `C:\Users\<user>\.claude\plans\`). Plan
   Mode writes the full approved plan text here, including implementation-level detail
   (file:line anchors, schemas, staged rollout steps) that a session summary would compress
   away. These are **not** part of the git repo — they live in the user's Claude Code data
   directory, one file per plan slug.
1. **Raw session transcripts** — `~/.claude/projects/<project-slug>/<session-id>.jsonl`
   (Windows: `C:\Users\<user>\.claude\projects\<project-slug>\`). Every session has a JSONL
   transcript of every message/tool-call. Match it to the session in question by file
   modification time against a known commit timestamp (`git show <sha> --format=%ai`). These
   files are large (can be 10+ MB) — use `Grep` for targeted keywords first, then `Read` with a
   narrow `offset`/`limit` on the matched line(s); reading the whole file or wide line ranges
   will exceed context-window token limits.

### Implementation Steps

1. **Establish git ground truth first.** Run `git status`, `git log --oneline -5`, and check
   whether the relevant commit is on `origin/<branch>` and whether a PR exists
   (`gh pr view <n> --json state,mergeable`). This alone often resolves "is it lost" — a pushed
   commit + open PR means nothing is lost regardless of what any doc summary says.
1. **If more design detail is needed than `SESSION_LOG.md` gives**, list
   `~/.claude/projects/<project-slug>/` and find the `.jsonl` file whose modification time
   matches the session in question (compare against `git show <sha> --format=%ai` or the
   `SESSION_LOG.md` entry's stated time range).
1. **Grep the transcript for keywords** relevant to the design (feature name, file names
   mentioned in the summary) with `output_mode: content` — expect long lines to be
   omitted/truncated in Grep's own output; note the matching line numbers.
1. **Read the specific matched line** with `Read` using `offset: <line>` and `limit: 1` (or a
   very small range) — a single JSONL line can itself be tens of thousands of tokens if it
   contains a large tool call (e.g. a `Write` with a full file's content), so widen `limit`
   cautiously.
1. **Look for a `Write` tool call to `~/.claude/plans/*.md`** in the matched region — Plan Mode
   sessions write their approved plan there, and that file (not just the transcript line) may
   still exist standalone and be easier to read directly. Check with `ls`/`find` before assuming
   you need to reconstruct the plan from the transcript JSON.

### Key Points

- **`SESSION_LOG.md` is a lossy summary, not the record.** It is written by the agent, at
  shutdown, in prose, deliberately compressed. Never treat its absence of detail as evidence the
  detail doesn't exist elsewhere.
- **Plan files persist independently of git.** They live in the user's local Claude Code data
  directory (`~/.claude/plans/`), not the repo — they survive branch switches, aren't committed,
  and aren't visible to `git status`.
- **A new conversation is not the same as lost work.** A `/shutdown` in a prior session and a
  fresh `/initialize` in a new one are different processes; "nothing changed in this
  conversation" (no new Edit/Write calls, identical `git status`) does not mean the prior
  session's shutdown failed — check the prior session's own commit/push evidence, not the
  current session's activity.

______________________________________________________________________

## Examples

### Example 1: Recovering a plan's implementation detail from the transcript

**Context**: User asks "what was the idea of it?" about a feature only summarized in one
paragraph of `SESSION_LOG.md`. Full design (JSON schema, hook script requirements, staged
rollout) was needed.

```bash
# 1. Find the transcript matching the commit's timestamp
git show af48ff8 --format=%ai -s
ls -la "$HOME/.claude/projects/<project-slug>/" | grep -i "05:14\|05:1"

# 2. Grep the matched transcript for the feature's keywords
# (via the Grep tool, not shell grep, on the .jsonl path)
# pattern: "tool-map.example.json|UserPromptSubmit|Core stage"

# 3. Read only the matched line, narrowly
# (via the Read tool) offset: 8224, limit: 1
```

**Explanation**: The commit timestamp narrows which of many `.jsonl` files (one per session,
potentially dozens in the projects directory) is the right one. Grep first avoids attempting to
read a 17 MB file whole. Reading a single matched line at a time avoids the "file content
exceeds maximum allowed tokens" error a wide `offset`/`limit` range produces on JSONL, since
tool-call payloads (e.g. an entire file written via `Write`) can make a single line enormous.

______________________________________________________________________

## When to Use

### When to Apply This Knowledge

- ✅ **Use when**: the user references specific implementation detail from a prior session that
  isn't in `SESSION_LOG.md`.
- ✅ **Use when**: the user expresses concern that work from a prior session is "lost" or a
  shutdown "didn't register."
- ✅ **Use when**: resuming or formalizing a Plan Mode design into a committed spec after the
  originating session ended.

### When NOT to Apply This Knowledge

- ❌ **Don't use when**: the question is answerable from `SESSION_LOG.md` alone — don't reach
  for raw transcripts as a first resort when the summary already has the answer.
- ❌ **Don't use when**: reading the whole transcript file at once — it will exceed the
  read-tool's token ceiling; always Grep first, then Read narrowly.

______________________________________________________________________

## Prerequisites

### Required Knowledge

- Where Claude Code stores per-project data (`~/.claude/projects/<slug>/`, `~/.claude/plans/`).
- Basic `git log`/`git show`/`gh pr view` usage for establishing ground truth.

### Required Tools/Libraries

- Grep and Read tools (or equivalent CLI `rg`/targeted file reads) with offset/limit support.
- `git`, `gh` CLI.

### Environment Requirements

- Access to the local filesystem path under the user's home directory where Claude Code stores
  session data (path differs by OS; Windows shown above).

______________________________________________________________________

## Related Knowledge

### Related Articles

- `docs/articles/teachable-moments/TM_85_STALE_PLAN_REEXECUTION_RISK.md` — the inverse risk:
  treating an old plan file as still-actionable when it's already been implemented. This article
  is about recovering detail from a plan/transcript; TM #85 is about not blindly re-executing one.

### See Also

- Plan Mode (`EnterPlanMode`/`ExitPlanMode`) plan-file persistence behavior.
- `.claude/rules/compaction_stop.md` — a related but distinct persistence concern (paused-task
  state surviving `/compact`), not session-transcript recovery.

______________________________________________________________________

## References

### Documentation

- Claude Code CLI session/transcript storage conventions (per-project `.jsonl` files under
  `~/.claude/projects/`).

______________________________________________________________________

## Version History

| Date       | Version | Changes          | Author            |
| ---------- | ------- | ---------------- | ----------------- |
| 2026-07-05 | 1.0     | Initial creation | Claude (Sonnet 5) |

______________________________________________________________________

## Notes

Surfaced during a session where the user asked about a tool-routing-map design from a prior
3-hour session. `SESSION_LOG.md` had only a paragraph-level summary; the full design (staged
rollout, exact file paths, JSON schema, hook fail-open requirements) was recovered intact from
the session's plan file (`~/.claude/plans/synchronous-finding-blanket.md`) and cross-referenced
against the raw transcript. Nothing was actually lost — the concern arose from conflating "not
visible in this new conversation" with "gone."
