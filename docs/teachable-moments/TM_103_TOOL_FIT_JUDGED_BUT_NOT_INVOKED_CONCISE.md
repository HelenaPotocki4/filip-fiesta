# TM #103 — Sequentialthinking Judged as Fitting, Then Silently Replaced by Internal Reasoning (Concise)

**What happened**: An agent reasoned through a multi-step design question using its own
extended thinking instead of invoking `sequentialthinking`, producing a one-sided conclusion.
When asked directly, the agent correctly identified that the tool fit — it just hadn't called
it. The gap only surfaced because the user kept pushing on the lopsided conclusion.

**Root cause**: judging that a tool fits and actually invoking it were treated as
interchangeable. Internal reasoning has no equivalent to the tool's explicit, numbered,
revisable structure — nothing forced a check of "does this survive the counter-case" before the
conclusion was presented as settled. Distinct from TM #81 (not recognizing a tool applies) —
here the agent recognized it correctly and still didn't act on it.

**Rule**: when a complexity trigger fires, invoke `sequentialthinking` as the action itself, not
as a label applied afterward to reasoning that already happened. Being able to name where a
tool *would have* fit is not the same as having used it.

**Fix applied**: added the fit-vs-invocation distinction to `.claude/rules/task_assessment.md`
Trigger 1 (step 4) and its Copilot mirror.

**Full version**: `docs/articles/teachable-moments/TM_103_TOOL_FIT_JUDGED_BUT_NOT_INVOKED.md`
