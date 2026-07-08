# Teachable Moment Compression Pattern

**Pattern Type**: Documentation Management\
**Applicability**: ANY project using Teachable Moments system\
**Problem Solved**: TMs become too verbose (150-300 lines), bloat instructions file\
**Target Format**: 50-60 lines per TM with link to detailed version

______________________________________________________________________

## The Problem

**Context**: Teachable Moments (TMs) document failures and learnings. Initial documentation is verbose:

- Long narratives about what happened
- Multiple code examples (20-50 lines each)
- Detailed explanations of root causes
- Extensive Do's/Don'ts lists with explanations
- Related sections and cross-references
- Meta-analysis and ROI calculations

**Result**: Single TM can reach 150-300 lines, causing:

- ❌ Instructions file bloat
- ❌ Hard to scan quickly
- ❌ Essential information buried
- ❌ Difficult to reference in conversation

**Example from BE-terna Retail**:

- TM #9 (Trust Git Root): 245 lines → needed compression
- TM #17 (Redundant Validation): 150 lines → needed compression
- TM #1 (Agent False Success): 142 lines → needed compression

______________________________________________________________________

## The Solution: 60-Line Compressed Format

### Structure (Target: 50-60 lines)

````markdown
### Teachable Moment #N: [Brief Title] (Date)

**Problem**: One-sentence description of what went wrong.

**Root Cause**: One-sentence explanation of why it happened.

**Solution**:
```[language]
// Compact code example (8-10 lines MAX)
// Show only essential pattern
````

**✅ DO:**

- Action 1 (concise, actionable)
- Action 2 (concise, actionable)
- Action 3 (concise, actionable)
- Action 4 (concise, actionable)
  [4-5 bullets maximum]

**❌ DON'T:**

- Anti-pattern 1 (what to avoid)
- Anti-pattern 2 (what to avoid)
- Anti-pattern 3 (what to avoid)
  [3-5 bullets maximum]

**Impact**: [Low/Medium/High/CRITICAL]

**Full Details**: [link to detailed doc]

````

**Total**: 50-60 lines (compressed from 150-300)

---

## Detailed Version Structure

Create separate detailed file: `docs/teachable-moments/TM_XX_*_DETAILED.md`

```markdown
# Teachable Moment #N: [Full Title] (Date)

## The Problem

[Full narrative about what happened]
[Multiple paragraphs, screenshots, etc.]

## Root Cause Analysis

[Detailed explanation]
[Why it happened]
[What was missed]

## The Solution

[Step-by-step fix]
[Multiple code examples with comments]
[Before/after comparisons]

## Lessons Learned

### ✅ DO's (Expanded):
- Action 1
  - Why this matters
  - When to apply
  - Example scenario
  
[Detailed explanations for each]

### ❌ DON'TS (Expanded):
- Anti-pattern 1
  - Why this fails
  - What happens
  - Example of failure
  
[Detailed explanations for each]

## Pattern Templates

[Reusable code templates]
[Checklists]
[Decision trees]

## Examples from Project

[Real code examples]
[Before/after diffs]
[Screenshots]

## Impact Assessment

[Time cost calculation]
[Prevention ROI]
[Frequency analysis]

## Related Teachable Moments

[Cross-references]
[Patterns in common]

## Meta Analysis

[Why this TM matters]
[How it fits larger patterns]
[Philosophical insights]

---

**Created**: [Date]
**Session**: [Context]
**Related**: [Other TMs, patterns]
````

**Size**: 200-600 lines (all original content preserved)

______________________________________________________________________

## Compression Workflow

### Step 1: Identify Large TMs

```powershell
# Find TMs over 70 lines
$content = Get-Content .github/copilot-instructions.md
$tms = @()
$inTM = $false
$currentTM = ""
$currentStart = 0

for ($i = 0; $i -lt $content.Count; $i++) {
    if ($content[$i] -match "^### Teachable Moment #(\d+):") {
        if ($inTM) {
            $tms += [PSCustomObject]@{
                Number = $currentTM
                Lines = $i - $currentStart
            }
        }
        $currentTM = $matches[1]
        $currentStart = $i
        $inTM = $true
    }
}

# Show targets
$largeTMs = $tms | Where-Object { $_.Lines -gt 70 } | Sort-Object Lines -Descending
$largeTMs | ForEach-Object {
    Write-Host "TM #$($_.Number): $($_.Lines) lines"
}
```

### Step 2: Create Detailed Version

1. **Extract ALL content** from original TM

1. **Expand with full context**:

   - Add narratives
   - Include all code examples
   - Detailed explanations for each Do/Don't
   - Add templates, checklists, decision trees
   - Include meta-analysis, ROI calculations

1. **Structure with sections**:

   - Use headings for navigation
   - Separate problem/solution/lessons
   - Group related content
   - Add cross-references

1. **Save as**: `docs/teachable-moments/TM_XX_[DESCRIPTIVE_NAME]_DETAILED.md`

### Step 3: Compress Original

1. **Problem**: Reduce narrative to 1 sentence

   ```
   Before: [3 paragraphs about what happened]
   After: "Agent reported success but files didn't exist (50% failure rate)."
   ```

1. **Root Cause**: Reduce to 1 sentence

   ```
   Before: [2 paragraphs explaining why]
   After: "Agents generated code in context without calling create() tool."
   ```

1. **Solution Code**: Keep ONLY essential pattern (8-10 lines)

   ```
   Before: [4 code blocks, 50+ lines total]
   After: [1 essential example, 8 lines]
   ```

1. **DO's**: Condense to 4-5 concise bullets

   ```
   Before: 
   - Action 1
     [Paragraph explanation]
     [Example]
     [Why it matters]

   After:
   - Action 1 (concise, actionable) - one line only
   ```

1. **DON'Ts**: Condense to 3-5 concise bullets

   ```
   Same condensing pattern as DO's
   ```

1. **Add Link**: Reference detailed version

   ```
   **Full Details**: docs/teachable-moments/TM_XX_*_DETAILED.md
   ```

### Step 4: Verify Compression

```
Checklist:
□ Total lines ≤60
□ Problem: 1 sentence
□ Root Cause: 1 sentence
□ Solution code: 8-10 lines max
□ DO's: 4-5 bullets, concise
□ DON'Ts: 3-5 bullets, concise
□ Link to detailed doc present
□ Essential information preserved
□ Actionable without reading detailed doc
```

______________________________________________________________________

## Parallel Compression Strategy

**For multiple TMs**: Use task tool with parallel agents

```javascript
// Compress 4 TMs simultaneously
task(agent_type='general-purpose', mode='background',
     description='Compress TM #1',
     prompt='''
     **GIT ROOT**: [absolute path]
     **FILE**: .github/copilot-instructions.md
     **TARGET**: docs/teachable-moments/TM_01_*_DETAILED.md
     
     Compress TM #1 from [current] to 55-60 lines:
     1. Read current TM #1
     2. Create detailed version (full content)
     3. Replace with compressed 60-line version
     4. Use format from TM #18 (39 lines, excellent example)
     
     PATTERN:
     - Problem (1 line)
     - Root Cause (1 line)
     - Solution code (8-10 lines)
     - DO's (4-5 bullets)
     - DON'Ts (3-5 bullets)
     - Impact (1 line)
     - Link to detailed
     
     Begin now.
     ''')

// Launch agents 2, 3, 4 for TMs #7, #14, #16 simultaneously
```

**Time Savings**: 4 TMs in 10-15 minutes (vs 40-60 minutes sequential)

______________________________________________________________________

## What to Keep in Compressed Version

### ✅ MUST Keep (Essential Quick Reference):

- **Problem statement** - What went wrong (1 sentence)
- **Root cause** - Why it happened (1 sentence)
- **Solution pattern** - How to fix (code example, 8-10 lines)
- **DO's** - Correct actions (4-5 bullets)
- **DON'Ts** - Avoid these (3-5 bullets)
- **Impact level** - Severity/frequency
- **Link** - To detailed documentation

### ❌ Move to Detailed Version (Not Essential):

- Long narratives and backstories
- Multiple code examples
- Detailed explanations of each Do/Don't
- Templates and checklists
- ROI calculations
- Meta-analysis
- Related sections
- Historical context
- Philosophical insights
- Verbose "why it matters" sections

______________________________________________________________________

## Examples

### Before Compression (TM #9 - 245 lines)

```markdown
### Teachable Moment #9: Trust Git Root, Not Session Context (Feb 11, 2026)

🚨 PROBLEM:** Modified files in WRONG repository. User: "Can .git be your guiding star?" → YES!

[3 paragraphs about what happened]
[Code example 1: Wrong approach - 20 lines]
[Code example 2: Correct approach - 25 lines]
[Root cause analysis - 4 paragraphs]
[Solution pattern - 30 lines]
[DO's section - 15 bullets with explanations]
[DON'Ts section - 12 bullets with explanations]
[Pattern templates - 40 lines]
[Gitignored resources section - 25 lines]
[Related TMs - 10 lines]
[Decision guide - 30 lines]

Total: 245 lines
```

### After Compression (63 lines)

````markdown
### Teachable Moment #9: Trust Git Root, Not Session Context (Feb 11, 2026)

**Problem**: Modified files in wrong repository - session context path from different computer.

**Root Cause**: Trusted session context path instead of discovering git root dynamically.

**Solution**:
```powershell
# Always discover git root first
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')  # Windows
$filePath = Join-Path $gitRoot "relative\path\to\file"
````

**✅ DO:**

- Discover git root with `git rev-parse --show-toplevel`
- Build ALL paths from git root (Join-Path)
- Verify with `git status` after edits
- Convert to Windows paths if needed

**❌ DON'T:**

- Trust session context paths (different computer/session)
- Hardcode repository paths (breaks portability)
- Use relative paths without verifying location
- Skip verification (silent failures waste time)

**Impact**: Medium - Prevents wrong-location edits, universal for multi-computer development

**Full Details**: docs/teachable-moments/TM_09_TRUST_GIT_ROOT_DETAILED.md

```

**Savings**: 245 → 63 lines (74% reduction, 182 lines saved)

---

## Success Metrics

**Target Achievement**:
- ✅ Each TM ≤60 lines
- ✅ 60-80% size reduction per TM
- ✅ Essential info preserved
- ✅ Actionable without reading detailed doc
- ✅ Detailed version comprehensive

**Quality Indicators**:
- ✅ Problem/cause clear in 2 sentences
- ✅ Solution code is minimal working example
- ✅ DO's/DON'Ts are actionable
- ✅ Link works and detailed doc exists
- ✅ Original content preserved (nothing lost)

---

## When to Use This Pattern

**Triggers**:
- ✅ TM exceeds 70 lines
- ✅ Instructions file approaching size limit
- ✅ TM has long narratives/examples
- ✅ Essential info buried in verbose text
- ✅ Compression project underway

**Don't Use When**:
- ❌ TM already ≤60 lines
- ❌ TM is recent (< 1 week old, may need expansion)
- ❌ No detailed patterns to extract
- ❌ TM is unique/one-off (compression may lose value)

---

## Integration with Instructions Compression

This pattern is **Phase 1** of the larger INSTRUCTIONS_COMPRESSION_WORKFLOW:

1. **Phase 1**: Compress TMs (this pattern) → 5-10% reduction
2. Phase 2: Extract code patterns → 10-15% reduction
3. Phase 3: Extract workflow guides → 25-35% reduction
4. Phase 4a: Additional TM compression (second pass)
5. Phase 4b: Extract references → 3-5% reduction

**See**: `INSTRUCTIONS_COMPRESSION_WORKFLOW.md` for complete process

---

## Related Patterns

- **INSTRUCTIONS_COMPRESSION_WORKFLOW.md** - Full 5-phase compression process
- **SESSION_LOG_COMPRESSION_WORKFLOW.md** - Similar for session logs
- **PARALLEL_TASK_DELEGATION_PATTERN.md** - How to compress multiple TMs simultaneously

---

## Meta: Why This Pattern Matters

**Problem Frequency**: MEDIUM - Projects with TMs accumulate verbose documentation  
**Impact**: LOW-MEDIUM - Part of larger compression effort  
**Prevention**: Compress TMs when created (write compressed, link to detailed)  
**ROI**: Low individual, high when done in bulk (Phase 1 of compression)

**The Universal Truth**:
> "Teachable Moments are valuable, but verbosity buries the lesson. Compress to essence, preserve details elsewhere."

---

**Pattern Verified**: February 15, 2026 (BE-terna Retail project)  
**Results**: 4 TMs compressed (467 → 204 lines, 56% reduction) in 15 minutes  
**Reusability**: 100% - Any project with Teachable Moments system
```
