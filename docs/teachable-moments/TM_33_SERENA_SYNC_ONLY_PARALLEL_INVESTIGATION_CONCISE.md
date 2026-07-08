# TM #33: Serena Is Synchronous — Use Explore Agents for Parallel Investigation

**Date**: 2026-03-21
**Impact**: Repeated slow sequential investigations instead of fast parallel ones
**Category**: Tool Usage / Investigation Efficiency

## Problem

Used Serena tools (`find_symbol`, `search_for_pattern`, `read_file`) sequentially for a multi-faceted code investigation (return policy validation flow, test data flow, posting chain, field definitions). Each call waited for the previous one. Investigation that could take 30 seconds took 5+ minutes.

Also used wrong parameter names (`name_path` instead of `name_path_pattern`) causing errors and wasted turns.

## Root Cause

1. Serena shares a single LSP session — all calls are synchronous and cannot be parallelized
1. No documented decision framework for when to use Serena vs explore agents
1. Parameter names differ between Serena tools (`name_path_pattern` for find_symbol, `name_path` for find_referencing_symbols)

## Solution

### Decision Matrix: Serena vs Explore Agents

| Scenario                           | Tool                              | Why                                  |
| ---------------------------------- | --------------------------------- | ------------------------------------ |
| Single symbol lookup               | Serena `find_symbol`              | Fast, precise                        |
| Single file read                   | Serena `read_file`                | Direct                               |
| Single pattern search              | Serena `search_for_pattern`       | Reliable                             |
| **Multi-file investigation**       | **Explore agents (parallel)**     | **3-5x faster**                      |
| **Tracing call chains**            | **Explore agents**                | **Can grep + read in parallel**      |
| **Root cause analysis (3+ files)** | **Explore agents (2-3 parallel)** | **Each agent covers different area** |
| Quick edit                         | Serena `replace_content`          | Precise regex                        |

### Rule of Thumb

> **1-2 lookups → Serena directly. 3+ lookups across files → explore agents in parallel.**

### Serena Parameter Quick Reference

```
find_symbol:              name_path_pattern (NOT name_path)
find_referencing_symbols: name_path + relative_path (file only, NOT directory)
replace_symbol_body:      name_path (NOT name_path_pattern)
search_for_pattern:       substring_pattern (regex)
```

## DO's and DON'Ts

✅ **DO**: Use explore agents for multi-file investigations (launch 2-3 in parallel)
✅ **DO**: Use Serena for single precise lookups and edits
✅ **DO**: Store Serena parameter reference in memory
✅ **DO**: Fall back to `search_for_pattern` when `find_symbol` returns `[]` (AL LSP limitation)

❌ **DON'T**: Chain 10+ sequential Serena calls when 2-3 parallel explore agents would be faster
❌ **DON'T**: Use `name_path` for `find_symbol` (it's `name_path_pattern`)
❌ **DON'T**: Pass a directory to `find_referencing_symbols` (requires a file path)
❌ **DON'T**: Assume Serena can be parallelized — it's one LSP, one call at a time
❌ **DON'T**: Assume explore agents can find all files — they miss uncommitted/branch-only/gitignored files that Serena (working tree) CAN see

## Additional Gotcha: Explore Agents vs Serena File Visibility

- **Serena** reads the **working tree** directly — sees uncommitted changes, feature branch files, everything in the filesystem
- **Explore agents** use grep/glob/view which may be affected by `.gitignore`, branch state, or search path issues
- If files exist only on a feature branch or are uncommitted, explore agents may report "file not found"
- **Workaround**: For branch-only files, use Serena for reads; use explore agents only for committed/stable codebase areas
