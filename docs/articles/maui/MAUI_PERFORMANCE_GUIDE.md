# .NET MAUI Performance Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, Performance, Compiled Bindings, x:DataType, CollectionView, Startup, Trimming, Hot Reload, Layout Optimization
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

This guide covers two distinct concerns that both affect how fast your MAUI app feels:

- **Runtime performance** — how quickly the app renders, responds, and scrolls when in the hands of a user.
- **Developer iteration speed** — how quickly you can see the result of a change during active development, primarily through XAML Hot Reload and .NET Hot Reload.

Both matter. A beautifully optimised release build that takes 45 seconds to iterate on slows down the quality of every decision made during development. The sections below address each concern and call out which category they belong to.

Target: .NET 8 / .NET 9. Where behavior differs between versions, the version is noted.

______________________________________________________________________

## Compiled Bindings (`x:DataType`)

**Concern: Runtime performance**

By default, MAUI data bindings are reflection-based: at runtime the binding engine walks property names as strings, discovers `INotifyPropertyChanged`, and invokes getters and setters via reflection. This works but has two costs:

1. Reflection calls are significantly slower than compiled IL, most visible in `CollectionView` item templates that bind many properties per row.
1. Binding path errors (typos, removed properties) are silent runtime failures — you see blank fields instead of a build error.

Compiled bindings replace the reflection path with source-generated IL. The binding expression is resolved at compile time, producing a typed delegate. The result is faster binding evaluation and binding errors that surface as compiler errors instead of blank UI.

### Enabling compiled bindings

Add `x:DataType` to the page, `ContentView`, or `DataTemplate` root element. The value must be the fully qualified type (or use `xmlns` prefix):

```xml
<!-- Before: no x:DataType — reflection-based -->
<ContentPage xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
             xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
             x:Class="MyApp.Views.ProductPage">
    <Label Text="{Binding Name}" />
    <Label Text="{Binding Price}" />
</ContentPage>
```

```xml
<!-- After: x:DataType — compiled bindings, errors at build time -->
<ContentPage xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
             xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
             xmlns:vm="clr-namespace:MyApp.ViewModels"
             x:Class="MyApp.Views.ProductPage"
             x:DataType="vm:ProductViewModel">
    <Label Text="{Binding Name}" />   <!-- compile error if 'Name' doesn't exist -->
    <Label Text="{Binding Price}" />
</ContentPage>
```

### Compiled bindings in `DataTemplate`

This is where the performance difference is most significant. Every cell in a `CollectionView` binds multiple properties; compiled bindings reduce the per-bind overhead on every scroll frame.

```xml
<CollectionView ItemsSource="{Binding Products}">
    <CollectionView.ItemTemplate>
        <DataTemplate x:DataType="model:Product">
            <Grid Padding="8">
                <Grid.ColumnDefinitions>
                    <ColumnDefinition Width="*" />
                    <ColumnDefinition Width="Auto" />
                </Grid.ColumnDefinitions>
                <Label Text="{Binding Name}" Grid.Column="0" />
                <Label Text="{Binding Price, StringFormat='{0:C}'}" Grid.Column="1" />
            </Grid>
        </DataTemplate>
    </CollectionView.ItemTemplate>
</CollectionView>
```

`x:DataType` on the `DataTemplate` applies to the template's binding context — the item type — not the page's binding context.

### Enabling the source generator (`.csproj`)

Compiled bindings use the XAML source generator, enabled by default in .NET 8+. If you are upgrading an older project, verify the project file contains:

```xml
<PropertyGroup>
    <MauiEnableXamlCBindingWithSourceGen>true</MauiEnableXamlCBindingWithSourceGen>
</PropertyGroup>
```

This flag is `true` by default in new .NET 8 / .NET 9 MAUI projects.

______________________________________________________________________

## CollectionView Performance

**Concern: Runtime performance**

`CollectionView` is the recommended control for scrollable lists in MAUI. It replaces `ListView` and does not have the same legacy cell abstraction overhead.

### Cell recycling

`CollectionView` uses `RecycleElement` recycling strategy by default: cells that scroll off-screen are reused for incoming items by rebinding their `BindingContext`, not by creating new views. This is the correct behavior and requires no configuration. Avoid forcing `RecreateElement` unless you have a specific reason.

### Keep item templates lightweight

The item template is instantiated once per recycled cell (not once per item), but binding still runs per item. Avoid:

- Nested `StackLayout` inside `Grid` inside another `StackLayout` — see Layout Anti-patterns section.
- `DataTrigger` on every cell — each trigger adds observers.
- `Image` controls that load from URL inside a template without caching — each scroll cycle may re-fetch.

### Use `EmptyView` instead of visibility toggles

```xml
<!-- Avoid: toggling visibility on an overlay label from the ViewModel -->
<Label Text="No items found"
       IsVisible="{Binding IsEmpty}" />
<CollectionView ItemsSource="{Binding Items}" />

<!-- Prefer: EmptyView is built into CollectionView -->
<CollectionView ItemsSource="{Binding Items}">
    <CollectionView.EmptyView>
        <Label Text="No items found" HorizontalOptions="Center" />
    </CollectionView.EmptyView>
</CollectionView>
```

### Avoid `ObservableCollection<T>.Add` in a loop

Each `.Add` call raises `CollectionChanged` and triggers a layout pass. For bulk inserts, replace the collection or use a range extension:

```csharp
// Slow — N CollectionChanged notifications
foreach (var item in newItems)
    Items.Add(item);

// Fast — one CollectionChanged notification (using CommunityToolkit.Mvvm or custom)
Items = new ObservableCollection<Product>(newItems);

// Or replace the collection entirely (single notification, no extra package needed)
Items = new ObservableCollection<Product>(newItems);
```

`ObservableRangeCollection<T>` (with `AddRange`/`ReplaceRange`) is available in `CommunityToolkit.Maui` — not in `CommunityToolkit.Mvvm`. If you only have `CommunityToolkit.Mvvm`, replacing the collection reference is the equivalent no-package approach.

### `CollectionView` vs `ListView`

| Concern                     | `CollectionView`             | `ListView`                        |
| --------------------------- | ---------------------------- | --------------------------------- |
| Cell abstraction overhead   | None                         | `ViewCell` wrapper adds overhead  |
| Pull-to-refresh             | `RefreshView` wrapper        | Built-in `IsPullToRefreshEnabled` |
| Grouping                    | Supported                    | Supported                         |
| Selection                   | Multi-select supported       | Single-select only (default)      |
| Header/footer inside scroll | `Header`/`Footer` properties | Supported                         |
| Recommendation              | Prefer for all new code      | Legacy — avoid in new projects    |

______________________________________________________________________

## Avoid Layout Anti-patterns

**Concern: Runtime performance**

MAUI layouts measure and arrange their children. Nesting layouts multiplies the number of measure passes, which becomes visible as dropped frames during scrolling or page transitions.

### Nested stacks vs `Grid`

```xml
<!-- Anti-pattern: VerticalStackLayout → Grid → VerticalStackLayout
     triggers three measure passes for the inner stack -->
<VerticalStackLayout>
    <Grid>
        <VerticalStackLayout Grid.Column="0">
            <Label Text="Name" />
            <Label Text="Description" />
        </VerticalStackLayout>
    </Grid>
</VerticalStackLayout>

<!-- Preferred: single Grid with explicit row/column definitions -->
<Grid RowDefinitions="Auto,Auto" ColumnDefinitions="*">
    <Label Text="Name" Grid.Row="0" />
    <Label Text="Description" Grid.Row="1" />
</Grid>
```

### Layout performance ranking

| Layout                                          | Speed    | Notes                                                  |
| ----------------------------------------------- | -------- | ------------------------------------------------------ |
| `AbsoluteLayout`                                | Fastest  | No automatic sizing; you set exact positions and sizes |
| `Grid`                                          | Fast     | One measure pass when rows/columns are fixed sizes     |
| `HorizontalStackLayout` / `VerticalStackLayout` | Good     | Fast for simple linear lists                           |
| `FlexLayout`                                    | Moderate | Additional flex-constraint pass                        |
| Deeply nested any layout                        | Slow     | Each nesting layer adds measure passes                 |

### `StackLayout` spacing

`HorizontalStackLayout`, `VerticalStackLayout`, and `StackLayout` all default to `Spacing` of 0 in .NET MAUI. (The 6-pixel default was a Xamarin.Forms behavior that was not carried forward.) No explicit `Spacing="0"` is needed.

### Minimize layout-triggering view changes

Avoid changing `IsVisible`, `WidthRequest`, `HeightRequest`, or `Margin` at high frequency. Each change invalidates the layout and triggers a full measure/arrange cycle for the affected subtree. For animations, prefer `TranslationX`/`TranslationY`/`Scale`/`Opacity` — these run on the native compositor and bypass layout.

______________________________________________________________________

## Startup Performance

**Concern: Runtime performance**

Cold start time is the first impression of your app. Slow startup is often caused by work done too early, not by the size of the app.

### Defer work out of the critical path

```csharp
// MauiProgram.cs — keep this lean
public static MauiApp CreateMauiApp()
{
    var builder = MauiApp.CreateBuilder();
    builder
        .UseMauiApp<App>()
        .ConfigureFonts(fonts =>
        {
            fonts.AddFont("OpenSans-Regular.ttf", "OpenSansRegular");
        });

    // Register services — but do NOT resolve or initialize them here
    builder.Services.AddSingleton<IProductRepository, ProductRepository>();
    builder.Services.AddTransient<ProductViewModel>();

    return builder.Build();
}

// App.xaml.cs — do NOT load data or connect to databases here
public partial class App : Application
{
    public App(IServiceProvider services)
    {
        InitializeComponent();
        MainPage = new AppShell();
        // No heavy initialization here
    }
}
```

Defer database migrations, cache warm-up, and first-network calls to the first page's `OnAppearing` or a splash-screen ViewModel. See also the OnAppearing Anti-patterns section.

### Platform-specific AOT and trimming flags

Add these to the `<PropertyGroup>` in your `.csproj` for Release builds:

```xml
<PropertyGroup Condition="'$(Configuration)' == 'Release'">
    <!-- Trim unused code — reduces binary size and load time -->
    <PublishTrimmed>true</PublishTrimmed>

    <!-- Android: AOT compilation — eliminates JIT startup delay -->
    <RunAOTCompilation>true</RunAOTCompilation>

    <!-- iOS / macOS: NativeAOT — full ahead-of-time compilation (.NET 8+) -->
    <!-- <PublishAot>true</PublishAot> -->
</PropertyGroup>
```

**NativeAOT notes:**

- iOS/macOS: available in .NET 8+. `<PublishAot>true</PublishAot>` produces a fully native binary with no JIT overhead.
- Android: NativeAOT is available in .NET 9. `<RunAOTCompilation>true</RunAOTCompilation>` is the Android-specific property for .NET 8; in .NET 9 `<PublishAot>` is also supported on Android.
- `<PublishTrimmed>true</PublishTrimmed>` is required when using NativeAOT.

### Verify tooling with `dotnet-maui-check`

Corrupted workloads, missing SDK components, or stale emulator configurations cause slow builds that look like app performance issues. Run:

```bash
dotnet tool install -g Redth.Net.Maui.Check
dotnet maui-check
```

______________________________________________________________________

## Image Handling

**Concern: Runtime performance**

Images are a common source of memory pressure and janky scroll performance.

### Match image dimensions to display size

A 2000×2000 PNG decoded into a control that displays it at 80×80 dp allocates ~15 MB of texture memory per image. Resize images to (approximately) their display size before bundling them in the app. Use density suffixes (`@2x`, `@3x`) for platform-specific assets, or use MAUI's centralized `Resources/Images/` folder which handles resizing via the build system.

### SVG and vector images

Prefer `.svg` files in `Resources/Images/` for icons and simple graphics. MAUI's build system rasterizes SVGs at the correct density for each platform at build time — one source file, optimal size on every device.

```xml
<!-- In the .csproj, SVGs placed in Resources/Images/ are auto-included -->
<MauiImage Include="Resources\Images\logo.svg" BaseSize="128,128" />
```

### URL images and caching

`Image.Source` with a `UriImageSource` uses the platform's HTTP client and provides basic caching. For apps with many remote images in lists, consider `FFImageLoading.Maui` or `Comet`'s built-in image pipeline, which provides:

- Memory and disk LRU caches shared across the app.
- Placeholder and error images.
- Image transformations (crop, round corners) applied once and cached.

```xml
<!-- FFImageLoading.Maui example -->
<ffimageloading:CachedImage Source="{Binding ThumbnailUrl}"
                             DownsampleToViewSize="True"
                             LoadingPlaceholder="placeholder.png"
                             ErrorPlaceholder="error.png" />
```

### Avoid re-assigning `Image.Source` unnecessarily

Each assignment to `Image.Source` triggers a new load/decode cycle. Guard assignments in bindings — use compiled bindings (see above) and avoid re-assigning the same URL value repeatedly in update loops.

______________________________________________________________________

## OnAppearing Anti-patterns

**Concern: Runtime performance**

`OnAppearing` fires every time a page becomes visible: on first load, on return from a pushed page, and on tab switch. Unconditional data loading in `OnAppearing` causes:

- Visible flicker as content reloads over already-loaded data.
- Redundant network or database calls.
- Race conditions when navigating quickly.

### Pattern: load once, refresh on intent

```csharp
public partial class ProductListPage : ContentPage
{
    private readonly ProductViewModel _vm;

    public ProductListPage(ProductViewModel vm)
    {
        InitializeComponent();
        _vm = vm;
        BindingContext = vm;
    }

    protected override async void OnAppearing()
    {
        base.OnAppearing();

        // Only load if not already loaded
        if (!_vm.IsLoaded)
        {
            await _vm.LoadAsync();
        }
    }
}
```

```csharp
// ProductViewModel.cs
public partial class ProductViewModel : ObservableObject
{
    [ObservableProperty] private bool _isLoaded;
    [ObservableProperty] private ObservableCollection<Product> _products = [];

    public async Task LoadAsync()
    {
        // Runs the fetch on a background thread
        var items = await Task.Run(() => _repository.GetProductsAsync());

        // Return to the UI thread to update the observable collection
        Products = new ObservableCollection<Product>(items);
        IsLoaded = true;
    }
}
```

### Do not block the UI thread in `OnAppearing`

```csharp
// Wrong — awaiting on the UI thread, blocks rendering until complete
protected override async void OnAppearing()
{
    base.OnAppearing();
    var data = await _service.GetDataAsync(); // blocks layout during load
    Items = data;
}

// Better — use Task.Run for CPU-bound work, or ensure the service itself
// returns quickly and defers I/O to a background thread
protected override void OnAppearing()
{
    base.OnAppearing();
    if (!_vm.IsLoaded)
        _ = _vm.LoadAsync(); // fire-and-forget; ViewModel updates via INotifyPropertyChanged
}
```

______________________________________________________________________

## Hot Reload (Developer Workflow)

**Concern: Developer iteration speed**

MAUI ships with two distinct Hot Reload mechanisms. They are complementary and both active during a debug session.

### XAML Hot Reload

Changes to `.xaml` files are pushed to the running app without recompiling. The page is re-rendered with the updated markup in place.

- Works on device, emulator, and simulator.
- Triggered automatically on save (`Ctrl+S` in Visual Studio) or via the Hot Reload toolbar button.
- No app restart required.
- Changes to `App.xaml` (global resources) are also reflected.

**Limitations:**

- Adding new XAML files requires a full recompile.
- Adding new `xmlns` namespace declarations requires a full recompile.
- Changes to `x:Class` codebehind (C# in the `.xaml.cs` file) are not picked up by XAML Hot Reload — use .NET Hot Reload for those.

### .NET Hot Reload

Changes to C# source files are applied to the running process without a full restart.

- Supported changes: method body edits, adding methods to existing types.
- Unsupported: adding new types, adding new fields or properties to existing types, changing method signatures.
- Triggered on save or via the Hot Reload toolbar button in Visual Studio or `dotnet watch`.

```csharp
// The [HotReload] attribute can be applied to a class to hint to the runtime
// that it participates in Hot Reload. Usually not required — .NET handles this
// automatically for most types.
[System.Runtime.CompilerServices.CreateNewOnMetadataUpdate]
public partial class ProductViewModel : ObservableObject
{
    // Tells the runtime to create a new instance when metadata changes,
    // useful when the ViewModel is a singleton and you want the
    // updated code path exercised immediately.
}
```

### Triggering Hot Reload

| Action                                         | Effect                                     |
| ---------------------------------------------- | ------------------------------------------ |
| Save a `.xaml` file (`Ctrl+S`)                 | XAML Hot Reload — re-renders the page      |
| Save a `.cs` file (`Ctrl+S`)                   | .NET Hot Reload — patches method bodies    |
| Click the Hot Reload toolbar button            | Forces Hot Reload for all pending changes  |
| Hot Reload toolbar → "Hot Reload on File Save" | Enables/disables automatic trigger on save |

### When Hot Reload stops responding

1. Check the Hot Reload output pane for unsupported-change warnings.
1. If a `.cs` change is unsupported, a yellow banner appears in Visual Studio — you must restart the app.
1. XAML Hot Reload can stall if the running page is in a state the new markup cannot reconcile (for example, a removed binding target). Restart the app and navigate to the page again.
1. If XAML Hot Reload silently stops working with no error, stop the debugger, run `dotnet workload restore`, and redeploy.

______________________________________________________________________

## Build Configuration Tips

**Concern: Both runtime performance and developer iteration speed**

### Debug vs Release differences

| Setting               | Debug                      | Release                             |
| --------------------- | -------------------------- | ----------------------------------- |
| Trimming              | Off                        | On (when `<PublishTrimmed>true`)    |
| AOT (Android)         | Off (interpreter)          | On (when `<RunAOTCompilation>true`) |
| NativeAOT (iOS/macOS) | Off                        | On (when `<PublishAot>true`)        |
| Compiled bindings     | On (source gen still runs) | On                                  |
| XAML Hot Reload       | On                         | Off                                 |
| .NET Hot Reload       | On                         | Off                                 |
| Optimizations         | Off                        | On                                  |

Always profile and benchmark on a Release build with the same flags you use for distribution. Debug builds include the interpreter, which inflates startup and method-dispatch costs artificially.

### Finding trimming issues early

Enable the trim analyzer in Debug builds to surface `RequiresUnreferencedCode` warnings before you hit them in production:

```xml
<PropertyGroup>
    <EnableTrimAnalyzer>true</EnableTrimAnalyzer>
</PropertyGroup>
```

Trim warnings that are not addressed will become runtime failures when `<PublishTrimmed>true</PublishTrimmed>` is active. Common sources: reflection-heavy serialization (use source generators), dynamic type loading, and some dependency injection patterns.

### Trim-safe serialization

```csharp
// Anti-pattern: Newtonsoft.Json uses reflection — fails under trimming
var json = JsonConvert.SerializeObject(myObject);

// Preferred: System.Text.Json with source generation
[JsonSerializable(typeof(Product))]
[JsonSerializable(typeof(List<Product>))]
internal partial class AppJsonContext : JsonSerializerContext { }

var json = JsonSerializer.Serialize(myObject, AppJsonContext.Default.Product);
```

### Production publish command

```bash
# Android Release — AOT + trimming
dotnet publish -f net9.0-android -c Release

# iOS Release — NativeAOT (.NET 8+)
dotnet publish -f net9.0-ios -c Release

# macOS Release — NativeAOT (.NET 8+)
dotnet publish -f net9.0-maccatalyst -c Release
```

______________________________________________________________________

## Key Decision Guide

| Decision                    | Option A                        | Option B                        | Recommendation                                                  |
| --------------------------- | ------------------------------- | ------------------------------- | --------------------------------------------------------------- |
| Binding strategy            | Reflection (no `x:DataType`)    | Compiled (`x:DataType`)         | Always use compiled bindings — zero downside, build-time safety |
| Trimming                    | Off (`<PublishTrimmed>false`)   | On (`<PublishTrimmed>true`)     | On for Release; Off for Debug to keep build fast                |
| iOS/macOS compilation       | JIT (.NET interpreter)          | NativeAOT (`<PublishAot>true`)  | NativeAOT for Release builds (.NET 8+ iOS, .NET 9+ Android)     |
| Android Release compilation | JIT only                        | AOT (`<RunAOTCompilation>true`) | AOT on — measurable startup improvement on device               |
| Scrollable lists            | `ListView`                      | `CollectionView`                | `CollectionView` for all new code                               |
| Bulk collection updates     | `ObservableCollection.Add` loop | Replace collection / `AddRange` | Replace or `AddRange` — single `CollectionChanged` notification |
| Complex item layouts        | Nested stacks                   | `Grid`                          | `Grid` — fewer measure passes                                   |
| Remote images in lists      | `Image` with `UriImageSource`   | `FFImageLoading.Maui`           | `FFImageLoading` for any list with 20+ remote images            |
| App startup data loading    | In `App()` or `MauiProgram`     | Deferred to first page          | Always defer — nothing should block `CreateMauiApp()`           |
