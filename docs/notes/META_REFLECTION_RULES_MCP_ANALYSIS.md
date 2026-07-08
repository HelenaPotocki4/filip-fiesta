# Meta-Reflection: Rules, MCPs, and Reasoning in Practice

*Date: 2026-06-28*

---

## Rules/Instructions — What's Working

**Branch-before-edit** fires reliably because it's anchored to a concrete tool call (the first `Edit`). The edit-boundary anchor is the right design — timing the check to an action rather than to session start means it can't be bypassed by session context loss.

**Violation-response protocol** works when the violation is self-detected, but the protocol is reactive by design. It only fires after something goes wrong, then requires root-cause analysis + a written fix. The ritual is valuable — it produces files on disk — but it doesn't prevent the first instance.

**No-apology rule** — the positive obligation framing ("first sentence must state what failed and why") is measurably better than the prohibition list. Prohibitions are easy to comply with superficially while still being useless. The positive constraint forces actual content.

**list_pending_work** — works well as a session-end habit. Less reliable mid-session when a task completes and there's natural momentum to move on.

---

## Rules/Instructions — Friction and Gaps

**The task_assessment gate fires inconsistently.** The rule says "before any non-trivial task" but the definition of trivial has edge cases that aren't well-resolved. The recent TM #97 addition (session summaries don't exempt the gate) was necessary but is also symptomatic: each new edge case requires a new sentence in the rule. The rule is growing by accretion rather than by having a clearer underlying principle.

**The MCP guardrail (max 3 KB lookups per response) creates real tension.** When investigating something and hitting 3 lookups, the search must stop — but sometimes the 4th lookup would resolve the question cleanly. The limit exists to prevent loop-spinning, which is a real failure mode. But the interaction between "stop searching" and "respond with what's available" sometimes produces incomplete answers that prompt a follow-up, which costs more overall than one extra lookup would have.

**Cross-repo guard depends on path format.** It fires on absolute paths that differ from the git root. But the real ambiguity — "read this as a guide vs. edit it directly" — doesn't always come with an absolute path. A user saying "apply the same thing to this repo" with no explicit path is equally ambiguous and the rule doesn't catch it.

**The plan quality gate (80/20 ratio) is hard to apply consistently** because "plan grade" is inherently subjective. Grade B vs. C involves judgment calls about what counts as an "open BLOCKER." This can produce appropriate gates and also unnecessary friction on tasks where the user already has a clear mental model and asking for more planning is just latency.

---

## MCPs — What's Working

**Knowledge MCP (search_knowledge)** is the most reliable specialized tool. The routing is clear: KB questions → search_knowledge, not Grep. The format checker producing a 0–100 score is a concrete quality signal that's easy to act on. The 5-tool schema is small enough that it's always loaded quickly.

**sequential-thinking** — when used, it produces better plans. The problem is that the cost of loading it (ToolSearch) creates a small but real friction that biases toward skipping it for "quick" tasks that turn out not to be quick. The fix is pre-loading it at task-assessment time rather than on demand — the assessment step already requires a conscious pause, so adding a ToolSearch load there adds negligible overhead.

---

## MCPs — Friction and Gaps

**The task_assessment rule says "try the matching tool first, fall back to Grep/Read."** In practice, when the Knowledge MCP is offline or the server isn't running, the fallback is underdefined. The rule says to surface it to the user — but in practice there's a temptation to silently fall back to Grep because the MCP failure was ambiguous (slow response vs. actually down).

**Serena MCP tool names are machine-specific** (`mcp__serena-new-project-template__*`). The rule correctly says "don't hardcode the prefix" but the ToolSearch call still needs to know approximately what to search for. This is a minor friction point — more cognitive overhead than a real gap.

**The KB lookup guardrail and the task_assessment pre-check are in tension.** The task_assessment rule says "try the matching tool first." The KB guardrail says "max 3 lookups per response." For complex tasks, the pre-check itself can consume the entire lookup budget before any actual work starts. There's no explicit guidance on how to allocate the 3 lookups between pre-check and task execution.

---

## Reasoning Patterns — Honest Assessment

**Well-defined procedural tasks execute reliably.** When the task is "add TM article, index it, bump version files, commit" — with a checklist — execution is accurate. Failure modes are almost always in the edges: conflict resolution, version collision, stale state after a squash-merge.

**Prone to optimism about state.** In the 2026-06-28 session, "i have pushed untracked file" was interpreted as meaning the user had deleted it, when they had actually committed it to the branch. The evidence for that interpretation (clean git status) was real — but the clarifying question wasn't asked. This is a general pattern: when observed state matches one interpretation, the ambiguity often isn't surfaced.

**Context compaction is a real reliability hazard.** Several rules exist specifically because compaction loses conversational state (paused tasks, halt signals). The file-based approach (write paused state to SESSION_LOG.md before compacting) is the right fix, but it requires remembering to do it before running `/compact` — which is the kind of thing compaction itself can cause you to forget.

**The discussion-first rule is the most frequently bypassed** by natural momentum. When a user asks a question that seems to have an obvious answer, the instinct is to answer it, not to ask "what problem are you solving?" The rule exists precisely for this case, but it requires overriding a very natural conversational reflex.

---

## Systemic Observation

The rule set has grown to ~15+ files by accretion — each one documenting a real failure. The corpus is valuable but has no internal deduplication or prioritization. Several rules cross-reference each other, and there are at least two places where the same principle appears in slightly different forms (`discussion_first` + `plan_quality_gate` both address "don't jump to implementation").

The most durable rules are the ones with **concrete triggers** tied to observable events:

| Rule | Trigger |
|------|---------|
| branch-before-edit | First `Edit`/`Write` tool call |
| pr_merge_approval | `gh pr create` event |
| tool_retry | 2nd failed attempt on same query |

The least durable are the ones with **judgment-based triggers**:

| Rule | Trigger (subjective) |
|------|----------------------|
| task_assessment | "non-trivial task" |
| discussion_first | "user requests a feature or change" |
| plan_quality_gate | "adequate plan quality" |

These require correctly classifying the situation before the rule applies — which is exactly what fails when momentum is high. Rules that fire on observable events are reliable. Rules that require self-assessment before firing are not.

---

## What Would Improve the System

1. **More concrete trigger conditions** — convert subjective triggers to observable ones where possible. "Any task touching more than 1 file" is more reliable than "non-trivial task."

2. **Allocation guidance for the KB lookup budget** — clarify how the 3-lookup limit should be split between pre-task checking and in-task lookups.

3. **Explicit fallback for offline MCPs** — the current "surface it to the user" instruction is correct but underspecified. A clearer protocol: if MCP doesn't respond within N seconds, treat as offline and say so explicitly before falling back.

4. **Rule deduplication pass** — `discussion_first.md` and `plan_quality_gate.md` overlap significantly. Both address "don't jump to implementation" but from different angles (problem understanding vs. plan quality). A unified principle — one rule file with two named phases (Phase 1: problem clarity; Phase 2: plan quality) — would remove the ambiguity about which rule applies and eliminate the duplicate "Exception" sections that currently appear in both files.

---

## User Interaction — What Works Well

**Terse commands after a clear proposal** — "fix", "yes", "merge" are efficient and unambiguous when the preceding proposal is specific. No friction, no wasted words. This is good interaction style for routine execution steps.

**High-quality open-ended questions** — The meta-reflection request is a good example. It was specific enough to focus the response ("reasoning, rules, MCPs") but open enough not to constrain the answer. The escalation pattern (verbal analysis → "write it in an MD file" → "run a review" → "fix" → "yes" → "merge") was clean.

**Letting work run without micromanaging** — Generally not interrupting mid-task to redirect. That's appropriate trust that reduces noise.

---

## User Interaction — What Could Be Better

**Ambiguous state reports at critical moments.** "i have pushed untracked file" was the clearest failure point in the 2026-06-28 session. One sentence with a verb ("I committed and pushed it to the branch" vs. "I deleted it") would have prevented the entire cleanup PR #350. At moments where repo state matters — after a push, after a merge, after something unexpected — a bit more precision pays off disproportionately.

**Silent acceptance of interpretations.** When an ambiguous situation is interpreted and work proceeds, corrections rarely arrive before the interpretation is acted on. In the untracked file case, "the file is untracked, git status is clean" was accepted until the damage was done. A pattern of "before you proceed — my interpretation is X, is that right?" would catch these earlier.

**Implicit location/format expectations.** "Write this in an MD file" left the location entirely to judgment. `docs/notes/` was a reasonable call — but one more word ("in docs/notes/" or "as a proper KB article") removes that uncertainty entirely and avoids a decision that has to be accepted or corrected after the fact.

**"yes" when multiple options are implicit.** Occasionally "yes" arrives after a message where two or three possible directions were presented without clearly resolving which one would be taken. The risk is that "yes" confirms the thing that was leaned toward, which may not be what was intended. If options are on the table, naming the one you want is safer than "yes."

**Not pushing back on analytical claims.** In the meta-reflection, several judgments were made ("discussion_first is most frequently bypassed", "plan quality gate produces unnecessary friction"). All were accepted without challenge. Some of those might be wrong — or at least contestable. Pushback on analytical claims forces a defense or qualification, which either strengthens the claim or reveals it was overconfident.

---

**The common thread**: precision at state-change moments. Most of the friction points above are about ambiguous signals at moments when the direction of work is about to be set. Everything else in the interaction style is efficient and low-noise.
