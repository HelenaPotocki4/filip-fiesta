# TM #25: Read = Execute, Not Just Observe

**Date**: Feb 26, 2026

**Problem**: Read MANDATORY_READ_BEFORE_STARTING.md completely but did NOT execute the Serena auto-start commands in Section 1. Treated command blocks as informational text.
**Root Cause**: "Reading" a mandatory file ≠ running its commands. Section 1 contains executable startup checks, not prose.
**Solution**: After reading MANDATORY_READ, immediately EXECUTE every command block — verify results before moving on.

**DO:** Read mandatory file → Run each command block → Verify output
**DON'T:** Read mandatory file → Understand content → Move on without executing

**Impact**: User had to prompt twice; trust erosion.
