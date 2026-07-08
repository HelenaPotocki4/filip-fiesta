# C# Async/Await Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, async, await, Task, ValueTask, CancellationToken, ConfigureAwait, IAsyncEnumerable, async streams
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

`async`/`await`, `Task`/`ValueTask`, `CancellationToken`, `ConfigureAwait`, async streams, and common pitfalls. Covers the TAP (Task-based Asynchronous Pattern) for .NET.

______________________________________________________________________

## async/await Fundamentals

The `async` modifier transforms a method into a state machine. `await` suspends execution without blocking the thread, resuming when the awaited operation completes.

```csharp
// I/O-bound: use async/await directly, no Task.Run
public async Task<string> DownloadAsync(string url)
{
    string html = await httpClient.GetStringAsync(url);
    return html;
}

// CPU-bound: wrap in Task.Run to offload to thread pool
public async Task<int> ComputeAsync(int input)
{
    int result = await Task.Run(() => ExpensiveComputation(input));
    return result;
}

// Async Main (C# 7.1+)
static async Task Main(string[] args)
{
    string data = await DownloadAsync("https://example.com");
    Console.WriteLine(data);
}
```

**Sequential vs concurrent:**

```csharp
// Sequential — each task waits before the next starts
var a = await GetAAsync();
var b = await GetBAsync();

// Concurrent — both started before either is awaited
var taskA = GetAAsync();
var taskB = GetBAsync();
var a = await taskA;
var b = await taskB;
```

______________________________________________________________________

## Task and Task\<T>

```csharp
// Task.Run — schedule CPU work on thread pool
Task taskA = Task.Run(() => Console.WriteLine("Running"));

// Task<T> — typed result
Task<double> compute = Task.Run(() => Math.Sqrt(2.0));
double result = await compute; // 1.4142...

// Already-completed tasks (no allocation for common cases)
Task done = Task.CompletedTask;
Task<int> answer = Task.FromResult(42);

// Start, then await (concurrent pattern)
Task<User>[] tasks = userIds.Select(id => GetUserAsync(id)).ToArray();
User[] users = await Task.WhenAll(tasks);
```

______________________________________________________________________

## ValueTask and ValueTask\<T>

`ValueTask` is a struct — avoids heap allocation when the operation completes synchronously (common case: cache hits, already-available data).

```csharp
public ValueTask<int> GetCountAsync()
{
    // Synchronous fast path — zero allocation
    if (_cache.TryGetValue("count", out int cached))
        return new ValueTask<int>(cached);

    // Falls back to async
    return new ValueTask<int>(FetchCountFromDbAsync());
}
```

**Critical restriction — await a ValueTask only once:**

```csharp
// WRONG — undefined behavior
ValueTask<int> vt = GetCountAsync();
int a = await vt;
int b = await vt; // broken

// CORRECT — convert to Task if multiple awaits needed
Task<int> task = GetCountAsync().AsTask();
int a = await task;
int b = await task; // safe
```

Use `Task` by default. Use `ValueTask` only for high-throughput hot paths where the sync-completion allocation is measurable.

______________________________________________________________________

## Task.WhenAll — Await Multiple Tasks

```csharp
// Wait for all, get all results
Task<string>[] tasks = urls.Select(url => DownloadAsync(url)).ToArray();
string[] results = await Task.WhenAll(tasks);

// Exception handling — await rethrows only first exception
// Check task.Exception.InnerExceptions to inspect all
try
{
    await Task.WhenAll(tasks);
}
catch
{
    var errors = tasks
        .Where(t => t.IsFaulted)
        .Select(t => t.Exception!.InnerException)
        .ToList();
}
```

Use `ToArray()` with `WhenAll` (fixed size — process all at once).

______________________________________________________________________

## Task.WhenAny — Process as They Complete

```csharp
var remaining = urls.Select(url => DownloadAsync(url)).ToList();
while (remaining.Count > 0)
{
    Task<string> finished = await Task.WhenAny(remaining);
    remaining.Remove(finished);
    string content = await finished; // re-await to propagate exceptions
    Process(content);
}
```

Use `ToList()` with `WhenAny` (need `Remove()`).

______________________________________________________________________

## CancellationToken

Cooperative cancellation model: `CancellationTokenSource` issues the signal; `CancellationToken` is passed to listeners.

```csharp
using var cts = new CancellationTokenSource();
CancellationToken token = cts.Token;

// Pass token to async operations
await DoWorkAsync(token);

// Cancel after timeout
using var timeoutCts = new CancellationTokenSource(TimeSpan.FromSeconds(5));

// Cancel on demand
cts.Cancel();
```

**Inside the async method:**

```csharp
async Task DoWorkAsync(CancellationToken token)
{
    for (int i = 0; i < 100; i++)
    {
        token.ThrowIfCancellationRequested(); // throws OperationCanceledException
        await Task.Delay(100, token);         // pass token to awaitables too
    }
}
```

**Linking multiple tokens:**

```csharp
using var linked = CancellationTokenSource.CreateLinkedTokenSource(
    internalToken, externalToken);
await DoWorkAsync(linked.Token);
```

Tokens cannot be reused — once cancelled, `IsCancellationRequested` stays `true`.

______________________________________________________________________

## ConfigureAwait

`ConfigureAwait(false)` tells the awaiter not to resume on the original `SynchronizationContext`.

```csharp
// Library code — use ConfigureAwait(false) throughout
public async Task<string> ReadFileAsync(string path)
{
    using var reader = new StreamReader(path);
    return await reader.ReadToEndAsync().ConfigureAwait(false);
}

// UI/app code — DO NOT use ConfigureAwait(false) when you access UI after await
private async void OnButtonClick(object sender, EventArgs e)
{
    string data = await FetchDataAsync(); // context captured
    myLabel.Text = data;                  // runs on UI thread
}
```

**Deadlock scenario** — `.Result` on the UI thread blocks while the continuation waits for the UI thread:

```csharp
// DEADLOCK in WinForms/WPF:
string result = GetStringAsync().Result; // blocks UI thread — deadlock

// Fix: ConfigureAwait(false) in GetStringAsync so it doesn't need UI thread
// Or: propagate async all the way up with await
```

**Rule**: Library code always uses `ConfigureAwait(false)`. Application/UI code omits it when accessing UI after `await`.

______________________________________________________________________

## Common Pitfalls

### async void — fire-and-forget (exceptions uncatchable)

```csharp
// BAD — exceptions cannot be caught by caller; hard to test
public async void LoadAsync() { await Task.Delay(1000); throw new Exception(); }

// GOOD — return Task so exceptions are observable
public async Task LoadAsync() { await Task.Delay(1000); }

// OK only for event handlers
private async void OnClick(object s, EventArgs e)
{
    try { await LoadAsync(); }
    catch (Exception ex) { ShowError(ex); }
}
```

### .Result / .Wait() — deadlock risk

```csharp
// Avoid in sync contexts
string result = GetStringAsync().Result;    // may deadlock

// If you must block: GetAwaiter().GetResult() rethrows without AggregateException
string result = GetStringAsync().GetAwaiter().GetResult();

// Best: propagate async all the way up
string result = await GetStringAsync();
```

### Not awaiting a task

```csharp
// BAD — CS4014 warning; exceptions swallowed
DoWorkAsync();

// GOOD
await DoWorkAsync();
```

### LINQ + async — materialize first

```csharp
// CAUTION — WhenAll does enumerate the IEnumerable, but without materializing first
// you cannot inspect individual task results or exceptions after the fact
var results = await Task.WhenAll(userIds.Select(id => GetUserAsync(id)));

// PREFERRED — ToArray() makes intent explicit and lets you inspect tasks individually
var tasks = userIds.Select(id => GetUserAsync(id)).ToArray();
var results = await Task.WhenAll(tasks);
// tasks[i].Exception is accessible if WhenAll faults
```

______________________________________________________________________

## IAsyncEnumerable\<T> and await foreach (C# 8+)

```csharp
// Producer — returns elements as they become available
private static async IAsyncEnumerable<int> GetNumbersAsync(
    [EnumeratorCancellation] CancellationToken ct = default)
{
    for (int i = 0; i < 10; i++)
    {
        await Task.Delay(100, ct); // simulate I/O per element
        yield return i;
    }
}

// Consumer
await foreach (int n in GetNumbersAsync().WithCancellation(cts.Token))
    Console.WriteLine(n);

// With ConfigureAwait
await foreach (int n in GetNumbersAsync().ConfigureAwait(false))
    Console.WriteLine(n);
```

Requires .NET Core 3.0 / .NET Standard 2.1.

______________________________________________________________________

## Exception Handling in Async Code

```csharp
// try/catch works naturally with await
try
{
    string result = await GetDataAsync();
}
catch (HttpRequestException ex)
{
    Console.WriteLine($"HTTP error: {ex.Message}");
}

// await unwraps AggregateException — you catch the original exception type
// .Result and .Wait() wrap it in AggregateException — avoid them

// Argument validation: throw synchronously before first await
public Task<string> GetAsync(string url)
{
    if (url == null) throw new ArgumentNullException(nameof(url)); // immediate, not deferred
    return GetCoreAsync(url);
}
```

______________________________________________________________________

## Key Rules

| Rule                    | Detail                                                                        |
| ----------------------- | ----------------------------------------------------------------------------- |
| I/O-bound               | `async`/`await` directly — no `Task.Run`                                      |
| CPU-bound               | Wrap in `Task.Run` to offload to thread pool                                  |
| `ValueTask` await once  | Never await the same `ValueTask` twice; use `.AsTask()` if needed             |
| `ConfigureAwait(false)` | Library code always; UI code never (when post-await code accesses UI)         |
| `async void` scope      | Event handlers only — exceptions cannot be caught externally                  |
| `.Result`/`.Wait()`     | Avoid in sync contexts — use `GetAwaiter().GetResult()` if forced to block    |
| Validate before await   | Throw `ArgumentException` before the first `await` for synchronous validation |
| `WhenAll` + LINQ        | Always `.ToArray()` first — prevents deferred enumeration starting tasks late |
