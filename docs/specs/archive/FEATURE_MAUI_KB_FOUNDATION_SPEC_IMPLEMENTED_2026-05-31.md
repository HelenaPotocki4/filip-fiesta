# FEATURE_MAUI_KB_FOUNDATION_SPEC

## Overview

Add 10 foundational .NET MAUI knowledge base articles covering the core developer workflow: app architecture, XAML/data binding, MVVM with CommunityToolkit, Shell navigation, controls/layouts, styles/resources, platform integration, data storage, performance, and Xamarin migration.

**KB impact**: 222 → 232 articles, new `🔷 .NET MAUI` section  
**Version bump**: 2.9.0 → 2.10.0

---

## Articles to Create

All files go in `docs/articles/maui/`.

| # | Filename | Priority | Scope |
|---|----------|----------|-------|
| 1 | `MAUI_APP_ARCHITECTURE_GUIDE.md` | HIGH | Single-project multi-targeting, `MauiProgram.cs` builder pattern, app lifecycle hooks, DI container, `.csproj` config, `Platforms/` folder |
| 2 | `MAUI_XAML_DATA_BINDING_GUIDE.md` | HIGH | XAML syntax/namespaces/markup extensions, binding modes, `{Binding}`, compiled bindings via `x:DataType` (NOT `{x:Bind}`), `BindingContext`, `IValueConverter`, `INotifyPropertyChanged`, `StringFormat` |
| 3 | `MAUI_MVVM_COMMUNITY_TOOLKIT_GUIDE.md` | HIGH | `CommunityToolkit.Mvvm` — `ObservableObject`, `[ObservableProperty]`, `[RelayCommand]`, `[NotifyPropertyChangedFor]`, `[NotifyCanExecuteChangedFor]`, `AsyncRelayCommand`, partial class requirement, DI-injected ViewModels |
| 4 | `MAUI_SHELL_NAVIGATION_GUIDE.md` | HIGH | `AppShell.xaml`, `Shell.Current.GoToAsync()`, `Routing.RegisterRoute`, absolute/relative routes, `[QueryProperty]`, tab bar, flyout menu, modal pages |
| 5 | `MAUI_CONTROLS_LAYOUTS_GUIDE.md` | MEDIUM | Core views (`Label`, `Button`, `Entry`, `CollectionView`, `CarouselView`), layouts (`Grid`, `VerticalStackLayout`, `HorizontalStackLayout`, `FlexLayout`), `Border`, spacing/padding/margin |
| 6 | `MAUI_STYLES_RESOURCES_GUIDE.md` | MEDIUM | `ResourceDictionary`, implicit/explicit styles, `StaticResource` vs `DynamicResource`, `MergedDictionaries`, `AppThemeBinding`, style inheritance (`BasedOn`) |
| 7 | `MAUI_PLATFORM_INTEGRATION_GUIDE.md` | MEDIUM | Partial classes, `#if` platform guards, `Platforms/` convention, DI registration, Essentials (`Connectivity`, `DeviceInfo`, `Geolocation`, `SecureStorage`, `Permissions`), `MainThread` |
| 8 | `MAUI_DATA_STORAGE_GUIDE.md` | MEDIUM | `sqlite-net-pcl` / `SQLiteAsyncConnection`, `Preferences`, `SecureStorage`, `FileSystem`, `IPreferences` abstraction |
| 9 | `MAUI_PERFORMANCE_GUIDE.md` | LOW | Compiled bindings perf, `CollectionView` recycling, startup/trim, `OnAppearing` anti-patterns, `ImageSource` caching, layout optimization, Hot Reload |
| 10 | `MAUI_XAMARIN_MIGRATION_GUIDE.md` | LOW | Namespace migration, `Application.Current.MainPage` discouraged (not removed), `Device.*` → `MainThread.*`, `MasterDetailPage` → Shell, `BindableProperty` unchanged, Upgrade Assistant |

---

## Registration

### `docs/articles/INDEX.md`
- New `🔷 .NET MAUI` subsection after last C# row (`CSHARP_EXPRESSION_TREES_GUIDE.md`)
- Category: `⭐ Best Practices` for all 10
- Stats: Best Practices 128 → 138, Total 222 → 232

### `docs/CONTENT_MAP.md`
- New `## 🔷 .NET MAUI` flat-table section after C# section
- Update "Last Updated" date and article count (222 → 232)

---

## Implementation Notes

- All MAUI articles target .NET 8/.NET 9 MAUI (current versions)
- Use `Shell.Current.GoToAsync()` — not `Shell.Navigate()` (does not exist)
- Use `x:DataType` for compiled bindings — not `{x:Bind}` (UWP/WinUI only)
- `Application.Current.MainPage` still exists but is discouraged; do not say it was removed
- Registration is a single manual step after all agents complete (prevent parallel count conflicts)

---

## Validation

```powershell
(Get-ChildItem docs/articles/maui/*.md).Count  # Expect 10
python -X utf8 .github/scripts/validate-knowledge-references.py
```
