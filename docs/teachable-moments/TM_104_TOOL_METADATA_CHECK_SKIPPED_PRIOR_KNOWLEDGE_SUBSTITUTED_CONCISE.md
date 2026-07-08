# TM #104 — Tool-Metadata Check Skipped Entirely — Prior Knowledge Substituted for the Look-Up Step (Concise)

**What happened**: While researching and documenting the Knowledge MCP server's own 10 tools
(from reading `server.py` directly), the agent never called `ToolSearch` to load any
`mcp__knowledge__*` tool's schema, and never invoked one — despite the tool names having
appeared once earlier in the same session. Asked directly whether metadata was read and skipped,
or never checked at all, the honest answer was the latter.

**Root cause**: prior subject-matter knowledge (from reading source code) silently substituted
for the tool-selection check itself — "I already know what this returns" was treated as
equivalent to "I considered whether calling this tool was the right move." Distinct from and one
layer behind TM #103 (fit judged, not invoked) — here the fit-judgment step never ran at all.

**Can a CLAUDE.md text fix close this?** Honestly, unlikely alone — `task_assessment.md` has
already been revised five times (TM #79, #81, #87, #97, #103) for this same failure category,
and this instance recurred in the same session as the latest revision. A hard mechanical gate
also doesn't cleanly fit, since much of this session's `Grep`/`Read` use on source code was
legitimately correct (those files aren't KB-indexed) — the actual gap is a semantic judgment call
a hook can't make.

**Fix applied**: `task_assessment.md` + its Copilot mirror amended with an explicit carve-out —
prior knowledge of a tool's likely output doesn't exempt the check. Flagged as unverified, not
guaranteed, given the prior-revision track record. A stronger mechanical fix (e.g. a nudge hook)
remains an open question, not implemented here.

**Full version**: `docs/articles/teachable-moments/TM_104_TOOL_METADATA_CHECK_SKIPPED_PRIOR_KNOWLEDGE_SUBSTITUTED.md`
