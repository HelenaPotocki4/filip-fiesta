# Knowledge MCP Server v1.4.0 — Feature Specification

**Status**: Pending  
**Version Target**: 1.4.0  
**Branch**: `feature/v1.4.0`  
**Created**: 2026-06-02  
**Source branch**: `feature/knowledge-overview-page` (merge to main first)

> **Note**: `betzagbcdev04` below is an illustrative example hostname from when this spec was
> written, not necessarily a live current endpoint. For this template's current Knowledge MCP
> configuration, see `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints`.

---

## Overview

v1.4.0 delivers four cohesive improvements to the Knowledge MCP Server dashboard:

| # | Feature | Complexity | Backend changes | Frontend changes |
|---|---------|------------|----------------|-----------------|
| 1 | Configurable branding (title + logo URL) | Low | New `GET /server-info` + `POST /server-info`, 2 meta keys | Settings form + page-init fetch |
| 2 | About modal | Low | New `/about` endpoint | Modal HTML + footer trigger |
| 3 | Admin tab password gate | Medium | None (backend auth already complete) | New Admin tab, nav visibility toggle, `adminFetch()` wrapper |
| 4 | Upload Article page | High | New `/upload` endpoint, extraction pipeline | New Upload tab |
| 5 | Dual Changelog (Article Feed public + Tech Changelog admin) | Low | New `GET /recent-docs` endpoint | New Article Feed tab, Changelog moved to admin-gated |

---

## Goals

- Let organisations rebrand the dashboard without touching source code
- Give users a discoverable About modal with version and license info
- Provide a clean public/admin split: read-only tabs visible to all, write/operational tabs behind a password
- Allow direct article ingestion from markdown, PDF, and DOCX files via the dashboard
- Show a public Article Feed of recently added knowledge articles while keeping the technical Changelog admin-only

## Non-Goals (v1.4.0)

- Per-user accounts or RBAC (single admin password only)
- Server-side rate limiting on `/auth` (already bound to 127.0.0.1)
- Logo file upload (v1.5.0) — logo URL field only in this version
- Upgrade SHA-256 to PBKDF2/bcrypt (acceptable for localhost admin tool)
- Automatic de-duplication of uploaded articles
- Deletion of uploaded articles from the dashboard UI

---

## Deployment Models

The server supports two deployment models. v1.4.0 features are designed for both.

### Model A — Local (single developer)

```
Developer machine
  ├── Claude Code / AI client  →  http://127.0.0.1:9130/mcp
  └── Knowledge MCP Server     (KNOWLEDGE_HOST=127.0.0.1, default)
```

- Default `.env` binding; unreachable from other machines by design
- Password gate is optional convenience (no network exposure risk)
- Admin tab still useful for keeping Settings and Upload out of the way

### Model B — Shared Server (team deployment)

```
Server machine (e.g. betzagbcdev04)
  └── Knowledge MCP Server     (KNOWLEDGE_HOST=0.0.0.0, firewall port open)

Each developer machine
  └── Claude Code  →  http://betzagbcdev04:9130/mcp
  └── Dashboard    →  http://betzagbcdev04:9130/ui   (browser)
```

- Multiple developers share one centrally-managed, always-on index
- All developers can read the dashboard (Search, Documents, Analytics)
- **Password gate is essential** — without it, any developer can wipe scan paths,
  change the model, or re-index with wrong config
- Rate-limit consideration: `asyncio.sleep(1)` on failed `/auth` attempts is
  recommended when binding `0.0.0.0` (deters brute-force on LAN)
- HTTPS: not required for Claude Code MCP connections on a private network;
  the dashboard is also plain HTTP on a trusted LAN (consistent with
  `FASTMCP_REMOTE_ACCESS_WINDOWS_PATTERN.md`)

### Setup for Model B (summary — full guide in `STANDALONE_SETUP.md`)

```env
# knowledge-mcp-server/.env
KNOWLEDGE_HOST=0.0.0.0
KNOWLEDGE_PORT=9130
```

```powershell
# Open firewall (run as Administrator, or use install.ps1 which does this automatically)
New-NetFirewallRule -DisplayName "Knowledge MCP Server" `
    -Direction Inbound -Protocol TCP -LocalPort 9130 -Action Allow
```

Each developer's `.mcp.json` (gitignored, per-machine):
```json
{
  "mcpServers": {
    "knowledge": { "type": "http", "url": "http://<server-hostname>:9130/mcp" }
  }
}
```

> **Spec implication**: Feature 3 (Admin tab) MUST be enabled and a strong admin password
> set before deploying in Model B. The `STANDALONE_SETUP.md` and `OVERVIEW.md` should
> call this out explicitly in the "Team Deployment" section (tracked as doc task below).

### Documentation Task (part of v1.4.0)

- Update `OVERVIEW.md` to add a "Deployment Options" section distinguishing local vs shared-server
- Update `STANDALONE_SETUP.md` to document Model B step-by-step (already partially covers it)
- Update `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md` Section 4 (Setup) to mention both models
- Update `knowledge-mcp-server/.env.example`: remove "not recommended" from `0.0.0.0` comment

---

## Prerequisites

The following must be merged to `main` before v1.4.0 branch branches off:

- PR #244 (`feature/knowledge-overview-page`): Overview tab, Manual tab, dynamic Documents filters, manual fixes

---

## Feature 1 — Configurable Branding

### User Story

> As an organisation deploying the server for a different team, I want to set a custom
> server title (and optionally a logo URL) in Settings so the dashboard reflects my
> branding without editing source code.

### Current State

`<h1>BE-terna Knowledge Server</h1>` and `<img src="/logo">` are hardcoded in `ui.html`
lines ~240–242.  The `server_description` is already stored in the `meta` table and
loaded dynamically — branding title follows the same pattern.

### Backend Changes

**New meta table keys**

| Key | Default | Description |
|-----|---------|-------------|
| `server_title` | `BE-terna Knowledge Server` | Dashboard `<h1>` text |
| `server_logo_url` | `` (empty) | Optional URL for logo `<img src>` |

**New helper functions** (follow existing `_load_server_description` / `_save_server_description` pattern at lines 421–440 of `server.py`):

```python
def _load_server_title() -> str:
    # reads meta key 'server_title'; returns default if missing

def _save_server_title(title: str) -> None:
    # INSERT OR REPLACE INTO meta

def _load_server_logo_url() -> str:
    # reads meta key 'server_logo_url'; returns '' if missing

def _save_server_logo_url(url: str) -> None: ...
```

**New endpoint**: `GET /server-info`

```json
{ "title": "BE-terna Knowledge Server", "description": "...", "logo_url": "" }
```

Replaces need to call `/server-description` separately for branding. Old `GET /server-description` endpoint kept unchanged for backward compat.

**New save endpoint**: `POST /server-info` accepts `{title, description, logo_url}` and saves all three.
Requires `_check_session_token`. The existing `POST /server-description` endpoint is **not modified** to avoid breaking any automation that calls it.

**`server_title` maxlength**: 200 characters (server truncates at 200; `<input maxlength="200">` in UI).

### Frontend Changes (`ui.html`)

**Page init** (alongside existing description fetch):
```javascript
async function loadServerInfo() {
  const d = await fetch(BASE + '/server-info').then(r => r.json());
  document.getElementById('serverTitle').textContent = d.title || 'Knowledge Server';
  const logo = document.getElementById('serverLogo');
  if (d.logo_url) { logo.src = d.logo_url; logo.style.display = ''; }
}
```

**HTML**: convert `<h1>` to `<h1 id="serverTitle">BE-terna Knowledge Server</h1>`;
`<img id="serverLogo">` keeps existing `onerror="this.style.display='none'"`.

**Settings tab** (authenticated section): add "Server Title" text input and "Logo URL"
text input alongside the existing Server Description field. Save calls the updated endpoint.

### Acceptance Criteria

- [ ] Changing Server Title in Settings → page `<h1>` updates after next load
- [ ] Setting Logo URL to a valid image URL → logo displays in header
- [ ] Leaving Logo URL empty → falls back to `/logo` static file (or hidden if 404)
- [ ] Missing meta key → default `BE-terna Knowledge Server` (no error)
- [ ] Unauthenticated request to save → 401

---

## Feature 2 — About Modal

### User Story

> As any user of the dashboard, I want to see the server version, license, and
> GitHub link in one place so I know what version I'm running and where to report issues.

### Backend Changes

**New endpoint**: `GET /about`

```json
{
  "name": "BE-terna Knowledge Server",
  "version": "1.4.0",
  "description": "...",
  "license": "MIT",
  "github": "https://github.com/fmoricchatgpt/New-Project-Template"
}
```

Version is read server-side:
```python
import importlib.metadata
from pathlib import Path

def _get_version() -> str:
    # Primary: works when installed via pip (most common case)
    try:
        return importlib.metadata.version("knowledge-mcp-server")
    except Exception:
        pass
    # Fallback: inline parse of pyproject.toml (no external dep required)
    # Works for 3.10 and 3.11+ without relying on transitive deps
    try:
        text = (Path(__file__).parent / "pyproject.toml").read_text(encoding="utf-8")
        for line in text.splitlines():
            if line.startswith("version") and "=" in line:
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return "unknown"
```

Note: `tomllib` (stdlib, Python 3.11+) and `tomli` (third-party) are **not used** — the inline
parse above covers both Python 3.10 and 3.11+ with zero extra dependencies.

`name` uses the configurable server title (calls `_load_server_title()`).

### Frontend Changes

**Footer** (bottom of `<body>`): add `<a onclick="showAbout()" style="cursor:pointer;color:var(--muted);font-size:.75rem">ℹ️ About</a>`.

**Modal HTML** (append before `</body>`):
```html
<div id="aboutModal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:1000;align-items:center;justify-content:center">
  <div style="background:var(--card-bg);border:1px solid var(--border);border-radius:10px;padding:28px;max-width:420px;width:90%;position:relative">
    <button onclick="closeAbout()" style="position:absolute;top:12px;right:14px;background:none;border:none;color:var(--muted);font-size:1.1rem;cursor:pointer">✕</button>
    <h2 id="aboutTitle" style="font-size:1rem;font-weight:700;margin-bottom:4px"></h2>
    <div id="aboutVersion" style="font-size:.8rem;color:var(--muted);margin-bottom:16px"></div>
    <div id="aboutDesc" style="font-size:.85rem;margin-bottom:14px"></div>
    <div style="font-size:.8rem;color:var(--muted)">
      <span id="aboutLicense"></span> ·
      <a id="aboutGithub" href="#" target="_blank" rel="noopener" style="color:var(--accent)">GitHub</a>
    </div>
  </div>
</div>
```

**JS**:
```javascript
async function showAbout() {
  try {
    const d = await fetch(BASE + '/about').then(r => r.json());
    document.getElementById('aboutTitle').textContent   = d.name;
    document.getElementById('aboutVersion').textContent = 'v' + d.version;
    document.getElementById('aboutDesc').textContent    = d.description;
    document.getElementById('aboutLicense').textContent = 'License: ' + d.license;
    document.getElementById('aboutGithub').href         = d.github;
    const m = document.getElementById('aboutModal');
    m.style.display = 'flex';
  } catch (e) {
    console.error('Failed to load about info', e);
  }
}
function closeAbout() { document.getElementById('aboutModal').style.display = 'none'; }
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeAbout(); });
```

### Acceptance Criteria

- [ ] Footer "ℹ️ About" link visible on all tabs
- [ ] Modal shows correct version matching `pyproject.toml`
- [ ] Modal shows configurable server name (from Feature 1), not hardcoded string
- [ ] Escape key and ✕ button both close the modal
- [ ] `GET /about` returns valid JSON with all fields

---

## Feature 3 — Admin Tab Password Gate

### User Story

> As a dashboard admin, I want casual users to see only the read-only tabs (Overview,
> Search, Documents, Status, Analytics, Changelog, Readme, Manual) and access the
> administrative tabs (Settings, Setup, Logs) only after entering the admin password,
> so accidental config changes cannot happen.

### Current State

- Backend auth is **fully implemented**: `_route_auth`, `_check_session_token`,
  `_route_change_password`, `_SESSION_TOKENS` (server.py lines 117–169, 1954–1975)
- All mutating/admin endpoints already check `_check_session_token`
- The Settings tab has an inline lock form (`#settingsLock` / `#settingsConfigured`)
- All tabs are currently visible in the nav to all users

This feature is **UI-only** — no backend changes required.

### Design: Dedicated "Admin" Nav Tab

The nav gains a permanent **Admin** tab at the far right. It is always visible and acts
as the entry point to admin mode.

```
[Public tabs]                                         [Admin tab]
Overview · Status · Search · Documents · Analytics · ... · 🔒 Admin
```

After unlock:
```
Overview · Status · Search · Documents · Analytics · Settings · Setup · Logs · Upload · ... · 🔓 Admin
```

**Admin tab content — locked state:**
```html
<div id="tab-admin" class="tab">
  <h3>Admin Access</h3>
  <p>Enter the admin password to unlock Settings, Setup, Logs, and Upload tabs.</p>
  <input type="password" id="adminPasswordInput" autocomplete="current-password"
         onkeydown="if(event.key==='Enter')unlockAdmin()">
  <button onclick="unlockAdmin()">Unlock</button>
  <span id="adminLockMsg"></span>
</div>
```

**Admin tab content — unlocked state** (shown instead):
```html
<div id="adminUnlockedPanel" style="display:none">
  <p>✅ Admin access active (session expires in 8 hours)</p>
  <button onclick="lockAdmin()">🔒 Lock Admin</button>
  <div>Quick links: Settings · Setup · Logs · Upload</div>
</div>
```

### Admin-Gated Tabs

Nav buttons with `data-admin="true"` are hidden by default and toggled by
`applyNavVisibility(isAdmin)`:

| Tab | data-admin |
|-----|-----------|
| Settings | `true` |
| Setup | `true` |
| Logs | `true` |
| Upload (Feature 4) | `true` |
| Changelog | `true` (moved to admin; see Feature 5) |
| All others | absent (always visible) |

### `adminFetch()` Wrapper (M6 — required for 401 auto-lock)

All admin fetch calls in `ui.html` that send `X-Settings-Token` **must** go through a shared
`adminFetch()` helper so that a 401 from any endpoint consistently auto-calls `lockAdmin()`:

```javascript
async function adminFetch(url, opts = {}) {
  opts.headers = { ...(opts.headers || {}), 'X-Settings-Token': _settingsToken || '' };
  const r = await fetch(url, opts);
  if (r.status === 401) { lockAdmin(); throw new Error('Unauthorized'); }
  return r;
}
```

Replace all occurrences of `fetch(BASE + '...', { headers: { 'X-Settings-Token': ... } })`
in `ui.html` with `adminFetch(BASE + '...')`. Affects: Settings save, Setup save, Logs load,
Upload, Change Password.

### JS Changes

```javascript
// Replace unlockSettings()/lockSettings() with unlockAdmin()/lockAdmin()
async function unlockAdmin() {
  const pw = document.getElementById('adminPasswordInput').value;
  const r = await fetch(BASE + '/auth', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ password: pw }),
  });
  const d = await r.json();
  if (r.ok && d.ok) {
    _settingsToken = d.token;
    applyNavVisibility(true);
    // Load Settings tab data now that the tab is visible (it was hidden on init)
    loadScanPaths(); loadIndexConfig(); loadDescription(); loadCards();
    switchTab('settings');  // go straight to Settings after unlock
  } else {
    document.getElementById('adminLockMsg').textContent = d.error || 'Invalid password';
  }
}

function lockAdmin() {
  _settingsToken = null;
  applyNavVisibility(false);
  switchTab('admin');  // return to Admin tab
}

function applyNavVisibility(isAdmin) {
  document.querySelectorAll('nav button[data-admin]').forEach(btn => {
    btn.style.display = isAdmin ? '' : 'none';
  });
  // Update Admin tab button icon (use id to avoid fragile onclick-string selector)
  const adminBtn = document.getElementById('adminNavBtn');
  if (adminBtn) adminBtn.textContent = isAdmin ? '🔓 Admin' : '🔒 Admin';
  // Swap Admin tab panel content
  document.getElementById('adminLockPanel').style.display     = isAdmin ? 'none' : '';
  document.getElementById('adminUnlockedPanel').style.display = isAdmin ? '' : 'none';
}

// Page init — call after /admin-status resolves:
// applyNavVisibility(false);   // hide admin tabs before checking password_configured
// Then: if password_configured → keep hidden; else → applyNavVisibility(true)
```

**Page init order** (add to existing `window.onload` / DOMContentLoaded handler):
1. `applyNavVisibility(false)` — immediately hide admin tabs before any network calls
2. `const s = await fetch(BASE + '/admin-status').then(r => r.json())`
3. If `s.password_configured === false` → `applyNavVisibility(true)` (no password set, all tabs open)
4. If `s.password_configured === true` → leave as hidden, show Admin tab

### Security Note — Network Deployments

When the server is bound to `0.0.0.0` (Model B), the UI and all endpoints are reachable
by anyone on the network. The password gate elevates from "nice UX touch" to **critical
access control**. Hardening for Model B — add a failed-attempt delay inside `_route_auth`:

```python
# In _route_auth — delay deters brute force on LAN:
if not hmac.compare_digest(attempt_hash, stored_hash):
    await asyncio.sleep(1)   # non-blocking 1-second delay on wrong password
    return JSONResponse({"error": "Invalid password"}, status_code=401)
```

And document the "Set admin password before going network-accessible" step in the Model B
setup checklist in `STANDALONE_SETUP.md`.

The `/about` endpoint is intentionally public (no auth required) — it returns no sensitive
data. All write/config endpoints already require `_check_session_token`.

### Backward Compatibility

If no admin password has been configured (meta table has no `settings_password_hash` key
AND `_DEFAULT_PASSWORD_HASH` resolves to the factory default `P@ssw0rd`), the server 
should expose a `/admin-status` GET endpoint returning `{password_configured: bool}`.

On page init, the dashboard calls `/admin-status`:
- `password_configured: false` → skip Admin tab entirely (or show it as "Open — no password set"), all tabs visible
- `password_configured: true` → show Admin tab, hide admin tabs by default

This preserves zero-configuration usability for single-user local installs.

### Settings Tab Simplification

With the Admin tab handling auth, the Settings tab's existing `#settingsLock` /
`#settingsConfigured` divs become redundant. Remove them — the Settings tab content
is always fully visible (tab is hidden from nav until authenticated).

The Settings tab retains the **Change Password** section so admins can rotate
credentials without leaving the admin area.

### Acceptance Criteria

- [ ] Anonymous user sees only public tabs (Overview, Status, Search, Documents, Analytics, Article Feed, Readme, Manual) + 🔒 Admin tab
- [ ] Entering correct password in Admin tab shows admin tabs (Settings, Setup, Logs, Upload, Changelog) and switches to Settings
- [ ] Entering wrong password shows error message in Admin tab
- [ ] Lock button returns user to Admin tab and hides admin tabs
- [ ] 401 from any admin endpoint auto-calls `lockAdmin()` (via `adminFetch()` wrapper)
- [ ] If `password_configured: false` → all tabs visible, Admin tab hidden or shows "No password configured"
- [ ] Session persists across tab switches (token in memory variable)
- [ ] Session expires after 8 hours (server-enforced, existing behaviour)
- [ ] When `KNOWLEDGE_HOST=0.0.0.0` is detected (or by default always), wrong password on `POST /auth` incurs a 1-second server-side delay before the 401 response

---

## Feature 4 — Upload Article Tab

### User Story

> As an admin, I want to upload a markdown, PDF, or DOCX file and have it immediately
> searchable in the knowledge base, so I can add external references without placing
> files on disk or restarting the server.

### Backend Changes

**New endpoint**: `POST /upload` (multipart/form-data)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | file | Yes | .md, .pdf, or .docx |
| `title` | string | No | Human title (defaults to filename stem) |
| `doc_type` | string | No | DB doc_type tag (default: `uploaded`) |
| `tags` | string | No | Comma-separated tags |

**Validation**:
- Allowed extensions: `.md`, `.pdf`, `.docx` (case-insensitive)
- Max file size: 10 MB (reject with 413 before reading)
- Requires `_check_session_token` (401 if not authenticated)

**Extraction pipeline**:

```python
def _extract_text(filename: str, content: bytes) -> str:
    ext = Path(filename).suffix.lower()
    if ext == '.md':
        return content.decode('utf-8', errors='replace')
    elif ext == '.pdf':
        import pdfplumber                          # ImportError → 501
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            return '\n\n'.join(
                p.extract_text() or '' for p in pdf.pages
            )
    elif ext == '.docx':
        import docx                               # python-docx ImportError → 501
        doc = docx.Document(io.BytesIO(content))
        return '\n\n'.join(p.text for p in doc.paragraphs if p.text.strip())
```

**Chunking strategy**:

| Format | Chunk boundary |
|--------|---------------|
| `.md` | **Reuse existing `_chunk_document(raw, doc_type, ...)`** from `indexer.py` — handles H1/H2/H3, overlap, fence-aware splitting. Do **not** re-implement custom H2 split. |
| `.pdf` | Every 5 pages (text joined per page by `pdfplumber.Page.extract_text()`) |
| `.docx` | Every 40 non-empty paragraphs |

Max 50 chunks per upload. If the file generates more chunks, stop at 50 and include a warning.
If chunked, titles are `"<Title> (Part N/M)"`.

**Tags**: user tags merged with auto-tag `source_file:<original_filename>`.

**DB insert**: one `documents` row per chunk. Columns:
- `title`, `file_path` = `uploads/<filename>`, `doc_type`, `content`, `heading`, `tags`
- The `tags` column already exists in the current schema — no migration required.

**Duplicate filename handling**: `documents.filepath` has a `UNIQUE` constraint. After
`_insert_doc_and_chunks`, check `conn.execute("SELECT changes()").fetchone()[0]`. If 0, the
filename already exists — return `{"ok": false, "error": "A document with this filename was
already uploaded. Rename the file or delete the existing entry first."}` with HTTP 409. Do
**not** silently succeed with `chunks: 0`.

**Incremental index** after insert — all work is CPU-bound and must run in a thread pool to
avoid stalling the async event loop:

```python
# In the upload route handler:
text    = await asyncio.to_thread(_extract_text, filename, content)
result  = await asyncio.to_thread(_chunk_and_index, conn, doc_meta, text)

# _chunk_and_index (sync, runs in thread):
def _chunk_and_index(conn, doc_meta, text):
    chunks = _chunk_document(text, doc_meta['doc_type'])[:50]
    chunk_cap_hit = len(_chunk_document(text, doc_meta['doc_type'])) > 50

    new_chunk_ids = []
    for chunk in chunks:
        # Insert document row (returns chunk_id)
        chunk_id = _insert_chunk(conn, doc_meta, chunk)
        new_chunk_ids.append((chunk_id, chunk))

    # Incremental FTS5 insert — correct table and columns:
    for chunk_id, chunk in new_chunk_ids:
        conn.execute(
            "INSERT INTO chunks_fts(rowid, heading_path, chunk_text) VALUES (?,?,?)",
            (chunk_id, chunk.heading_path, chunk.chunk_text),
        )

    # Incremental vec insert — correct table, column, and serializer:
    texts   = [c.chunk_text for _, c in new_chunk_ids]
    vectors = embed(texts)                          # embed() takes list[str]
    for (chunk_id, _), vec in zip(new_chunk_ids, vectors):
        conn.execute(
            "INSERT OR REPLACE INTO chunks_vec(chunk_id, embedding) VALUES (?,?)",
            (chunk_id, sqlite_vec.serialize_float32(vec.astype(np.float32).tolist())),
        )
    conn.commit()
    return {"chunks": len(new_chunk_ids), "cap_hit": chunk_cap_hit,
            "chunk_ids": [cid for cid, _ in new_chunk_ids]}
```

If the embedding model is unloaded (TTL fired), trigger a model load before calling `embed()`.

**Response**:
```json
{
  "ok": true,
  "chunks": 3,
  "doc_ids": [142, 143, 144],
  "warnings": [
    "Page 4 had no extractable text (scanned image?)",
    "Chunk cap (50) reached — content beyond chunk 50 was not indexed"
  ]
}
```

The `"Chunk cap reached"` warning MUST be included whenever the file generated more than 50 chunks.

**Error responses**:

| Condition | HTTP | Body |
|-----------|------|------|
| Not authenticated | 401 | `{"error": "Unauthorized"}` |
| File > 10 MB | 413 | `{"error": "File too large (max 10 MB)"}` |
| Unsupported extension | 400 | `{"error": "Unsupported format. Use .md, .pdf, or .docx"}` |
| Duplicate filename | 409 | `{"error": "A document with this filename was already uploaded. Rename the file or delete the existing entry first."}` |
| pdfplumber not installed | 501 | `{"error": "PDF support not installed. Run: pip install pdfplumber"}` |
| python-docx not installed | 501 | `{"error": "DOCX support not installed. Run: pip install python-docx"}` |
| Password-protected PDF | 200 + warning | `{"ok": true, "chunks": 0, "warnings": ["PDF is password-protected"]}` |

### Frontend Changes (Upload Tab)

New `tab-upload` tab (admin-gated). Layout:

```
┌──────────────────────────────────────────────────────┐
│  ┌─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐  │
│  │  Drop .md, .pdf, or .docx here                  │  │
│  │              or  [Browse…]                       │  │
│  └─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘  │
│                                                      │
│  Title:    [____________________________]            │
│  Doc Type: [uploaded ▾ ]  (from /doc-types)          │
│  Tags:     [__________________________ ]             │
│                                                      │
│  [ Upload & Index ]          [spinner / progress]    │
│                                                      │
│  ┌─ Result ─────────────────────────────────────┐   │
│  │  ✅ Indexed 3 chunks (doc_ids: 142–144)       │   │
│  │  ⚠️  Page 4 had no extractable text           │   │
│  └──────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────┘
```

**JS upload flow**:
```javascript
async function uploadFile() {
  const file = _uploadFile;
  if (!file) return;
  const fd = new FormData();
  fd.append('file', file);
  fd.append('title', document.getElementById('uploadTitle').value || file.name.replace(/\.[^.]+$/, ''));
  fd.append('doc_type', document.getElementById('uploadDocType').value);
  fd.append('tags', document.getElementById('uploadTags').value);
  showUploadSpinner(true);
  const r = await fetch(BASE + '/upload', {
    method: 'POST',
    headers: { 'X-Settings-Token': _settingsToken || '' },
    body: fd,
  });
  if (r.status === 401) { lockAdmin(); return; }
  const d = await r.json();
  showUploadResult(d);
  showUploadSpinner(false);
}
```

After successful upload, reload `_docTypes` and rebuild doc filters (so new `uploaded` type
appears in Documents tab immediately).

### New Dependencies

Add to `pyproject.toml` as optional extras:

```toml
[project.optional-dependencies]
upload = ["pdfplumber>=0.10", "python-docx>=1.1"]
```

Document install command in Setup tab and STANDALONE_SETUP.md:
```bash
pip install "knowledge-mcp-server[upload]"
# or:
pip install pdfplumber python-docx
```

### Acceptance Criteria

- [ ] Upload tab only visible when authenticated
- [ ] `.md` file uploads and is immediately searchable via Search tab
- [ ] `.pdf` file (with selectable text) is chunked and indexed
- [ ] `.docx` file is chunked and indexed
- [ ] File > 10 MB rejected with clear error message
- [ ] Unsupported format (e.g. `.xlsx`) rejected with clear error message
- [ ] Missing pdfplumber returns 501 with install instruction
- [ ] Uploaded doc appears in Documents tab with `doc_type=uploaded`
- [ ] `source_file:<filename>` auto-tag present on uploaded docs
- [ ] Upload tab inaccessible when unauthenticated (401 on POST + tab hidden in nav)

---

---

## Feature 5 — Dual Changelog (Article Feed public, Technical Changelog admin)

### User Story

> As any user, I want to see a feed of recently added knowledge articles so I know what
> is new in the knowledge base. As an admin, I still have access to the technical
> Changelog (version history and release notes) behind the Admin gate.

### Design

The existing **Changelog** tab (shows CHANGELOG.md, version history) is moved to admin-gated.
A new public **Article Feed** tab replaces it in the public nav.

```
Public tabs:  Overview · Status · Search · Documents · Analytics · Article Feed · Readme · Manual
Admin tabs:   Settings · Setup · Logs · Upload · Changelog
```

### Backend Changes

**New endpoint**: `GET /recent-docs?limit=50`

Queries the `documents` table ordered by `created_at DESC`:

```json
[
  { "id": 144, "title": "REST API Best Practices", "doc_type": "uploaded",
    "created_at": "2026-06-02T14:32:11", "tags": "source_file:rest_api.md" },
  ...
]
```

No authentication required (read-only, public).

### Frontend Changes

**Article Feed tab** (`#tab-article-feed`) — always visible, positioned after Analytics in nav:

```
┌──────────────────────────────────────────────────────┐
│  📰 Article Feed                  [↻ Refresh]        │
│  Recently added knowledge articles                   │
│  ──────────────────────────────────────────────────  │
│  [Patterns]  2026-06-02  REST API Best Practices     │
│  [uploaded]  2026-06-01  MAUI Dialog Patterns        │
│  [Knowledge] 2026-05-31  AL Error Handling Guide     │
│  ...                                                 │
│                                                      │
│  (empty state: "No articles yet")                    │
└──────────────────────────────────────────────────────┘
```

Each row: colored `doc_type` badge (reuse `docTypeLabel()` + existing badge CSS), date,
title. Clicking a row opens a detail view or switches to Documents tab filtered to that item
(optional enhancement for v1.5.0 — not required in v1.4.0).

**Changelog nav button**: add `data-admin="true"` to the Changelog nav button (same mechanism as
Settings/Setup/Logs/Upload from Feature 3).

**JS**:
```javascript
async function loadArticleFeed() {
  try {
    const items = await fetch(BASE + '/recent-docs?limit=50').then(r => r.json());
    const container = document.getElementById('articleFeedList');
    if (!items.length) {
      container.innerHTML = '<div style="color:var(--muted);text-align:center;padding:32px">No articles yet</div>';
      return;
    }
    container.innerHTML = items.map(i => `
      <div class="feed-row">
        <span class="doc-type-badge" data-type="${i.doc_type}">${docTypeLabel(i.doc_type)}</span>
        <span class="feed-date">${i.created_at.slice(0,10)}</span>
        <span class="feed-title">${i.title}</span>
      </div>
    `).join('');
  } catch (e) {
    console.error('Failed to load article feed', e);
  }
}
```

Call `loadArticleFeed()` in `switchTab('article-feed')`.

### Acceptance Criteria

- [ ] Article Feed tab visible to all users (no Admin auth required)
- [ ] Shows last 50 docs from `documents` table ordered by `created_at DESC`
- [ ] Each row displays: doc_type badge, date, title
- [ ] Empty state shown when no documents exist
- [ ] Refresh button reloads the feed
- [ ] Changelog tab hidden from non-admin users (moved to admin-gated)
- [ ] After Admin unlock, Changelog tab appears alongside other admin tabs
- [ ] After uploading a document via Feature 4, refreshing Article Feed shows new entry

---

## Migration & Upgrade Notes

### Database

No schema migrations required. The `tags` column already exists in the current schema
(indexer.py `CREATE TABLE documents` definition). No `ALTER TABLE` is needed.

### pyproject.toml

Bump `version = "1.3.0"` → `version = "1.4.0"`.

### CHANGELOG.md

Add v1.4.0 entry documenting all four features.

### Existing Behaviour

| Concern | v1.4.0 behaviour |
|---------|-----------------|
| No admin password set | All tabs visible, Admin tab hidden (or shows "no password") |
| Existing `/server-description` endpoint | Kept unchanged for backward compat |
| Settings tab inline lock form | Removed (replaced by Admin tab) |
| `/auth` endpoint | Unchanged — Admin tab reuses it |
| Existing session tokens | Not invalidated by upgrade |

---

## Test Scenarios

### Manual Test Plan

| # | Scenario | Expected |
|---|----------|----------|
| T1 | Load dashboard with no password set | All tabs visible, Admin tab absent or shows "no password configured" |
| T2 | Load dashboard with password set | Public tabs (Overview, Status, Search, Documents, Analytics, Article Feed, Readme, Manual) + 🔒 Admin tab; Changelog hidden |
| T3 | Enter wrong password in Admin tab | Error message, no tabs change |
| T4 | Enter correct password | Admin tabs appear (Settings, Setup, Logs, Upload, Changelog), redirect to Settings, Admin tab becomes 🔓 |
| T5 | Click Lock in Admin tab | Admin tabs (incl. Changelog) disappear, return to Admin tab with lock form |
| T6 | Wait for session to expire (or clear token) | Next admin request gets 401 → auto-lock via `adminFetch()` |
| T7 | Change Server Title in Settings | After page refresh, `<h1>` shows new title |
| T8 | Set Logo URL in Settings | Logo appears in header |
| T9 | Click About in footer | Modal shows version, name, license, GitHub link |
| T10 | Upload valid .md file | Appears in Search + Documents immediately; Article Feed shows it after refresh |
| T11 | Upload valid .pdf file (text PDF) | Chunks indexed, result shows chunk count |
| T12 | Upload same filename twice | Second upload returns 409 with clear error message |
| T13 | Upload file generating >50 chunks | Response includes "Chunk cap (50) reached" warning |
| T14 | Upload file > 10 MB | 413 error shown in UI |
| T15 | Upload .xlsx file | 400 unsupported format error |
| T16 | Upload with pdfplumber missing | 501 with install instruction |
| T17 | Open Article Feed tab (no articles) | "No articles yet" empty state |
| T18 | Open Article Feed tab (articles present) | List of doc rows with badge, date, title |

---

## Open Questions (Resolved)

| Question | Decision |
|----------|----------|
| Logo: URL field or upload? | URL field only in v1.4.0; upload is v1.5.0 |
| Admin gate: lock icon or dedicated tab? | Dedicated Admin tab (user decision 2026-06-02) |
| Which tabs are admin-gated? | Settings, Setup, Logs, Upload, Changelog |
| Analytics: public or admin? | Public (confirmed 2026-06-02) |
| Password storage: env var or DB? | DB (`meta` table) — already implemented |
| Version source? | `importlib.metadata.version()` primary; inline TOML parse fallback (no tomllib/tomli dep) |
| Upload chunking cap? | 50 chunks max per file (with warning on response if cap hit) |
| Incremental vs full rebuild after upload? | Incremental: insert into `chunks_fts` + `chunks_vec` for new chunk_ids only |
| Upload deps: required or optional? | Optional `[upload]` extras in pyproject.toml |
| Settings save: extend existing endpoint or new? | New `POST /server-info`; existing `POST /server-description` unchanged |
| 401 auto-lock mechanism? | Shared `adminFetch()` wrapper — all admin fetch calls use it |
| Changelog: public or admin? | Admin-gated (user decision 2026-06-02) |
| Changelog replacement for public nav? | New Article Feed tab (`GET /recent-docs`) |
| L6: `/about` GitHub URL hardcoded to source repo | Known limitation, tracked for v1.5.0 |
| L2: DOCX table cell content not extracted | Known limitation (python-docx `paragraphs` only), documented in Setup tab |
