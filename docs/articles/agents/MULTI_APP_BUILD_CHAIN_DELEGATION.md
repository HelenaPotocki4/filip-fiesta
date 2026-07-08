# Multi-App AL Build Chain for Delegation

**Doc Type**: Knowledge

## The Problem

In multi-app AL projects (main app + test app), the test app depends on the main app's compiled `.app` file for symbol resolution. When delegating work that creates or modifies objects in the main app AND includes test code, agents must follow the build chain or they'll get stuck in infinite compilation loops.

## Build Chain (3 Steps)

```text
Step 1: Compile main app
    ↓
Step 2: Copy main .app → test app's .alpackages/
    ↓
Step 3: Compile test app
```

**Skipping Step 2** causes "symbol not found" errors. Agents that don't know this will try to "fix" the test code instead → infinite loop.

## Delegation Prompt Template

When delegating work spanning main + test apps, include this block:

````markdown
## Build Chain (CRITICAL — Follow This Order)

1. Compile main app:
   ```powershell
   & $compiler /project:"$gitRoot\Main App" /packagecachepath:"$gitRoot\Main App\.alpackages" 2>&1
   ```

2. Copy fresh .app to test packages:

   ```powershell
   $mainApp = Get-ChildItem "$gitRoot\Main App" -Filter "*.app" -Recurse |
       Where-Object { $_.DirectoryName -notmatch "\.alpackages" } |
       Sort-Object LastWriteTime -Descending | Select-Object -First 1
   Copy-Item $mainApp.FullName "$gitRoot\Test App\.alpackages\" -Force
   ```

3. THEN compile test app:

   ```powershell
   & $compiler /project:"$gitRoot\Test App" /packagecachepath:"$gitRoot\Test App\.alpackages" 2>&1
   ```

⚠️ If test compilation shows "symbol not found" for objects you just created in main app,
the cause is ALWAYS a missing Step 2. Do NOT modify test code — re-run the copy step.
````

## Applies To

- **AL (Business Central)**: Main app + Test app
- **Any multi-project solution**: Where project B depends on project A's output
- **.NET**: Solution with multiple projects referencing each other
- **Java**: Multi-module Maven/Gradle builds
- **TypeScript**: Monorepo with package dependencies

## Key Insight

Agents treat compilation errors as code bugs. In multi-app builds, compilation errors are often **infrastructure problems** (stale dependencies). The delegation prompt must distinguish between "fix your code" and "refresh the build chain."
