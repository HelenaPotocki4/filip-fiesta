# TM #31: `{StaticResource}` (and All XAML Markup Extensions) Cannot Be Used as Element Inner Text

**Date**: 2026-05-31

**Problem**: A MAUI `Colors.xaml` file used `{StaticResource}` as the text content of `<Color>` elements to create semantic aliases:

```xml
<!-- WRONG — throws XamlParseException at runtime -->
<Color x:Key="Primary">{StaticResource Purple500}</Color>
<Color x:Key="TextPrimary">{StaticResource Gray900}</Color>
```

The app compiled without error but crashed at startup with `XamlParseException`. No build-time warning was emitted.

**Root Cause**: XAML markup extensions (`{...}` syntax) are **attribute-value syntax only**. They are parsed when the XAML parser reads an XML *attribute*. The inner text of an XML element is handled by a different code path — the type's `TypeConverter` — which does not interpret `{}` markup extension syntax.

`<Color>` converts its inner text via `ColorTypeConverter`, which expects a hex string or named color. It does not call the markup extension infrastructure and has no idea what `{StaticResource Purple500}` means.

**Solution**: Semantic color aliases must duplicate the raw value — they cannot reference another resource via `StaticResource`:

```xml
<!-- CORRECT — literal values -->
<Color x:Key="Primary">#512BD4</Color>
<Color x:Key="TextPrimary">#1C1C1E</Color>
```

If the indirection is important for maintainability, define a single source of truth in one place and reference it only in style `Setter` elements (attribute position), not in `<Color>` elements.

**DO:** Use `{StaticResource}` only in XML attribute position: `BackgroundColor="{StaticResource Primary}"`

**DON'T:** Use `{StaticResource}` (or any `{...}` markup extension) as the inner text of an XML element

**Applies to**: All XAML markup extensions — `{StaticResource}`, `{DynamicResource}`, `{Binding}`, `{x:Static}`, `{x:Type}` — on any type whose content is parsed via a `TypeConverter` (`Color`, `Thickness`, `CornerRadius`, `FontAttributes`, etc.)

**Signal to watch for**: Any `<SomeType x:Key="...">{...}</SomeType>` pattern in a `ResourceDictionary`. If the inner text starts with `{`, it will fail at runtime unless the type's `TypeConverter` explicitly handles markup extension strings (none of the standard MAUI value types do).
