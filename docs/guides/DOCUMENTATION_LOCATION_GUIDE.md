# Documentation Location Guide

**Domain**: Documentation Management & Best Practices\
**Last Updated**: February 5, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

**Purpose**: Ensure analysis and technical documents are permanent project documentation, not lost in session cache\
**Severity**: CRITICAL - Prevents knowledge loss between AI sessions\
**Applies To**: Any project using GitHub Copilot CLI or AI assistants

**Target Audience**: GitHub Copilot AI agents creating documentation, specifications, and analysis documents

**Related Guides**:

- **Main Instructions**: See `copilot-instructions.md` for root directory file restrictions
- **Session Log**: See project root `SESSION_LOG.md` for session tracking requirements
- **Specifications**: See `docs/specs/pending/` for feature specification workflow

______________________________________________________________________

## 🔴 The Critical Rule

**NEVER create analysis/technical documents in session cache!**

Session cache (`.copilot/session-state/.../files/`) is for:

- ❌ **NOT for**: Analysis documents, specifications, technical documentation
- ✅ **Only for**: Temporary working files, user preferences, session artifacts

**ALL analysis and technical documents MUST go in repository `docs/` folder!**

______________________________________________________________________

## 📊 Why This Matters

### The Problem:

AI creates analysis documents in session cache → Knowledge is lost after session ends

### The Impact:

- Session cache is **temporary** and **private** to AI sessions
- Analysis documents contain **permanent project knowledge**
- Future developers/AI sessions **cannot access** this knowledge
- Documentation **not version-controlled** in Git
- **Knowledge loss** between sessions

### The Solution:

All permanent documentation goes in `docs/` folder (version-controlled, permanent, accessible)

______________________________________________________________________

## 📁 Correct Pattern

### ❌ WRONG - Session Cache (Temporary)

```bash
.copilot/session-state/0569f635-e828-4af3-8b38-bfd1dd0fabd2/files/week3-analysis.md
```

**Problems:**

- Lost after session ends
- Not in version control
- Not accessible to other developers
- Cannot reference in future sessions

### ✅ CORRECT - Repository docs/ (Permanent)

```bash
docs/PHASE3.3_WEEK3_POSTTOGL_ANALYSIS.md
```

**Benefits:**

- Permanent project documentation
- Version-controlled in Git
- Accessible to everyone
- Can reference indefinitely

______________________________________________________________________

## 🎯 Decision Tree

**Before creating ANY .md file, ask:**

```
Is this a permanent document with project knowledge?
│
├─ YES → Create in docs/
│   ├─ Analysis? → docs/ANALYSIS_NAME.md
│   ├─ Spec? → docs/specs/pending/FEATURE_SPEC.md
│   ├─ Test scenario? → docs/test-scenarios/TEST_*.md
│   ├─ Architecture? → docs/architecture/TOPIC.md
│   └─ Guide? → docs/GUIDE_NAME.md
│
└─ NO → Session cache (rare!)
    ├─ User preference note? → session cache
    └─ Temporary debugging? → session cache
```

**Rule of thumb**: If it's useful for future sessions or other developers → `docs/`

______________________________________________________________________

## 📂 Correct Locations Reference

### Repository docs/ (Permanent Documentation)

| Document Type                | Location                       | Example                               |
| ---------------------------- | ------------------------------ | ------------------------------------- |
| **Analysis documents**       | `docs/`                        | `PHASE3.3_WEEK3_POSTTOGL_ANALYSIS.md` |
| **Feature specs**            | `docs/specs/pending/`          | `FEATURE_USER_AUTH_SPEC.md`           |
| **Test scenarios**           | `docs/test-scenarios/`         | `TEST_SCENARIO_POSTING.md`            |
| **Completion reports**       | `docs/cleanup-reports/`        | `COMPLETION_PHASE1.md`                |
| **Implementation summaries** | `docs/specs/archive/`          | `IMPL_FEATURE_ARCHIVED_2026-02-05.md` |
| **Bug fix summaries**        | `docs/specs/archive/`          | `BUG_FIX_VAT_ARCHIVED_2026-02-05.md`  |
| **Technical guides**         | `docs/` or `docs/development/` | `DEPLOYMENT_GUIDE.md`                 |
| **Architecture decisions**   | `docs/architecture/`           | `ADR_001_STRATEGY_PATTERN.md`         |
| **API documentation**        | `docs/api/`                    | `REST_API_REFERENCE.md`               |

### Session Cache (Temporary Artifacts - RARE)

| Artifact Type            | Location              | Example               |
| ------------------------ | --------------------- | --------------------- |
| **User preferences**     | `.copilot/.../files/` | `user-preferences.md` |
| **Temp debugging notes** | `.copilot/.../files/` | `debug-session.md`    |

______________________________________________________________________

## 📝 Examples From Real Projects

### Example 1: Phase Analysis

**Scenario**: Analyzing PostToGL extraction logic\
**Wrong**: `.copilot/.../files/week3-posttogl-analysis.md`\
**Correct**: `docs/PHASE3.3_WEEK3_POSTTOGL_ANALYSIS.md`\
**Why**: Future sessions need this analysis, it's permanent knowledge

### Example 2: Database Schema

**Scenario**: Documenting database design\
**Wrong**: `.copilot/.../files/database-schema.md`\
**Correct**: `docs/DATABASE_SCHEMA.md`\
**Why**: Schema documentation is core project knowledge

### Example 3: Migration Guide

**Scenario**: Steps to migrate to new version\
**Wrong**: `.copilot/.../files/migration-v2.md`\
**Correct**: `docs/migrations/MIGRATION_V1_TO_V2.md`\
**Why**: Developers will reference this repeatedly

### Example 4: Temporary Debug Notes

**Scenario**: Debugging a specific session issue\
**Correct**: `.copilot/.../files/debug-posting-issue.md`\
**Why**: Only relevant to this debug session, deleted after fix

______________________________________________________________________

## 🔍 Detection & Fix

### How to Catch This Mistake

```bash
# Find analysis documents in wrong location
find .copilot/session-state -name "*analysis*.md" -o -name "*ANALYSIS*.md"

# Find any markdown files in session cache
find .copilot/session-state -name "*.md"
```

### How to Fix

```bash
# Move to correct location
mv .copilot/session-state/.../files/analysis.md docs/ANALYSIS_NAME.md

# Add to Git
git add docs/ANALYSIS_NAME.md
git commit -m "docs: Move analysis to permanent documentation"
```

______________________________________________________________________

## ⚠️ Common Mistakes & Fixes

### Mistake 1: "It's Just Temporary Analysis"

**Wrong Thinking**: "I'll create it in session cache, it's just for this session"

**Reality**:

- You'll reference it next session
- Other developers will need it
- It's permanent project knowledge

**Fix**: Create in `docs/` from the start

______________________________________________________________________

### Mistake 2: "I'll Move It Later"

**Wrong Thinking**: "I'll create it in cache now, move to docs/ later"

**Reality**:

- You'll forget
- Session ends
- Knowledge lost forever

**Fix**: Create in correct location immediately

______________________________________________________________________

### Mistake 3: "Session Cache is Faster"

**Wrong Thinking**: "It's easier to create in cache (fewer directory levels)"

**Reality**:

- Lost knowledge costs way more than 2 extra keystrokes
- Time spent recreating lost analysis >> time to type correct path

**Fix**: Use correct path from the start

______________________________________________________________________

### Mistake 4: "Only I Need This"

**Wrong Thinking**: "This analysis is just for me, doesn't need to be in docs/"

**Reality**:

- Future you is a different developer (you'll forget)
- AI in next session needs this context
- Team members will have same questions

**Fix**: If it answers "How?" or "Why?", it's permanent documentation

______________________________________________________________________

## ✅ Workflow Checklist

### When Creating Analysis/Documentation:

- [ ] Identify document type (analysis, spec, guide, etc.)
- [ ] Determine correct `docs/` subfolder
- [ ] Create file in `docs/` (NOT session cache)
- [ ] Use descriptive filename (e.g., `PHASE3.3_WEEK3_ANALYSIS.md`)
- [ ] Add to Git immediately
- [ ] Reference in related documents if needed

### Before Ending Session:

- [ ] Check session cache for any `.md` files
- [ ] Move permanent documentation to `docs/`
- [ ] Commit all documentation
- [ ] Update SESSION_LOG.md with references

______________________________________________________________________

## 🎓 Teaching This Pattern

### For AI Agents:

This guide is referenced in `.github/copilot-instructions.md`:

- Pre-Work Checklist section: Session cache warning
- Root Directory File Restrictions section: Documentation location rules
- Session Hygiene section: Check for misplaced docs before ending session

### For Developers:

1. Document `docs/` folder structure in README.md
1. Add examples in CONTRIBUTING.md
1. Reference this guide in onboarding documentation

### For Code Reviews:

- Verify PR includes documentation in `docs/`
- Check that no analysis was lost in session cache
- Ensure documentation is properly referenced

______________________________________________________________________

## 📚 Related Patterns

### Similar Rules to Apply:

1. **Specifications** → `docs/specs/pending/` (not session cache)
1. **Architecture decisions** → `docs/architecture/` (not session cache)
1. **API documentation** → `docs/api/` (not session cache)
1. **Migration guides** → `docs/migrations/` (not session cache)
1. **Test scenarios** → `docs/test-scenarios/` (not session cache)

### General Principle:

> Anything that answers "How does X work?" or "Why did we do Y?" → Permanent documentation in `docs/`

______________________________________________________________________

## 🔗 See Also

- `.github/copilot-instructions.md` - Main Copilot instructions
- `docs/domains/` - Other domain-specific guides
- `docs/` - Project documentation folder
- `SESSION_LOG.md` - Session tracking (also permanent documentation)
- `docs/specs/pending/INDEX.md` - Feature specification index

______________________________________________________________________

## 📅 Version History

- **2026-02-05**: Initial version
  - Created after catching AI putting analysis in session cache
  - Extracted from BE-terna Retail project (BC AL)
  - Pattern proven to prevent knowledge loss

______________________________________________________________________

**Last Updated**: February 5, 2026\
**Maintenance**: Keep examples updated with real project scenarios\
**Feedback**: Improve based on caught violations
