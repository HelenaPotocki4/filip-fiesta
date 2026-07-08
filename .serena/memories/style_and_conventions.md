# Code Style & Conventions

## Language
Python 3.10+ (knowledge-mcp-server). No other languages in the active codebase (ui.html is vanilla JS).

## Naming
- `_snake_case` with leading underscore for all private module-level functions, variables, constants
- Public MCP tool functions: `snake_case` (no underscore prefix): `search_knowledge`, `get_pattern`, etc.
- Route handlers: `_route_<noun>_<verb>` e.g. `_route_scan_paths_get`, `_route_search_expansion_enabled`
- Loaders: `_load_<thing>()` pattern for reading config from DB meta table
- Savers: `_save_<thing>()` pattern

## Type Hints
- Used throughout for function signatures
- Return types annotated: `-> list[str]`, `-> JSONResponse`, `-> str`, `-> float`, etc.

## Docstrings
- MCP tool functions have full docstrings (shown to AI assistants)
- Helper functions have brief one-line docstrings
- Route handlers have one-line docstrings

## Error Handling
- All route handlers return `JSONResponse({"error": "..."}, status_code=NNN)`
- Helper functions return safe defaults on exception (e.g. `return []`, `return False`)
- Exceptions are logged at DEBUG level with `_logger.debug(f"func_name: {exc}")`

## Async
- Route handlers and MCP tools are `async def`
- Sync blocking work runs via `asyncio.to_thread()`
- Timeouts via `asyncio.wait_for()`

## SQLite Pattern
- All DB access via `with _conn() as conn:` context manager
- `sqlite3.Row` objects MUST be accessed inside the `with` block (they go invalid after close)
- Config stored in `meta` table as key/value strings

## Constants
- Module-level globals use ALL_CAPS with underscore prefix: `_QUERY_EXPANSION_ENABLED`, `_QUERY_EXPANSION_TIMEOUT`
- Mutable globals updated with `global` declaration in functions

## JS (ui.html)
- Vanilla JS, no framework
- Functions: `camelCase`
- Async fetch pattern with `await fetch(BASE + '/path', {...})`
- Template literals for HTML rendering
