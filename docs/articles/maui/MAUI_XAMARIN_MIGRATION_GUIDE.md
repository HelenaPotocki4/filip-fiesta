# .NET MAUI — Xamarin.Forms Migration Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, Xamarin.Forms, Migration, Upgrade Assistant, Namespace Changes, Breaking Changes
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Xamarin.Forms reached end-of-life in May 2024. .NET MAUI (Multi-platform App UI) is its official successor, shipping as part of .NET 6 and onwards. This guide covers the key differences a Xamarin.Forms developer will encounter during migration: tooling, namespace changes, structural changes to app startup, navigation, and controls.

______________________________________________________________________

## Why Migrate

| Area              | Xamarin.Forms                         | .NET MAUI                                    |
| ----------------- | ------------------------------------- | -------------------------------------------- |
| Runtime           | Mono (separate from .NET)             | Modern .NET (6/7/8/9)                        |
| Project structure | Separate iOS, Android, UWP projects   | Single project, platform folders             |
| Hot Reload        | Limited / unreliable                  | Full XAML and C# Hot Reload                  |
| Essentials        | Separate NuGet (`Xamarin.Essentials`) | Built-in (no extra NuGet)                    |
| Performance       | Mono overhead                         | .NET native performance, trimming, NativeAOT |
| Support           | End-of-life May 2024                  | Actively supported; .NET 8 LTS, .NET 9       |
| .NET features     | Cannot use modern .NET APIs           | Full access to .NET 8/9 APIs                 |

Xamarin.Forms will not receive bug fixes or security patches. Staying on it means accumulating unpatched risk alongside growing incompatibility with updated platform SDKs (iOS, Android).

______________________________________________________________________

## .NET Upgrade Assistant

The Upgrade Assistant automates the mechanical parts of migration — project file restructuring and the bulk of namespace rewrites.

### Install

```bash
dotnet tool install -g upgrade-assistant
```

### Run

```bash
upgrade-assistant upgrade MyApp.sln --targetFramework net9.0
```

For a specific project:

```bash
upgrade-assistant upgrade MyApp/MyApp.csproj --targetFramework net9.0
```

### What the Upgrade Assistant Does

- Converts `.csproj` files from the legacy SDK format to the .NET SDK multi-targeting format
- Merges the iOS, Android (and optionally Windows/macOS) platform projects into a single-project structure with `Platforms/` subfolders
- Updates package references (`Xamarin.Forms` → `Microsoft.Maui.Controls`, etc.)
- Renames many (but not all) namespaces automatically
- Updates `AppDelegate.cs` / `MainActivity.cs` to the MAUI bootstrap pattern

### What the Upgrade Assistant Does NOT Do

- It does not fix all namespace changes — some manual sweeps are required after the tool runs
- It does not rewrite custom renderers to handlers
- It does not resolve all `Device.*` API removals
- It does not resolve XAML xmlns namespace strings (these must be updated manually in XAML files)
- It does not validate that the migrated code compiles — build errors will remain after the run

**Recommended workflow:** run the tool first, commit the result, then fix the remaining build errors and deprecated API usages manually.

______________________________________________________________________

## Namespace Changes

The most common source of compilation errors after migration. Update these throughout `.cs` and `.xaml` files.

### C# Namespaces

| Xamarin.Forms                                     | .NET MAUI                                                                            |
| ------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `Xamarin.Forms`                                   | `Microsoft.Maui.Controls`                                                            |
| `Xamarin.Forms.Core`                              | `Microsoft.Maui.Controls`                                                            |
| `Xamarin.Forms.Xaml`                              | `Microsoft.Maui.Controls.Xaml`                                                       |
| `Xamarin.Forms.Maps`                              | `Microsoft.Maui.Controls.Maps`                                                       |
| `Xamarin.Essentials`                              | `Microsoft.Maui` / `Microsoft.Maui.Devices` / `Microsoft.Maui.Networking` (built-in) |
| `Xamarin.Forms.PlatformConfiguration`             | `Microsoft.Maui.Controls.PlatformConfiguration`                                      |
| `Xamarin.Forms.PlatformConfiguration.iOSSpecific` | `Microsoft.Maui.Controls.PlatformConfiguration.iOSSpecific`                          |

### XAML xmlns

```xml
<!-- Xamarin.Forms -->
<ContentPage xmlns="http://xamarin.com/schemas/2014/forms"
             xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml">

<!-- .NET MAUI -->
<ContentPage xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
             xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml">
```

The XAML xmlns string is one of the most common things the Upgrade Assistant misses — search all `.xaml` files for `xamarin.com/schemas/2014/forms` and replace with the MAUI uri.

______________________________________________________________________

## App Entry Point Changes

### Xamarin.Forms (separate platform projects)

```csharp
// iOS — AppDelegate.cs
[Register("AppDelegate")]
public partial class AppDelegate : global::Xamarin.Forms.Platform.iOS.FormsApplicationDelegate
{
    public override bool FinishedLaunching(UIApplication app, NSDictionary options)
    {
        global::Xamarin.Forms.Forms.Init();
        LoadApplication(new App());
        return base.FinishedLaunching(app, options);
    }
}

// Android — MainActivity.cs
[Activity(Label = "MyApp", MainLauncher = true)]
public class MainActivity : global::Xamarin.Forms.Platform.Android.FormsAppCompatActivity
{
    protected override void OnCreate(Bundle savedInstanceState)
    {
        base.OnCreate(savedInstanceState);
        global::Xamarin.Forms.Forms.Init(this, savedInstanceState);
        LoadApplication(new App());
    }
}
```

### .NET MAUI (single project)

```csharp
// MauiProgram.cs — shared entry point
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

        // Register services
        builder.Services.AddSingleton<IMyService, MyService>();
        builder.Services.AddTransient<MyViewModel>();

        return builder.Build();
    }
}

// Platforms/iOS/AppDelegate.cs — thin bootstrap
[Register("AppDelegate")]
public class AppDelegate : MauiUIApplicationDelegate
{
    protected override MauiApp CreateMauiApp() => MauiProgram.CreateMauiApp();
}

// Platforms/Android/MainActivity.cs — thin bootstrap
[Activity(Theme = "@style/Maui.SplashTheme", MainLauncher = true)]
public class MainActivity : MauiAppCompatActivity { }
```

The builder pattern integrates dependency injection natively. Services registered in `MauiProgram.cs` are available throughout the app via constructor injection.

### App.xaml.cs Changes

```csharp
// Xamarin.Forms
public partial class App : Application
{
    public App()
    {
        InitializeComponent();
        MainPage = new NavigationPage(new MainPage());
    }
}

// .NET MAUI — Shell-based (preferred)
public partial class App : Application
{
    public App()
    {
        InitializeComponent();
        MainPage = new AppShell();
    }
}
```

`InitializeComponent()` is still called in the constructor; the structure is the same. The main change is what `MainPage` is assigned.

______________________________________________________________________

## MainPage and Application.Current.MainPage

`Application.Current.MainPage` **still exists in .NET MAUI** — it was not removed. It is available for reading and setting the root page at runtime, the same as in Xamarin.Forms.

```csharp
// This still works in .NET MAUI
Application.Current!.MainPage = new NavigationPage(new SomePage());
```

Shell is the recommended approach for new apps and migrations because it provides a richer navigation model, but `NavigationPage` + `Application.Current.MainPage` is a valid pattern and will not break.

| Pattern                            | Status in MAUI                                          |
| ---------------------------------- | ------------------------------------------------------- |
| `Application.Current.MainPage`     | Available — not removed; discouraged in favour of Shell |
| `new NavigationPage(new MyPage())` | Available — not removed; Shell is preferred             |
| `new AppShell()` as `MainPage`     | Recommended for new code                                |

______________________________________________________________________

## Navigation Changes

### Xamarin.Forms — Page-based navigation

```csharp
// Push a new page
await Navigation.PushAsync(new DetailPage());

// Push modally
await Navigation.PushModalAsync(new LoginPage());

// Pop
await Navigation.PopAsync();

// Navigate to root
await Navigation.PopToRootAsync();
```

Pages owned their own navigation stack. Deep links required manual construction.

### .NET MAUI — Shell navigation (preferred)

```csharp
// AppShell.xaml — declare routes in XAML
<Shell xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
       xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
       xmlns:views="clr-namespace:MyApp.Views"
       x:Class="MyApp.AppShell">

    <ShellContent Title="Home"
                  ContentTemplate="{DataTemplate views:HomePage}"
                  Route="home" />
</Shell>

// AppShell.xaml.cs — register non-XAML routes
public partial class AppShell : Shell
{
    public AppShell()
    {
        InitializeComponent();
        Routing.RegisterRoute("detail", typeof(DetailPage));
        Routing.RegisterRoute("settings", typeof(SettingsPage));
    }
}

// Navigation in code
await Shell.Current.GoToAsync("detail");

// With query parameters
await Shell.Current.GoToAsync($"detail?id={item.Id}");

// Absolute route (replace the navigation stack)
await Shell.Current.GoToAsync("//home");

// Go back
await Shell.Current.GoToAsync("..");
```

### Receiving query parameters

```csharp
[QueryProperty(nameof(ItemId), "id")]
public partial class DetailPage : ContentPage
{
    private string _itemId;
    public string ItemId
    {
        get => _itemId;
        set
        {
            _itemId = value;
            LoadItem(value);
        }
    }
}
```

### Critical: `Shell.Navigate()` does NOT exist

A common mistake is calling `Shell.Navigate()` — this method does not exist in MAUI. The correct API is always `Shell.Current.GoToAsync()`.

```csharp
// WRONG — does not compile
Shell.Navigate("detail");

// CORRECT
await Shell.Current.GoToAsync("detail");
```

`Navigation.PushAsync` still works on a `NavigationPage` — it is not removed. Shell simply replaces that pattern for most scenarios.

______________________________________________________________________

## Device API Changes

The static `Device` class has been split into purpose-specific APIs. Most `Device.*` members were removed (not just deprecated).

| Xamarin.Forms                               | .NET MAUI                                                 | Notes                    |
| ------------------------------------------- | --------------------------------------------------------- | ------------------------ |
| `Device.BeginInvokeOnMainThread(action)`    | `MainThread.BeginInvokeOnMainThread(action)`              | Fire-and-forget          |
| `Device.InvokeOnMainThreadAsync(func)`      | `MainThread.InvokeOnMainThreadAsync(func)`                | Awaitable                |
| `Device.RuntimePlatform`                    | `DeviceInfo.Current.Platform`                             | Returns `DevicePlatform` |
| `Device.RuntimePlatform == Device.iOS`      | `DeviceInfo.Current.Platform == DevicePlatform.iOS`       |                          |
| `Device.RuntimePlatform == Device.Android`  | `DeviceInfo.Current.Platform == DevicePlatform.Android`   |                          |
| `Device.Idiom`                              | `DeviceInfo.Current.Idiom`                                | Returns `DeviceIdiom`    |
| `Device.GetNamedSize(NamedSize.Large, ...)` | Use numeric font sizes or `Application.Current.Resources` | `NamedSize` is removed   |
| `Device.OpenUri(uri)`                       | `Launcher.Default.OpenAsync(uri)`                         |                          |

### Examples

```csharp
// Xamarin.Forms
Device.BeginInvokeOnMainThread(() => label.Text = "updated");

// .NET MAUI
MainThread.BeginInvokeOnMainThread(() => label.Text = "updated");

// ---

// Xamarin.Forms
if (Device.RuntimePlatform == Device.iOS)
    entry.HeightRequest = 44;

// .NET MAUI
if (DeviceInfo.Current.Platform == DevicePlatform.iOS)
    entry.HeightRequest = 44;

// ---

// Xamarin.Forms
var fontSize = Device.GetNamedSize(NamedSize.Large, typeof(Label));

// .NET MAUI — use a numeric value or a resource
label.FontSize = 20;
// or in XAML: FontSize="Large" still resolves via the MAUI theme system
```

______________________________________________________________________

## Layout and Control Changes

Most Xamarin.Forms controls still exist in MAUI, but several have been superseded or renamed.

### Layout Changes

| Xamarin.Forms              | .NET MAUI               | Notes                                                             |
| -------------------------- | ----------------------- | ----------------------------------------------------------------- |
| `StackLayout` (vertical)   | `VerticalStackLayout`   | `StackLayout` still exists but `VerticalStackLayout` is preferred |
| `StackLayout` (horizontal) | `HorizontalStackLayout` | No `Orientation` property needed                                  |
| `AbsoluteLayout`           | `AbsoluteLayout`        | Unchanged                                                         |
| `Grid`                     | `Grid`                  | Unchanged                                                         |
| `FlexLayout`               | `FlexLayout`            | Unchanged                                                         |
| `RelativeLayout`           | Removed                 | Use `Grid` or `AbsoluteLayout`                                    |

```xaml
<!-- Xamarin.Forms -->
<StackLayout Orientation="Vertical" Spacing="8">
    <Label Text="Hello" />
    <Button Text="Click" />
</StackLayout>

<!-- .NET MAUI (preferred) -->
<VerticalStackLayout Spacing="8">
    <Label Text="Hello" />
    <Button Text="Click" />
</VerticalStackLayout>
```

### Control Changes

| Xamarin.Forms      | .NET MAUI                        | Notes                                                                      |
| ------------------ | -------------------------------- | -------------------------------------------------------------------------- |
| `Frame`            | `Border`                         | `Frame` still exists but is deprecated; `Border` is the modern replacement |
| `MasterDetailPage` | `FlyoutPage`                     | Renamed; same concept. Shell flyout is preferred for new code              |
| `TabbedPage`       | `TabbedPage` (still exists)      | Shell `TabBar`/`Tab` preferred                                             |
| `ListView`         | `CollectionView`                 | `ListView` still exists; `CollectionView` is the preferred replacement     |
| `ViewCell`         | Not needed with `CollectionView` | Use `DataTemplate` directly in `CollectionView.ItemTemplate`               |
| `TableView`        | `TableView` (still exists)       | No replacement; minor API changes                                          |

### Frame → Border

```xaml
<!-- Xamarin.Forms -->
<Frame BackgroundColor="White"
       CornerRadius="8"
       HasShadow="True"
       Padding="12">
    <Label Text="Content" />
</Frame>

<!-- .NET MAUI -->
<Border BackgroundColor="White"
        StrokeShape="RoundRectangle 8"
        Padding="12">
    <Border.Shadow>
        <Shadow Brush="Black" Offset="4,4" Radius="8" Opacity="0.2" />
    </Border.Shadow>
    <Label Text="Content" />
</Border>
```

### ListView → CollectionView

```xaml
<!-- Xamarin.Forms -->
<ListView ItemsSource="{Binding Items}">
    <ListView.ItemTemplate>
        <DataTemplate>
            <ViewCell>
                <Label Text="{Binding Name}" Margin="16,8" />
            </ViewCell>
        </DataTemplate>
    </ListView.ItemTemplate>
</ListView>

<!-- .NET MAUI (preferred) -->
<CollectionView ItemsSource="{Binding Items}">
    <CollectionView.ItemTemplate>
        <DataTemplate>
            <!-- No ViewCell wrapper needed -->
            <Label Text="{Binding Name}" Margin="16,8" />
        </DataTemplate>
    </CollectionView.ItemTemplate>
</CollectionView>
```

______________________________________________________________________

## Custom Renderers → Handlers

This is the most significant architectural change for apps with custom UI.

### Xamarin.Forms — Custom Renderer

```csharp
// Shared project
public class RoundedEntry : Entry { }

// iOS renderer
[assembly: ExportRenderer(typeof(RoundedEntry), typeof(RoundedEntryRenderer))]
namespace MyApp.iOS
{
    public class RoundedEntryRenderer : EntryRenderer
    {
        protected override void OnElementChanged(ElementChangedEventArgs<Entry> e)
        {
            base.OnElementChanged(e);
            if (Control != null)
            {
                Control.Layer.CornerRadius = 8;
                Control.Layer.BorderWidth = 1;
            }
        }
    }
}
```

### .NET MAUI — Handler

```csharp
// Shared project — virtual view
public class RoundedEntry : Entry { }

// MauiProgram.cs — register the handler
builder.ConfigureMauiHandlers(handlers =>
{
    handlers.AddHandler<RoundedEntry, RoundedEntryHandler>();
});

// Platforms/iOS/RoundedEntryHandler.cs
public class RoundedEntryHandler : EntryHandler
{
    protected override void ConnectHandler(MauiTextField platformView)
    {
        base.ConnectHandler(platformView);
        platformView.Layer.CornerRadius = 8;
        platformView.Layer.BorderWidth = 1;
    }
}
```

### Handler Mapper Pattern

For modifying behaviour on an existing built-in control without subclassing:

```csharp
// MauiProgram.cs
builder.ConfigureMauiHandlers(handlers =>
{
    EntryHandler.Mapper.AppendToMapping("MyCustomization", (handler, view) =>
    {
#if IOS
        handler.PlatformView.Layer.CornerRadius = 8;
#endif
    });
});
```

### Compatibility Shim

If you cannot immediately rewrite all renderers, the compatibility package allows old renderer-style code to run in MAUI:

```xml
<!-- MyApp.csproj -->
<PackageReference Include="Microsoft.Maui.Controls.Compatibility" Version="..." />
```

```csharp
// MauiProgram.cs
builder.UseMauiApp<App>()
       .UseMauiCompatibility();  // enables old renderer resolution
```

Use the shim as a short-term bridge — handlers are more performant and composable.

______________________________________________________________________

## Essentials Migration

Xamarin.Essentials was a separate NuGet package (`Xamarin.Essentials`). In .NET MAUI, all Essentials APIs are built in — no extra NuGet package is required.

### NuGet Change

```xml
<!-- Xamarin.Forms — explicit package required -->
<PackageReference Include="Xamarin.Essentials" Version="1.7.x" />

<!-- .NET MAUI — remove this line; APIs are in Microsoft.Maui -->
```

### API Pattern Changes

The static-access pattern changed in several areas. Xamarin.Essentials used flat static classes; MAUI introduces `Default` singleton instances.

| Xamarin.Essentials                        | .NET MAUI                                         |
| ----------------------------------------- | ------------------------------------------------- |
| `Connectivity.NetworkAccess`              | `Connectivity.Current.NetworkAccess`              |
| `Connectivity.ConnectionProfiles`         | `Connectivity.Current.ConnectionProfiles`         |
| `SecureStorage.SetAsync(key, value)`      | `SecureStorage.Default.SetAsync(key, value)`      |
| `SecureStorage.GetAsync(key)`             | `SecureStorage.Default.GetAsync(key)`             |
| `Preferences.Set(key, value)`             | `Preferences.Default.Set(key, value)`             |
| `Preferences.Get(key, default)`           | `Preferences.Default.Get(key, default)`           |
| `Clipboard.SetTextAsync(text)`            | `Clipboard.Default.SetTextAsync(text)`            |
| `Battery.ChargeLevel`                     | `Battery.Default.ChargeLevel`                     |
| `Geolocation.GetLastKnownLocationAsync()` | `Geolocation.Default.GetLastKnownLocationAsync()` |
| `Vibration.Vibrate()`                     | `Vibration.Default.Vibrate()`                     |

The `Default` pattern also enables testability — you can inject `IConnectivity`, `ISecureStorage`, etc. via DI rather than calling statics.

```csharp
// .NET MAUI — testable via DI
public class NetworkService
{
    private readonly IConnectivity _connectivity;

    public NetworkService(IConnectivity connectivity)
    {
        _connectivity = connectivity;
    }

    public bool IsOnline =>
        _connectivity.NetworkAccess == NetworkAccess.Internet;
}

// MauiProgram.cs — register the platform implementation
builder.Services.AddSingleton<IConnectivity>(Connectivity.Current);
builder.Services.AddSingleton<NetworkService>();
```

______________________________________________________________________

## Key Migration Checklist

Work through these steps in order to avoid compounding errors:

1. **Run Upgrade Assistant** — `upgrade-assistant upgrade MyApp.sln --targetFramework net9.0`; commit the output before touching anything manually.

1. **Fix project structure** — verify the single-project layout with `Platforms/` folders; confirm `MauiProgram.cs` exists and is wired correctly.

1. **Update namespaces** — sweep all `.cs` and `.xaml` files; replace `Xamarin.Forms` → `Microsoft.Maui.Controls`, update XAML xmlns strings, remove `Xamarin.Essentials` package references.

1. **Update App and MauiProgram** — confirm `CreateMauiApp()` builder is complete; move service registrations and font registrations in.

1. **Migrate app startup** — update `App.xaml.cs` `MainPage` assignment; decide between Shell or `NavigationPage` pattern before continuing.

1. **Migrate navigation to Shell** (if using Shell) — create `AppShell.xaml`, register routes with `Routing.RegisterRoute`, replace `Navigation.PushAsync` calls with `Shell.Current.GoToAsync`.

1. **Replace deprecated controls** — `Frame` → `Border`, `StackLayout` → `VerticalStackLayout`/`HorizontalStackLayout`, `MasterDetailPage` → `FlyoutPage` or Shell flyout, `ListView` → `CollectionView` where practical.

1. **Replace Device APIs** — `Device.BeginInvokeOnMainThread` → `MainThread.BeginInvokeOnMainThread`, `Device.RuntimePlatform` → `DeviceInfo.Current.Platform`, remove all `Device.GetNamedSize` calls.

1. **Migrate custom renderers** — rewrite as handlers, or add `Microsoft.Maui.Controls.Compatibility` as a shim and schedule rewrites for the next iteration.

1. **Update Essentials call sites** — add `.Current` or `.Default` where required; switch to injected interfaces in new code.

1. **Test on all target platforms** — iOS, Android, and (if applicable) Windows/macOS. Renderer/handler behaviour can differ per platform; test on real devices or simulators, not only the emulator.

______________________________________________________________________

## Key Rules

| Rule                                         | Detail                                                                     |
| -------------------------------------------- | -------------------------------------------------------------------------- |
| `Application.Current.MainPage` still exists  | Not removed — discouraged in favour of Shell but functional                |
| `Navigation.PushAsync` still exists          | Works on a `NavigationPage`; Shell replaces it for most scenarios          |
| `Shell.Navigate()` does not exist            | Only `Shell.Current.GoToAsync()` — no `Navigate` method                    |
| Upgrade Assistant leaves work behind         | Run it first; expect build errors to remain; fix manually after            |
| XAML xmlns must be updated manually          | Tool often misses the xmlns string; search all `.xaml` files               |
| `Device.*` APIs removed, not just deprecated | Most `Device.*` calls will not compile in MAUI — replace them all          |
| Essentials is built-in                       | Remove `Xamarin.Essentials` NuGet; update to `.Current`/`.Default` pattern |
| `Frame` is deprecated, not removed           | Code compiles; switch to `Border` in new and migrated views                |
| Renderers still compile via compat shim      | Add `Microsoft.Maui.Controls.Compatibility` as a bridge if needed          |
| `RelativeLayout` removed                     | Replace with `Grid` or `AbsoluteLayout`                                    |
