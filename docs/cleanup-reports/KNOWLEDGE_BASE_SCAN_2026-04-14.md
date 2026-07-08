# Knowledge Base Scan Report

**Date**: April 14, 2026 (Scan 1) / April 24, 2026 (Scan 2)
**Performed By**: Reviewer Agent  
**Scan Type**: Comprehensive Knowledge Base Status Check  
**Repository**: New-Project-Template

---

## 📊 Executive Summary

### Scan 1 — April 14, 2026

**Status**: ✅ **2 New Articles Integrated**

- **Total Articles (Before)**: 73
- **Total Articles (After)**: 75
- **New Articles Found**: 2
- **Successfully Integrated**: 2
- **Missing/Unintegrated**: 0

**Conclusion**: 2 unindexed AL-language knowledge articles were discovered in the root of `.github/docs/new-knowledge/`. Both were moved to the correct `al/` subdirectory and added to `INDEX.md`.

### Scan 2 — April 24, 2026

**Status**: ✅ **6 New Articles Integrated**

- **Total Articles (Before)**: 75
- **Total Articles (After)**: 81
- **New Articles Found**: 7
- **Already Indexed (file updated)**: 1 (`AL_PERMISSIONS_AND_PERMISSION_SETS.md`)
- **Successfully Integrated (new)**: 6
- **Missing/Unintegrated**: 0

**Conclusion**: 7 new AL-language knowledge articles were merged from `main` into the root of `.github/docs/new-knowledge/`. All 7 were relocated to the `al/` subdirectory; 6 were new INDEX.md entries. `AL_PERMISSIONS_AND_PERMISSION_SETS.md` was already indexed — the `al/` copy was updated with the newer version from `main`.

---

## 🔍 Scan Process

### Methodology

1. **Directory Scan**: Listed all `.md` files in `.github/docs/new-knowledge/` (root and subdirectories)
2. **Exclusion**: Filtered out infrastructure files (`INDEX.md`, `README.md`, `_KNOWLEDGE_TEMPLATE.md`)
3. **Cross-Reference**: Checked each file against `INDEX.md` entries
4. **Location Check**: Verified AL-specific files are in `al/` subdirectory (per repository convention)
5. **Integration**: Moved files to correct location, updated `INDEX.md` with new entries and statistics

### Tools Used

- File system scan via glob/ls
- Cross-reference check against `INDEX.md`
- Content analysis for categorization and tagging
- Git history to confirm when files were added

---

## 🆕 New Articles Integrated

### Scan 1 — April 14, 2026

#### 🎯 Patterns (1 new article)

| Filename | Location | Category | Date Added |
|----------|----------|----------|------------|
| `AL_RECORD_FIND_METHOD_PATTERNS.md` | moved: root → `al/` | Patterns | 2026-02-13 |

**Description**: Documents the `Record.Find()` method in AL Language — syntax, the `Which` parameter reference table, critical rules (key assignment, filters, silent failure on empty table in `OnNewRecord`), common patterns, and comparison with `FindFirst()`/`FindLast()`/`FindSet()`.

#### ⭐ Best Practices (1 new article)

| Filename | Location | Category | Date Added |
|----------|----------|----------|------------|
| `AL_TEST_PATTERNS_FROM_MICROSOFT.md` | moved: root → `al/` | Best Practices | 2026-02-13 |

**Description**: Analysis of Microsoft's standard AL test library patterns, covering test codeunit structure, error message testing, `LibraryERM`/`LibrarySales`/`LibraryRandom` usage, `Initialize()`+`TearDown()` lifecycle, and `TestPermissions` settings.

---

### Scan 2 — April 24, 2026

#### 🎯 Patterns (2 new articles)

| Filename | Location | Category | Date Added |
|----------|----------|----------|------------|
| `AL_ALLOW_IN_CUSTOMIZATIONS_PATTERN.md` | moved: root → `al/` | Patterns | 2026-04-17 |
| `AL_CARDPART_MULTICOLUMN_LAYOUT.md` | moved: root → `al/` | Patterns | 2026-04-17 |

**AL_ALLOW_IN_CUSTOMIZATIONS_PATTERN.md**: AllowInCustomizations property — values (ToBeClassified, AsReadOnly, AsReadWrite, Never), table vs field scope, analyzer warning when field not exposed on any page.

**AL_CARDPART_MULTICOLUMN_LAYOUT.md**: CardPart multi-column layout patterns — GridLayout = Rows is NOT supported in BC web client, correct approach using multiple group controls, 5 layout patterns with code examples.

#### 🔧 Workarounds (1 new article)

| Filename | Location | Category | Date Added |
|----------|----------|----------|------------|
| `AL_LC0020_APPLICATIONAREA_REDUNDANCY.md` | moved: root → `al/` | Workarounds | 2026-04-17 |

**Description**: LC0020 LinterCop rule — why redundant ApplicationArea declarations fire, correct fix (remove field-level declarations when page-level already declares the same value), bulk fix strategy.

#### ⭐ Best Practices (1 new article)

| Filename | Location | Category | Date Added |
|----------|----------|----------|------------|
| `AL_CLEAN_CODE_CHECKLIST.md` | moved: root → `al/` | Best Practices | 2026-04-17 |

**Description**: Consolidated AL clean code checklist — syntax gotchas, CodeCop rules, performance patterns, error handling, data/table patterns, UI patterns, testing patterns, and a pre-commit checklist.

#### 🐛 Bug Fixes (1 new article)

| Filename | Location | Category | Date Added |
|----------|----------|----------|------------|
| `AL_SOURCE_TABLE_TEMPORARY_COPY_GOTCHA.md` | moved: root → `al/` | Bug Fixes | 2026-04-14 |

**Description**: SourceTableTemporary + COPY runtime error — root cause (COPY requires both records temporary), fix options (remove SourceTableTemporary, use TransferFields loop, or pass pre-populated temp record via SetRecord).

#### 📚 Other (1 new article)

| Filename | Location | Category | Date Added |
|----------|----------|----------|------------|
| `AL_PAGE_TYPES_MODAL_DIALOG_GUIDE.md` | moved: root → `al/` | Other | 2026-04-17 |

**Description**: Reference guide for all AL page types — quick reference table, modal dialog behaviour, RunModal usage, ConfirmationDialog/PromptDialog patterns, page type selection guide.

#### 🔄 Updated (already indexed)

| Filename | Action |
|----------|--------|
| `AL_PERMISSIONS_AND_PERMISSION_SETS.md` | `al/` copy updated with newer version from `main` (added §8: New Object Creation Rule) |

---

## 📁 Location Corrections

### Scan 1 — April 14, 2026

Both files were found in the root of `.github/docs/new-knowledge/` but should be in the `al/` subdirectory per repository convention (all AL-specific knowledge lives under `al/`).

| File | Was | Now |
|------|-----|-----|
| `AL_RECORD_FIND_METHOD_PATTERNS.md` | `.github/docs/new-knowledge/` | `.github/docs/new-knowledge/al/AL_RECORD_FIND_METHOD_PATTERNS.md` |
| `AL_TEST_PATTERNS_FROM_MICROSOFT.md` | `.github/docs/new-knowledge/` | `.github/docs/new-knowledge/al/AL_TEST_PATTERNS_FROM_MICROSOFT.md` |

### Scan 2 — April 24, 2026

7 files were found in the root of `.github/docs/new-knowledge/` after merging from `main`.

| File | Was | Now |
|------|-----|-----|
| `AL_ALLOW_IN_CUSTOMIZATIONS_PATTERN.md` | `.github/docs/new-knowledge/` | `.github/docs/new-knowledge/al/AL_ALLOW_IN_CUSTOMIZATIONS_PATTERN.md` |
| `AL_CARDPART_MULTICOLUMN_LAYOUT.md` | `.github/docs/new-knowledge/` | `.github/docs/new-knowledge/al/AL_CARDPART_MULTICOLUMN_LAYOUT.md` |
| `AL_CLEAN_CODE_CHECKLIST.md` | `.github/docs/new-knowledge/` | `.github/docs/new-knowledge/al/AL_CLEAN_CODE_CHECKLIST.md` |
| `AL_LC0020_APPLICATIONAREA_REDUNDANCY.md` | `.github/docs/new-knowledge/` | `.github/docs/new-knowledge/al/AL_LC0020_APPLICATIONAREA_REDUNDANCY.md` |
| `AL_PAGE_TYPES_MODAL_DIALOG_GUIDE.md` | `.github/docs/new-knowledge/` | `.github/docs/new-knowledge/al/AL_PAGE_TYPES_MODAL_DIALOG_GUIDE.md` |
| `AL_PERMISSIONS_AND_PERMISSION_SETS.md` | `.github/docs/new-knowledge/` (updated) | `.github/docs/new-knowledge/al/AL_PERMISSIONS_AND_PERMISSION_SETS.md` |
| `AL_SOURCE_TABLE_TEMPORARY_COPY_GOTCHA.md` | `.github/docs/new-knowledge/` | `.github/docs/new-knowledge/al/AL_SOURCE_TABLE_TEMPORARY_COPY_GOTCHA.md` |

---

## 📊 Updated Statistics

| Category | Scan 1 Before | Scan 1 After | Scan 2 After |
|----------|---------------|--------------|--------------|
| 🎯 Patterns | 42 | 43 | 45 |
| 🔧 Workarounds | 1 | 1 | 2 |
| ✨ Solutions | 1 | 1 | 1 |
| ⭐ Best Practices | 27 | 28 | 29 |
| 🐛 Bug Fixes | 0 | 0 | 1 |
| 📚 Other | 2 | 2 | 3 |
| **Total** | **73** | **75** | **81** |

---

## ✅ Repository Health

- **INDEX.md**: Up to date — all 81 articles indexed
- **File locations**: All AL articles in `al/` subdirectory ✅
- **Agent articles**: All in `agents/` subdirectory ✅
- **Tools articles**: All in `tools/` subdirectory ✅
- **No broken links detected**
- **No stale entries detected**
- **Pending updates**: No new specs needed

---

## 🔮 Next Steps

No immediate action required. Repository is clean and up to date.

- **(Future)** Language variant files (C#, Java, TypeScript, Go) — see `pending-updates/INDEX.md` Low Priority section
