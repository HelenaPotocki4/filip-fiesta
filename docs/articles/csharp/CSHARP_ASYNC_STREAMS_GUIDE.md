# C# Async Streams Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, IAsyncEnumerable, await foreach, async streams, IAsyncEnumerator, IAsyncDisposable, EnumeratorCancellation, WithCancellation, yield return
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Async streams (`IAsyncEnumerable<T>`) combine the lazy pull-based model of iterators with full `async`/`await` support. Each call to `MoveNextAsync()` is awaitable, which means the producer can perform real I/O — a database query, an HTTP read, a message-queue receive — between each yielded item without blocking a thread. Introduced in **C# 8 / .NET Core 3.0**.

**When to reach for async streams:**

- Database cursors — stream rows without loading the full result set into memory
- HTTP streaming responses — process chunks as they arrive
- Message queues — consume messages one at a time with back-pressure
- Large file processing — read lines/records lazily
- Any sequence where each item requires an async operation

**When to prefer `Task<IEnumerable<T>>`:** when the entire collection is available after a single async call (e.g., a JSON array endpoint) and buffering all items is fine. Async streams shine when items arrive over time or must be processed one at a time.

______________________________________________________________________

## IAsyncEnumerable\<T> — The Core Interface

`IAsyncEnumerable<T>` mirrors `IEnumerable<T>` but with async counterparts at each step:

| Synchronous             | Async (C# 8+)                                   |
| ----------------------- | ----------------------------------------------- |
| `IEnumerable<T>`        | `IAsyncEnumerable<T>`                           |
| `IEnumerator<T>`        | `IAsyncEnumerator<T>`                           |
| `MoveNext()` → `bool`   | `MoveNextAsync()` → `ValueTask<bool>`           |
| `Current`               | `Current`                                       |
| `IDisposable.Dispose()` | `IAsyncDisposable.DisposeAsync()` → `ValueTask` |

The compiler-generated expansion of `await foreach` calls these members directly:

```csharp
// await foreach (var item in source) { ... }
// expands to:

IAsyncEnumerator<T> enumerator = source.GetAsyncEnumerator(cancellationToken);
try
{
    while (await enumerator.MoveNextAsync())
    {
        T item = enumerator.Current;
        // ... loop body ...
    }
}
finally
{
    await enumerator.DisposeAsync();
}
```

The `try/finally` guarantees `DisposeAsync()` is called even when the consumer breaks early or throws, mirroring how synchronous `foreach` calls `Dispose()`.

______________________________________________________________________

## Producing Async Streams

An `async IAsyncEnumerable<T>` method uses `yield return` inside an `async` method body. The compiler generates a state machine that implements `IAsyncEnumerator<T>` — similar to synchronous iterators but with `MoveNextAsync` returning a `ValueTask<bool>`.

```csharp
// C# 8+ — basic async iterator
public async IAsyncEnumerable<int> CountAsync(int from, int to)
{
    for (int i = from; i <= to; i++)
    {
        await Task.Delay(100); // simulate async work between items
        yield return i;
    }
}
```

A more realistic example — streaming rows from a database reader:

```csharp
public async IAsyncEnumerable<OrderSummary> GetOrdersAsync(int customerId)
{
    await using var connection = new SqlConnection(_connectionString);
    await connection.OpenAsync();

    await using var command = connection.CreateCommand();
    command.CommandText = "SELECT Id, Total, Date FROM Orders WHERE CustomerId = @id";
    command.Parameters.AddWithValue("@id", customerId);

    await using var reader = await command.ExecuteReaderAsync();

    while (await reader.ReadAsync())
    {
        yield return new OrderSummary(
            Id:    reader.GetInt32(0),
            Total: reader.GetDecimal(1),
            Date:  reader.GetDateTime(2)
        );
    }
}
```

**Important constraints on async iterator methods:**

- The return type must be `IAsyncEnumerable<T>` or `IAsyncEnumerator<T>`
- You cannot use `return value;` — only `yield return value;` and `yield break;`
- You cannot mix `yield return` with a regular `return` statement
- `async void` iterators are not allowed

______________________________________________________________________

## Consuming with `await foreach`

```csharp
await foreach (var order in GetOrdersAsync(customerId: 42))
{
    Console.WriteLine($"Order {order.Id}: {order.Total:C}");
}
```

Early exit works exactly as with synchronous `foreach`. The enumerator's `DisposeAsync()` runs in the `finally` block whether you reach the end naturally, `break`, or throw:

```csharp
await foreach (var order in GetOrdersAsync(customerId: 42))
{
    if (order.Total > 10_000m)
        break; // DisposeAsync() still runs — connections, readers are cleaned up
}
```

______________________________________________________________________

## Cancellation — `[EnumeratorCancellation]` and `WithCancellation`

Cancellation in async streams requires coordination between the producer and the consumer. The `[EnumeratorCancellation]` attribute (C# 8+) is the idiomatic bridge.

### Producer: declare the parameter with `[EnumeratorCancellation]`

```csharp
using System.Runtime.CompilerServices;

public async IAsyncEnumerable<Product> GetProductsAsync(
    [EnumeratorCancellation] CancellationToken cancellationToken = default)
{
    await using var connection = new SqlConnection(_connectionString);
    await connection.OpenAsync(cancellationToken);

    // pass cancellationToken to every async call inside the iterator
    await using var reader = await command.ExecuteReaderAsync(cancellationToken);

    while (await reader.ReadAsync(cancellationToken))
    {
        yield return MapProduct(reader);
    }
}
```

### Consumer: pass the token via `WithCancellation`

```csharp
using var cts = new CancellationTokenSource(TimeSpan.FromSeconds(30));

await foreach (var product in GetProductsAsync().WithCancellation(cts.Token))
{
    Process(product);
}
```

**What `[EnumeratorCancellation]` does at compile time:** the compiler rewrites the generated `GetAsyncEnumerator(CancellationToken)` implementation so that when the caller supplies a token through `WithCancellation`, that token is automatically forwarded to the parameter marked with the attribute. Without the attribute, you must pass the token as a normal argument when invoking the method; `WithCancellation` has no effect on it.

**Two valid calling patterns — both work:**

```csharp
// Pattern A: pass token directly as argument (no attribute required)
await foreach (var item in GetProductsAsync(cancellationToken: cts.Token))
{ ... }

// Pattern B: use WithCancellation (requires [EnumeratorCancellation] on producer)
await foreach (var item in GetProductsAsync().WithCancellation(cts.Token))
{ ... }

// Pattern C: both — token is merged; WithCancellation wins if both are non-default
await foreach (var item in GetProductsAsync(cts.Token).WithCancellation(linkedToken))
{ ... }
```

______________________________________________________________________

## `ConfigureAwait` for Async Streams

Library code should avoid capturing the synchronization context. Use `ConfigureAwait(false)` on the async stream itself — it returns a `ConfiguredCancelableAsyncEnumerable<T>`:

```csharp
// Library code — suppress context capture
await foreach (var item in source.ConfigureAwait(false))
{
    Process(item);
}
```

Chain with `WithCancellation` when you need both:

```csharp
await foreach (var item in source
    .WithCancellation(cts.Token)
    .ConfigureAwait(false))
{
    Process(item);
}
```

`ConfigureAwait(false)` here applies to each `MoveNextAsync()` and `DisposeAsync()` call the compiler generates — it is not just a hint on a single `await`. Order does not matter: `.ConfigureAwait(false).WithCancellation(token)` and `.WithCancellation(token).ConfigureAwait(false)` produce the same result.

______________________________________________________________________

## `IAsyncDisposable` and `await using`

Any type that holds resources that must be released asynchronously should implement `IAsyncDisposable`:

```csharp
public interface IAsyncDisposable
{
    ValueTask DisposeAsync();
}
```

The `await using` statement is the async analogue of `using`:

```csharp
// Synchronous
using var reader = new StreamReader(path);

// Async
await using var reader = new StreamReader(path); // StreamReader implements IAsyncDisposable in .NET 5+
```

**Database cursor pattern — full example:**

```csharp
public async IAsyncEnumerable<ReportRow> StreamReportAsync(
    DateOnly from,
    DateOnly to,
    [EnumeratorCancellation] CancellationToken cancellationToken = default)
{
    await using var connection = new SqlConnection(_connectionString);
    await connection.OpenAsync(cancellationToken);

    await using var command = new SqlCommand(ReportSql, connection);
    command.Parameters.AddWithValue("@from", from.ToDateTime(TimeOnly.MinValue));
    command.Parameters.AddWithValue("@to",   to.ToDateTime(TimeOnly.MaxValue));

    // CommandBehavior.SequentialAccess — avoids buffering entire rows
    await using var reader = await command.ExecuteReaderAsync(
        CommandBehavior.SequentialAccess, cancellationToken);

    while (await reader.ReadAsync(cancellationToken))
    {
        yield return new ReportRow(
            reader.GetString(0),
            reader.GetDecimal(1),
            reader.GetDateTime(2)
        );
    }
    // connection, command, reader all disposed via await using — no explicit try/finally needed
}
```

**Custom `IAsyncDisposable` on an enumerator:**

```csharp
public class MessageQueueEnumerator : IAsyncEnumerator<Message>
{
    private readonly QueueClient _client;

    public Message Current { get; private set; } = null!;

    public async ValueTask<bool> MoveNextAsync()
    {
        Message? msg = await _client.ReceiveAsync();
        if (msg is null) return false;
        Current = msg;
        return true;
    }

    public async ValueTask DisposeAsync()
    {
        await _client.CloseAsync();
    }
}
```

______________________________________________________________________

## Synchronous vs Async Iterators — Comparison

|                   | Synchronous Iterator                | Async Iterator (C# 8+)                             |
| ----------------- | ----------------------------------- | -------------------------------------------------- |
| Return type       | `IEnumerable<T>` / `IEnumerator<T>` | `IAsyncEnumerable<T>` / `IAsyncEnumerator<T>`      |
| Method modifier   | none                                | `async`                                            |
| Yield keyword     | `yield return`                      | `yield return`                                     |
| Consumer syntax   | `foreach (var x in src)`            | `await foreach (var x in src)`                     |
| Suspension        | no — blocking                       | yes — awaitable                                    |
| Cancellation      | passed as parameter                 | `[EnumeratorCancellation]` + `.WithCancellation()` |
| Disposal          | `IDisposable.Dispose()`             | `IAsyncDisposable.DisposeAsync()`                  |
| `using` statement | `using`                             | `await using`                                      |
| Thread blocking   | yes (if any blocking I/O)           | no                                                 |
| Minimum C# / .NET | C# 2 / .NET 2.0                     | C# 8 / .NET Core 3.0                               |

______________________________________________________________________

## Using `IAsyncEnumerator<T>` Directly

`await foreach` is almost always the right choice. Manual enumerator control is needed when:

- You must interleave two streams without merging them
- You need to peek at an item before deciding whether to consume it
- You are implementing a combinator that operates on the raw enumerator

```csharp
IAsyncEnumerator<Order> enumerator = GetOrdersAsync().GetAsyncEnumerator();
try
{
    // Advance once to check whether the stream is empty
    if (!await enumerator.MoveNextAsync())
    {
        Console.WriteLine("No orders.");
        return;
    }

    Order first = enumerator.Current;
    Console.WriteLine($"First order: {first.Id}");

    // Continue consuming the rest
    while (await enumerator.MoveNextAsync())
    {
        Process(enumerator.Current);
    }
}
finally
{
    await enumerator.DisposeAsync(); // MUST be in finally — DisposeAsync does not run automatically
}
```

______________________________________________________________________

## C# 13: `ref` Locals in Async and Iterator Methods

Prior to C# 13, you could not declare `ref` local variables inside iterator methods (`yield return`) or `async` methods. The restriction existed because the compiler-generated state machines store locals in heap-allocated fields, and `ref` variables cannot be stored on the heap.

**C# 13 relaxed this restriction** by allowing `ref` locals that do not cross a `yield` or `await` boundary — they are scoped entirely within a single "segment" of the state machine.

```csharp
// C# 13+ — ref local allowed in iterator, does not cross yield boundary
public async IAsyncEnumerable<int> ProcessBufferAsync(Memory<int> buffer)
{
    for (int i = 0; i < buffer.Length; i += 16)
    {
        Span<int> chunk = buffer.Span.Slice(i, Math.Min(16, buffer.Length - i));

        // ref local — fine in C# 13 as long as it doesn't span across an await/yield
        ref int first = ref chunk[0];
        first *= 2; // mutate in-place

        await Task.Yield(); // chunk and first are NOT in scope across this await
        yield return chunk[0];
    }
}
```

**Rule:** a `ref` local must not be live (in scope) across an `await` or `yield return`. The compiler enforces this and emits an error if you violate it. This is the same restriction that applies to `Span<T>` in async methods.

______________________________________________________________________

## Practical Patterns

### Database Query Streaming

Stream large result sets without buffering all rows in memory. Pair with EF Core's `AsAsyncEnumerable()`:

```csharp
// EF Core — AsAsyncEnumerable() returns IAsyncEnumerable<T>
IAsyncEnumerable<Customer> customers = _context.Customers
    .Where(c => c.IsActive)
    .OrderBy(c => c.Name)
    .AsAsyncEnumerable();

await foreach (var customer in customers.WithCancellation(ct))
{
    await SendWelcomeEmailAsync(customer, ct);
}
```

### HTTP Streaming with `HttpClient`

```csharp
public async IAsyncEnumerable<string> ReadLinesAsync(
    string url,
    [EnumeratorCancellation] CancellationToken cancellationToken = default)
{
    using HttpResponseMessage response = await _httpClient.GetAsync(
        url,
        HttpCompletionOption.ResponseHeadersRead, // don't buffer the body
        cancellationToken);

    response.EnsureSuccessStatusCode();

    await using Stream stream = await response.Content.ReadAsStreamAsync(cancellationToken);
    using var reader = new StreamReader(stream);

    while (!reader.EndOfStream)
    {
        string? line = await reader.ReadLineAsync(cancellationToken);
        if (line is not null)
            yield return line;
    }
}

// Caller
await foreach (var line in ReadLinesAsync("https://api.example.com/events").WithCancellation(ct))
{
    var ev = JsonSerializer.Deserialize<ServerSentEvent>(line);
    HandleEvent(ev);
}
```

### Batching / Chunking an Async Stream

Group items into fixed-size batches for bulk processing (e.g., bulk database inserts):

```csharp
public static async IAsyncEnumerable<T[]> BatchAsync<T>(
    this IAsyncEnumerable<T> source,
    int batchSize,
    [EnumeratorCancellation] CancellationToken cancellationToken = default)
{
    var batch = new List<T>(batchSize);

    await foreach (var item in source.WithCancellation(cancellationToken))
    {
        batch.Add(item);
        if (batch.Count == batchSize)
        {
            yield return batch.ToArray();
            batch.Clear();
        }
    }

    if (batch.Count > 0)
        yield return batch.ToArray(); // flush the final partial batch
}

// Usage
await foreach (var batch in GetOrdersAsync().BatchAsync(batchSize: 100, ct))
{
    await _repository.BulkInsertAsync(batch, ct);
}
```

### Converting `IAsyncEnumerable<T>` to a List

Use `ToListAsync()` from `System.Linq.Async` (NuGet: `System.Linq.Async`) or EF Core's `Microsoft.EntityFrameworkCore`:

```csharp
// System.Linq.Async
using System.Linq;

List<Order> orders = await GetOrdersAsync().ToListAsync(cancellationToken);

// EF Core — same extension, different namespace
List<Customer> customers = await _context.Customers.AsAsyncEnumerable().ToListAsync(ct);

// Manual — if you don't want a dependency
public static async Task<List<T>> ToListAsync<T>(
    this IAsyncEnumerable<T> source,
    CancellationToken cancellationToken = default)
{
    var list = new List<T>();
    await foreach (var item in source.WithCancellation(cancellationToken))
        list.Add(item);
    return list;
}
```

### Merging Multiple Async Streams

Merge concurrent streams with `System.Linq.Async`'s `Merge` or a channel-based approach:

```csharp
using System.Threading.Channels;

// Channel-based merge — items from all sources interleaved as they arrive
public static async IAsyncEnumerable<T> MergeAsync<T>(
    IEnumerable<IAsyncEnumerable<T>> sources,
    [EnumeratorCancellation] CancellationToken cancellationToken = default)
{
    var channel = Channel.CreateUnbounded<T>();

    // Fan-in: start one reader task per source
    var tasks = sources.Select(async source =>
    {
        await foreach (var item in source.WithCancellation(cancellationToken))
            await channel.Writer.WriteAsync(item, cancellationToken);
    }).ToArray();

    // Complete the channel when all readers finish (or one faults)
    _ = Task.WhenAll(tasks).ContinueWith(
        t => channel.Writer.Complete(t.Exception),
        TaskScheduler.Default);

    await foreach (var item in channel.Reader.ReadAllAsync(cancellationToken))
        yield return item;
}

// Usage — merge two event streams
IAsyncEnumerable<Event> merged = MergeAsync(new[]
{
    GetHighPriorityEventsAsync(ct),
    GetNormalEventsAsync(ct),
}, ct);

await foreach (var ev in merged)
    await HandleAsync(ev);
```

______________________________________________________________________

## Common Pitfalls

**Forgetting `[EnumeratorCancellation]`:** if the attribute is missing, `.WithCancellation()` silently has no effect. Always add it; the compiler emits a warning (CS8424) if you use `WithCancellation` and the parameter lacks the attribute.

**Not passing the token inside the iterator:** declaring the parameter is not enough — you must thread the token through every `await` call inside the method body.

**Blocking on async streams:** never call `.GetAwaiter().GetResult()` or `.Result` on `MoveNextAsync()` — this causes the same deadlocks as blocking on any other `ValueTask<bool>`.

**Yielding inside a `lock`:** `yield return` inside a `lock` block is a compile error for synchronous iterators and an error for async ones too. Use `SemaphoreSlim` for async mutual exclusion.

**Large state machine allocations:** each `await foreach` loop allocates an enumerator object on the heap (unlike `ValueTask` which can avoid allocation in the common case). For extremely hot paths, consider pooling or returning an `IAsyncEnumerator<T>` directly.

______________________________________________________________________

## See Also

- `CSHARP_ASYNC_AWAIT_GUIDE.md` — `Task`, `ValueTask`, `ConfigureAwait`, cancellation fundamentals
- `CSHARP_LINQ_GUIDE.md` — LINQ operators; `System.Linq.Async` adds async LINQ over `IAsyncEnumerable<T>`
- `CSHARP_IO_SERIALIZATION_GUIDE.md` — streaming I/O with `Stream`, `StreamReader`, `Pipe`
- `CSHARP_SPAN_MEMORY_GUIDE.md` — `Memory<T>` for crossing `await` boundaries without allocation
