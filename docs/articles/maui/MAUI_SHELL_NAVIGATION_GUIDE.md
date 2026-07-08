# .NET MAUI Shell Navigation Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, Shell, Navigation, GoToAsync, Routes, TabBar, Flyout, QueryProperty
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Shell is the recommended navigation host for .NET MAUI applications. It provides a unified navigation model backed by URL-like routes, replacing the separate `NavigationPage`, `TabbedPage`, and `MasterDetailPage` patterns from Xamarin.Forms. This article covers Shell structure, route registration, navigation calls, parameter passing, and platform-specific behaviors targeting .NET 8 and .NET 9.

______________________________________________________________________

## What is Shell

Shell is a single top-level container that hosts all pages in a MAUI application. It provides:

- **URL-like routing** — pages are addressed by route strings such as `//main/detail`
- **Declarative structure** — tab bars, flyout menus, and their pages are declared in XAML
- **Platform-native chrome** — bottom tab bars on iOS and Android, sidebar flyouts, top navigation bars
- **Unified back-stack** — one `GoToAsync` call handles push, pop, absolute jumps, and modal navigation

**What Shell replaces from Xamarin.Forms:**

| Xamarin.Forms      | .NET MAUI Shell equivalent                                  |
| ------------------ | ----------------------------------------------------------- |
| `NavigationPage`   | Shell with a single `ShellContent`                          |
| `TabbedPage`       | `<TabBar>` with multiple `<Tab>` items                      |
| `MasterDetailPage` | `<Shell FlyoutBehavior="Flyout">` with `<FlyoutItem>` items |

### Entry Point

Shell is set as the application's `MainPage` in `App.xaml.cs`:

```csharp
public partial class App : Application
{
    public App()
    {
        InitializeComponent();
        MainPage = new AppShell();
    }
}
```

`AppShell.xaml` is the root of the navigation hierarchy. All tab bar items, flyout items, and their child pages are declared here.

______________________________________________________________________

## AppShell.xaml Structure

### Minimal Two-Tab Example

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<Shell
    x:Class="MyApp.AppShell"
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
    xmlns:views="clr-namespace:MyApp.Views"
    Shell.FlyoutBehavior="Disabled">

    <TabBar>
        <Tab Title="Home" Icon="home.png">
            <ShellContent
                Route="home"
                ContentTemplate="{DataTemplate views:HomePage}" />
        </Tab>
        <Tab Title="Settings" Icon="settings.png">
            <ShellContent
                Route="settings"
                ContentTemplate="{DataTemplate views:SettingsPage}" />
        </Tab>
    </TabBar>

</Shell>
```

Key points:

- `ContentTemplate="{DataTemplate ...}"` — pages are created lazily on first visit, not all at startup
- `Route="home"` — sets the route segment for this content; the full absolute route becomes `//home`
- `Shell.FlyoutBehavior="Disabled"` — hides the flyout hamburger icon when using tabs only

### Flyout Example

```xml
<Shell
    x:Class="MyApp.AppShell"
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
    xmlns:views="clr-namespace:MyApp.Views"
    FlyoutBehavior="Flyout">

    <Shell.FlyoutHeader>
        <Grid HeightRequest="200" BackgroundColor="#512BD4">
            <Label Text="My App" TextColor="White"
                   HorizontalOptions="Center" VerticalOptions="Center"
                   FontSize="24" />
        </Grid>
    </Shell.FlyoutHeader>

    <FlyoutItem Title="Dashboard" Icon="dashboard.png" Route="dashboard">
        <ShellContent
            Route="main"
            ContentTemplate="{DataTemplate views:DashboardPage}" />
    </FlyoutItem>

    <FlyoutItem Title="Reports" Icon="reports.png" Route="reports">
        <ShellContent
            Route="main"
            ContentTemplate="{DataTemplate views:ReportsPage}" />
    </FlyoutItem>

</Shell>
```

### Shell Hierarchy Summary

```text
Shell
├── FlyoutItem / Tab           ← top-level navigation items
│   └── Tab (optional grouping inside FlyoutItem)
│       └── ShellContent       ← maps to a single page; has a Route
└── MenuItem                   ← non-navigating flyout entries (e.g., Sign Out)
```

`ShellContent` with `ContentTemplate` defers page instantiation. Without `ContentTemplate` (using `Content` instead), the page is instantiated immediately when Shell loads.

______________________________________________________________________

## Route Registration

Routes are defined in two ways:

### 1. XAML Route Attribute (Shell hierarchy pages)

Any page declared inside `<TabBar>`, `<Tab>`, `<FlyoutItem>`, or `<ShellContent>` has its route set via the `Route` attribute:

```xml
<ShellContent Route="home" ContentTemplate="{DataTemplate views:HomePage}" />
```

These routes are **automatically registered** — no code-behind call is needed.

### 2. `Routing.RegisterRoute` (detail and modal pages)

Pages that are not part of the Shell hierarchy — typically detail pages navigated to from a list — must be registered explicitly. Register routes in the `AppShell` constructor:

```csharp
public partial class AppShell : Shell
{
    public AppShell()
    {
        InitializeComponent();

        Routing.RegisterRoute("detail", typeof(DetailPage));
        Routing.RegisterRoute("profile", typeof(ProfilePage));
        Routing.RegisterRoute("itemdetail", typeof(ItemDetailPage));
    }
}
```

### Route Hierarchy

Routes compose into URL-like paths. Given the tab structure above and `Routing.RegisterRoute("detail", typeof(DetailPage))`:

| Route string    | Meaning                                                   |
| --------------- | --------------------------------------------------------- |
| `//home`        | Absolute — navigate to home tab, clear back stack         |
| `detail`        | Relative — push `DetailPage` onto the current tab's stack |
| `//home/detail` | Absolute push — switch to home tab then push detail       |

Segments in absolute routes start with `//`. The double slash anchors to the Shell root.

______________________________________________________________________

## GoToAsync Navigation

**The navigation method is `Shell.Current.GoToAsync()`.**

`Shell.Navigate()` does **not exist** in .NET MAUI. Using it will not compile. Always use `GoToAsync`.

### Basic Navigation

```csharp
// Push a registered detail page (relative — stays on current tab)
await Shell.Current.GoToAsync("detail");

// Absolute navigation — switch tabs by route, clear back stack
await Shell.Current.GoToAsync("//home");

// Absolute push — switch to home tab then push detail
await Shell.Current.GoToAsync("//home/detail");
```

### Back Navigation

```csharp
// Go back one level
await Shell.Current.GoToAsync("..");

// Go back two levels
await Shell.Current.GoToAsync("../..");
```

`..` works the same as a back-button press — it pops the current page off the navigation stack. It does not dismiss a modal; see the Modal Pages section for that.

### Typical ViewModel Usage

```csharp
public class ItemsViewModel
{
    [RelayCommand]
    private async Task OpenDetail(int itemId)
    {
        await Shell.Current.GoToAsync($"detail?id={itemId}");
    }

    [RelayCommand]
    private async Task GoBack()
    {
        await Shell.Current.GoToAsync("..");
    }
}
```

______________________________________________________________________

## Passing Parameters

### Query String Parameters

Append parameters to the route string using standard query syntax:

```csharp
// Single parameter
await Shell.Current.GoToAsync($"detail?id={itemId}");

// Multiple parameters
await Shell.Current.GoToAsync($"detail?id={itemId}&mode=edit");
```

Receive parameters on the destination page using `[QueryProperty]`:

```csharp
[QueryProperty(nameof(ItemId), "id")]
[QueryProperty(nameof(Mode), "mode")]
public partial class DetailPage : ContentPage
{
    // Shell sets these properties before OnNavigatedTo fires
    public string ItemId { get; set; } = string.Empty;
    public string Mode { get; set; } = string.Empty;

    protected override void OnNavigatedTo(NavigatedToEventArgs args)
    {
        base.OnNavigatedTo(args);
        // ItemId and Mode are populated here
    }
}
```

`[QueryProperty(nameof(PropertyName), "queryKey")]` — the first argument is the property name on the page class; the second is the key in the query string.

### Complex Objects with ShellNavigationQueryParameters

Query string encoding is fragile with complex objects. Use `ShellNavigationQueryParameters` to pass objects directly:

```csharp
var parameters = new ShellNavigationQueryParameters
{
    { "item", selectedItem }
};

await Shell.Current.GoToAsync("detail", parameters);
```

Receive on the destination page:

```csharp
[QueryProperty(nameof(Item), "item")]
public partial class DetailPage : ContentPage
{
    public MyItem? Item { get; set; }
}
```

`ShellNavigationQueryParameters` avoids URL encoding issues and supports any object type, not just strings. Prefer it over query strings for anything beyond simple scalar IDs.

### ViewModel-Level QueryProperty

`[QueryProperty]` can also be applied to a ViewModel when using MVVM. The ViewModel must be the `BindingContext` of the page and the property must be public:

```csharp
[QueryProperty(nameof(ItemId), "id")]
public partial class DetailViewModel : ObservableObject
{
    [ObservableProperty]
    private string _itemId = string.Empty;

    partial void OnItemIdChanged(string value)
    {
        // React to the navigation parameter being set
        _ = LoadItemAsync(value);  // fire-and-forget; use AsyncRelayCommand for cancellable loads
    }
}
```

______________________________________________________________________

## Tab Bar Navigation

Bottom tab bars are declared with `<TabBar>`:

```xml
<TabBar>
    <Tab Title="Feed" Icon="feed.png">
        <ShellContent
            Route="feed"
            ContentTemplate="{DataTemplate views:FeedPage}" />
    </Tab>

    <Tab Title="Search" Icon="search.png">
        <ShellContent
            Route="search"
            ContentTemplate="{DataTemplate views:SearchPage}" />
    </Tab>

    <Tab Title="Profile" Icon="profile.png">
        <ShellContent
            Route="profile"
            ContentTemplate="{DataTemplate views:ProfilePage}" />
    </Tab>
</TabBar>
```

- Tab title and icon are set directly on `<Tab>` — they appear in the native tab bar
- Each tab maintains its own independent navigation stack; pushing a detail page on Tab 1 does not affect Tab 2
- To place multiple pages under a single tab, add multiple `<ShellContent>` items inside one `<Tab>`; they appear as a nested top tab strip on Android

### Programmatic Tab Switching

Navigate to a tab by its absolute route:

```csharp
// Switch to the search tab
await Shell.Current.GoToAsync("//search");
```

______________________________________________________________________

## Flyout Navigation

Flyout provides a sidebar menu, similar to a navigation drawer on Android.

```xml
<Shell
    FlyoutBehavior="Flyout"
    FlyoutIcon="hamburger.png">

    <Shell.FlyoutHeader>
        <StackLayout Padding="20" BackgroundColor="#512BD4">
            <Image Source="avatar.png" HeightRequest="80" />
            <Label Text="Alice Smith" TextColor="White" FontSize="16" />
        </StackLayout>
    </Shell.FlyoutHeader>

    <FlyoutItem Title="Home" Icon="home.png">
        <ShellContent Route="main" ContentTemplate="{DataTemplate views:HomePage}" />
    </FlyoutItem>

    <FlyoutItem Title="Reports" Icon="reports.png">
        <ShellContent Route="main" ContentTemplate="{DataTemplate views:ReportsPage}" />
    </FlyoutItem>

    <!-- Non-navigating item -->
    <MenuItem Title="Sign Out" IconImageSource="signout.png"
              Command="{Binding SignOutCommand}" />

</Shell>
```

### FlyoutBehavior Options

| Value      | Behavior                                                             |
| ---------- | -------------------------------------------------------------------- |
| `Flyout`   | Sidebar shown via hamburger icon (default when `FlyoutItem` present) |
| `Locked`   | Flyout is always visible alongside content (tablet/desktop)          |
| `Disabled` | No flyout; hamburger icon hidden                                     |

### Combining Tabs and Flyout

A `FlyoutItem` can contain a `TabBar` to produce a flyout menu where each item hosts a tab bar:

```xml
<Shell FlyoutBehavior="Flyout">
    <FlyoutItem Title="Section A">
        <TabBar>
            <Tab Title="Tab 1">
                <ShellContent ContentTemplate="{DataTemplate views:Tab1Page}" />
            </Tab>
            <Tab Title="Tab 2">
                <ShellContent ContentTemplate="{DataTemplate views:Tab2Page}" />
            </Tab>
        </TabBar>
    </FlyoutItem>
</Shell>
```

______________________________________________________________________

## Modal Pages

### Push Modal via GoToAsync

Prefix the route with `modal://` to push as a modal:

```csharp
// Must register the route first
Routing.RegisterRoute("editmodal", typeof(EditModalPage));

// Navigate as modal
await Shell.Current.GoToAsync("modal://editmodal");
```

Note: `modal://` prefix support varies by platform and MAUI version. The more reliable approach for modals in most scenarios is using the page's `Navigation` property directly.

### Push Modal via Navigation Property

```csharp
// Push a modal — works on any ContentPage
await Navigation.PushModalAsync(new EditModalPage());

// With navigation wrapping (for back button support in modal)
await Navigation.PushModalAsync(new NavigationPage(new EditModalPage()));
```

### Dismiss Modal

```csharp
// From within a modal page
await Navigation.PopModalAsync();

// Or using Shell (pops one level, works for both modal and non-modal)
await Shell.Current.GoToAsync("..");
```

______________________________________________________________________

## Navigation Guards

Implement `IShellNavigatedTo` and `IShellNavigatingFrom` on a page to hook into navigation events.

### IShellNavigatedTo — React After Arrival

```csharp
public partial class DetailPage : ContentPage, IShellNavigatedTo
{
    public void OnNavigatedTo(ShellNavigatedEventArgs args)
    {
        // args.Previous — the route navigated from
        // args.Current  — the route now active
        // args.Source   — Push, Pop, ShellItemChanged, etc.
        ViewModel.LoadDataCommand.Execute(null);
    }
}
```

### IShellNavigatingFrom — Cancel Before Leaving

```csharp
public partial class EditPage : ContentPage, IShellNavigatingFrom
{
    public void OnNavigatingFrom(ShellNavigatingEventArgs args)
    {
        if (ViewModel.HasUnsavedChanges)
        {
            // Cancel the navigation
            args.Cancel();

            // Show confirmation asynchronously
            _ = PromptUnsavedChangesAsync();
        }
    }

    private async Task PromptUnsavedChangesAsync()
    {
        bool discard = await DisplayAlert(
            "Unsaved Changes",
            "Discard your changes?",
            "Discard", "Keep Editing");

        if (discard)
        {
            ViewModel.HasUnsavedChanges = false;
            await Shell.Current.GoToAsync("..");
        }
    }
}
```

### Navigation Event Summary

| Interface / Event          | Fires                              | Cancellable           |
| -------------------------- | ---------------------------------- | --------------------- |
| `IShellNavigatingFrom`     | Before leaving the current page    | Yes — `args.Cancel()` |
| `IShellNavigatedTo`        | After arriving at the new page     | No                    |
| `Shell.Navigating` (event) | Before any navigation in the Shell | Yes                   |
| `Shell.Navigated` (event)  | After any navigation in the Shell  | No                    |

The `Shell.Navigating` and `Shell.Navigated` events on the `Shell` class itself are useful for global guards (e.g., authentication checks):

```csharp
public partial class AppShell : Shell
{
    public AppShell()
    {
        InitializeComponent();
        Navigating += OnShellNavigating;
    }

    private void OnShellNavigating(object? sender, ShellNavigatingEventArgs e)
    {
        // Cancel navigation to protected routes if not authenticated
        if (e.Target.Location.OriginalString.Contains("admin") && !AuthService.IsSignedIn)
        {
            e.Cancel();
        }
    }
}
```

______________________________________________________________________

## Back Button Behavior

### Custom Back Button Command

Use the `Shell.BackButtonBehavior` attached property to override the back button:

```csharp
Shell.SetBackButtonBehavior(this, new BackButtonBehavior
{
    Command = new Command(async () =>
    {
        bool confirmed = await DisplayAlert("Confirm", "Go back?", "Yes", "No");
        if (confirmed)
            await Shell.Current.GoToAsync("..");
    })
});
```

In XAML:

```xml
<ContentPage ...>
    <Shell.BackButtonBehavior>
        <BackButtonBehavior
            Command="{Binding ConfirmBackCommand}"
            IsEnabled="True"
            IconOverride="back_custom.png"
            TextOverride="Cancel" />
    </Shell.BackButtonBehavior>
    ...
</ContentPage>
```

### Disabling the Back Button

```csharp
Shell.SetBackButtonBehavior(this, new BackButtonBehavior
{
    IsEnabled = false
});
```

`IsEnabled = false` disables both the software back button in the navigation bar and the hardware back button on Android for that page.

### BackButtonBehavior Properties

| Property           | Type          | Effect                                       |
| ------------------ | ------------- | -------------------------------------------- |
| `Command`          | `ICommand`    | Runs instead of default back navigation      |
| `CommandParameter` | `object`      | Passed to `Command`                          |
| `IconOverride`     | `ImageSource` | Replaces the default back arrow image        |
| `TextOverride`     | `string`      | Replaces the back button label (iOS)         |
| `IsEnabled`        | `bool`        | Enables or disables the back button entirely |
| `IsVisible`        | `bool`        | Shows or hides the back button               |

______________________________________________________________________

## Key Decision Guide

### GoToAsync vs Navigation.PushAsync

| Scenario                                | Recommended approach                                |
| --------------------------------------- | --------------------------------------------------- |
| Navigate within Shell hierarchy         | `Shell.Current.GoToAsync("route")`                  |
| Navigate to a registered detail page    | `Shell.Current.GoToAsync("detail")`                 |
| Navigate with complex object parameters | `Shell.Current.GoToAsync("detail", shellNavParams)` |
| Push a modal dialog                     | `Navigation.PushModalAsync(new Page())`             |
| Navigate outside Shell (rare)           | `Navigation.PushAsync(new Page())`                  |

### Absolute vs Relative Routes

| Syntax            | Effect                         | Use when                         |
| ----------------- | ------------------------------ | -------------------------------- |
| `"detail"`        | Push onto current tab stack    | Drilling into detail from a list |
| `"../detail"`     | Pop one, push detail           | Replacing the current page       |
| `"//home"`        | Jump to root item, clear stack | Tab switch or global navigation  |
| `"//home/detail"` | Jump to root then push         | Deep link or notification tap    |
| `".."`            | Pop current page               | Back navigation                  |
| `"../.."`         | Pop two levels                 | Back from a two-level drill-down |

### TabBar vs Flyout vs Combined

| Pattern        | XAML element                         | Best for                                                      |
| -------------- | ------------------------------------ | ------------------------------------------------------------- |
| Bottom tab bar | `<TabBar>`                           | 3–5 top-level sections, mobile-first                          |
| Sidebar flyout | `<FlyoutItem>`                       | Many sections, desktop/tablet, or when tab bar is too crowded |
| Combined       | `<FlyoutItem>` containing `<TabBar>` | App with multiple major sections, each having sub-tabs        |
| No chrome      | Single `<ShellContent>`              | Single-page app or custom navigation                          |

### Route Registration Reference

| Page type                                        | Registration needed?                                  |
| ------------------------------------------------ | ----------------------------------------------------- |
| Page declared in Shell XAML via `Route="..."`    | No — automatic                                        |
| Detail/drill-down page not in XAML hierarchy     | Yes — `Routing.RegisterRoute` in AppShell constructor |
| Modal page pushed via `GoToAsync("modal://...")` | Yes — `Routing.RegisterRoute`                         |
| Page pushed via `Navigation.PushAsync`           | No — not a Shell route                                |

______________________________________________________________________

## Key Rules

| Rule                                              | Detail                                                                                                                 |
| ------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `GoToAsync` not `Navigate`                        | `Shell.Current.GoToAsync()` is the only Shell navigation method — `Shell.Navigate()` does not exist                    |
| XAML routes are automatic                         | `Route="..."` in XAML registers the route; only call `Routing.RegisterRoute` for pages not in the Shell XAML hierarchy |
| Absolute routes start with `//`                   | `//home` targets a Shell hierarchy item; `home` is a relative push                                                     |
| `..` navigates back                               | Use `".."` and `"../.."` for back navigation in Shell; avoids mixing Push/Pop APIs                                     |
| QueryProperty fires before OnNavigatedTo          | Properties decorated with `[QueryProperty]` are set before `OnNavigatedTo` is called                                   |
| Complex params via ShellNavigationQueryParameters | Avoids URL encoding problems; supports any object type                                                                 |
| ContentTemplate defers creation                   | Use `ContentTemplate="{DataTemplate ...}"` to lazy-load pages; using `Content=` instantiates immediately at Shell load |
| IShellNavigatingFrom cancellation                 | Call `args.Cancel()` synchronously — async confirmation requires cancelling first then re-navigating after user input  |
| BackButtonBehavior IsEnabled=false                | Disables hardware back on Android as well as the software button                                                       |
| Each tab has its own stack                        | Navigating back on Tab 1 does not affect Tab 2's navigation stack                                                      |
