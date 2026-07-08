# FEATURE: Combined Docs Tab (Overview + README + Manual)

**Status**: Planned  
**Estimated effort**: ~2h  
**Branch**: `feature/combined-docs-tab`

---

## Problem

Overview, README, and Manual are three separate nav tabs that all render markdown fetched from the server. They serve closely related purposes (orientation, server docs, user guide) and are rarely visited independently. Three nav slots for essentially the same interaction pattern clutters the nav bar.

---

## Goal

Merge the three tabs into a single **"Docs"** tab with internal section navigation (sub-tabs). One nav button, one tab `<div>`, three pill-buttons inside to switch between sections. Behaviour and fetch logic otherwise unchanged.

---

## UI Design

### Nav bar (after)
```
Status · Overview · Search · Documents · Analytics · Article Feed · Docs · Setup · 🔒 Admin
```
`Overview` stays as its own tab (it is the default landing tab and contains server-specific summary content). Only `Readme` and `Manual` are merged into `Docs`.

> **Note**: If the product owner decides Overview should also move in, this spec supports it with a one-line change — just add a third section. Treat it as deferred until confirmed.

### Docs tab layout
```
┌─────────────────────────────────────────┐
│  [ README ]  [ Manual ]                 │  ← section pills (top of tab)
├─────────────────────────────────────────┤
│                                         │
│  <rendered markdown content>            │
│                                         │
└─────────────────────────────────────────┘
```

- Default section on first open: **README**
- Active pill is highlighted with the accent colour (same pattern as existing filter pills)
- Section choice is remembered in `localStorage` under key `km_docs_section`

---

## Implementation Plan

### 1. HTML changes

**Remove** two nav buttons:
```html
<!-- DELETE -->
<button onclick="switchTab('readme', this)">Readme</button>
<button onclick="switchTab('manual', this)">Manual</button>
```

**Add** one nav button in their place:
```html
<button onclick="switchTab('docs', this)">Docs</button>
```

**Remove** the two separate tab `<div>`s (`tab-readme`, `tab-manual`) and their content divs.

**Add** a new combined tab `<div>`:
```html
<div class="tab" id="tab-docs">
  <div class="filters" id="docsSectionNav">
    <button class="active" onclick="switchDocsSection('readme', this)">README</button>
    <button onclick="switchDocsSection('manual', this)">Manual</button>
  </div>
  <div id="docsContent" class="md-body"><p style="color:var(--muted)">Loading…</p></div>
</div>
```

### 2. JavaScript changes

**`switchTab`** — remove the two old dispatch lines, add one:
```js
// REMOVE:
if (name === 'readme')  loadMarkdownTab('readme');
if (name === 'manual')  loadMarkdownTab('manual');

// ADD:
if (name === 'docs') loadDocsSection();
```

**`_loadedTabs`** — the existing Set continues to serve as the cache guard. The cache keys change from `'readme'` / `'manual'` to `'docs:readme'` / `'docs:manual'`.

**New state variable** (declare near other `let` declarations, before the `_loadedTabs` block):
```js
let _docsSection = 'readme';
```

**New function `switchDocsSection(section, btn)`**:
```js
function switchDocsSection(section, btn) {
  _docsSection = section;
  document.querySelectorAll('#docsSectionNav button').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  else {
    const match = document.querySelector(`#docsSectionNav button[onclick*="'${section}'"]`);
    if (match) match.classList.add('active');
  }
  try { localStorage.setItem('km_docs_section', section); } catch(e) {}
  loadDocsSection();
}
```

**New function `loadDocsSection()`**:
```js
async function loadDocsSection() {
  const section = _docsSection;
  const cacheKey = 'docs:' + section;
  if (_loadedTabs.has(cacheKey)) return;
  _loadedTabs.add(cacheKey);
  const el = document.getElementById('docsContent');
  el.innerHTML = '<p style="color:var(--muted)">Loading…</p>';
  try {
    const r = await fetch(BASE + '/' + section, { cache: 'no-store' });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const d = await r.json();
    el.innerHTML = d.content
      ? renderMarkdown(d.content)
      : '<p style="color:var(--muted)">No content available.</p>';
  } catch(e) {
    _loadedTabs.delete(cacheKey);
    el.innerHTML = `<p style="color:var(--red)">Failed to load: ${e.message}</p>`;
  }
}
```

**Tab restore** (`setTimeout` block) — the stored value `'readme'` or `'manual'` in localStorage must be migrated on first load. Add migration at the top of the restore callback:
```js
// Migrate old single-tab keys to the new combined tab
if (last === 'readme' || last === 'manual') {
  try { localStorage.setItem('km_docs_section', last); } catch(e) {}
  last = 'docs';
}
```

**Section restore** — inside the `setTimeout` callback, after the tab is resolved, restore the last docs section:
```js
try {
  const savedSection = localStorage.getItem('km_docs_section');
  if (savedSection === 'manual') {
    _docsSection = 'manual';
    const manualBtn = document.querySelector(`#docsSectionNav button[onclick*="'manual'"]`);
    if (manualBtn) switchDocsSection('manual', manualBtn);
  }
} catch(e) {}
```
This runs unconditionally (the docs section state should be restored regardless of which tab is active).

### 3. `ADMIN_TAB_IDS` — no change needed

`readme` and `manual` are not in `ADMIN_TAB_IDS`. The new `docs` tab is also not admin-gated. No change required.

---

## Server-side changes

None. The `/readme` and `/manual` endpoints already exist and are unchanged. The new tab simply calls them with the same fetch logic.

---

## What to keep unchanged

- `loadMarkdownTab` and the `_loadedTabs` Set remain for `overview` and `changelog` (still separate tabs)
- The `overview` tab stays as a standalone nav item and default landing tab
- The `changelog` tab stays admin-gated and separate

---

## Acceptance criteria

- [ ] Single "Docs" nav button replaces "Readme" and "Manual"
- [ ] README section loads by default on first open
- [ ] Clicking Manual pill loads manual content; active pill updates correctly
- [ ] Content is cached — switching between sections after first load does not re-fetch
- [ ] Hard refresh with `km_last_tab = 'docs'` restores the Docs tab and the last-viewed section
- [ ] Hard refresh with old `km_last_tab = 'readme'` or `'manual'` (migration case) restores Docs tab with the correct section active
- [ ] No regression on Overview, Search, Documents, Analytics, or admin tabs
