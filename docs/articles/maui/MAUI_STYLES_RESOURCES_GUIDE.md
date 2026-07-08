# .NET MAUI Styles & Resources Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, XAML, Styles, ResourceDictionary, StaticResource, DynamicResource, AppThemeBinding, Theming, BasedOn
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Styles and resource dictionaries are the primary mechanism for consistent, maintainable UI in .NET MAUI. This guide covers resource declaration and lookup, implicit and explicit styles, style inheritance, merged dictionaries, light/dark theming via `AppThemeBinding`, font registration, and per-platform overrides — all targeting .NET MAUI on .NET 8 and .NET 9.

**Key MAUI distinctions**: `AppThemeBinding` is the correct theming mechanism in MAUI — the Xamarin.Forms pattern of manually swapping a merged `ResourceDictionary` via `DynamicResource` is obsolete. `{x:Bind}` does not exist in MAUI; only `{StaticResource}` and `{DynamicResource}` are available for resource lookup.

______________________________________________________________________

## ResourceDictionary Basics

A `ResourceDictionary` is a key/value store for reusable XAML objects — colors, styles, data templates, control templates, and any other object. Resources are scoped to the element they are declared on and are accessible to all descendants in the visual tree.

### Declaring Resources on a Page

```xml
<ContentPage
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
    x:Class="MyApp.Views.MainPage">

    <ContentPage.Resources>
        <ResourceDictionary>
            <Color x:Key="AccentColor">#512BD4</Color>
            <x:Double x:Key="DefaultFontSize">16</x:Double>
            <x:String x:Key="AppTitle">My App</x:String>
        </ResourceDictionary>
    </ContentPage.Resources>

    <Label Text="{StaticResource AppTitle}"
           TextColor="{StaticResource AccentColor}"
           FontSize="{StaticResource DefaultFontSize}" />
</ContentPage>
```

The `<ContentPage.Resources>` wrapper is shorthand — MAUI also accepts the dictionary directly without the explicit `<ResourceDictionary>` wrapper tag when no `MergedDictionaries` are needed:

```xml
<ContentPage.Resources>
    <Color x:Key="AccentColor">#512BD4</Color>
</ContentPage.Resources>
```

### StaticResource vs DynamicResource

| Feature         | `{StaticResource key}`               | `{DynamicResource key}`                    |
| --------------- | ------------------------------------ | ------------------------------------------ |
| Resolved        | Once, at XAML load time              | At runtime, each time the resource changes |
| Performance     | Faster — no observer overhead        | Slight overhead — maintains a listener     |
| Use when        | Resource never changes at runtime    | Resource may be swapped at runtime         |
| Missing key     | Throws `XamlParseException` at load  | Silently no-ops (no binding is set)        |
| Theme switching | Does NOT respond to resource changes | Responds automatically                     |

```xml
<!-- Resolved once when page loads — fastest -->
<Label TextColor="{StaticResource AccentColor}" />

<!-- Updates if the resource value is replaced at runtime -->
<Label TextColor="{DynamicResource ThemeTextColor}" />
```

**Rule of thumb**: use `StaticResource` for everything that does not change at runtime. Reserve `DynamicResource` for values that are explicitly replaced in code or swapped via theme dictionaries.

______________________________________________________________________

## Application-Level Resources

Resources defined in `App.xaml` are available throughout the entire application — every page, control, and template can reference them.

### App.xaml

```xml
<?xml version="1.0" encoding="utf-8" ?>
<Application
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
    x:Class="MyApp.App">

    <Application.Resources>
        <ResourceDictionary>

            <!-- Inline resources -->
            <Color x:Key="Primary">#512BD4</Color>
            <Color x:Key="Secondary">#DFD8F7</Color>
            <x:Double x:Key="BodyFontSize">14</x:Double>
            <x:Double x:Key="TitleFontSize">22</x:Double>

            <!-- Merged dictionaries from separate files -->
            <ResourceDictionary.MergedDictionaries>
                <ResourceDictionary Source="Resources/Styles/Colors.xaml" />
                <ResourceDictionary Source="Resources/Styles/Styles.xaml" />
            </ResourceDictionary.MergedDictionaries>

        </ResourceDictionary>
    </Application.Resources>

</Application>
```

Resources in `App.xaml` are looked up last in the merge chain. Page-level resources shadow application-level resources with the same key.

**Lookup order** (first match wins):

1. The element's own `Resources`
1. Parent element's `Resources` (walking up the visual tree)
1. `Application.Resources`

______________________________________________________________________

## Implicit Styles

An implicit style omits `x:Key`. It automatically applies to **all controls of the target type** within scope (the containing page, layout, or application).

```xml
<ContentPage.Resources>
    <!-- Applies to EVERY Label on this page -->
    <Style TargetType="Label">
        <Setter Property="FontFamily" Value="Inter" />
        <Setter Property="FontSize" Value="14" />
        <Setter Property="TextColor" Value="{StaticResource TextPrimary}" />
    </Style>

    <!-- Applies to EVERY Button on this page -->
    <Style TargetType="Button">
        <Setter Property="BackgroundColor" Value="{StaticResource Primary}" />
        <Setter Property="TextColor" Value="White" />
        <Setter Property="CornerRadius" Value="8" />
    </Style>
</ContentPage.Resources>
```

### ApplyToDerivedTypes

By default, an implicit style for `View` does NOT apply to `Label` or `Button` — the match is exact. To apply a base-class style to all derived types:

```xml
<!-- App.xaml — applies to View and all subclasses -->
<Style TargetType="View" ApplyToDerivedTypes="True">
    <Setter Property="VisualStateManager.VisualStateGroups">
        <VisualStateGroupList>
            <!-- shared visual states -->
        </VisualStateGroupList>
    </Setter>
</Style>
```

Use `ApplyToDerivedTypes` cautiously at app level — it affects every descendant type and can produce unexpected visual results if subclasses do not support all the setters.

**Implicit style pitfall**: a control can opt out of an implicit style by explicitly setting `Style="{x:Null}"`.

```xml
<!-- Exempt this Label from the implicit Label style -->
<Label Text="Special" Style="{x:Null}" TextColor="Red" />
```

______________________________________________________________________

## Explicit Styles

An explicit style carries an `x:Key` and is applied only where explicitly requested.

```xml
<ContentPage.Resources>
    <Style x:Key="HeaderLabel" TargetType="Label">
        <Setter Property="FontSize" Value="22" />
        <Setter Property="FontAttributes" Value="Bold" />
        <Setter Property="TextColor" Value="{StaticResource Primary}" />
        <Setter Property="Margin" Value="0,0,0,8" />
    </Style>

    <Style x:Key="BodyLabel" TargetType="Label">
        <Setter Property="FontSize" Value="14" />
        <Setter Property="TextColor" Value="{StaticResource TextSecondary}" />
        <Setter Property="LineHeight" Value="1.5" />
    </Style>

    <Style x:Key="PrimaryButton" TargetType="Button">
        <Setter Property="BackgroundColor" Value="{StaticResource Primary}" />
        <Setter Property="TextColor" Value="White" />
        <Setter Property="HeightRequest" Value="48" />
        <Setter Property="CornerRadius" Value="24" />
        <Setter Property="FontAttributes" Value="Bold" />
    </Style>
</ContentPage.Resources>

<!-- Must explicitly opt in -->
<Label Text="Welcome" Style="{StaticResource HeaderLabel}" />
<Label Text="Body copy here." Style="{StaticResource BodyLabel}" />
<Button Text="Get Started" Style="{StaticResource PrimaryButton}" />
```

**Explicit styles do not cascade** — the `Style` attribute must be set on every control that wants the style. If you want all labels styled by default, use an implicit style (no `x:Key`).

______________________________________________________________________

## Style Inheritance (BasedOn)

`BasedOn` chains explicit styles. The derived style inherits all `Setter` entries from the base and can override or extend them.

```xml
<ContentPage.Resources>

    <!-- Base style -->
    <Style x:Key="BaseLabel" TargetType="Label">
        <Setter Property="FontFamily" Value="Inter" />
        <Setter Property="TextColor" Value="{StaticResource TextPrimary}" />
        <Setter Property="LineHeight" Value="1.4" />
    </Style>

    <!-- Inherits BaseLabel, overrides FontSize and adds Bold -->
    <Style x:Key="HeaderLabel" TargetType="Label"
           BasedOn="{StaticResource BaseLabel}">
        <Setter Property="FontSize" Value="22" />
        <Setter Property="FontAttributes" Value="Bold" />
    </Style>

    <!-- Inherits HeaderLabel, overrides FontSize again -->
    <Style x:Key="HeroLabel" TargetType="Label"
           BasedOn="{StaticResource HeaderLabel}">
        <Setter Property="FontSize" Value="32" />
        <Setter Property="CharacterSpacing" Value="1.2" />
    </Style>

    <!-- Inherits BaseLabel — adds color only -->
    <Style x:Key="CaptionLabel" TargetType="Label"
           BasedOn="{StaticResource BaseLabel}">
        <Setter Property="FontSize" Value="11" />
        <Setter Property="TextColor" Value="{StaticResource TextSecondary}" />
    </Style>

</ContentPage.Resources>
```

Rules:

- `BasedOn` can only reference an **explicit** (keyed) style — not an implicit style.
- The `TargetType` of the derived style must be the same as or a subclass of the base `TargetType`.
- Chains can be as deep as needed; MAUI resolves them recursively at load time.
- A setter in the derived style always wins over the same setter in the base.

______________________________________________________________________

## Merged Dictionaries

Splitting resources across multiple files keeps `App.xaml` manageable and allows separate version control of colors, fonts, and control styles.

### Recommended File Layout

```text
MyApp/
  Resources/
    Styles/
      Colors.xaml       ← color tokens only
      Styles.xaml       ← control styles (references colors via StaticResource)
      DataTemplates.xaml← reusable DataTemplate resources
```

### Colors.xaml

```xml
<?xml version="1.0" encoding="utf-8" ?>
<?xaml-comp compile="true" ?>
<ResourceDictionary
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml">

    <!-- Brand colors -->
    <Color x:Key="Primary">#512BD4</Color>
    <Color x:Key="PrimaryDark">#3A1F99</Color>
    <Color x:Key="Secondary">#DFD8F7</Color>
    <Color x:Key="Accent">#2B0B98</Color>

    <!-- Semantic colors -->
    <Color x:Key="Success">#2ECC71</Color>
    <Color x:Key="Warning">#F39C12</Color>
    <Color x:Key="Error">#E74C3C</Color>

    <!-- Neutral palette -->
    <Color x:Key="Surface">#FFFFFF</Color>
    <Color x:Key="SurfaceVariant">#F5F5F5</Color>
    <Color x:Key="TextPrimary">#1C1C1E</Color>
    <Color x:Key="TextSecondary">#6B6B6B</Color>
    <Color x:Key="Divider">#E0E0E0</Color>

</ResourceDictionary>
```

### Styles.xaml

```xml
<?xml version="1.0" encoding="utf-8" ?>
<?xaml-comp compile="true" ?>
<ResourceDictionary
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml">

    <!-- Base label -->
    <Style x:Key="BaseLabel" TargetType="Label">
        <Setter Property="FontFamily" Value="Inter" />
        <Setter Property="FontSize" Value="14" />
        <Setter Property="TextColor" Value="{StaticResource TextPrimary}" />
    </Style>

    <!-- Header derived from base -->
    <Style x:Key="HeaderLabel" TargetType="Label"
           BasedOn="{StaticResource BaseLabel}">
        <Setter Property="FontSize" Value="22" />
        <Setter Property="FontAttributes" Value="Bold" />
    </Style>

    <!-- Primary button -->
    <Style x:Key="PrimaryButton" TargetType="Button">
        <Setter Property="BackgroundColor" Value="{StaticResource Primary}" />
        <Setter Property="TextColor" Value="White" />
        <Setter Property="CornerRadius" Value="8" />
        <Setter Property="HeightRequest" Value="48" />
    </Style>

</ResourceDictionary>
```

### Merging into App.xaml

```xml
<Application.Resources>
    <ResourceDictionary>
        <ResourceDictionary.MergedDictionaries>
            <!-- Colors must come first — Styles.xaml references them -->
            <ResourceDictionary Source="Resources/Styles/Colors.xaml" />
            <ResourceDictionary Source="Resources/Styles/Styles.xaml" />
        </ResourceDictionary.MergedDictionaries>
    </ResourceDictionary>
</Application.Resources>
```

**Merge order matters**: if `Styles.xaml` references `{StaticResource Primary}`, `Colors.xaml` must be listed before it. Resources in later dictionaries shadow keys in earlier ones (last-in wins for duplicate keys).

The `<?xaml-comp compile="true" ?>` processing instruction enables XAML compilation for standalone resource dictionary files in .NET MAUI, improving startup performance.

______________________________________________________________________

## AppThemeBinding (Light/Dark Theming)

`AppThemeBinding` is the canonical MAUI approach to automatic light/dark theming. Unlike Xamarin.Forms (which required manually swapping a `ResourceDictionary` with `DynamicResource`), `AppThemeBinding` subscribes to `Application.RequestedTheme` changes automatically.

### Inline AppThemeBinding

Apply directly on any property of any control:

```xml
<ContentPage
    BackgroundColor="{AppThemeBinding Light=#FFFFFF, Dark=#1A1A1A}">

    <StackLayout Padding="16">
        <Label
            Text="Hello, MAUI"
            TextColor="{AppThemeBinding Light=#1C1C1E, Dark=#F2F2F7}"
            BackgroundColor="{AppThemeBinding Light=Transparent, Dark=Transparent}" />

        <Border
            BackgroundColor="{AppThemeBinding Light=#F5F5F5, Dark=#2C2C2E}"
            Stroke="{AppThemeBinding Light=#E0E0E0, Dark=#3A3A3C}"
            StrokeShape="RoundRectangle 12"
            Padding="16">
            <Label
                Text="Card content"
                TextColor="{AppThemeBinding Light=#1C1C1E, Dark=#F2F2F7}" />
        </Border>
    </StackLayout>
</ContentPage>
```

### AppThemeBinding on Named Colors in ResourceDictionary

Declare theme-adaptive color tokens so control styles respond automatically:

```xml
<!-- Colors.xaml -->
<ResourceDictionary
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml">

    <!-- Static brand tokens -->
    <Color x:Key="Primary">#512BD4</Color>
    <Color x:Key="PrimaryLight">#DFD8F7</Color>

    <!-- Theme-adaptive semantic tokens -->
    <Color x:Key="BackgroundPage">
        <AppThemeBinding Light="#FFFFFF" Dark="#000000" />
    </Color>

    <Color x:Key="BackgroundCard">
        <AppThemeBinding Light="#F5F5F5" Dark="#1C1C1E" />
    </Color>

    <Color x:Key="TextPrimary">
        <AppThemeBinding Light="#1C1C1E" Dark="#F2F2F7" />
    </Color>

    <Color x:Key="TextSecondary">
        <AppThemeBinding Light="#6B6B6B" Dark="#EBEBF5" />
    </Color>

    <Color x:Key="Divider">
        <AppThemeBinding Light="#E0E0E0" Dark="#38383A" />
    </Color>

</ResourceDictionary>
```

Styles that reference `{StaticResource TextPrimary}` now update automatically when the system theme changes — no additional code required.

### Programmatic Theme Override

```csharp
// Force light theme regardless of system setting
Application.Current!.UserAppTheme = AppTheme.Light;

// Force dark theme
Application.Current!.UserAppTheme = AppTheme.Dark;

// Follow system (default)
Application.Current!.UserAppTheme = AppTheme.Unspecified;

// Read current effective theme
AppTheme currentTheme = Application.Current!.RequestedTheme;
```

### Responding to Theme Changes in Code

```csharp
// In App.xaml.cs or a ViewModel
public App()
{
    InitializeComponent();

    Application.Current!.RequestedThemeChanged += OnThemeChanged;
}

private void OnThemeChanged(object? sender, AppThemeChangedEventArgs e)
{
    // e.RequestedTheme is AppTheme.Light or AppTheme.Dark
    Debug.WriteLine($"Theme changed to: {e.RequestedTheme}");
}
```

**Note**: `AppThemeBinding` responds to `Application.RequestedTheme`, not `Application.UserAppTheme`. Setting `UserAppTheme` causes `RequestedTheme` to update, which `AppThemeBinding` observes.

______________________________________________________________________

## Color Aliases

Define a single canonical set of color names in `Colors.xaml` and reference those tokens everywhere else. This makes global rebranding or theme updates a one-file change.

```xml
<!-- Resources/Styles/Colors.xaml -->
<ResourceDictionary ...>

    <!-- Raw palette -->
    <Color x:Key="Purple100">#EDE7F6</Color>
    <Color x:Key="Purple500">#512BD4</Color>
    <Color x:Key="Purple700">#3A1F99</Color>
    <Color x:Key="Gray100">#F5F5F5</Color>
    <Color x:Key="Gray600">#6B6B6B</Color>
    <Color x:Key="Gray900">#1C1C1E</Color>
    <Color x:Key="White">#FFFFFF</Color>
    <Color x:Key="Black">#000000</Color>

    <!-- Semantic aliases — duplicate the raw values (StaticResource cannot be used as Color element content) -->
    <Color x:Key="Primary">#512BD4</Color>
    <Color x:Key="PrimaryDark">#3B1F9E</Color>
    <Color x:Key="PrimaryLight">#EDE7F6</Color>
    <Color x:Key="TextPrimary">#1C1C1E</Color>
    <Color x:Key="TextSecondary">#636366</Color>
    <Color x:Key="Surface">#FFFFFF</Color>

</ResourceDictionary>
```

Control styles in `Styles.xaml` reference semantic aliases (`Primary`, `TextPrimary`) — never the raw palette values (`Purple500`, `Gray900`). This decouples visual identity from layout code.

**Platform-specific color overrides** can be placed in platform resource dictionaries or using `OnPlatform` directly in `Colors.xaml` (see the OnPlatform section below).

______________________________________________________________________

## Control Templates

A `ControlTemplate` defines the complete visual structure of a custom control or `ContentView` independently of the content it wraps. It enables a consistent shell (border, shadow, header) applied uniformly across many instances.

### Defining a ControlTemplate

```xml
<ContentPage.Resources>

    <ControlTemplate x:Key="CardTemplate">
        <Border
            BackgroundColor="{StaticResource Surface}"
            Stroke="{StaticResource Divider}"
            StrokeShape="RoundRectangle 12"
            Padding="16">

            <!-- ContentPresenter renders the content of the control using the template -->
            <ContentPresenter />
        </Border>
    </ControlTemplate>

</ContentPage.Resources>
```

### Applying a ControlTemplate

```xml
<!-- On ContentView subclass -->
<ContentView ControlTemplate="{StaticResource CardTemplate}">
    <StackLayout>
        <Label Text="Card Title" Style="{StaticResource HeaderLabel}" />
        <Label Text="Card body text." Style="{StaticResource BodyLabel}" />
    </StackLayout>
</ContentView>
```

### TemplateBinding vs Binding

Inside a `ControlTemplate`, use `TemplateBinding` to bind to properties of the **templated parent** (the control applying the template). Use `Binding` to bind to the `BindingContext` (the ViewModel).

```xml
<ControlTemplate x:Key="LabeledCard">
    <Border BackgroundColor="{TemplateBinding BackgroundColor}"
            Padding="{TemplateBinding Padding}">

        <!-- TemplateBinding reads from the ContentView using this template -->
        <Label Text="{TemplateBinding Title}"
               Style="{StaticResource HeaderLabel}" />

        <ContentPresenter />
    </Border>
</ControlTemplate>
```

```csharp
// In a ContentView subclass that exposes the Title bindable property
public partial class LabeledCard : ContentView
{
    public static readonly BindableProperty TitleProperty =
        BindableProperty.Create(nameof(Title), typeof(string), typeof(LabeledCard));

    public string Title
    {
        get => (string)GetValue(TitleProperty);
        set => SetValue(TitleProperty, value);
    }
}
```

```xml
<!-- Usage -->
<local:LabeledCard Title="My Card" ControlTemplate="{StaticResource LabeledCard}">
    <Label Text="Inner content here." />
</local:LabeledCard>
```

______________________________________________________________________

## OnPlatform and OnIdiom in Styles

`OnPlatform` selects a value based on the target OS; `OnIdiom` selects based on device form factor (phone, tablet, desktop). Both can be used as `Setter.Value` inside styles.

### OnPlatform in a Style Setter

```xml
<Style x:Key="HeaderLabel" TargetType="Label">
    <Setter Property="FontSize">
        <Setter.Value>
            <OnPlatform x:TypeArguments="x:Double">
                <On Platform="iOS" Value="20" />
                <On Platform="Android" Value="18" />
                <On Platform="WinUI" Value="22" />
                <On Platform="MacCatalyst" Value="22" />
            </OnPlatform>
        </Setter.Value>
    </Setter>
    <Setter Property="FontAttributes" Value="Bold" />
</Style>
```

### OnIdiom in a Style Setter

```xml
<Style x:Key="ContentArea" TargetType="StackLayout">
    <Setter Property="Padding">
        <Setter.Value>
            <OnIdiom x:TypeArguments="Thickness">
                <OnIdiom.Phone>16,8,16,8</OnIdiom.Phone>
                <OnIdiom.Tablet>32,16,32,16</OnIdiom.Tablet>
                <OnIdiom.Desktop>48,24,48,24</OnIdiom.Desktop>
            </OnIdiom>
        </Setter.Value>
    </Setter>
</Style>
```

### Inline OnPlatform (Outside Styles)

```xml
<Label FontSize="{OnPlatform iOS=20, Android=18, WinUI=22}" />
```

The compact attribute syntax works for simple scalar values when `x:TypeArguments` can be inferred. Use the element syntax (with `<On Platform=...>`) when the value is a complex type or needs more than two platforms.

**`OnPlatform` platform strings** for .NET MAUI:

| Platform             | String        |
| -------------------- | ------------- |
| iOS                  | `iOS`         |
| Android              | `Android`     |
| Windows (WinUI 3)    | `WinUI`       |
| macOS (Mac Catalyst) | `MacCatalyst` |
| Tizen                | `Tizen`       |

______________________________________________________________________

## Fonts as Resources

Custom fonts must be registered before they can be referenced in XAML.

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
                // AddFont(filename, alias)
                // filename: relative to Resources/Fonts/
                fonts.AddFont("Inter-Regular.ttf", "Inter");
                fonts.AddFont("Inter-Bold.ttf", "InterBold");
                fonts.AddFont("MaterialIcons-Regular.ttf", "MaterialIcons");
            });

        return builder.Build();
    }
}
```

Font files go in `Resources/Fonts/`. The build action must be `MauiFont` (set automatically for files in that folder in .NET MAUI project templates).

### Using the Font Alias in XAML

```xml
<!-- Direct attribute -->
<Label Text="Hello" FontFamily="Inter" FontSize="16" />
<Label Text="Bold" FontFamily="InterBold" FontSize="16" />

<!-- In a style -->
<Style TargetType="Label">
    <Setter Property="FontFamily" Value="Inter" />
</Style>
```

### Icon Font Usage

```xml
<!-- Material icon glyph -->
<Label Text="&#xE88A;"
       FontFamily="MaterialIcons"
       FontSize="24"
       TextColor="{StaticResource Primary}" />
```

### Font Size as a Named Resource

```xml
<ContentPage.Resources>
    <x:Double x:Key="FontSizeCaption">11</x:Double>
    <x:Double x:Key="FontSizeBody">14</x:Double>
    <x:Double x:Key="FontSizeTitle">18</x:Double>
    <x:Double x:Key="FontSizeHeadline">22</x:Double>
    <x:Double x:Key="FontSizeDisplay">32</x:Double>
</ContentPage.Resources>
```

Centralizing font sizes in resources makes scaling the entire type system a one-location change.

______________________________________________________________________

## Key Decision Guide

### StaticResource vs DynamicResource

| Scenario                                          | Recommendation                                                 |
| ------------------------------------------------- | -------------------------------------------------------------- |
| Color token that never changes at runtime         | `StaticResource`                                               |
| Text, icon, or image that never changes           | `StaticResource`                                               |
| Value replaced at runtime in code-behind          | `DynamicResource`                                              |
| Theme-adaptive color using `AppThemeBinding`      | `StaticResource` — `AppThemeBinding` handles change internally |
| Value in a resource dictionary swapped at runtime | `DynamicResource`                                              |

### Implicit vs Explicit Styles

| Scenario                                       | Recommendation                   |
| ---------------------------------------------- | -------------------------------- |
| All labels on a page need the same font        | Implicit style in page resources |
| App-wide base font for all labels              | Implicit style in `App.xaml`     |
| Special "hero" label — different from defaults | Explicit style (`x:Key`)         |
| Multiple distinct button variants              | Explicit styles for each variant |
| Opt out of an implicit style on one control    | `Style="{x:Null}"`               |
| Style must inherit another style               | Explicit with `BasedOn`          |

### AppThemeBinding vs Other Approaches

| Approach                                              | When to Use                                                          |
| ----------------------------------------------------- | -------------------------------------------------------------------- |
| `AppThemeBinding` inline on a property                | Simple per-property theming; no resource file overhead               |
| `AppThemeBinding` on a named `Color` in `Colors.xaml` | Shared semantic tokens used across many styles (preferred for teams) |
| `DynamicResource` + swapped dictionary                | Legacy Xamarin.Forms pattern — avoid in new MAUI projects            |
| `UserAppTheme` in code                                | Force a specific theme ignoring the OS setting                       |
| `RequestedThemeChanged` event                         | Side-effects on theme change (logging, analytics, asset loading)     |

### Resource Scope: App-Level vs Page-Level

| Scenario                                  | Recommendation                              |
| ----------------------------------------- | ------------------------------------------- |
| Style used on more than one page          | `App.xaml` (application-level)              |
| Color token used across the app           | `Colors.xaml` merged into `App.xaml`        |
| Style specific to a single page           | `ContentPage.Resources`                     |
| Heavy data template used only on one page | Page-level (avoids eager loading)           |
| ControlTemplate shared across many views  | `App.xaml` or a dedicated merged dictionary |

______________________________________________________________________

## Key Rules

| Rule                                               | Detail                                                                        |
| -------------------------------------------------- | ----------------------------------------------------------------------------- |
| `StaticResource` resolves at load time             | No update if the resource value changes later; throws if key is missing       |
| `DynamicResource` observes changes                 | Silent no-op if key is missing; small runtime overhead                        |
| Implicit styles match exact type by default        | Add `ApplyToDerivedTypes="True"` to cascade to subclasses                     |
| `BasedOn` requires a keyed base                    | Cannot derive from an implicit (unkeyed) style                                |
| Merge order matters                                | Later merged dictionaries shadow earlier ones for duplicate keys              |
| `AppThemeBinding` is the MAUI theming mechanism    | Do not replicate the Xamarin.Forms dictionary-swap pattern                    |
| `AppThemeBinding` on a Color in ResourceDictionary | Use `<AppThemeBinding>` as the content of `<Color>`, not as an attribute      |
| Font registration required                         | Call `.AddFont()` in `MauiProgram.cs` before using a font alias in XAML       |
| `OnPlatform` WinUI string                          | Use `WinUI`, not `UWP` or `Windows`, for Windows targets in .NET MAUI         |
| `TemplateBinding` in ControlTemplate               | Binds to the templated parent's properties; `Binding` binds to BindingContext |
| `<?xaml-comp compile="true" ?>`                    | Required to enable XAML compilation on standalone `ResourceDictionary` files  |
