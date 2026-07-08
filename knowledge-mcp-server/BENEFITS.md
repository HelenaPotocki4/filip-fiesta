# Why This Server Helps

> One index. Two very different consumers. Both get something they can't get any other way.

Every project's documentation serves two audiences at once: the **AI agents** that need to act
on it correctly, and the **humans** who wrote it and have to keep it useful. Most tooling picks
one. This server is built so the same hybrid-search index pays off for both — an AI agent gets
grounded, verifiable answers instead of guesses; a human team gets a knowledge base that
actually stays current instead of rotting in a wiki nobody opens.

---

## For AI Agents

**Grounded answers instead of hallucinated ones.**
An AI assistant with no access to your project's docs has one option when asked "how do we
handle X here?" — generate something plausible from general training data. `search_knowledge()`
and `get_answer()` return the actual section of the actual file your team wrote, with a citation
(`heading_path`) showing exactly where it came from. Wrong answers become verifiable-wrong
answers, not silent ones.

**Deterministic, local, and fast.**
Every query runs against a local SQLite database — no external API round-trip, no rate limit, no
per-token cost, no network dependency. Results land in 50–300 ms. An agent can call
`search_knowledge()` as often as a task needs without budget anxiety.

**A structured tool interface, not free-text guessing.**
Ten purpose-built tools (`search_knowledge`, `get_answer`, `get_pattern`, `get_teachable_moment`,
`get_instruction`, `list_instructions`, `get_related_articles`, `add_note`, `get_recent_articles`,
`propose_article`) plus any domain-scoped Topic Card tools the project has defined — each with a
clear signature and a clear return shape. An agent doesn't have to parse unstructured web results
or guess which file might be relevant.

**Discoverability beyond the literal query.**
`get_related_articles()` surfaces up to 5 semantically related documents from a single filepath
or title — useful when an agent has found one relevant article and needs the surrounding context
it doesn't know to search for by name. `get_recent_articles()` answers "what's new since I last
looked?" without re-running a full search.

**A write path back into the knowledge base.**
Most retrieval tools are read-only. `add_note()` lets an agent index a new finding mid-session
without leaving the conversation. `propose_article()` goes further — an agent with no filesystem
access and no admin credentials can still submit a full draft article for human review via the
dashboard's Staging tab. Knowledge an agent discovers doesn't have to evaporate at the end of the
session; it can become part of the index the next agent searches.

**Section-level precision, not whole-document dumps.**
Search results come back chunked by heading, with the exact `heading_path` shown — an agent gets
the three paragraphs that answer the question, not a 2,000-line file it has to re-parse. Full
documents are still available (`get_pattern`, `get_instruction`) when complete context is what's
needed.

---

## For Humans / Teams

**Zero cost, zero cloud, zero telemetry.**
Everything runs locally — no subscription, no per-seat fee, no data leaving the machine. Admin-
gated tabs (Settings, Logs, Upload, Staging, Changelog) keep shared or team deployments safe
behind a configurable password.

**Institutional knowledge stops living only in Slack and tribal memory.**
The patterns, conventions, and lessons a team accumulates are only useful if they're findable
later. A hybrid FTS5 + semantic index means a teammate — or their AI assistant — doesn't need to
remember the exact filename or phrasing to find the right article.

**Always current, with no manual re-sync step.**
A background watchdog re-indexes any changed Markdown file within a few seconds. Edit a doc, and
the next search — by a human or an AI — already reflects it. There's no "remember to rebuild the
index" step to forget.

**The knowledge base is graded, not just accumulated.**
The Quality tab scores every article (0–100, A–F) against structural and metadata checks, with a
configurable pass/fail threshold and one-click Ollama-assisted reformatting for anything below
it. Docs don't just pile up — they get actively kept in shape.

**Analytics show you what to write next, not just what exists.**
Query logs, per-tool hit/miss breakdowns, coverage-gap clustering, and "dead zone" article
detection turn the Analytics tab into a to-do list: what are people (and agents) actually asking
that the docs don't answer well yet?

**Faster onboarding, measured in seconds instead of days.**
A new team member's AI assistant can answer "how do we do X in this codebase?" from the team's
actual conventions on day one, instead of the new hire having to track down the one person who
remembers.

**Works with whatever Markdown you already have.**
No required folder structure, no proprietary format, no framework lock-in. Point it at your
existing `docs/` tree and it indexes what's there. Any language, any project.

**A safe, reviewed path for AI-contributed knowledge.**
The Staging tab means an agent's `propose_article()` submission never lands in the searchable
index unversioned or unreviewed — a human sees a quality-graded preview, can edit inline, and
explicitly confirms before it's indexed. AI agents can contribute; humans stay the gatekeeper.

---

## Why Both Lists Matter Together

An index that only serves AI agents becomes another black box a team can't audit or improve. An
index that only serves humans is just a search bar. The point of this server is that one
underlying database — one source of truth — does both jobs at once: agents get grounded,
low-latency answers *and* a way to contribute back what they learn; humans get a documentation
system that stays healthy because its actual usage (what's searched, what's missing, what's
stale) is visible and measurable, not guessed at.
