# Vanilla JS Inline Markdown Renderer — CDN-Free Pattern

**Category**: ⭐ Best Practices\
**Tags**: JavaScript, Markdown, Dashboard, Offline, Corporate, Single-File UI, Rendering

______________________________________________________________________

## Problem

A single-file HTML dashboard needs to render markdown content (changelogs, README files, docs) fetched from the server. The obvious solution is a CDN-hosted library like `marked.js`, but:

- Corporate environments may block CDNs or run offline
- CDN dependency adds a network round-trip on first load
- A ~50 KB external script is significant overhead for a single-file tool
- Version drift: a CDN library can change behaviour silently

## Solution: Self-Contained Inline Renderer

Write a ~100 line vanilla JS function that handles the markdown constructs actually present in your files. No external dependency — fully offline.

### Architecture: Two-Pass with Null-Byte Placeholders

The key design decision is **processing order**:

```
1. Extract fenced code blocks → replace with \x00BLOCK{i}\x00 placeholders
2. Process remaining text line-by-line (headings, tables, lists, etc.)
3. Restore code blocks by substituting placeholders back
```

**Why null bytes as placeholders?**\
Null bytes (`\x00`) cannot appear in markdown files. This makes them collision-resistant placeholders — unlike arbitrary strings like `%%BLOCK_0%%` which could appear in documentation examples. Using `\x00BLOCK${i}\x00` guarantees no false replacements.

````javascript
function renderMarkdown(text) {
  const blocks = [];

  // Pass 1: extract fenced code blocks
  text = text.replace(/```(\w*)\n?([\s\S]*?)```/g, (_, lang, code) => {
    const idx = blocks.length;
    const escaped = code.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    blocks.push(`<pre><code${lang ? ` class="language-${lang}"` : ''}>${escaped}</code></pre>`);
    return `\x00BLOCK${idx}\x00`;
  });

  // Pass 2: line-by-line transform
  // ... (headings, tables, lists, blockquotes, paragraphs)

  // Pass 3: restore code blocks
  blocks.forEach((block, i) => {
    html = html.replace(`\x00BLOCK${i}\x00`, block);
  });
  return html;
}
````

### Table Rendering: State Machine

Markdown tables require a three-state machine: `false` → `'header'` → `true` (body).

```javascript
let inTable = false;  // false | 'header' | true

// Separator row (|---|---|) closes header, opens body
if (/^\s*\|[\s|:-]+\|\s*$/.test(raw)) {
  if (inTable === 'header') {
    out.push('</tr></thead><tbody>');
    inTable = true;
  }
  continue;
}

// Data row
if (!inTable) {
  out.push('<table><thead><tr>');
  // render as <th>
  inTable = 'header';
} else {
  out.push('<tr>');
  // render as <td>
}
```

**Split table cells on unescaped `|` only:**

```javascript
const cols = raw.trim().slice(1, -1).split(/(?<!\\)\|/);
// Then unescape \| in each cell:
c.trim().replace(/\\\|/g, '|')
```

### Inline Rendering Helper

Apply inline transforms only to content (not to code blocks, which are already protected):

```javascript
const inlineRender = s => s
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
  .replace(/`([^`]+)`/g, '<code>$1</code>')
  .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  .replace(/\*(.+?)\*/g, '<em>$1</em>')
  .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
```

**Important:** Call `inlineRender` on content, never on raw lines that might be code block placeholders.

### flushList and flushTable

Lists and tables are multi-line constructs. Use flush helpers to close them when a different line type is encountered:

```javascript
const flushList  = () => { if (inList)  { out.push(`</${inList}>`);  inList  = null; } };
const flushTable = () => {
  if (inTable === 'header') { out.push('</tr></thead></table>'); inTable = false; }
  else if (inTable)         { out.push('</tbody></table>');       inTable = false; }
};
```

Call both at the start of any block-level element handler (headings, hr, code blocks).

## Markdown Constructs to Cover

For typical changelog and README files, implement in this order:

| Priority | Construct               | Notes                                     |
| -------- | ----------------------- | ----------------------------------------- |
| 1        | Fenced code blocks      | Extract first — protect from inline rules |
| 2        | Headings `#`–`######`   | Simple regex match                        |
| 3        | Horizontal rule `---`   | Must come before ordered list check       |
| 4        | Pipe tables             | State machine (header/sep/body)           |
| 5        | Blockquotes `>`         | Single-level sufficient for most docs     |
| 6        | Unordered lists `- * +` | Track `inList` state                      |
| 7        | Ordered lists `1. 2.`   | Track `inList` state                      |
| 8        | Blank lines             | Flush all open contexts                   |
| 9        | Plain paragraphs        | Fallthrough — wrap in `<p>`               |

Inline: bold `**`, italic `*`, inline code `` ` ``, links `[text](url)`.

## CSS for Dashboard Integration

Use the project's CSS variables so the rendered markdown matches the dashboard theme:

```css
.md-body { max-width: 860px; line-height: 1.65; font-size: 0.9rem; }
.md-body h1,.md-body h2 { margin: 1.4em 0 .5em; border-bottom: 1px solid var(--border); padding-bottom: .3em; }
.md-body h3,.md-body h4 { margin: 1.2em 0 .4em; }
.md-body p { margin: .6em 0; }
.md-body ul,.md-body ol { margin: .4em 0 .4em 1.4em; }
.md-body pre { background: var(--card-bg); border: 1px solid var(--border); border-radius: 6px;
               padding: 12px 16px; overflow-x: auto; margin: .8em 0; }
.md-body code { font-family: "Cascadia Code","Fira Code",monospace; font-size: 0.85em; }
.md-body :not(pre) > code { background: var(--card-bg); border: 1px solid var(--border);
                             border-radius: 3px; padding: 1px 5px; }
.md-body table { border-collapse: collapse; width: 100%; margin: .8em 0; }
.md-body th,.md-body td { border: 1px solid var(--border); padding: 6px 12px; text-align: left; }
.md-body th { background: var(--card-bg); font-weight: 600; }
```

## Serving Markdown from the Server

Serve the raw markdown content as JSON from the server and render client-side:

```python
@mcp.custom_route("/changelog", methods=["GET"])
async def _route_changelog(request: Request) -> JSONResponse:
    path = _HERE / "CHANGELOG.md"
    return JSONResponse({"content": path.read_text(encoding="utf-8") if path.exists() else ""})
```

Fetch with `cache: 'no-store'` so the tab always shows the current file:

```javascript
async function loadMarkdownTab(type) {
  const el = document.getElementById(type + 'Content');
  el.innerHTML = '<p style="color:var(--muted)">Loading…</p>';
  try {
    const r = await fetch('/' + type, { cache: 'no-store' });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const d = await r.json();
    el.innerHTML = d.content
      ? renderMarkdown(d.content)
      : '<p style="color:var(--muted)">No content available.</p>';
  } catch(e) {
    el.innerHTML = `<p style="color:var(--red)">Failed to load: ${e.message}</p>`;
  }
}
```

## When to Use This Pattern

✅ **Use when:**

- Building a single-file dashboard HTML served from a local or internal server
- Target environment may lack internet access (corporate proxies, offline laptops)
- The markdown files are known/controlled (you know what constructs appear in them)
- File size matters — avoiding a 50 KB external script

❌ **Don't use when:**

- You need full CommonMark compliance (edge cases in nested lists, reference links, etc.)
- The markdown source is user-generated and unpredictable
- You're building a public-facing product where a maintained library is better

## Live Implementation

See `knowledge-mcp-server/ui.html` — `renderMarkdown()` function, used in the Changelog and Readme dashboard tabs.

## See Also

- [Markdown Fundamentals Guide](../MARKDOWN_FUNDAMENTALS_GUIDE.md) — full syntax reference for the constructs this renderer implements
