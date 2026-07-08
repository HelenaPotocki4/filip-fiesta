# Serena-First Object Navigation Pattern

## Problem

When exploring code, agents often default to raw text search (`rg`/grep) even for object-level questions. This creates noisy results and misses symbol-aware context.

## Rule

> **For object/symbol work, use Serena first. Use `rg` only for broad text/docs scans.**

This applies especially to AL codebases where object identity (table/page/codeunit/enum names and procedure symbols) matters.

## Recommended Tool Order

1. **Locate file**: `serena-find_file`
1. **List symbols**: `serena-get_symbols_overview`
1. **Read exact symbol/body**: `serena-find_symbol` (include body if needed)
1. **Read focused ranges**: `serena-read_file`
1. **Broad text search only when needed**: `rg`

## Decision Matrix

- **Known object or procedure** → Serena tools
- **Need exact symbol structure/children** → Serena tools
- **Unknown phrase across docs/config/comments** → `rg`
- **Cross-repo keyword sweep with no symbol anchor** → `rg`

## Good Pattern

```text
Question: "How does OpenCashRegister work?"
1) serena-find_file(*RetailManagement*.Codeunit.al)
2) serena-get_symbols_overview(file)
3) serena-find_symbol("Retail Management-RetBET/OpenCashRegister", include_body=true)
```

## Anti-Pattern

```text
Question: "How does OpenCashRegister work?"
→ Start with rg "OpenCashRegister|cash register|open" across whole repo
```

The anti-pattern is slower, noisier, and less precise.

## Benefits

1. Faster path to relevant code
1. Better precision and less context noise
1. Cleaner, reproducible navigation workflow
1. Lower risk of missing the real symbol scope

## Checklist

- [ ] Did I start with Serena for object-level navigation?
- [ ] Did I use symbol overview before deep reads?
- [ ] Did I reserve `rg` for broad text/doc searches?
- [ ] Did I keep searches scoped to relevant paths?
