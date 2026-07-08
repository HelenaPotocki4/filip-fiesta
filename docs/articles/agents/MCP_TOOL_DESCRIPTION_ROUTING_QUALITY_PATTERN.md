# MCP Tool Description Routing Quality Pattern

**Category**: Pattern\
**Doc Type**: Pattern
**Date Added**: 2026-06-06\
**Status**: Active\
**Tags**: MCP, tool-routing, LLM, description-quality, FastMCP

______________________________________________________________________

## When to Use

Apply when designing or auditing MCP tool descriptions for a server with 5+ tools, especially when two or more tools cover overlapping domains and the LLM is routing queries to the wrong tool or falling back to a generic tool.

______________________________________________________________________

## Overview

LLM routing accuracy across MCP tools is almost entirely determined by tool description quality. Generic descriptions yield ~13% routing accuracy; specific, corpus-aware descriptions with negative guidance yield ~43% — a 3× improvement with zero code changes.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

When an MCP server exposes many tools with similar purposes (e.g., multiple `search_*` domain tools), the LLM must choose the right tool from the tool list injected in its context window. Poor descriptions cause the LLM to route queries to the wrong tool or fall back to a generic tool instead of the most relevant one.

### When Does This Problem Occur?

- Any MCP server with 5+ tools where two or more tools cover overlapping domains
- When a `search_*` tool returns no results despite having relevant content (wrong tool selected upstream)
- When a language-specific search tool is ignored in favour of `search_knowledge`

### Impact

- Domain-specific tools never get called — users see generic results
- Hard tag or path filters on the wrong tool return NO_MATCH_FOUND
- Routing ambiguity increases with tool count; accuracy cliff past ~20 tools (arXiv 2505.18135)

______________________________________________________________________

## Solution

### Approach

Rewrite tool descriptions to be specific, corpus-aware, and include negative guidance naming neighbouring tools. The LLM treats tool descriptions as the primary routing signal — they are effectively the tool's system prompt for the routing decision.

### Implementation Steps

1. **Enumerate specific content domains** — list the exact topics the tool covers, not just "search articles about X". Use concrete subtopics (e.g., "async/await, type hints, dataclasses, pytest") instead of vague ("Python programming patterns").

1. **Add a use-when sentence** — explicitly state the trigger condition: "Use when the question is about AL code, Business Central configuration, or Dynamics 365 BC."

1. **Add negative guidance** — name at least one or two neighbouring tools the LLM should use instead for adjacent domains: "For Python or AL questions use the relevant domain tool." "For MAUI mobile/UI questions use search_maui."

1. **Keep descriptions within ~150 words** — longer descriptions dilute the routing signal. The LLM has finite attention; beyond ~150 words the additional detail provides diminishing returns and may hurt accuracy for other tools (attention dilution).

1. **Reduce total tool count** — past ~20 tools, routing accuracy drops sharply regardless of description quality. Consider consolidating similar tools (e.g., 4 language `search_*` → one `search_by_domain(query, domain)` with a domain enum).

### Key Points

- **Description is the docstring**: in FastMCP, `_fn.__doc__ = card_desc` sets the description; whatever is in that string is injected verbatim into the LLM's context window as the tool definition.
- **Routing accuracy benchmark**: generic → 13%, specific with negative guidance → 43% (RAG-MCP paper, arXiv 2505.03275). Maximum observed accuracy for well-described tools in small sets is ~70%.
- **Positional bias**: LLMs prefer tools near the top or bottom of the tool list. Consolidation (fewer tools) is more effective than description tuning alone for large tool sets.
- **Negative guidance prevents bleed**: without it, the LLM may route C# questions to `search_maui` because both are .NET domain. Naming the correct alternative ("use search_csharp_dotnet instead") acts as a redirect instruction.

______________________________________________________________________

## Examples

### Example 1: Before and after — Python card description

**Before (generic, 13% routing accuracy tier):**

```text
"Search Python programming patterns, best practices, and knowledge articles. "
"Use for Python syntax, library usage, async programming, pytest, decorators, type hints, "
"and Pythonic patterns."
```

**After (specific + negative guidance, 43% routing accuracy tier):**

```text
"Search Python programming articles — async/await, type hints, dataclasses, pytest, decorators, "
"context managers, packaging, and Python 3.12–3.16 features. Use for Python syntax, standard library, "
"tooling (pip/venv/uv), or Python-specific patterns. "
"For AL/Business Central, C#, or MAUI questions use the relevant domain tool."
```

**What changed**: specific version range, concrete subtopics, explicit use-when, negative guidance.

### Example 2: Consolidation to reduce tool count

When 4 `search_*` language tools cause routing ambiguity, consolidate into one tool:

```python
async def search_by_domain(query: str, domain: Literal["al_language", "python", "csharp_dotnet", "maui"]) -> str:
    """Search domain-specific KB articles.
    
    domain values:
    - al_language: AL code, Business Central, Dynamics 365 BC
    - python: Python syntax, stdlib, async, pytest, packaging
    - csharp_dotnet: C#, .NET runtime, ASP.NET Core, Entity Framework
    - maui: .NET MAUI, MVVM, Shell navigation, cross-platform UI
    
    Use this tool whenever the question is clearly about one of these language domains.
    For cross-domain or general questions use search_knowledge.
    """
```

The `domain` enum forces the LLM to make an explicit domain decision rather than routing to the wrong tool.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- ✅ **Use when**: building or extending any MCP server with multiple domain-specific search tools
- ✅ **Use when**: a domain tool is consistently ignored or underused despite having relevant content
- ✅ **Use when**: users report that the LLM always calls `search_knowledge` even for domain-specific queries
- ✅ **Use when**: adding a new card/tool to the knowledge-mcp-server

### When NOT to Apply This Knowledge

- ❌ **Don't use when**: the tool set has ≤3 tools — routing ambiguity is low and any description is sufficient
- ❌ **Don't use when**: the tool is purely utility (e.g., `list_instructions`) — routing accuracy is not the concern
- ❌ **Don't use when**: the tool description is already used as a user-facing label in a UI — routing-optimised descriptions are verbose and may not read well as UI labels

______________________________________________________________________

## Prerequisites

### Required Knowledge

- Understanding of FastMCP `mcp.tool()` registration and `__doc__` string usage
- Basic familiarity with how LLM context windows work

### Required Tools/Libraries

- FastMCP (`mcp` package) for `_fn.__doc__` description injection
- No additional dependencies — this is a description-writing pattern, not a code change

______________________________________________________________________

## Related Knowledge

### Related Articles

- `KNOWLEDGE_MCP_SERVER.md` — full usage guide for the knowledge-mcp-server
- `FASTMCP_DASHBOARD_SESSION_AUTH_PATTERN.md` — companion pattern for the FastMCP server architecture

### See Also

- Consolidation into `search_by_domain` — `docs/specs/pending/KNOWLEDGE_MCP_TOPIC_CARD_CONSOLIDATION_SPEC.md`
- RAG-MCP routing paper: arXiv 2505.03275
- MCP tool count accuracy cliff: arXiv 2505.18135

______________________________________________________________________

## References

### External Resources

- arXiv 2505.03275 — RAG-MCP: Routing accuracy benchmark (13% generic → 43% specific with negative guidance)
- arXiv 2505.18135 — MCP tool count and positional bias; accuracy cliff past ~20 tools; hackteam.io: ~72k tokens for 50+ tools

______________________________________________________________________

## Version History

| Date       | Version | Changes                                                   | Author            |
| ---------- | ------- | --------------------------------------------------------- | ----------------- |
| 2026-06-06 | 1.0     | Initial creation — derived from language card fix session | Claude Sonnet 4.6 |

______________________________________________________________________

## Notes

The 13% → 43% figure is from a controlled benchmark (arXiv 2505.03275) on a specific tool set. Real-world gains will vary by tool set size, domain overlap, and model. The pattern directionally holds: specific > generic, negative guidance > none, fewer tools > more tools.
