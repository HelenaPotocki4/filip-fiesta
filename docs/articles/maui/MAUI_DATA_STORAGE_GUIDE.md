# .NET MAUI Data Storage Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, SQLite, Preferences, SecureStorage, FileSystem, sqlite-net-pcl, Local Storage, Data Persistence
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

.NET MAUI provides four built-in mechanisms for local data persistence: `Preferences` (lightweight key-value), `SecureStorage` (encrypted key-value), `FileSystem` (arbitrary files), and SQLite via `sqlite-net-pcl` (relational data). Each has distinct trade-offs in scope, security, and query capability. This guide covers all four with full async code examples, a singleton service pattern for SQLite, and a testability wrapper for `Preferences`.

______________________________________________________________________

## Storage Options Overview

| Mechanism                 | Best For                                            | Types Supported                                                | Platform Backing                                                                | Encrypted                              |
| ------------------------- | --------------------------------------------------- | -------------------------------------------------------------- | ------------------------------------------------------------------------------- | -------------------------------------- |
| `Preferences`             | Non-sensitive settings, feature flags, UI state     | `bool`, `int`, `double`, `float`, `long`, `string`, `DateTime` | Android SharedPreferences, iOS NSUserDefaults, Windows ApplicationDataContainer | No                                     |
| `SecureStorage`           | Tokens, passwords, sensitive strings                | `string` only                                                  | iOS Keychain, Android KeyStore, Windows Data Protection API (DPAPI)             | Yes                                    |
| `FileSystem`              | JSON files, images, binary blobs, caches            | Any (raw bytes/text)                                           | Platform file system (sandboxed)                                                | No (use OS-level encryption if needed) |
| SQLite (`sqlite-net-pcl`) | Structured/relational data, lists, offline datasets | Mapped C# types (int, string, double, DateTime, etc.)          | SQLite database file via `sqlite-net-pcl`                                       | Optional (SQLCipher extension)         |

**Rule of thumb**: store settings in `Preferences`, secrets in `SecureStorage`, structured collections in SQLite, and everything else as files.

______________________________________________________________________

## Preferences

`Preferences` is a thin cross-platform wrapper around each platform's native key-value store. It is synchronous and suitable for small, non-sensitive values.

### Basic Read/Write

```csharp
// Write
Preferences.Default.Set("theme", "dark");
Preferences.Default.Set("notifications_enabled", true);
Preferences.Default.Set("font_size", 16);
Preferences.Default.Set("last_sync", DateTime.UtcNow);

// Read with fallback default
string theme    = Preferences.Default.Get("theme", "light");
bool   notifs   = Preferences.Default.Get("notifications_enabled", true);
int    fontSize = Preferences.Default.Get("font_size", 14);
DateTime sync   = Preferences.Default.Get("last_sync", DateTime.MinValue);
```

`Get<T>(key, defaultValue)` returns `defaultValue` when the key is absent — it never throws.

### Key Management

```csharp
// Check existence before reading
if (Preferences.Default.ContainsKey("onboarding_complete"))
{
    bool done = Preferences.Default.Get("onboarding_complete", false);
}

// Remove a single key
Preferences.Default.Remove("theme");

// Remove all keys in the default store
Preferences.Default.Clear();
```

### Shared Name (Namespace)

Group related keys under a shared name to avoid collisions and enable scoped `Clear()`:

```csharp
const string UserPrefs = "user_preferences";
const string CachePrefs = "cache_settings";

Preferences.Default.Set("theme", "dark", UserPrefs);
Preferences.Default.Set("ttl_minutes", 60, CachePrefs);

string theme = Preferences.Default.Get("theme", "light", UserPrefs);

// Clears only keys in the "user_preferences" bucket
Preferences.Default.Clear(UserPrefs);
```

### Supported Types

| Type       | Notes                                 |
| ---------- | ------------------------------------- |
| `bool`     |                                       |
| `int`      |                                       |
| `double`   |                                       |
| `float`    |                                       |
| `long`     |                                       |
| `string`   |                                       |
| `DateTime` | Stored as UTC ticks; read back as UTC |

Values outside this list must be serialized to `string` (e.g., JSON) before storing.

### Testability — Injecting `IPreferences`

`Preferences.Default` implements `IPreferences`. Inject it to enable unit testing:

```csharp
public class AppSettingsService
{
    private readonly IPreferences _prefs;

    public AppSettingsService(IPreferences prefs) => _prefs = prefs;

    public string Theme
    {
        get => _prefs.Get("theme", "light");
        set => _prefs.Set("theme", value);
    }

    public bool NotificationsEnabled
    {
        get => _prefs.Get("notifications_enabled", true);
        set => _prefs.Set("notifications_enabled", value);
    }
}
```

Register in `MauiProgram.cs`:

```csharp
builder.Services.AddSingleton<IPreferences>(Preferences.Default);
builder.Services.AddSingleton<AppSettingsService>();
```

In tests, pass a mock or a fake `IPreferences` implementation instead of `Preferences.Default`.

______________________________________________________________________

## SecureStorage

`SecureStorage` stores string values in the platform's secure credential store. All operations are async.

### Basic Read/Write

```csharp
// Store a value (creates or overwrites)
await SecureStorage.Default.SetAsync("auth_token", "eyJhbGci...");

// Retrieve — returns null if key does not exist (never throws for missing key)
string? token = await SecureStorage.Default.GetAsync("auth_token");
if (token is null)
{
    // Not yet stored — redirect to login
}
```

### Removing Values

```csharp
// Remove one key
SecureStorage.Default.Remove("auth_token");

// Remove all keys stored by this app
SecureStorage.Default.RemoveAll();
```

`Remove` and `RemoveAll` are synchronous.

### Platform Backing

| Platform    | Storage Mechanism                             |
| ----------- | --------------------------------------------- |
| iOS / macOS | Keychain Services                             |
| Android     | Android KeyStore + EncryptedSharedPreferences |
| Windows     | Data Protection API (DPAPI)                   |

### Important Caveats

- **Strings only.** Complex objects must be serialized (JSON, Base64) before storing.
- **App uninstall may clear SecureStorage.** On iOS, Keychain data can persist across reinstalls unless `kSecAttrAccessibleWhenUnlocked` with app-specific attributes is configured. On Android, the data is tied to the app's encryption keys and is lost on uninstall. Do NOT rely on SecureStorage as the sole password store for a credential recovery flow.
- **Emulator / Simulator limitations.** SecureStorage may not work on all emulator configurations; test on real devices for production scenarios.
- **Never store private keys or certificates** using SecureStorage — use the platform keychain APIs directly for certificate material.

______________________________________________________________________

## FileSystem

`FileSystem.Current` exposes the two sandboxed directories MAUI apps should write to.

### Key Directories

```csharp
// Persists across app launches and updates — primary write location
string appData = FileSystem.Current.AppDataDirectory;

// May be cleared by the OS under low-storage pressure — good for caches
string cache = FileSystem.Current.CacheDirectory;
```

Never hardcode platform paths. Always construct paths from these properties.

### Reading and Writing Files

```csharp
// Write a JSON file to app data
string filePath = Path.Combine(FileSystem.Current.AppDataDirectory, "settings.json");
await File.WriteAllTextAsync(filePath, jsonContent);

// Read it back
if (File.Exists(filePath))
{
    string json = await File.ReadAllTextAsync(filePath);
}

// Binary write
string imagePath = Path.Combine(FileSystem.Current.CacheDirectory, "avatar.png");
await File.WriteAllBytesAsync(imagePath, imageBytes);
```

### Subdirectories

```csharp
// Create a subdirectory for user data
string userDir = Path.Combine(FileSystem.Current.AppDataDirectory, "user_exports");
Directory.CreateDirectory(userDir); // idempotent — safe to call every launch

string exportFile = Path.Combine(userDir, $"export_{DateTime.UtcNow:yyyyMMdd}.csv");
await File.WriteAllTextAsync(exportFile, csvContent);
```

### Reading Bundled App Files

Files added to the project with **Build Action = MauiAsset** (`.maui` resources) can be opened as streams at runtime:

```csharp
// Opens a read-only stream to a file bundled in the app package
using Stream stream = await FileSystem.Current.OpenAppPackageFileAsync("default_config.json");
using var reader = new StreamReader(stream);
string json = await reader.ReadToEndAsync();
```

This is read-only — you cannot write back to app package files.

### FileSystem vs Preferences vs SecureStorage

Use `FileSystem` when:

- The data is too large for `Preferences` (images, audio, large JSON)
- You need a custom binary format
- You want full control over serialization
- You need to export, share, or attach the file to an email/share sheet

______________________________________________________________________

## SQLite with sqlite-net-pcl

### NuGet Package

Install **`sqlite-net-pcl`** (by Frank Krueger). This is a single package that brings everything needed.

```bash
dotnet add package sqlite-net-pcl
```

Do not confuse with `SQLitePCLRaw` — that is a lower-level dependency pulled in automatically by `sqlite-net-pcl`, not the package you use directly.

### Defining a Table

Decorate model classes with attributes from `SQLite`:

```csharp
using SQLite;

[Table("Items")]
public class Item
{
    [PrimaryKey, AutoIncrement]
    public int Id { get; set; }

    [MaxLength(100), NotNull]
    public string Name { get; set; } = string.Empty;

    public string? Description { get; set; }

    [Indexed]
    public DateTime CreatedAt { get; set; }

    public bool IsArchived { get; set; }
}
```

| Attribute              | Effect                                              |
| ---------------------- | --------------------------------------------------- |
| `[PrimaryKey]`         | Marks column as primary key                         |
| `[AutoIncrement]`      | Integer PK auto-increments on insert                |
| `[MaxLength(n)]`       | Sets column max length (informational + validation) |
| `[NotNull]`            | Adds NOT NULL constraint                            |
| `[Indexed]`            | Creates an index on the column                      |
| `[Ignore]`             | Excludes property from table mapping                |
| `[Column("col_name")]` | Overrides the column name in SQL                    |

### Opening a Connection

`SQLiteAsyncConnection` takes a file path string as its constructor argument:

```csharp
using SQLite;

string dbPath = Path.Combine(FileSystem.Current.AppDataDirectory, "app.db");
var db = new SQLiteAsyncConnection(dbPath);
```

______________________________________________________________________

## SQLite CRUD Operations

### Create Table

```csharp
// Idempotent — safe to call on every app launch (CREATE TABLE IF NOT EXISTS)
await db.CreateTableAsync<Item>();
```

### Insert

```csharp
var item = new Item
{
    Name = "Buy groceries",
    CreatedAt = DateTime.UtcNow
};

await db.InsertAsync(item);
// item.Id is now populated with the auto-incremented value
```

### Query All Rows

```csharp
List<Item> all = await db.Table<Item>().ToListAsync();
```

### Query with Filter

```csharp
List<Item> active = await db.Table<Item>()
    .Where(i => !i.IsArchived)
    .ToListAsync();

List<Item> named = await db.Table<Item>()
    .Where(i => i.Name == "Buy groceries")
    .ToListAsync();
```

### Query with Ordering and Limit

```csharp
List<Item> recent = await db.Table<Item>()
    .OrderByDescending(i => i.CreatedAt)
    .Take(20)
    .ToListAsync();
```

### Get by Primary Key

```csharp
Item? item = await db.GetAsync<Item>(id);
// Throws KeyNotFoundException if not found — use FindAsync to return null instead
Item? maybeItem = await db.FindAsync<Item>(id);
```

### Update

```csharp
item.Name = "Buy groceries and milk";
await db.UpdateAsync(item);
// Returns number of rows affected
```

### Delete

```csharp
// Delete by object (uses PK)
await db.DeleteAsync(item);

// Delete by PK directly
await db.DeleteAsync<Item>(id);
```

### Execute Raw SQL

Use `ExecuteAsync` for statements that don't return rows, `QueryAsync<T>` for those that do:

```csharp
// Bulk delete with parameter binding (use ? placeholder)
DateTime cutoff = DateTime.UtcNow.AddDays(-30);
await db.ExecuteAsync("DELETE FROM Items WHERE CreatedAt < ?", cutoff);

// Raw SELECT returning mapped objects
List<Item> results = await db.QueryAsync<Item>(
    "SELECT * FROM Items WHERE Name LIKE ?", "%grocer%");
```

Always use parameterized queries — never string-concatenate user input into SQL.

______________________________________________________________________

## Database Service Pattern

A singleton `DatabaseService` with lazy, thread-safe initialization is the standard MAUI pattern. The `SemaphoreSlim` guard ensures only one initialization runs even if multiple callers hit the service concurrently on startup.

```csharp
using SQLite;

public class DatabaseService
{
    private SQLiteAsyncConnection? _db;
    private readonly SemaphoreSlim _initLock = new(1, 1);
    private readonly string _dbPath;

    public DatabaseService()
    {
        _dbPath = Path.Combine(FileSystem.Current.AppDataDirectory, "app.db");
    }

    private async Task<SQLiteAsyncConnection> GetConnectionAsync()
    {
        if (_db is not null)
            return _db;

        await _initLock.WaitAsync();
        try
        {
            // Double-check after acquiring the lock
            if (_db is not null)
                return _db;

            _db = new SQLiteAsyncConnection(_dbPath);

            // Create all tables — idempotent on every launch
            await _db.CreateTableAsync<Item>();
            // await _db.CreateTableAsync<OtherEntity>(); // add more as needed
        }
        finally
        {
            _initLock.Release();
        }

        return _db;
    }

    // --- CRUD methods ---

    public async Task<List<Item>> GetItemsAsync()
    {
        var db = await GetConnectionAsync();
        return await db.Table<Item>().ToListAsync();
    }

    public async Task<List<Item>> GetActiveItemsAsync()
    {
        var db = await GetConnectionAsync();
        return await db.Table<Item>()
            .Where(i => !i.IsArchived)
            .OrderByDescending(i => i.CreatedAt)
            .ToListAsync();
    }

    public async Task<Item?> GetItemAsync(int id)
    {
        var db = await GetConnectionAsync();
        return await db.FindAsync<Item>(id);
    }

    public async Task<int> SaveItemAsync(Item item)
    {
        var db = await GetConnectionAsync();
        return item.Id == 0
            ? await db.InsertAsync(item)
            : await db.UpdateAsync(item);
    }

    public async Task<int> DeleteItemAsync(Item item)
    {
        var db = await GetConnectionAsync();
        return await db.DeleteAsync(item);
    }
}
```

### Registering in MauiProgram.cs

```csharp
public static class MauiProgram
{
    public static MauiApp CreateMauiApp()
    {
        var builder = MauiApp.CreateBuilder();
        builder
            .UseMauiApp<App>()
            .ConfigureFonts(fonts =>
            {
                fonts.AddFont("OpenSans-Regular.ttf", "OpenSansRegular");
            });

        // Register as singleton — one DB connection for the app lifetime
        builder.Services.AddSingleton<DatabaseService>();

        // Inject IPreferences for testable settings
        builder.Services.AddSingleton<IPreferences>(Preferences.Default);
        builder.Services.AddSingleton<AppSettingsService>();

        return builder.Build();
    }
}
```

Inject `DatabaseService` into ViewModels via constructor injection:

```csharp
public class ItemsViewModel
{
    private readonly DatabaseService _db;

    public ItemsViewModel(DatabaseService db) => _db = db;

    public async Task LoadAsync()
    {
        var items = await _db.GetActiveItemsAsync();
        // bind to observable collection
    }
}
```

______________________________________________________________________

## IPreferences Abstraction for Testability

When business logic reads or writes preferences, inject `IPreferences` rather than calling `Preferences.Default` directly. This allows substituting a mock or in-memory fake in unit tests.

### Production Implementation (wired via DI)

```csharp
// Register in MauiProgram.cs
builder.Services.AddSingleton<IPreferences>(Preferences.Default);
```

### Testable Service

```csharp
public class OnboardingService
{
    private const string OnboardingCompleteKey = "onboarding_complete";
    private readonly IPreferences _prefs;

    public OnboardingService(IPreferences prefs) => _prefs = prefs;

    public bool HasCompletedOnboarding =>
        _prefs.Get(OnboardingCompleteKey, false);

    public void MarkOnboardingComplete() =>
        _prefs.Set(OnboardingCompleteKey, true);

    public void ResetOnboarding() =>
        _prefs.Remove(OnboardingCompleteKey);
}
```

### Unit Test (xUnit + NSubstitute)

```csharp
[Fact]
public void MarkOnboardingComplete_SetsFlag()
{
    var fakePrefs = Substitute.For<IPreferences>();
    var service = new OnboardingService(fakePrefs);

    service.MarkOnboardingComplete();

    fakePrefs.Received(1).Set("onboarding_complete", true);
}

[Fact]
public void HasCompletedOnboarding_ReturnsFalse_WhenNotSet()
{
    var fakePrefs = Substitute.For<IPreferences>();
    fakePrefs.Get("onboarding_complete", false).Returns(false);

    var service = new OnboardingService(fakePrefs);

    Assert.False(service.HasCompletedOnboarding);
}
```

The same pattern applies to `ISecureStorage` and `IFileSystem` — MAUI exposes interfaces for all three, accessible via `SecureStorage.Default` and `FileSystem.Current` respectively.

______________________________________________________________________

## Key Decision Guide

| Question                                                   | Answer                                                        |
| ---------------------------------------------------------- | ------------------------------------------------------------- |
| Is the data sensitive (token, password)?                   | `SecureStorage`                                               |
| Is it a simple scalar setting (theme, bool flag, integer)? | `Preferences`                                                 |
| Is it structured / relational / queryable?                 | SQLite (`sqlite-net-pcl`)                                     |
| Is it a large blob, image, or binary file?                 | `FileSystem`                                                  |
| Need to share the file with other apps or export it?       | `FileSystem` (use `AppDataDirectory` or platform share sheet) |
| Need to search, filter, or sort efficiently?               | SQLite                                                        |

### Storage API Details and Gotchas

| Question                                                  | Answer                                                                                               |
| --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Need to store a list of items with relationships?         | SQLite                                                                                               |
| Need to cache downloaded content that can be regenerated? | `FileSystem.Current.CacheDirectory`                                                                  |
| Sync vs async SQLite?                                     | Always use `SQLiteAsyncConnection` — keeps UI thread free                                            |
| Should I use ORM (`Table<T>()`) or raw SQL?               | ORM for standard CRUD; raw `ExecuteAsync`/`QueryAsync` for bulk ops, JOINs, or complex WHERE clauses |
| When should I call `CreateTableAsync`?                    | Once per table per app launch inside `GetConnectionAsync` — it is idempotent                         |
| Can I store objects directly in `Preferences`?            | No — serialize to JSON string first                                                                  |
| Is SecureStorage safe after app reinstall?                | Not guaranteed on all platforms — do not use as the only copy of a recovery credential               |

______________________________________________________________________

## Key Rules

| Rule                                             | Detail                                                                                                                |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| `FileSystem.Current` not `FileSystem` directly   | `AppDataDirectory` and `CacheDirectory` are properties on the `IFileSystem` instance returned by `FileSystem.Current` |
| `sqlite-net-pcl` not `SQLitePCLRaw`              | `SQLitePCLRaw` is an indirect dependency — do not reference it directly                                               |
| `SQLiteAsyncConnection` constructor takes a path | Pass `Path.Combine(FileSystem.Current.AppDataDirectory, "name.db")`                                                   |
| `CreateTableAsync<T>()` is idempotent            | Uses `CREATE TABLE IF NOT EXISTS` — safe to call on every launch                                                      |
| `GetAsync<T>` throws on missing key              | Use `FindAsync<T>` to get `null` instead of an exception                                                              |
| `SecureStorage.GetAsync` returns `null`          | Never throws for a missing key — always check the return value                                                        |
| Always use `?` parameters in raw SQL             | Never concatenate user input into a SQL string                                                                        |
| `SemaphoreSlim` for DB init                      | Guards concurrent first-access; double-check after acquiring the lock                                                 |
| `Preferences` is synchronous                     | Do not `await` it; call from any thread                                                                               |
| `SecureStorage` is async                         | Always `await SetAsync` and `GetAsync`                                                                                |
| Inject `IPreferences` / `ISecureStorage`         | Enables unit testing without platform dependencies                                                                    |
