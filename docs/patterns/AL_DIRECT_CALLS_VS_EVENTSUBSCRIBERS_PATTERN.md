# AL Direct Calls vs EventSubscribers — Same App Rule

## The Rule

> **Same application = direct procedure calls. EventSubscribers are for EXTERNAL extensions only.**

When the caller and callee are in the **same AL app**, call procedures directly.
`[EventSubscriber]` is an extensibility mechanism for code that lives in a **different app**
(a partner extension, a per-tenant customization, etc.).

## Why This Matters

1. **Readability** — Direct calls show the full execution path. Subscribers hide it.
1. **Debuggability** — You can step into a direct call. Subscriber discovery requires
   searching for `[EventSubscriber]` attributes across all files.
1. **Performance** — Event dispatch has overhead (subscriber resolution, binding checks).
1. **Coupling clarity** — Direct call = intentional dependency. Subscriber = loose coupling
   that only makes sense across app boundaries.

## Pattern

```al
// ❌ WRONG — same app using EventSubscriber
// In Codeunit A (same app)
[IntegrationEvent(false, false)]
local procedure OnBeforePost(var Header: Record "Retail Header-RetBET")
begin
end;

// In Codeunit B (same app)
[EventSubscriber(ObjectType::Codeunit, Codeunit::"Posting Codeunit", 'OnBeforePost', '', false, false)]
local procedure HandleOnBeforePost(var Header: Record "Retail Header-RetBET")
begin
    ReturnPolicy.ValidateReturnPolicy(Header);  // hidden call path
end;

// ✅ CORRECT — same app using direct call
// In the posting codeunit (same app)
procedure Post(var Header: Record "Retail Header-RetBET")
var
    ReturnPolicy: Codeunit "Ret. Return Policy-RetBET";
begin
    ReturnPolicy.ValidateReturnPolicy(Header);  // visible, debuggable
    // ... continue posting
end;
```

## When to Use Each

| Scenario                                                       | Approach                                  |
| -------------------------------------------------------------- | ----------------------------------------- |
| Calling code in the **same app**                               | ✅ Direct procedure call                  |
| Allowing **external apps** to hook in                          | ✅ `[IntegrationEvent]` on your procedure |
| Reacting to events from **another app** (Base App, System App) | ✅ `[EventSubscriber]`                    |
| Reacting to events from **your own app**                       | ❌ Direct call instead                    |

## IntegrationEvent Is Still Useful

You CAN (and should) publish `[IntegrationEvent]` on key procedures so that **external**
extensions can subscribe. But your own app should never be the subscriber to its own events.

```al
// ✅ Publish event for external extensibility
[IntegrationEvent(false, false)]
local procedure OnAfterValidateReturnPolicy(var Header: Record "Retail Header-RetBET"; IsValid: Boolean)
begin
    // External apps can subscribe to this
end;

// ✅ Call it after your direct logic
procedure ValidateReturnPolicy(var Header: Record "Retail Header-RetBET")
begin
    // Direct validation logic here...
    
    OnAfterValidateReturnPolicy(Header, IsValid);  // fire event for external subscribers
end;
```

## Decision Flowchart

```
Is the caller in the SAME app as the callee?
  ├─ YES → Direct procedure call
  └─ NO  → Is there an IntegrationEvent published?
              ├─ YES → [EventSubscriber]
              └─ NO  → Request event from app publisher
```

## EventSubscriber Attribute Syntax Preference

When `[EventSubscriber]` is the correct tool (for Base App, System App, or another app),
prefer the event name as an identifier instead of a quoted string.

```al
// ❌ Avoid quoted event names when writing new subscriber code
[EventSubscriber(ObjectType::Codeunit, Codeunit::"Item Jnl.-Post Line", 'OnAfterPostItemJnlLine', '', true, true)]

// ✅ Preferred style
[EventSubscriber(ObjectType::Codeunit, Codeunit::"Item Jnl.-Post Line", OnAfterPostItemJnlLine, '', true, true)]
```

This keeps subscriber declarations aligned with the user's preferred AL style for event binding.

## Common Mistake

AI agents default to `[EventSubscriber]` because it "feels" like best practice from
reading Microsoft documentation. But Microsoft docs describe **cross-app** patterns.
Within a single app, direct calls are simpler, faster, and more maintainable.
