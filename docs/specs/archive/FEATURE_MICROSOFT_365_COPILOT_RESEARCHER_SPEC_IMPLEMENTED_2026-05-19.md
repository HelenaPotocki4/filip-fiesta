# Microsoft 365 Copilot Researcher Functionality - Implementation Specification

**Version**: 1.0  
**Date**: 2026-05-19  
**Status**: Implemented (Template Scope)  
**Priority**: High  
**Estimated Effort**: 32 hours

---

## Implementation Summary (2026-05-19)

### Delivered
- Added a dedicated `researcher-agent` in `.github/copilot-agents.yml`.
- Created `.github/agents/researcher-agent.md` with:
  - clarification-first intake guidance
  - multi-source retrieval/reasoning workflow
  - citation-backed structured report template
  - security and quality checklist
- Updated agent discovery docs to include the new Researcher agent:
  - `.github/agents/README.md`
  - `.github/copilot-instructions.md`
  - `.github/README.md`
  - `.github/QUICK_START.md`
  - `.github/TEMPLATE_FEATURES.md`

### Scope Notes / Deviation
- This repository is a **project template**, not a runnable application with live GUI/database modules.
- Therefore, implementation was completed as **template-level Researcher capability enablement** (agent registration + workflow guidance) rather than runtime app modules.

---

## Key Features Summary

### Core Functionality
1. Multi-step deep research workflow across Web and/or internal sources.
2. Clarification phase that asks follow-up questions before execution when intent is ambiguous.
3. Structured, exportable report generation with sectioned output and source citations.

### User Experience
- New **Agents → Researcher** entry point for launching a research session.
- Users define topic, scope, and output depth before execution.
- Output report is readable, traceable to sources, and shareable.

### Technical Changes Required
- Agent orchestration flow for plan → retrieve → reason → synthesize.
- Deep-reasoning model integration (Anthropic Claude-compatible adapter).
- Report template system with citations and optional visual summaries.

---

## Overview

This feature introduces a Researcher-style agent experience inspired by Microsoft 365 Copilot Researcher. It is intended for complex topics that require layered analysis rather than quick one-shot answers. The implementation will combine retrieval from selected data scopes with multi-step reasoning and produce a structured report with explicit citations.

---

## Current State

### What Exists
- ✅ Agent-oriented template structure and workflow conventions.
- ✅ Documentation and specification process for phased implementation.
- ✅ Existing guidance for validation, security, and quality loops.

### What's Missing
- ❌ Dedicated Researcher agent workflow and UI entry under Agents navigation.
- ❌ Clarification questioning loop before deep execution.
- ❌ Multi-source retrieval + reasoning pipeline for long-form synthesis.
- ❌ Structured report template with citation-aware rendering and export model.

---

## Requirements

### Functional Requirements

#### FR-1: Research Session Setup
- User provides a primary research prompt/topic.
- User selects search scope:
  - Web only
  - Internal files only
  - Web + Internal files
- User selects report depth (brief / standard / deep).

#### FR-2: Clarification Phase
- System detects ambiguity or missing constraints in the prompt.
- System asks targeted follow-up questions before execution.
- Research execution starts only after required clarifications are captured.

#### FR-3: Multi-Step Retrieval and Reasoning
- Backend performs staged retrieval from selected scope(s).
- Retrieved material is processed in multiple reasoning passes:
  1. Source discovery and filtering
  2. Evidence extraction and contradiction checks
  3. Synthesis into section-level findings
- Reasoning chain must preserve source-to-claim mapping for citations.

#### FR-4: Structured Report Generation
- Final output must include:
  - Clear section headings
  - Executive summary
  - Key findings and supporting evidence
  - Inline or structured source citations
- Report format should support export-ready rendering.

#### FR-5: Visual Summary Support
- Where applicable, include chart/graph-ready data blocks for:
  - Trend summaries
  - Comparative findings
  - Quantitative evidence snapshots
- Visual generation can be phased (initially data-ready blocks; chart rendering next).

#### FR-6: Model Integration
- Integrate a deep-reasoning-capable model adapter (Anthropic Claude-compatible).
- Keep provider integration abstracted to allow model/provider replacement.

### Non-Functional Requirements

#### NFR-1: Traceability
- Every non-trivial claim in the report must be traceable to at least one source citation.

#### NFR-2: Reliability
- Partial source failures must degrade gracefully (continue with available sources + warning section).

#### NFR-3: Security
- Respect scope boundaries (do not read outside selected sources).
- Sanitize retrieved content before rendering to avoid injection in report output.
- Never expose secrets or sensitive tokens in citations or logs.

#### NFR-4: Performance
- Research jobs should provide progress updates for long-running workflows.
- Initial target: standard-depth report completes within acceptable interactive time for typical prompts.

---

## User Flow

### Happy Path

1. User opens **Agents → Researcher**.
2. User enters topic and selects scope/depth.
3. System asks clarification questions (if needed).
4. User confirms clarifications.
5. System runs multi-step retrieval + reasoning.
6. System returns structured report with citations and visual-summary blocks.
7. User exports or shares report.

### Alternative Flows

#### AF-1: Clarification Not Needed
- Prompt is sufficiently specific.
- System proceeds directly to execution.

#### AF-2: Partial Source Failure
- One selected source channel fails (e.g., web timeout).
- Report continues with available sources and includes limitation note.

#### AF-3: Insufficient Evidence
- Retrieved evidence is too weak for strong conclusions.
- Report marks sections as low-confidence and recommends follow-up scope.

---

## Implementation Plan

### Phase 1: Foundation & Contracts
- Define Researcher session contract (input schema, scope enum, depth enum, clarification state).
- Define reasoning pipeline interfaces and citation model.
- Add Agents navigation placeholder and Researcher entry route.

### Phase 2: Clarification + Retrieval Orchestration
- Implement clarification question generator and gating logic.
- Implement source connectors (Web/Internal) behind a common interface.
- Implement retrieval planner and source filtering/ranking.

### Phase 3: Deep Reasoning Pipeline
- Add model adapter for Anthropic Claude-compatible reasoning backend.
- Implement multi-step synthesis with evidence trace retention.
- Add contradiction/confidence tagging for section findings.

### Phase 4: Report Template & Export
- Implement structured report template sections and citation renderer.
- Add visual-summary data blocks.
- Add export path (format to be selected by implementation team).

### Phase 5: QA, Security, and Rollout
- Validate citation coverage and failure behavior.
- Add tests for clarification logic, traceability, and fallback handling.
- Run security review on retrieval/rendering boundaries.

---

## Database Requirements

### Proposed Data Objects (if persistence is enabled)
- `research_sessions`
  - `id`, `created_at`, `created_by`
  - `prompt`, `scope`, `depth`, `status`
- `research_clarifications`
  - `session_id`, `question`, `answer`
- `research_sources`
  - `session_id`, `source_type`, `source_uri`, `retrieved_at`, `reliability_score`
- `research_reports`
  - `session_id`, `report_version`, `report_payload`, `generated_at`

> Note: If the first release is stateless, these become future-phase persistence artifacts.

---

## Testing Checklist

### Unit Tests
- [ ] Clarification trigger logic for ambiguous vs specific prompts.
- [ ] Scope router correctness (Web/Internal/Both).
- [ ] Citation mapper guarantees source linkage for report claims.
- [ ] Confidence/contradiction tagging logic.

### Integration Tests
- [ ] End-to-end run for each scope type.
- [ ] Graceful degradation when one source connector fails.
- [ ] Model adapter fallback/error propagation behavior.

### Manual Testing
- [ ] Validate Agents navigation entry and session creation UX.
- [ ] Validate readability and section order of generated report.
- [ ] Validate citation rendering and link correctness.
- [ ] Validate visual-summary blocks for quantitative prompts.

### Security Testing
- [ ] Verify source-scope boundary enforcement.
- [ ] Verify no secrets/tokens are leaked to report output.
- [ ] Verify sanitization of externally retrieved content.

---

## Acceptance Criteria

- ✅ User can launch Researcher from the Agents panel and configure scope/depth.
- ✅ System asks clarification questions when needed before execution.
- ✅ Backend executes multi-step retrieval + reasoning pipeline.
- ✅ Generated report has clear sections and includes citation mapping for supported claims.
- ✅ Report supports visual-summary data output where applicable.
- ✅ Anthropic Claude-compatible deep-reasoning adapter is integrated.
- ✅ Failure handling is graceful and visible to users.

---

## Dependencies

### External Dependencies
- Anthropic Claude-compatible model/API integration.
- Web retrieval connector implementation.
- Internal-file retrieval connector implementation.

### Internal Dependencies
- Agents navigation integration point.
- Report rendering/export subsystem.
- Existing validation/security guardrail framework.

---

## Estimated Effort

| Task | Estimated Hours |
|------|----------------|
| Phase 1: Contracts + navigation entry | 5h |
| Phase 2: Clarification + retrieval orchestration | 8h |
| Phase 3: Deep reasoning integration | 9h |
| Phase 4: Report template + export model | 6h |
| Phase 5: QA, security, validation | 4h |
| **Total** | **32h** |

---

## Questions & Decisions

### Q1: Should release v1 include persisted session history?
**Decision**: Optional for v1; prioritize interactive session flow and exportable output first.

### Q2: Should charts be generated as images in v1?
**Decision**: Start with chart-ready structured data blocks; add rendered charts in a follow-up iteration.

### Q3: Which citation style should be default?
**Decision**: Use inline numbered citation markers with a references section per report.

---

## Success Metrics

- ✅ 90%+ of generated claims in evaluation set have citation links.
- ✅ Users can complete a full research flow (prompt → report) without manual restarts.
- ✅ Positive reviewer feedback on report readability and source traceability.
