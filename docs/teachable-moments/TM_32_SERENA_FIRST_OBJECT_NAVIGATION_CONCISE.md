# Teachable Moment #32: Serena-First for Object/Symbol Navigation (Mar 21, 2026)

**🚨 Problem**: I used broad text search (`rg`/grep) to inspect AL objects and procedures instead of using Serena’s symbol tools first.

**🔍 Root Cause**: Tooling habit drift. I defaulted to raw text search even when the task was object-level (tables/pages/codeunits/procedures), which made navigation noisier and less reliable.

**✅ Solution**: For code exploration, use **Serena first** and keep `rg` for broad text/doc scans.

**Correct tool order for this repo**:

1. `serena-find_file` (locate AL object file)
1. `serena-get_symbols_overview` (see object/procedure names)
1. `serena-find_symbol` / `serena-read_file` (read exact object/procedure)
1. `rg` only for unknown text patterns across many files/docs

**✅ DO's**:

1. Use Serena for object/symbol reading (AL tables/pages/codeunits/enums/procedures)
1. Use Serena before editing to confirm exact symbol names and scope
1. Use `rg` only for broad keyword hunting, docs, or unknown string origins
1. Keep searches scoped to relevant paths and symbols

**❌ DON'Ts**:

1. Don’t use `rg` as the primary tool for known object-level navigation
1. Don’t skip symbol overview when procedure/object names are known
1. Don’t treat object inspection as raw text search by default

**📋 Pattern**:

```text
Need AL object/procedure context?
  → Serena tools first (find_file → symbols_overview → find_symbol/read_file)
Need broad unknown text or docs search?
  → rg
```

**🔗 Agnostic Pattern**: `.github/Agnostic Instructions/SERENA_FIRST_OBJECT_NAVIGATION_PATTERN.md`
