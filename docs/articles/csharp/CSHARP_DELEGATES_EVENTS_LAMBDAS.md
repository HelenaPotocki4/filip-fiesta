# C# Delegates, Events & Lambda Expressions

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Delegates, Events, Lambda, Action, Func, Predicate, EventHandler, Closures, Multicast
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Delegates as first-class function references, multicast delegates, the `Action`/`Func`/`Predicate` built-in types, lambda expressions, events, and memory-leak prevention via unsubscription.

______________________________________________________________________

## Delegates

A delegate is a type-safe reference to a method. The compiler generates a class derived from `System.MulticastDelegate` for each `delegate` declaration.

```csharp
// Declare a delegate type
public delegate int Calculator(int x, int y);

// Assign a method (method group syntax)
Calculator add = (x, y) => x + y;
Calculator mul = Multiply;              // method group — no parentheses

static int Multiply(int x, int y) => x * y;

// Invoke
int result = add(3, 4);                 // 7
int result2 = add.Invoke(3, 4);         // equivalent

// Null-safe invocation
Calculator? maybeNull = null;
maybeNull?.Invoke(1, 2);                // no-op if null; evaluates once (thread-safe)
```

______________________________________________________________________

## Multicast Delegates

Every delegate is a multicast delegate — one variable can hold an invocation list of multiple methods.

```csharp
public static Action<string>? WriteMessage;

// Subscribe
WriteMessage += LogToConsole;
WriteMessage += fileLogger.LogMessage;

// Unsubscribe
WriteMessage -= LogToConsole;

// Invoke all subscribers
WriteMessage?.Invoke("Hello");

static void LogToConsole(string msg) => Console.WriteLine(msg);
```

**Invocation order:** Methods are called in the order they were added.

**On exception:** If one handler throws, subsequent handlers in the invocation list are NOT called. Keep individual handlers resilient — catch their own exceptions.

**Return values:** Only the last method's return value is received by the caller. Intermediate values are discarded. This is why events use `void` return types.

______________________________________________________________________

## Action\<T>, Func\<T, TResult>, Predicate\<T>

Built-in generic delegates eliminate the need to declare custom types in most cases.

### Action — void return

```csharp
Action doNothing = () => { };
Action<string> print = s => Console.WriteLine(s);
Action<int, int> printSum = (a, b) => Console.WriteLine(a + b);
// Action<T1...T16> supports up to 16 input parameters
```

### Func — returns a value (last type parameter is the return type)

```csharp
Func<int, bool> isEven = n => n % 2 == 0;
Func<int, int, int> add = (a, b) => a + b;
Func<string, int> len = s => s.Length;
// Func<T1...T16, TResult>
```

### Predicate\<T> — boolean test on a single value

```csharp
Predicate<string> isLong = s => s.Length > 10;
var longWords = words.FindAll(isLong); // List<T>.FindAll uses Predicate<T>
```

`Predicate<T>` is structurally equivalent to `Func<T, bool>` but is **not interchangeable** — C# uses nominal typing. Prefer `Func<T, bool>` in new code; it integrates with LINQ and is more widely compatible. Use `Predicate<T>` only when required by older BCL APIs (`List<T>.Find`, `List<T>.FindAll`, `Array.Find`).

______________________________________________________________________

## Lambda Expressions

### Expression lambdas

```csharp
Func<double, double> square = x => x * x;
Func<int, int, bool> equal = (x, y) => x == y;
Action greet = () => Console.WriteLine("Hello");

// Explicit types when inference needs help
Func<int, string, bool> tooLong = (int x, string s) => s.Length > x;
```

### Statement lambdas

```csharp
Action<string> greet = name =>
{
    string msg = $"Hello, {name}!";
    Console.WriteLine(msg);
};
```

Statement lambdas cannot be converted to expression trees (`Expression<TDelegate>`).

### Closures — captured variables

```csharp
public void Run(int input)
{
    int counter = 0;
    Action<int> increment = x =>
    {
        counter += x;                  // captures counter AND input
        Console.WriteLine($"{counter} > {input}: {counter > input}");
    };
    increment(5);  // counter = 5
    increment(7);  // counter = 12
}
```

Captured variables live as long as the delegate is alive. Beware of memory leaks: a delegate holding a closure to a large object graph prevents GC.

### Static lambdas (C# 9+)

```csharp
Func<double, double> square = static x => x * x; // compiler error if captures anything
```

Prevents accidental captures in performance-sensitive paths.

### Default parameters (C# 12+)

```csharp
var IncrementBy = (int source, int increment = 1) => source + increment;
IncrementBy(5);     // 6
IncrementBy(5, 2);  // 7
```

### Async lambdas

```csharp
button.Click += async (sender, e) =>
{
    await ProcessAsync();
    label.Text = "Done";
};
```

______________________________________________________________________

## Method Groups

A method name without parentheses is a *method group*. The compiler creates a delegate implicitly when the target type is known.

```csharp
Comparison<string> comparer = CompareLength;   // method group
phrases.Sort(CompareLength);                   // passed directly

// Instance method — captures both method reference and instance
var logger = new FileLogger("app.log");
WriteMessage += logger.LogMessage;

// Natural type inference (single overload only)
var read = Console.Read;    // Func<int> inferred
```

______________________________________________________________________

## Events

Events are delegate fields with access restrictions: outside the declaring class, only `+=` and `-=` are permitted. External code cannot invoke, read, or reassign the event.

```csharp
public class FileSearcher
{
    // Event declaration
    public event EventHandler<FileFoundArgs>? FileFound;

    // Raise (inside class only)
    private void OnFileFound(string file)
    {
        FileFound?.Invoke(this, new FileFoundArgs(file));
    }
}

// Subscribe
var searcher = new FileSearcher();

EventHandler<FileFoundArgs> handler = (sender, args) =>
{
    Console.WriteLine(args.FoundFile);
};
searcher.FileFound += handler;

// Unsubscribe
searcher.FileFound -= handler;
```

**Store the handler in a variable** before subscribing. Inline lambda `+=` and then `+=` with the same body creates a different delegate instance — the `-=` would silently do nothing.

______________________________________________________________________

## EventHandler and EventHandler\<TEventArgs>

The standard .NET event pattern:

```csharp
// Non-generic — uses EventArgs directly
public event EventHandler? Completed;
Completed?.Invoke(this, EventArgs.Empty);

// Generic — custom EventArgs subclass
public event EventHandler<FileFoundArgs>? FileFound;
FileFound?.Invoke(this, new FileFoundArgs(filePath));
```

Convention:

- `sender` is typed as `object`
- Return type is `void` — multiple subscribers make a meaningful return value impractical
- Event names: past tense for completed actions (`FileFound`, `Completed`), present tense for cancellable pre-actions (`Closing`, `Loading`)

______________________________________________________________________

## Custom EventArgs

```csharp
// Immutable — preferred (prevents one subscriber from corrupting data for others)
public class FileFoundArgs : EventArgs
{
    public string FoundFile { get; }
    public FileFoundArgs(string fileName) => FoundFile = fileName;
}

// Mutable — when subscribers need to communicate back (cancellation pattern)
public class FileFoundArgs : EventArgs
{
    public string FoundFile { get; }
    public bool CancelRequested { get; set; }  // subscriber sets this
    public FileFoundArgs(string fileName) => FoundFile = fileName;
}

// Source checks after raising
FileFound?.Invoke(this, args);
if (args.CancelRequested) return;
```

______________________________________________________________________

## Event Memory Leaks

**The problem:** Subscribing creates a strong reference from source to subscriber. If the source outlives the subscriber, the subscriber is kept alive indefinitely.

**Primary fix — explicit unsubscription:**

```csharp
public class Subscriber : IDisposable
{
    public Subscriber(EventSource source)
    {
        source.SomeEvent += OnSomeEvent;
        _source = source;
    }

    private void OnSomeEvent(object? s, EventArgs e) { /* ... */ }

    public void Dispose() => _source.SomeEvent -= OnSomeEvent;
    private readonly EventSource _source;
}
```

Always unsubscribe in `Dispose()` or when the subscriber is no longer needed.

**Weak Event Pattern (WPF only):**

```csharp
WeakEventManager<EventSource, EventArgs>.AddHandler(
    source, nameof(source.SomeEvent), handler);
WeakEventManager<EventSource, EventArgs>.RemoveHandler(
    source, nameof(source.SomeEvent), handler);
```

For non-WPF, implement custom `WeakReference<T>`-based handling or use an event aggregator pattern.

______________________________________________________________________

## Func/Action in Higher-Order Functions

```csharp
// LINQ is entirely built on Func delegates
var evens = numbers.Where(n => n % 2 == 0);      // Func<int, bool>
var squared = numbers.Select(x => x * x);         // Func<int, int>
var sorted = names.OrderBy(s => s.Length);         // Func<string, int>

// Custom higher-order function
public static IEnumerable<T> Filter<T>(IEnumerable<T> source, Func<T, bool> predicate)
{
    foreach (var item in source)
        if (predicate(item))
            yield return item;
}

var longWords = Filter(words, w => w.Length > 5);
var longWords2 = Filter(words, IsLong);            // method group also works
```

______________________________________________________________________

## Optional Lambda Parameters (C# 12.0 / .NET 8)

Lambda parameters can now have default values — same syntax as method parameters:

```csharp
var greet = (string name, string greeting = "Hello") => $"{greeting}, {name}!";
Console.WriteLine(greet("Alice"));           // "Hello, Alice!"
Console.WriteLine(greet("Bob", "Hi"));       // "Hi, Bob!"

// Func<> type must include all parameters even when defaults exist
Func<string, string, string> f = greet;
```

Default values apply at the lambda level — the corresponding `Func<>` / `Action<>` delegate still has the full signature. Useful for callbacks where callers often pass the same default.

______________________________________________________________________

## Method Group Natural Type (C# 10 / improved in C# 13)

**Method group natural type** — allowing `var fn = MethodName` to infer the delegate type — was introduced in **C# 10** / .NET 6. C# 13 improved overload resolution for method groups when multiple overloads exist.

```csharp
static int Square(int x) => x * x;

// C# 10+: compiler infers Func<int, int> from the method group
var fn = Square;                          // inferred as Func<int, int>
Console.WriteLine(fn.GetType());          // System.Func`2[System.Int32,System.Int32]

// C# 13 improvement: better disambiguation when multiple overloads exist
static void Log(string message) { }
static void Log(string message, int level) { }

// C# 13: compiler picks the best overload match; previously may need explicit cast
Action<string> log = Log;                 // unambiguous — picks single-param overload
```

The C# 13 improvement reduces the need for explicit `Func<>` / `Action<>` type annotations in overloaded method scenarios.

______________________________________________________________________

## Key Rules

| Rule                              | Detail                                                                                            |
| --------------------------------- | ------------------------------------------------------------------------------------------------- |
| Multicast exception               | One handler throwing stops the remaining handlers — keep handlers resilient                       |
| Multicast return value            | Only last method's return value is returned; use `void` for events                                |
| Store handler for removal         | Lambda `+=` then lambda `-=` creates different instances — removal silently fails                 |
| `Predicate<T>` vs `Func<T, bool>` | Not interchangeable; prefer `Func<T, bool>` for LINQ compatibility                                |
| `static` lambda                   | C# 9+; prevents accidental captures in hot paths                                                  |
| Memory leak                       | Unsubscribe in `IDisposable.Dispose()` when source may outlive subscriber                         |
| Null-conditional invoke           | `E?.Invoke(this, args)` evaluates `E` once — thread-safe null check                               |
| Lambda default params (C# 12)     | Default values on lambda params; `Func<>` signature still includes all params                     |
| Method group natural type (C# 10) | Basic `var fn = MethodName` inference; C# 13 improves disambiguation for overloaded method groups |
