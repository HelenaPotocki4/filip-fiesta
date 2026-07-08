# Pending Updates - Workflow Guide

This folder contains **specifications for features that are planned but not yet implemented**.

## Purpose

This folder serves as a **staging area** for new features, updates, and enhancements before they are implemented and integrated into the main codebase.

## Workflow

### 1. Before Implementation
- 📝 **Specification documents** are created here
- 🔍 Each file contains complete technical specifications
- ✅ Files stay here until implementation is complete

### 2. During Implementation
- 💻 Developers reference specs in this folder
- 📋 Track progress using checklists in each spec
- 🐛 Update specs if changes are needed during implementation

### 3. After Implementation
- ✅ Move spec to `docs/archive/` with `_IMPLEMENTED_YYYY-MM-DD` suffix
- 📚 Update relevant main documentation (architecture, user guides, etc.)
- 🗑️ **OR** delete the spec if content was fully merged into other docs
- 📝 Update project log with completion details

## File Naming Convention

Use descriptive, action-oriented names:
- `FEATURE_[FeatureName]_SPEC.md` - New features
- `UPDATE_[ComponentName]_SPEC.md` - Updates to existing features
- `FIX_[IssueName]_SPEC.md` - Bug fixes requiring specification

Examples:
- `FEATURE_USER_AUTHENTICATION_SPEC.md`
- `UPDATE_DATABASE_SCHEMA_SPEC.md`
- `FIX_MEMORY_LEAK_SPEC.md`

## AI Assistant Instructions

**🤖 AI Assistants: CHECK THIS FOLDER FIRST!**

Before starting any work:
1. **Read `docs/pending-updates/INDEX.md`** to see what's planned
2. **Check if a spec already exists** for related features
3. **Ask user** if work should be part of an existing spec or new
4. **Update spec status** as you work (In Progress, Testing, etc.)

When creating new features:
1. **Create spec in this folder** following template
2. **Add entry to INDEX.md**
3. **Link from project log** in current session notes

When completing features:
1. **Mark all checklists complete** in spec
2. **Archive or delete** the spec file
3. **Update project log** with completion
4. **Update main docs** (architecture, user guides, etc.)

## Spec Template

Each specification should include:
- **Version & Status**: Track updates
- **Overview**: What and why
- **Requirements**: Functional and non-functional
- **User Flow**: Visual flows with mockups
- **Implementation Plan**: Phases, files to change
- **Database Changes**: Schema, migrations
- **Testing Checklist**: Unit, integration, manual tests
- **Acceptance Criteria**: Definition of done
- **Estimated Effort**: Time estimates

## Status Values

Use these in spec headers:
- `Planned` - Approved, not started
- `In Progress` - Currently being implemented
- `Testing` - Implementation complete, testing in progress
- `Blocked` - Waiting on dependency or decision
- `On Hold` - Paused for later
- `Completed` - Fully implemented (ready to archive)

## Example Workflow

```
1. Create spec: docs/pending-updates/FEATURE_REPORTS_SPEC.md
2. Add to index: Update INDEX.md with entry
3. Start work: Change status to "In Progress"
4. Implement: Follow spec, update checklists
5. Complete: All tests pass
6. Archive: Move to docs/archive/FEATURE_REPORTS_SPEC_IMPLEMENTED_2025-12-23.md
7. Update docs: Add report features to user guide
8. Log: Update project log with summary
```

## Benefits

✅ **Clear visibility** of what's planned vs implemented  
✅ **No duplicate work** - check before starting  
✅ **Better collaboration** between AI sessions  
✅ **Complete specifications** before coding  
✅ **Easy handoff** if work spans multiple sessions  
✅ **Audit trail** of decisions and progress  

---

**Current Pending Updates**: See [INDEX.md](INDEX.md)
