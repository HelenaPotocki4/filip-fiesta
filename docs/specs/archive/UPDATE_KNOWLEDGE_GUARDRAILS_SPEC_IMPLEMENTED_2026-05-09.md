# Update Knowledge Guardrails - Implementation Specification

**Version**: 1.0  
**Date**: 2026-05-08  
**Status**: Implemented (2026-05-09)  
**Priority**: High  
**Estimated Effort**: 6-9 hours

---

## Implementation Summary (2026-05-09)

- Added explicit verification guardrails to `.github/copilot-instructions.md`.
- Added matching mandatory verification/quality-loop guardrails to:
  - `.github/agents/developer-agent.md`
  - `.github/agents/reviewer-agent.md`
- Fixed `.github/scripts/validate-template-config.py`:
  - repo root now resolves from `.github/scripts/` to git root via `Path(__file__).resolve().parent.parent.parent`
  - placeholder scan now ignores non-configuration fenced code blocks while preserving the primary `yaml` configuration block
- Validation results after implementation:
  - `python .github/scripts/validate-template-config.py` ✅ passes (warnings only for intentionally unused placeholders)
  - `python .github/scripts/validate-knowledge-references.py` ✅ passes

---

## Key Features Summary

### Core Functionality
1. Promote **No Hallucination / Always Verify** from a referenced article to an explicit mandatory repository rule.
2. Apply adjacent operational guardrails: **CLI flag verification**, **build artifact timestamp verification**, and **quality loop after fixes/tests**.
3. Fix the concrete runtime gap already covered by knowledge: `.github/scripts/validate-template-config.py` root resolution and placeholder scanning behavior.

### User Experience
- Maintainers can review one spec that separates **must-implement**, **should-implement**, and **reference-only** knowledge updates.
- Future agents receive clearer non-negotiable instructions instead of relying on indirect knowledge-base links.
- Validation scripts become trustworthy again, reducing false confidence and wasted CI/debug time.

### Technical Changes Required
- Update `.github/copilot-instructions.md` and selected `.github/agents/*.md` files.
- Fix `.github/scripts/validate-template-config.py`.
- Re-run repository validation scripts after documentation/script updates.

---

## Overview

New knowledge articles were added to `.github/docs/new-knowledge/` after the last major knowledge-integration pass. The user specifically called out **NO_HALLUCINATION_VERIFY_BEFORE_STATING.md** as a critical repository-agnostic rule and asked for a broader audit of what else should be implemented.

This specification defines a **small, high-value follow-up implementation**: operationalize the new anti-hallucination guardrails where they affect day-to-day agent behavior, and apply at least one already-documented concrete bug fix that is still missing from the repository.

---

## Current State

### What Exists
- ✅ `.github/docs/new-knowledge/INDEX.md` includes the new May 2026 articles.
- ✅ `.github/copilot-instructions.md` already references:
  - `NO_HALLUCINATION_VERIFY_BEFORE_STATING.md`
  - `NEVER_ASSUME_CLI_FLAGS_EXIST.md`
  - `BUILD_COMPLETION_TIMESTAMP_CHECK_PATTERN.md`
  - `PLAN_AS_SPEC_PERSISTENCE_PATTERN.md`
  - `QUALITY_LOOP_FIX_TEST_REVIEWER_PATTERN.md`
- ✅ `python .github/scripts/validate-knowledge-references.py` passes, confirming all required knowledge articles are referenced.

### Audit Findings

#### Must Update
1. **No Hallucination operationalization is incomplete**
   - The article is referenced in `.github/copilot-instructions.md`, but not clearly elevated into a repeated, explicit “never state file state without verification” rule across the main instructions and core agent files.
2. **CLI/script flag verification is not operationalized**
   - The knowledge article exists, but core agent instructions and bash guidance do not yet make this a concrete command-execution requirement.
3. **Template script path-resolution bug remains unfixed**
   - `.github/scripts/validate-template-config.py` still uses `Path(__file__).parent.parent`.
   - Running `python .github/scripts/validate-template-config.py` currently fails immediately.

#### Should Update
4. **Build completion verification is only referenced, not enforced**
   - Bash guidance discusses long-running commands, but does not clearly instruct agents to verify build completion via artifact timestamp/file state when applicable.
5. **Quality loop is referenced but not clearly wired into review workflow**
   - The repository has validation tooling and reviewer guidance, but the “fix → test → review → repeat” loop is not yet surfaced as a hard final gate in the core instructions/agent docs.
6. **Plan persistence needs consolidation**
   - `PLAN_AS_SPEC_PERSISTENCE_PATTERN.md` aligns well with this repository.
   - Older `PLAN_PERSISTENCE_PATTERN.md` contains a broader `docs/BACKLOG_EXECUTION_SCHEDULE.md` convention that does not fully match this repository’s `.github/docs/pending-updates/` standard.

#### Reference Only / Already Largely Covered
7. **Git root boundary**
   - `GIT_ROOT_IS_PROJECT_BOUNDARY.md` is already referenced and largely reinforced by environment restrictions.
   - No dedicated implementation work is required unless touched while updating related instructions.

### What's Missing
- ❌ A single scoped implementation pass for the new May 2026 guardrail knowledge.
- ❌ Concrete agent-level wording that turns anti-hallucination knowledge into a non-negotiable operating rule.
- ❌ A working `validate-template-config.py` script that matches the documented bug-fix knowledge.

---

## Requirements

### Functional Requirements

#### FR-1: Make anti-hallucination verification explicit
- Update `.github/copilot-instructions.md` so the anti-hallucination rule is stated as a mandatory behavior, not only as a knowledge-base link.
- Update the most important agent instructions (at minimum developer + reviewer; ideally all agent files touched by the earlier knowledge-application work) to require verification before claiming:
  - a file is unchanged,
  - a config/script is correct,
  - a prior fix is still present,
  - a command already succeeded.
- The wording must remain repository-agnostic and usable across language variants.

#### FR-2: Require command/flag verification before execution
- Add explicit guidance that scripts/CLI flags must be verified before use.
- Guidance must point agents toward reading the script/help text/parameter block first.
- This must be placed where command execution behavior is already described (main instructions and/or agent command guidance).

#### FR-3: Apply build-completion verification rule where appropriate
- Update command/build guidance so long-running build completion can be verified via artifact timestamp or generated-file inspection when applicable.
- The rule must not force file-timestamp checks for documentation-only tasks.

#### FR-4: Adopt the quality loop in implementation/review guidance
- Update instructions so non-trivial code changes follow:
  - make/fix change,
  - run tests/validation,
  - run reviewer/validation gate,
  - repeat until both pass in the same iteration.
- Documentation-only work may be exempted explicitly.

#### FR-5: Fix `validate-template-config.py`
- Update `.github/scripts/validate-template-config.py` to resolve the repository root correctly from `.github/scripts/`.
- Update placeholder scanning so fenced code blocks do not create false positives.
- After the fix, the script must run from repo root without failing due to `.github/.github/...` paths.

#### FR-6: Preserve the repository’s spec-first planning convention
- Any plan-persistence update must reinforce `.github/docs/pending-updates/` as the standard location for non-trivial tracked work in this template repository.
- Do not introduce conflicting documentation that redirects contributors to a different primary planning location.

### Non-Functional Requirements

#### NFR-1: Minimal Scope
- Limit implementation to the knowledge items audited in this spec.
- Do not reopen unrelated knowledge articles or perform broad instruction rewrites.

#### NFR-2: Consistency
- New wording must match the existing tone of `.github/copilot-instructions.md` and `.github/agents/*.md`.
- Repeated rules should be phrased consistently across files.

#### NFR-3: Reliability
- At least one concrete runtime bug fixed from knowledge must be validated locally (`validate-template-config.py`).

#### NFR-4: Backward Compatibility
- Updates must strengthen behavior without breaking the existing issue/spec/agent workflow structure.

#### NFR-5: Security
- No new workflow permissions, secrets, or execution shortcuts may be introduced.
- Script fixes must remain local-file based and avoid unsafe evaluation.

---

## User Flow

### Happy Path

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. Audit new knowledge                                          │
│                                                                 │
│    Review recent knowledge articles and compare them against    │
│    current repository instructions, agents, and scripts.        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. Classify applicability                                       │
│                                                                 │
│    Split findings into must-update, should-update, and          │
│    reference-only items.                                        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. Implement guardrail updates                                  │
│                                                                 │
│    Elevate critical rules in instructions/agent docs and fix    │
│    the template validation script.                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 4. Validate                                                     │
│                                                                 │
│    Run knowledge-reference audit and template-config validator  │
│    to confirm docs and script behavior are correct.             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 5. Archive and document                                         │
│                                                                 │
│    Update INDEX/session log and move the spec to archive after  │
│    implementation is complete.                                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Alternative Flows

#### AF-1: Knowledge article is already fully implemented
- Keep the article in the audit summary as “reference-only / no action”.
- Do not create duplicate or redundant instruction text just to mirror the article.

#### AF-2: Knowledge article conflicts with repository convention
- Prefer the repository’s existing `.github/docs/pending-updates/` convention.
- Document the conflict explicitly and adopt only the compatible part of the knowledge article.

#### AF-3: Script fix reveals additional runtime validation issues
- Fix only issues directly caused by the touched script logic.
- Do not expand into unrelated script refactors unless needed for the same validation path.

---

## Implementation Plan

### Phase 1: Guardrail Audit Finalization

#### 1.1 Finalize targeted knowledge set
**Files**:
- `.github/docs/new-knowledge/NO_HALLUCINATION_VERIFY_BEFORE_STATING.md`
- `.github/docs/new-knowledge/NEVER_ASSUME_CLI_FLAGS_EXIST.md`
- `.github/docs/new-knowledge/BUILD_COMPLETION_TIMESTAMP_CHECK_PATTERN.md`
- `.github/docs/new-knowledge/QUALITY_LOOP_FIX_TEST_REVIEWER_PATTERN.md`
- `.github/docs/new-knowledge/PLAN_AS_SPEC_PERSISTENCE_PATTERN.md`
- `.github/docs/new-knowledge/PLAN_PERSISTENCE_PATTERN.md` *(partially adopted in this implementation pass: keep only the general “persist approved plans” principle; exclude its conflicting `docs/BACKLOG_EXECUTION_SCHEDULE.md` convention because this repository uses `.github/docs/pending-updates/` instead)*
- `.github/docs/new-knowledge/TEMPLATE_SCRIPT_PATH_RESOLUTION_BUG_FIX.md`

**Purpose**: Freeze the exact set of knowledge articles to implement now.

**Deliverable**:
- Clear must/should/reference-only mapping captured in the implementation notes or PR summary.

### Phase 2: Documentation and Agent Rule Updates

#### 2.1 Promote anti-hallucination and CLI verification rules
**Files**:
- `.github/copilot-instructions.md`
- `.github/agents/developer-agent.md`
- `.github/agents/reviewer-agent.md`
- Additional `.github/agents/*.md` files if kept in sync as a group

**Changes**:
- Add concise, explicit rule text for:
  - verify before stating file state,
  - verify CLI/script flags before execution,
  - verify build/test completion by checking outputs when applicable.

#### 2.2 Add the quality loop where it belongs
**Files**:
- `.github/copilot-instructions.md`
- `.github/agents/developer-agent.md`
- `.github/agents/reviewer-agent.md`

**Changes**:
- Add a compact “fix → test → review → repeat” gate for non-trivial code changes.
- Keep documentation-only work exempt.

#### 2.3 Align plan-persistence wording
**Files**:
- `.github/copilot-instructions.md`
- Optional: related docs only if touched for consistency

**Changes**:
- Reinforce `.github/docs/pending-updates/` as the template’s plan/spec home.
- Avoid introducing `docs/` root planning conventions that conflict with current repository standards.

### Phase 3: Script Bug Fix

#### 3.1 Fix repository root resolution
**File**: `.github/scripts/validate-template-config.py`

**Changes**:
- Replace `.parent.parent` root resolution with `.resolve().parent.parent.parent`.

#### 3.2 Ignore fenced code blocks during placeholder scan
**File**: `.github/scripts/validate-template-config.py`

**Changes**:
- Strip non-configuration fenced code blocks before searching for `{{PLACEHOLDER}}` tokens.
- Preserve the primary `yaml` Project Configuration block in `.github/copilot-instructions.md` so placeholder usage and YAML key extraction still see the canonical config inputs.
- Keep the existing intended validation behavior outside code examples.

### Phase 4: Validation and Completion

#### 4.1 Run targeted validation
**Commands**:
- `python .github/scripts/validate-knowledge-references.py`
- `python .github/scripts/validate-template-config.py`

**Purpose**:
- Confirm both documentation references and script behavior are correct after changes.

#### 4.2 Close the documentation loop
**Files**:
- `.github/docs/pending-updates/INDEX.md`
- `SESSION_LOG.md`
- `.github/docs/archive/UPDATE_KNOWLEDGE_GUARDRAILS_SPEC_IMPLEMENTED_YYYY-MM-DD.md` (on completion)

---

## Database Requirements

### Schema Changes Required
- None.

### Migration Script
- Not applicable.

---

## Configuration

### Add to Configuration File
- None expected.

---

## Testing Checklist

### Unit / Script Validation
- [ ] `python .github/scripts/validate-knowledge-references.py` passes after changes
- [ ] `python .github/scripts/validate-template-config.py` passes from repo root after script fix
- [ ] Placeholder scan still detects real unresolved placeholders outside fenced code blocks

### Documentation Validation
- [ ] New rule text is present in the intended instruction/agent files
- [ ] No duplicate or contradictory plan-persistence guidance remains in touched files
- [ ] Knowledge references in `.github/copilot-instructions.md` remain valid

### Manual Testing
- [ ] Review touched agent files to confirm the anti-hallucination language is explicit and actionable
- [ ] Review build/command guidance to confirm it describes verification, not guesswork

### Security Testing
- [ ] No secrets introduced
- [ ] No unsafe command execution shortcuts introduced
- [ ] Script changes use safe string/path handling only

---

## Logging Requirements

### Log Events
- No new logging requirements expected for documentation changes.
- Script updates should keep existing stdout/stderr validation output behavior unless a clearer error message is needed for the same fix.

---

## Error Handling

### Error Scenarios

| Scenario | Error Message / Symptom | Action |
|----------|--------------------------|--------|
| Validation script still resolves wrong root | `Failed to load required files` or `.github/.github/...` path behavior | Fix root calculation and re-run |
| Code examples create false placeholder hits | False positive unresolved placeholder report | Strip fenced code blocks before scan |
| Agent instructions become inconsistent | Same rule phrased differently or contradicts other guidance | Consolidate wording during review |

---

## Acceptance Criteria

### AC-1: Critical guardrails are operationalized
- ✅ `NO_HALLUCINATION_VERIFY_BEFORE_STATING.md` is reflected as explicit rule text, not only as a reference link
- ✅ `NEVER_ASSUME_CLI_FLAGS_EXIST.md` is reflected in command-execution guidance
- ✅ `BUILD_COMPLETION_TIMESTAMP_CHECK_PATTERN.md` is reflected in build/long-running command guidance where applicable

### AC-2: Review workflow is strengthened
- ✅ `QUALITY_LOOP_FIX_TEST_REVIEWER_PATTERN.md` is reflected in core implementation/review guidance for non-trivial code work
- ✅ Documentation-only tasks are explicitly exempted or handled with appropriate judgment

### AC-3: Concrete bug-fix knowledge is applied
- ✅ `.github/scripts/validate-template-config.py` resolves repo root correctly
- ✅ `.github/scripts/validate-template-config.py` ignores fenced code blocks when scanning placeholders
- ✅ The script runs successfully from repo root after the fix

### AC-4: Repository conventions remain coherent
- ✅ Plan/spec persistence guidance continues to point contributors toward `.github/docs/pending-updates/`
- ✅ No conflicting planning-location convention is introduced in touched files

---

## Dependencies

- Existing knowledge articles in `.github/docs/new-knowledge/`
- Existing instruction and agent file structure
- Python runtime for repository validation scripts

---

## Recommendation Summary

### Implement Now
- **No Hallucination — Verify Before Stating File State**
- **Never Assume CLI Flags Exist**
- **Build Completion Timestamp Check Pattern**
- **Quality Loop: Reviewer After Every Fix AND Every Test Run**
- **Template Script Path Resolution Bug Fix**

### Implement Carefully / Partially
- **Plan-as-Spec Persistence Pattern** — adopt where it reinforces the existing `.github/docs/pending-updates/` workflow
- **Plan Persistence Pattern** — use only the general “persist approved plans” principle; do not copy conflicting path conventions blindly

### Reference Only
- **Git Root Is Project Boundary** — already materially covered; keep as supporting reference unless adjacent edits require reinforcement
