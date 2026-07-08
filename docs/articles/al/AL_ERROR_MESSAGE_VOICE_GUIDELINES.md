# AL Error Message Voice Guidelines

**Category**: Best Practice
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Error Messages, UX Writing, Voice, Tone, Error Dialog, Labels

______________________________________________________________________

## Overview

Microsoft has documented guidelines for error message text in Business Central. These rules govern word choice, tone, sentence structure, and what information to show vs hide. Following them makes errors self-service and reduces support calls.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Developer-written error messages often use technical jargon, negative framing, or system-state language that confuses users and does not tell them what to do.

### When Does This Problem Occur?

Any `Error()`, `Message()`, or `ErrorInfo` in AL — whenever text is shown to users.

### Impact

Confused users; support tickets; negative UX perception. When users cannot understand what went wrong or what to do next, they cannot self-serve and must contact support.

______________________________________________________________________

## Solution

### Approach

Apply Microsoft's documented error message rules at every point where user-facing text is written. The rules cover: word choice, framing, tone, sentence structure, localization, and what to show vs hide in detailed messages.

### Implementation Steps

1. **Avoid banned words and phrases** — check every error against the avoidance list
1. **Describe the problem, not the system state** — users need to know what to do, not what BC is doing internally
1. **Use positive framing** — say what the user CAN do
1. **Use contractions** — more human and readable
1. **Apply sentence case to titles** — first word capitalized only, no punctuation at end
1. **Keep the title short; expand in message body** — use DetailedMessage for technical context
1. **Declare all strings as Label variables** — mandatory for localization

### Key Points

- **All user-facing error strings must be `Label` variables**: string literals cannot be translated
- **`Comment` on Label must describe `%1`, `%2` placeholders**: translators need this to produce correct output
- **`DetailedMessage` on ErrorInfo is hidden by default**: safe for technical IDs that users do not need
- **Test your message as a non-technical user**: does it tell you what happened AND what to do?
- **"Cannot" as standalone opener**: often leads to negative framing — rewrite as a positive instruction

______________________________________________________________________

## Examples

### Example 1: Words and Phrases to Avoid

**Context**: Reference table of banned language and why it fails.

| Avoid                                      | Reason                                                  |
| ------------------------------------------ | ------------------------------------------------------- |
| "error", "issue", "failed", "failure"      | Negative; says what went wrong, not what to do          |
| "denied", "invalid", "illegal"             | Legalistic; confrontational tone                        |
| "Oops", "Hmmm", "Oh no", "We're sorry"     | Patronizing; does not help users fix the problem        |
| Developer error codes in user-visible text | Users cannot interpret them; put in "Technical Details" |
| Title ending with punctuation              | Against BC UX convention                                |
| "Cannot" as a standalone opener            | Often leads to negative framing                         |

### Example 2: Rule 1 — Describe the Problem, Not the System State

**Context**: Replacing system-state messages with problem descriptions.

```al
// BAD — describes system state
Error('Post failed.');
Error('Customer validation failed.');

// GOOD — describes the problem
Error('The invoice can''t be posted because payment terms are missing.');
Error('The customer doesn''t have a payment terms code.');
```

**Explanation**: Users understand business concepts, not BC's internal processes. "Post failed" says nothing actionable. "The invoice can't be posted because payment terms are missing" tells users exactly what is preventing them from continuing.

### Example 3: Rule 2 — Positive Framing

**Context**: Replacing negative blocking statements with actionable guidance.

```al
// BAD — only says what's not possible
Error('Cannot post without a payment terms code.');

// GOOD — tells what to do
Error('Add a payment terms code to the customer before posting.');
```

**Explanation**: The positive framing gives users a clear action to take. The negative framing leaves them wondering what to do next.

### Example 4: Rule 3 — Use Contractions

**Context**: Making messages sound human rather than legalistic.

```al
// BAD — formal and stiff
Error('You are not allowed to delete posted entries.');

// GOOD — sounds human
Error('Only admins can delete posted entries.');
```

**Explanation**: Contractions reduce formality and make messages easier to read. They also tend to be shorter, which is better for error dialogs.

### Example 5: Rule 4 — Sentence Case for Titles

**Context**: Correct title casing for ErrorInfo.Title.

```al
// BAD
EI.Title := 'Payment Terms Missing';     // Title case
EI.Title := 'Payment Terms Are Missing!'; // Punctuation at end

// GOOD
EI.Title := 'Payment terms are missing';  // Sentence case, no punctuation
```

**Explanation**: BC UX convention uses sentence case (capitalize only the first word) for titles and no punctuation at the end. This matches the style of all built-in BC error titles.

### Example 6: Rule 5 — Title and Message Structure

**Context**: Separating the short title, explanatory body, and technical detail.

```al
EI.Title := 'Payment terms are missing';      // One sentence, identifies the problem
EI.Message := 'Add payment terms to this customer before posting. ' +
    'Payment terms tell BC how long the customer has to pay.'; // Explains context
EI.DetailedMessage := 'Required field: Customer."Payment Terms Code"';  // Technical detail hidden until user expands
```

**Explanation**: The title is short and identifies the problem. The message body explains why and what to do. The detailed message contains technical information that developers or power users can expand — it is hidden from regular users by default.

### Example 7: Good vs Bad Examples Table

**Context**: Quick reference comparison of bad and good message text.

| Bad                                   | Good                                                         |
| ------------------------------------- | ------------------------------------------------------------ |
| "Error: Invalid Customer No."         | "The customer doesn't exist"                                 |
| "Post Failed!"                        | "The invoice can't be posted"                                |
| "You are not allowed to delete this." | "Only admins can delete posted entries"                      |
| "GL Account 4010 not found."          | "G/L account 4010 is missing from the chart of accounts"     |
| "Oops! Something went wrong."         | "The connection to the payment provider timed out"           |
| "Error 0x80040010"                    | (hide in DetailedMessage; show human description in Message) |

### Example 8: Localizable Label Variables

**Context**: Correct declaration of error message strings for translation.

```al
var
    PaymentTermsMissingErr: Label 'Payment terms are missing', Comment = 'Error title';
    PaymentTermsMissingDetailErr: Label 'Add a payment terms code to the %1 customer before posting.',
        Comment = '%1 = Customer No.';
begin
    Error(PaymentTermsMissingDetailErr, Rec."No.");
end;
```

**Explanation**: Every user-facing string is a `Label` variable. The `Comment` describes each placeholder for translators. String literals bypass the localization system entirely.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Apply when: writing any `Error()`, `Message()`, or `ErrorInfo` in AL
- Apply when: reviewing existing error messages for tone and clarity
- Apply when: setting up a code review checklist for new AL code

### When NOT to Apply This Knowledge

- Do not apply: to internal log messages (`Session.LogMessage`) — those are for developers and can use technical language
- Do not apply: to comments in code — these guidelines are for user-visible text only

______________________________________________________________________

## Related Knowledge

### Related Articles

- `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` — fix-it and show-it action buttons that complement good message text
- `AL_PATTERN_ERROR_HANDLING.md` — ErrorInfo structure and collectible errors

### See Also

- `Label` variable naming convention: suffix error labels with `Err`, message labels with `Msg`, question labels with `Qst`
- `DetailedMessage` is shown only when the user explicitly expands "Technical Details" — safe for error codes and field names

______________________________________________________________________

## References

### Documentation

- Microsoft Learn: "Error Message Best Practices" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-error-handling-guidelines
- Microsoft Learn: "Labels and Localization" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-labels

______________________________________________________________________

## Version History

| Date       | Version | Changes          | Author          |
| ---------- | ------- | ---------------- | --------------- |
| 2026-05-29 | 1.0     | Initial creation | Developer Agent |
