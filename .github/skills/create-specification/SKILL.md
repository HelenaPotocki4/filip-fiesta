---
name: create-specification
description: |
  Create a feature specification following the project's spec template in
  docs/specs/pending/. Use when asked to write a spec, plan a feature,
  or document requirements for a new capability.
---

# Creating Feature Specifications

When asked to create a specification for a new feature or update, follow this process precisely.

## Before You Start

1. Read `docs/specs/pending/_SPEC_TEMPLATE.md` — the required spec format
2. Read `docs/specs/pending/INDEX.md` — check no duplicate spec exists
3. Check `docs/specs/pending/README.md` — understand the workflow

## Spec Filename Rules

Filenames MUST follow `FEATURE_NAME_SPEC.md` or `UPDATE_NAME_SPEC.md`:
- **Uppercase only**: `A-Z`, `0-9`, underscores `_`, ending in `.md`
- ✅ `FEATURE_USER_AUTHENTICATION_SPEC.md`
- ✅ `UPDATE_COPILOT_INSTRUCTIONS_SPEC.md`
- ❌ `feature-name-spec.md` (lowercase + hyphens fail automation)

## Required Spec Sections

Every spec must have ALL of these sections:

```markdown
# Feature: [Name]
**Status**: Planned
**Priority**: High / Medium / Low
**Estimated Effort**: [X hours total]
**Created**: YYYY-MM-DD

## Overview
[Problem statement — what pain point does this solve?]

## Current State
[What exists today? What is the gap?]

## Functional Requirements
- REQ-1: ...
- REQ-2: ...

## Non-Functional Requirements
- Performance: ...
- Security: ...

## User Flows
[Step-by-step user interactions]

## Database Changes
[Schema additions, migrations, or "No database changes required"]

## Implementation Phases
### Phase 1: [Name] (~X hours)
- Task 1
- Task 2

### Phase 2: [Name] (~X hours)
- Task 1

## Testing Checklist
- [ ] Unit test: [scenario]
- [ ] Integration test: [scenario]
- [ ] Edge case: [scenario]

## Acceptance Criteria
- [ ] [Observable, verifiable outcome]

## Dependencies
- [Other spec or feature this requires, or "None"]
```

## After Creating the Spec

1. Add a row to `docs/specs/pending/INDEX.md` under the correct priority section
2. Set Status to `Planned`
3. Commit to a `spec/feature-name` branch — NEVER to main

## Size Guidelines

- If the spec exceeds 300 lines, create it incrementally: write the header + overview first,
  then append remaining sections one by one. 300 lines is the **safe action threshold** —
  single write operations larger than ~500 lines risk timeouts. Starting chunking at 300 lines
  gives a comfortable safety margin.

  Example chunking plan for a large spec:
  - **Chunk 1** (lines 1–80): Header, Overview, Current State
  - **Chunk 2** (lines 81–180): Functional + Non-Functional Requirements
  - **Chunk 3** (lines 181–280): User Flows, Database Changes
  - **Chunk 4** (lines 281–end): Implementation Phases, Testing, Acceptance Criteria

- Announce the plan: "Creating in X chunks: [list sections]"
