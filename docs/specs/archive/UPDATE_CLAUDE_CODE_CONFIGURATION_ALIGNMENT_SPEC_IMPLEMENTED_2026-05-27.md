# UPDATE: Claude Code Configuration Alignment

| Field | Value |
|-------|-------|
| **Title** | Claude Code Configuration Alignment with Official Documentation |
| **Date** | 2025-07-27 |
| **Status** | Draft |
| **Priority** | Critical |
| **Branch** | `feature/claude-code-enhancement` (PR #201) |
| **Spec File** | `UPDATE_CLAUDE_CODE_CONFIGURATION_ALIGNMENT_SPEC.md` |

---

## Overview

### Problem Statement

PR #201 introduced `.claude/` infrastructure (agents, skills, rules, settings). Deep research against the official Claude Code documentation (`code.claude.com/docs/en/`) revealed **3 bugs**, **4 misconfigurations**, and **3 hygiene issues** that reduce effectiveness or cause silent failures.

### Research Methodology

- 7 research subagent dispatches covering ~100+ documentation pages
- Sequential thinking MCP for gap analysis
- Researcher agent verified 5 technical claims (all confirmed ✅)
- Reviewer agent found 3 additional bugs not in original analysis

### Goals

1. Fix critical configuration bugs that cause silent failures
2. Align permissions with project conventions (force-with-lease endorsed in 5 docs)
3. Upgrade researcher agent to match its actual workload requirements
4. Clean up dead/non-standard configuration fields
5. Add missing security deny rules for environment secrets

### Non-Goals

- Adding hooks system (deferred — medium risk for template users, separate spec)
- Adding `isolation: worktree` for workflow agent (platform compatibility concerns)
- Domain-scoping WebFetch (too restrictive for a template)
- Setting `defaultMode: acceptEdits` in project settings (dangerous for template forks)

---

## Requirements

### Critical Priority (Functional Breakage)

#### REQ-1: Remove `--force-with-lease` from deny list

**Problem**: The project's `.github/copilot-instructions.md`, `GIT_WORKFLOWS_GUIDE.md`, and 3 other docs explicitly say "✅ Use `--force-with-lease` for automated resource-creation workflows". But the deny list blocks it. Claude Code deny rules are **absolute** — they override all other instructions.

**Current** (`settings.json` lines 41-42):
```json
"Bash(git push --force-with-lease)",
"Bash(git push --force-with-lease *)",
```

**Required**: Remove both lines. Keep `--force` deny (that IS dangerous).

**Verification**: After removal, confirm `git push --force` still denied, `--force-with-lease` allowed.

---

#### REQ-2: Upgrade researcher agent model and effort

**Problem**: Researcher has `model: haiku` + `effort: high`. Two issues:
1. Effort levels only work on **Opus 4.7/4.6 and Sonnet 4.6** — NOT Haiku. The `effort: high` is silently ignored.
2. Researcher does Sonnet-class work: multi-source web research, extended reasoning, 80 maxTurns, WebSearch+WebFetch. Haiku cannot perform this reliably.

**Current** (`agents/researcher.md` lines 4, 7):
```yaml
model: haiku
effort: high
```

**Required**:
```yaml
model: sonnet
effort: medium
```

**Rationale**: `effort: medium` (not high) because researcher is already scoped by `permissionMode: plan` and `maxTurns: 80` — high effort would be wasteful for a read-only agent.

---

#### REQ-3: Fix AI_INIT.md MCP template — missing `"type": "stdio"`

**Problem**: The MCP server recovery template in `AI_INIT.md` (lines 158-167) is missing the `"type": "stdio"` field. On some platforms, if Claude recreates `.mcp.json` from this template, the sequential-thinking server will fail to launch because the runtime cannot determine the server type.

**Current** (AI_INIT.md ~line 158):
```json
{
  "mcpServers": {
    "sequential-thinking": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"]
    }
  }
}
```

**Required**:
```json
{
  "mcpServers": {
    "sequential-thinking": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"]
    }
  }
}
```

---

### High Priority (Security & Correctness)

#### REQ-4: Add environment secrets deny rules

**Problem**: No protection for `.env` files or secrets directories. Claude could accidentally read and expose environment secrets in responses.

**Required**: Add to deny list:
```json
"Read(.env)",
"Read(.env.*)",
"Read(secrets/**)"
```

---

#### REQ-5: Fix AI_UPDATE.md researcher checklist

**Problem**: Line 134 currently expects `effort: medium` for researcher (correct target), but does not check the model field. After REQ-2 changes the model, the checklist must reflect both.

**Current** (AI_UPDATE.md line 134):
```markdown
- [ ] `researcher.md` — `permissionMode: plan`, `effort: medium`
```

**Required**:
```markdown
- [ ] `researcher.md` — `model: sonnet`, `permissionMode: plan`, `effort: medium`
```

---

#### REQ-6: Remove non-standard `when_to_use` from skills frontmatter

**Problem**: All 5 skills have a `when_to_use` field that is **not part of the Claude Code skill specification**. It is silently ignored by the runtime — dead documentation that misleads future developers.

**Files affected**:
- `.claude/skills/create-spec/SKILL.md` (line 3)
- `.claude/skills/initialize/SKILL.md` (line 3)
- `.claude/skills/pre-commit/SKILL.md` (line 3)
- `.claude/skills/review/SKILL.md` (line 3)
- `.claude/skills/shutdown/SKILL.md` (line 3)

**Required**: Remove `when_to_use:` line from each file. The `description:` field already provides this information to the runtime.

---

#### REQ-7: Update CLAUDE.md agent table

**Problem**: After REQ-2 changes researcher from haiku to sonnet, the agent table at CLAUDE.md line 82 will be stale.

**Current**:
```markdown
| researcher | Deep research, multi-source analysis | haiku |
```

**Required**:
```markdown
| researcher | Deep research, multi-source analysis | sonnet |
```

---

### Medium Priority (Hygiene)

#### REQ-8: Remove redundant allow rules

**Problem**: `Bash(cat *)` and `Bash(find * -type f)` are in the allow list but are **already read-only commands** in Claude Code's built-in set. They never prompt regardless of allow list. These rules are 100% redundant and add noise.

**Built-in read-only commands** (never prompt): `ls`, `cat`, `echo`, `pwd`, `head`, `tail`, `grep`, `find` (without -exec/-delete), `wc`, `which`, `diff`, `stat`, `du`, `cd`, and read-only git commands.

**Required**: Remove lines 23-24 from settings.json:
```json
"Bash(find * -type f)",
"Bash(cat *)",
```

---

#### REQ-9: Add MCP server suggestions to AI_INIT.md

**Problem**: AI_INIT.md Step 4 could benefit from researcher-specific MCP suggestions when the project uses web research extensively.

**Required**: Add a note after the existing "Optional — Suggest additional MCP servers" section mentioning that researcher-heavy projects may benefit from a web-search MCP server if available.

**Note**: This is guidance only — no auto-installation.

---

#### REQ-10: Add `description` field enhancements to skills

**Problem**: While all 5 skills already have a `description` field (good), the descriptions could be enhanced to improve Claude's automatic skill invocation matching. Currently they work fine — this is a low-priority enhancement.

**Status**: Optional. Current descriptions are adequate. Defer unless other skill changes warrant touching these files anyway (they do — REQ-6 already modifies them).

---

## Technical Design

### Change Summary

| File | Lines Changed | Type |
|------|---------------|------|
| `.claude/settings.json` | ~7 lines (2 remove, 2 remove, 3 add) | Config fix |
| `.claude/agents/researcher.md` | 2 lines (model + effort) | Agent fix |
| `.claude/AI_INIT.md` | 1 line added (`"type": "stdio"`) | Bug fix |
| `.claude/AI_UPDATE.md` | 1 line modified (checklist) | Docs fix |
| `.claude/skills/*/SKILL.md` × 5 | 1 line removed each | Cleanup |
| `CLAUDE.md` | 1 line modified (table) | Docs fix |

**Total**: ~17 line changes across 10 files. All additive or corrective — no behavioral regressions expected.

### Risk Assessment

| Change | Risk | Mitigation |
|--------|------|------------|
| Remove force-with-lease deny | 🟢 Low | Other docs explicitly endorse it; --force still denied |
| Upgrade researcher to sonnet | 🟢 Low | Aligns with actual workload; plan mode still limits scope |
| Add type:stdio | 🟢 Low | Matches existing `.mcp.json` in repo root |
| Add .env deny | 🟢 Low | Pure addition, no existing behavior broken |
| Remove when_to_use | 🟢 Low | Field is silently ignored (confirmed) |
| Remove cat/find allows | 🟡 Low-Med | Verified redundant; test with Claude Code to confirm |
| Update AI_UPDATE.md | 🟢 Low | Documentation only |

---

## Testing Strategy

### Verification Steps

1. **Settings.json validity**: Parse as JSON, confirm valid structure
2. **Agent frontmatter**: Verify YAML frontmatter parses correctly
3. **AI_INIT.md template**: Confirm `.mcp.json` template matches actual `.mcp.json`
4. **AI_UPDATE.md**: Run checklist against actual files (should all pass)
5. **Skills**: Confirm `when_to_use` absent, `description` present
6. **CLAUDE.md**: Verify agent table matches actual agent configs

### Acceptance Criteria

- [ ] `settings.json` is valid JSON
- [ ] `git push --force-with-lease` not in deny list
- [ ] `git push --force` still in deny list
- [ ] Researcher agent has `model: sonnet`, `effort: medium`
- [ ] AI_INIT.md MCP template has `"type": "stdio"`
- [ ] No `when_to_use` in any skill file
- [ ] CLAUDE.md shows researcher as `sonnet`
- [ ] `.env` files are in deny list
- [ ] AI_UPDATE.md checklist passes against all agent files

---

## Implementation Plan

### Phase 1: Settings.json (CRITICAL fixes)

1. Remove `--force-with-lease` lines (41-42)
2. Remove `cat *` and `find *` lines (23-24)
3. Add `.env` deny rules after existing deny entries

### Phase 2: Agent & Docs Fixes

4. Update `researcher.md` (model: sonnet, effort: medium)
5. Update `AI_INIT.md` (add type: stdio)
6. Update `AI_UPDATE.md` (researcher checklist)
7. Update `CLAUDE.md` (agent table)

### Phase 3: Skills Cleanup

8. Remove `when_to_use` from all 5 SKILL.md files

### Phase 4: Validation

9. Run all acceptance criteria checks
10. Commit and push to PR #201

---

## Open Questions

| Question | Status | Decision |
|----------|--------|----------|
| Is researcher→sonnet cost acceptable? | ✅ Resolved | Yes — researcher workload requires it |
| Add hooks in this spec? | ✅ Resolved | No — separate future spec |
| Domain-scope WebFetch? | ✅ Resolved | No — too restrictive for template |
| Set defaultMode? | ✅ Resolved | No — dangerous for template forks |

---

## References

- Research Report: `session-state/.../research/https-code-claude-com-docs-en-overview.md`
- Claude Code Docs: `code.claude.com/docs/en/overview`
- Model Config Docs: `code.claude.com/docs/en/model-config`
- Permission Docs: `code.claude.com/docs/en/permissions`
- Skills Docs: `code.claude.com/docs/en/skills`
- PR #201: `feature/claude-code-enhancement` branch
