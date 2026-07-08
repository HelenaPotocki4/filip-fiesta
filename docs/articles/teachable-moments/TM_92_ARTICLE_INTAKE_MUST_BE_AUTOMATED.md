# TM #92: Article Intake Must Be a Structured Skill, Not Ad-Hoc Steps (June 2026)

**Doc Type**: Teachable Moment
**Tags**: workflow, article-intake, process-article, knowledge-management, automation
**Date Added**: 2026-06-27

______________________________________________________________________

## What Happened

TM #90 and TM #91 were both written and committed without a structured intake process.
Neither had concise counterparts in `docs/teachable-moments/`. Neither triggered cross-link
creation, INDEX updates, or implementation checks. Implementation steps (updating rules,
agents, skills) were caught only because the user manually noticed the gaps — not because
a process required it.

## Root Cause

Writing a new article felt "done" when the file was committed. The follow-up steps were
treated as optional extras rather than mandatory workflow stages:

- Audit the article quality (article-auditor)
- Fix any flagged issues
- Analyze for actionable repo changes (rule files, skill edits, agent updates)
- Implement those changes
- Create concise pair (TM only) and cross-link both directions
- Register in INDEX
- Commit everything together

Each step was known in principle but was only done when someone remembered to do it.
No process enforced completeness.

## Rule

**An article is not done when the file is written. It is done when the full intake is complete.**

Full intake sequence:

| Step       | Action                                                        |
| ---------- | ------------------------------------------------------------- |
| Audit      | Run article-auditor; get grade + findings                     |
| Fix        | Apply Critical/Important findings from auditor                |
| Analyze    | Extract what the article requires the repo to implement       |
| Implement  | Apply rule files, skill edits, agent updates                  |
| Cross-link | For TMs: create concise pair if missing; link both directions |
| Index      | Register in `docs/articles/INDEX.md`                          |
| Commit     | Stage all changed files together; one commit                  |

## Fix

Created `/process-article` skill at `.claude/skills/process-article/SKILL.md` (2026-06-27).

The skill auto-detects new or modified articles from `git status`, runs through all intake
steps in order, and commits everything as a single unit. Invoke it after writing any new
article or TM.

## When to Invoke

- After writing a new KB article (`docs/articles/`)
- After writing a new TM (`docs/articles/teachable-moments/`)
- After running an analyzer agent that produced new concise TMs
- Before any shutdown that includes new article work

## Source

June 2026 — TM #90 and TM #91 both committed without structured intake: no concise pairs, no INDEX entries, no implementation checks. Gaps caught only by manual user review. Template version: v2.43.0.

______________________________________________________________________

## Links

- 🔗 Concise: `docs/teachable-moments/TM_92_ARTICLE_INTAKE_MUST_BE_AUTOMATED_CONCISE.md`
- 🔗 Skill: `.claude/skills/process-article/SKILL.md`
- 🔗 Related: `docs/articles/teachable-moments/TM_90_GIT_SQUASH_MERGE_BRANCH_DETECTION.md` — example of TM missing intake
- 🔗 Related: `docs/articles/teachable-moments/TM_91_USER_MANUAL_MUST_INCLUDE_SETUP.md` — example of TM missing intake
