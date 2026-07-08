# .NET MAUI App Architecture Guide

**Category**: ⭐ Best Practices
**Tags**: .NET MAUI, C#, Architecture, DI, App Lifecycle, MauiProgram, Single Project, Multi-targeting
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

.NET MAUI (Multi-platform App UI) is the evolution of Xamarin.Forms, targeting Android, iOS, macOS (Mac Catalyst), and Windows from a single C# codebase. This guide covers the architectural building blocks every MAUI app shares: project layout, the builder composition root, dependency injection, lifecycle hooks, and the Application class. All examples target .NET 8 / .NET 9.

______________________________________________________________________

## 1. Single-Project Structure

### The Multi-Targeted `.csproj`

A MAUI project targets multiple platform frameworks inside one `.csproj`. The SDK takes care of conditionally including platform-specific assets and entry points.

```xml
<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFrameworks>net9.0-android;net9.0-ios;net9.0-maccatalyst;net9.0-windows10.0.19041.0</TargetFrameworks>

    <!-- Required MAUI property -->
    <UseMaui>true</UseMaui>

    <!-- Opt-in to nullable reference types -->
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>

    <!-- Application metadata -->
    <ApplicationTitle>MyApp</ApplicationTitle>
    <ApplicationId>com.example.myapp</ApplicationId>
    <ApplicationVersion>1</ApplicationVersion>
    <ApplicationDisplayVersion>1.0</ApplicationDisplayVersion>
  </PropertyGroup>

  <!-- Platform-specific items — only compiled for their target -->
  <ItemGroup Condition="$(TargetFramework.Contains('-android'))">
    <AndroidResource Include="Platforms/Android/Resources/**" />
  </ItemGroup>

  <ItemGroup Condition="$(TargetFramework.Contains('-ios'))">
    <BundleResource Include="Platforms/iOS/**/*.plist" />
  </ItemGroup>

</Project>
```

The `TargetFrameworks` property drives everything: build tools, package resolution, and which `Platforms/` subfolder is compiled. Removing a framework from the list removes that platform from the build — no other changes needed.

### `Platforms/` Folder Layout

```
MyApp/
├── Platforms/
│   ├── Android/
│   │   ├── AndroidManifest.xml
│   │   ├── MainActivity.cs        ← platform entry point
│   │   ├── MainApplication.cs
│   │   └── Resources/
│   │       └── values/
│   │           └── colors.xml
│   ├── iOS/
│   │   ├── AppDelegate.cs         ← platform entry point
│   │   ├── Info.plist
│   │   └── Entitlements.plist
│   ├── MacCatalyst/
│   │   ├── AppDelegate.cs
│   │   ├── Info.plist
│   │   └── Entitlements.plist
│   ├── Windows/
│   │   ├── App.xaml               ← WinUI3 entry point
│   │   ├── App.xaml.cs
│   │   └── Package.appxmanifest
│   └── Tizen/
│       ├── Main.cs
│       └── tizen-manifest.xml
├── MauiProgram.cs                 ← composition root (all platforms)
├── App.xaml
├── App.xaml.cs
└── AppShell.xaml
```

Files inside `Platforms/Android/` are only compiled when building for Android. Files at the project root (including `MauiProgram.cs`) compile for every target.

### Conditional Items in the Project File

Use MSBuild conditions when you need platform-specific NuGet packages or build steps:

```xml
<!-- Platform-specific NuGet reference -->
<ItemGroup Condition="$(TargetFramework.Contains('-android'))">
  <PackageReference Include="Xamarin.Google.Billing" Version="6.2.1" />
</ItemGroup>

<!-- Windows-only resource -->
<ItemGroup Condition="$(TargetFramework.Contains('-windows'))">
  <Content Include="Platforms/Windows/Assets/**"
           CopyToOutputDirectory="PreserveNewest" />
</ItemGroup>

<!-- Exclude a file from a specific platform -->
<Compile Remove="Services/BiometricService.android.cs"
         Condition="!$(TargetFramework.Contains('-android'))" />
```

______________________________________________________________________

## 2. `MauiProgram.cs` — The Builder Pattern

`MauiProgram.cs` is the single composition root for all platforms. Platform-specific entry points (e.g., `Platforms/Android/MainActivity.cs`) delegate straight to it.

### Minimal Example

```csharp
using Microsoft.Extensions.Logging;

namespace MyApp;

public static class MauiProgram
{
    public static MauiApp CreateMauiApp()
    {
        var builder = MauiApp.CreateBuilder();

        builder
            .UseMauiApp<App>()
            .ConfigureFonts(fonts =>
            {
                fonts.AddFont("OpenSans-Regular.ttf",    "OpenSansRegular");
                fonts.AddFont("OpenSans-Semibold.ttf",   "OpenSansSemibold");
            });

#if DEBUG
        builder.Logging.AddDebug();
#endif

        return builder.Build();
    }
}
```

`MauiApp.CreateBuilder()` returns a `MauiAppBuilder`. Every fluent call (`UseMauiApp`, `ConfigureFonts`, `ConfigureHandlers`, service registrations) configures the app before `Build()` is called. After `Build()`, the container is sealed and no more registrations are accepted.

### Registering Handlers

Handlers are the MAUI equivalent of renderers — they map cross-platform controls to native views.

```csharp
builder
    .UseMauiApp<App>()
    .ConfigureMauiHandlers(handlers =>
    {
        // Override the default handler for Entry on Android
#if ANDROID
        handlers.AddHandler<Entry, MyCustomEntryHandler>();
#endif
    });
```

### Full Example with DI, Fonts, and Handlers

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
                fonts.AddFont("MaterialIcons-Regular.ttf", "MaterialIcons");
            })
            .ConfigureMauiHandlers(handlers =>
            {
#if ANDROID
                handlers.AddHandler<Shell, MyShellHandler>();
#endif
            });

        // Services
        builder.Services.AddSingleton<ISettingsService, SettingsService>();
        builder.Services.AddTransient<IProductRepository, ProductRepository>();

        // ViewModels
        builder.Services.AddTransient<MainPageViewModel>();
        builder.Services.AddTransient<ProductListViewModel>();

        // Pages — register so DI can inject their ViewModels
        builder.Services.AddTransient<MainPage>();
        builder.Services.AddTransient<ProductListPage>();

#if DEBUG
        builder.Logging.AddDebug();
#endif

        return builder.Build();
    }
}
```

______________________________________________________________________

## 3. Dependency Injection

MAUI uses `Microsoft.Extensions.DependencyInjection` — the same container as ASP.NET Core.

### Lifetime Quick Reference

| Lifetime  | Method         | Created       | Destroyed                 | Use for                                                           |
| --------- | -------------- | ------------- | ------------------------- | ----------------------------------------------------------------- |
| Singleton | `AddSingleton` | First request | App exit                  | App-wide state, services with expensive init (database, settings) |
| Transient | `AddTransient` | Every request | When consumer is disposed | ViewModels, lightweight stateless services                        |
| Scoped    | `AddScoped`    | Per scope     | Scope disposal            | Rarely used in MAUI; meaningful in Blazor Hybrid pages            |

### Registering ViewModels and Pages

```csharp
// In MauiProgram.cs
builder.Services.AddSingleton<NavigationService>();
builder.Services.AddTransient<OrderListViewModel>();
builder.Services.AddTransient<OrderListPage>();
```

### Constructor Injection in a `ContentPage`

```csharp
namespace MyApp.Pages;

public partial class OrderListPage : ContentPage
{
    private readonly OrderListViewModel _viewModel;

    // DI injects the ViewModel automatically when the page is resolved
    public OrderListPage(OrderListViewModel viewModel)
    {
        InitializeComponent();
        _viewModel = viewModel;
        BindingContext = viewModel;
    }
}
```

Navigating with Shell:

```csharp
// Register the route once (e.g., in AppShell.xaml.cs)
Routing.RegisterRoute(nameof(OrderListPage), typeof(OrderListPage));

// Navigate — Shell resolves the page from the DI container
await Shell.Current.GoToAsync(nameof(OrderListPage));
```

For Shell to use the DI container when resolving pages, the pages **must** be registered with `builder.Services`.

### Platform-Specific Service Registration

```csharp
// Register an interface with a platform-specific implementation
#if ANDROID
builder.Services.AddSingleton<IBiometricService, AndroidBiometricService>();
#elif IOS || MACCATALYST
builder.Services.AddSingleton<IBiometricService, AppleBiometricService>();
#elif WINDOWS
builder.Services.AddSingleton<IBiometricService, WindowsBiometricService>();
#endif
```

Alternatively, use the partial class pattern (see Section 6) so platform logic stays in the `Platforms/` folders.

### Accessing the Container at Runtime

Avoid service-locator patterns when possible — prefer constructor injection. When you genuinely need to resolve from a non-DI entry point (e.g., a page factory), use:

```csharp
var service = Handler?.MauiContext?.Services.GetRequiredService<IMyService>();
// Or from anywhere after Build():
var service = Application.Current?.Handler?.MauiContext?.Services
              .GetRequiredService<IMyService>();
```

______________________________________________________________________

## 4. App Lifecycle

### Cross-Platform Lifecycle Events

MAUI surfaces four cross-platform events on `ILifecycleBuilder`:

| Event        | Fires when                                       | Notes                                                             |
| ------------ | ------------------------------------------------ | ----------------------------------------------------------------- |
| `Created`    | App process created                              | Good place for one-time initialization                            |
| `Resumed`    | App enters foreground                            | Fires after `Created` on first launch; fires again after `Paused` |
| `Paused`     | App moves to background                          | Persist transient state here                                      |
| `Stopped`    | App fully stopped (may not fire reliably on iOS) | Cleanup                                                           |
| `Destroying` | App is terminating                               | Best-effort; do not rely on async work completing                 |

### Wiring Lifecycle Handlers in `MauiProgram`

```csharp
builder.ConfigureLifecycleEvents(lifecycle =>
{
#if ANDROID
    lifecycle.AddAndroid(android =>
    {
        android.OnCreate((activity, bundle) =>
            LogLifecycle("Android OnCreate"));

        android.OnResume(activity =>
            LogLifecycle("Android OnResume"));

        android.OnPause(activity =>
            LogLifecycle("Android OnPause"));
    });
#endif

#if IOS || MACCATALYST
    lifecycle.AddIos(ios =>
    {
        ios.WillFinishLaunching((app, options) =>
        {
            LogLifecycle("iOS WillFinishLaunching");
            return true;
        });

        ios.OnActivated(app =>
            LogLifecycle("iOS OnActivated"));

        ios.WillResignActive(app =>
            LogLifecycle("iOS WillResignActive"));
    });
#endif

#if WINDOWS
    lifecycle.AddWindows(windows =>
    {
        windows.OnLaunched((app, args) =>
            LogLifecycle("Windows OnLaunched"));

        windows.OnClosed((window, args) =>
            LogLifecycle("Windows Closed"));
    });
#endif
});

static void LogLifecycle(string msg) =>
    System.Diagnostics.Debug.WriteLine($"[Lifecycle] {msg}");
```

### Cross-Platform Abstraction via `Window` Events

For app-level events that don't need native detail, subscribe to `Window` events in `App.xaml.cs`:

```csharp
public partial class App : Application
{
    public App()
    {
        InitializeComponent();
        MainPage = new AppShell();
    }

    protected override Window CreateWindow(IActivationState? activationState)
    {
        var window = base.CreateWindow(activationState);

        window.Created   += (s, e) => OnWindowCreated();
        window.Resumed   += (s, e) => OnWindowResumed();
        window.Deactivated += (s, e) => OnWindowDeactivated();
        window.Destroying += (s, e) => OnWindowDestroying();

        return window;
    }

    private void OnWindowCreated()   { /* one-time setup */ }
    private void OnWindowResumed()   { /* refresh state  */ }
    private void OnWindowDeactivated() { /* pause timers */ }
    private void OnWindowDestroying() { /* save data     */ }
}
```

### App-Level vs Page-Level Lifecycle

| Concern                                  | Where to handle                                  |
| ---------------------------------------- | ------------------------------------------------ |
| One-time startup initialization          | `MauiProgram.CreateMauiApp` or `App` constructor |
| Respond to app foregrounding (all pages) | `Window.Resumed` or `ILifecycleBuilder`          |
| Save per-page transient state            | `ContentPage.OnDisappearing`                     |
| Load / refresh per-page data             | `ContentPage.OnAppearing`                        |
| Global resource cleanup                  | `Window.Destroying`                              |

```csharp
// Page-level lifecycle — fine-grained, fires on navigation
public partial class OrderListPage : ContentPage
{
    protected override void OnAppearing()
    {
        base.OnAppearing();
        // Page is visible — load/refresh data
        ViewModel.LoadOrdersCommand.Execute(null);
    }

    protected override void OnDisappearing()
    {
        base.OnDisappearing();
        // Page is leaving screen — cancel pending work
        ViewModel.CancelPendingRequests();
    }
}
```

`OnAppearing` and `OnDisappearing` fire on every navigation to/from the page. `Window.Resumed` fires when the entire app returns from background — use the right granularity for each concern.

______________________________________________________________________

## 5. The Application Class

### `App.xaml` and `App.xaml.cs`

`App` is the cross-platform application object, created once per process. It exposes global resources and the main window.

```xml
<!-- App.xaml -->
<?xml version="1.0" encoding="UTF-8" ?>
<Application xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
             xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
             x:Class="MyApp.App">
    <Application.Resources>
        <ResourceDictionary>
            <!-- Merge shared resource dictionaries -->
            <ResourceDictionary.MergedDictionaries>
                <ResourceDictionary Source="Resources/Styles/Colors.xaml" />
                <ResourceDictionary Source="Resources/Styles/Styles.xaml" />
            </ResourceDictionary.MergedDictionaries>
        </ResourceDictionary>
    </Application.Resources>
</Application>
```

```csharp
// App.xaml.cs
namespace MyApp;

public partial class App : Application
{
    public App()
    {
        InitializeComponent();

        // Shell-based navigation — recommended
        MainPage = new AppShell();

        // OR: simple single-page (no Shell)
        // MainPage = new NavigationPage(new MainPage());
    }
}
```

### Shell vs `MainPage` for Navigation

| Approach                             | Use when                                                                        |
| ------------------------------------ | ------------------------------------------------------------------------------- |
| `AppShell` (Shell)                   | App has tabs, flyout, or hierarchical navigation between multiple pages         |
| `new NavigationPage(new MainPage())` | Simple single-stack app, or you are wrapping a page that has its own navigation |
| `new ContentPage(...)` directly      | Single-page tool/utility app with no navigation                                 |

### `Application.Current`

```csharp
// Access the running application instance from anywhere
if (Application.Current?.Resources.TryGetValue("PrimaryColor", out var color) == true)
{
    var primary = (Color)color;
}

// Dispatch UI work from a background thread
Application.Current?.Dispatcher.Dispatch(() =>
{
    StatusLabel.Text = "Updated from background thread";
});
```

Do not access `Application.Current` from a background thread without `Dispatcher.Dispatch` — all UI mutations must happen on the main thread.

### `Application.Resources` — Global Resources

Resources defined in `App.xaml` are available to every page without an explicit `StaticResource` key lookup failure:

```xml
<Application.Resources>
    <ResourceDictionary>
        <Color x:Key="PrimaryColor">#512BD4</Color>
        <Style x:Key="HeadlineLabel" TargetType="Label">
            <Setter Property="FontSize" Value="24" />
            <Setter Property="TextColor" Value="{StaticResource PrimaryColor}" />
        </Style>
    </ResourceDictionary>
</Application.Resources>
```

Usage in any page XAML:

```xml
<Label Text="Hello" Style="{StaticResource HeadlineLabel}" />
```

______________________________________________________________________

## 6. `Platforms/` Folder Convention

### What Each Platform Folder Contains

| Platform       | Key Files                     | Purpose                                                  |
| -------------- | ----------------------------- | -------------------------------------------------------- |
| `Android/`     | `AndroidManifest.xml`         | Permissions, activities, intent filters                  |
|                | `MainActivity.cs`             | Activity entry point; calls `LoadApplication(new App())` |
|                | `MainApplication.cs`          | Application subclass; calls `CreateMauiApp()`            |
|                | `Resources/values/colors.xml` | Status/nav bar colors                                    |
| `iOS/`         | `Info.plist`                  | Bundle ID, permissions strings, supported orientations   |
|                | `AppDelegate.cs`              | App delegate; calls `CreateMauiApp()`                    |
|                | `Entitlements.plist`          | Push notifications, iCloud, etc.                         |
| `MacCatalyst/` | Same as iOS                   | Mac Catalyst shares the iOS SDK                          |
| `Windows/`     | `Package.appxmanifest`        | App identity, capabilities, declarations                 |
|                | `App.xaml` / `App.xaml.cs`    | WinUI 3 app class; creates the MAUI window               |

### Platform Entry Points — How They Connect

```csharp
// Platforms/Android/MainApplication.cs
[Application]
public class MainApplication : MauiApplication
{
    public MainApplication(IntPtr handle, JniHandleOwnership ownership)
        : base(handle, ownership) { }

    protected override MauiApp CreateMauiApp() => MauiProgram.CreateMauiApp();
}

// Platforms/iOS/AppDelegate.cs
[Register("AppDelegate")]
public class AppDelegate : MauiUIApplicationDelegate
{
    protected override MauiApp CreateMauiApp() => MauiProgram.CreateMauiApp();
}
```

Both platform entry points call the same `MauiProgram.CreateMauiApp()` — the composition root runs once on every platform.

### Partial Class Pattern for Platform Code

Use `partial` classes to add platform-specific implementations to a cross-platform type without `#if` preprocessor directives in shared files.

Cross-platform interface and shared partial:

```csharp
// Services/IHapticService.cs  (shared)
public interface IHapticService
{
    void Vibrate(int durationMs);
}

// Services/HapticService.cs  (shared — partial, no platform logic)
public partial class HapticService : IHapticService
{
    public partial void Vibrate(int durationMs);
}
```

Platform implementations — each lives inside the corresponding `Platforms/` folder:

```csharp
// Platforms/Android/HapticService.android.cs
public partial class HapticService
{
    public partial void Vibrate(int durationMs)
    {
        var vibrator = Android.App.Application.Context
            .GetSystemService(Android.Content.Context.VibratorService)
            as Android.OS.Vibrator;
        vibrator?.Vibrate(
            Android.OS.VibrationEffect.CreateOneShot(
                durationMs, Android.OS.VibrationEffect.DefaultAmplitude));
    }
}

// Platforms/iOS/HapticService.ios.cs
public partial class HapticService
{
    public partial void Vibrate(int durationMs)
    {
        UIKit.UIImpactFeedbackGenerator feedback = new(
            UIKit.UIImpactFeedbackStyle.Medium);
        feedback.Prepare();
        feedback.ImpactOccurred();
    }
}
```

Register the shared type in `MauiProgram.cs`:

```csharp
builder.Services.AddSingleton<IHapticService, HapticService>();
```

The compiler includes only the correct partial for each platform target. No `#if` needed in shared code.

______________________________________________________________________

## 7. Key Decision Guide

### Lifetime: Singleton vs Transient

| Situation                                         | Lifetime  | Reason                             |
| ------------------------------------------------- | --------- | ---------------------------------- |
| Database connection / EF Core `DbContext` factory | Singleton | Expensive to create; shared safely |
| App-wide settings / preferences wrapper           | Singleton | Single source of truth             |
| `HttpClient` / typed API client                   | Singleton | Socket exhaustion if transient     |
| ViewModel for a page                              | Transient | Each navigation gets fresh state   |
| Lightweight stateless utility service             | Transient | No shared state, no cost           |
| Scoped (Blazor Hybrid)                            | Scoped    | Per-render-tree component lifetime |

### Lifecycle: App-Level vs Page-Level

| Situation                                    | Use                                     |
| -------------------------------------------- | --------------------------------------- |
| React when app comes back from background    | `Window.Resumed` or `ILifecycleBuilder` |
| Refresh data when a page becomes visible     | `OnAppearing`                           |
| Cancel background tasks when page is hidden  | `OnDisappearing`                        |
| One-time startup logic before any UI         | `MauiProgram.CreateMauiApp()`           |
| Platform-specific startup (e.g., push token) | `ILifecycleBuilder` platform extension  |

### Navigation: Shell vs Manual

| Situation                                           | Approach                                       |
| --------------------------------------------------- | ---------------------------------------------- |
| App has tabs, flyout menu, or multi-level hierarchy | `AppShell` with Shell navigation               |
| Navigate imperatively with query parameters         | `Shell.Current.GoToAsync("route?param=value")` |
| Navigate back                                       | `Shell.Current.GoToAsync("..")`                |
| Simple two-page linear flow (no tabs)               | `Navigation.PushAsync(new SecondPage())`       |
| Modal sheet or dialog                               | `Navigation.PushModalAsync(new ModalPage())`   |

### Composition Root Placement

| What                             | Where                                         |
| -------------------------------- | --------------------------------------------- |
| Service registration             | `MauiProgram.cs` — `builder.Services`         |
| Font registration                | `MauiProgram.cs` — `ConfigureFonts`           |
| Handler overrides                | `MauiProgram.cs` — `ConfigureMauiHandlers`    |
| Lifecycle hooks                  | `MauiProgram.cs` — `ConfigureLifecycleEvents` |
| Global XAML resources            | `App.xaml` — `Application.Resources`          |
| Platform permissions / manifests | `Platforms/<Platform>/`                       |

______________________________________________________________________

## Key Rules

| Rule                                            | Detail                                                                                                 |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `MauiProgram.cs` is the single composition root | All platforms call `CreateMauiApp()` — never put startup logic in platform entry points                |
| Register pages with DI                          | Shell resolves pages from the DI container; unregistered pages are newed up without injection          |
| Use `Shell.Current.GoToAsync()`                 | Never call `Shell.Navigate()` — it does not exist                                                      |
| Partial class over `#if`                        | Keep platform code in `Platforms/` folders using `partial` — do not scatter `#if` through shared files |
| UI on main thread                               | Always marshal UI mutations through `Dispatcher.Dispatch` when coming from a background thread         |
| `OnAppearing` fires on every navigation         | Do not put one-time initialization there — use the constructor or `Window.Created`                     |
| `Application.Current?.Resources`                | Global resources defined in `App.xaml` are available by `StaticResource` key in every page             |
| `{x:Bind}` is UWP/WinUI only                    | MAUI XAML uses `{Binding}` and `{StaticResource}` — `{x:Bind}` is not available                        |
| Scoped lifetime is rarely useful in MAUI        | Use Singleton or Transient; Scoped is designed for Blazor Hybrid render-tree lifetimes                 |
| `AddSingleton<HttpClient>`                      | Prefer `IHttpClientFactory` or a typed singleton to avoid socket exhaustion                            |
