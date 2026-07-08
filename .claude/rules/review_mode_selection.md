# Review Mode Selection Rule

## Mode Definitions

- **Workflow review** — invoke the multi-agent code-review pipeline via the Workflow tool
- **Inline review** — read the diff in the current session and apply the review checklist
  without spawning sub-agents
- **Quick check** — verify a specific factual claim; no checklist, no sub-agents

## Implicit vs Explicit Review Requests

**Implicit** — any natural-language phrase: "run a reviewer", "review the changes", "check the
PR", "review this". Route by PR content using the decision table below.

**Explicit** — the user types `/review` as a command. This invokes the bundled `code-review`
skill, which always runs the workflow pipeline regardless of PR content.

**Do NOT invoke the `/review` skill on implicit requests.** Assess the PR content and route
using the decision table.

## Ground-Truth Check (fires before any file reads)

Before reading any files for a review, establish what actually changed:

```bash
git diff origin/main...HEAD --stat
```

Read ONLY the files listed there — not files from memory of earlier session work.
In long sessions, context drift causes agents to read files from a previous phase rather than
the current branch diff. This check is mandatory regardless of what was worked on earlier.

## Decision Table

| Condition | Mode |
|-----------|------|
| Implicit request — pure-doc PR (only .md, config, static files) | Inline review |
| Implicit request — code PR (any source file changed) | Workflow review |
| User says "inline", "review the diff", "look at the diff" | Inline (overrides content check) |
| User types `/review` as a command (explicit skill invocation) | Bundled skill — workflow pipeline |
| Quick factual check ("is X correct") | Quick check — no review mode |

## Pure-Doc Definition

A PR is pure-doc when ALL changed files match one or more of:

- `.md` files (articles, TMs, specs, READMEs, CLAUDE.md, SESSION_LOG.md, etc.)
- Version files (AI_INIT.md, AI_UPDATE.md, TEMPLATE_CHANGELOG.md)
- Static config: `.json`, `.yml`, `.yaml`, `.toml` with no executable logic

Any `.al`, `.cs`, `.py`, `.ts`, `.js`, `.go`, `.ps1`, or other source file → code PR.

## When Ambiguous

If the PR type is ambiguous, ask before defaulting to workflow:

> "This looks like a doc-only PR — inline review or full workflow?"

Do NOT default to workflow "to be safe." Security, correctness, and testing checklist categories
produce no meaningful signal on documentation-only changes, and the multi-agent pipeline adds
significant cost with no benefit for pure-doc PRs.

## Model Tier for Independent Review Passes

Independent review passes — especially reviews of self-diagnostic work, where a model is
assessing its own failure mode — run on a higher model tier than the work being reviewed.
A same-tier self-review risks a correlated blind spot: the model that produced the diagnosis
and the model checking it share the same failure mode. This is why the `reviewer` agent
defaults to `opus` (see `CLAUDE.md` Available Agents) rather than matching the `sonnet` tier
used for implementation work.

This applies to agent-spawned reviews (the `reviewer` agent, or a review workflow) — it does
not change PR-content routing (workflow vs. inline, above), and it does not apply to inline
reviews run by the current session's own model, which has no separate model tier to select.

## Source

TM #84 — 2026-06-26. Triggered by PR #317 incident: workflow review invoked for a pure-doc PR
(new TM article + INDEX + version files) when the user said "run a last review."
2026-06-27 — implicit/explicit distinction added after "run a reviewer on changes" triggered the
`/review` skill (workflow) on a pure-doc PR; the skill fires only on explicit `/review` command.
2026-06-28 (TM #94) — ground-truth diff check added after agent read wrong files during review
(read earlier-session files instead of current branch diff).
2026-07-06 — Model-tier guidance added: an Opus adversarial review caught a load-bearing
factual error (hooks CAN read conversation history via transcript_path) that a same-tier
Sonnet self-review missed. `reviewer` agent's `model:` changed from `sonnet` to `opus`.
Copilot equivalent: `.github/instructions/review-mode-selection.instructions.md`
