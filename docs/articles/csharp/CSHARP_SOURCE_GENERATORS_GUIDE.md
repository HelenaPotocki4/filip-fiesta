# C# Source Generators Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, source generators, IIncrementalGenerator, Roslyn, code generation, analyzer, syntax tree, semantic model, interceptors
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Source generators are a Roslyn feature that lets you inspect the code being compiled and inject new C# source files into the same compilation — all at compile time. The result is zero-runtime overhead, full IntelliSense for generated code, and the ability to replace expensive reflection-based patterns (JSON serialization, logging helpers, DI wiring) with efficient, statically-known implementations.

**Version history:**

- **.NET 5 / C# 9** — `ISourceGenerator` (v1 generators). Simple but inefficient: entire generator re-ran on every keystroke in the IDE.
- **.NET 6 / C# 10** — `IIncrementalGenerator`. Pipeline-based, cached, IDE-friendly. This is the modern API; v1 generators are effectively deprecated for new work.

See also: [C# Attributes & Reflection Guide](CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md) (attributes source generators read), [C# Language Fundamentals](CSHARP_LANGUAGE_FUNDAMENTALS.md) (type system and `partial` classes).

______________________________________________________________________

## Why Source Generators

Reflection enables powerful patterns but pays a runtime cost: type discovery, delegate invocation, and boxing all happen at run time and prevent ahead-of-time (AOT) compilation. Source generators move that work to the compiler.

| Pattern              | Reflection approach                                                     | Source-generator equivalent                                            |
| -------------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| JSON serialization   | `JsonSerializer.Serialize(obj)` — reflects fields at runtime            | `[JsonSerializable(typeof(T))]` — emits a serializer at compile time   |
| Logging helpers      | `ILogger.Log(LogLevel.Info, "msg {val}", val)` — boxing, string parsing | `[LoggerMessage]` — emits a strongly-typed, allocation-free log method |
| Compiled regex       | `new Regex("pattern")` — compiled on first use                          | `[GeneratedRegex("pattern")]` — compiles the automaton at build time   |
| P/Invoke marshalling | `[DllImport]` — runtime marshalling, limited AOT support                | `[LibraryImport]` — emits explicit marshalling code at compile time    |
| DI registration      | Assembly scanning at startup                                            | Generated `Register()` method from `[Injectable]` markers              |

All of these ship in the BCL today. Source generators are the mechanism that made them possible.

______________________________________________________________________

## Incremental Source Generators (Modern API)

### The Interface

```csharp
using Microsoft.CodeAnalysis;

[Generator]
public sealed class MyGenerator : IIncrementalGenerator
{
    public void Initialize(IncrementalGeneratorInitializationContext context)
    {
        // Build a pipeline of IncrementalValueProvider<T> nodes here.
        // Nothing runs yet — this only declares the shape of the work.
    }
}
```

`[Generator]` is the attribute that marks the class as a source generator. The `Initialize` method is called once when the generator is loaded; it is where you declare your pipeline, not where you execute it.

### Core Pipeline Types

| Type                                        | Purpose                                         |
| ------------------------------------------- | ----------------------------------------------- |
| `IncrementalValueProvider<T>`               | A single lazily-evaluated value in the pipeline |
| `IncrementalValuesProvider<T>`              | A collection of lazily-evaluated values         |
| `IncrementalGeneratorInitializationContext` | Entry point; exposes all provider factories     |

### Building a Pipeline

```csharp
public void Initialize(IncrementalGeneratorInitializationContext context)
{
    // 1. Filter: find syntax nodes you care about
    IncrementalValuesProvider<ClassDeclarationSyntax> classDeclarations =
        context.SyntaxProvider
               .CreateSyntaxProvider(
                   predicate: static (node, _) => node is ClassDeclarationSyntax c
                                                  && c.AttributeLists.Count > 0,
                   transform: static (ctx, _) => (ClassDeclarationSyntax)ctx.Node)
               .Where(static c => c is not null)!;

    // 2. Combine with the compilation if you need semantic information
    IncrementalValueProvider<(Compilation, ImmutableArray<ClassDeclarationSyntax>)> combined =
        context.CompilationProvider.Combine(classDeclarations.Collect());

    // 3. Register output
    context.RegisterSourceOutput(combined, static (spc, source) =>
        Execute(source.Item1, source.Item2, spc));
}
```

### Why "Incremental"

The framework tracks which inputs changed between compilations. A `SyntaxProvider` pipeline node whose predicate returned `false` for a given file will not re-run `transform` when an unrelated file changes. In contrast, v1 `ISourceGenerator` re-ran `Execute` for every single compilation, making it expensive in the IDE.

### Key Provider Factories

| Factory                                               | What it provides                                                                     |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `context.SyntaxProvider.CreateSyntaxProvider`         | Filter + transform syntax nodes                                                      |
| `context.SyntaxProvider.ForAttributeWithMetadataName` | Nodes decorated with a specific attribute (preferred over manual attribute scanning) |
| `context.CompilationProvider`                         | The full `Compilation` object                                                        |
| `context.AdditionalTextsProvider`                     | Non-code files added via `<AdditionalFiles>` in the project                          |
| `context.AnalyzerConfigOptionsProvider`               | `.editorconfig` and build properties                                                 |
| `context.MetadataReferencesProvider`                  | Referenced assemblies                                                                |

`ForAttributeWithMetadataName` is the recommended starting point for attribute-driven generators — it handles attribute inheritance and is more cache-friendly than manual filtering.

______________________________________________________________________

## Project Setup

A source generator must be a **separate class library project** targeting `netstandard2.0`. It cannot be part of the consuming project.

### Generator Project File

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>netstandard2.0</TargetFramework>
    <!-- Enforces rules that make generators safe to run in the IDE process -->
    <EnforceExtendedAnalyzerRules>true</EnforceExtendedAnalyzerRules>
    <!-- Prevent the generator assembly from being part of the app's output -->
    <IsRoslynComponent>true</IsRoslynComponent>
    <LangVersion>latest</LangVersion>
    <Nullable>enable</Nullable>
  </PropertyGroup>

  <ItemGroup>
    <!-- PrivateAssets="all" keeps these out of the consuming project's transitive graph -->
    <PackageReference Include="Microsoft.CodeAnalysis.CSharp" Version="4.12.0" PrivateAssets="all" />
    <PackageReference Include="Microsoft.CodeAnalysis.Analyzers" Version="3.3.4" PrivateAssets="all" />
  </ItemGroup>
</Project>
```

`netstandard2.0` is required because the Roslyn host process (Visual Studio, Rider, `dotnet build`) may load the generator into a runtime that predates the target framework of the consuming project.

### Consumer Project Reference

```xml
<ItemGroup>
  <ProjectReference Include="..\MyApp.Generators\MyApp.Generators.csproj"
                    OutputItemType="Analyzer"
                    ReferenceOutputAssembly="false" />
</ItemGroup>
```

`OutputItemType="Analyzer"` tells MSBuild to pass the DLL to Roslyn as a generator rather than a normal reference. `ReferenceOutputAssembly="false"` ensures the generator assembly is not linked into the output binary.

### Seeing Generated Files on Disk

Add to the consumer project to emit generated source files under `obj/`:

```xml
<PropertyGroup>
  <EmitCompilerGeneratedFiles>true</EmitCompilerGeneratedFiles>
  <!-- Optional: customise output path (default: obj/Debug/<tfm>/generated/) -->
  <CompilerGeneratedFilesOutputPath>$(BaseIntermediateOutputPath)Generated</CompilerGeneratedFilesOutputPath>
</PropertyGroup>
```

______________________________________________________________________

## Minimal Working Example

This generator finds every class marked with `[GenerateToString]` and emits a `ToString()` override that lists all public properties.

### Step 1 — Attribute Stub

The generator needs to inject the attribute definition itself so consumers don't need a separate package:

```csharp
// In the generator project — emitted to the compilation via RegisterPostInitializationOutput
internal static class AttributeSource
{
    public const string AttributeFullName = "MyApp.GenerateToStringAttribute";

    public const string Source = """
        namespace MyApp
        {
            [System.AttributeUsage(System.AttributeTargets.Class, Inherited = false)]
            public sealed class GenerateToStringAttribute : System.Attribute { }
        }
        """;
}
```

### Step 2 — Generator Implementation

```csharp
using System.Collections.Immutable;
using System.Text;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;
using Microsoft.CodeAnalysis.Text;

[Generator]
public sealed class ToStringGenerator : IIncrementalGenerator
{
    public void Initialize(IncrementalGeneratorInitializationContext context)
    {
        // Inject the marker attribute into every compilation that uses this generator
        context.RegisterPostInitializationOutput(ctx =>
            ctx.AddSource("GenerateToStringAttribute.g.cs",
                SourceText.From(AttributeSource.Source, Encoding.UTF8)));

        // Find all classes decorated with [GenerateToString]
        IncrementalValuesProvider<ClassDeclarationSyntax> targets =
            context.SyntaxProvider
                   .ForAttributeWithMetadataName(
                       AttributeSource.AttributeFullName,
                       predicate: static (node, _) => node is ClassDeclarationSyntax,
                       transform: static (ctx, _) => (ClassDeclarationSyntax)ctx.TargetNode);

        // Pair each class with the compilation's semantic model
        IncrementalValueProvider<(Compilation Left, ImmutableArray<ClassDeclarationSyntax> Right)> combined =
            context.CompilationProvider.Combine(targets.Collect());

        context.RegisterSourceOutput(combined,
            static (spc, pair) => Generate(pair.Left, pair.Right, spc));
    }

    private static void Generate(
        Compilation compilation,
        ImmutableArray<ClassDeclarationSyntax> classes,
        SourceProductionContext context)
    {
        foreach (ClassDeclarationSyntax classDecl in classes)
        {
            SemanticModel model = compilation.GetSemanticModel(classDecl.SyntaxTree);

            if (model.GetDeclaredSymbol(classDecl) is not INamedTypeSymbol classSymbol)
                continue;

            string source = BuildToString(classSymbol);
            // Hint is the filename; must be unique across all generated files
            context.AddSource($"{classSymbol.Name}.ToString.g.cs",
                SourceText.From(source, Encoding.UTF8));
        }
    }

    private static string BuildToString(INamedTypeSymbol classSymbol)
    {
        string namespaceName = classSymbol.ContainingNamespace.IsGlobalNamespace
            ? string.Empty
            : classSymbol.ContainingNamespace.ToDisplayString();

        // Collect public, readable instance properties
        var properties = classSymbol
            .GetMembers()
            .OfType<IPropertySymbol>()
            .Where(p => p.DeclaredAccessibility == Accessibility.Public
                        && !p.IsStatic
                        && p.GetMethod is not null)
            .ToList();

        var sb = new StringBuilder();

        if (!string.IsNullOrEmpty(namespaceName))
            sb.AppendLine($"namespace {namespaceName};").AppendLine();

        sb.AppendLine($"partial class {classSymbol.Name}");
        sb.AppendLine("{");
        sb.AppendLine("    public override string ToString()");
        sb.AppendLine("    {");
        sb.Append($"        return $\"{classSymbol.Name} {{ ");

        for (int i = 0; i < properties.Count; i++)
        {
            IPropertySymbol prop = properties[i];
            sb.Append($"{prop.Name} = {{{prop.Name}}}");
            if (i < properties.Count - 1)
                sb.Append(", ");
        }

        sb.AppendLine(" }\";");
        sb.AppendLine("    }");
        sb.AppendLine("}");

        return sb.ToString();
    }
}
```

### Step 3 — Consumer Usage

```csharp
using MyApp;

[GenerateToString]
public partial class Person
{
    public string FirstName { get; init; } = "";
    public string LastName  { get; init; } = "";
    public int    Age       { get; init; }
}

// Generated output (in obj/Generated/Person.ToString.g.cs):
//
// namespace MyApp;
//
// partial class Person
// {
//     public override string ToString()
//     {
//         return $"Person { FirstName = {FirstName}, LastName = {LastName}, Age = {Age} }";
//     }
// }

var p = new Person { FirstName = "Ada", LastName = "Lovelace", Age = 36 };
Console.WriteLine(p); // Person { FirstName = Ada, LastName = Lovelace, Age = 36 }
```

Note: the consumer class must be `partial` so the compiler can merge the generated file into the same type.

______________________________________________________________________

## Syntax and Semantic Model

Understanding the distinction between the syntax tree and the semantic model is essential for writing generators correctly.

### SyntaxNode — Structural / Textual

`SyntaxNode` and its subtypes (`ClassDeclarationSyntax`, `MethodDeclarationSyntax`, etc.) represent the raw parsed structure of the source. They carry no type resolution — they are pure text structure.

```csharp
// SyntaxNode: you can see the text "string" but not that it resolves to System.String
ClassDeclarationSyntax classDecl = ...; // from SyntaxProvider
string className = classDecl.Identifier.Text;       // "Person"
bool isPartial   = classDecl.Modifiers
                             .Any(m => m.IsKind(SyntaxKind.PartialKeyword));
```

Key `SyntaxNode` subtypes (from `Microsoft.CodeAnalysis.CSharp.Syntax`):

| Type                         | Represents                                     |
| ---------------------------- | ---------------------------------------------- |
| `ClassDeclarationSyntax`     | `class Foo { }`                                |
| `RecordDeclarationSyntax`    | `record Foo(...)`                              |
| `MethodDeclarationSyntax`    | A method declaration                           |
| `AttributeSyntax`            | `[Attribute]` on a member                      |
| `TypeSyntax`                 | A type reference (e.g., `string`, `List<int>`) |
| `InvocationExpressionSyntax` | A method call expression                       |

### SemanticModel — Resolved / Typed

`SemanticModel` is obtained from the `Compilation` and provides type-resolved information.

```csharp
private static void Analyse(Compilation compilation, ClassDeclarationSyntax classDecl)
{
    SemanticModel model = compilation.GetSemanticModel(classDecl.SyntaxTree);

    // INamedTypeSymbol carries full type information
    INamedTypeSymbol? symbol = model.GetDeclaredSymbol(classDecl);
    if (symbol is null) return;

    string fullName  = symbol.ToDisplayString(); // "MyNamespace.Person"
    bool isAbstract  = symbol.IsAbstract;
    bool isRecord    = symbol.IsRecord;

    // Walk base types
    INamedTypeSymbol? baseType = symbol.BaseType; // INamedTypeSymbol for the base class

    // Inspect attributes
    foreach (AttributeData attr in symbol.GetAttributes())
    {
        string attrName = attr.AttributeClass?.ToDisplayString() ?? "";
        // Read constructor args: attr.ConstructorArguments
        // Read named args:       attr.NamedArguments
    }

    // Inspect members
    foreach (ISymbol member in symbol.GetMembers())
    {
        if (member is IPropertySymbol prop)
        {
            ITypeSymbol propType = prop.Type;  // full type, e.g., System.String
        }
        if (member is IMethodSymbol method)
        {
            bool isAsync = method.IsAsync;
            ITypeSymbol returnType = method.ReturnType;
        }
    }
}
```

### Key ISymbol Types

| Interface              | Represents                                         |
| ---------------------- | -------------------------------------------------- |
| `INamedTypeSymbol`     | A class, struct, interface, enum, or delegate type |
| `IMethodSymbol`        | A method, constructor, or operator                 |
| `IPropertySymbol`      | A property                                         |
| `IFieldSymbol`         | A field                                            |
| `IParameterSymbol`     | A method/constructor parameter                     |
| `ITypeParameterSymbol` | A generic type parameter (`T`)                     |
| `INamespaceSymbol`     | A namespace                                        |
| `IAssemblySymbol`      | An assembly                                        |

`ISymbol.ToDisplayString()` gives the fully-qualified name. `ISymbol.ContainingType` and `ISymbol.ContainingNamespace` walk the containing hierarchy.

### Checking for a Specific Attribute

```csharp
private static bool HasAttribute(ISymbol symbol, string fullyQualifiedAttributeName)
{
    return symbol
        .GetAttributes()
        .Any(a => a.AttributeClass?.ToDisplayString() == fullyQualifiedAttributeName);
}
```

Using `ForAttributeWithMetadataName` in the pipeline is preferred over this pattern when building an incremental generator because it caches the filtering properly.

______________________________________________________________________

## Roslyn Analyzer Basics

Analyzers and source generators share the Roslyn API surface but serve different purposes:

- **Analyzer** — inspects code and reports diagnostics (warnings, errors). Can also supply code fixes.
- **Source generator** — adds new source files. Cannot modify existing code.

Both live in the same class library project.

### Minimal Analyzer

```csharp
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;
using Microsoft.CodeAnalysis.Diagnostics;
using System.Collections.Immutable;

[DiagnosticAnalyzer(LanguageNames.CSharp)]
public sealed class MustBePartialAnalyzer : DiagnosticAnalyzer
{
    private static readonly DiagnosticDescriptor Rule = new(
        id:                 "GEN001",
        title:              "Class with [GenerateToString] must be partial",
        messageFormat:      "Class '{0}' is decorated with [GenerateToString] but is not partial",
        category:           "Usage",
        defaultSeverity:    DiagnosticSeverity.Error,
        isEnabledByDefault: true,
        description:        "Source generators require the target class to be partial.");

    public override ImmutableArray<DiagnosticDescriptor> SupportedDiagnostics
        => ImmutableArray.Create(Rule);

    public override void Initialize(AnalysisContext ctx)
    {
        // Do not analyse generated files — avoids infinite loops
        ctx.ConfigureGeneratedCodeAnalysis(GeneratedCodeAnalysisFlags.None);
        ctx.EnableConcurrentExecution();

        ctx.RegisterSyntaxNodeAction(AnalyseClassDeclaration,
            SyntaxKind.ClassDeclaration);
    }

    private static void AnalyseClassDeclaration(SyntaxNodeAnalysisContext ctx)
    {
        var classDecl = (ClassDeclarationSyntax)ctx.Node;

        bool hasAttr = classDecl.AttributeLists
            .SelectMany(al => al.Attributes)
            .Any(a => a.Name.ToString() is "GenerateToString" or "GenerateToStringAttribute");

        if (!hasAttr) return;

        bool isPartial = classDecl.Modifiers.Any(SyntaxKind.PartialKeyword);
        if (isPartial) return;

        Diagnostic diagnostic = Diagnostic.Create(
            Rule,
            classDecl.Identifier.GetLocation(),
            classDecl.Identifier.Text);

        ctx.ReportDiagnostic(diagnostic);
    }
}
```

### Adding a Code Fix

```csharp
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CodeActions;
using Microsoft.CodeAnalysis.CodeFixes;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;
using System.Collections.Immutable;
using System.Composition;

[ExportCodeFixProvider(LanguageNames.CSharp, Name = nameof(MustBePartialCodeFix))]
[Shared]
public sealed class MustBePartialCodeFix : CodeFixProvider
{
    public override ImmutableArray<string> FixableDiagnosticIds
        => ImmutableArray.Create("GEN001");

    public override FixAllProvider GetFixAllProvider()
        => WellKnownFixAllProviders.BatchFixer;

    public override async Task RegisterCodeFixesAsync(CodeFixContext context)
    {
        SyntaxNode? root = await context.Document
            .GetSyntaxRootAsync(context.CancellationToken)
            .ConfigureAwait(false);

        if (root is null) return;

        Diagnostic diagnostic = context.Diagnostics[0];
        var classDecl = root.FindToken(diagnostic.Location.SourceSpan.Start)
                            .Parent?
                            .AncestorsAndSelf()
                            .OfType<ClassDeclarationSyntax>()
                            .FirstOrDefault();

        if (classDecl is null) return;

        context.RegisterCodeFix(
            CodeAction.Create(
                title:              "Make class partial",
                createChangedDocument: _ =>
                {
                    ClassDeclarationSyntax newDecl = classDecl.AddModifiers(
                        SyntaxFactory.Token(SyntaxKind.PartialKeyword));
                    SyntaxNode newRoot = root.ReplaceNode(classDecl, newDecl);
                    return Task.FromResult(context.Document.WithSyntaxRoot(newRoot));
                },
                equivalenceKey: "GEN001_MakePartial"),
            diagnostic);
    }
}
```

Full coverage of analyzers and code-fix providers is in the [Roslyn SDK documentation](https://learn.microsoft.com/en-us/dotnet/csharp/roslyn-sdk/).

______________________________________________________________________

## Interceptors (C# 12, Experimental / Preview)

> **Warning**: Interceptors are an experimental feature first available in C# 12 as a preview. The API and attribute names may change. Opt in with `<LangVersion>preview</LangVersion>` and `<InterceptorsPreviewNamespaces>` (or `<InterceptorsNamespaces>` in newer SDKs). Do not use in production libraries unless you can tolerate breaking changes.

### What They Do

An interceptor is a static method that redirects all calls made at a specific source location — identified by file, line, and column — to the interceptor method instead, **at compile time**. The original method is never called.

```csharp
// Consumer code (untouched)
var result = query.ToList();   // line 42, column 16 in Consumer.cs
```

```csharp
// Generated interceptor (in a generated file)
using System.Runtime.CompilerServices;

namespace MyApp.Generated
{
    file static class QueryInterceptors
    {
        [InterceptsLocation("Consumer.cs", line: 42, character: 16)]
        public static List<T> ToList_Intercepted<T>(this IQueryable<T> source)
        {
            // Emit SQL, call database, return results — no reflection
            return OptimizedExecutor.Execute<T>(source);
        }
    }
}
```

The `[InterceptsLocation]` attribute matches the exact call site. The method signature must be compatible with the original. **Note**: the attribute signature changed between .NET 8 (file + line + column) and .NET 9 (versioned checksum-based data string). The example above shows the .NET 8 experimental form; verify the current signature in the .NET 9+ SDK documentation before using.

### Enabling Interceptors

```xml
<!-- In the consumer project -->
<PropertyGroup>
  <LangVersion>preview</LangVersion>
  <InterceptorsNamespaces>$(InterceptorsNamespaces);MyApp.Generated</InterceptorsNamespaces>
</PropertyGroup>
```

### Use Cases

| Use case                   | Description                                                               |
| -------------------------- | ------------------------------------------------------------------------- |
| `IQueryable` rewriting     | Replace LINQ-to-objects calls with database-aware calls                   |
| Source-gen-powered mocking | Redirect interface method calls to test doubles at compile time           |
| `HttpClient` generation    | Replace `GetAsync` calls with typed client implementations                |
| Logging                    | Replace `ILogger.LogInformation(...)` calls with allocation-free variants |

Interceptors are the mechanism behind [minimal API AOT source generation](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/aot/) in ASP.NET Core 8+.

______________________________________________________________________

## Debugging Generators

Generators run inside the compiler/IDE host process, which makes attaching a debugger non-trivial.

### Method 1 — Launch Debugger from Generator Code

```csharp
public void Initialize(IncrementalGeneratorInitializationContext context)
{
#if DEBUG
    if (!System.Diagnostics.Debugger.IsAttached)
        System.Diagnostics.Debugger.Launch();
#endif
    // ... rest of Initialize
}
```

This pops a dialog asking which debugger to attach. Remove before shipping; it halts every build if left in.

### Method 2 — Unit Test the Generator

This is the recommended approach for day-to-day development. Use `Microsoft.CodeAnalysis.CSharp.Testing` (or `CSharpSourceGeneratorTest<TGenerator, TVerifier>` from `Microsoft.CodeAnalysis.CSharp.SourceGenerators.Testing`):

```csharp
[Fact]
public async Task GeneratesCorrectToString()
{
    string source = """
        using MyApp;
        [GenerateToString]
        public partial class Person
        {
            public string Name { get; init; } = "";
            public int Age { get; init; }
        }
        """;

    string expected = """
        // <auto-generated/>
        partial class Person
        {
            public override string ToString()
            {
                return $"Person { Name = {Name}, Age = {Age} }";
            }
        }
        """;

    await new CSharpSourceGeneratorTest<ToStringGenerator, DefaultVerifier>
    {
        TestCode = source,
        ExpectedDiagnostics = { },
        TestState = { GeneratedSources = { ("ToStringGenerator/Person.ToString.g.cs", expected) } }
    }.RunAsync();
}
```

### Method 3 — Inspect Generated Files on Disk

Enable `<EmitCompilerGeneratedFiles>true</EmitCompilerGeneratedFiles>` in the consumer project (see [Project Setup](#project-setup)) and open the files under `obj/Debug/<tfm>/generated/`.

### Method 4 — Analyzer Output

Run `dotnet build -v diag 2>&1 | Select-String "Generator"` in PowerShell to see generator load/execution messages from MSBuild.

______________________________________________________________________

## Common Patterns in BCL and Ecosystem

| Attribute / API                                | Generator / Feature              | What it generates                                                                                              |
| ---------------------------------------------- | -------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `[JsonSerializable(typeof(T))]`                | `System.Text.Json` source gen    | A `JsonSerializerContext` subclass with type-specific serializers and deserializers; zero-reflection, AOT-safe |
| `[GeneratedRegex("pattern", options)]`         | `System.Text.RegularExpressions` | A `Regex` subclass with the automaton compiled at build time; `partial` method returns it                      |
| `[LoggerMessage(EventId, Level, "msg {val}")]` | `Microsoft.Extensions.Logging`   | A `partial` log method that avoids boxing, string formatting, and `params object[]` allocation                 |
| `[LibraryImport("lib.dll")]`                   | `System.Runtime.InteropServices` | Explicit marshalling code for P/Invoke; replaces `[DllImport]` for AOT scenarios                               |
| `[ObservableProperty]`                         | CommunityToolkit.Mvvm            | Backing field + `INotifyPropertyChanged` boilerplate for MVVM view models                                      |
| `[AutoInterface]`                              | Third-party libraries            | Generates the interface definition from a concrete class                                                       |

### Using `[JsonSerializable]`

```csharp
// In a partial JsonSerializerContext subclass:
[JsonSerializable(typeof(Person))]
[JsonSerializable(typeof(List<Person>))]
internal sealed partial class AppJsonContext : JsonSerializerContext { }

// Usage — serialiser is looked up from the context, not via reflection:
string json = JsonSerializer.Serialize(person, AppJsonContext.Default.Person);
```

### Using `[GeneratedRegex]`

```csharp
public static partial class Patterns
{
    // The method must be static partial and return Regex
    [GeneratedRegex(@"\b\d{4}-\d{2}-\d{2}\b")]   // do NOT add RegexOptions.Compiled — invalid here
    public static partial Regex IsoDate();
}

bool match = Patterns.IsoDate().IsMatch("2026-05-31"); // true
```

### Using `[LoggerMessage]`

```csharp
public static partial class Log
{
    [LoggerMessage(1, LogLevel.Information, "Processing order {OrderId} for customer {CustomerId}")]
    public static partial void ProcessingOrder(ILogger logger, int orderId, string customerId);
}

Log.ProcessingOrder(logger, 42, "CUST-001");
// No boxing, no params object[], no string allocation unless the log level is enabled
```

______________________________________________________________________

## Limitations

Understanding what source generators cannot do is as important as knowing what they can.

| Limitation                  | Detail                                                                                                                                                                                                                   |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Output is additive only** | A generator can add new `.cs` files to the compilation but cannot modify, delete, or replace existing source files. If you need to change behaviour in existing code, use `partial` classes/methods as extension points. |
| **No disk I/O**             | Generators run in the compiler host process and must not perform file system reads outside of `AdditionalTextsProvider` (which surfaces files explicitly listed as `<AdditionalFiles>` in the project).                  |
| **No network calls**        | Generators must complete quickly and deterministically. Network I/O would make builds non-reproducible and freeze the IDE.                                                                                               |
| **No mutable shared state** | The incremental pipeline may evaluate nodes on multiple threads or out of order. Static mutable state in a generator causes race conditions and incorrect caching behaviour.                                             |

### Generator Development Constraints

| Limitation                               | Detail                                                                                                                                                                                                                                                                                 |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Generator bugs cause compiler errors** | If a generator throws an unhandled exception, the compiler reports a `CS8785` error pointing at the generator, not the user's code. The error message often gives limited context. Use try/catch liberally in `Execute` and emit a diagnostic instead of letting exceptions propagate. |
| **netstandard2.0 target**                | The generator must target `netstandard2.0`, which means no `record` types, no C# 9+ features unless you use `#nullable enable` and polyfill attributes.                                                                                                                                |
| **Testing requires special packages**    | You cannot run generators in a normal unit test without the `Microsoft.CodeAnalysis.CSharp` and testing helper packages. `dotnet test` must reference `Microsoft.CodeAnalysis.CSharp.Testing`.                                                                                         |
| **IDE hot-reload limitations**           | Incremental generators update on each keystroke, but very slow pipelines (accidentally calling `GetSemanticModel` too early) degrade the IDE. Keep predicate lambdas cheap — they run on every syntax change.                                                                          |

### Reporting Diagnostics Instead of Throwing

```csharp
// In RegisterSourceOutput — always catch and report rather than throw
context.RegisterSourceOutput(combined, static (spc, pair) =>
{
    try
    {
        Execute(pair.Left, pair.Right, spc);
    }
    catch (Exception ex)
    {
        spc.ReportDiagnostic(Diagnostic.Create(
            new DiagnosticDescriptor(
                "GEN999", "Generator error",
                "ToStringGenerator failed: {0}", "Internal",
                DiagnosticSeverity.Error, true),
            Location.None,
            ex.Message));
    }
});
```

______________________________________________________________________

## Quick Reference

```csharp
// Implement the interface
[Generator]
public sealed class MyGen : IIncrementalGenerator
{
    public void Initialize(IncrementalGeneratorInitializationContext ctx) { }
}

// Inject always-present source (e.g., marker attributes)
ctx.RegisterPostInitializationOutput(c =>
    c.AddSource("Attr.g.cs", SourceText.From(source, Encoding.UTF8)));

// Filter by attribute — preferred
ctx.SyntaxProvider.ForAttributeWithMetadataName(
    "My.Namespace.MyAttribute",
    predicate: (node, _) => node is ClassDeclarationSyntax,
    transform: (ctx, _) => (ClassDeclarationSyntax)ctx.TargetNode);

// Filter by arbitrary predicate
ctx.SyntaxProvider.CreateSyntaxProvider(
    predicate: (node, _) => node is ClassDeclarationSyntax c && ...,
    transform: (ctx, _) => (ClassDeclarationSyntax)ctx.Node);

// Pair with compilation (for semantic info)
ctx.CompilationProvider.Combine(provider.Collect());

// Emit generated source
spc.AddSource("FileName.g.cs", SourceText.From(code, Encoding.UTF8));

// Get symbol from syntax node
SemanticModel model = compilation.GetSemanticModel(node.SyntaxTree);
INamedTypeSymbol? symbol = model.GetDeclaredSymbol(classDecl);

// Walk members
symbol.GetMembers().OfType<IPropertySymbol>();
symbol.GetMembers().OfType<IMethodSymbol>();

// Read attribute data
symbol.GetAttributes()
      .FirstOrDefault(a => a.AttributeClass?.Name == "MyAttribute")
      ?.NamedArguments;
```

See the [Roslyn source generators documentation](https://github.com/dotnet/roslyn/blob/main/docs/features/source-generators.cookbook.md) for the complete API reference and additional patterns.
