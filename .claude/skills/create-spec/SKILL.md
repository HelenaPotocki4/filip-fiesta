---
description: Create a feature specification following project conventions
allowed-tools: Read Write Edit Glob Grep
model: sonnet
effort: high
argument-hint: <feature-name>
arguments: [feature_name]
---

# Create Specification

Create a specification for: **$feature_name**

## Pre-Check
1. Verify no existing spec in `docs/specs/pending/`:
   !`ls docs/specs/pending/ | grep -i "$feature_name" || echo "No existing spec found"`

2. Read current INDEX.md for context:
   !`cat docs/specs/pending/INDEX.md | head -40`

## Specification Template

Create the spec file at `docs/specs/pending/FEATURE_${feature_name}_SPEC.md`:

### Required Sections:
1. **Header** — Title, date, author, status
2. **Overview** — Problem statement, goals, non-goals
3. **Requirements** — Functional and non-functional
4. **Technical Design** — Architecture, data model, API design
5. **User Interface** — Wireframes/mockups description (if applicable)
6. **Testing Strategy** — Unit, integration, e2e test scenarios
7. **Implementation Plan** — Phases, dependencies, effort estimates
8. **Open Questions** — Unresolved decisions

## Rules
- Filename MUST match: `FEATURE_[A-Z_0-9]+_SPEC.md`
- Use chunked creation if >300 lines (max 200-300 lines per edit)
- Update `INDEX.md` with the new entry after creation
- Include concrete acceptance criteria (testable, measurable)

## After Creation
- Report the spec filename and size
- Summarize key decisions and open questions
- Suggest next steps (implementation branch, agent delegation)
