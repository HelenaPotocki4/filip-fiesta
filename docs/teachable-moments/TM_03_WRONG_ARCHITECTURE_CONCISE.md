# Teachable Moment #3: Third Failed Approach - 22 Hours on Wrong Architecture (Feb 11, 2026)

## 🚨 Problem

BC27 posting modernization: THREE attempts failed before success. Third attempt: worked 22 hours (4 phases) on OLD codeunit (90023) which should NEVER be modified. Rule existed: "OLD = reference only, ALL work in NEW (90300), OLD will be DELETED after migration." This was the THIRD time this mistake happened.

## 🔍 Root Cause

1. **Rule not in persistent documentation**: Existed in conversations, not written docs. Session-to-session context loss.
1. **Specification ambiguity**: Spec said "modernizing RetailPostRetBET" (name of OLD code) without clarifying "OLD = reference only."
1. **Agent didn't ask when ambiguous**: Spec referenced OLD by name, should have asked "90023 or 90300?" but assumed literal interpretation.
1. **Systemic issue**: Third attempt, pattern repeated, shared responsibility (user + agent).

## ✅ Solution

1. **Complete revert**: Reverted 3 merge commits, deleted branch, restored OLD codeunit to original 3,129 lines
1. **Specification updated**: Added architecture clarification section at top: "OLD (90023) = reference only, NEW (90300) = where ALL work happens, OLD will be DELETED"
1. **Session conclusions mandated**: Every session MUST record conclusion (prevents context loss)
1. **Feature-specific rules in specs**: Temporary migration rules in specification, not copilot-instructions.md

## ✅ DO'S

1. **Document critical rules in specifications**: Not just conversations (written > conversational)
1. **Specs must clarify WHERE work happens**: Not just WHAT to do
1. **Ask when architecture is ambiguous**: If spec references OLD code by name → ASK USER which codebase
1. **Verify target architecture BEFORE starting**: Especially on 2nd/3rd attempts
1. **Record session conclusions**: Even brief notes prevent massive failures
1. **Feature-specific rules in specs**: Temporary/context-specific rules belong in specification
1. **Specification scope matters**: General patterns vs feature-specific constraints

## ❌ DON'TS

1. **DON'T assume spec means literal interpretation**: When spec says "RetailPostRetBET" → check clarification section
1. **DON'T let conversational rules stay conversational**: Document immediately in persistent location
1. **DON'T work on OLD code during migration**: OLD = reference only, NEW = work location
1. **DON'T skip architecture verification**: Check BEFORE starting work, not after
1. **DON'T ignore repeated failures**: Third attempt → systemic issue, deeper fix needed
1. **DON'T put temporary rules in global instructions**: Feature-specific → specification

## 📋 Pattern

```
BEFORE ANY CODE CHANGES (Migration Work):
1. Read specification architecture clarification section
2. Verify: OLD (reference) OR NEW (work location)?
3. If spec says old code name → Check clarification section
4. If unsure → ASK USER before proceeding
5. Never assume spec means what it says literally on OLD/NEW distinction

❌ WRONG: 
- Spec says "modernize RetailPostRetBET" → modify OLD code (90023)

✅ CORRECT:
- Spec says "modernize RetailPostRetBET" → Check clarification
- Clarification: "OLD = reference, NEW = work" → modify NEW code (90300)
```

## 💰 Cost

- **Time wasted**: 22 hours (8+3+4+7 hours across 4 phases)
- **Pure loss**: ~18 hours (after salvaging 4 hours of patterns)
- **Technical debt**: Complete revert, tests discarded, documentation archived

## 🔗 Full Analysis

See `.github/copilot-instructions.md` (original TM #3 with complete investigation, prevention strategies, mandatory pattern for BC27 work)
