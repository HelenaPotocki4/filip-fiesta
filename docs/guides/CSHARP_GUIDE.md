# C# / .NET Development Guide

**Language**: C# 12 / .NET 8+\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides C#/.NET-specific development patterns, frameworks, and best practices for GitHub Copilot AI agents.

**Target Audience**: GitHub Copilot AI agents working on C#/.NET projects

**Related Guides**:

- **Domain Guides** (`docs/domains/`): Testing, Security, Database, Localization, Error Handling, Architecture
- **Universal Patterns**: See main instructions for framework-agnostic patterns

______________________________________________________________________

## C# / .NET Ecosystem

### Common Frameworks

- **Web**: ASP.NET Core MVC, ASP.NET Core Web API, Blazor
- **Desktop**: WPF, Windows Forms, MAUI
- **ORM**: Entity Framework Core, Dapper, NHibernate
- **Testing**: xUnit, NUnit, MSTest
- **API**: ASP.NET Core Web API, gRPC
- **Background Jobs**: Hangfire, Quartz.NET

### Package Management

- **NuGet** - Standard package manager (.csproj or packages.config)

______________________________________________________________________

## Code Style & Quality

### Microsoft C# Coding Conventions

```csharp
// Use PascalCase for public members, classes, methods
// Use camelCase for private fields, parameters, local variables
// Use _camelCase for private fields (optional naming convention)
// Max line length: 120 characters
// Use 4 spaces for indentation

public class OrderService
{
    private readonly IOrderRepository _orderRepository;
    private readonly ILogger<OrderService> _logger;
    
    public OrderService(IOrderRepository orderRepository, ILogger<OrderService> logger)
    {
        _orderRepository = orderRepository;
        _logger = logger;
    }
    
    public async Task<Order> ProcessOrderAsync(int orderId)
    {
        // Method implementation
    }
}
```

### Nullable Reference Types (C# 8+)

```csharp
#nullable enable

public class User
{
    public int Id { get; set; }
    public string Username { get; set; } = string.Empty;  // Non-nullable
    public string? Email { get; set; }  // Nullable
    public DateTime CreatedAt { get; set; }
}
```

### Code Analyzers

- **Roslyn Analyzers** - Built-in code analysis
- **StyleCop** - Style and consistency rules
- **FxCop** - Best practices and security
- **SonarAnalyzer** - Code quality

**Configuration (.editorconfig)**:

```ini
[*.cs]
# Indentation
indent_size = 4
indent_style = space

# Naming conventions
dotnet_naming_rule.private_fields_should_begin_with_underscore.severity = suggestion
dotnet_naming_rule.private_fields_should_begin_with_underscore.symbols = private_fields
dotnet_naming_rule.private_fields_should_begin_with_underscore.style = begins_with_underscore

# Code quality
dotnet_code_quality_unused_parameters = all:warning
dotnet_analyzer_diagnostic.severity = warning
```

______________________________________________________________________

## Testing Patterns

### xUnit (Recommended)

```csharp
using Xunit;
using FluentAssertions;
using Moq;

public class PriceCalculatorTests
{
    [Fact]
    public void CalculateTotal_WithTax_ReturnsCorrectAmount()
    {
        // Arrange
        var calculator = new PriceCalculator();
        var amount = 100m;
        var taxRate = 0.20m;
        
        // Act
        var result = calculator.CalculateTotal(amount, taxRate);
        
        // Assert
        result.Should().Be(120m);
    }
    
    [Theory]
    [InlineData(100, 0.20, 120)]
    [InlineData(50, 0.15, 57.50)]
    public void CalculateTotal_WithVariousInputs_ReturnsExpected(
        decimal amount, decimal taxRate, decimal expected)
    {
        // Arrange
        var calculator = new PriceCalculator();
        
        // Act
        var result = calculator.CalculateTotal(amount, taxRate);
        
        // Assert
        result.Should().Be(expected);
    }
}
```

**See**: `docs/domains/TESTING_GUIDE.md` for comprehensive testing patterns

______________________________________________________________________

## Database (Entity Framework Core)

### Model Definition

```csharp
using Microsoft.EntityFrameworkCore;

public class User
{
    public int Id { get; set; }
    public string Username { get; set; } = string.Empty;
    public string Email { get; set; } = string.Empty;
    public UserRole Role { get; set; }
    public DateTime CreatedAt { get; set; }
    public DateTime UpdatedAt { get; set; }
    
    // Navigation properties
    public ICollection<Order> Orders { get; set; } = new List<Order>();
}

public enum UserRole
{
    Admin,
    User,
    Guest
}
```

### DbContext

```csharp
public class ApplicationDbContext : DbContext
{
    public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
        : base(options)
    {
    }
    
    public DbSet<User> Users => Set<User>();
    public DbSet<Order> Orders => Set<Order>();
    
    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<User>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Username).HasMaxLength(50).IsRequired();
            entity.Property(e => e.Email).HasMaxLength(100).IsRequired();
            entity.HasIndex(e => e.Username).IsUnique();
            entity.HasIndex(e => e.Email).IsUnique();
        });
        
        base.OnModelCreating(modelBuilder);
    }
}
```

### Repository Pattern

```csharp
public interface IUserRepository
{
    Task<User?> GetByIdAsync(int id);
    Task<List<User>> GetActiveUsersAsync();
    Task<User> CreateAsync(User user);
    Task DeleteAsync(User user);
}

public class UserRepository : IUserRepository
{
    private readonly ApplicationDbContext _context;
    
    public UserRepository(ApplicationDbContext context)
    {
        _context = context;
    }
    
    public async Task<User?> GetByIdAsync(int id)
    {
        return await _context.Users.FindAsync(id);
    }
    
    public async Task<List<User>> GetActiveUsersAsync()
    {
        return await _context.Users
            .Where(u => u.IsActive)
            .ToListAsync();
    }
    
    public async Task<User> CreateAsync(User user)
    {
        _context.Users.Add(user);
        await _context.SaveChangesAsync();
        return user;
    }
    
    public async Task DeleteAsync(User user)
    {
        // Validate before delete
        var hasOrders = await _context.Orders.AnyAsync(o => o.UserId == user.Id);
        if (hasOrders)
        {
            throw new InvalidOperationException("Cannot delete user with existing orders");
        }
        
        _context.Users.Remove(user);
        await _context.SaveChangesAsync();
    }
}
```

**See**: `docs/domains/DATABASE_GUIDE.md` for database design patterns

______________________________________________________________________

## Localization (ResourceManager)

### Setup

```csharp
// Resources/Messages.resx (default English)
// Resources/Messages.es.resx (Spanish)

using System.Resources;
using System.Globalization;

public class LocalizationService
{
    private readonly ResourceManager _resourceManager;
    
    public LocalizationService()
    {
        _resourceManager = new ResourceManager("MyApp.Resources.Messages", typeof(LocalizationService).Assembly);
    }
    
    public string GetString(string key, CultureInfo? culture = null)
    {
        return _resourceManager.GetString(key, culture ?? CultureInfo.CurrentCulture) 
               ?? key;
    }
}

// Usage
var localization = new LocalizationService();
var message = localization.GetString("ErrorUserNotFound");
```

**See**: `docs/domains/LOCALIZATION_GUIDE.md` for localization patterns

______________________________________________________________________

## Error Handling

### Custom Exceptions

```csharp
public class ApplicationException : Exception
{
    public ApplicationException(string message) : base(message) { }
    public ApplicationException(string message, Exception innerException) 
        : base(message, innerException) { }
}

public class NotFoundException : ApplicationException
{
    public NotFoundException(string message) : base(message) { }
}

public class ValidationException : ApplicationException
{
    public ValidationException(string message) : base(message) { }
}
```

### Global Exception Handling (ASP.NET Core)

```csharp
public class GlobalExceptionHandler : IExceptionHandler
{
    private readonly ILogger<GlobalExceptionHandler> _logger;
    
    public GlobalExceptionHandler(ILogger<GlobalExceptionHandler> logger)
    {
        _logger = logger;
    }
    
    public async ValueTask<bool> TryHandleAsync(
        HttpContext httpContext,
        Exception exception,
        CancellationToken cancellationToken)
    {
        _logger.LogError(exception, "Unhandled exception occurred");
        
        var (statusCode, message) = exception switch
        {
            NotFoundException => (StatusCodes.Status404NotFound, exception.Message),
            ValidationException => (StatusCodes.Status400BadRequest, exception.Message),
            _ => (StatusCodes.Status500InternalServerError, "An error occurred")
        };
        
        httpContext.Response.StatusCode = statusCode;
        await httpContext.Response.WriteAsJsonAsync(new { error = message }, cancellationToken);
        
        return true;
    }
}
```

**See**: `docs/domains/ERROR_HANDLING_GUIDE.md` for error handling patterns

______________________________________________________________________

## Security

### Authentication & Authorization

```csharp
// ASP.NET Core Identity
services.AddIdentity<ApplicationUser, IdentityRole>()
    .AddEntityFrameworkStores<ApplicationDbContext>()
    .AddDefaultTokenProviders();

// JWT Authentication
services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuer = true,
            ValidateAudience = true,
            ValidateLifetime = true,
            ValidateIssuerSigningKey = true
        };
    });
```

### RBAC with Attributes

```csharp
[Authorize(Roles = "Admin")]
[HttpDelete("users/{id}")]
public async Task<IActionResult> DeleteUser(int id)
{
    var user = await _userRepository.GetByIdAsync(id);
    if (user == null)
        return NotFound();
    
    await _userRepository.DeleteAsync(user);
    return NoContent();
}
```

**See**: `docs/domains/SECURITY_GUIDE.md` for security patterns

______________________________________________________________________

## Dependency Injection

```csharp
// Program.cs (ASP.NET Core)
var builder = WebApplication.CreateBuilder(args);

// Register services
builder.Services.AddDbContext<ApplicationDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("DefaultConnection")));

builder.Services.AddScoped<IUserRepository, UserRepository>();
builder.Services.AddScoped<IUserService, UserService>();

var app = builder.Build();
```

______________________________________________________________________

## Quick Reference

**Common Commands**:

```bash
# Create new project
dotnet new webapi -n MyApi
dotnet new mvc -n MyApp
dotnet new classlib -n MyLibrary

# Build & Run
dotnet build
dotnet run
dotnet watch run          # Auto-reload on changes

# Testing
dotnet test
dotnet test --logger "console;verbosity=detailed"

# Package Management
dotnet add package Microsoft.EntityFrameworkCore
dotnet restore

# Entity Framework
dotnet ef migrations add InitialCreate
dotnet ef database update
```

______________________________________________________________________

**Navigation**: [← Back to Languages](./README.md) | [↑ Main Instructions](../../.github/copilot-instructions.md) | [→ Domain Guides](../domains/)

**Last Updated**: February 3, 2026
