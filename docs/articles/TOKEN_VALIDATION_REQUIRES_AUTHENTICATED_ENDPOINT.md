# Pattern: Token Validation Must Use an Authenticated Endpoint

**Category**: Security / Auth Patterns\
**Doc Type**: Knowledge
**Date**: 2026-06-02

## Problem

`initAdmin()` in the Knowledge MCP Server dashboard restores a saved admin token from `localStorage` and validates it by calling `GET /scan-paths`:

```javascript
const r = await fetch(BASE + '/scan-paths', {
  headers: { 'X-Settings-Token': tokenFromStorage }
});
if (r.ok) {   // always true — /scan-paths has no auth check
  _settingsToken = tokenFromStorage;
  applyNavVisibility(true);   // admin nav unlocked for any string
}
```

`GET /scan-paths` requires no token and always returns `200 OK`. So **any** string stored in `km_token` localStorage — including expired tokens, manually injected values, or tokens from a different server instance — passes this check and visually unlocks the admin navigation.

The actual data operations are still protected server-side (they 401 and call `lockAdmin()`), but the logic is broken: the token validation call doesn't validate the token.

## Root Cause

The endpoint used for validation (`/scan-paths`) was not chosen because it validates auth — it was chosen because it's the first thing `initAdmin` needs to load. Convenience overrode correctness.

## Solution

Use a dedicated lightweight auth-check endpoint that does **only** token validation:

```python
@mcp.custom_route("/auth-check", methods=["GET"])
async def _route_auth_check(request: Request) -> JSONResponse:
    """Validate session token. Returns 200 if valid, 401 if not."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    return JSONResponse({"ok": True})
```

```javascript
async function initAdmin() {
  const token = localStorage.getItem('km_token');
  if (!token) return;
  try {
    const r = await fetch(BASE + '/auth-check', {
      headers: { 'X-Settings-Token': token }
    });
    if (r.ok) {
      _settingsToken = token;
      applyNavVisibility(true);
      loadScanPaths(); loadIndexConfig(); loadDescription(); loadCards();
    } else {
      localStorage.removeItem('km_token');  // stale token — clean up
    }
  } catch(e) { /* network error — stay locked */ }
}
```

## Rules

- **Never use a data endpoint as a token probe.** A `200 OK` from a data endpoint only means the endpoint exists and responded — not that auth worked.
- **Token validation endpoint must require the token.** If the endpoint returns `200` without a token, it cannot distinguish valid tokens from invalid ones.
- **Clean up stale tokens.** When `/auth-check` returns `401`, remove the token from `localStorage` so the user gets a clean login state rather than a broken locked-but-appeared-unlocked state.
- **Dedicated endpoint is cheap.** One `_check_session_token` call + `JSONResponse({"ok": True})` is ~5 lines of code. There is no justification for reusing a data endpoint instead.

## Status in this project

`initAdmin()` in `ui.html` still uses `/scan-paths` for token validation (deferred from v1.4.0 review finding M2). Tracked for fix in a follow-up PR. The security impact is low (localhost-only, all data endpoints still 401 on bad tokens) but the logic is incorrect and should be fixed.
