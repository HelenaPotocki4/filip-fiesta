# FEATURE: AL Language Knowledge Base — Comprehensive Expansion

**Status**: Implemented
**Priority**: Medium
**Estimated**: ~6h
**Created**: 2026-05-31
**Branch**: `feature/al-advanced-kb-expansion`

---

## Overview

The AL KB has 58 articles covering patterns, performance, error handling, events, and idioms but lacks foundational language-reference articles. This spec adds 10 articles covering the language fundamentals documented in Microsoft Learn that are currently absent from the KB.

---

## Articles to Create

| # | Filename | Topic | Category |
|---|----------|-------|----------|
| 1 | `AL_LANGUAGE_FUNDAMENTALS.md` | Control flow, loops, operators, ternary, begin..end, exit/break/continue | Best Practices |
| 2 | `AL_DATA_TYPES_PRIMITIVES_GUIDE.md` | Integer/Decimal/Date/DateTime/Boolean/Text/Code/Label/Option/Variant/RecordId | Best Practices |
| 3 | `AL_PROCEDURES_METHODS_GUIDE.md` | Procedure declaration, by-value vs var, return types, local/global, scope attribute | Best Practices |
| 4 | `AL_JSON_HANDLING_GUIDE.md` | JsonObject/JsonArray/JsonToken/JsonValue — build, parse, SelectToken, error handling | Best Practices |
| 5 | `AL_HTTP_CLIENT_INTEGRATION_GUIDE.md` | HttpClient, GET/POST/PATCH, headers, content, auth with SecretText | Best Practices |
| 6 | `AL_XML_HANDLING_GUIDE.md` | XmlDocument/XmlElement, namespaces, InStream/OutStream integration | Best Practices |
| 7 | `AL_EXTENSION_OBJECTS_GUIDE.md` | TableExtension, PageExtension, ReportExtension, EnumExtension — syntax, constraints | Best Practices |
| 8 | `AL_COLLECTIONS_ADVANCED_GUIDE.md` | List/Dictionary/Array full method reference, iteration, nested, performance | Best Practices |
| 9 | `AL_SECRETTEXT_SENSITIVE_DATA.md` | SecretText type, credential isolation, what not to log, scope rules | Patterns |
| 10 | `AL_NOTIFICATIONS_DIALOG_GUIDE.md` | Notification, Dialog, Message/Error/Confirm — when to use each | Best Practices |

---

## Cross-Reference Constraints

1. Article 2 — excludes TextBuilder, Dictionary, List, NumberSequence, Media (in AL_MODERN_DATA_TYPES_GUIDE.md)
2. Article 8 — covers how to use collections; references AL_MODERN_DATA_TYPES_GUIDE.md for selection rationale
3. Article 5 — references AL_SECRETTEXT_SENSITIVE_DATA.md for credentials; references AL_ROBUST_CODING_PRINCIPLES.md for retry/error philosophy
4. Article 9 — focuses on SecretText security pattern; does not re-cover HttpClient API (Article 5 owns that)
5. Article 3 — excludes event attributes ([IntegrationEvent]/[EventSubscriber], in AL_EVENT_SYSTEM_GUIDE.md)

---

## Registration

- Articles 1–8, 10 → Best Practices section in INDEX.md
- Article 9 → Patterns section in INDEX.md
- Stats update: Best Practices +9, Patterns +1, Total 185 → 195
- CONTENT_MAP.md: 5 articles → AL Architecture section, 3 → AL Integration, 1 → AL UI, 1 → AL Integration

---

## Validation

```powershell
(Get-ChildItem docs/articles/al/AL_*.md).Count   # expect 68
python -X utf8 .github/scripts/validate-knowledge-references.py
python -X utf8 .github/scripts/validate-template-config.py
```
