# Plan-as-Spec Persistence Pattern

**Category**: ⭐ Best Practice
**Tags**: Planning, Documentation, Session Management, Spec Files, Persistence, AI Development
**Date Added**: 2026-05-09

______________________________________________________________________

## Problem

When planning multi-phase work (a quality pipeline, a feature ship checklist, a migration sequence), the plan is often written only in:

- The AI session cache (`~/.copilot/session-state/.../plan.md`)
- A temporary scratchpad
- The AI's in-context "memory"

**All of these can be lost.** Session state expires. Context is compacted. The session ends. The next day, or in a new session, the plan is gone — and work must be re-derived from scratch, wasting time and risking missed steps.

______________________________________________________________________

## Solution

**Write every non-trivial plan as a spec file in `docs/specs/pending/`.**

A "plan" is a spec. Treat it as such from the start.

The spec file is:

- Version-controlled (cannot be lost)
- Visible to any developer or AI session that opens the repo
- Searchable and linkable
- Automatically archived when the work completes

______________________________________________________________________

## What Qualifies as "Non-Trivial"

Write a spec file when the plan has **2 or more phases**, or when the work **spans more than one session**.

| Work type                                     | Write spec?     |
| --------------------------------------------- | --------------- |
| Single-step fix (one commit)                  | No — just do it |
| Multi-phase feature implementation            | ✅ Yes          |
| Quality pipeline (review → fix → test → ship) | ✅ Yes          |
| Cross-session refactor                        | ✅ Yes          |
| Branch cleanup + merge + rebuild cycle        | ✅ Yes          |
| One-off bug fix verified immediately          | No              |

**Rule of thumb**: If you would feel anxious losing the plan mid-session, write it as a spec.

______________________________________________________________________

## Spec File Conventions

**Location**: `docs/specs/pending/`

**Filename format**: `ALL_CAPS_WITH_UNDERSCORES_SPEC.md`

- Must match regex `[A-Z_0-9]+\.md` — required for automation
- Examples:
  - `SYNC_FIX_BRANCH_COMPLETION_SPEC.md`
  - `FEATURE_PAYMENT_SPLIT_SPEC.md`
  - `MIGRATION_PHASE_2_3_4_SPEC.md`

**Required sections**:

```markdown
# SPEC: <short title>

**Status**: In Progress / Planned / Complete
**Branch**: <branch name>
**Created**: YYYY-MM-DD

## Problem
[Why this work is needed]

## Phases / Tasks
[Ordered list of what needs to happen, with ✅ / [ ] markers]

## Pass Criteria
[How you know the work is done]
```

______________________________________________________________________

## Lifecycle

1. **Create spec** at the start of planning (before touching code)
1. **Update status markers** as phases complete — `[ ]` → `✅`
1. **Commit the spec** with the branch — it travels with the code
1. **Archive on completion**:
   ```bash
   git mv docs/specs/pending/MY_SPEC.md \
          docs/specs/archive/MY_SPEC_IMPLEMENTED_YYYY-MM-DD.md
   ```
1. **Update `docs/specs/pending/INDEX.md`**: remove from priority list, add to Recently Completed

______________________________________________________________________

## Anti-Patterns to Avoid

| Anti-Pattern                                   | Problem                         | Fix                           |
| ---------------------------------------------- | ------------------------------- | ----------------------------- |
| Plan only in session `plan.md`                 | Lost when session expires       | Move to `docs/specs/pending/` |
| Plan in AI's in-context "memory"               | Lost when context is compacted  | Write it down                 |
| Plan in a chat message                         | Cannot be updated incrementally | Write it in a file            |
| Skipping the spec for "quick" multi-phase work | "Quick" becomes 3 sessions      | Write the spec anyway         |

______________________________________________________________________

## Connection to Other Patterns

- **Session Log** (`SESSION_LOG.md`) — records WHAT was done and current state; spec records WHAT TO DO
- **Archive** (`docs/specs/archive/`) — where specs go after completion
- **Pending Updates Index** (`docs/specs/pending/INDEX.md`) — central catalog; always add your spec here

______________________________________________________________________

## Example

This pattern was established when a multi-phase quality pipeline plan (checkpoint → cleanup → merge → 4× review loop → rebuild → E2E test → PR) existed only in session cache. When the session context was about to be compacted, the plan was at risk. The plan was promoted to `docs/specs/pending/SYNC_FIX_BRANCH_COMPLETION_SPEC.md`, making it permanent.
