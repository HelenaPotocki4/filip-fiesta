# TM #91: User Manuals Must Include Administrator Setup (June 2026)

**Doc Type**: Teachable Moment
**Tags**: documentation, user-manual, administrator-setup, manual-writer, feature-completeness
**Date Added**: 2026-06-27

## What Happened

The Gift Cards user manual was written with "Don't worry about the setup! Your administrator
has already configured the gift card types and amounts." — but no setup guide existed anywhere
in the repo. A user testing gift cards had no way to configure the feature.

## Root Cause

The manual was written from the cashier's perspective only. The assumption was that setup
is "someone else's problem" — but a manual is the primary reference for the whole feature,
not just one role. If setup is missing from the manual, it is missing from the project.

## Rule

A feature manual is complete only when it covers **every role** that must act on the feature:

| Role | What they need |
|---|---|
| Cashier / end user | Step-by-step daily workflows |
| Store manager | Supervisor-only actions (void, override) |
| **Administrator** | **How to configure the feature before anyone can use it** |

If the feature has a setup gate (e.g., `Gift Card Enabled = false` blocks everything), the
manual **must** document how to open that gate. Dismissing setup with "your admin has done
this" is only acceptable if a separate administrator guide exists and is linked.

## Fix

Add an **Administrator Setup** section to the feature's user manual covering every action
needed before anyone can use the feature: enable flag, create master records, set defaults,
activate Job Queues, verify.

Change any dismissal line (e.g. "your admin has done this") to direct navigation:
*"Are you an administrator setting up [feature] for the first time? See Administrator Setup
at the bottom of this manual."*

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_91_USER_MANUAL_MUST_INCLUDE_SETUP.md`
