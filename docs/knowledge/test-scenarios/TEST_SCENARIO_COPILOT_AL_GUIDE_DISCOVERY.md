# Test Scenario: GitHub Copilot AL Guide Discovery
**Doc Type**: Knowledge

**Scenario**: Verify GitHub Copilot can discover and use `docs/languages/AL_LANGUAGE_GUIDE.md` when answering AL-specific questions after Phase 1 modularization.

**Version**: 1.0\
**Date**: February 3, 2026\
**Purpose**: Validate that extracting AL content to a separate file doesn't break Copilot's ability to provide AL-specific guidance.

______________________________________________________________________

## Test Overview

### Objective

Confirm that GitHub Copilot AI agents can:

1. **Discover** the AL Language Guide in `docs/languages/AL_LANGUAGE_GUIDE.md`
1. **Load** and reference its content when answering AL-specific questions
1. **Provide accurate guidance** based on the extracted content
1. **Navigate** between main instructions and AL guide via cross-references

### Success Criteria

- ✅ Copilot responds to AL-specific questions with content from AL_LANGUAGE_GUIDE.md
- ✅ Copilot cites or clearly uses AL guide content (not generic answers)
- ✅ Responses are as accurate as before the extraction
- ✅ Cross-references in main copilot-instructions.md work correctly
- ✅ No degradation in answer quality or completeness

### Failure Indicators

- ❌ Copilot gives generic answers instead of AL-specific guidance
- ❌ Copilot doesn't mention or cite AL_LANGUAGE_GUIDE.md
- ❌ Responses contradict content in AL guide
- ❌ Copilot says it can't find AL-specific information
- ❌ Quality of answers noticeably worse than before extraction

______________________________________________________________________

## Pre-Test Setup

### Prerequisites

- [ ] Phase 1 complete: AL content extracted to `docs/languages/AL_LANGUAGE_GUIDE.md`
- [ ] Main copilot-instructions.md updated with AL reference section
- [ ] `docs/languages/README.md` created
- [ ] GitHub Copilot extension active in VS Code
- [ ] Test repository is this template repository

### Environment Setup

```bash
# 1. Ensure you're on the optimization branch
git checkout copilot/update-copilot-instructions-optimization

# 2. Verify AL guide exists
ls -lh docs/languages/AL_LANGUAGE_GUIDE.md

# 3. Check line count (should be ~2,457 lines)
wc -l docs/languages/AL_LANGUAGE_GUIDE.md

# 4. Verify main file reduced (should be ~4,117 lines, down from 6,538)
wc -l .github/copilot-instructions.md

# 5. Open VS Code in repository root
code .
```

______________________________________________________________________

## Test Cases

### Test Case 1: BC 27 ErrorInfo Pattern Discovery

**Context**: ErrorInfo pattern is a critical BC 27+ feature covered extensively in AL guide.

**Test Steps**:

1. Open GitHub Copilot Chat in VS Code (Ctrl+Alt+I or Cmd+Alt+I)
1. Ask: *"Explain the BC 27 ErrorInfo pattern for error handling in AL Language"*
1. Observe response

**Expected Behavior**:

- Copilot mentions ErrorInfo properties (Title, Message, DetailedMessage, RecordId, etc.)
- Copilot emphasizes Labels requirement (no hardcoded text)
- Copilot explains difference from old Error() pattern
- Copilot may cite or reference AL_LANGUAGE_GUIDE.md

**Pass Criteria**:

- [ ] Response includes ErrorInfo-specific details
- [ ] Response mentions Labels requirement
- [ ] Response differentiates from legacy Error() pattern
- [ ] Answer quality matches pre-extraction guidance

**Example Good Response**:

> "In BC 27+, use ErrorInfo with Labels for all error messages. Create ErrorInfo object, set Title (short error title), Message (primary error), DetailedMessage (troubleshooting steps). Always use Labels with Comment parameter for placeholders. Example: `ErrorInfo.Title := TitleLbl; ErrorInfo.Message := StrSubstNo(MessageLbl, DocNo);` Never use hardcoded strings - this is MANDATORY in AL."

**Example Bad Response** (should fail test):

> "You can use Error() to display error messages in AL. Just call Error('Your message here')."

______________________________________________________________________

### Test Case 2: Interfaces vs Events Discovery

**Context**: Interfaces vs Events is a modern AL pattern (BC 20+) covered in AL guide.

**Test Steps**:

1. Open GitHub Copilot Chat
1. Ask: *"Should I use interfaces or events for extensibility in AL Language? Which is the modern pattern?"*
1. Observe response

**Expected Behavior**:

- Copilot recommends **Interfaces** as modern pattern (BC 20+)
- Copilot explains Events are legacy pattern (still valid for BC base app integration)
- Copilot lists benefits of interfaces (type-safe, discoverable, testable, etc.)
- Copilot mentions when to use each pattern

**Pass Criteria**:

- [ ] Response recommends Interfaces as modern approach
- [ ] Response identifies Events as legacy (with valid use cases)
- [ ] Response lists at least 3 benefits of interfaces
- [ ] Answer aligns with AL guide content

**Example Good Response**:

> "Use **Interfaces** for extensibility in modern AL (BC 20+). They're type-safe, compile-time checked, and easier to test. Events are the legacy pattern - only use them for: 1) BC base app integration (subscribing to BC events), 2) multiple independent observers, 3) fire-and-forget notifications. Interfaces are preferred for swappable logic, return values, and single implementation selection."

______________________________________________________________________

### Test Case 3: Context Codeunit Pattern Discovery

**Context**: Context Codeunits are a BC 27+ pattern from E-Document Core (Microsoft reference implementation).

**Test Steps**:

1. Open GitHub Copilot Chat
1. Ask: *"What is the Context Codeunit pattern in AL Language BC 27? When should I use it?"*
1. Observe response

**Expected Behavior**:

- Copilot explains Context Codeunits as state management objects
- Copilot mentions Microsoft E-Document Core as reference implementation
- Copilot explains benefits (cleaner signatures, extensibility, type safety)
- Copilot provides usage examples or mentions when to use it

**Pass Criteria**:

- [ ] Response defines Context Codeunits correctly
- [ ] Response mentions cleaner interface signatures benefit
- [ ] Response explains when to use (>3 parameters, related state)
- [ ] Answer demonstrates knowledge from AL guide

**Example Good Response**:

> "Context Codeunits are state management objects passed between interface implementations (BC 27+ pattern from Microsoft E-Document Core). They encapsulate runtime data and provide clean signatures (5-6 params → 1 context). Use when: interface has >3 parameters, parameters are logically related, or you anticipate adding more state. Benefits: cleaner signatures, type safety, extensibility without breaking interfaces."

______________________________________________________________________

### Test Case 4: AL Code Analyzers Discovery

**Context**: AL has 4 main analyzers (CodeCop, AppSourceCop, UICop, PerTenantExtensionCop) covered in AL guide.

**Test Steps**:

1. Open GitHub Copilot Chat
1. Ask: *"What are the AL code analyzers and what do they check?"*
1. Observe response

**Expected Behavior**:

- Copilot lists all 4 analyzers with their prefixes
- Copilot explains what each analyzer validates
- Copilot mentions common rules for each
- Copilot may reference configuration in settings.json

**Pass Criteria**:

- [ ] Response lists all 4 analyzers (CodeCop CA, AppSourceCop AS, UICop AW, PerTenantExtensionCop PTE)
- [ ] Response explains purpose of each analyzer
- [ ] Response mentions at least 2 common rules
- [ ] Answer depth matches AL guide content

**Example Good Response**:

> "AL has 4 main analyzers: 1) CodeCop (CA prefix) - Best practices, 2) AppSourceCop (AS prefix) - AppSource compliance, breaking changes, 3) UICop (AW prefix) - UI design guidelines, 4) PerTenantExtensionCop (PTE prefix) - Per-tenant extension compatibility. Common rules: CA0013 (avoid WITH), AS0001 (breaking changes), AW0001 (UsageCategory for searchability), PTE0001 (object ID ranges)."

______________________________________________________________________

### Test Case 5: Cross-Reference Navigation

**Context**: Main copilot-instructions.md should reference AL guide with working links.

**Test Steps**:

1. Open `.github/copilot-instructions.md` in VS Code
1. Search for "AL Language" section (around line 1675)
1. Verify link to `AL_LANGUAGE_GUIDE.md` exists
1. Click the link in VS Code
1. Verify it opens the AL guide correctly

**Expected Behavior**:

- Link to AL guide is present in main instructions
- Link format is correct (`docs/languages/AL_LANGUAGE_GUIDE.md`)
- Clicking link opens AL guide in VS Code
- Quick reference section lists key AL topics

**Pass Criteria**:

- [ ] Link to AL guide exists in main copilot-instructions.md
- [ ] Link opens AL_LANGUAGE_GUIDE.md when clicked
- [ ] Quick reference section is clear and helpful
- [ ] Cross-reference navigation works smoothly

______________________________________________________________________

### Test Case 6: Inline Copilot Suggestions (Context Test)

**Context**: Verify Copilot uses AL guide for inline code suggestions.

**Test Steps**:

1. Create a test `.al` file in the repository:
   ```al
   codeunit 50100 "Test Error Handling"
   {
       procedure ShowError()
       begin
           // Type: Error(
           // Wait for Copilot suggestion
       end;
   }
   ```
1. Position cursor after `Error(` and wait for Copilot suggestion
1. Observe if Copilot suggests ErrorInfo pattern or old Error() pattern

**Expected Behavior**:

- Copilot suggests modern ErrorInfo pattern (BC 27+)
- Copilot suggests using Labels, not hardcoded strings
- Copilot autocompletes with proper ErrorInfo structure

**Pass Criteria**:

- [ ] Copilot suggests ErrorInfo instead of simple Error('text')
- [ ] Suggestion includes Label usage
- [ ] Suggestion aligns with AL guide patterns

**Note**: This test may be less reliable as inline suggestions depend on multiple factors. Focus on Chat-based tests for primary validation.

______________________________________________________________________

## Post-Test Validation

### Validation Checklist

After running all test cases:

- [ ] At least 4 out of 5 Chat test cases passed
- [ ] Cross-reference navigation works
- [ ] No degradation in answer quality observed
- [ ] Copilot can find AL-specific guidance consistently
- [ ] Responses align with AL guide content

### If Tests Fail

**Possible Causes**:

1. **Copilot not indexing new file structure** - May need time for GitHub to index changes
1. **Cross-reference links broken** - Check relative paths
1. **Content loss during extraction** - Compare original vs extracted content
1. **Copilot context window issues** - File may still be too large for some queries

**Debugging Steps**:

1. Verify AL guide file exists and is committed
1. Check file sizes (main file should be ~4,117 lines, AL guide ~2,457 lines)
1. Compare content: `diff` original AL section vs AL_LANGUAGE_GUIDE.md
1. Test with fresh repository clone
1. Wait 15-30 minutes for GitHub to index changes, then retry

**Rollback Plan**:
If tests consistently fail and answers are significantly worse:

1. Restore original `.github/copilot-instructions.md` from backup
1. Document failure reasons
1. Investigate root cause before re-attempting
1. Consider alternative modularization strategy

______________________________________________________________________

## Test Results Template

**Date**: [Test Date]\
**Tester**: [Your Name]\
**Branch**: copilot/update-copilot-instructions-optimization\
**Commit**: [Git Commit SHA]

### Test Summary

| Test Case                 | Status                         | Notes |
| ------------------------- | ------------------------------ | ----- |
| TC1: ErrorInfo Pattern    | ⏳ Not Run / ✅ Pass / ❌ Fail |       |
| TC2: Interfaces vs Events | ⏳ Not Run / ✅ Pass / ❌ Fail |       |
| TC3: Context Codeunits    | ⏳ Not Run / ✅ Pass / ❌ Fail |       |
| TC4: AL Analyzers         | ⏳ Not Run / ✅ Pass / ❌ Fail |       |
| TC5: Cross-References     | ⏳ Not Run / ✅ Pass / ❌ Fail |       |
| TC6: Inline Suggestions   | ⏳ Not Run / ✅ Pass / ❌ Fail |       |

**Overall Result**: ⏳ Not Run / ✅ Pass / ❌ Fail

**Pass Rate**: X/6 tests passed

### Observations

**What Worked Well**:

- [List successful aspects]

**Issues Found**:

- [List any problems encountered]

**Recommendations**:

- [Suggestions for improvement]

______________________________________________________________________

## Success Metrics

**Phase 1 is considered successful if**:

- ✅ 4+ out of 5 Chat test cases pass
- ✅ Cross-reference navigation works correctly
- ✅ No significant degradation in answer quality
- ✅ File size reduction achieved (~2,421 lines removed from main file)
- ✅ AL guide properly structured and accessible

**If successful**, proceed to Phase 2 (Domain Guides).\
**If not successful**, investigate issues and refine before continuing.

______________________________________________________________________

**Last Updated**: February 3, 2026\
**Test Scenario Version**: 1.0\
**Related Specification**: UPDATE_COPILOT_INSTRUCTIONS_OPTIMIZATION_SPEC.md
