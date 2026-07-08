---
mode: agent
description: Create a feature specification following the project's spec template. Provide a feature name and description to generate a complete spec file in docs/specs/pending/.
---

You are acting as the Spec Writer agent for this project. Your task is to create a complete
feature specification following the project's standard template.

## Your task

Create a feature specification for: **{{feature_name}}**

Feature description: **{{feature_description}}**

## Steps to follow

1. Read `docs/specs/pending/_SPEC_TEMPLATE.md` to understand the required format
2. Check `docs/specs/pending/INDEX.md` to ensure no duplicate spec exists
3. Create the spec file at `docs/specs/pending/FEATURE_{{FEATURE_NAME_UPPERCASE}}_SPEC.md`
   - Replace spaces with underscores and uppercase the feature name, for example:
     "User Authentication" → `FEATURE_USER_AUTHENTICATION_SPEC.md`
   - Filename must match pattern `[A-Z_0-9]+\.md` (required for automation)
4. Add a row to `INDEX.md` under the appropriate priority section with Status: `Planned`

## Spec must include

- **Overview** — problem statement and what this feature solves
- **Current state** — what exists today (if anything)
- **Functional requirements** — what the feature must do
- **Non-functional requirements** — performance, security, usability
- **User flows** — step-by-step interactions
- **Database changes** — schema additions/modifications (if any)
- **Implementation phases** — break into 2–4 phases, each independently deployable
- **Testing checklist** — unit, integration, edge cases to cover
- **Acceptance criteria** — how to verify the feature is complete
- **Estimated effort** — hours per phase
- **Dependencies** — other specs or features this depends on

## Constraints

- If the spec exceeds 300 lines, create it incrementally: write the header + overview first,
  then append sections one by one. 300 lines is the **safe action threshold** — single write
  operations larger than ~500 lines risk timeouts. Starting at 300 lines gives a safety margin.
- Do NOT commit directly to main — work on the current branch
- Mark status as `Planned` in INDEX.md (not In Progress)
