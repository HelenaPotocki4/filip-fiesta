# .NET MAUI Controls & Layouts Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, Controls, Layouts, CollectionView, Grid, StackLayout, FlexLayout, Label, Button, Entry, Border
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Reference guide for the core .NET MAUI controls and layout containers targeting .NET 8 and .NET 9. Covers display controls, input controls, buttons, collection views, layout containers, spacing/padding/margin semantics, and a quick decision guide.

Related guides: [MAUI XAML & Data Binding](MAUI_XAML_DATA_BINDING_GUIDE.md) · [MAUI MVVM Community Toolkit](MAUI_MVVM_COMMUNITY_TOOLKIT_GUIDE.md) · [MAUI Shell & Navigation](MAUI_SHELL_NAVIGATION_GUIDE.md)

______________________________________________________________________

## Core Display Controls

### Label

Displays read-only text. The most frequently used display control.

```xml
<Label Text="Hello, World!"
       FontSize="18"
       FontAttributes="Bold"
       TextColor="#333333"
       LineBreakMode="WordWrap"
       HorizontalOptions="Start" />
```

| Property                  | Type             | Notes                                                                                                                        |
| ------------------------- | ---------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `Text`                    | `string`         | Plain text content                                                                                                           |
| `FontSize`                | `double`         | Device-independent units; named sizes: `Micro`, `Small`, `Medium`, `Large`, `Body`, `Caption`, `Header`, `Subtitle`, `Title` |
| `FontAttributes`          | `FontAttributes` | `None`, `Bold`, `Italic`, `Bold,Italic`                                                                                      |
| `TextColor`               | `Color`          | Foreground color                                                                                                             |
| `LineBreakMode`           | `LineBreakMode`  | `NoWrap`, `WordWrap`, `CharacterWrap`, `HeadTruncation`, `TailTruncation`, `MiddleTruncation`                                |
| `MaxLines`                | `int`            | Clamp the number of visible lines                                                                                            |
| `HorizontalTextAlignment` | `TextAlignment`  | `Start`, `Center`, `End`                                                                                                     |

**`FormattedString` with `Span`** — mix font styles, colours, and gestures within one `Label`:

```xml
<Label>
    <Label.FormattedText>
        <FormattedString>
            <Span Text="Normal text " />
            <Span Text="bold red"
                  FontAttributes="Bold"
                  TextColor="Red" />
            <Span Text=" and a " />
            <Span Text="tappable link"
                  TextColor="Blue"
                  TextDecorations="Underline">
                <Span.GestureRecognizers>
                    <TapGestureRecognizer Command="{Binding OpenLinkCommand}" />
                </Span.GestureRecognizers>
            </Span>
        </FormattedString>
    </Label.FormattedText>
</Label>
```

Each `Span` supports `Text`, `FontSize`, `FontAttributes`, `TextColor`, `BackgroundColor`, `TextDecorations`, and `GestureRecognizers`.

______________________________________________________________________

### Image

Displays raster or vector images.

```xml
<!-- URI (downloaded at runtime) -->
<Image Source="https://example.com/logo.png"
       Aspect="AspectFit"
       HeightRequest="120" />

<!-- App package resource (placed in Resources/Images/) -->
<Image Source="logo.png"
       Aspect="AspectFill" />

<!-- Embedded resource (Build Action = EmbeddedResource) -->
<Image>
    <Image.Source>
        <StreamImageSource>
            <!-- resolved in code-behind or converter -->
        </StreamImageSource>
    </Image.Source>
</Image>
```

| `Aspect` value | Behaviour                                    |
| -------------- | -------------------------------------------- |
| `AspectFit`    | Letterbox — whole image visible, no cropping |
| `AspectFill`   | Pan-and-scan — fills bounds, crops edges     |
| `Fill`         | Stretches to fill exactly — may distort      |

**Animated GIF** — set `IsAnimationPlaying` to start/stop:

```xml
<Image Source="loading.gif"
       IsAnimationPlaying="True"
       WidthRequest="48"
       HeightRequest="48" />
```

C# code-behind equivalent:

```csharp
var image = new Image
{
    Source = ImageSource.FromUri(new Uri("https://example.com/logo.png")),
    Aspect = Aspect.AspectFit,
    HeightRequest = 120
};
```

______________________________________________________________________

## Input Controls

### Entry

Single-line text input.

```xml
<Entry Placeholder="Enter your name"
       Text="{Binding UserName}"
       Keyboard="Default"
       MaxLength="100"
       ReturnType="Next"
       Completed="OnEntryCompleted" />

<!-- Password field -->
<Entry Placeholder="Password"
       IsPassword="True"
       Text="{Binding Password}"
       ReturnType="Done" />
```

| Property                | Notes                                                                             |
| ----------------------- | --------------------------------------------------------------------------------- |
| `Text`                  | Bindable current text                                                             |
| `Placeholder`           | Hint shown when empty                                                             |
| `Keyboard`              | `Default`, `Text`, `Numeric`, `Telephone`, `Url`, `Email`, `Chat`                 |
| `MaxLength`             | Max character count (-1 = unlimited)                                              |
| `IsPassword`            | Masks input                                                                       |
| `ReturnType`            | Soft-keyboard return key label: `Default`, `Done`, `Go`, `Next`, `Search`, `Send` |
| `IsReadOnly`            | Prevents editing without disabling                                                |
| `ClearButtonVisibility` | `Never`, `WhileEditing`                                                           |

`Completed` event fires when the user presses the return key. Use `ReturnCommand` / `ReturnCommandParameter` in MVVM.

______________________________________________________________________

### Editor

Multi-line text input.

```xml
<Editor Text="{Binding Notes}"
        Placeholder="Add notes..."
        AutoSize="TextChanges"
        MaxLength="500"
        HeightRequest="120" />
```

`AutoSize` values: `Disabled` (fixed height), `TextChanges` (grows as user types).

______________________________________________________________________

### SearchBar

Combines an `Entry` with a search button.

```xml
<SearchBar Placeholder="Search items..."
           Text="{Binding SearchQuery}"
           SearchCommand="{Binding SearchCommand}"
           SearchButtonPressed="OnSearchButtonPressed" />
```

`SearchCommand` executes when the user taps the search button or presses the return key. `TextChanged` fires on every keystroke.

______________________________________________________________________

### Switch

Binary on/off toggle.

```xml
<Switch IsToggled="{Binding IsEnabled}"
        Toggled="OnSwitchToggled"
        OnColor="Green"
        ThumbColor="White" />
```

`Toggled` event carries `ToggledEventArgs.Value` (the new `bool` state).

______________________________________________________________________

### CheckBox

```xml
<CheckBox IsChecked="{Binding AcceptTerms}"
          Color="DodgerBlue"
          CheckedChanged="OnCheckBoxChanged" />
```

Often paired with a `Label` inside a `HorizontalStackLayout`:

```xml
<HorizontalStackLayout Spacing="8" VerticalOptions="Center">
    <CheckBox IsChecked="{Binding AcceptTerms}" />
    <Label Text="I accept the terms and conditions"
           VerticalOptions="Center" />
</HorizontalStackLayout>
```

______________________________________________________________________

### Slider

Selects a value from a continuous range.

```xml
<Slider Minimum="0"
        Maximum="100"
        Value="{Binding Volume}"
        ValueChanged="OnSliderValueChanged" />
```

`ValueChanged` provides `ValueChangedEventArgs` with `OldValue` and `NewValue`.

______________________________________________________________________

### Stepper

Selects a value from a discrete range using increment/decrement buttons.

```xml
<Stepper Minimum="1"
         Maximum="10"
         Increment="1"
         Value="{Binding Quantity}"
         ValueChanged="OnStepperValueChanged" />
```

Typically shown alongside a `Label` displaying the current value:

```xml
<HorizontalStackLayout Spacing="8">
    <Stepper Minimum="0" Maximum="99" Value="{Binding Count}" />
    <Label Text="{Binding Count, StringFormat='Qty: {0}'}"
           VerticalOptions="Center" />
</HorizontalStackLayout>
```

______________________________________________________________________

### DatePicker and TimePicker

```xml
<!-- Date only -->
<DatePicker Date="{Binding SelectedDate}"
            MinimumDate="2020-01-01"
            MaximumDate="2030-12-31"
            Format="D" />

<!-- Time only -->
<TimePicker Time="{Binding SelectedTime}"
            Format="t" />
```

`DatePicker.Date` binds to `System.DateTime`; `TimePicker.Time` binds to `System.TimeSpan`.

______________________________________________________________________

### Picker

Dropdown selection from a list.

```xml
<Picker Title="Select a country"
        ItemsSource="{Binding Countries}"
        SelectedItem="{Binding SelectedCountry}"
        SelectedIndex="{Binding SelectedCountryIndex}"
        SelectedIndexChanged="OnPickerChanged" />
```

For a list of objects, use `ItemDisplayBinding` to specify which property to display:

```xml
<Picker ItemsSource="{Binding Products}"
        ItemDisplayBinding="{Binding Name}"
        SelectedItem="{Binding SelectedProduct}" />
```

`SelectedItem` is of type `object` — cast in the ViewModel or use a typed binding converter. `SelectedIndex` is `-1` when nothing is selected.

______________________________________________________________________

## Button Controls

### Button

The standard tappable button.

```xml
<Button Text="Save"
        Command="{Binding SaveCommand}"
        Clicked="OnSaveClicked"
        BackgroundColor="DodgerBlue"
        TextColor="White"
        CornerRadius="8"
        Padding="16,8" />
```

`Command` is preferred over `Clicked` in MVVM. The button is automatically disabled when `Command.CanExecute` returns `false`.

**Button with icon** — place image next to text using `ImageSource` and `ContentLayout`:

```xml
<Button Text="Upload"
        ImageSource="upload_icon.png"
        ContentLayout="Left, 8"
        Command="{Binding UploadCommand}" />
```

`ContentLayout` is `ButtonContentLayout`: position (`Left`, `Right`, `Top`, `Bottom`) and spacing.

______________________________________________________________________

### ImageButton

An image that behaves like a button — no text, image only.

```xml
<ImageButton Source="close_icon.png"
             Command="{Binding CloseCommand}"
             WidthRequest="44"
             HeightRequest="44"
             Padding="8"
             Aspect="AspectFit" />
```

Use `ImageButton` instead of wrapping an `Image` in a `TapGestureRecognizer` — it handles accessibility focus and pressed states correctly.

______________________________________________________________________

### RadioButton

Mutually exclusive selection within a group.

```xml
<VerticalStackLayout Spacing="8">
    <RadioButton Content="Option A"
                 GroupName="MyGroup"
                 Value="A"
                 IsChecked="True" />
    <RadioButton Content="Option B"
                 GroupName="MyGroup"
                 Value="B" />
    <RadioButton Content="Option C"
                 GroupName="MyGroup"
                 Value="C" />
</VerticalStackLayout>
```

All `RadioButton` controls sharing the same `GroupName` are treated as mutually exclusive. Read the checked value:

```csharp
private void OnRadioButtonCheckedChanged(object sender, CheckedChangedEventArgs e)
{
    if (e.Value && sender is RadioButton rb)
        SelectedOption = rb.Value?.ToString();
}
```

In MVVM, bind the `Value` of each button and use `CheckedChanged` to update the ViewModel, or use a `RadioButton` group with `RadioButtonGroup.GroupName` attached property on the parent container.

______________________________________________________________________

## Collection Controls

### CollectionView

The modern, preferred way to display scrollable lists and grids of data.

```xml
<CollectionView ItemsSource="{Binding Products}"
                SelectionMode="Single"
                SelectionChanged="OnSelectionChanged"
                EmptyView="No products found.">
    <CollectionView.ItemsLayout>
        <LinearItemsLayout Orientation="Vertical" ItemSpacing="8" />
    </CollectionView.ItemsLayout>
    <CollectionView.ItemTemplate>
        <DataTemplate x:DataType="model:Product">
            <Grid Padding="12" ColumnDefinitions="Auto,*,Auto">
                <Image Grid.Column="0"
                       Source="{Binding ThumbnailUrl}"
                       WidthRequest="48" HeightRequest="48"
                       Aspect="AspectFill" />
                <VerticalStackLayout Grid.Column="1" Padding="8,0" Spacing="4">
                    <Label Text="{Binding Name}" FontAttributes="Bold" />
                    <Label Text="{Binding Description}"
                           TextColor="Gray"
                           LineBreakMode="TailTruncation"
                           MaxLines="2" />
                </VerticalStackLayout>
                <Label Grid.Column="2"
                       Text="{Binding Price, StringFormat='{0:C}'}"
                       VerticalOptions="Center" />
            </Grid>
        </DataTemplate>
    </CollectionView.ItemTemplate>
</CollectionView>
```

Key properties:

| Property                  | Notes                                                                            |
| ------------------------- | -------------------------------------------------------------------------------- |
| `ItemsSource`             | `IEnumerable` — bind to `ObservableCollection<T>` for live updates               |
| `ItemTemplate`            | `DataTemplate` — defines the visual for each item                                |
| `ItemsLayout`             | `LinearItemsLayout` (list) or `GridItemsLayout` (grid); default is vertical list |
| `SelectionMode`           | `None`, `Single`, `Multiple`                                                     |
| `SelectedItem`            | Bindable; `null` when nothing is selected                                        |
| `SelectedItems`           | `IList<object>` for `Multiple` mode                                              |
| `SelectionChanged`        | Event with `CurrentSelection` and `PreviousSelection`                            |
| `EmptyView`               | `string` or `View` shown when `ItemsSource` is empty                             |
| `Header` / `Footer`       | Pinned views above/below the list                                                |
| `RemainingItemsThreshold` | Fires `RemainingItemsThresholdReached` for infinite scroll                       |

### CollectionView — Layout Variants and Migration

**Horizontal list:**

```xml
<CollectionView ItemsSource="{Binding Categories}">
    <CollectionView.ItemsLayout>
        <LinearItemsLayout Orientation="Horizontal" ItemSpacing="12" />
    </CollectionView.ItemsLayout>
    <CollectionView.ItemTemplate>
        <DataTemplate x:DataType="model:Category">
            <Border StrokeShape="RoundRectangle 8"
                    Padding="16,8"
                    BackgroundColor="{Binding Color}">
                <Label Text="{Binding Name}" TextColor="White" />
            </Border>
        </DataTemplate>
    </CollectionView.ItemTemplate>
</CollectionView>
```

**Grid layout:**

```xml
<CollectionView ItemsSource="{Binding Photos}">
    <CollectionView.ItemsLayout>
        <GridItemsLayout Orientation="Vertical"
                         Span="3"
                         HorizontalItemSpacing="4"
                         VerticalItemSpacing="4" />
    </CollectionView.ItemsLayout>
    <CollectionView.ItemTemplate>
        <DataTemplate x:DataType="model:Photo">
            <Image Source="{Binding Url}" Aspect="AspectFill"
                   HeightRequest="120" />
        </DataTemplate>
    </CollectionView.ItemTemplate>
</CollectionView>
```

**Why `CollectionView` over `ListView`:**

| Feature                     | CollectionView                  | ListView                                             |
| --------------------------- | ------------------------------- | ---------------------------------------------------- |
| `ViewCell` wrapper required | No — templates render directly  | Yes — every item must be in a `ViewCell`             |
| Virtualization              | Built-in, always on             | On by default; bugs in some cell-recycling scenarios |
| Horizontal layout           | Yes, built-in                   | No (requires workaround)                             |
| Grid layout                 | Yes, `GridItemsLayout`          | No                                                   |
| Multiple selection          | Yes, `SelectionMode="Multiple"` | No                                                   |
| Pull-to-refresh             | Via `RefreshView` wrapper       | Built-in (but `RefreshView` is the modern approach)  |
| `EmptyView`                 | Built-in                        | Requires manual workaround                           |
| Header/Footer templates     | Built-in                        | Built-in                                             |
| Performance                 | Better — no cell recycling bugs | Older architecture, recycling issues                 |

`ListView` is not removed but should not be used in new code.

______________________________________________________________________

### CarouselView

Horizontally (or vertically) scrollable full-item pager. Built on `CollectionView`.

```xml
<CarouselView ItemsSource="{Binding Slides}"
              CurrentItem="{Binding CurrentSlide}"
              Position="{Binding CurrentPosition}"
              Loop="False">
    <CarouselView.ItemTemplate>
        <DataTemplate x:DataType="model:Slide">
            <Grid>
                <Image Source="{Binding ImageUrl}" Aspect="AspectFill" />
                <Label Text="{Binding Caption}"
                       VerticalOptions="End"
                       Padding="16"
                       BackgroundColor="#80000000"
                       TextColor="White"
                       FontSize="16" />
            </Grid>
        </DataTemplate>
    </CarouselView.ItemTemplate>
</CarouselView>
```

| Property             | Notes                                                     |
| -------------------- | --------------------------------------------------------- |
| `CurrentItem`        | Bound to the currently visible item object                |
| `Position`           | Zero-based index of the current item                      |
| `Loop`               | `True` wraps from last to first and back                  |
| `PeekAreaInsets`     | Shows edges of adjacent items                             |
| `NumberOfSideItems`  | How many adjacent items are partially visible (default 0) |
| `CurrentItemChanged` | Event when the user swipes to a new item                  |
| `PositionChanged`    | Event carrying the new index                              |

Add `IndicatorView` below for dot indicators:

```xml
<IndicatorView x:Name="indicatorView"
               IndicatorColor="LightGray"
               SelectedIndicatorColor="DodgerBlue"
               HorizontalOptions="Center" />

<CarouselView IndicatorView="indicatorView"
              ItemsSource="{Binding Slides}">
    ...
</CarouselView>
```

______________________________________________________________________

## Layout Containers

### VerticalStackLayout and HorizontalStackLayout

Stack children in a single direction. Prefer these over the legacy `StackLayout` with an `Orientation` property.

```xml
<!-- Vertical list of items -->
<VerticalStackLayout Spacing="12" Padding="16">
    <Label Text="Title" FontSize="24" FontAttributes="Bold" />
    <Label Text="Subtitle" TextColor="Gray" />
    <Button Text="Action" Command="{Binding DoSomethingCommand}" />
</VerticalStackLayout>

<!-- Horizontal row of controls -->
<HorizontalStackLayout Spacing="8" VerticalOptions="Center">
    <Image Source="icon.png" WidthRequest="24" HeightRequest="24" />
    <Label Text="Status: Active" VerticalOptions="Center" />
</HorizontalStackLayout>
```

**When to use `VerticalStackLayout` / `HorizontalStackLayout`:**

- A simple, linear sequence of items where order and direction are fixed.
- When you do not need alignment relative to a grid or percentage-based sizing.
- Prefer over `Grid` for simple forms, button rows, and icon+label combos.

**When NOT to use:**

- When children need to align with each other across rows (use `Grid`).
- When you need proportional or star-sized columns/rows (use `Grid`).
- When children should wrap to the next line (use `FlexLayout`).

______________________________________________________________________

### Grid

Arranges children in rows and columns. The most powerful layout for structured UIs.

```xml
<Grid RowDefinitions="Auto,*,60"
      ColumnDefinitions="*,2*,Auto"
      RowSpacing="8"
      ColumnSpacing="8"
      Padding="16">

    <!-- Row 0, Column 0 -->
    <Label Grid.Row="0" Grid.Column="0"
           Text="Name" VerticalOptions="Center" />

    <!-- Row 0, spans Columns 1 and 2 -->
    <Entry Grid.Row="0" Grid.Column="1" Grid.ColumnSpan="2"
           Text="{Binding Name}" />

    <!-- Row 1, spans all columns -->
    <Editor Grid.Row="1" Grid.Column="0" Grid.ColumnSpan="3"
            Text="{Binding Notes}" />

    <!-- Row 2, Column 2 -->
    <Button Grid.Row="2" Grid.Column="2"
            Text="Save"
            Command="{Binding SaveCommand}" />
</Grid>
```

**Size units:**

| Syntax | Meaning                                      |
| ------ | -------------------------------------------- |
| `*`    | Star — proportional share of remaining space |
| `2*`   | Double star — takes twice the `*` share      |
| `Auto` | Sizes to content                             |
| `60`   | Absolute device-independent units            |

Rows/Columns can be specified in compact string form (`"Auto,*,60"`) or as explicit elements:

```xml
<Grid>
    <Grid.RowDefinitions>
        <RowDefinition Height="Auto" />
        <RowDefinition Height="*" />
        <RowDefinition Height="60" />
    </Grid.RowDefinitions>
    <Grid.ColumnDefinitions>
        <ColumnDefinition Width="*" />
        <ColumnDefinition Width="2*" />
        <ColumnDefinition Width="Auto" />
    </Grid.ColumnDefinitions>
    ...
</Grid>
```

**Attached properties:**

| Property          | Default | Notes                     |
| ----------------- | ------- | ------------------------- |
| `Grid.Row`        | `0`     | Zero-based row index      |
| `Grid.Column`     | `0`     | Zero-based column index   |
| `Grid.RowSpan`    | `1`     | Number of rows to span    |
| `Grid.ColumnSpan` | `1`     | Number of columns to span |

Children without `Grid.Row` / `Grid.Column` land in row 0, column 0 — useful for overlapping views.

**Performance note:** Deeply nested `Grid` layouts (Grid inside Grid inside Grid) add measure/arrange passes. Flatten where possible. A `Grid` with absolute sizes is faster than one with mixed star and `Auto` because it skips the two-pass measure cycle.

______________________________________________________________________

### FlexLayout

CSS Flexbox ported to MAUI. Best when content count is dynamic or items need to wrap.

```xml
<FlexLayout Direction="Row"
             Wrap="Wrap"
             JustifyContent="Start"
             AlignItems="Center"
             AlignContent="Start">

    <Border StrokeShape="RoundRectangle 16"
            Padding="12,6"
            BackgroundColor="LightBlue"
            Margin="4">
        <Label Text="Tag One" />
    </Border>

    <Border StrokeShape="RoundRectangle 16"
            Padding="12,6"
            BackgroundColor="LightGreen"
            Margin="4">
        <Label Text="Tag Two" />
    </Border>

    <Border StrokeShape="RoundRectangle 16"
            Padding="12,6"
            BackgroundColor="LightCoral"
            Margin="4">
        <Label Text="Tag Three" />
    </Border>
</FlexLayout>
```

**`FlexLayout` properties:**

| Property         | Values                                                                 | Notes                                            |
| ---------------- | ---------------------------------------------------------------------- | ------------------------------------------------ |
| `Direction`      | `Row`, `Column`, `RowReverse`, `ColumnReverse`                         | Main axis direction                              |
| `Wrap`           | `NoWrap`, `Wrap`, `Reverse`                                            | Whether items wrap to the next line              |
| `JustifyContent` | `Start`, `End`, `Center`, `SpaceBetween`, `SpaceAround`, `SpaceEvenly` | Alignment along main axis                        |
| `AlignItems`     | `Start`, `End`, `Center`, `Stretch`                                    | Alignment of each line's items on the cross axis |
| `AlignContent`   | `Start`, `End`, `Center`, `Stretch`, `SpaceBetween`, `SpaceAround`     | Multi-line alignment on cross axis               |

**Per-child attached properties:**

```xml
<!-- This child grows to fill remaining space -->
<Entry FlexLayout.Grow="1" Placeholder="Search..." />

<!-- This child aligns itself independently -->
<Button FlexLayout.AlignSelf="End" Text="Go" />
```

| Attached property      | Type            | Notes                                                        |
| ---------------------- | --------------- | ------------------------------------------------------------ |
| `FlexLayout.Grow`      | `float`         | Proportion of free space this child claims (`0` = no growth) |
| `FlexLayout.Shrink`    | `float`         | How much this child shrinks when space is tight              |
| `FlexLayout.AlignSelf` | `FlexAlignSelf` | Overrides `AlignItems` for this child                        |
| `FlexLayout.Basis`     | `FlexBasis`     | Initial main-axis size before grow/shrink                    |
| `FlexLayout.Order`     | `int`           | Visual order override                                        |

**CSS Flexbox mental model:** `Direction=Row` is `flex-direction: row`, `Wrap=Wrap` is `flex-wrap: wrap`, `JustifyContent=SpaceBetween` is `justify-content: space-between`. If you know CSS Flexbox, you know `FlexLayout`.

______________________________________________________________________

### AbsoluteLayout

Places children at explicit positions and sizes. Use sparingly — exact pixel coordinates break at different screen sizes.

```xml
<AbsoluteLayout>
    <!-- Absolute position and size in device-independent units -->
    <BoxView AbsoluteLayout.LayoutBounds="0,0,200,100"
             AbsoluteLayout.LayoutFlags="None"
             Color="LightBlue" />

    <!-- Proportional position and size (0.0 – 1.0 relative to parent) -->
    <Label Text="Centered"
           AbsoluteLayout.LayoutBounds="0.5,0.5,-1,-1"
           AbsoluteLayout.LayoutFlags="PositionProportional"
           HorizontalOptions="Center" />
</AbsoluteLayout>
```

**`LayoutFlags` values:**

| Flag                   | Effect                                    |
| ---------------------- | ----------------------------------------- |
| `None`                 | All values in `LayoutBounds` are absolute |
| `PositionProportional` | X and Y are 0.0–1.0 fractions of parent   |
| `SizeProportional`     | Width and Height are 0.0–1.0 fractions    |
| `All`                  | X, Y, Width, Height all proportional      |

`-1` in Width or Height means "use the view's own size" (i.e., `AutoSize`).

Primary use case: overlapping views (e.g., a badge counter on an icon), badge overlays, or a draggable floating button. For most other scenarios, `Grid`, `VerticalStackLayout`, or `FlexLayout` is more maintainable.

______________________________________________________________________

## Container Controls

### Border

Wraps a single child view with a customisable stroke and background. **Replaces the deprecated `Frame`.**

```xml
<!-- Rounded card -->
<Border Stroke="#E0E0E0"
        StrokeThickness="1"
        StrokeShape="RoundRectangle 12"
        BackgroundColor="White"
        Padding="16"
        Margin="8">
    <VerticalStackLayout Spacing="8">
        <Label Text="Card Title" FontAttributes="Bold" />
        <Label Text="Card body text goes here." TextColor="Gray" />
    </VerticalStackLayout>
</Border>

<!-- Circular avatar -->
<Border StrokeShape="Ellipse"
        Stroke="Transparent"
        WidthRequest="64"
        HeightRequest="64">
    <Image Source="avatar.jpg" Aspect="AspectFill" />
</Border>
```

`StrokeShape` accepts:

- `Rectangle` — sharp corners
- `RoundRectangle 12` — 12dp uniform corner radius
- `RoundRectangle 4,8,12,16` — per-corner radii (top-left, top-right, bottom-right, bottom-left)
- `Ellipse` — oval/circle

`Frame` was deprecated in .NET MAUI and will be removed. Migrate `Frame` → `Border`:

```xml
<!-- Old (deprecated) -->
<Frame CornerRadius="8" HasShadow="False" Padding="16">...</Frame>

<!-- New -->
<Border StrokeShape="RoundRectangle 8" Padding="16">...</Border>
```

______________________________________________________________________

### ScrollView

Makes its single child scrollable. Wraps any content that may exceed the screen.

```xml
<ScrollView Orientation="Vertical">
    <VerticalStackLayout Spacing="16" Padding="16">
        <!-- long content here -->
    </VerticalStackLayout>
</ScrollView>
```

| Property      | Values                                      | Notes                       |
| ------------- | ------------------------------------------- | --------------------------- |
| `Orientation` | `Vertical`, `Horizontal`, `Both`, `Neither` | Default `Vertical`          |
| `Content`     | `View`                                      | The single scrollable child |

**Scroll programmatically:**

```csharp
// Scroll to a specific element
await myScrollView.ScrollToAsync(targetElement, ScrollToPosition.Start, animated: true);

// Scroll to a specific position
await myScrollView.ScrollToAsync(x: 0, y: 500, animated: true);
```

**Do NOT nest `ScrollView` inside `CollectionView` (or vice versa).** `CollectionView` manages its own virtualized scroll. Wrapping it in a `ScrollView` disables virtualization, causing all items to render at once and destroying performance. If you need content above/below a list, use `CollectionView.Header` and `CollectionView.Footer`.

______________________________________________________________________

### ContentView

Base class for reusable custom controls with a single `Content` property.

```csharp
// MyCard.xaml.cs
public partial class MyCard : ContentView
{
    public static readonly BindableProperty TitleProperty =
        BindableProperty.Create(nameof(Title), typeof(string), typeof(MyCard), string.Empty);

    public string Title
    {
        get => (string)GetValue(TitleProperty);
        set => SetValue(TitleProperty, value);
    }

    public MyCard() => InitializeComponent();
}
```

```xml
<!-- MyCard.xaml -->
<ContentView xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
             xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
             x:Class="MyApp.Controls.MyCard">
    <Border StrokeShape="RoundRectangle 12" Padding="16">
        <VerticalStackLayout>
            <Label Text="{Binding Title, Source={RelativeSource AncestorType={x:Type local:MyCard}}}"
                   FontAttributes="Bold" />
            <ContentPresenter />
        </VerticalStackLayout>
    </Border>
</ContentView>
```

Usage:

```xml
<controls:MyCard Title="My Section">
    <Label Text="This goes inside the card body." />
</controls:MyCard>
```

______________________________________________________________________

## Spacing, Padding, and Margin

Three distinct spacing mechanisms — understanding the difference prevents layout surprises.

### Definitions

| Property  | Where set                | What it controls                                                           |
| --------- | ------------------------ | -------------------------------------------------------------------------- |
| `Padding` | On a layout or container | Space **inside** the view, between its border and its children             |
| `Margin`  | On any `View`            | Space **outside** the view, between its outer edge and its siblings/parent |
| `Spacing` | On stack/flex layouts    | Space **between children** within the layout container                     |

```xml
<VerticalStackLayout Spacing="12" Padding="16">
    <!--
        Padding="16"  → 16dp gap between the StackLayout border and its children
        Spacing="12"  → 12dp gap between each pair of children
    -->
    <Button Text="First"
            Margin="0,0,0,8" />
    <!--
        Margin bottom=8 → 8dp extra space below this button specifically
        (adds on top of the Spacing="12" from the parent)
    -->
    <Button Text="Second" />
</VerticalStackLayout>
```

### Shorthand Syntax

All three properties accept `Thickness` using the same shorthand:

| Syntax      | Expands to                       |
| ----------- | -------------------------------- |
| `"16"`      | All four sides = 16              |
| `"16,8"`    | Left/Right = 16, Top/Bottom = 8  |
| `"8,4,8,4"` | Left=8, Top=4, Right=8, Bottom=4 |

```xml
<Label Padding="16"           /> <!-- all sides 16 -->
<Label Padding="16,8"         /> <!-- h=16, v=8 -->
<Label Padding="8,4,8,4"      /> <!-- L, T, R, B -->
<Label Margin="0,0,0,12"      /> <!-- bottom margin only -->
```

In C#:

```csharp
label.Padding = new Thickness(16);
label.Padding = new Thickness(16, 8);           // horizontal, vertical
label.Padding = new Thickness(8, 4, 8, 4);      // left, top, right, bottom
label.Margin  = new Thickness(0, 0, 0, 12);
```

______________________________________________________________________

## Key Decision Guide

### Which layout should I use?

| Scenario                                   | Recommended layout                 | Reason                                            |
| ------------------------------------------ | ---------------------------------- | ------------------------------------------------- |
| Simple vertical form or list of items      | `VerticalStackLayout`              | Minimal overhead; no row/column tracking          |
| Simple horizontal row of controls          | `HorizontalStackLayout`            | Same benefits as above                            |
| Form with aligned labels and inputs        | `Grid`                             | Labels and inputs line up across rows             |
| Dashboard with sections of different sizes | `Grid`                             | Star-sized rows/columns fill space proportionally |
| Tag cloud, chips, or wrapping items        | `FlexLayout` with `Wrap="Wrap"`    | Wraps to next line automatically                  |
| Navigation bar or toolbar row              | `FlexLayout` with `JustifyContent` | Easy spread/centre/end distribution               |
| Overlapping views or badges                | `Grid` (children share same cell)  | Children in row 0/col 0 naturally overlap         |
| Absolute pixel positioning                 | `AbsoluteLayout`                   | Last resort only — avoid for general UI           |

### CollectionView vs ListView

|                      | CollectionView          | ListView                          |
| -------------------- | ----------------------- | --------------------------------- |
| **Use for new code** | Yes                     | No                                |
| `ViewCell` required  | No                      | Yes                               |
| Horizontal scroll    | Yes                     | No                                |
| Grid layout          | Yes (`GridItemsLayout`) | No                                |
| Multiple selection   | Yes                     | No                                |
| `EmptyView` built-in | Yes                     | No                                |
| Virtualization       | Always on, reliable     | On, but with known recycling bugs |

### Label vs FormattedString/Span

| Need                               | Approach                                                             |
| ---------------------------------- | -------------------------------------------------------------------- |
| Single style throughout            | `Label.Text`                                                         |
| Mixed bold/colour/size in one line | `Label.FormattedText` with `Span` elements                           |
| Tappable text segments             | `Span` with `GestureRecognizers`                                     |
| Hyperlink-style text               | `Span` with `TextDecorations="Underline"` and `TapGestureRecognizer` |

### Border vs Frame

|                 | Border                                   | Frame                    |
| --------------- | ---------------------------------------- | ------------------------ |
| **Status**      | Current                                  | **Deprecated**           |
| Corner radius   | `StrokeShape="RoundRectangle N"`         | `CornerRadius="N"`       |
| Shape support   | Rectangle, RoundRectangle, Ellipse, Path | Rectangle only           |
| Shadow          | No built-in (use platform effects)       | `HasShadow` (unreliable) |
| Use in new code | Yes                                      | No — migrate to `Border` |

______________________________________________________________________

## Quick Reference: Common Layout Patterns

### Full-screen page with fixed header and footer

```xml
<Grid RowDefinitions="Auto,*,Auto">
    <!-- Header -->
    <Border Grid.Row="0" Padding="16" BackgroundColor="DodgerBlue">
        <Label Text="My App" TextColor="White" FontSize="20" FontAttributes="Bold" />
    </Border>

    <!-- Scrollable body -->
    <ScrollView Grid.Row="1">
        <VerticalStackLayout Spacing="12" Padding="16">
            <Label Text="Content goes here" />
        </VerticalStackLayout>
    </ScrollView>

    <!-- Footer -->
    <HorizontalStackLayout Grid.Row="2"
                           HorizontalOptions="Center"
                           Spacing="16"
                           Padding="16">
        <Button Text="Cancel" Command="{Binding CancelCommand}" />
        <Button Text="Confirm" Command="{Binding ConfirmCommand}" />
    </HorizontalStackLayout>
</Grid>
```

### Search bar above a list

```xml
<Grid RowDefinitions="Auto,*">
    <SearchBar Grid.Row="0"
               Placeholder="Search..."
               Text="{Binding SearchQuery}"
               SearchCommand="{Binding SearchCommand}" />

    <CollectionView Grid.Row="1"
                    ItemsSource="{Binding FilteredItems}">
        <CollectionView.ItemTemplate>
            <DataTemplate x:DataType="model:Item">
                <Label Text="{Binding Name}" Padding="16,12" />
            </DataTemplate>
        </CollectionView.ItemTemplate>
    </CollectionView>
</Grid>
```

### Pull-to-refresh list

```xml
<RefreshView Command="{Binding RefreshCommand}"
             IsRefreshing="{Binding IsRefreshing}">
    <CollectionView ItemsSource="{Binding Items}">
        <CollectionView.ItemTemplate>
            <DataTemplate x:DataType="model:Item">
                <Label Text="{Binding Name}" Padding="16,12" />
            </DataTemplate>
        </CollectionView.ItemTemplate>
    </CollectionView>
</RefreshView>
```

`RefreshView` wraps `CollectionView` (or any scrollable view) and adds pull-to-refresh. Bind `IsRefreshing` to reset the spinner when data loading completes.
