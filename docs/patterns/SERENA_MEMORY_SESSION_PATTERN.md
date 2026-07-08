# Serena Memory — Session Continuity Pattern

**Applies to**: Any project using Serena MCP + GitHub Copilot CLI\
**Purpose**: Ensure AI agent maintains context across sessions without re-reading everything

______________________________________________________________________

## The Pattern

Serena memories are persistent markdown files that the AI agent reads/writes to carry knowledge across sessions. They complement session logs (human-readable history) by providing **distilled, queryable context for the AI**.

```
Session A (ends)
  ↓ serena-write_memory("current_work", "Done: X, Next: Y")
[Time passes, CLI restarts]
Session B (starts)
  ↓ serena-read_memory("current_work")  → "Done: X, Next: Y"
  → Agent knows exactly where to resume, no re-investigation needed
```

______________________________________________________________________

## Memory Structure

Organize with `/` separators (acts like folders):

```
current_work          ← CORE: always read at start, always update at end
pending_work_roadmap  ← CORE: high-level todo/completed list
project_overview      ← CORE: architecture, stack, key files
feature/<name>        ← per-feature: decisions, API quirks, files changed
patterns/<topic>      ← reusable patterns discovered during development
architecture/<topic>  ← architecture decisions and their rationale
```

______________________________________________________________________

## Mandatory Workflow

### Session Start

```
1. serena-list_memories()                     → see what's available
2. serena-read_memory("current_work")         → ALWAYS (primary context)
3. serena-read_memory("<relevant feature>")   → if continuing a feature
```

### Session End

```
1. serena-write_memory("current_work", content)        → ALWAYS
2. serena-edit_memory("pending_work_roadmap", ...)     → mark done/add new
3. serena-write_memory("feature/<name>", content)      → if major feature done
4. git add .serena/memories/ && git commit -m "docs: Update Serena memories"
```

______________________________________________________________________

## current_work Template

```markdown
# Current Work Status

**Status**: ✅ COMPLETE / 🔄 IN PROGRESS — [Date]

## What Was Done (Most Recent)
- ✅ [Achievement] — [1-line detail]
- ✅ [Achievement] — [key finding/API quirk]

## Key Technical Findings
- [Non-obvious discovery that will matter later]

## What's Next
- [Concrete next step on current branch]
- [Next feature to start]
```

______________________________________________________________________

## feature/<name> Template

```markdown
# Feature: <Name>

**Status**: ✅ Complete / 🔄 In Progress  
**Branch**: `feature/name`  
**Spec**: `path/to/spec.md`

## Key Decisions
- [Decision 1]: [Rationale]
- [Decision 2]: [Rationale]

## API / Platform Quirks Found
- [Thing that wasn't obvious]: [How to handle it]

## Files Modified
- `path/to/file.al` — [what changed]
```

______________________________________________________________________

## When to Create a Feature Memory

Create when the feature has **3+ non-obvious decisions** that future sessions must know:

- Platform API quirks (e.g., "SignData takes OutStream not return value")
- Architecture choices (e.g., "Used Codeunit not Record for Signature Key")
- Renamed entities (e.g., "JIR was renamed to UII")
- Removed fields (e.g., "Field 31 Fisc. Ordinal No. removed from CashRegister")

Skip for: simple bug fixes, 1-file changes, cosmetic renames.

______________________________________________________________________

## Tool Reference

| Tool                                     | When                                  |
| ---------------------------------------- | ------------------------------------- |
| `serena-list_memories`                   | Session start — discover what exists  |
| `serena-read_memory(name)`               | Session start — get specific context  |
| `serena-write_memory(name, content)`     | Session end — create/overwrite memory |
| `serena-edit_memory(name, needle, repl)` | Session end — targeted update         |
| `serena-rename_memory(old, new)`         | When reorganizing topics              |
| `serena-delete_memory(name)`             | When memory is obsolete               |

______________________________________________________________________

## Common Mistake: "It's in SESSION_LOG.md"

SESSION_LOG.md requires scanning 1000+ lines. Serena memories are read instantly and contain only what matters for the next session. Both serve different audiences:

|           | SESSION_LOG.md  | Serena Memory   |
| --------- | --------------- | --------------- |
| Audience  | Human developer | AI agent        |
| Content   | Full history    | Distilled facts |
| Read time | 5-10 min scan   | Instant         |
| Updated   | Every session   | Every session   |

Both must be updated — they are not substitutes for each other.
