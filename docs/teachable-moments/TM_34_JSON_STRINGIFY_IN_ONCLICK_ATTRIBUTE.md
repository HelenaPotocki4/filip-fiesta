# TM #34: `JSON.stringify` in HTML `onclick` Attributes Breaks on String Values

**Date**: 2026-06-02

**Problem**: Filter buttons in a dashboard were built with `innerHTML` and `JSON.stringify` for the argument:

```javascript
el.innerHTML = _docTypes.map(t =>
  `<button onclick="filterDocs(${JSON.stringify(t)}, this)">${docTypeLabel(t)}</button>`
).join('');
```

For `t = "guide"`, `JSON.stringify("guide")` produces `"guide"` (with literal double-quote characters). The resulting HTML is:

```html
<button onclick="filterDocs("guide", this)">Guides</button>
```

The browser's HTML parser sees the `onclick` attribute value as just `filterDocs(` — the first inner `"` closes the attribute. The rest (`guide", this)`) becomes unparsed junk. **The click handler is silently dead.** No console error. The button renders perfectly but does nothing.

**Why it's deceptive**: The page looks correct. The buttons have the right labels. Only testing by actually clicking reveals the failure.

**Fix**: Use single quotes inside the double-quoted HTML attribute:

```javascript
`<button onclick="filterDocs('${t}', this)">${docTypeLabel(t)}</button>`
```

This is safe when `t` is a controlled internal identifier (like `guide`, `pattern`, `instruction`). If `t` could contain user-supplied content with single quotes, use HTML entity escaping instead:

```javascript
const safeT = JSON.stringify(t).replace(/"/g, '&quot;');
`<button onclick="filterDocs(${safeT}, this)">${docTypeLabel(t)}</button>`
```

**General Rule**: When embedding JS arguments inside HTML attribute `onclick="..."`:

- Use **single quotes** for string arguments: `onclick="fn('value', this)"`
- Never use `JSON.stringify` for strings in a double-quoted attribute — it produces double-quoted output that breaks the attribute
- `JSON.stringify` is safe for **numbers** and **booleans** (no quotes produced): `onclick="fn(${JSON.stringify(42)}, this)"`
- For complex objects, use `data-*` attributes and read them in the handler instead

**Consistent pattern** — use the All button as a template:

```javascript
// All button — works correctly (single quotes):
`<button onclick="filterDocs('', this)">All</button>`

// Type buttons — must match:
`<button onclick="filterDocs('${t}', this)">${label}</button>`
```

**Applies to**: Any `innerHTML`/`insertAdjacentHTML` template that embeds JS string arguments in `onclick`, `onchange`, `oninput`, or any other event handler attributes.
