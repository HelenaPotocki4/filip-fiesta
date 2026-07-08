# .NET MAUI XAML & Data Binding Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, XAML, Data Binding, INotifyPropertyChanged, IValueConverter, Compiled Bindings, x:DataType
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

XAML and data binding are the foundation of .NET MAUI UI development. This guide covers XAML syntax, the binding system, property change notification, compiled bindings with `x:DataType`, value converters, and common pitfalls — all targeting .NET MAUI on .NET 8 and .NET 9.

**Important MAUI-vs-WinUI distinction**: MAUI does not have `{x:Bind}`. That markup extension belongs to UWP/WinUI3 and does not exist in .NET MAUI. Compiled bindings in MAUI are enabled by `x:DataType`, not `{x:Bind}`.

______________________________________________________________________

## XAML Basics

### Namespace Declarations

Every MAUI XAML file declares at minimum two XML namespaces in the root element:

```xml
<ContentPage
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
    x:Class="MyApp.Views.MainPage">
    ...
</ContentPage>
```

| Prefix                  | URI                                             | Purpose                                                                        |
| ----------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------ |
| *(default)*             | `http://schemas.microsoft.com/dotnet/2021/maui` | All MAUI controls and layouts                                                  |
| `x:`                    | `http://schemas.microsoft.com/winfx/2009/xaml`  | XAML language intrinsics (`x:Class`, `x:Name`, `x:DataType`, `x:Static`, etc.) |
| `local:` *(convention)* | `clr-namespace:MyApp.Views`                     | Types from a local CLR namespace                                               |
| `vm:` *(convention)*    | `clr-namespace:MyApp.ViewModels`                | ViewModel types, used with `x:DataType`                                        |

Additional CLR namespaces are declared as:

```xml
xmlns:local="clr-namespace:MyApp.Services"
xmlns:conv="clr-namespace:MyApp.Converters"
```

For types in a different assembly:

```xml
xmlns:ext="clr-namespace:SomeLib.Controls;assembly=SomeLib"
```

______________________________________________________________________

### Element Syntax

XAML maps XML elements to .NET type instances and XML attributes to property assignments.

**Attribute syntax** — used for simple values that can be expressed as a string:

```xml
<Label Text="Hello, World!"
       FontSize="18"
       TextColor="DarkBlue"
       HorizontalOptions="Center" />
```

**Property element syntax** — used when a value is too complex for an attribute (e.g., another object or a collection):

```xml
<Label>
    <Label.Text>Hello, World!</Label.Text>
    <Label.TextColor>
        <Color R="0" G="0" B="0.5" A="1" />
    </Label.TextColor>
</Label>
```

Property element syntax is also how you assign multi-line content or sub-objects:

```xml
<Button>
    <Button.ImageSource>
        <FileImageSource File="icon.png" />
    </Button.ImageSource>
</Button>
```

______________________________________________________________________

### Attached Properties

Attached properties are defined on one class but applied to a different element. The syntax is `OwnerClass.PropertyName`:

```xml
<Grid>
    <Grid.RowDefinitions>
        <RowDefinition Height="Auto" />
        <RowDefinition Height="*" />
    </Grid.RowDefinitions>

    <Label Text="Row 0" Grid.Row="0" Grid.Column="0" />
    <Entry Text="Row 1" Grid.Row="1" Grid.Column="0" />
</Grid>
```

`Grid.Row` and `Grid.Column` are attached properties defined on `Grid` but set on child elements. The child has no `Row` property of its own — the value is stored in the attached property store.

______________________________________________________________________

### Markup Extensions

Markup extensions are written inside `{}` in attribute values and allow non-literal values.

### `{StaticResource}`

Looks up a value from the current element's resource hierarchy (page, app, merged dictionaries). Resolved once at load time.

```xml
<Application.Resources>
    <ResourceDictionary>
        <Color x:Key="PrimaryColor">#512BD4</Color>
        <Style x:Key="HeaderStyle" TargetType="Label">
            <Setter Property="FontSize" Value="24" />
            <Setter Property="FontAttributes" Value="Bold" />
        </Style>
    </ResourceDictionary>
</Application.Resources>

<!-- In a page -->
<Label Text="Welcome"
       TextColor="{StaticResource PrimaryColor}"
       Style="{StaticResource HeaderStyle}" />
```

### `{DynamicResource}`

Like `{StaticResource}` but reacts to runtime resource changes. Resolved via a listener — carries more overhead than `{StaticResource}`. Use it when the resource can change after load (e.g., theme switching).

```xml
<Label TextColor="{DynamicResource PrimaryColor}" />
```

### `{x:Static}`

Accesses a static field, property, or enum value:

```xml
xmlns:sys="clr-namespace:System;assembly=netstandard"

<Label Text="{x:Static sys:Environment.MachineName}" />
<BoxView Color="{x:Static Colors.CornflowerBlue}" />
```

### `{x:Type}`

Produces a `System.Type` object. Commonly used with `TargetType` in styles:

```xml
<Style TargetType="{x:Type Label}">
    <Setter Property="TextColor" Value="Gray" />
</Style>
```

### `{x:Reference}`

Refers to another named element in the same XAML tree. Requires `x:Name` on the target:

```xml
<Slider x:Name="volumeSlider" Minimum="0" Maximum="100" Value="50" />
<Label Text="{Binding Value, Source={x:Reference volumeSlider},
             StringFormat='Volume: {0:F0}'}" />
```

______________________________________________________________________

## Binding Syntax

### Basic Binding

The `{Binding}` markup extension connects a target property to a source property via the element's `BindingContext`.

```xml
<!-- Shortest form — binds to the 'Name' property of BindingContext -->
<Label Text="{Binding Name}" />

<!-- Explicit Path — equivalent to above -->
<Label Text="{Binding Path=Name}" />
```

### Setting BindingContext

**In code-behind** — the most common pattern for pages:

```csharp
// MainPage.xaml.cs
public MainPage()
{
    InitializeComponent();
    BindingContext = new MainViewModel();
}
```

**In XAML** — using `x:DataType` for compiled bindings (see Compiled Bindings section):

```xml
<ContentPage
    xmlns:vm="clr-namespace:MyApp.ViewModels"
    x:DataType="vm:MainViewModel">
    <ContentPage.BindingContext>
        <vm:MainViewModel />
    </ContentPage.BindingContext>
    ...
</ContentPage>
```

**Note**: Instantiating a ViewModel in XAML works for simple cases but prevents constructor injection. Prefer code-behind or a DI framework for production apps.

### Nested Property Binding

Use dot notation in the `Path` to navigate object graphs:

```xml
<!-- Binds to BindingContext.Address.Street -->
<Label Text="{Binding Address.Street}" />

<!-- Path keyword is optional when the path is the first positional argument -->
<Label Text="{Binding Address.City}" />
```

If any step in the chain is `null`, the binding silently produces no value (no exception). The target property keeps its default or last bound value.

### Binding to Self (RelativeSource)

Use `{RelativeSource Self}` to bind a property of an element to another property on the same element:

```xml
<!-- Bind the tooltip to the element's own Text property -->
<Label Text="Hover me"
       ToolTipProperties.Text="{Binding Text, Source={RelativeSource Self}}" />
```

### Binding to an Ancestor

Use `RelativeSource` with `AncestorType` to walk up the visual tree to a containing element:

```xml
<!-- Inside a ListView DataTemplate: bind to the page's ViewModel command -->
<ListView ItemsSource="{Binding Items}">
    <ListView.ItemTemplate>
        <DataTemplate>
            <ViewCell>
                <Button Text="Delete"
                        Command="{Binding DeleteCommand,
                                  Source={RelativeSource AncestorType={x:Type ContentPage}}}" />
            </ViewCell>
        </DataTemplate>
    </ListView.ItemTemplate>
</ListView>
```

This avoids having to pass the parent ViewModel down through the item data model.

______________________________________________________________________

## Binding Modes

| Mode             | Direction              | Default for                                                                                           |
| ---------------- | ---------------------- | ----------------------------------------------------------------------------------------------------- |
| `OneWay`         | Source → Target        | Most read-display properties (`Label.Text`, `Image.Source`)                                           |
| `TwoWay`         | Source ↔ Target        | Input controls: `Entry.Text`, `Editor.Text`, `Slider.Value`, `Switch.IsToggled`, `CheckBox.IsChecked` |
| `OneWayToSource` | Target → Source        | Rarely needed; pushes a view-generated value back to the VM                                           |
| `OneTime`        | Source → Target (once) | Static data that never changes; cheapest at runtime                                                   |

### Explicit Mode

```xml
<!-- Force TwoWay on a Label (unusual but valid) -->
<Label Text="{Binding UserName, Mode=TwoWay}" />

<!-- Force OneTime on an Entry to capture initial value only -->
<Entry Text="{Binding DefaultText, Mode=OneTime}" />
```

If you omit `Mode`, MAUI uses the property's registered default mode. Entry.Text defaults to TwoWay so the ViewModel receives keystrokes automatically.

______________________________________________________________________

## INotifyPropertyChanged

For the binding system to react to model/ViewModel changes, the source object must implement `INotifyPropertyChanged`.

### Manual Implementation

```csharp
using System.ComponentModel;
using System.Runtime.CompilerServices;

public class MainViewModel : INotifyPropertyChanged
{
    public event PropertyChangedEventHandler? PropertyChanged;

    protected void OnPropertyChanged([CallerMemberName] string? propertyName = null)
        => PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));

    private string _userName = string.Empty;
    public string UserName
    {
        get => _userName;
        set
        {
            if (_userName == value) return;
            _userName = value;
            OnPropertyChanged(); // CallerMemberName injects "UserName"
        }
    }
}
```

`[CallerMemberName]` on the helper method means you do not need to hard-code the property name string.

### SetProperty Helper Pattern

A common refinement — extracted to a base class so every property setter is a one-liner:

```csharp
public class ObservableObject : INotifyPropertyChanged
{
    public event PropertyChangedEventHandler? PropertyChanged;

    protected bool SetProperty<T>(
        ref T backingField,
        T value,
        [CallerMemberName] string? propertyName = null)
    {
        if (EqualityComparer<T>.Default.Equals(backingField, value))
            return false;

        backingField = value;
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
        return true;
    }
}

// Usage in a derived ViewModel:
public class ProductViewModel : ObservableObject
{
    private decimal _price;
    public decimal Price
    {
        get => _price;
        set => SetProperty(ref _price, value);
    }
}
```

`SetProperty` returns `true` if the value actually changed, which lets you chain dependent notifications:

```csharp
public decimal Price
{
    get => _price;
    set
    {
        if (SetProperty(ref _price, value))
            OnPropertyChanged(nameof(FormattedPrice)); // notify derived property
    }
}

public string FormattedPrice => $"${_price:F2}";
```

### CommunityToolkit.Mvvm Source Generator

For .NET MAUI projects, `CommunityToolkit.Mvvm` provides source-generator-based observable objects that eliminate the boilerplate entirely:

```csharp
using CommunityToolkit.Mvvm.ComponentModel;

[ObservableObject]
public partial class MainViewModel
{
    [ObservableProperty]
    private string _userName = string.Empty; // generates UserName property with INPC

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(FullName))]
    private string _firstName = string.Empty;

    [ObservableProperty]
    private string _lastName = string.Empty;

    public string FullName => $"{FirstName} {LastName}";
}
```

The generator produces the property, backing field, `SetProperty` call, and any `[NotifyPropertyChangedFor]` cross-notifications.

### ObservableCollection<T>

For lists, use `ObservableCollection<T>` — it fires `CollectionChanged` when items are added, removed, or moved, and the `CollectionView`/`ListView` bindings respond automatically:

```csharp
public ObservableCollection<Product> Products { get; } = [];

public void AddProduct(Product p) => Products.Add(p);     // UI updates
public void RemoveProduct(Product p) => Products.Remove(p); // UI updates
```

**Important**: Replacing the collection property itself (assigning a new list) requires `OnPropertyChanged(nameof(Products))` — only mutations on the existing collection are tracked automatically.

______________________________________________________________________

## Compiled Bindings

### What They Are

By default, MAUI binding resolution is reflection-based at runtime: the string `"UserName"` in `{Binding UserName}` is looked up via reflection each time. **Compiled bindings** replace this with compile-time generated accessor code — faster at runtime and caught as a compile error rather than a silent binding failure.

Compiled bindings are enabled by setting `x:DataType` on an element. This is not a separate markup extension for the binding itself — it is a type annotation that tells the XAML compiler what type the `BindingContext` will be, enabling it to validate paths and generate typed accessors.

### x:DataType on a Page

```xml
<ContentPage
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
    xmlns:vm="clr-namespace:MyApp.ViewModels"
    x:Class="MyApp.Views.MainPage"
    x:DataType="vm:MainViewModel">

    <VerticalStackLayout Padding="16" Spacing="8">
        <!-- Compiler verifies that MainViewModel has a 'Title' property -->
        <Label Text="{Binding Title}" FontSize="24" />

        <!-- Compiler verifies 'UserName' property exists -->
        <Entry Text="{Binding UserName}" Placeholder="Enter name" />

        <!-- Compile error if 'NonExistentProp' does not exist on MainViewModel -->
        <!-- <Label Text="{Binding NonExistentProp}" /> -->
    </VerticalStackLayout>
</ContentPage>
```

### x:DataType on a DataTemplate

`x:DataType` can be (and often must be) set locally on a `DataTemplate` because the items have a different type from the page's ViewModel:

```xml
<ContentPage
    xmlns:vm="clr-namespace:MyApp.ViewModels"
    xmlns:model="clr-namespace:MyApp.Models"
    x:DataType="vm:MainViewModel">

    <CollectionView ItemsSource="{Binding Products}">
        <CollectionView.ItemTemplate>
            <!-- x:DataType changes to the item type inside the DataTemplate -->
            <DataTemplate x:DataType="model:Product">
                <Grid Padding="8">
                    <!-- Compiler checks against Product, not MainViewModel -->
                    <Label Text="{Binding Name}" />
                    <Label Grid.Column="1"
                           Text="{Binding Price, StringFormat='${0:F2}'}" />
                </Grid>
            </DataTemplate>
        </CollectionView.ItemTemplate>
    </CollectionView>
</ContentPage>
```

### Disabling Compiled Bindings Locally

If a binding must remain dynamic (e.g., binding to an object whose type is not known at compile time), set `x:DataType="{x:Null}"` on that element to revert to reflection:

```xml
<Label Text="{Binding DynamicValue}" x:DataType="{x:Null}" />
```

### Comparison: Reflection Binding vs Compiled Binding

| Aspect          | Reflection binding             | Compiled binding (`x:DataType`)            |
| --------------- | ------------------------------ | ------------------------------------------ |
| Path validation | Runtime (silent fail)          | Compile time (build error)                 |
| Performance     | Slower (reflection per access) | Faster (generated code)                    |
| Null safety     | No warning                     | No null-safety (still check at runtime)    |
| Syntax change   | None                           | Add `x:DataType` to element                |
| `{x:Bind}`      | —                              | Not applicable — `{x:Bind}` is WinUI3 only |

______________________________________________________________________

## IValueConverter

A value converter transforms a bound value between the source type and the target type. Use one when `StringFormat` is insufficient or when the conversion is conditional.

### Interface

```csharp
public interface IValueConverter
{
    // Called when source → target (reading the binding)
    object? Convert(object? value, Type targetType, object? parameter, CultureInfo culture);

    // Called when target → source (TwoWay/OneWayToSource only)
    object? ConvertBack(object? value, Type targetType, object? parameter, CultureInfo culture);
}
```

Both methods receive:

- `value` — the incoming value to convert
- `targetType` — the expected output type
- `parameter` — an optional `ConverterParameter` from XAML
- `culture` — the current UI culture

### BoolToColorConverter Example

```csharp
using System.Globalization;

namespace MyApp.Converters;

public class BoolToColorConverter : IValueConverter
{
    public Color TrueColor { get; set; } = Colors.Green;
    public Color FalseColor { get; set; } = Colors.Red;

    public object Convert(object? value, Type targetType, object? parameter, CultureInfo culture)
        => value is true ? TrueColor : FalseColor;

    public object ConvertBack(object? value, Type targetType, object? parameter, CultureInfo culture)
        => throw new NotImplementedException();
}
```

### InvertBoolConverter Example

```csharp
public class InvertBoolConverter : IValueConverter
{
    public object Convert(object? value, Type targetType, object? parameter, CultureInfo culture)
        => value is bool b ? !b : value;

    public object ConvertBack(object? value, Type targetType, object? parameter, CultureInfo culture)
        => value is bool b ? !b : value;
}
```

### Registering and Using Converters

Declare the converter as a resource in XAML, then reference it with `{StaticResource}`:

```xml
<ContentPage
    xmlns:conv="clr-namespace:MyApp.Converters"
    x:DataType="vm:MainViewModel">

    <ContentPage.Resources>
        <conv:BoolToColorConverter x:Key="StatusColor"
                                   TrueColor="Green"
                                   FalseColor="Red" />
        <conv:InvertBoolConverter x:Key="InvertBool" />
    </ContentPage.Resources>

    <!-- BackgroundColor driven by IsValid boolean on the ViewModel -->
    <Entry Text="{Binding Email}"
           BackgroundColor="{Binding IsEmailValid,
                             Converter={StaticResource StatusColor}}" />

    <!-- IsBusy inverted: show content when NOT busy -->
    <VerticalStackLayout IsVisible="{Binding IsBusy,
                                     Converter={StaticResource InvertBool}}">
        ...
    </VerticalStackLayout>
</ContentPage>
```

### ConverterParameter

Pass a constant value to `ConvertBack` or to parameterize conversion logic:

```xml
<Label TextColor="{Binding Status,
                   Converter={StaticResource StatusToColor},
                   ConverterParameter='Active'}" />
```

In the converter:

```csharp
public object Convert(object? value, Type targetType, object? parameter, CultureInfo culture)
{
    var targetStatus = parameter as string;
    return value?.ToString() == targetStatus ? Colors.Green : Colors.Gray;
}
```

`ConverterParameter` is always passed as the raw XAML string. Cast or parse it inside the converter.

### Registering Converters App-Wide

For converters used throughout the app, declare them in `App.xaml`:

```xml
<!-- App.xaml -->
<Application.Resources>
    <ResourceDictionary>
        <conv:InvertBoolConverter x:Key="InvertBool" />
        <conv:BoolToColorConverter x:Key="StatusColor" />
    </ResourceDictionary>
</Application.Resources>
```

They are then available on every page without redeclaring.

______________________________________________________________________

## StringFormat

`StringFormat` applies a .NET format string to the bound value without requiring a converter. The bound value is passed as `{0}`.

```xml
<!-- Currency -->
<Label Text="{Binding Price, StringFormat='${0:F2}'}" />

<!-- Date -->
<Label Text="{Binding CreatedAt, StringFormat='{0:MMM dd, yyyy}'}" />

<!-- Percentage -->
<Label Text="{Binding Progress, StringFormat='{0:P0}'}" />

<!-- Integer with label prefix -->
<Label Text="{Binding ItemCount, StringFormat='Items in cart: {0}'}" />

<!-- Padded number -->
<Label Text="{Binding OrderNumber, StringFormat='Order #{0:D6}'}" />
```

**Gotcha**: When the format string starts with `{`, XAML's parser may misread it as a markup extension. Prefix the string with a single space or wrap it in single quotes (MAUI tolerates both):

```xml
<!-- Potential parse error: starts with { -->
<Label Text="{Binding Value, StringFormat='{0:F2} kg'}" />  <!-- OK in MAUI -->

<!-- Safe alternative with leading space -->
<Label Text="{Binding Value, StringFormat=' {0:F2} kg'}" />
```

`StringFormat` only applies in the `OneWay` direction. It is not applied when writing back (`TwoWay`/`OneWayToSource`).

______________________________________________________________________

## MultiBinding

`MultiBinding` aggregates multiple source properties into a single target value via an `IMultiValueConverter`.

### IMultiValueConverter Interface

```csharp
public interface IMultiValueConverter
{
    object? Convert(object?[] values, Type targetType, object? parameter, CultureInfo culture);
    object?[] ConvertBack(object? value, Type[] targetTypes, object? parameter, CultureInfo culture);
}
```

`values` is an array matching the order of `<Binding>` elements declared inside the `MultiBinding`.

### Example: Full Name from Two Properties

```csharp
public class FullNameConverter : IMultiValueConverter
{
    public object Convert(object?[] values, Type targetType, object? parameter, CultureInfo culture)
    {
        var first = values[0] as string ?? string.Empty;
        var last  = values[1] as string ?? string.Empty;
        return $"{first} {last}".Trim();
    }

    public object?[] ConvertBack(object? value, Type[] targetTypes, object? parameter, CultureInfo culture)
        => throw new NotImplementedException();
}
```

```xml
<ContentPage.Resources>
    <conv:FullNameConverter x:Key="FullName" />
</ContentPage.Resources>

<Label>
    <Label.Text>
        <MultiBinding Converter="{StaticResource FullName}">
            <Binding Path="FirstName" />
            <Binding Path="LastName" />
        </MultiBinding>
    </Label.Text>
</Label>
```

### Example: Enable Button When Both Fields Are Non-Empty

```csharp
public class AllNonEmptyConverter : IMultiValueConverter
{
    public object Convert(object?[] values, Type targetType, object? parameter, CultureInfo culture)
        => values.All(v => v is string s && !string.IsNullOrWhiteSpace(s));

    public object?[] ConvertBack(object? value, Type[] targetTypes, object? parameter, CultureInfo culture)
        => throw new NotImplementedException();
}
```

```xml
<Button Text="Submit">
    <Button.IsEnabled>
        <MultiBinding Converter="{StaticResource AllNonEmpty}">
            <Binding Path="Email" />
            <Binding Path="Password" />
        </MultiBinding>
    </Button.IsEnabled>
</Button>
```

**Note**: `MultiBinding` requires property element syntax — it cannot be expressed as an attribute-value markup extension.

______________________________________________________________________

## Common Binding Pitfalls

### 1. Null BindingContext

If `BindingContext` is not set (or is `null`), all bindings silently produce nothing. No exception is thrown.

```csharp
// Mistake: BindingContext set after InitializeComponent but from async callback
public MainPage()
{
    InitializeComponent();
    // BindingContext not set yet — bindings fire with null context
}

protected override async void OnAppearing()
{
    base.OnAppearing();
    BindingContext = await LoadViewModelAsync(); // too late for initial render
}
```

**Fix**: Set `BindingContext` synchronously in the constructor, or set it before `InitializeComponent()` is complete. If async initialization is required, set the `BindingContext` to a synchronously constructed ViewModel first, then populate its properties asynchronously.

### 2. Binding to Non-INPC Properties

If the source property does not raise `PropertyChanged`, the binding fires once at creation time but never updates afterward — a silent failure:

```csharp
// Silent binding failure: no INPC
public class OrderSummary
{
    public decimal Total { get; set; }  // changing Total does NOT update the UI
}
```

**Fix**: Implement `INotifyPropertyChanged` (see above) or use `ObservableObject` from CommunityToolkit.Mvvm.

### 3. TwoWay on a Read-Only or Computed Property

```csharp
// Bug: FullName has no setter; TwoWay binding will throw at runtime
public string FullName => $"{FirstName} {LastName}";
```

```xml
<!-- TwoWay mode on a read-only property → runtime BindingException -->
<Entry Text="{Binding FullName, Mode=TwoWay}" />
```

**Fix**: Use `OneWay` for computed/read-only properties. Only use `TwoWay` on properties with both a `get` and a `set`.

### 4. Replacing ObservableCollection vs Mutating It

```csharp
// Bug: reassigning does not automatically notify without OnPropertyChanged
Products = new ObservableCollection<Product>(newItems);

// Fix A: mutate the existing collection
Products.Clear();
foreach (var item in newItems) Products.Add(item);

// Fix B: reassign AND raise PropertyChanged
Products = new ObservableCollection<Product>(newItems);
OnPropertyChanged(nameof(Products));
```

### 5. StringFormat on a TwoWay Binding

`StringFormat` formats the value going to the UI (source → target), but when the user edits the `Entry` and the value flows back (target → source), the format string is not applied in reverse. The raw string typed by the user is sent to the source. Use a converter with `ConvertBack` if you need symmetric formatting.

### 6. x:DataType Mismatch

If `x:DataType` does not match the actual runtime `BindingContext` type, bindings that were compiled against the declared type may fail at runtime or produce `BindingExpression path error` messages in the output log. Always ensure the type set in `x:DataType` is the actual type assigned to `BindingContext`.

______________________________________________________________________

## Key Decision Guide

| Situation                                    | Recommendation                                                     |
| -------------------------------------------- | ------------------------------------------------------------------ |
| Displaying a value from the ViewModel        | `{Binding PropertyName}` with `OneWay` mode                        |
| Two-way text input (Entry, Editor)           | `{Binding PropertyName}` — `TwoWay` is default                     |
| Read-only computed property                  | Always `OneWay` or `OneTime`; never `TwoWay`                       |
| Static value that never changes              | `OneTime` — cheapest, no listener registered                       |
| List of items that changes                   | `ObservableCollection<T>` as the source                            |
| Formatting a number or date                  | `StringFormat` first; use a converter only if logic is conditional |
| True/false visibility toggle                 | `InvertBoolConverter` or a `BoolToObjectConverter`                 |
| Combining multiple source values             | `MultiBinding` + `IMultiValueConverter`                            |
| Binding to same-element property             | `{RelativeSource Self}`                                            |
| Binding inside DataTemplate to parent VM     | `{RelativeSource AncestorType=...}`                                |
| Binding validation / typo-proofing           | `x:DataType` (compiled bindings) — always prefer in new pages      |
| Unknown source type at compile time          | Omit `x:DataType` or set `x:DataType="{x:Null}"` locally           |
| Theme-switching resources                    | `{DynamicResource}` over `{StaticResource}`                        |
| Fixed resources that never change at runtime | `{StaticResource}` — faster than `{DynamicResource}`               |

______________________________________________________________________

## Quick Reference

```xml
<!-- Minimal MAUI page with compiled bindings and common patterns -->
<ContentPage
    xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
    xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
    xmlns:vm="clr-namespace:MyApp.ViewModels"
    xmlns:conv="clr-namespace:MyApp.Converters"
    x:Class="MyApp.Views.MainPage"
    x:DataType="vm:MainViewModel">

    <ContentPage.Resources>
        <conv:InvertBoolConverter x:Key="InvertBool" />
    </ContentPage.Resources>

    <VerticalStackLayout Padding="16" Spacing="12">

        <!-- OneWay (default) — display only -->
        <Label Text="{Binding Title}" FontSize="20" FontAttributes="Bold" />

        <!-- TwoWay (default for Entry) — editable -->
        <Entry Text="{Binding UserName}" Placeholder="Username" />

        <!-- StringFormat -->
        <Label Text="{Binding TotalPrice, StringFormat='Total: ${0:F2}'}" />

        <!-- Converter -->
        <ActivityIndicator IsRunning="{Binding IsBusy}" />
        <VerticalStackLayout IsVisible="{Binding IsBusy, Converter={StaticResource InvertBool}}">
            <Label Text="Content visible when not busy" />
        </VerticalStackLayout>

        <!-- Command binding (no Mode needed — commands are OneTime by convention) -->
        <Button Text="Save" Command="{Binding SaveCommand}" />

        <!-- Ancestor binding inside CollectionView -->
        <CollectionView ItemsSource="{Binding Items}">
            <CollectionView.ItemTemplate>
                <DataTemplate x:DataType="vm:ItemViewModel">
                    <Label Text="{Binding Name}" />
                </DataTemplate>
            </CollectionView.ItemTemplate>
        </CollectionView>

    </VerticalStackLayout>
</ContentPage>
```

Use `x:DataType` on every `DataTemplate` and root page to enable compiled bindings — this catches binding path errors at compile time and eliminates runtime reflection overhead.
