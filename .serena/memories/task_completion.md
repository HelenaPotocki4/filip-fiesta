# Task Completion Checklist

When a coding task is finished in this repo:

1. **Verify server starts** — run `.\start.ps1 -ShowLog` and confirm no errors on startup
2. **Test via dashboard** — open http://localhost:9130/ui and exercise the changed feature
3. **Check for syntax errors** — `.\.venv\Scripts\python -m py_compile server.py`
4. **Update version** — bump `knowledge-mcp-server/pyproject.toml` version if releasing
5. **Update CHANGELOG** — add entry to `knowledge-mcp-server/CHANGELOG.md`
6. **Update SESSION_LOG.md** — document what changed, files modified, test results
7. **Git workflow**:
   - Always work on a feature branch (never commit to `main`)
   - `git add . && git commit -m "type: description"`
   - `git push origin branch-name`
   - `gh pr create` if ready for review
8. **Spec management** — if implementing a spec from `docs/specs/pending/`, move it to `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD` suffix

## No automated test suite
Testing is manual via the dashboard UI and MCP tool calls. Be thorough in smoke-testing changed functionality.
