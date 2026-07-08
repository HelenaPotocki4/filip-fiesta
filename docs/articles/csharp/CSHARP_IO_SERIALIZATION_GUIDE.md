# C# I/O & Serialization Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, File I/O, StreamReader, StreamWriter, FileStream, Path, Directory, System.Text.Json, JsonSerializer, JsonDocument, JsonNode, Encoding
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

File I/O with `File`, `StreamReader`/`StreamWriter`, `FileStream`, `Path`, `Directory`, and JSON serialization with `System.Text.Json` (`JsonSerializer`, `JsonDocument`, `JsonNode`). All async variants included.

______________________________________________________________________

## File Class (Static, System.IO)

```csharp
// Read
string content = File.ReadAllText("data.txt");
string[] lines = File.ReadAllLines("data.txt");
byte[] bytes = File.ReadAllBytes("data.bin");

// Write (creates or overwrites)
File.WriteAllText("output.txt", "Hello");
File.WriteAllLines("output.txt", new[] { "line1", "line2" });
File.WriteAllBytes("output.bin", bytes);

// Append (creates if missing)
File.AppendAllText("log.txt", "New entry\n");

// File management
bool exists = File.Exists("data.txt");  // never throws on null/missing
File.Delete("temp.txt");                // no-op if file doesn't exist; throws if directory missing or access denied
File.Copy("src.txt", "dst.txt");
File.Copy("src.txt", "dst.txt", overwrite: true);
File.Move("old.txt", "new.txt");
File.Move("old.txt", "new.txt", overwrite: true); // .NET 5+

// Async variants
string content2 = await File.ReadAllTextAsync("data.txt");
await File.WriteAllTextAsync("output.txt", json);
await File.AppendAllTextAsync("log.txt", entry, cts.Token);
```

______________________________________________________________________

## StreamReader / StreamWriter

Defaults to UTF-8 encoding. Always wrap in `using`.

```csharp
// Read line by line
using (StreamReader sr = new StreamReader("file.txt"))
{
    string? line;
    while ((line = sr.ReadLine()) != null)
        Process(line);
}

// Read all at once
using var sr2 = new StreamReader("file.txt", Encoding.UTF8);
string all = sr2.ReadToEnd();

// Async read
using var sr3 = new StreamReader("file.txt");
string? line2;
while ((line2 = await sr3.ReadLineAsync()) != null)
    await ProcessAsync(line2);

// Write
using var sw = new StreamWriter("output.txt", append: false, Encoding.UTF8);
sw.WriteLine("First line");
sw.WriteLine("Second line");
// sw.AutoFlush = true;  // flush after every write

// Append
using var sw2 = new StreamWriter("log.txt", append: true);
await sw2.WriteLineAsync($"{DateTime.Now}: {message}");
```

______________________________________________________________________

## FileStream

Byte-level access. Use for binary files or when you need precise control over mode/access/sharing.

```csharp
// Read
using FileStream fs = new FileStream("data.bin", FileMode.Open, FileAccess.Read, FileShare.Read);

// Write (async — use useAsync:true for true async behavior)
using FileStream fs2 = new FileStream(
    "log.bin", FileMode.OpenOrCreate, FileAccess.Write,
    FileShare.None, bufferSize: 4096, useAsync: true);
fs2.Seek(0, SeekOrigin.End);
await fs2.WriteAsync(buffer, 0, buffer.Length);
await fs2.FlushAsync();
```

**FileMode values:**

| Value          | Behavior                           |
| -------------- | ---------------------------------- |
| `CreateNew`    | Creates; throws if exists          |
| `Create`       | Creates or truncates/overwrites    |
| `Open`         | Opens existing; throws if missing  |
| `OpenOrCreate` | Opens or creates                   |
| `Truncate`     | Opens and empties; write-only      |
| `Append`       | Opens and seeks to end; write-only |

______________________________________________________________________

## Path Class (System.IO)

String manipulation only — does not verify existence.

```csharp
Path.Combine(@"C:\data", "sub", "file.txt") // C:\data\sub\file.txt
Path.GetFileName("C:/data/file.txt")         // "file.txt"
Path.GetFileNameWithoutExtension("file.txt") // "file"
Path.GetExtension("archive.tar.gz")          // ".gz"
Path.GetDirectoryName(@"C:\data\file.txt")   // "C:\data"
Path.GetFullPath("relative.txt")             // resolves against cwd
Path.ChangeExtension("data.txt", ".json")    // "data.json"
Path.ChangeExtension("data.txt", null)       // "data"

// Path.Join vs Path.Combine:
// Join does NOT discard preceding segments when a later part is absolute
// Combine does — use Join when concatenating user-supplied paths
Path.Join(@"C:\base", "sub", "file.txt")     // "C:\base\sub\file.txt"
```

______________________________________________________________________

## Directory Class (System.IO)

```csharp
string[] files = Directory.GetFiles(@"C:\data", "*.json");
string[] allFiles = Directory.GetFiles(@"C:\data", "*", SearchOption.AllDirectories);
string[] dirs = Directory.GetDirectories(@"C:\data");

// Prefer Enumerate* for large directories — streams results vs loading all
foreach (string f in Directory.EnumerateFiles(@"C:\logs", "*.log", SearchOption.AllDirectories))
    Process(f);

// Create (idempotent — no error if already exists)
Directory.CreateDirectory(@"C:\output\reports\2026");

bool exists = Directory.Exists(@"C:\data");   // never throws

// Delete
Directory.Delete(@"C:\temp");                 // empty only; throws if not empty
Directory.Delete(@"C:\temp", recursive: true); // removes all contents
```

______________________________________________________________________

## System.Text.Json — JsonSerializer

Built into .NET Core 3.0+. `using System.Text.Json;`

```csharp
// Serialize
string json = JsonSerializer.Serialize(obj);
string pretty = JsonSerializer.Serialize(obj, new JsonSerializerOptions { WriteIndented = true });
byte[] utf8 = JsonSerializer.SerializeToUtf8Bytes(obj);  // avoids string allocation

// Deserialize
MyType? result = JsonSerializer.Deserialize<MyType>(json);

// Async (most efficient — avoids buffering entire JSON string)
await using var readStream = File.OpenRead("data.json");
MyType? loaded = await JsonSerializer.DeserializeAsync<MyType>(readStream);

await using var writeStream = File.Create("output.json");
await JsonSerializer.SerializeAsync(writeStream, obj, options);
```

______________________________________________________________________

## JsonSerializerOptions

```csharp
var options = new JsonSerializerOptions
{
    WriteIndented = true,
    PropertyNamingPolicy = JsonNamingPolicy.CamelCase,       // tempCelsius
    // .NET 8+: SnakeCaseLower, SnakeCaseUpper, KebabCaseLower, KebabCaseUpper
    PropertyNameCaseInsensitive = true,
    DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
    ReferenceHandler = ReferenceHandler.IgnoreCycles,        // .NET 6+ — breaks cycles silently
    AllowTrailingCommas = true,
    ReadCommentHandling = JsonCommentHandling.Skip,
};

// Options are immutable after first use — safe to share as static readonly
private static readonly JsonSerializerOptions _opts = new()
{
    PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
    WriteIndented = true,
};
```

______________________________________________________________________

## Serialization Attributes

```csharp
using System.Text.Json.Serialization;

public class WeatherForecast
{
    [JsonPropertyName("wind_speed")]       // override name for this property
    public int WindSpeed { get; set; }

    [JsonIgnore]                           // always excluded
    public string InternalId { get; set; } = "";

    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public string? Notes { get; set; }

    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingDefault)]
    public int Score { get; set; }         // excluded when 0

    [JsonPropertyOrder(-1)]                // force to appear first
    public string Date { get; set; } = "";
}
```

______________________________________________________________________

## JsonDocument (Immutable DOM)

Fast, read-only parsing using a pooled buffer. **Must be disposed.**

```csharp
using JsonDocument doc = JsonDocument.Parse(jsonString);
JsonElement root = doc.RootElement;

// Get property
string name = root.GetProperty("name").GetString()!;

// Safe get (no throw on missing key)
if (root.TryGetProperty("age", out JsonElement ageEl))
    int age = ageEl.GetInt32();

// Enumerate array
foreach (JsonElement item in root.GetProperty("tags").EnumerateArray())
    Console.WriteLine(item.GetString());

// Enumerate object
foreach (JsonProperty prop in root.GetProperty("address").EnumerateObject())
    Console.WriteLine($"{prop.Name}: {prop.Value}");

// Clone element to use after document disposal
JsonElement clone = root.GetProperty("name").Clone();
```

After `Dispose()`, all `JsonElement` instances derived from the document become invalid.

______________________________________________________________________

## JsonNode (Mutable DOM, .NET 6+)

For building or modifying JSON. GC-managed (no `using` required).

```csharp
// Parse
JsonNode root = JsonNode.Parse(jsonString)!;

// Read
int temp = root["temperature"]!.GetValue<int>();
string city = root["address"]!["city"]!.GetValue<string>();
JsonArray tags = root["tags"]!.AsArray();
string first = tags[0]!.GetValue<string>();

// Build
var obj = new JsonObject
{
    ["name"]   = "Alice",
    ["age"]    = 30,
    ["active"] = true,
    ["tags"]   = new JsonArray("admin", "user"),
    ["address"] = new JsonObject { ["city"] = "Zagreb" }
};

// Mutate
obj["age"] = 31;
obj.Remove("active");

string json = obj.ToJsonString(new JsonSerializerOptions { WriteIndented = true });
```

**JsonDocument vs JsonNode:**

|             | `JsonDocument`         | `JsonNode`          |
| ----------- | ---------------------- | ------------------- |
| Mutability  | Read-only              | Mutable             |
| Performance | Faster (pooled buffer) | Slower              |
| Lifetime    | Must `Dispose()`       | GC-managed          |
| Use for     | Parse once, read       | Build / modify JSON |

______________________________________________________________________

## Encoding

```csharp
Encoding.UTF8           // UTF-8, no BOM (default for most APIs)
Encoding.Unicode        // UTF-16 LE
Encoding.ASCII
Encoding.Latin1         // ISO-8859-1

// UTF-8 with BOM
var utf8WithBom = new UTF8Encoding(encoderShouldEmitUTF8Identifier: true);
using var sw = new StreamWriter("file.txt", false, utf8WithBom);

// Detect encoding from BOM
using var sr = new StreamReader("file.txt", Encoding.UTF8, detectEncodingFromByteOrderMarks: true);
```

______________________________________________________________________

## End-to-End: JSON Config File

```csharp
public class AppConfig
{
    [JsonPropertyName("server_url")]
    public string ServerUrl { get; set; } = "";
    public int Port { get; set; }
    [JsonIgnore] public string InternalKey { get; set; } = "";
}

private static readonly JsonSerializerOptions _opts = new()
{
    WriteIndented = true,
    DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingDefault,
};

// Save
async Task SaveConfigAsync(AppConfig config, string path)
{
    await using var stream = File.Create(path);
    await JsonSerializer.SerializeAsync(stream, config, _opts);
}

// Load
async Task<AppConfig> LoadConfigAsync(string path)
{
    await using var stream = File.OpenRead(path);
    return await JsonSerializer.DeserializeAsync<AppConfig>(stream, _opts)
        ?? throw new InvalidOperationException("Config is null.");
}
```

______________________________________________________________________

## Key Rules

| Rule                     | Detail                                                                                |
| ------------------------ | ------------------------------------------------------------------------------------- |
| `File.Exists`            | Returns `false` (not an exception) for null or missing paths                          |
| `CreateDirectory`        | Idempotent — safe to call even if directory already exists                            |
| `FileMode.Append`        | Write-only; reading throws `NotSupportedException`                                    |
| `JsonDocument`           | Must `Dispose()`; `JsonElement` invalid after disposal — use `.Clone()` to retain     |
| `JsonSerializerOptions`  | Immutable after first use; share as `static readonly`                                 |
| `Path.Join` vs `Combine` | `Join` does not discard preceding segments on absolute later segment                  |
| `FileStream` async       | Pass `useAsync: true` or `FileOptions.Asynchronous` for true OS-level async I/O       |
| Stream-based JSON        | `DeserializeAsync`/`SerializeAsync` on a `Stream` avoids buffering entire JSON string |
