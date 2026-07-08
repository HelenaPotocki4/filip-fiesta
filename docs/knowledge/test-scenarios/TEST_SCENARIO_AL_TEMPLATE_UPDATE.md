# Test Scenario: AL Language Template Update
**Doc Type**: Knowledge

**Date Created**: January 23, 2026\
**Feature**: AL Language Guidelines and Modern Development Patterns\
**Status**: Ready for Testing

______________________________________________________________________

## Overview

This test scenario validates the comprehensive AL Language (Business Central) guidelines added to the project template. The update includes modern development patterns, code analyzers, and best practices from alguidelines.dev, Microsoft docs, AppSource Cop, and Stefan Maron's tools.

## What Changed

### 1. .github/copilot-instructions.md

- **Added**: 600+ lines of AL Language specific guidelines
- **Location**: New section "AL Language Specific Guidelines" after the Enums section
- **Key Content**:
  - Modern app.json structure for BC 27.0
  - Code analyzers (CodeCop, AppSourceCop, UICop, PerTenantExtensionCop)
  - Interfaces (modern approach) vs Events (legacy pattern)
  - DataClassification (GDPR compliance)
  - Performance optimization, testing, deployment

### 2. .github/language-variants/README.md

- **Added**: AL Language / Business Central variant entry
- **Updated**: Decision matrix with BC-specific criteria
- **Added**: AL architecture mapping and learning resources

______________________________________________________________________

## Test Steps

### Step 1: Review AL Language Guidelines Section

**Action**: Open `.github/copilot-instructions.md` and locate the "AL Language Specific Guidelines" section (around line 1080)

**What to Verify**:

- [ ] Section exists and is clearly marked "For Business Central / AL Language Development Only"
- [ ] Key resources are listed (alguidelines.dev, Microsoft docs, AppSource Cop, Stefan Maron)
- [ ] app.json example is present with BC 27.0 versions
- [ ] All code analyzer types are documented (CodeCop, AppSourceCop, UICop, PerTenantExtensionCop)

**Expected Result**: Section is comprehensive and well-organized

______________________________________________________________________

### Step 2: Verify Modern Approach - Interfaces

**Action**: Scroll to the "Interfaces and Extensibility (Modern Approach)" subsection

**What to Verify**:

- [ ] Interfaces are clearly marked as RECOMMENDED/modern approach
- [ ] Warning icon (⚠️) is present emphasizing interfaces over events
- [ ] Interface example includes:
  - Interface definition (`interface "IData Processor"`)
  - Implementation codeunits (Standard and Advanced)
  - Enum-based interface implementation pattern
  - Consumer code showing usage
- [ ] Benefits of interfaces are listed (type-safe, discoverable, testable, extensible)
- [ ] Code examples have clarifying comments about placeholder types

**Expected Result**: Interfaces are positioned as the primary, recommended pattern

______________________________________________________________________

### Step 3: Verify Events Marked as Legacy

**Action**: Scroll to the "Events (Legacy Pattern)" subsection

**What to Verify**:

- [ ] Section is clearly marked as "Legacy Pattern - Use Only When Necessary"
- [ ] Warning icon (⚠️) is present
- [ ] Clear guidance on when events should be used:
  - Integrating with older BC base application code
  - Multiple independent extensions need to hook into same point
  - Fire-and-forget notification pattern
- [ ] Limitations of events are documented
- [ ] Migration strategy is provided: "Use interfaces for all new code"
- [ ] Event subscriber example is present but de-emphasized

**Expected Result**: Events are clearly positioned as older pattern to avoid in new code

______________________________________________________________________

### Step 4: Verify Code Analyzer Documentation

**Action**: Review the "AL Code Analyzers" subsection

**What to Verify**:

- [ ] All 4 analyzer types are documented:
  - CodeCop (CA prefix)
  - AppSourceCop (AS prefix)
  - UICop (AW prefix)
  - PerTenantExtensionCop (PTE prefix)
- [ ] Common rules are listed for each analyzer
- [ ] settings.json configuration example is present
- [ ] ruleset.json configuration example is present

**Expected Result**: Comprehensive analyzer documentation

______________________________________________________________________

### Step 5: Verify app.json Template

**Action**: Review the "app.json Structure" subsection

**What to Verify**:

- [ ] Complete app.json example is present
- [ ] Uses BC 27.0 versions (`"platform": "27.0.0.0"`, `"application": "27.0.0.0"`)
- [ ] Dependencies include System Application and Base Application
- [ ] `"runtime": "11.0"` (latest)
- [ ] `"target": "Cloud"` (modern approach)
- [ ] `"features": ["NoImplicitWith"]` (best practice)
- [ ] Key properties are explained below the example

**Expected Result**: Modern, production-ready app.json template

______________________________________________________________________

### Step 6: Verify DataClassification Examples

**Action**: Review the "DataClassification (GDPR Compliance)" subsection

**What to Verify**:

- [ ] ALWAYS directive is present emphasizing requirement
- [ ] Code example shows DataClassification on all fields
- [ ] All 8 DataClassification values are listed with descriptions:
  - CustomerContent
  - EndUserIdentifiableInformation
  - EndUserPseudonymousIdentifiers
  - AccountData
  - OrganizationIdentifiableInformation
  - CompanyConfidential
  - SystemMetadata
  - ToBeClassified

**Expected Result**: Clear GDPR compliance guidance

______________________________________________________________________

### Step 7: Verify Security Best Practices

**Action**: Review the "AL Deployment" subsection

**What to Verify**:

- [ ] SkipVerification flag is marked as "DEVELOPMENT ONLY"
- [ ] PRODUCTION comment emphasizes "Always verify apps"
- [ ] Security warnings are clear and visible
- [ ] CI/CD pipeline example is present
- [ ] AppSource submission guidance is included

**Expected Result**: Security emphasized throughout deployment section

______________________________________________________________________

### Step 8: Verify Language Variants Update

**Action**: Open `.github/language-variants/README.md` and search for "AL Language"

**What to Verify**:

- [ ] AL Language / Business Central section exists
- [ ] Status is "Planned for v2.2.0"
- [ ] Tech stack is listed (BC Web Client, AL Tables, AL Test Framework, etc.)
- [ ] "Best For" section mentions ERP, AppSource, multi-tenant, etc.
- [ ] Target Features include built-in multi-tenancy, GDPR compliance, XLifF translations, etc.
- [ ] AL is added to decision matrix with BC-specific criteria
- [ ] AL architecture mapping shows: Pages → Codeunits → Tables
- [ ] AL resources section includes all reference links

**Expected Result**: AL Language fully integrated into language variants documentation

______________________________________________________________________

### Step 9: Verify Code Syntax Correctness

**Action**: Review AL code examples for correct syntax

**What to Verify**:

- [ ] Assignment operator is `:=` (not `=`)
- [ ] All variable declarations are present
- [ ] Field syntax uses proper quotes: `field(1; "Field Name"; Type)`
- [ ] Procedure syntax is correct
- [ ] Enum syntax is correct with Extensible = true
- [ ] Interface syntax is correct
- [ ] Comments indicate placeholder types where needed

**Expected Result**: All code examples use correct AL syntax

______________________________________________________________________

### Step 10: Verify Reference Links

**Action**: Check that all requested resources are referenced

**What to Verify**:

- [ ] alguidelines.dev is linked in "Key Resources" section
- [ ] Microsoft BC Developer docs link is present
- [ ] AppSource Cop link is present
- [ ] Stefan Maron's GitHub is referenced
- [ ] Links are present in both copilot-instructions.md and .github/language-variants/README.md

**Expected Result**: All requested resources are incorporated and accessible

______________________________________________________________________

## Success Criteria

✅ **Pass**: All checkboxes above are checked and content is accurate, comprehensive, and follows modern AL best practices

❌ **Fail**: Any critical information is missing, incorrect syntax, or interfaces are not properly prioritized over events

______________________________________________________________________

## Notes for Reviewer

### Key Priorities to Validate:

1. **Interfaces over Events**: This is the most critical update - ensure interfaces are CLEARLY positioned as the modern, recommended approach
1. **Security**: SkipVerification and production deployment warnings must be prominent
1. **GDPR**: DataClassification must be emphasized as required, not optional
1. **Modern BC**: All examples use BC 27.0 and latest runtime (11.0 or 12.0)
1. **Code Quality**: All code examples must compile (or have clear placeholders indicated)

### Optional Enhancements (Future):

- Create standalone `.github/language-variants/al/` directory with complete working template
- Add more interface implementation examples (factory pattern, strategy pattern)
- Add AL-specific GitHub Actions workflow examples
- Add XLifF translation workflow documentation

______________________________________________________________________

## Feedback

After testing, please provide feedback on:

1. ✅ Are the guidelines clear and comprehensive?
1. ✅ Is the modern approach (interfaces) clearly emphasized?
1. ✅ Are code examples helpful and accurate?
1. ✅ Is anything missing from the requested resources?
1. ✅ Would you like any additional examples or clarifications?

______________________________________________________________________

**Test Completed**: \_\_\_\_\_\_\_\_\_\_\_\
**Tester**: \_\_\_\_\_\_\_\_\_\_\_\
**Result**: [ ] Pass / [ ] Fail\
**Comments**: \_\_\_\_\_\_\_\_\_\_\_
