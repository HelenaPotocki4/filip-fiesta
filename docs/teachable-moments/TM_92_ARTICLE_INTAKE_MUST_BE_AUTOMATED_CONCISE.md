# TM #92: Article Intake Must Be a Structured Skill, Not Ad-Hoc Steps (June 2026)

**Doc Type**: Teachable Moment
**Tags**: workflow, article-intake, process-article, knowledge-management, automation
**Date Added**: 2026-06-27

## What Happened

TM #90 and TM #91 were both written and committed without a structured intake process.
Implementation steps (updating rules, agents, skills) were caught only because the user
noticed the gaps — not because a process required it.

## Root Cause

Writing a new article felt "done" when the file was committed. The follow-up steps — audit,
fix, implement, cross-link pair, index, commit — were treated as optional extras rather than
mandatory parts of the workflow.

## Rule

**An article is not done when the file is written. It is done when the full intake is complete.**

Full intake = audit → fix → analyze → implement → cross-link (TM only) → index → commit.

## Fix

Created `/process-article` skill at `.claude/skills/process-article/SKILL.md`.

Run it after writing any new article or TM — it auto-detects from `git status` and handles
all intake steps in one pass.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_92_ARTICLE_INTAKE_MUST_BE_AUTOMATED.md`
- 🔗 Skill: `.claude/skills/process-article/SKILL.md`
