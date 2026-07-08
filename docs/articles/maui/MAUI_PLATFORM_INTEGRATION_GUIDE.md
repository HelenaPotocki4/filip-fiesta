# .NET MAUI Platform Integration Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, Platform, Android, iOS, Windows, macOS, Partial Classes, Essentials, Permissions, Conditional Compilation
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

.NET MAUI (.NET 8+) targets Android, iOS, macOS Catalyst, Windows, and Tizen from a single codebase. Platform integration covers three layers: compile-time isolation (`#if` / `Platforms/` folder), handler customization (native control modification), and .NET MAUI Essentials (cross-platform device APIs built into the framework). Essentials does **not** require a separate NuGet package — it ships as part of `Microsoft.Maui.Essentials` in the MAUI workload.

______________________________________________________________________

## Platform Conditional Compilation

Use `#if` directives to compile platform-specific code within a shared file. The MAUI SDK defines one symbol per target.

### Available Symbols

| Symbol        | Platform             |
| ------------- | -------------------- |
| `ANDROID`     | Android              |
| `IOS`         | iOS                  |
| `MACCATALYST` | macOS (Mac Catalyst) |
| `WINDOWS`     | Windows              |
| `TIZEN`       | Tizen                |

### Basic Usage

```csharp
public void ConfigurePlatform()
{
#if ANDROID
    // Android-only setup
    Android.Util.Log.Debug("App", "Running on Android");
#elif IOS
    // iOS-only setup
    Foundation.NSUserDefaults.StandardUserDefaults.SetString("init", "flag");
#elif WINDOWS
    // Windows-only setup
    System.Diagnostics.Debug.WriteLine("Running on Windows");
#elif MACCATALYST
    System.Diagnostics.Debug.WriteLine("Running on macOS Catalyst");
#endif
}
```

### Combining Symbols

```csharp
#if ANDROID || IOS
    // Shared mobile-only logic
    RequestMobilePermissions();
#endif

#if MACCATALYST || WINDOWS
    // Desktop platforms
    SetupDesktopMenuBar();
#endif
```

### `[SupportedOSPlatform]` Attribute

Use `[SupportedOSPlatform]` (from `System.Runtime.Versioning`) to inform the Roslyn platform compatibility analyzer when a member is only valid on a specific OS. This surfaces CS0416 / CA1416 warnings when callers invoke platform-specific APIs from non-platform-guarded code.

```csharp
using System.Runtime.Versioning;

[SupportedOSPlatform("android")]
public void ShowAndroidToast(string message)
{
    // Calling Android-only APIs here is warning-free
    Android.Widget.Toast.MakeText(
        Android.App.Application.Context,
        message,
        Android.Widget.ToastLength.Short)!.Show();
}
```

The attribute does not emit `#if` guards — it only advises the analyzer. Pair it with `#if ANDROID` or a partial class when you need actual compile-time exclusion.

### Best Practice: Prefer Partial Classes Over `#if` in Shared Code

`#if` blocks in shared `.cs` files are harder to read as the number of branches grows and cannot use platform-exclusive APIs that are not present in the shared compilation unit. Prefer the partial class pattern (see below) for anything beyond a trivial one-liner.

| Scenario                                    | Recommendation                       |
| ------------------------------------------- | ------------------------------------ |
| One-liner platform check (e.g., a log call) | `#if` is fine                        |
| Platform-specific API call or logic block   | Partial class in `Platforms/` folder |
| Platform-specific UI customization          | Handler mapper in `MauiProgram.cs`   |

______________________________________________________________________

## Platforms/ Folder Convention

Files placed inside a `Platforms/<platform>/` subfolder are **automatically included only for that platform's build**. No `#if` directive is needed.

### Folder Structure

```text
MyApp/
├── Platforms/
│   ├── Android/
│   │   ├── MainActivity.cs          ← Android entry point
│   │   ├── MainApplication.cs
│   │   └── Resources/
│   │       └── AndroidManifest.xml  ← permissions, min SDK, etc.
│   ├── iOS/
│   │   ├── AppDelegate.cs           ← iOS entry point
│   │   ├── Program.cs
│   │   └── Info.plist               ← capabilities, usage descriptions
│   ├── MacCatalyst/
│   │   ├── AppDelegate.cs
│   │   ├── Program.cs
│   │   └── Info.plist
│   ├── Windows/
│   │   ├── App.xaml
│   │   ├── App.xaml.cs              ← Windows entry point
│   │   └── Package.appxmanifest
│   └── Tizen/
│       ├── Main.cs
│       └── tizen-manifest.xml
```

### Platform Entry Points

Each platform has its own entry-point class that MAUI bootstraps before the shared `App` class runs.

**Android** — `Platforms/Android/MainActivity.cs`:

```csharp
[Activity(Theme = "@style/Maui.SplashTheme", MainLauncher = true,
    ConfigurationChanges = ConfigChanges.ScreenSize | ConfigChanges.Orientation)]
public class MainActivity : MauiAppCompatActivity
{
    // Override Android lifecycle methods here if needed
    protected override void OnCreate(Bundle? savedInstanceState)
    {
        base.OnCreate(savedInstanceState);
    }
}
```

**iOS / macOS** — `Platforms/iOS/AppDelegate.cs`:

```csharp
[Register("AppDelegate")]
public class AppDelegate : MauiUIApplicationDelegate
{
    protected override MauiApp CreateMauiApp() => MauiProgram.CreateMauiApp();
}
```

**Windows** — `Platforms/Windows/App.xaml.cs`:

```csharp
public partial class App : MauiWinUIApplication
{
    public App() => InitializeComponent();

    protected override MauiApp CreateMauiApp() => MauiProgram.CreateMauiApp();
}
```

### Platform-Specific Resources

| File                   | Platform    | Purpose                                                  |
| ---------------------- | ----------- | -------------------------------------------------------- |
| `AndroidManifest.xml`  | Android     | Permissions, intent filters, min/target SDK              |
| `Info.plist`           | iOS / macOS | Usage descriptions, capabilities, app transport security |
| `Package.appxmanifest` | Windows     | Store metadata, capabilities, extensions                 |
| `tizen-manifest.xml`   | Tizen       | Privileges, metadata                                     |

Because these files live under `Platforms/`, they are included only for their respective platform builds without any MSBuild condition required.

______________________________________________________________________

## Partial Class Pattern

The recommended approach for platform-specific service implementations is to define the contract in shared code and provide per-platform implementations using partial classes, each placed in the appropriate `Platforms/` subfolder.

### Step 1 — Shared Interface

```csharp
// Services/IToastService.cs  (shared code)
namespace MyApp.Services;

/// <summary>
/// Displays a brief non-interactive message to the user.
/// </summary>
public interface IToastService
{
    void ShowToast(string message);
}
```

### Step 2 — Shared Partial Class Declaration

```csharp
// Services/ToastService.cs  (shared code — partial declaration only)
namespace MyApp.Services;

public partial class ToastService : IToastService
{
    // No implementation here; each platform file provides ShowToast
}
```

### Step 3 — Platform Implementations

**`Platforms/Android/ToastService.cs`**:

```csharp
using Android.Widget;
using MyApp.Services;

namespace MyApp.Services;

public partial class ToastService
{
    public void ShowToast(string message)
    {
        Toast.MakeText(
            Android.App.Application.Context,
            message,
            ToastLength.Short)!.Show();
    }
}
```

**`Platforms/iOS/ToastService.cs`**:

```csharp
using UIKit;
using MyApp.Services;

namespace MyApp.Services;

public partial class ToastService
{
    public void ShowToast(string message)
    {
        var alert = UIAlertController.Create(
            null, message, UIAlertControllerStyle.Alert);
        alert.AddAction(UIAlertAction.Create("OK", UIAlertActionStyle.Default, null));

        var vc = UIApplication.SharedApplication.KeyWindow?.RootViewController;
        vc?.PresentViewController(alert, true, null);
    }
}
```

**`Platforms/Windows/ToastService.cs`**:

```csharp
using Windows.UI.Notifications;
using Windows.Data.Xml.Dom;
using MyApp.Services;

namespace MyApp.Services;

public partial class ToastService
{
    public void ShowToast(string message)
    {
        var xml = ToastNotificationManager.GetTemplateContent(
            ToastTemplateType.ToastText01);
        xml.GetElementsByTagName("text")[0].InnerText = message;

        var notifier = ToastNotificationManager.CreateToastNotifier();
        notifier.Show(new ToastNotification(xml));
    }
}
```

### Step 4 — Register in MauiProgram.cs

```csharp
// MauiProgram.cs
using MyApp.Services;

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

        // The correct platform partial class is linked at compile time
        builder.Services.AddSingleton<IToastService, ToastService>();

        return builder.Build();
    }
}
```

Inject `IToastService` via constructor injection in any ViewModel or page. The DI container resolves the platform-specific partial class automatically.

______________________________________________________________________

## Handler Architecture

MAUI Handlers replace Xamarin.Forms Renderers. A Handler maps a MAUI virtual view (e.g., `Entry`) to its native control on each platform without the deep inheritance chain that Renderers required.

### Key Types

| Type                                     | Role                                            |
| ---------------------------------------- | ----------------------------------------------- |
| `IViewHandler`                           | Base handler interface                          |
| `IPlatformViewHandler`                   | Exposes `PlatformView` (the native control)     |
| `PropertyMapper<TVirtualView, THandler>` | Dispatches property changes to platform methods |
| `CommandMapper<TVirtualView, THandler>`  | Dispatches one-shot commands (e.g., focus)      |

### Customizing a Handler via Mapper

Modify handlers globally in `MauiProgram.cs` by appending or prepending to the mapper. This avoids subclassing.

```csharp
// Remove the underline from all Entry controls on Android
Microsoft.Maui.Handlers.EntryHandler.Mapper.AppendToMapping(
    nameof(IEntry.Text),                        // property name trigger
    (handler, view) =>
    {
#if ANDROID
        handler.PlatformView.BackgroundTintList =
            Android.Content.Res.ColorStateList.ValueOf(Android.Graphics.Color.Transparent);
#endif
    });
```

```csharp
// Make all Entry borders rounded on iOS
Microsoft.Maui.Handlers.EntryHandler.Mapper.AppendToMapping(
    "CustomEntry",                              // custom key — fires once on map
    (handler, view) =>
    {
#if IOS
        handler.PlatformView.Layer.CornerRadius = 8;
        handler.PlatformView.Layer.BorderWidth  = 1;
        handler.PlatformView.Layer.BorderColor  =
            UIKit.UIColor.SystemGray.CGColor;
        handler.PlatformView.ClipsToBounds = true;
#endif
    });
```

Add handler customizations to `MauiProgram.cs` before `builder.Build()`.

### Accessing the Native View

Inside a handler mapping delegate, `handler.PlatformView` is the native type:

| Platform    | `PlatformView` type for `Entry`            |
| ----------- | ------------------------------------------ |
| Android     | `AppCompatEditText`                        |
| iOS / macOS | `MauiTextField` (`UITextField` subclass)   |
| Windows     | `MauiPasswordTextBox` (`TextBox` subclass) |

Use `#if ANDROID` / `#if IOS` / `#if WINDOWS` around native API calls inside the delegate.

______________________________________________________________________

## .NET MAUI Essentials

Essentials is built into .NET MAUI — no separate NuGet package is required. APIs live under the `Microsoft.Maui.Devices`, `Microsoft.Maui.Networking`, `Microsoft.Maui.ApplicationModel`, and related namespaces. Access via static `Current` or `Default` properties.

### Network Connectivity

```csharp
using Microsoft.Maui.Networking;

// Check current state
var access = Connectivity.Current.NetworkAccess;
// NetworkAccess values: Internet, ConstrainedInternet, Local, None, Unknown

if (access == NetworkAccess.Internet)
{
    await LoadDataAsync();
}

// Subscribe to changes (unsubscribe in OnDisappearing)
Connectivity.Current.ConnectivityChanged += OnConnectivityChanged;

void OnConnectivityChanged(object? sender, ConnectivityChangedEventArgs e)
{
    bool isConnected = e.NetworkAccess == NetworkAccess.Internet;
    MainThread.BeginInvokeOnMainThread(() =>
    {
        StatusLabel.Text = isConnected ? "Online" : "Offline";
    });
}
```

### Device Information

```csharp
using Microsoft.Maui.Devices;

// Platform
DevicePlatform platform = DeviceInfo.Current.Platform;
// DevicePlatform.Android, iOS, MacCatalyst, WinUI, Tizen, ...

// Form factor
DeviceIdiom idiom = DeviceInfo.Current.Idiom;
// DeviceIdiom.Phone, Tablet, Desktop, TV, Watch, Unknown

// OS version string
string osVersion = DeviceInfo.Current.VersionString; // e.g., "17.0"

// Device model
string model = DeviceInfo.Current.Model;

if (DeviceInfo.Current.Idiom == DeviceIdiom.Phone)
{
    // Adjust layout for phone
}
```

### Geolocation

Requires `LocationWhenInUse` permission (see Permissions section).

```csharp
using Microsoft.Maui.Devices.Sensors;

// Fast — last cached location, may be null or stale
Location? last = await Geolocation.Default.GetLastKnownLocationAsync();

// Accurate — requests fresh GPS fix
var request = new GeolocationRequest(GeolocationAccuracy.Medium, TimeSpan.FromSeconds(10));

try
{
    Location? location = await Geolocation.Default.GetLocationAsync(request);
    if (location is not null)
    {
        Console.WriteLine($"Lat: {location.Latitude}, Lon: {location.Longitude}");
    }
}
catch (FeatureNotSupportedException)
{
    // No GPS hardware
}
catch (PermissionException)
{
    // Location permission denied
}
catch (Exception ex)
{
    // Timeout or other error
}
```

### Secure Storage

Backed by the platform keychain (iOS/macOS) or Android Keystore. Values are encrypted at rest.

```csharp
using Microsoft.Maui.Storage;

// Write
await SecureStorage.Default.SetAsync("auth_token", "my-secret-token");

// Read (returns null if key does not exist)
string? token = await SecureStorage.Default.GetAsync("auth_token");

// Delete one key
bool removed = SecureStorage.Default.Remove("auth_token");

// Delete all keys for this app
SecureStorage.Default.RemoveAll();
```

Do not store large blobs in SecureStorage — it is optimized for small secrets (tokens, keys).

### Preferences

Lightweight key-value store backed by `SharedPreferences` (Android), `NSUserDefaults` (iOS/macOS), or the registry (Windows). Not encrypted.

```csharp
using Microsoft.Maui.Storage;

// Write
Preferences.Default.Set("theme", "dark");
Preferences.Default.Set("font_size", 16);
Preferences.Default.Set("notifications_enabled", true);

// Read with fallback default
string theme = Preferences.Default.Get("theme", defaultValue: "light");
int fontSize = Preferences.Default.Get("font_size", defaultValue: 14);

// Check existence
bool exists = Preferences.Default.ContainsKey("theme");

// Remove
Preferences.Default.Remove("theme");

// Clear all preferences for the app
Preferences.Default.Clear();
```

### Clipboard

```csharp
using Microsoft.Maui.ApplicationModel.DataTransfer;

// Write
await Clipboard.Default.SetTextAsync("Copied text here");

// Read
if (Clipboard.Default.HasText)
{
    string? text = await Clipboard.Default.GetTextAsync();
}

// Monitor changes
Clipboard.Default.ClipboardContentChanged += (s, e) =>
{
    Console.WriteLine("Clipboard changed");
};
```

### Vibration

```csharp
using Microsoft.Maui.Devices;

// Default vibration
Vibration.Default.Vibrate();

// Vibrate for a duration
Vibration.Default.Vibrate(TimeSpan.FromMilliseconds(500));

// Stop early
Vibration.Default.Cancel();
```

Not all platforms support duration — Android supports it, iOS uses the default haptic pattern regardless of the `TimeSpan`.

### Browser

```csharp
using Microsoft.Maui.ApplicationModel;

// Open URL in default system browser
await Browser.Default.OpenAsync("https://example.com");

// With options
var options = new BrowserLaunchOptions
{
    LaunchMode        = BrowserLaunchMode.SystemPreferred,
    TitleMode         = BrowserTitleMode.Show,
    PreferredToolbarColor = Color.FromArgb("#512BD4"),
};
await Browser.Default.OpenAsync(new Uri("https://example.com"), options);
```

`BrowserLaunchMode.SystemPreferred` opens the external browser; `BrowserLaunchMode.External` forces external regardless of platform preference.

______________________________________________________________________

## Permissions

MAUI Essentials provides a cross-platform permission abstraction under `Microsoft.Maui.ApplicationModel`.

### Checking and Requesting

Always check before requesting — requesting a denied permission shows no dialog on iOS and may show a settings redirect.

```csharp
using Microsoft.Maui.ApplicationModel;

public async Task<bool> RequestLocationPermissionAsync()
{
    var status = await Permissions.CheckStatusAsync<Permissions.LocationWhenInUse>();

    if (status == PermissionStatus.Granted)
        return true;

    if (status == PermissionStatus.Denied && DeviceInfo.Platform == DevicePlatform.iOS)
    {
        // iOS: user must go to Settings to re-enable after denial
        return false;
    }

    status = await Permissions.RequestAsync<Permissions.LocationWhenInUse>();
    return status == PermissionStatus.Granted;
}
```

### PermissionStatus Values

| Value        | Meaning                                       |
| ------------ | --------------------------------------------- |
| `Granted`    | Permission granted                            |
| `Denied`     | Explicitly denied by user                     |
| `Restricted` | Restricted by device policy (iOS)             |
| `Disabled`   | Feature disabled system-wide                  |
| `Limited`    | Partial access granted (iOS 14+ photo picker) |
| `Unknown`    | Not yet determined                            |

### Common Permission Types

| Permission class                | Android manifest             | iOS Info.plist key                    |
| ------------------------------- | ---------------------------- | ------------------------------------- |
| `Permissions.LocationWhenInUse` | `ACCESS_FINE_LOCATION`       | `NSLocationWhenInUseUsageDescription` |
| `Permissions.LocationAlways`    | `ACCESS_BACKGROUND_LOCATION` | `NSLocationAlwaysUsageDescription`    |
| `Permissions.Camera`            | `CAMERA`                     | `NSCameraUsageDescription`            |
| `Permissions.StorageRead`       | `READ_EXTERNAL_STORAGE`      | —                                     |
| `Permissions.StorageWrite`      | `WRITE_EXTERNAL_STORAGE`     | —                                     |
| `Permissions.Microphone`        | `RECORD_AUDIO`               | `NSMicrophoneUsageDescription`        |
| `Permissions.Photos`            | —                            | `NSPhotoLibraryUsageDescription`      |
| `Permissions.Vibrate`           | `VIBRATE`                    | —                                     |

### Android Manifest Permissions

Add to `Platforms/Android/Resources/AndroidManifest.xml`:

```xml
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
<uses-permission android:name="android.permission.CAMERA" />
<uses-permission android:name="android.permission.RECORD_AUDIO" />
```

### iOS Info.plist Usage Descriptions

Add to `Platforms/iOS/Info.plist` (and `Platforms/MacCatalyst/Info.plist` for macOS):

```xml
<key>NSLocationWhenInUseUsageDescription</key>
<string>This app needs location access to show nearby places.</string>

<key>NSCameraUsageDescription</key>
<string>This app needs camera access to scan barcodes.</string>
```

Omitting a usage description on iOS causes the app to crash at runtime when the permission is requested.

______________________________________________________________________

## MainThread

UI controls in MAUI can only be accessed from the main (UI) thread. Background `Task`s, `Task.Run` continuations, and timer callbacks run on thread-pool threads.

### Dispatching to the Main Thread

```csharp
using Microsoft.Maui.ApplicationModel;

// Async — awaitable, returns Task
await MainThread.InvokeOnMainThreadAsync(() =>
{
    StatusLabel.Text = "Done";
    ProgressBar.Progress = 1.0;
});

// Async with return value
string result = await MainThread.InvokeOnMainThreadAsync(() =>
{
    return SearchBar.Text ?? string.Empty;
});

// Fire-and-forget — does not block, no return value
MainThread.BeginInvokeOnMainThread(() =>
{
    ErrorLabel.IsVisible = true;
    ErrorLabel.Text = "Upload failed";
});
```

### Checking the Current Thread

```csharp
if (!MainThread.IsMainThread)
{
    await MainThread.InvokeOnMainThreadAsync(() => UpdateUI());
}
else
{
    UpdateUI();
}
```

### Typical Pattern in a Background Task

```csharp
public async Task UploadFileAsync(string filePath)
{
    // Background work — fine on any thread
    byte[] data = await File.ReadAllBytesAsync(filePath);
    await _httpClient.PostAsync("/upload", new ByteArrayContent(data));

    // UI update — must be on main thread
    await MainThread.InvokeOnMainThreadAsync(() =>
    {
        UploadButton.IsEnabled = true;
        StatusLabel.Text = "Upload complete";
    });
}
```

Prefer `InvokeOnMainThreadAsync` over `BeginInvokeOnMainThread` when you need to await the UI update before continuing.

______________________________________________________________________

## Accessing Native Platform APIs

When Essentials does not cover a platform capability, call native APIs directly within `#if` guards or platform partial classes.

### Android — Direct API Access

```csharp
// Inside Platforms/Android/ file — no #if needed
using Android.Widget;
using Android.App;
using Android.Content;

public void ShowNativeToast(string message)
{
    Toast.MakeText(
        Application.Context,
        message,
        ToastLength.Long)!.Show();
}
```

From shared code, use `#if ANDROID`:

```csharp
public void LogDeviceInfo()
{
#if ANDROID
    var build = Android.OS.Build.Model;
    System.Diagnostics.Debug.WriteLine($"Android device: {build}");
#endif
}
```

### iOS — UIKit Access

```csharp
// Inside Platforms/iOS/ file — no #if needed
using UIKit;

public void ShowAlert(string title, string body)
{
    var alert = UIAlertController.Create(title, body, UIAlertControllerStyle.Alert);
    alert.AddAction(UIAlertAction.Create("OK", UIAlertActionStyle.Default, null));
    UIApplication.SharedApplication.KeyWindow!.RootViewController!
        .PresentViewController(alert, animated: true, completionHandler: null);
}
```

### Accessing the Platform Window

```csharp
// Works on all platforms — resolves to native window via IWindow abstraction
var window = IPlatformApplication.Current?.Services.GetService<IWindow>();

#if WINDOWS
if (window?.Handler?.PlatformView is Microsoft.UI.Xaml.Window nativeWindow)
{
    // Use WinUI3 Window APIs
    nativeWindow.Title = "My App";
}
#endif
```

### Accessing Android Activity from Shared Code

When Android-specific APIs require an `Activity` context rather than an application context:

```csharp
#if ANDROID
var activity = (Android.App.Activity)Microsoft.Maui.ApplicationModel
    .Platform.CurrentActivity!;
// Use activity for things like RequestPermissions overrides,
// starting intents, etc.
#endif
```

______________________________________________________________________

## Key Decision Guide

| Decision point                            | Recommendation                                       | Reason                                                   |
| ----------------------------------------- | ---------------------------------------------------- | -------------------------------------------------------- |
| One-liner platform difference             | `#if ANDROID` etc. inline                            | Low overhead, clear intent                               |
| Multi-line or API-heavy platform logic    | Partial class in `Platforms/`                        | Cleaner, no IDE cross-platform warnings                  |
| Reusable platform service                 | Interface (shared) + partial class per platform + DI | Testable, decoupled                                      |
| Cross-platform device capability          | .NET MAUI Essentials                                 | Handles permissions, threading quirks, and platform APIs |
| Platform capability not in Essentials     | `Platforms/` partial class with native API call      | Type-safe, platform-only compilation                     |
| Customizing a native control appearance   | Handler mapper in `MauiProgram.cs`                   | No subclassing, applies globally                         |
| Per-instance native control customization | Custom control with `HandlerChanged` event           | Scoped to that control instance                          |
| Check network before I/O                  | `Connectivity.Current.NetworkAccess`                 | Built-in, no extra dependency                            |
| Store a small secret (token, key)         | `SecureStorage.Default`                              | Encrypted, keychain/keystore backed                      |
| Store user preferences                    | `Preferences.Default`                                | Lightweight, built-in, survives app restart              |
| UI update from background task            | `MainThread.InvokeOnMainThreadAsync`                 | Prevents `InvalidOperationException` on UI thread checks |

______________________________________________________________________

## Key Rules

| Rule                                        | Detail                                                                                                                 |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Essentials is built-in                      | No NuGet package required — part of MAUI workload (`Microsoft.Maui.Essentials`)                                        |
| `Default` / `Current` is the access pattern | Use `Connectivity.Current`, `Geolocation.Default`, `SecureStorage.Default`, etc. — not constructors                    |
| Platforms/ files need no `#if`              | Files under `Platforms/Android/` compile only for Android automatically                                                |
| Partial classes span folders                | The shared `partial class` declaration and platform implementations share one namespace — they compose at compile time |
| Permission check before request             | Always call `CheckStatusAsync` first; re-requesting a denied iOS permission shows nothing                              |
| iOS usage descriptions are mandatory        | Missing `NSXxxUsageDescription` in `Info.plist` crashes the app at runtime, not compile time                           |
| `MainThread` for all UI writes              | Any property set on a `View` from a non-main thread throws; use `InvokeOnMainThreadAsync`                              |
| `SecureStorage` is for small secrets only   | Not a general-purpose store; use `Preferences` for non-sensitive settings                                              |
| Handler mappers apply globally              | An `AppendToMapping` in `MauiProgram.cs` affects every instance of that control type                                   |
| `[SupportedOSPlatform]` is analyzer-only    | Does not substitute for `#if` — use both when calling platform APIs from shared files                                  |
