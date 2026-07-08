# Add AL App - Complete Reference Guide

Version: 1.0\
Last Updated: January 23, 2026\
Purpose: Complete technical reference for the "Add AL App" GitHub Actions workflow
Language: AL Language for Microsoft Dynamics 365 Business Central

______________________________________________________________________

## Quick Start?

**Looking for a quick how-to guide?** → See \[HOW_TO_ADD_NEW_AL_APP.md\](../../HOW end of document...content...)

______________________________________________________________________

(Rest of the original content is assumed to be correctly formatted and thus not included in this example.)

## ⚠️ Important: Read This First

### This Guide Is For AL Language (Business Central) Only

This workflow is **specifically for Business Central AL development**. It is not applicable to:

- ❌ Python projects
- ❌ C#/.NET projects
- ❌ Java projects
- ❌ TypeScript projects
- ❌ Other programming languages

**This is part of a multi-language template, but this specific workflow only works with AL Language.**

### Template Usage Workflow

```yaml
Step 1: Create Repository
├─ Use GitHub's "Use this template" button
└─ Clone the multi-language template

Step 2: Initialize for Your Language
├─ If AL Language: May need initialization workflow
├─ If Python: Use Python setup
├─ If C#: Use .NET setup
└─ etc.

Step 3: Add Apps (AL ONLY - YOU ARE HERE)
├─ Run "Add AL App" workflow (first time)
├─ Run "Add AL App" workflow (second app)
├─ Run "Add AL App" workflow (third app)
└─ Repeat as needed for multiple apps

Step 4: Develop
└─ Code, test, deploy
```

### When to Use This Workflow

✅ **Use when:**

- Your repository is already set up for AL/Business Central
- You want to add a new AL extension/app
- You need another ID range for a new module
- You're creating a multi-app BC solution

❌ **Don't use when:**

- Just created repository from template (initialize first)
- Working with Python/C#/Java/other languages
- Need to set up AL environment initially

______________________________________________________________________

# Table of Contents

## Overview

## Prerequisites

## Quick Start

## Step-by-Step Guide

## Input Parameters Explained

## Folder Structure Options

## ID Range Management

## What Gets Created

## Common Scenarios

## Troubleshooting

## Best Practices

## FAQ

______________________________________________________________________

## Overview

**This guide is specifically for Business Central AL Language development.**

The **"Add AL App"** workflow is a GitHub Actions automation that creates a new AL (Application Language) extension in your **existing** Business Central repository. It handles all the scaffolding, configuration, and documentation so you can start coding immediately.

### Who This Is For

✅ **Use this workflow if:**

- You have an existing AL repository for Business Central
- You want to add another app/extension to your BC solution
- You're building a multi-app BC environment
- You need to manage multiple ID ranges

❌ **This is NOT for:**

- Converting Python/C#/Java projects to AL
- Initial repository setup (use template initialization instead)
- Non-Business Central projects
- Creating your first repository from the template

### Workflow Position in Development Lifecycle

```yaml
1. Create repository from template
   ↓
2. Initialize for AL Language (if needed)
   ↓
3. [YOU ARE HERE] Add AL App workflow ← Use MULTIPLE times
   ↓
4. Develop AL code in VS Code
   ↓
5. Publish to Business Central
```

### What It Does

✅ Creates complete app directory structure\
✅ Generates proper `app.json` with unique GUID\
✅ Sets up VS Code debugging configuration\
✅ Prevents ID range conflicts automatically\
✅ Creates comprehensive README for the app\
✅ Updates root README with app list\
✅ Opens a Pull Request for review

### When to Use It

- 🆕 Adding a new extension to your BC repository
- 📦 Creating a multi-app BC solution
- 🏗️ Starting a new module with its own ID range
- 🔄 Organizing code into separate apps

______________________________________________________________________

## Prerequisites

### Template Setup First

**⚠️ IMPORTANT: This workflow is for EXISTING repositories only.**

**Before using this workflow, you must:**

1. **Create your repository from this template**

   - Use GitHub's "Use this template" button, OR
   - Clone this template repository, OR
   - Initialize your repository with AL template files

1. **Initialize for AL Language development**

   - Run the "Initialize Repository" workflow (if available), OR
   - Manually set up your repository for Business Central development

1. **Have at least the workflow file present**

   - Ensure `.github/workflows/add-al-app.yml` exists in your repository

**This workflow does NOT:**

- ❌ Convert non-AL repositories to AL repositories
- ❌ Set up AL development environment from scratch
- ❌ Install VS Code or AL Language extension
- ❌ Configure Business Central server connection

**This workflow DOES:**

- ✅ Add new AL apps to existing AL repositories
- ✅ Create app structure for additional extensions
- ✅ Manage ID ranges across multiple apps

### Required

- ✅ GitHub repository initialized for AL Language (Business Central) development
- ✅ `.github/workflows/add-al-app.yml` file present in repository
- ✅ Access to GitHub Actions (Actions tab enabled)
- ✅ Write permissions to the repository
- ✅ Available ID range (50100-99999 for custom extensions)

### Recommended Knowledge

- Basic understanding of Business Central extensions
- Familiarity with AL Language
- Knowledge of object ID ranges in BC
- Experience with GitHub Pull Requests

### Local Development Setup (Optional but Recommended)

To develop the apps after creation, you'll need locally:

- VS Code with AL Language extension
- Business Central development environment (local server or Docker)
- AL Language symbols downloaded

______________________________________________________________________

## Quick Start

**5 minutes to create a new AL app:**

1. **Navigate to GitHub Actions**

   - Go to your repository on GitHub
   - Click **Actions** tab

1. **Select the Workflow**

   - Find **"➕ Add New AL App"** in the left sidebar
   - Click on it

1. **Run the Workflow**

   - Click **"Run workflow"** button (top right)
   - Fill in the form (see [Input Parameters](#input-parameters-explained))
   - Click **"Run workflow"** (green button)

1. **Wait for Completion**

   - Watch the workflow run (takes ~30 seconds)
   - Check for green checkmark

1. **Review and Merge PR**

   - Click the PR link in workflow summary
   - Review the changes
   - Merge when ready

1. **Start Coding!**

   - Open the new app folder in VS Code
   - Press F5 to publish to BC
   - Create your first AL object

______________________________________________________________________

## Step-by-Step Guide

### Step 1: Navigate to Actions Tab

![image](https://user-images.githubusercontent.com/example/actions-tab.png)

1. Open your repository on GitHub
1. Click the **"Actions"** tab in the top navigation
1. You should see a list of workflows

### Step 2: Select "Add New AL App" Workflow

![image](https://user-images.githubusercontent.com/example/workflow-list.png)

1. Look in the left sidebar under "All workflows"
1. Find **"➕ Add New AL App"**
1. Click on it to open the workflow page

### Step 3: Click "Run workflow"

![image](https://user-images.githubusercontent.com/example/run-workflow-button.png)

1. On the right side, click **"Run workflow"** dropdown button
1. A form will appear with input fields

### Step 4: Fill in the Form

![image](https://user-images.githubusercontent.com/example/workflow-form.png)

Fill in all required fields (see [Input Parameters](#input-parameters-explained) for details):

**Required Fields:**

- **App Name**: `WarehouseExtension` (example)
- **ID Range From**: `50200`
- **ID Range To**: `50299`
- **Target**: Select `Cloud` (or `OnPrem`/`Extension`)
- **Folder Structure**: Select your preferred structure

**Optional Fields:**

- **App Description**: Brief description of the app
- **Publisher**: Leave empty to inherit from existing apps
- **App Version**: Defaults to `1.0.0.0`

### Step 5: Submit and Wait

1. Click **"Run workflow"** (green button at bottom of form)
1. The form will close and workflow will start
1. Wait 20-60 seconds for completion
1. Status: 🟡 Running → 🟢 Success or 🔴 Failed

### Step 6: Check Workflow Results

![image](https://user-images.githubusercontent.com/example/workflow-success.png)

**If successful:**

- ✅ Green checkmark appears
- 📋 Workflow summary shows app details
- 🔗 Link to Pull Request is provided

**If failed:**

- ❌ Red X appears
- 📜 Click on the workflow run to see detailed logs
- See [Troubleshooting](#troubleshooting) section

### Step 7: Review Pull Request

![image](https://user-images.githubusercontent.com/example/pr-view.png)

1. Click the PR link from workflow summary
1. Review the **"Files changed"** tab
1. Check that configuration is correct
1. Read the PR description for details

**What to verify:**

- App name is spelled correctly
- ID range is what you intended
- Folder structure matches your preference
- Publisher name is correct

### Step 8: Merge Pull Request

![image](https://user-images.githubusercontent.com/example/merge-pr.png)

1. If everything looks good, click **"Merge pull request"**
1. Confirm the merge
1. Delete the branch (optional, but recommended)

### Step 9: Start Development

1. Pull the changes to your local repository:

   ```bash
   git pull origin main
   ```

1. Open the new app folder in VS Code:

   ```bash
   code YourAppName/
   ```

1. The folder will have AL Language extension support

1. Press **F5** to publish to your BC instance

1. Start creating AL objects in the `src/` directory!

______________________________________________________________________

## Input Parameters Explained

### App Name (Required)

**Purpose**: The name of your AL extension\
**Format**: PascalCase recommended (no spaces)\
**Examples**:

- ✅ `WarehouseExtension`
- ✅ `SalesEnhancement`
- ✅ `CustomReports`
- ⚠️ `Warehouse Extension` (contains space - will work but not recommended)
- ❌ `warehouse-extension` (kebab-case not recommended)

**What it's used for:**

- Directory name at repository root
- Default app name in `app.json` (can be edited later)
- Branch name: `feature/add-app-{AppName}`
- PR title

### App Description (Optional)

**Purpose**: Brief description of what the app does\
**Format**: Plain text (1-2 sentences)\
**Default**: `"Business Central extension"` if not provided

**Examples**:

- `"Warehouse management with advanced bin tracking"`
- `"Sales order enhancements for Contoso requirements"`
- `"Custom reports for financial analysis"`

**What it's used for:**

- `brief` field in `app.json`
- `description` field in `app.json`
- README.md content
- PR description

### Publisher (Optional)

**Purpose**: Name of the company/organization publishing the extension\
**Format**: Plain text (your company name)\
**Default**: Inherits from existing apps, or `"Your Company Name"`

**Examples**:

- `"Contoso Ltd"`
- `"Acme Corporation"`
- `"Fabrikam Inc"`

**What it's used for:**

- `publisher` field in `app.json`
- Consistent across all apps in the repository

**💡 Tip**: Leave empty if you have existing apps - the workflow will automatically use the same publisher for consistency.

### ID Range From (Required)

**Purpose**: Starting object ID for this app\
**Format**: Integer between 50100 and 99999\
**Examples**: `50200`, `50300`, `50500`

**Business Central ID Ranges:**

- `1 - 49999`: Reserved by Microsoft (Base Application)
- `50000 - 99999`: Custom objects (your extensions)
- `50100+`: Recommended starting range for custom extensions

**What it's used for:**

- `idRanges[0].from` in `app.json`
- Conflict detection with other apps
- Documentation in README

### ID Range To (Required)

**Purpose**: Ending object ID for this app\
**Format**: Integer, must be > ID Range From\
**Examples**: `50299`, `50399`, `50599`

**Recommended Range Sizes:**

- Small app (10-30 objects): 50-100 IDs
- Medium app (30-100 objects): 100-200 IDs
- Large app (100+ objects): 200-500 IDs

**What it's used for:**

- `idRanges[0].to` in `app.json`
- Conflict detection with other apps
- Documentation in README

**⚠️ Important**: Once an app is created, changing ID ranges requires manual updates to all objects in the app.

### App Version (Optional)

**Purpose**: Initial semantic version of the app\
**Format**: `Major.Minor.Patch.Build` (e.g., `1.0.0.0`)\
**Default**: `1.0.0.0`

**Versioning Guidelines:**

- Start with `1.0.0.0` for new apps
- Use `0.1.0.0` for apps in development
- Follow semantic versioning principles

**What it's used for:**

- `version` field in `app.json`
- Documentation

### Target (Required)

**Purpose**: Deployment target for the extension\
**Format**: Dropdown selection\
**Options**:

- **Cloud**: For Business Central Online (SaaS)
- **OnPrem**: For on-premises BC installations
- **Extension**: For extensions published to AppSource

**Choose:**

- `Cloud` - Most common for modern BC development
- `OnPrem` - Legacy/on-premises deployments
- `Extension` - For ISV partners publishing to AppSource

**What it's used for:**

- `target` field in `app.json`
- Determines compilation rules and allowed APIs

### Folder Structure (Required)

**Purpose**: How to organize AL code files\
**Format**: Dropdown selection\
**Options**:

1. **By Object Type** (Tables, Pages, Codeunits)
1. **By Module** (custom folders)
1. **Flat** (all in src/)

See [Folder Structure Options](#folder-structure-options) for detailed explanation.

______________________________________________________________________

## Folder Structure Options

The workflow offers three ways to organize your AL code. Choose based on your project size and preferences.

### Option 1: By Object Type (Traditional BC Structure)

**When to use:**

- You're familiar with traditional BC development
- Team prefers type-based organization
- Medium to large apps (30+ objects)
- Multiple developers working on same app

**Directory structure:**

```javascript
YourApp/
├── .vscode/
│   └── launch.json
├── src/
│   ├── Tables/              # Table objects
│   ├── TableExtensions/     # Table extensions
│   ├── Pages/               # Page objects
│   ├── PageExtensions/      # Page extensions
│   ├── Codeunits/           # Codeunit objects
│   ├── Reports/             # Report objects
│   ├── Queries/             # Query objects
│   ├── XMLPorts/            # XMLPort objects
│   ├── Enums/               # Enum objects
│   ├── Interfaces/          # Interface objects
│   └── PermissionSets/      # Permission sets
├── app.json
└── README.md
```

**File naming convention:**

```Al
Tables/Customer.Table.al
Pages/CustomerCard.Page.al
Codeunits/SalesMgt.Codeunit.al
```

**Pros:**

- ✅ Easy to find objects by type
- ✅ Familiar to BC developers
- ✅ Clear separation of concerns
- ✅ Works well with BC extension analyzer rules

**Cons:**

- ❌ Related objects scattered across folders
- ❌ Can become cluttered with many objects
- ❌ Harder to see feature boundaries

### Option 2: By Module (Modern, Functionality-Based)

**When to use:**

- Building feature-rich applications
- Want to group related functionality
- Large apps with distinct modules
- Following domain-driven design principles

**Directory structure:**

```
YourApp/
├── .vscode/
│   └── launch.json
├── src/
│   ├── .examples/           # README with module examples
│   │   └── README.md
│   ├── Posting/             # All posting-related code
│   │   ├── PostingEngine.Codeunit.al
│   │   ├── PostingEntry.Table.al
│   │   └── PostingCard.Page.al
│   ├── Documents/           # Document management
│   │   ├── DocumentMgt.Codeunit.al
│   │   ├── Document.Table.al
│   │   └── DocumentList.Page.al
│   └── Setup/               # Configuration
│       ├── Setup.Table.al
│       └── SetupCard.Page.al
├── app.json
└── README.md
```

**File naming convention:**

```apl
ModuleName/FeatureName.ObjectType.al

Examples:
Posting/PostingEngine.Codeunit.al
Documents/Document.Table.al
Setup/SetupCard.Page.al
```

**Example modules:**

- `Posting/` - All posting logic
- `Documents/` - Document management
- `Setup/` - Configuration and settings
- `Integration/` - External system integrations
- `Reports/` - Reporting functionality
- `Security/` - Permission and access control

**Pros:**

- ✅ Related code stays together
- ✅ Easier to navigate large projects
- ✅ Better encapsulation
- ✅ Clear feature boundaries
- ✅ Easier to understand dependencies

**Cons:**

- ❌ Requires upfront module planning
- ❌ Less familiar to traditional BC developers
- ❌ Need to decide where objects belong

**💡 Tip**: Delete the `.examples/` folder once you start developing.

### Option 3: Flat (All Files in src/)

**When to use:**

- Small apps (\<20 objects)
- Quick prototypes
- Single-purpose extensions
- Personal/learning projects

**Directory structure:**

```javascript
YourApp/
├── .vscode/
│   └── launch.json
├── src/
│   ├── Customer.Table.al
│   ├── CustomerCard.Page.al
│   ├── SalesMgt.Codeunit.al
│   ├── ... (all AL files here)
│   └── README.md
├── app.json
└── README.md
```

**File naming convention:**

```ruby
ObjectName.ObjectType.al

Examples:
Customer.Table.al
CustomerCard.Page.al
SalesMgt.Codeunit.al
```

**Pros:**

- ✅ Simple and straightforward
- ✅ Good for small apps
- ✅ No folder navigation needed
- ✅ Quick to set up

**Cons:**

- ❌ Becomes cluttered with many files
- ❌ Hard to find objects in large apps
- ❌ No logical grouping

**⚠️ Recommendation**: Switch to module-based or object-type structure once you exceed 20 objects.

______________________________________________________________________

## ID Range Management

### Understanding ID Ranges

Business Central uses numeric IDs for all objects:

- Tables: IDs
- Pages: IDs
- Codeunits: IDs
- Reports: IDs
- etc.

**Each object must have a unique ID within your BC environment.**

### ID Range Rules

| Range           | Purpose                    | Who Uses It       |
| --------------- | -------------------------- | ----------------- |
| 1 - 49,999      | Microsoft base application | Microsoft only    |
| 50,000 - 50,099 | Reserved (avoid)           | Legacy/transition |
| 50,100 - 99,999 | Custom extensions          | **Your apps**     |
| 100,000+        | System/special use         | BC system         |

### How the Workflow Prevents Conflicts

The workflow automatically:

1. ✅ Scans all existing `app.json` files in repository
1. ✅ Extracts their ID ranges
1. ✅ Checks for overlap with requested range
1. ✅ Fails if conflict detected
1. ✅ Provides suggestions for available ranges

**Example conflict detection:**

```bash
❌ CONFLICT DETECTED!
   Existing app: WarehouseExtension/app.json
   Existing range: 50100 - 50199
   Requested range: 50150 - 50250

💡 Suggestion: Use a different ID range. Common ranges:
   - 50200-50299 (second app)
   - 50300-50399 (third app)
```

### Planning ID Ranges

**Strategy 1: Sequential Blocks**

- First app: 50100-50199 (100 IDs)
- Second app: 50200-50299 (100 IDs)
- Third app: 50300-50399 (100 IDs)
- etc.

**Strategy 2: By Magnitude**

- Small apps: 50-100 ID blocks
- Medium apps: 100-200 ID blocks
- Large apps: 200-500 ID blocks

**Strategy 3: By Category**

- Core apps: 50100-52099 (2000 IDs)
- Integration apps: 52100-54099 (2000 IDs)
- Reporting apps: 54100-56099 (2000 IDs)

### Best Practices

✅ **Do:**

- Reserve 10-20% extra IDs for future growth
- Document ID range assignments
- Use sequential ranges for simplicity
- Plan ranges before creating apps

❌ **Don't:**

- Use ranges below 50100
- Create overlapping ranges
- Use tiny ranges (\<50 IDs) unless app is very small
- Change ranges after app is published

### Managing Multiple Apps

**Example repository with 3 apps:**

| App Name           | ID Range    | Size | Objects    |
| ------------------ | ----------- | ---- | ---------- |
| WarehouseExtension | 50100-50199 | 100  | 45 objects |
| SalesEnhancement   | 50200-50299 | 100  | 32 objects |
| CustomReports      | 50300-50349 | 50   | 12 objects |

**Total used: 250 IDs out of 49,900 available**

______________________________________________________________________

## What Gets Created

When you run the workflow, it creates a complete app structure:

### File Structure

```bash
YourAppName/                          # ← Root app directory
├── .vscode/
│   └── launch.json                  # VS Code debug configuration
├── src/                             # Source code directory
│   └── (folders based on structure choice)
├── app.json                         # App manifest (MOST IMPORTANT)
└── README.md                        # App documentation

README.md (at repository root)       # ← Updated with app list
```

### app.json (App Manifest)

The most important file - defines your app's configuration:

```json
{
  "id": "a7f3c4e2-1b89-4d3c-9f2a-8e5d7c1a6b4e",  // Unique GUID
  "name": "YourAppName",
  "publisher": "Your Company Name",
  "version": "1.0.0.0",
  "brief": "Your app description",
  "description": "Your app description",
  "privacyStatement": "https://yourcompany.com/privacy",
  "EULA": "https://yourcompany.com/eula",
  "help": "https://yourcompany.com/help/YourAppName",
  "url": "https://yourcompany.com",
  "logo": "./logo.png",
  "dependencies": [
    {
      "id": "63ca2fa4-4f03-4f2b-a480-172fef340d3f",
      "name": "System Application",
      "publisher": "Microsoft",
      "version": "27.0.0.0"
    },
    {
      "id": "437dbf0e-84ff-417a-965d-ed2bb9650972",
      "name": "Base Application",
      "publisher": "Microsoft",
      "version": "27.0.0.0"
    }
  ],
  "screenshots": [],
  "platform": "27.0.0.0",              // BC 27.0
  "application": "27.0.0.0",
  "idRanges": [
    {
      "from": 50200,                   // Your ID range
      "to": 50299
    }
  ],
  "features": [
    "NoImplicitWith"                   // Modern AL feature
  ],
  "resourceExposurePolicy": {
    "allowDebugging": true,
    "allowDownloadingSource": false,
    "includeSourceInSymbolFile": false
  },
  "runtime": "12.0",                   // AL runtime version
  "target": "Cloud"                    // Deployment target
}
```

**Key fields to customize later:**

- `privacyStatement`, `EULA`, `help`, `url` - Update with your URLs
- `logo` - Add your company/app logo
- `screenshots` - Add app screenshots for AppSource

### launch.json (VS Code Configuration)

Debugging configuration for VS Code:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Publish: Your BC Server",
      "type": "al",
      "request": "launch",
      "server": "http://localhost",
      "serverInstance": "BC270",
      "port": 7049,
      "authentication": "Windows",
      "startupObjectType": "Page",
      "startupObjectId": 0,
      "schemaUpdateMode": "Synchronize",
      "breakOnError": true,
      "launchBrowser": true
    }
  ]
}
```

**Customize for your environment:**

- `server` - Your BC server URL
- `serverInstance` - Your BC instance name
- `port` - Your BC port (default: 7049)
- `authentication` - Windows, UserPassword, or AAD

### App README.md

Comprehensive documentation for the app:

**Sections included:**

1. Overview with version and publisher
1. ID range reminder
1. Folder structure visualization
1. Development instructions
1. Naming conventions guide
1. Dependencies list
1. Best practices checklist
1. Module organization tips (if applicable)

### Root README.md Update

The workflow updates your repository's root README.md with a table of all apps:

**Before workflow:**

```markdown


# My BC Repository

Welcome to my Business Central extensions.
```

**After workflow:**

````markdown


```markdown
# My BC Repository

## Introduction (not present in original text)

- Please refer to [our documentation](https://github.com/davegidea/mybcrepo_123456789).
- This repository contains a set of Business Central extensions written by Dave Gideon, which can be downloaded from the Microsoft Marketplace: 👉[Download](#) (link is placeholder and not actual link) # My BC Repository

## Table Of Contents
1. [Business Process Automation](#business-process-automation)
2. [Custom Fields for Formulas - Part I](#custom-fields-for-formulas---part-i)
3. [Custom Validations in Business Central# 3 Custom Valifications # My BC Repository (not present in original text, placeholder added to maintain hierarchy consistency with the rest of document structure)
4. ...and more!   
````

## Apps in this Repository

- [WarehouseExtension](https://github.de.marketwatch/extensions/)
  - Warehouse features (ID Range: `50100` to `50199`, Version: `1.0.0.0`)
- [YourNewApp](https://github.de.marketwatch/yournewapp)
  - Your description ([View Source Code][2]): ID Range: `50200` to `50299`, Version: `1.0.0.0`

\[2\]: # View Source Code URL for YourNewApp

## Common Scenarios

### Scenario 1: First App in Repository

**Situation**: Creating the first AL app in a new BC repository

**Steps:**

1. Run workflow with inputs:

   - App Name: `MainApp`
   - ID Range: `50100-50199`
   - Target: `Cloud`
   - Structure: `By Module`

1. Workflow creates initial app

1. No conflicts (first app)

1. Merge PR

1. Start developing main functionality

**Result**: Clean starting point for BC development

### Scenario 2: Adding Second App

**Situation**: Repository has one app, adding another

**Steps:**

1. Check existing ID range (e.g., 50100-50199)

1. Run workflow with:

   - App Name: `ReportsApp`
   - ID Range: `50200-50299` (next sequential block)
   - Target: `Cloud`
   - Structure: `By Object Type`

1. Publisher auto-detected from first app

1. No conflicts

1. Merge PR

**Result**: Two apps with different purposes and ID ranges

### Scenario 3: ID Range Conflict

**Situation**: Accidentally requesting overlapping ID range

**Steps:**

1. Existing app uses 50100-50199

1. Run workflow with:

   - ID Range: `50150-50250` (overlaps!)

1. Workflow detects conflict:

   ```
   ❌ ID range conflicts with existing app
   Existing: 50100-50199
   Requested: 50150-50250
   ```

1. Workflow fails (good!)

1. Re-run with: `50200-50299` (no overlap)

1. Success!

**Result**: Prevented potential object ID conflicts

### Scenario 4: Multi-App Organization

**Situation**: Large project with multiple apps

**Apps to create:**

1. `CoreApp` - Core business logic (50100-50299)
1. `IntegrationApp` - External APIs (50300-50399)
1. `ReportsApp` - Custom reports (50400-50449)
1. `SetupApp` - Configuration (50450-50499)

**Strategy:**

- Run workflow 4 times
- Each app has distinct ID range
- Each app can be versioned independently
- Each app has own dependencies

**Result**: Well-organized multi-app solution

### Scenario 5: Converting Monolithic to Multi-App

**Situation**: One large app needs to be split

**Steps:**

1. Identify modules in existing app
1. Plan ID ranges for new apps
1. Create new apps with workflow
1. Move AL files to appropriate new apps
1. Update object IDs to new ranges
1. Test thoroughly

**Result**: Modular, maintainable codebase

______________________________________________________________________

## Troubleshooting

### Issue: Workflow Fails with "ID Range Conflict"

**Error Message:**

```yaml
❌ Error: ID range conflicts with existing app: WarehouseExtension/app.json
   Existing range: 50100 - 50199
   Requested range: 50150 - 50250
```

**Cause**: Requested ID range overlaps with existing app

**Solution:**

1. Check existing ID ranges in repository
1. Choose non-overlapping range
1. Use suggested ranges from error message
1. Re-run workflow with new range

**Prevention:**

- Document ID ranges in repository
- Use sequential blocks (50100-50199, 50200-50299, etc.)
- Check `app.json` files before running workflow

### Issue: Workflow Fails with "jq Parse Error"

**Error Message:**

````bash
jq: parse error: Invalid numeric literal at line 34, column 0
Error: Process completed with exit code 5
```JSON

**Cause**: Malformed JSON in existing `app.json` file

**Solution:**

1. Check workflow logs to identify which `app.json` file failed
1. Validate JSON syntax in that file:
   ```bash
   jq . path/to/app.json
````

1. Fix JSON errors (missing commas, quotes, brackets)
1. Re-run workflow

**Common JSON errors:**

- Trailing comma in last array/object item
- Missing comma between items
- Unquoted keys
- Single quotes instead of double quotes

### Issue: App Directory Already Exists

**Error Message:**

````bash
❌ Error: App directory already exists: MyApp
```bash

**Cause**: Directory with same name already exists

**Solution:**

1. Choose different app name, or
1. Delete/rename existing directory if it's a mistake
1. Re-run workflow

**Prevention:**

- Check existing directories before running workflow
- Use unique, descriptive app names

### Issue: Publisher Not Detected

**Symptom**: App created with default publisher "Your Company Name"

**Cause**: No existing apps in repository to inherit publisher from

**Solution:**

1. Edit `app.json` manually to update publisher
1. Or, re-run workflow with publisher input filled in
1. For future apps, publisher will be inherited

**Prevention:**

- Always specify publisher in first app
- Or provide publisher input when running workflow

### Issue: Workflow Creates Wrong Folder Structure

**Symptom**: Expected module-based structure, got object-type structure

**Cause**: Selected wrong option in dropdown

**Solution:**

1. Close the PR (don't merge)
1. Delete the branch
1. Re-run workflow with correct structure option
1. New PR will be created

**Prevention:**

- Double-check dropdown selection before submitting
- Review PR before merging

### Issue: Can't Find Workflow in Actions Tab

**Cause**: Workflow file not present or disabled

**Solution:**

1. Check `.github/workflows/add-al-app.yml` exists
1. Check workflow is not disabled
1. Refresh GitHub page
1. Check repository permissions (need write access)

### Issue: VS Code Can't Find BC Server

**Symptom**: F5 fails with connection error

**Cause**: `launch.json` has wrong server configuration

**Solution:**

1. Open `YourApp/.vscode/launch.json`
1. Update server settings:
   - `server`: Your BC server URL
   - `serverInstance`: Your BC instance
   - `port`: Your BC port
1. Save and try F5 again

______________________________________________________________________

## Best Practices

### Planning

✅ **Plan ID ranges before creating apps**

- Document range assignments
- Reserve extra space for growth
- Use consistent block sizes

✅ **Choose folder structure thoughtfully**

- Small apps (\<20 objects): Flat
- Medium apps (20-100 objects): Object-type
- Large apps (100+ objects): Module-based

✅ **Use descriptive app names**

- PascalCase naming
- Clear purpose
- No generic names like "Extension1"

### Development

✅ **One feature per app when possible**

- Easier to version
- Simpler dependencies
- Better organization

✅ **Keep apps focused**

- Single responsibility principle
- Clear boundaries
- Minimal dependencies

✅ **Document app purpose clearly**

- Update README.md
- Add code comments
- Document major features

### ID Management

✅ **Stay within allocated range**

- Check range before creating objects
- Use next available ID in sequence
- Document ID usage

✅ **Leave gaps for related objects**

- Tables: 50100-50109 (10 IDs)
- Pages for those tables: 50110-50119 (10 IDs)
- Codeunits: 50120-50129 (10 IDs)

✅ **Reserve IDs for future expansion**

- Don't use entire range immediately
- Keep 10-20% buffer
- Plan for new features

### Version Control

✅ **Review PRs before merging**

- Check configuration
- Verify ID ranges
- Test locally if possible

✅ **Merge atomically**

- One app per PR
- Complete app structure
- All files included

✅ **Update documentation after merge**

- README.md updates
- Architecture docs
- Team communication

### Naming Conventions

✅ **Follow AL naming standards**

```al
// Tables
table 50200 "MY Customer"

// Pages
page 50210 "MY Customer Card"

// Codeunits
codeunit 50220 "MY Customer Mgt."
```bash

✅ **Use prefix for all objects**

- Helps identify your objects
- Prevents naming conflicts
- Example prefix: "MY" or your company initials

✅ **Be consistent across app**

- Same prefix everywhere
- Same naming pattern
- Same file naming

______________________________________________________________________

## FAQ

### Q: Do I use this workflow when first creating my repository from the template?

**A:** No. This workflow is for **adding apps to an existing AL repository**.

**Workflow order:**

1. First: Create repository from template (GitHub's "Use this template" button)
1. Then: Initialize repository for AL development (if needed)
1. Finally: Use "Add AL App" workflow to create apps (can be run multiple times)

### Q: I just created a repository from this template. What do I do first?

**A:**

1. Check if your repository has AL initialization workflow
1. If yes, run it to set up AL environment
1. If no, ensure `.github/workflows/add-al-app.yml` exists
1. Then use this "Add AL App" workflow to create your first app

### Q: Is this template Python-only?

**A:** No! This is a **multi-language template** that supports multiple technology stacks including:

- AL Language (Business Central)
- Python
- C#/.NET
- Java
- TypeScript
- Go
- Rust

This specific workflow is for **AL Language (Business Central)** projects only.

### Q: Can I use this workflow for Python/C#/Java projects?

**A:** No. This workflow is specifically for Business Central AL Language development. It creates AL-specific files (`app.json`, AL folder structures, BC configurations). For other languages, use their respective scaffolding tools.

### Q: Can I create multiple apps in one workflow run?

**A:** No, the workflow creates one app at a time. Run it multiple times for multiple apps. Each app gets its own PR.

### Q: Can I change the folder structure after creation?

**A:** Yes, you can manually move files between folders. The folder structure is just for organization - BC doesn't care about folder structure, only object IDs.

### Q: What if I make a mistake in the form?

**A:** Just don't merge the PR. Close it, delete the branch, and run the workflow again with correct values.

### Q: Can I use the same ID range in different repositories?

**A:** Yes! ID ranges only need to be unique within a single BC environment. Different repositories (that won't be deployed together) can reuse ranges.

### Q: Do I need to use all IDs in my range?

**A:** No, it's actually better to leave some unused for future expansion.

### Q: Can I create an app with ID range below 50100?

**A:** The workflow prevents this. Ranges below 50100 are reserved or not recommended for custom extensions.

### Q: How do I add dependencies between my apps?

**A:** Manually edit `app.json` and add your app to the `dependencies` array of the dependent app.

### Q: Can I change the target after creation?

**A:** Yes, edit the `target` field in `app.json`. But be aware some APIs are target-specific.

### Q: What BC version does the workflow use?

**A:** Currently BC 27.0 (Business Central 2025 release wave 2). This is configured in the workflow and can be updated.

### Q: Can I customize the workflow?

**A:** Yes! Edit `.github/workflows/add-al-app.yml` to change defaults, add inputs, or modify behavior.

### Q: How do I delete an app created by workflow?

**A:** If not merged: Close PR and delete branch. If merged: Manually delete the app directory and update README.md.

### Q: Does this work with multi-root VS Code workspaces?

**A:** Yes! Each app folder can be added to a multi-root workspace for easier development.

______________________________________________________________________

```markdown
## Additional Resources

### Documentation

- [Microsoft Learn - AL Development](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/)
- [AL Language Reference](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-reference-overview)
- [App.json File Documentation](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-json-files)

### Related Guides

- `docs/test-scenarios/TEST_SCENARIO_ADD_AL_APP_LOGGING.md`
- `.github/workflows/add-al-app.yml`
- AL Best Practices: [`.github/copilot-instructions.md`](#) (AL Language section)

### Community Resources

- AL Guidelines: https://alguidelines.dev/
- Business Central Community Forum: [https://community.dynamics.com/forums](https://community.dynamics.com/forums/)
```bash

### Getting Help

- **Check this guide for common scenarios and troubleshooting**
- **Review workflow logs in GitHub Actions to find detailed error messages**
- **Look at test scenarios example workflows**
- **Open a new issue on GitHub if you discover any bugs related to the workflow**

### Reporting Issues

When reporting issues, include:

- The name of your app and inputs used.
- Any specific error message displayed in the workflow logs.
- A screenshot or representation (if possible) displaying workflow log errors.
- Existing `app.json` files within the repository that may be related to this issue if applicable
````
