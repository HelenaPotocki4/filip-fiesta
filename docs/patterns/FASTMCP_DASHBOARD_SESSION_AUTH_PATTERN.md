# FastMCP Dashboard: Lightweight Session Token Auth for Protected Endpoints

**Category**: 🎯 Patterns\
**Tags**: FastMCP, Python, Dashboard, Auth, Session Token, Security, SHA-256, Starlette

______________________________________________________________________

## Problem

A FastMCP dashboard exposes mutating endpoints (`POST /scan-paths`, `POST /index-config`, etc.) that should not be writable by anyone who opens a browser tab. A full OAuth or cookie-session stack is too heavy for a single-file local admin tool. You need something lightweight that:

- Stores no plaintext passwords
- Requires no external auth library
- Works with FastMCP's Starlette custom routes
- Auto-locks the UI if the session expires

## Solution: In-Memory Token Store + `X-Settings-Token` Header

**Three moving parts:**

1. **Password stored as SHA-256 hash** in the SQLite `meta` table (same table used for other server config)
1. **`POST /auth`** verifies the hash, issues a random 64-char hex token into an in-memory dict with a TTL expiry
1. **Protected endpoints** call `_check_session_token(request)` — reads the `X-Settings-Token` request header, validates it against the in-memory store

```python
import hashlib, hmac, secrets, threading, time

_DEFAULT_PASSWORD_HASH = hashlib.sha256(b'P@ssw0rd').hexdigest()
_SESSION_TOKENS: dict[str, float] = {}  # token -> expiry epoch
_SESSION_TTL = 8 * 3600
_SESSION_LOCK = threading.Lock()


def _check_session_token(request: Request) -> bool:
    token = request.headers.get("X-Settings-Token", "")
    if not token:
        return False
    with _SESSION_LOCK:
        expiry = _SESSION_TOKENS.get(token)
        if expiry is None:
            return False
        if time.time() > expiry:
            del _SESSION_TOKENS[token]
            return False
        return True


@mcp.custom_route("/auth", methods=["POST"])
async def _route_auth(request: Request) -> JSONResponse:
    body = await request.json()
    password = str(body.get("password", "")).strip()     # strip before hashing
    attempt_hash = hashlib.sha256(password.encode()).hexdigest()
    stored_hash  = _load_password_hash()
    if not hmac.compare_digest(attempt_hash, stored_hash):  # timing-safe compare
        return JSONResponse({"error": "Invalid password"}, status_code=401)
    token = secrets.token_hex(32)
    with _SESSION_LOCK:
        _SESSION_TOKENS[token] = time.time() + _SESSION_TTL
    return JSONResponse({"ok": True, "token": token})


@mcp.custom_route("/scan-paths", methods=["POST"])
async def _route_scan_paths_post(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    # ... normal handler
```

## Critical: Strip Password Consistently

**Strip whitespace in BOTH the set and verify paths.** If `change-password` strips before hashing but `auth` does not, a password stored with trailing spaces becomes inaccessible forever — the stored hash is of the stripped version but login hashes the unstripped input.

```python
# change-password:
new_password = str(body.get("new_password", "")).strip()  # strips → hash → store

# auth — MUST also strip:
password = str(body.get("password", "")).strip()           # strips → hash → compare
```

## Use `hmac.compare_digest` for Hash Comparison

Python's `!=` on strings exits at the first mismatch, leaking timing information proportional to the number of matching prefix bytes. For any credential comparison, use `hmac.compare_digest`:

```python
import hmac
if not hmac.compare_digest(attempt_hash, stored_hash):
    return JSONResponse({"error": "Invalid password"}, status_code=401)
```

On localhost the timing leak is practically unexploitable, but it is a one-character fix.

## Password Storage Pattern

Store in the SQLite `meta` table alongside other config:

```python
def _load_password_hash() -> str:
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'settings_password_hash'"
            ).fetchone()
            return row["value"] if row else _DEFAULT_PASSWORD_HASH
    except Exception:
        return _DEFAULT_PASSWORD_HASH

def _save_password_hash(hash_str: str) -> None:
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('settings_password_hash', ?)", (hash_str,)
        )
        conn.commit()
```

`_DEFAULT_PASSWORD_HASH` is the SHA-256 of the factory default password — computed at module level so fresh installs (no DB record yet) work immediately.

## Change-Password Flow

Invalidate **all** tokens when the password changes — any open browser session must re-authenticate:

```python
@mcp.custom_route("/change-password", methods=["POST"])
async def _route_change_password(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    new_password = str(body.get("new_password", "")).strip()
    if len(new_password) < 4:
        return JSONResponse({"error": "Password must be at least 4 characters"}, status_code=400)
    _save_password_hash(hashlib.sha256(new_password.encode()).hexdigest())
    with _SESSION_LOCK:
        _SESSION_TOKENS.clear()       # invalidate all open sessions
    return JSONResponse({"ok": True})
```

## Frontend: Token in Header + Auto-Lock on 401

The browser stores the token in a module-level JS variable (cleared on page refresh). Every mutating fetch includes the header. A 401 response **locks the UI** rather than showing a raw error:

```javascript
let _settingsToken = null;

// Unlock
async function unlockSettings() {
  const r = await fetch('/auth', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ password: document.getElementById('settingsPasswordInput').value }),
  });
  const d = await r.json();
  if (r.ok && d.ok) {
    _settingsToken = d.token;
    // show the configurable UI section
  }
}

// Save with auto-lock on 401
async function saveScanPaths() {
  const r = await fetch('/scan-paths', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Settings-Token': _settingsToken || '' },
    body: JSON.stringify(paths),
  });
  if (r.status === 401) { lockSettings(); return; }  // token expired — re-lock UI
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  // ...
}

// Lock (also called automatically on 401 or after password change)
function lockSettings() {
  _settingsToken = null;
  // hide configurable section, show password prompt
}
```

**Check `r.status === 401` before `r.ok`** — the 401 path needs a different action (lock UI) vs other HTTP errors (show error message).

## HTML: Unlock Form Best Practices

```html
<input type="password" id="settingsPasswordInput"
       autocomplete="current-password"   <!-- tells browser this is a login field -->
       onkeydown="if(event.key==='Enter')unlockSettings()">

<!-- change-password fields -->
<input type="password" id="newPasswordInput"    autocomplete="new-password">
<input type="password" id="confirmPasswordInput" autocomplete="new-password">
```

Without `autocomplete="current-password"`, browsers may autofill the unlock field with credentials from unrelated sites.

## Limitations (Accepted for Localhost Admin Tool)

| Limitation                   | Risk                                     | Mitigation                                                                               |
| ---------------------------- | ---------------------------------------- | ---------------------------------------------------------------------------------------- |
| Unsalted SHA-256             | Rainbow table if DB exfiltrated          | Acceptable for localhost; upgrade to PBKDF2/bcrypt if exposing to network                |
| No rate limiting on `/auth`  | Brute-force if port is open              | Default `127.0.0.1` binding; add `asyncio.sleep` on failed attempts if binding `0.0.0.0` |
| Fixed TTL, no sliding expiry | User locked out after 8h without warning | Acceptable; add a `POST /auth/refresh` endpoint if needed                                |

## Live Implementation

See `knowledge-mcp-server/server.py` — `_route_auth`, `_route_change_password`, `_check_session_token`, and the token store. Dashboard lock/unlock in `knowledge-mcp-server/ui.html` — `unlockSettings`, `lockSettings`, `changePassword`.

## Related

- \[[FASTMCP_BINARY_STATIC_FILE_SERVING]\] — serving binary assets from custom routes
- \[[FASTMCP_BACKGROUND_INDEX_STARTUP_PATTERN]\] — startup flow
- \[[FASTMCP_REMOTE_ACCESS_WINDOWS_PATTERN]\] — network binding
