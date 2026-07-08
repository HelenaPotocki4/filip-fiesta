# .NET MAUI MVVM & CommunityToolkit.Mvvm Guide

**Category**: ⭐ Best Practices
**Doc Type**: MAUI
**Tags**: .NET MAUI, MVVM, CommunityToolkit.Mvvm, ObservableObject, RelayCommand, Source Generators, ViewModel, ICommand
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

MVVM (Model–View–ViewModel) is the canonical UI pattern for .NET MAUI. This guide covers the full spectrum: manual MVVM baseline first, then `CommunityToolkit.Mvvm` (NuGet: `CommunityToolkit.Mvvm`) which eliminates the boilerplate via Roslyn source generators. Targets .NET 8 / .NET 9.

______________________________________________________________________

## MVVM Pattern in MAUI

MVVM splits UI code into three layers:

| Layer         | Responsibility                               | Technology                                           |
| ------------- | -------------------------------------------- | ---------------------------------------------------- |
| **Model**     | Domain data and business logic               | Plain C# classes                                     |
| **ViewModel** | Exposes state and commands; no UI dependency | Plain C# class implementing `INotifyPropertyChanged` |
| **View**      | Renders UI and reacts to ViewModel state     | XAML + code-behind                                   |

**Data flow:**

```text
View (XAML)
  │  Binding (OneWay / TwoWay)
  ▼
ViewModel
  │  raises PropertyChanged / PropertyChanging
  │  executes Commands
  ▼
Model / Services
```

Key rule: the ViewModel has **zero dependency on MAUI** — it references no `Page`, no `Shell`, no `INavigation` directly. This is what makes ViewModels unit-testable without a device or emulator.

**Wiring BindingContext in XAML code-behind:**

```csharp
public partial class ProductPage : ContentPage
{
    public ProductPage(ProductViewModel viewModel)
    {
        InitializeComponent();
        BindingContext = viewModel;  // ViewModel injected via DI
    }
}
```

**Consuming in XAML:**

```xml
<Label Text="{Binding ProductName}" />
<Button Text="Save" Command="{Binding SaveCommand}" />
```

______________________________________________________________________

## Manual MVVM (Baseline)

Understanding manual MVVM makes the toolkit feel like a genuine improvement, not magic.

### INotifyPropertyChanged by hand

```csharp
using System.ComponentModel;
using System.Runtime.CompilerServices;

public class ProductViewModel : INotifyPropertyChanged
{
    public event PropertyChangedEventHandler? PropertyChanged;

    private string _productName = string.Empty;

    public string ProductName
    {
        get => _productName;
        set
        {
            if (_productName == value) return;
            _productName = value;
            OnPropertyChanged();          // raises PropertyChanged for "ProductName"
            OnPropertyChanged(nameof(DisplayTitle)); // also notify derived property
        }
    }

    public string DisplayTitle => $"Product: {_productName}";

    protected void OnPropertyChanged([CallerMemberName] string? propertyName = null)
        => PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
}
```

Every property needs this boilerplate. For 10 properties that is 10 backing fields, 10 setters, and 10 `OnPropertyChanged` calls.

### ICommand with MAUI's built-in Command

```csharp
public class ProductViewModel : INotifyPropertyChanged
{
    // ... (INPC boilerplate above)

    private bool _isValid;
    public bool IsValid
    {
        get => _isValid;
        set
        {
            if (_isValid == value) return;
            _isValid = value;
            OnPropertyChanged();
            SaveCommand.ChangeCanExecute(); // re-evaluate CanExecute
        }
    }

    // Command<T> for parameterized commands
    public Command SaveCommand { get; }
    public Command<string> SearchCommand { get; }

    public ProductViewModel()
    {
        SaveCommand = new Command(
            execute: Save,
            canExecute: CanSave);        // re-evaluated on ChangeCanExecute()

        SearchCommand = new Command<string>(
            execute: query => RunSearch(query));
    }

    private bool CanSave() => _isValid;

    private void Save()
    {
        // save logic
    }

    private void RunSearch(string query)
    {
        // search logic
    }
}
```

`Command` and `Command<T>` are MAUI-specific types. `ChangeCanExecute()` must be called manually whenever state affecting `canExecute` changes — easy to forget.

______________________________________________________________________

## CommunityToolkit.Mvvm NuGet Package

```xml
<!-- .csproj -->
<PackageReference Include="CommunityToolkit.Mvvm" Version="8.*" />
```

- Package name: **`CommunityToolkit.Mvvm`** (do not confuse with the old `Microsoft.Toolkit.Mvvm`)
- Has **no dependency on MAUI** — works in any .NET project (console, ASP.NET, WPF, MAUI)
- Uses Roslyn source generators — generated code is part of the build, fully debuggable
- **Required**: the class must be declared `partial`

______________________________________________________________________

## ObservableObject

Inherit from `ObservableObject` instead of implementing `INotifyPropertyChanged` manually:

```csharp
using CommunityToolkit.Mvvm.ComponentModel;

public partial class ProductViewModel : ObservableObject
{
    // ObservableObject provides:
    //   INotifyPropertyChanged.PropertyChanged
    //   INotifyPropertyChanging.PropertyChanging
    //   SetProperty<T>(ref T field, T value, ...)
    //   OnPropertyChanged(...)
    //   OnPropertyChanging(...)
}
```

`ObservableObject` also exposes `SetProperty` helpers for nested objects and validation scenarios.

______________________________________________________________________

## [ObservableProperty]

The `[ObservableProperty]` attribute on a **private field** generates:

- A public property named by converting the field: `_myField` → `MyField`
- Full `PropertyChanging` + `PropertyChanged` notifications in the setter
- Partial methods `OnMyFieldChanging` / `OnMyFieldChanged` you can optionally override

```csharp
using CommunityToolkit.Mvvm.ComponentModel;

public partial class ProductViewModel : ObservableObject
{
    [ObservableProperty]
    private string _productName = string.Empty;

    // The source generator emits (approximately):
    //
    // public string ProductName
    // {
    //     get => _productName;
    //     set
    //     {
    //         OnProductNameChanging(value);
    //         OnPropertyChanging(nameof(ProductName));
    //         _productName = value;
    //         OnProductNameChanged(value);
    //         OnPropertyChanged(nameof(ProductName));
    //     }
    // }
    //
    // partial void OnProductNameChanging(string value);  // override to add logic
    // partial void OnProductNameChanged(string value);   // override to add logic
}
```

**Naming convention** — the generator strips one leading underscore and capitalises:

| Field        | Generated Property |
| ------------ | ------------------ |
| `_name`      | `Name`             |
| `_firstName` | `FirstName`        |
| `_isLoading` | `IsLoading`        |
| `_itemCount` | `ItemCount`        |

**Hooking into changes without extra boilerplate:**

```csharp
public partial class ProductViewModel : ObservableObject
{
    [ObservableProperty]
    private string _productName = string.Empty;

    // Called by the generated setter before the value changes
    partial void OnProductNameChanging(string value)
    {
        // validate or log the incoming value
    }

    // Called by the generated setter after the value changes
    partial void OnProductNameChanged(string value)
    {
        // e.g. trigger a search
    }
}
```

______________________________________________________________________

## [NotifyPropertyChangedFor]

Raises `PropertyChanged` for an additional property whenever the attributed field changes. Use this for computed / derived properties that depend on the field.

```csharp
public partial class PersonViewModel : ObservableObject
{
    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(FullName))]
    private string _firstName = string.Empty;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(FullName))]
    private string _lastName = string.Empty;

    // FullName has no backing field — it is computed.
    // The binding on FullName will refresh whenever FirstName or LastName changes.
    public string FullName => $"{_firstName} {_lastName}";
}
```

Multiple targets are supported — stack multiple attributes or use a single attribute with multiple property names:

```csharp
[ObservableProperty]
[NotifyPropertyChangedFor(nameof(FullName))]
[NotifyPropertyChangedFor(nameof(DisplayLabel))]
private string _firstName = string.Empty;
```

______________________________________________________________________

## [RelayCommand]

The `[RelayCommand]` attribute on a **private method** generates an `IRelayCommand` property named `<MethodName>Command`.

### Synchronous command

```csharp
using CommunityToolkit.Mvvm.Input;

public partial class ProductViewModel : ObservableObject
{
    [RelayCommand]
    private void Save()
    {
        // save logic
    }

    // Generator emits: public IRelayCommand SaveCommand { get; }
}
```

**In XAML:**

```xml
<Button Text="Save" Command="{Binding SaveCommand}" />
```

### Async command

```csharp
public partial class ProductViewModel : ObservableObject
{
    [RelayCommand]
    private async Task LoadAsync()
    {
        await Task.Delay(500); // simulate I/O
        // load logic
    }

    // Generator emits: public IAsyncRelayCommand LoadCommand { get; }
}
```

`IAsyncRelayCommand` automatically disables the command while it is executing (prevents double-tap), and exposes `IsRunning` / `ExecutionTask` for progress binding.

### Async command with CancellationToken

```csharp
public partial class ProductViewModel : ObservableObject
{
    [RelayCommand]
    private async Task SearchAsync(CancellationToken ct)
    {
        await _service.SearchAsync(_query, ct);
    }

    // Generator emits: public IAsyncRelayCommand SearchCommand { get; }
    // Calling SearchCommand.Cancel() cancels the token.
}
```

### Parameterized command

```csharp
public partial class ProductViewModel : ObservableObject
{
    [RelayCommand]
    private void DeleteItem(Product product)
    {
        Items.Remove(product);
    }

    // Generator emits: public IRelayCommand<Product> DeleteItemCommand { get; }
}
```

**In XAML:**

```xml
<Button Text="Delete"
        Command="{Binding Source={RelativeSource AncestorType={x:Type ContentPage}},
                          Path=BindingContext.DeleteItemCommand}"
        CommandParameter="{Binding .}" />
```

______________________________________________________________________

## [NotifyCanExecuteChangedFor]

When an observable property changes, automatically calls `NotifyCanExecuteChanged()` on the named command so bindings re-evaluate `CanExecute`.

```csharp
public partial class ProductViewModel : ObservableObject
{
    [ObservableProperty]
    [NotifyCanExecuteChangedFor(nameof(SaveCommand))]
    private bool _isValid;

    [RelayCommand(CanExecute = nameof(CanSave))]
    private void Save() { /* ... */ }

    private bool CanSave() => _isValid;
}
```

When `IsValid` changes:

1. `PropertyChanged` fires for `IsValid`
1. `SaveCommand.NotifyCanExecuteChanged()` fires
1. The Button bound to `SaveCommand` re-queries `CanSave()` and updates its `IsEnabled`

No manual `ChangeCanExecute()` call needed.

______________________________________________________________________

## CanExecute on RelayCommand

Use the `CanExecute` named property on `[RelayCommand]` to point at a method or property that returns `bool`:

```csharp
public partial class CheckoutViewModel : ObservableObject
{
    [ObservableProperty]
    [NotifyCanExecuteChangedFor(nameof(CheckoutCommand))]
    private bool _hasItems;

    [ObservableProperty]
    [NotifyCanExecuteChangedFor(nameof(CheckoutCommand))]
    private bool _termsAccepted;

    [RelayCommand(CanExecute = nameof(CanCheckout))]
    private async Task CheckoutAsync()
    {
        await _orderService.PlaceOrderAsync();
    }

    private bool CanCheckout() => _hasItems && _termsAccepted;
}
```

The `CanExecute` method must be:

- A `bool`-returning instance method (or property getter)
- Accessible from the same class
- Parameter-free for non-generic commands, or accept the same parameter type for `RelayCommand<T>`

______________________________________________________________________

## Dependency Injection with ViewModels

### Register in MauiProgram.cs

```csharp
// MauiProgram.cs
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Maui.Controls.Hosting;
using Microsoft.Maui.Hosting;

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
        builder.Services.AddSingleton<IProductService, ProductService>();

        // Register ViewModels
        builder.Services.AddTransient<ProductViewModel>();
        builder.Services.AddTransient<CheckoutViewModel>();

        // Register Pages — DI resolves the ViewModel automatically
        builder.Services.AddTransient<ProductPage>();
        builder.Services.AddTransient<CheckoutPage>();

        return builder.Build();
    }
}
```

**Transient vs Singleton ViewModels:**

- Use `AddTransient` for pages navigated to multiple times — each navigation gets a fresh ViewModel
- Use `AddSingleton` for shared state that must persist across navigations (e.g., a cart ViewModel)

### Inject into Page constructor

```csharp
public partial class ProductPage : ContentPage
{
    public ProductPage(ProductViewModel viewModel)
    {
        InitializeComponent();
        BindingContext = viewModel;
    }
}
```

The DI container resolves `ProductViewModel` and its own dependencies (e.g., `IProductService`) automatically. Never `new` a ViewModel inside a page when using DI.

### Navigate with DI (Shell)

```csharp
// Register route
Routing.RegisterRoute(nameof(ProductPage), typeof(ProductPage));

// Navigate — Shell resolves from DI
await Shell.Current.GoToAsync(nameof(ProductPage));

// Navigate with query parameters
await Shell.Current.GoToAsync($"{nameof(ProductPage)}?id={productId}");
```

For query parameter injection the ViewModel implements `IQueryAttributable`:

```csharp
public partial class ProductViewModel : ObservableObject, IQueryAttributable
{
    [ObservableProperty]
    private int _productId;

    public void ApplyQueryAttributes(IDictionary<string, object> query)
    {
        if (query.TryGetValue("id", out var id))
            ProductId = Convert.ToInt32(id);
    }
}
```

______________________________________________________________________

## [ObservableProperty] with Attribute Forwarding

Source generators need instructions to forward attributes onto the **generated property** (as opposed to the backing field). Use `[property: ...]` syntax:

```csharp
using System.ComponentModel.DataAnnotations;
using System.Text.Json.Serialization;

public partial class ProductViewModel : ObservableObject
{
    // [Required] is applied to the generated 'ProductName' property
    [ObservableProperty]
    [property: Required]
    [property: MinLength(2)]
    private string _productName = string.Empty;

    // [JsonIgnore] is applied to the generated 'InternalNote' property
    [ObservableProperty]
    [property: JsonIgnore]
    private string _internalNote = string.Empty;
}
```

Without `[property: ...]`, the attribute would target the **field**, not the generated property — `[Required]` on a field has no effect for data annotation validation.

______________________________________________________________________

## Testing ViewModels

ViewModels are plain C# — no device, no emulator, no `TestServer` required.

### xUnit example

```csharp
using System.Collections.Generic;
using Xunit;

public class ProductViewModelTests
{
    [Fact]
    public void ProductName_WhenSet_RaisesPropertyChanged()
    {
        // Arrange
        var vm = new ProductViewModel(new FakeProductService());
        var raised = new List<string?>();
        vm.PropertyChanged += (_, e) => raised.Add(e.PropertyName);

        // Act
        vm.ProductName = "Widget";

        // Assert
        Assert.Contains(nameof(vm.ProductName), raised);
    }

    [Fact]
    public void SaveCommand_WhenIsValidFalse_CannotExecute()
    {
        var vm = new ProductViewModel(new FakeProductService()) { IsValid = false };
        Assert.False(vm.SaveCommand.CanExecute(null));
    }

    [Fact]
    public void SaveCommand_WhenIsValidTrue_CanExecute()
    {
        var vm = new ProductViewModel(new FakeProductService()) { IsValid = true };
        Assert.True(vm.SaveCommand.CanExecute(null));
    }

    [Fact]
    public async Task LoadCommand_CompletesSuccessfully()
    {
        var vm = new ProductViewModel(new FakeProductService());
        await vm.LoadCommand.ExecuteAsync(null);
        Assert.NotEmpty(vm.Products);
    }
}
```

### Mocking services with interfaces

```csharp
public interface IProductService
{
    Task<IEnumerable<Product>> GetProductsAsync();
    Task SaveAsync(Product product);
}

// In test project
public class FakeProductService : IProductService
{
    public Task<IEnumerable<Product>> GetProductsAsync()
        => Task.FromResult<IEnumerable<Product>>([new Product { Name = "Test" }]);

    public Task SaveAsync(Product product) => Task.CompletedTask;
}
```

Define service contracts as interfaces (`IProductService`, `INavigationService`, `IAlertService`) in the ViewModel's assembly. Inject them via the constructor. Tests provide fakes; the app provides real implementations registered in DI.

### Verifying PropertyChanged fires

```csharp
[Fact]
public void FullName_NotifiesWhenFirstNameChanges()
{
    var vm = new PersonViewModel();
    var raised = new List<string?>();
    vm.PropertyChanged += (_, e) => raised.Add(e.PropertyName);

    vm.FirstName = "Alice";

    Assert.Contains(nameof(vm.FirstName), raised);
    Assert.Contains(nameof(vm.FullName), raised);  // via [NotifyPropertyChangedFor]
}
```

______________________________________________________________________

## Key Decision Guide

### Manual MVVM vs CommunityToolkit.Mvvm

| Factor              | Manual MVVM                                                    | CommunityToolkit.Mvvm                                   |
| ------------------- | -------------------------------------------------------------- | ------------------------------------------------------- |
| Boilerplate         | High — backing field, setter, `OnPropertyChanged` per property | Minimal — one `[ObservableProperty]` attribute          |
| `CanExecute` wiring | Manual `ChangeCanExecute()` call in every setter               | `[NotifyCanExecuteChangedFor]` handles it               |
| Dependencies        | None beyond the BCL                                            | `CommunityToolkit.Mvvm` NuGet (~200 KB)                 |
| Transparency        | Explicit — everything visible                                  | Generated — inspect via Analyzers or `.cs` under `obj/` |
| Recommended for     | Learning MVVM, tiny projects, no NuGet                         | Any production MAUI project                             |

### Command type selection

| Scenario                                    | Use                                                       |
| ------------------------------------------- | --------------------------------------------------------- |
| Simple synchronous action                   | `[RelayCommand]` on `void` method                         |
| Async operation (API call, file I/O)        | `[RelayCommand]` on `Task` method                         |
| Async with cancellable (search, long fetch) | `[RelayCommand]` on `Task` with `CancellationToken` param |
| Typed parameter (item in list)              | `[RelayCommand]` on method with one parameter             |
| MAUI-only, no toolkit                       | `Command` / `Command<T>` (MAUI built-in)                  |

### ViewModel lifetime

| ViewModel type                        | Lifetime       | Rationale                   |
| ------------------------------------- | -------------- | --------------------------- |
| Page-scoped ViewModel                 | `AddTransient` | Fresh state per navigation  |
| Shared app state (cart, user session) | `AddSingleton` | State persists across pages |
| Long-lived background work            | `AddSingleton` | Survives page disposal      |

______________________________________________________________________

## Quick Reference: Attribute Naming Rules

| Attribute on field                              | Generated member                           | Notes                                    |
| ----------------------------------------------- | ------------------------------------------ | ---------------------------------------- |
| `[ObservableProperty] private string _name;`    | `public string Name { get; set; }`         | Strips `_`, capitalises                  |
| `[ObservableProperty] private bool _isLoading;` | `public bool IsLoading { get; set; }`      |                                          |
| `[ObservableProperty] private int _itemCount;`  | `public int ItemCount { get; set; }`       |                                          |
| `[RelayCommand] private void Save()`            | `public IRelayCommand SaveCommand`         | Appends `Command`                        |
| `[RelayCommand] private async Task LoadAsync()` | `public IAsyncRelayCommand LoadCommand`    | Strips `Async` suffix, appends `Command` |
| `[RelayCommand] private void Delete(Item item)` | `public IRelayCommand<Item> DeleteCommand` | Typed command                            |

______________________________________________________________________

## Key Rules

| Rule                                            | Detail                                                                              |
| ----------------------------------------------- | ----------------------------------------------------------------------------------- |
| Class must be `partial`                         | Source generators emit a second `partial` class file; compiler merges them          |
| Field must be `private`                         | `[ObservableProperty]` only works on private instance fields                        |
| NuGet name                                      | `CommunityToolkit.Mvvm` — not `Microsoft.Toolkit.Mvvm` (deprecated)                 |
| `Async` suffix stripping                        | `[RelayCommand]` on `LoadAsync()` generates `LoadCommand`, not `LoadAsyncCommand`   |
| `[property: Attr]` forwarding                   | Required to apply attributes to the generated property, not the backing field       |
| ViewModel has no MAUI dependency                | Keep ViewModels free of `Page`, `Shell`, `INavigation`; inject abstractions instead |
| `CanExecute` and `[NotifyCanExecuteChangedFor]` | Both are needed: one declares the guard, the other triggers re-evaluation           |
| `AddTransient` for page ViewModels              | Prevents stale state when a page is re-created during navigation                    |
| Test ViewModels without a device                | Inject interfaces; provide fakes in tests — no emulator needed                      |
