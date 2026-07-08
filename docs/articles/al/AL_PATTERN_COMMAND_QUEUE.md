# AL Command Queue Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, Command Queue, Interface, ICommand, Sequential Processing, Batch, Decoupling, Testability, In-Memory, Linked List, Codeunit
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The Command Queue pattern controls the flow of multiple sequential processes by wrapping each operation in a command object and executing them through a shared queue. Instead of chaining conditional logic or calling processes inline, the caller builds a queue of commands and drains it in a single execution loop.

In AL, the pattern is built on three components: an `ICommand` interface that all commands must implement, a `Queue` codeunit that manages an in-memory linked list, and `QueueEntry` codeunits that act as nodes. The result is a batch execution engine that is easy to extend without modifying the caller.

> **Critical limitation**: The queue lives entirely in memory. If the Business Central service session restarts or an unhandled error escapes a command's `Execute` procedure, the queue is lost and must be rebuilt from scratch.

______________________________________________________________________

## Problem Statement

### Complex Conditional Logic in Multi-Step Operations

Executing multiple sequential processes in BC without a pattern typically results in long chains of conditional logic:

```al
if PostOrder1 then
    if PostOrder2 then
        if SendEmail then
            ...
```

Each new step adds another nesting level. Error handling is duplicated or omitted. The order of operations is embedded in the conditional structure and cannot be changed without rewriting the caller.

### Unmaintainable Batch Posting Code

Batch operations — posting multiple orders, running dependent pre-posting steps, sending a summary notification on completion — are common in Business Central. Without a structured approach, each batch accumulates its own ad hoc sequencing logic, making the code difficult to read and impossible to reuse across scenarios.

### No Isolation Between Operations

When processes are chained inline, a failure in one step often contaminates the state of the next. The Command Queue pattern isolates each operation in its own codeunit: each command handles its own error logic, and the caller decides what a failure means for queue execution.

______________________________________________________________________

## When to Use

- **Batch sequential operations** — posting multiple sales orders, executing a series of dependent pre-processing steps, then sending a summary notification on completion.
- **Reducing conditional complexity** — anywhere a `case` or `if-else` chain grows because a new process type keeps being added to an existing loop.
- **Improving testability** — individual command codeunits can be tested in isolation; the queue draining logic can be tested with stub commands.
- **Decoupled extensibility** — new process types are added by implementing `ICommand` and pushing to the queue; neither the `Queue` codeunit nor the caller changes.

______________________________________________________________________

## When NOT to Use

- **Single process** — if only one operation must run, wrapping it in a queue is overkill. Use a direct procedure call.
- **Persistent work queue** — the in-memory queue does not survive session restarts or unhandled errors. For durable queues, use the BC Job Queue or a database-backed table instead.
- **Complex inter-dependent processes** — if step N must inspect the result of step N-1 and branch accordingly, the `ICommand` interface cannot carry that state easily. External orchestration or a state-machine pattern is more appropriate.

______________________________________________________________________

## The Pattern

The pattern is composed of three codeunit types that work together:

### 1. ICommand Interface

Defines the single-method contract that every command must satisfy:

```al
interface ICommand
{
    procedure Execute()
}
```

Every command codeunit declares `implements ICommand` and provides a concrete `Execute` procedure. The caller interacts only with this interface — it never references a concrete command type after pushing.

### 2. Queue Codeunit

Manages the in-memory linked list of commands. Exposes three procedures: `Push`, `Pop`, and `GetSize`.

```al
codeunit 50100 "Queue"
{
    procedure Push(var value: Interface ICommand)
    var
        Entry: Codeunit QueueEntry;
    begin
        Entry.SetValue(value);
        if count = 0 then begin
            first := Entry;
            last := Entry;
        end else begin
            last.SetNextEntry(Entry);
            last := Entry;
        end;
        count += 1;
    end;

    procedure Pop() value: Interface ICommand
    begin
        if count > 0 then begin
            value := first.GetValue();
            first := first.GetNextEntry();
            count -= 1;
        end else
            Error('The Queue is empty!');
    end;

    procedure GetSize(): Integer
    begin
        exit(count);
    end;

    var
        first: Codeunit QueueEntry;
        last: Codeunit QueueEntry;
        count: Integer;
}
```

`Push` appends a new entry to the tail. `Pop` reads from the head and advances the pointer — a classic FIFO structure. `GetSize` lets the caller drain the queue with a `repeat ... until queue.GetSize() = 0` loop.

### 3. QueueEntry Codeunit

Acts as a linked list node. Each entry holds one `ICommand` value and a reference to the next entry in the chain.

```al
codeunit 50102 "QueueEntry"
{
    procedure SetValue(var v: Interface ICommand)
    begin
        value := v;
    end;

    procedure GetValue(): Interface ICommand
    begin
        exit(value);
    end;

    procedure GetNextEntry(): Codeunit QueueEntry
    begin
        exit(NextEntry);
    end;

    procedure SetNextEntry(var Entry: Codeunit QueueEntry)
    begin
        NextEntry := Entry;
    end;

    var
        value: Interface ICommand;
        NextEntry: Codeunit QueueEntry;
}
```

The `Queue` codeunit creates a new `QueueEntry` on each `Push`. The `NextEntry` field chains entries together. On `Pop`, `first` advances to `first.GetNextEntry()` after the value is read.

______________________________________________________________________

## Example

### Command Implementations

**MessageCommander** — displays a message when executed:

```al
codeunit 50103 "MessageCommander" implements ICommand
{
    procedure SetText(value: Text)
    begin
        t := value;
    end;

    procedure Execute()
    begin
        Message(t);
    end;

    var
        t: Text;
}
```

**SalesOrderPostCommander** — posts a single sales order when executed:

```al
codeunit 50104 "SalesOrderPostCommander" implements ICommand
{
    procedure SetSalesOrderNumber(value: Code[20])
    begin
        No := value;
    end;

    procedure Execute()
    begin
        // Post Sales Header identified by No.
    end;

    var
        No: Code[20];
}
```

### Batch Caller

`PatchPostQueue` finds all sales orders to post, adds each as a command, appends a completion message command, then drains the queue in a single loop:

```al
codeunit 50105 PatchPostQueue
{
    procedure PatchPost()
    begin
        FilterSalesOrdersToPost();
        if not SalesOrders.FindSet(false) then
            exit;

        repeat
            AddSalesOrderToQueue(SalesOrders."No.");
        until SalesOrders.Next() = 0;

        AddMessageToQueue('Posting Complete');
        ExecuteQueue();
    end;

    local procedure ExecuteQueue()
    var
        obj: Interface ICommand;
    begin
        while queue.GetSize() > 0 do begin
            obj := queue.Pop();
            obj.Execute();
        end;
    end;

    local procedure AddMessageToQueue(msg: Text)
    var
        t: Codeunit MessageCommander;
        obj: Interface ICommand;
    begin
        t.SetText(msg);
        obj := t;
        queue.Push(obj);
    end;

    local procedure AddSalesOrderToQueue(No: Code[20])
    var
        SaleOrderCommander: Codeunit SalesOrderPostCommander;
        obj: Interface ICommand;
    begin
        SaleOrderCommander.SetSalesOrderNumber(No);
        obj := SaleOrderCommander;
        queue.Push(obj);
    end;

    var
        SalesOrders: Record "Sales Header";
        queue: Codeunit Queue;
}
```

The push helpers (`AddSalesOrderToQueue`, `AddMessageToQueue`) handle command construction and interface assignment. The `ExecuteQueue` procedure is generic — it pops and calls `Execute()` without knowing anything about the concrete types. Adding a new step type (a validation command, an email command) means pushing one more entry; the `ExecuteQueue` loop is unchanged.

______________________________________________________________________

## Benefits

| Benefit                          | Description                                                                                                                |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| **Readable flow**                | The sequence of operations is visible at the push site — the queue reads like an ordered list of intentions                |
| **Decoupling**                   | Caller and command implementations share only the `ICommand` interface; neither knows the other's internals                |
| **Extensibility**                | New command types require only a new codeunit implementing `ICommand`; `Queue` and callers are not modified                |
| **Testability**                  | Each command codeunit is independently testable; stub commands can be pushed to validate queue draining logic in isolation |
| **Separation of error handling** | Each command handles its own error logic; failures do not cascade through conditional nesting                              |

______________________________________________________________________

## Limitations

| Limitation            | Implication                                                                                                          |
| --------------------- | -------------------------------------------------------------------------------------------------------------------- |
| **In-memory only**    | Queue is lost if the BC service session restarts or an unhandled error escapes a command's `Execute` procedure       |
| **No persistence**    | Cannot resume a partially-executed queue after a crash; the caller must rebuild and restart from the beginning       |
| **No result passing** | `ICommand.Execute()` has no return value; commands that produce output must write to a shared record or global state |

For scenarios requiring durability, use the BC Job Queue. For scenarios requiring result propagation between steps, consider a state object passed by reference or a pipeline pattern.

______________________________________________________________________

## Related Articles

- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — interface-based polymorphism in AL: how interfaces and enums work together to dispatch implementations
- `AL_PATTERN_GENERIC_METHOD.md` — related pattern: single-method codeunit with integration event hooks and an IsHandled override mechanism
- `AL_PATTERN_TEMPLATE_METHOD.md` — related pattern: skeleton algorithm delegating variable steps to an interface implementation
- `AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md` — codeunit execution context, transaction boundaries, and COMMIT behavior relevant to batch posting commands
