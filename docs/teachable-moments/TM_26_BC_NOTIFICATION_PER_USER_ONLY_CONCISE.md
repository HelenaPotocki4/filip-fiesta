# TM #26: BC Notification API Is Per-User, Per-Session Only (Feb 27, 2026)

## 🚨 Problem

Spec designed `NotifyManager()` to send BC Notification to a *manager* when a *cashier* encounters a closing error. This fundamentally doesn't work — BC Notifications are per-user, per-session. The notification appears on the **cashier's** page, not the manager's.

## 🔍 Root Cause

- Assumed BC `Notification` data type could reach other users
- Didn't read Microsoft docs before designing the notification architecture
- `NotificationScope::GlobalScope` sounds like "global" = "everyone" but actually means "any page the **same user** navigates to" — and it's not even supported yet

## ✅ Solution

Three-channel approach for cross-user notification:

| Channel                      | Scope                | Purpose                                            |
| ---------------------------- | -------------------- | -------------------------------------------------- |
| BC Notification (LocalScope) | Same user, same page | Confirm to cashier that error was logged           |
| Role Center Cue              | Cross-session        | Manager sees pending error count on homepage       |
| Email                        | Cross-session        | Optional, for critical errors when manager offline |

Also fixed: added `SetData`/`GetData` pattern so notification action handlers receive context.

## ✅ DO's

1. **Read platform docs BEFORE designing** — especially for notification/messaging features
1. **BC Notification = same-session feedback only** — never for cross-user alerts
1. **Use SetData/GetData** — pass context to action handlers (codeunit + method)
1. **Use Role Center Cues** — for cross-session awareness (query error log table)
1. **Action handler must be global procedure** — with `Notification` parameter

## ❌ DON'Ts

1. **DON'T assume "notification" = "reaches other users"** — BC Notification is page-scoped
1. **DON'T use GlobalScope** — not supported by BC platform (documented as "future")
1. **DON'T design cross-user features on LocalScope** — it's per-user only
1. **DON'T forget Send() goes LAST** — after all AddAction/SetData calls

## 📋 Pattern

```al
// ✅ Same-session feedback (cashier sees this)
Notification.Message := StrSubstNo(ErrorLoggedLbl, CashRegister.Code);
Notification.Scope := NotificationScope::LocalScope;
Notification.SetData('CashRegCode', CashRegister.Code);
Notification.AddAction(ViewErrorsLbl, Codeunit::MyHandler, 'OpenDashboard');
Notification.Send();  // LAST

// ✅ Cross-session (manager sees on next login via Role Center Cue)
// → Error log table entry IS the notification
// → Role Center Cue queries: SELECT COUNT(*) WHERE Status = 'Active'

// ✅ Cross-session (email for critical)
SendManagerEmail(CashRegister, ErrorNo);
```

## 💰 Impact

Would have shipped a feature where manager NEVER sees the notification — silent failure with no error.

## 🔗 References

- [BC Notifications](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-notifications-developing)
- Agnostic: `AL_TOOLTIP_PATTERN.md` (includes notification section)
- Memory: `al_patterns/tooltip_and_notifications`
