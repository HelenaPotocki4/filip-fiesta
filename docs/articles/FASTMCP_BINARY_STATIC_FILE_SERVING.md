# FastMCP: Serving Binary Static Files (Images, Assets) via Custom Routes

**Category**: ⭐ Best Practices\
**Doc Type**: Knowledge
**Tags**: FastMCP, Starlette, Python, Static Files, Binary, Image, Dashboard

______________________________________________________________________

## Problem

A FastMCP server needs to serve a binary file (logo image, favicon, icon) alongside its JSON and HTML endpoints. The default FastMCP custom route helpers (`JSONResponse`, `HTMLResponse`) only handle text. Using `Response` with binary content requires knowing the right import and pattern.

## Solution

Import `Response` (the base Starlette class) alongside the text response classes, then return raw bytes with the correct media type:

```python
from starlette.responses import HTMLResponse, JSONResponse, Response  # add Response

@mcp.custom_route("/logo", methods=["GET"])
async def _route_logo(request: Request) -> Response:
    logo_path = Path(__file__).parent / "logo" / "Logo.png"
    if not logo_path.exists():
        return Response(status_code=404)          # bare 404, no body needed
    return Response(
        content=logo_path.read_bytes(),
        media_type="image/png",
        headers={"Cache-Control": "max-age=86400"},   # 1-day browser cache
    )
```

**Key points:**

- `Response` is the base Starlette class — it handles arbitrary content types, not just text/HTML/JSON
- `Response(status_code=404)` with no content is valid; Starlette defaults to an empty body
- `headers` is a plain dict — no special wrapper needed
- Read bytes with `path.read_bytes()` — no encoding argument
- Keep the file path relative to `__file__` so it works regardless of where the server is launched from

## Using the Asset in the Dashboard

Reference the custom route URL directly in the HTML — the browser fetches it like any other resource:

```html
<img src="/logo" alt="Company Name" class="header-logo"
     onerror="this.style.display='none'">
```

The `onerror` handler gracefully hides the image if the file is missing or the server returns 404, preventing a broken-image icon in the header.

## Common Media Types

| File type   | `media_type` value |
| ----------- | ------------------ |
| PNG image   | `image/png`        |
| JPEG image  | `image/jpeg`       |
| SVG image   | `image/svg+xml`    |
| ICO favicon | `image/x-icon`     |
| PDF         | `application/pdf`  |
| ZIP         | `application/zip`  |

## Cache Headers

For assets that change rarely (logos, icons), a 1-day cache (`max-age=86400`) avoids unnecessary re-fetches. For files that change often, omit the `Cache-Control` header or use `no-cache`:

```python
# For frequently updated files (skip cache)
headers={"Cache-Control": "no-cache"}

# For static assets (cache 1 day)
headers={"Cache-Control": "max-age=86400"}
```

## Difference from Text Responses

| Class          | Use for         | Content                           |
| -------------- | --------------- | --------------------------------- |
| `JSONResponse` | API data        | dict/list auto-serialised to JSON |
| `HTMLResponse` | HTML pages      | string                            |
| `Response`     | Everything else | raw `bytes` or `str`              |

`Response` is the most general — the other two are convenience wrappers.

## Live Implementation

See `knowledge-mcp-server/server.py` — `_route_logo()` function, serving `logo/Logo.png` in the dashboard header.

## Related

- \[[FASTMCP_BACKGROUND_INDEX_STARTUP_PATTERN]\] — startup flow
- \[[FASTMCP_REMOTE_ACCESS_WINDOWS_PATTERN]\] — network binding
