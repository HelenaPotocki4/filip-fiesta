# AL Performance: Async Execution Patterns

**Category**: Pattern
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Async, Page Background Task, Session.StartSession, TaskScheduler, Job Queue, Performance, Background Processing

______________________________________________________________________

## Overview

BC provides four distinct mechanisms for deferring or parallelizing work: Page Background Task, Session.StartSession, TaskScheduler.CreateTask, and Job Queue Entry. Each has different capabilities, constraints, and ideal use cases. Choosing the wrong mechanism leads to blocked UI, lost work on server restart, or unnecessary complexity.

## Problem Statement

### What Problem Does This Solve?

Long-running operations — report generation, external API calls, KPI calculations — block the AL session and make the UI unresponsive. Developers attempt workarounds that are either not safe or not durable.

### When Does This Problem Occur?

- Any operation taking more than 1–2 seconds on a UI page
- Recurring scheduled work
- Fire-and-forget integrations

### Impact

Slow page load, user frustration, and session timeouts. Users abandon pages waiting for cue calculations or KPI data that could load asynchronously.

## Solution

### Approach

Select the correct async mechanism based on whether the operation needs to write to the database, survive a server restart, return a result to the page, and whether it is recurring.

### Implementation Steps

**Decision Table**

| Method                   | Can Write DB   | Same Server | Survives Restart | Cancelable     | Best For                     |
| ------------------------ | -------------- | ----------- | ---------------- | -------------- | ---------------------------- |
| Page Background Task     | NO (read-only) | YES         | NO               | YES            | Cue/KPI on live page         |
| Session.StartSession     | YES            | YES         | NO               | NO             | Fire-and-forget, same tier   |
| TaskScheduler.CreateTask | YES            | Any         | YES              | NO             | Deferred work, restart-safe  |
| Job Queue Entry          | YES            | Any         | YES              | YES (built-in) | Scheduled/recurring with log |

### Key Points

- Page Background Task is the ONLY method that is safe for live page refresh without blocking
- TaskScheduler tasks survive server restarts; Session.StartSession does not
- Never call `CurrPage.Update()` from a background task — it runs in a separate session
- Job Queue Entry is preferred for any recurring or scheduled work because it has built-in retry and logging

## Examples

**Method 1: Page Background Task**

Enqueue the task from the page trigger, then handle results in the completion trigger:

```al
// On the page — trigger in OnAfterGetRecord or OnOpenPage
var
    TaskId: Integer;
    Params: Dictionary of [Text, Text];
begin
    Params.Add('CustomerNo', Rec."No.");
    CurrPage.EnqueueBackgroundTask(
        TaskId,
        Codeunit::"Customer KPI Task",
        Params,
        5000,                                    // timeout ms
        PageBackgroundTaskErrorLevel::Warning);  // error level if it fails
end;

// Page triggers to handle result
trigger OnPageBackgroundTaskCompleted(TaskId: Integer; Results: Dictionary of [Text, Text])
var
    Balance: Decimal;
begin
    if Results.ContainsKey('Balance') then begin
        Evaluate(Balance, Results.Get('Balance'));
        Rec.Balance := Balance;            // Update display value
        CurrPage.Update(false);
    end;
end;

trigger OnPageBackgroundTaskError(TaskId: Integer; ErrorCode: Text; ErrorText: Text; ErrorCallStack: Text; var IsHandled: Boolean)
begin
    // Show warning or silently ignore — do NOT Error() here
    IsHandled := true;
end;
```

The background task codeunit runs in a READ-ONLY context:

```al
codeunit 50200 "Customer KPI Task"
{
    trigger OnRun()
    var
        Params: Dictionary of [Text, Text];
        Results: Dictionary of [Text, Text];
        CustomerNo: Code[20];
        Balance: Decimal;
    begin
        // Params passed via background task binding — read from page
        // Do read-only work; return via Results
        Results.Add('Balance', Format(Balance));
        Page.SetBackgroundTaskResult(Results);
    end;
}
```

**Method 2: Session.StartSession**

```al
var
    SessionId: Integer;
    MyRec: Record "My Table";
begin
    // Starts a new AL session on the same server tier
    // Cannot pass a return value back to the caller
    Session.StartSession(
        SessionId,
        Codeunit::"My Background Logic",
        CompanyName,
        MyRec);         // Record passed by value — snapshot at call time
end;
```

Constraints: no return value, no cancel, not restart-safe, same server tier only.

**Method 3: TaskScheduler.CreateTask**

```al
var
    RecRef: RecordRef;
begin
    RecRef.GetTable(MyRec);
    TaskScheduler.CreateTask(
        Codeunit::"My Deferred Task",       // Task codeunit
        Codeunit::"My Task Error Handler",  // Error handler codeunit (0 = none)
        true,                               // IsReady — schedule immediately
        CompanyName,
        CurrentDateTime() + 60000,          // NotBefore — run 1 minute from now
        RecRef.RecordId());                 // RecordId passed to task
end;
```

The task codeunit's `OnRun` trigger receives the RecordId. Tasks survive server restarts.

**Method 4: Job Queue Entry**

Insert a `Job Queue Entry` record pointing to a codeunit:

- `Object Type to Run = Codeunit`, `Object ID to Run = Codeunit::"My Job"`
- Set `Earliest Start Date/Time`, `Recurring Job`, `No. of Minutes between Runs`
- Built-in retry, logging, cancellation via the Job Queue Entries page
- Best for scheduled recurring work such as nightly processing or hourly sync

## Use Cases

- **Page Background Task**: cue counts, KPI totals, fact box data that should load after the page opens without blocking the UI
- **Session.StartSession**: fire-and-forget email sending, lightweight logging operations where the result is not needed by the caller
- **TaskScheduler.CreateTask**: document posting deferred to off-hours, retry-safe external API calls that must survive a server restart
- **Job Queue Entry**: nightly batch processing, hourly data sync, recurring report generation

## Related Knowledge

- `AL_PERFORMANCE_PAGE_PATTERNS.md` — avoiding CalcFields in OnAfterGetRecord
- `AL_LOCKING_PATTERNS.md` — concurrency considerations in async sessions

## References

- Microsoft Learn: "Page Background Tasks" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-page-background-tasks
- Microsoft Learn: "Task Scheduler" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-task-scheduler
- Microsoft Learn: "Job Queue" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-job-queue
