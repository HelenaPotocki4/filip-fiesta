# Checkpoint & Push Pattern

## When to Create Checkpoints

Create checkpoint when ANY of these occur:

- ✅ **Every 15-20 minutes** of continuous work
- ✅ **After reading ALL documentation** (e.g., completed 24+ links)
- ✅ **After creating multiple documents** (e.g., 3 of 7 docs complete)
- ✅ **After major validation/analysis** (e.g., confirmed root cause)
- ✅ **Before implementing fix** (e.g., analysis complete, ready to code)
- ✅ **After fix implemented** (e.g., code modified, tests updated)

**Rule**: When in doubt, checkpoint more frequently (overhead is only ~30 seconds)

## Checkpoint Format (Minimal But Understandable)

```markdown
## Session YYYY-MM-DD [START]-[END] UTC

**Duration**: ~[X] minutes  
**Branch**: [branch-name]  
**Objective**: [one sentence goal]

### Checkpoint [N]: [Milestone Name]

**What's Done**:
- ✅ [Achievement 1] - [1-line detail]
- ✅ [Achievement 2] - [1-line detail]
- ✅ [Achievement 3] - [1-line detail]

**Key Findings**:
- [Critical discovery 1]
- [Critical discovery 2]

**Files Created/Modified**:
- [File] ([size]) - [purpose]

**Next Steps**:
- [ ] [Next milestone]

**Status**: ⏳ IN PROGRESS / ✅ COMPLETE
```

## Workflow Pattern

```
Complete milestone (15-20 min work)
  ↓
Update SESSION_LOG.md (5-10 lines, Checkpoint N)
  ↓
git add SESSION_LOG.md [other files if any]
  ↓
git commit -m "docs: Checkpoint N - [milestone]"
  ↓
git push origin [branch]
  ↓
Continue to next milestone
  ↓
Repeat pattern
```

**Result**: If CLI crashes, SESSION_LOG.md on remote shows:

- What was completed (✅ items)
- What was being worked on (⏳ status)
- What comes next (Next Steps)
- All analysis files committed so far

## Example: BC27 Error Handling Analysis (5 Checkpoints)

```
Checkpoint 1: After reading ALL 24+ docs (parallel) → Push
Checkpoint 2: After creating 3 of 7 topic docs → Push  
Checkpoint 3: After all 7 topic docs complete → Push
Checkpoint 4: After validating findings → Push
Checkpoint 5: After implementing fix → Push
```

**Overhead**: ~2-3 minutes across 5 checkpoints (3% of 90-minute session)
**Benefit**: 100% knowledge preservation (worth it!)

## Commit Message Pattern

```bash
# For checkpoints (documentation/analysis)
git commit -m "docs: Checkpoint N - [milestone achieved]"

# Examples:
git commit -m "docs: Checkpoint 1 - Complete doc reading (24+ links)"
git commit -m "docs: Checkpoint 2 - Core topic docs created (3 of 7)"
git commit -m "docs: Checkpoint 3 - All analysis docs complete"

# For implementation checkpoints
git commit -m "fix: Checkpoint 4 - [what was fixed]"
```

## Best Practices

✅ **DO**:

- Update SESSION_LOG.md every 15-20 minutes
- Keep checkpoint updates brief (10-20 lines)
- Commit analysis documents as they're created
- Push to remote after each checkpoint
- Include "Next Steps" so you know where to resume

❌ **DON'T**:

- Wait until end of session (risk losing everything)
- Write long checkpoint updates (defeats "minimal" goal)
- Skip pushing to remote (local commits = lost on crash)
- Forget to mark status (⏳ IN PROGRESS vs ✅ COMPLETE)

## Recovery Pattern

1. Check SESSION_LOG.md on remote (last checkpoint)
1. See "Status" field (⏳ = was in progress)
1. See "Next Steps" (what was planned)
1. Check committed files (analysis docs created so far)
1. Resume from last checkpoint

**See**: Teachable Moment #14 - CLI Crash Recovery using session context
