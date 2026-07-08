# Logging Patterns Guide

**Last Updated**: 2026-05-16\
**Status**: Active Reference\
**Audience**: All developers — customize for your framework

______________________________________________________________________

## Overview

This guide covers universal logging principles and log-level conventions. Apply these patterns regardless of language or framework; replace the generic examples with your project's actual logging library once the template is initialized.

______________________________________________________________________

## Table of Contents

1. [Generic Logging Principles](#generic-logging-principles)
1. [Log Levels Guide](#log-levels-guide)
1. [Related Resources](#related-resources)

______________________________________________________________________

## Generic Logging Principles

> **TODO**: Customize this section for your logging framework (e.g., Python `logging`, .NET `ILogger`, Java `SLF4J`, Node.js `winston`).

1. **Use Structured Logging**: Include context with every entry — `user_id`, `entity_id`, `operation`, correlation IDs.
1. **Log Levels**: Use the correct level (see table below). Avoid logging everything at `INFO` or `ERROR`.
1. **Performance Logging**: Track slow operations; log duration for any call exceeding a threshold.
1. **Security Logging**: Log authentication events, authorization decisions, and sensitive data access.
1. **Avoid PII**: Never log passwords, tokens, secrets, or personally identifiable information.
1. **Correlation IDs**: Propagate a request/session ID across all log entries for a single workflow so you can trace end-to-end.

______________________________________________________________________

## Log Levels Guide

| Level        | When to Use                                                                   | Example                                                    |
| ------------ | ----------------------------------------------------------------------------- | ---------------------------------------------------------- |
| **DEBUG**    | Detailed diagnostic information — development and troubleshooting only        | Variable values, SQL queries, loop counters                |
| **INFO**     | Normal operation milestones completed successfully                            | "Order #123 saved", "User logged in"                       |
| **WARNING**  | Unexpected condition occurred but the application handled it gracefully       | Retry succeeded after failure, config fallback used        |
| **ERROR**    | An error occurred; the application continues but the current operation failed | Database write failed, external API timeout                |
| **CRITICAL** | Application-level failure requiring immediate intervention                    | Cannot connect to database at startup, unrecoverable state |

______________________________________________________________________

## Related Resources

- **[Security Best Practices Guide](SECURITY_GUIDE.md)** — covers audit logging for authentication and authorization events
- **[Testing Guide](TESTING_GUIDE.md)** — covers testing strategies that include log verification
- **[Error Handling Patterns Guide](ERROR_HANDLING_GUIDE.md)** — covers structured error messages and secure error reporting
