---
globs:
  - "**/*.md"
  - "docs/**"
  - "docs/manuals/**"
---

# Documentation Standards

## File Location Rules
- Technical documentation belongs in `docs/`
- User manuals belong in `docs/manuals/`
- Never create documentation in the project root (except README.md, SESSION_LOG.md)
- Never store permanent docs in session cache

## Documentation Quality
- Update docstrings, comments, and type hints for changed code
- Keep documentation consistent with implementation
- When implementation changes, update tests, docs, comments, and examples in the same pass

## INDEX.md Synchronization
When completing a spec:
- Move spec to `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD`
- Remove row from active priority section
- Add to "Recently Completed"
- Refresh "Last Updated" timestamp
- Verify no duplicate references remain
