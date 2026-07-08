# 📘 How To: Add New AL App (Step-by-Step for Beginners)

**Quick Guide for Adding Business Central AL Extensions - No Experience Required!**

______________________________________________________________________

## 🎯 What This Guide Will Help You Do

By following these simple steps, you will:

- ✅ Create a repository from the template (if you don't have one yet)
- ✅ Create a new Business Central extension in your repository
- ✅ Get all the necessary files and folders automatically
- ✅ Avoid common mistakes (like ID conflicts)
- ✅ Be ready to start coding in 5-10 minutes

**No coding required for this setup!** Just follow the steps below.

______________________________________________________________________

## ⚠️ Before You Start

### 🚨 Two Ways to Initialize Your Repository

If you just created your repository from the template, it contains placeholders like `{{PROJECT_NAME}}` that must be replaced first.

**You have TWO options:**

#### Option 1: 🆕 Initialize + Create App in One Step (NEW!)

**Use the Add AL App workflow directly!** When running it:

1. Fill in your app details (name, ID range, etc.)
1. **ALSO fill in the [INIT] fields**:
   - 🆕 [INIT] Project Name: YourProjectName
   - 🆕 [INIT] Author name: Your Name
   - 🆕 [INIT] Author email: your.email@example.com

The workflow will:

- ✅ Replace all template placeholders with your project info
- ✅ Create your first AL app
- ✅ All done in one step!

**This is the EASIEST way for AL Language projects!**

#### Option 2: Initialize Repository First (Traditional)

**Run the separate Initialize Repository workflow:**

1. Go to your repository's **Actions** tab
1. Find and click **"🚀 Initialize Repository"** workflow
1. Click **"Run workflow"** button
1. Fill in your project details (name, author, etc.)
1. Wait for the workflow to complete
1. Review and merge the Pull Request it creates
1. **THEN** come back and run "Add AL App" workflow

**Why this matters:**

- Without initialization, your project will have unreplaced placeholders everywhere
- Files like `.github/agents/README.md` will show `{{PROJECT_NAME}}` instead of your actual project name

**💡 Recommendation**: Use **Option 1** for AL projects - it's simpler and faster!

**📖 See [QUICK_START.md](QUICK_START.md) for detailed initialization instructions**

______________________________________________________________________

### 🔐 One-Time Repository Setup (REQUIRED - Admin Only)

**⚠️ CRITICAL: Your repository MUST have correct permissions configured before this workflow will work!**

**If you get a "Permission Denied" error**, your repository administrator needs to configure GitHub Actions permissions. This is a **one-time setup** per repository.

**Quick Fix (Repository Admin):**

1. Go to **Settings** → **Actions** → **General** → **Workflow permissions**
1. Select **"Read and write permissions"**
1. Check ✅ **"Allow GitHub Actions to create and approve pull requests"**
1. Click **Save**

**⚠️ ALSO: Organization Action Restrictions**

**If you get "Actions not allowed" error**, your organization has security policies restricting which actions can be used. This requires **organization admin** to allow the required actions.

**Required actions:** `actions/checkout@v4`, `peter-evans/create-pull-request@v5`

**👉 See Problem 7 below for detailed fix instructions**

**📖 For complete setup instructions**: See **[REPOSITORY_SETUP.md](REPOSITORY_SETUP.md)** - Comprehensive guide for administrators

**👉 For troubleshooting permission errors**: See Problem 6 below

**✅ Once configured, all users can run the workflow without admin access.**

______________________________________________________________________

### Do You Already Have a Repository?

**Choose your path:**

**Path A: I DON'T have a repository yet** → Follow "Step 0" below to create one from the template first

**Path B: I ALREADY have a repository** → Skip to "Step 1" (you're ready to add an app)

______________________________________________________________________

## Step 0: Create Repository from Template (If You Don't Have One Yet)

**⚠️ IMPORTANT: Do this FIRST if you don't have a repository yet!**

### What to do:

1. **Go to the template repository:**

   - Open: `https://github.com/YourOrganization/New-Project-Template`
   - (Ask your admin for the exact template URL if different)

1. **Click "Use this template" button:**

   - Look for the green **"Use this template"** button (top right)
   - Click it
   - Select **"Create a new repository"**

**Visual guide:**

```
Top of template repository page:
┌────────────────────────────────────────────┐
│  Code  Issues  Pull requests              │
│                                            │
│                    [Use this template ▼] ◄─── Click here
└────────────────────────────────────────────┘
```

3. **Fill in the new repository form:**

| Field                    | What to enter                | Example                       |
| ------------------------ | ---------------------------- | ----------------------------- |
| **Owner**                | Your username/organization   | `contoso`                     |
| **Repository name**      | Name for your BC project     | `bc-extensions`               |
| **Description**          | Brief description (optional) | `Business Central extensions` |
| **Public/Private**       | Choose visibility            | Private (recommended)         |
| **Include all branches** | Leave unchecked              | ☐                             |

4. **Click "Create repository"**

   - Green button at bottom of form
   - Wait a few seconds for GitHub to copy the template

1. **IMPORTANT: Initialize your repository!**

   - After creating the repository, you MUST run the "Initialize Repository" workflow
   - See the "CRITICAL: Initialize Your Repository FIRST!" section above
   - Do NOT skip this step or you'll have placeholder issues

**✅ Done! You now have a repository.**

**Next:** Go back to the top and run "Initialize Repository" workflow, THEN continue to Step 1 to add your first AL app.

______________________________________________________________________

## Step 1: Go to Your Repository on GitHub

**What to do:**

1. Open your web browser
1. Go to `https://github.com/YourUsername/YourRepositoryName`
1. Make sure you're logged into GitHub

**Example:**

```
If your repository is: https://github.com/contoso/bc-extensions
Then open that URL in your browser
```

**If you just created the repository in Step 0:**

- GitHub should have taken you there automatically
- The URL is what you chose in the "Repository name" field

______________________________________________________________________

## Step 2: Click the "Actions" Tab

**What to do:**

1. Look at the top of the page
1. You'll see tabs: Code, Issues, Pull requests, **Actions**, Projects, etc.
1. Click on **"Actions"**

**Visual guide:**

```
┌─────────────────────────────────────────────┐
│ Code  Issues  Pull requests  [Actions] ◄─── Click here
└─────────────────────────────────────────────┘
```

______________________________________________________________________

### Step 3: Find and Run the "Add New AL App" Workflow

**What to do:**

1. On the left side, you'll see a list of workflows
1. Look for **"➕ Add New AL App"**
1. Click on it
1. On the right side, click the **"Run workflow"** button (it's blue/green)

**Visual guide:**

```
Left sidebar:              Right side:
┌──────────────────┐      ┌────────────────────┐
│ All workflows    │      │                    │
│ ➕ Add New AL    │◄──── │  [Run workflow] ◄──── Click this
│   App            │ Click│                    │
│ Other workflows  │      └────────────────────┘
└──────────────────┘
```

______________________________________________________________________

### Step 4: Fill in the Form (Most Important Part!)

A form will appear. Fill it in carefully:

#### Field 1: App Name

**What to enter:** The name of your extension (no spaces!)

**Good examples:**

- ✅ `WarehouseExtension`
- ✅ `SalesReports`
- ✅ `CustomPricing`

**Bad examples:**

- ❌ `Warehouse Extension` (has space)
- ❌ `warehouse-extension` (use capital letters)
- ❌ `My App` (has space)

**What to type:**

```
WarehouseExtension
```

______________________________________________________________________

#### Field 2: App Description (Optional)

**What to enter:** A short description of what this extension does

**Example:**

```
Warehouse management with bin tracking
```

______________________________________________________________________

#### Field 3: Publisher (Optional)

**What to enter:** Your company name

**Leave this empty** if you already have other apps - it will copy the publisher automatically.

**Example (if you fill it):**

```
Contoso Ltd
```

______________________________________________________________________

#### Field 4: ID Range From

**What to enter:** The starting number for your objects

**✨ NEW: You can now use Business Central range syntax!**

**Two ways to enter your range:**

**Method 1: BC Range Syntax (Easiest!)**
Enter the full range in this field using BC syntax: `from..to`

Example:

```
50100..50199
```

The workflow will automatically parse it! You can leave the "ID Range To" field empty.

**Method 2: Separate Numbers**
Enter just the start number here, and the end number in the next field.

Example:

```
50100
```

**💡 BC Range Syntax Explained:**
In Business Central filtering and AL Language, you write ranges like `100..10001` meaning "from 100 to 10001".

**This workflow now supports that syntax!** Just enter `50100..50199` in the "ID Range From" field, and we'll automatically:

- Parse it as: From=50100, To=50199
- Use those values in your app.json
- Work just like BC filtering!

**How to choose your range:**

- First app? Use: `50100..50199` (or 50100 and 50199 separately)
- Second app? Use: `50200..50299`
- Third app? Use: `50300..50399`
- And so on...

**Example inputs:**

```
✅ CORRECT - Any of these work:
   50100..50199  (BC range syntax - we'll parse it!)
   50100         (just start, put end in next field)
   
❌ WRONG - These don't work:
   50100.50199   (single decimal - invalid)
   50100...50199 (three dots - invalid)
   50,100        (commas - invalid)
```

**⚠️ Important:**

- Don't use the same numbers as your other apps!
- If you use BC range syntax (e.g., 50100..50199), you can leave "ID Range To" empty

______________________________________________________________________

#### Field 5: ID Range To

**What to enter:** The ending number for your objects

**💡 This field is OPTIONAL if you used BC range syntax in the previous field!**

**If you entered BC range syntax in Field 4** (e.g., `50100..50199`):

- You can **leave this field empty**
- The workflow already has both numbers from the range syntax

**If you entered just a number in Field 4** (e.g., `50100`):

- Enter the ending number here (e.g., `50199`)

**How to calculate:**

- Take your "From" number and add 99
- Example: If From = 50100, then To = 50199

**What to type:**

```
50199
```

(or leave empty if you used BC range syntax)

**Example combinations:**

**Option A: BC Range Syntax (Easiest)**

```
Field 4 (ID Range From): 50100..50199
Field 5 (ID Range To):   (leave empty)
```

**Option B: Separate Numbers**

```
Field 4 (ID Range From): 50100
Field 5 (ID Range To):   50199
```

Both options work exactly the same!

**❌ WRONG - Do NOT type:**

- `50100.50199` (no decimals!)
- `50199.0` (no decimals!)
- `50,199` (no commas!)

**✅ CORRECT:**

```
50199
```

or leave empty if using BC range syntax

**This gives you 100 numbers to use for your objects (50100 through 50199).**

______________________________________________________________________

#### Field 6: App Version (Optional)

**What to enter:** Version number

**Default:** `1.0.0.0` (recommended - just leave it)

______________________________________________________________________

#### Field 7: Target

**What to select:** Where will this extension run?

**Choose ONE:**

- ✅ `Cloud` - For Business Central Online (most common)
- `OnPrem` - For on-premises Business Central servers
- `Extension` - For AppSource extensions

**Most people select: Cloud**

______________________________________________________________________

#### Field 8: Folder Structure

**What to select:** How to organize your code files

**Choose ONE:**

**Option 1: By Module (Recommended for beginners)**

```
Your code organized by what it does:
├── Posting/        (all posting code)
├── Documents/      (all document code)
└── Setup/          (all setup code)
```

Select: `By Module (custom folders)`

**Option 2: By Object Type**

```
Your code organized by type:
├── Tables/         (all tables)
├── Pages/          (all pages)
└── Codeunits/      (all codeunits)
```

Select: `By Object Type (Tables, Pages, Codeunits)`

**Option 3: Flat (Only for tiny apps)**

```
Everything in one folder
```

Select: `Flat (all in src/)`

**Recommendation:** Choose "By Module" if you're not sure.

______________________________________________________________________

### Step 5: Click "Run workflow" (Submit the Form)

**What to do:**

1. Double-check all your entries
1. Click the green **"Run workflow"** button at the bottom
1. Wait for about 30 seconds

**You'll see:**

```
🟡 Workflow is running...
   ↓ (wait 30 seconds)
🟢 Workflow completed!
```

______________________________________________________________________

### Step 6: Review the Pull Request

**What happened:**
The workflow created a "Pull Request" (PR) with your new app.

**What to do:**

1. Click the link that says "View Pull Request" or "PR #XX"
1. Look at the "Files changed" tab
1. Make sure everything looks correct:
   - App name is spelled right ✅
   - ID range is correct ✅
   - No typos ✅

**What you're looking for:**

```
Files created:
├── YourAppName/
    ├── app.json          ◄─── Check the name and ID range
    ├── README.md         ◄─── Check description
    └── .vscode/
```

______________________________________________________________________

### Step 7: Merge the Pull Request

**What to do:**

1. If everything looks good, scroll down
1. Click **"Merge pull request"** (green button)
1. Click **"Confirm merge"**
1. You can delete the branch (optional)

**Visual:**

```
┌─────────────────────────────┐
│ [Merge pull request] ◄────── Click
└─────────────────────────────┘
         ↓
┌─────────────────────────────┐
│ [Confirm merge]      ◄────── Click again
└─────────────────────────────┘
```

**✅ Done! Your app is now in the repository!**

______________________________________________________________________

### Step 8: Get the Files on Your Computer

**What to do:**

1. Open VS Code on your computer
1. Open your repository folder
1. In VS Code terminal, type:

```bash
git pull origin main
```

**What this does:** Downloads the new app folder to your computer

______________________________________________________________________

### Step 9: Start Coding! 🎉

**What to do:**

1. In VS Code, open the folder: `YourAppName/`
1. Look inside the `src/` folder
1. Create your first AL file (like `MyTable.Table.al`)
1. Press **F5** to publish to Business Central

______________________________________________________________________

## 📚 Complete Examples

### Example 1: Creating Your First App (Using BC Range Syntax)

**Scenario:** You're creating your first warehouse extension

**Form values:**

```
App Name: WarehouseExtension
App Description: Warehouse management with bin tracking
Publisher: (leave empty)
ID Range From: 50100..50199  ◄─── BC range syntax!
ID Range To: (leave empty)   ◄─── Not needed!
App Version: 1.0.0.0
Target: Cloud
Folder Structure: By Module (custom folders)
```

**What happens:**

```
✨ BC Range Syntax Detected!
   Parsed as: From=50100, To=50199
   
✅ Valid range: 100 IDs allocated
```

**What you'll get:**

```
WarehouseExtension/
├── .vscode/
│   └── launch.json
├── src/
│   └── .examples/
│       └── README.md
├── app.json
└── README.md
```

______________________________________________________________________

### Example 2: Adding a Second App (Using Separate Numbers)

**Scenario:** You already have a warehouse app, now adding reports

**Form values:**

```
App Name: CustomReports
App Description: Custom financial and inventory reports
Publisher: (leave empty - will copy from first app)
ID Range From: 50200  ◄─── Just the start number
ID Range To: 50299    ◄─── The end number
App Version: 1.0.0.0
Target: Cloud
Folder Structure: By Object Type (Tables, Pages, Codeunits)
```

**Both methods work:**

- Method 1 (BC syntax): `ID Range From: 50200..50299`, `ID Range To: (empty)`
- Method 2 (Separate): `ID Range From: 50200`, `ID Range To: 50299`

**What you'll get:**

```
CustomReports/
├── .vscode/
├── src/
│   ├── Tables/
│   ├── Pages/
│   ├── Codeunits/
│   └── Reports/
├── app.json
└── README.md
```

______________________________________________________________________

### Example 3: Small Helper App

**Scenario:** Creating a small app with just a few utilities

**Form values:**

```
App Name: UtilityHelpers
App Description: Common utility functions
Publisher: (leave empty)
ID Range From: 50300
ID Range To: 50349  ◄─── Note: only 50 IDs (smaller app)
App Version: 1.0.0.0
Target: Cloud
Folder Structure: Flat (all in src/)  ◄─── Simpler structure
```

**What you'll get:**

```
UtilityHelpers/
├── .vscode/
├── src/
│   └── README.md  (all your .al files go here)
├── app.json
└── README.md
```

______________________________________________________________________

### Problem 1: "I See {{PROJECT_NAME}} Placeholders Everywhere!"

**What you see:**

```
{{PROJECT_NAME}} Copilot Agents
This folder contains specialized GitHub Copilot agent definitions for the {{PROJECT_NAME}} project.
```

**What it means:**
Your repository was never initialized! The placeholders are still there because you skipped the "Initialize Repository" workflow.

**How to fix it:**

1. **Go to Actions tab** in your repository
1. **Click "🚀 Initialize Repository"** workflow
1. **Click "Run workflow"** button (top right, blue/green)
1. **Fill in the form** with your project details:
   - Project Name: YourProjectName (e.g., "BC Extensions")
   - Author: Your name
   - Primary Language: BC AL
   - And other fields
1. **Click "Run workflow"** (green button at bottom)
1. **Wait** for the workflow to complete (about 30 seconds)
1. **Review the Pull Request** it creates
1. **Merge the PR** if everything looks good
1. **NOW** you can run "Add AL App" workflow!

**Why this happens:**

- The template contains placeholders that get replaced during initialization
- If you skip initialization and go straight to "Add AL App", the placeholders remain
- This is by design - you MUST initialize first

**Prevention:**

- Always run "Initialize Repository" immediately after creating a repo from this template
- See the "CRITICAL: Initialize Your Repository FIRST!" section at the top of this guide

______________________________________________________________________

### Problem 2: "ID Range Conflict" Error

**What you see:**

```
❌ Error: ID range conflicts with existing app
   Existing range: 50100 - 50199
   Requested range: 50150 - 50250
```

**What it means:**
You're trying to use numbers that another app is already using.

**How to fix it:**

1. Look at the error message - it tells you which numbers are taken
1. Choose different numbers that don't overlap
1. Run the workflow again with the new numbers

**Example:**

```
❌ Bad: From=50150, To=50250 (overlaps with 50100-50199)
✅ Good: From=50200, To=50299 (no overlap)
```

______________________________________________________________________

### Problem 3: Invalid JSON - Decimal Point in ID Range

**What you see:**

```
❌ ERROR: app.json is NOT valid JSON!
   "from": 90000.90999,
   "to": 90000..90999
```

**What it means:**
You entered a range like "90000.90999" in ONE field instead of entering TWO separate numbers.

**What happened:**
GitHub Actions has TWO separate fields:

- "ID Range From" = enter ONLY the start number (e.g., 90000)
- "ID Range To" = enter ONLY the end number (e.g., 90999)

You might have typed "90000.90999" in the "From" field thinking it was the full range.

**How to fix it:**

1. **DON'T merge the PR** (it's broken)
1. Close the Pull Request without merging
1. Run the workflow again with TWO separate numbers:
   - **ID Range From**: `90000` (just the start)
   - **ID Range To**: `90999` (just the end)

**Example:**

```
❌ WRONG:
  Field "ID Range From": 90000.90999   (contains both numbers!)
  
✅ CORRECT:
  Field "ID Range From": 90000          (start only)
  Field "ID Range To":   90999          (end only)
```

**Remember:** Each field gets ONE number, not a range!

______________________________________________________________________

### Problem 4: Workflow Failed with "jq parse error"

**What you see:**

```
❌ jq: parse error: Invalid numeric literal at line 34
```

**What it means:**
There's a broken JSON file in your repository.

**How to fix it:**

1. Look at the workflow logs (click on the failed run)
1. Find which file has the error (it will say the filename)
1. Ask your team lead to fix that file
1. Try running the workflow again

**Note:** This usually means there's a pre-existing problem, not something you did wrong.

______________________________________________________________________

### Problem 5: "App Directory Already Exists"

**What you see:**

```
❌ Error: App directory already exists: MyApp
```

**What it means:**
There's already a folder with that name.

**How to fix it:**

1. Choose a different app name, OR
1. Delete the old folder if it was a mistake
1. Run the workflow again

**Example:**

```
❌ Bad: App name "WarehouseExtension" (folder exists)
✅ Good: App name "WarehouseExtensionV2" (new name)
```

______________________________________________________________________

### Problem 6: "Permission Denied" or "Create Pull Request Failed"

**What you see:**

```
❌ Error: Resource not accessible by integration
   or
❌ Create pull request step failed
   or  
❌ Permission denied when creating pull request
```

**What it means:**
Your repository's GitHub Actions don't have permission to create pull requests. This is a **repository setting** that needs to be configured by a repository administrator.

**How to fix it (Repository Admin Required):**

1. **Go to your repository on GitHub**
1. **Click "Settings"** (top right, requires admin access)
1. **Scroll down to "Actions"** section in left sidebar
1. **Click "General"** under Actions
1. **Scroll to "Workflow permissions"** section
1. **Select "Read and write permissions"** (instead of "Read repository contents and packages permissions")
1. **Check ✅ "Allow GitHub Actions to create and approve pull requests"**
1. **Click "Save"** button

**Visual guide:**

```
Repository Settings → Actions → General → Workflow permissions
┌─────────────────────────────────────────────────────┐
│ Workflow permissions                                 │
│                                                      │
│ ◉ Read and write permissions      ◄──── Select this │
│   Allow GitHub Actions to create and modify content │
│                                                      │
│ ○ Read repository contents and packages permissions │
│   Default GitHub token permissions                   │
│                                                      │
│ ☑ Allow GitHub Actions to create and approve        │
│   pull requests                    ◄──── Check this │
│                                                      │
│ [Save]  ◄──────────────────────────────── Click Save│
└─────────────────────────────────────────────────────┘
```

**⚠️ Important Notes:**

- ⚠️ **You need repository admin access** to change these settings
- ⚠️ **These settings cannot be automatically configured** by workflows
- ⚠️ **This is a one-time setup** per repository
- ⚠️ **All workflows in the repository** will be affected

**📖 For complete details and troubleshooting**: See **[REPOSITORY_SETUP.md](REPOSITORY_SETUP.md)** - Comprehensive administrator guide with:

- Security considerations
- Branch protection setup
- Organization-level restrictions
- Additional optional configurations

**If you DON'T have admin access:**

1. Ask your repository administrator to make these changes
1. Share this guide with them
1. Wait for them to update the settings
1. Run the workflow again after settings are updated

**After fixing:**

1. Go back to the Actions tab
1. Re-run the failed workflow
1. It should now successfully create the pull request

**Security Note:**
These permissions are safe for development repositories. The workflow can only:

- Create branches
- Commit files
- Create pull requests
- Add labels and assignees

It **CANNOT** directly merge code or modify the main branch without PR approval.

______________________________________________________________________

### Problem 7: "Actions Not Allowed" or "Action Not Permitted by Organization"

**What you see:**

```
❌ The action 'actions/checkout@v4' is not allowed
❌ The action 'peter-evans/create-pull-request@v5' is not allowed
❌ All actions must be from a repository owned by [your-organization]
```

**What it means:**
Your organization has security policies that restrict which GitHub Actions can be used. This is **different from repository permissions** - it's an organization-level security setting.

**How to fix it (Organization Admin Required):**

This requires your **organization administrator** to allow the required actions.

**Quick steps for org admin:**

1. Go to **Organization Settings** → **Actions** → **General** → **Policies**
1. Under "Allowed actions", select **"Allow select actions and reusable workflows"**
1. Add these required actions:
   - `actions/checkout@*`
   - `peter-evans/create-pull-request@*`
1. Click **Save**

**Required actions for this workflow:**

- `actions/checkout@v4` - Checks out repository code
- `peter-evans/create-pull-request@v5` - Creates pull requests

**If you DON'T have organization admin access:**

1. Contact your organization administrator
1. Share this guide section with them
1. Request they allow the actions listed above
1. Wait for them to update organization settings
1. Re-run the workflow after settings are updated

**Alternative (if org policy cannot change):**
Your organization can fork the required actions to repositories they own, then update workflow files to use the forked versions. This requires ongoing maintenance.

**📖 For complete details**: See **[REPOSITORY_SETUP.md](REPOSITORY_SETUP.md)** - Section: "Problem: Actions are not allowed"

______________________________________________________________________

### Problem 8: Made a Mistake in the Form

**What you see:**
The Pull Request shows wrong information.

**How to fix it:**

1. **DON'T click "Merge pull request"**
1. Close the Pull Request (button at bottom)
1. Delete the branch (optional)
1. Run the workflow again with correct information

**Steps to close PR:**

```
1. Scroll to bottom of PR page
2. Click "Close pull request" (gray button)
3. Go back to Actions tab
4. Run workflow again with correct values
```

______________________________________________________________________

## 💡 Helpful Tips for Beginners

### Tip 1: Choosing ID Ranges

**Easy method:**

- First app: 50100-50199
- Second app: 50200-50299
- Third app: 50300-50399
- Keep going: 50400-50499, 50500-50599, etc.

**Each app gets 100 numbers. That's plenty for most extensions!**

______________________________________________________________________

### Tip 2: App Naming

**Good names are:**

- ✅ ClearAndDescriptive
- ✅ StartWithCapitalLetter
- ✅ NoSpacesOrDashes

**Examples:**

- ✅ CustomerManagement
- ✅ InventoryTracking
- ✅ SalesReporting
- ❌ customer-management (use capitals)
- ❌ Inventory Tracking (no spaces)

______________________________________________________________________

### Tip 3: Which Folder Structure?

**Not sure? Use this guide:**

**Small app (1-20 objects):**
→ Choose "Flat"

**Medium app (20-100 objects):**
→ Choose "By Object Type" or "By Module"

**Large app (100+ objects):**
→ Choose "By Module"

**Your first app ever?**
→ Choose "By Module" (most flexible)

______________________________________________________________________

### Tip 4: Testing Your Setup

**After merging the PR:**

1. Open VS Code
1. Type in terminal: `git pull origin main`
1. Open the new app folder
1. Create a test file: `Test.Codeunit.al`
1. Press F5 to see if it publishes to BC

**If F5 works, you're all set! 🎉**

______________________________________________________________________

## 🔧 For Template Repository Developers Only

**⚠️ This section is ONLY for developers maintaining the template repository itself.**

If you're working on the template repository (not a project created from it) and need to test the "Add AL App" workflow, the template intentionally contains `{{PROJECT_NAME}}` placeholders.

### Automatic Template Repository Detection

**✨ Enhanced in January 2026: Now uses GitHub API + improved pattern matching!**

When you run the "Add AL App" workflow on the template repository for testing purposes:

1. **Just fill in the workflow inputs as normal**
1. **Run the workflow** - no special checkbox needed!
1. The workflow will automatically detect it's running in the template repository
1. It will skip the initialization check and continue normally

**How it works (2-tier detection):**

**Method 1: GitHub API (Most Reliable)**

- Checks the `is_template` flag directly from GitHub API
- 100% accurate - uses GitHub's own repository metadata
- Works regardless of repository name

**Method 2: Pattern Matching (Fallback)**
If API check fails or is inconclusive, checks repository name patterns:

- Pattern 1: Contains `new-project-template`
- Pattern 2: Ends with `-template`
- Pattern 3: Contains `-template-` (with hyphens)
- Pattern 4: Named exactly `template`

**⚠️ IMPORTANT - Security Improvement:**
The old pattern (`*template*`) was too broad and would incorrectly match production repositories like:

- ❌ `EmailTemplateService` (would incorrectly skip init check)
- ❌ `InvoiceTemplateProcessor` (would incorrectly skip init check)
- ✅ `MyCompany-template` (correctly detected as template)
- ✅ `project-template-v2` (correctly detected as template)

**Manual skip option:**
The `⚠️ Skip initialization check` checkbox still exists for edge cases, but you typically don't need it anymore.

**Why this exists:**

- Allows template maintainers to test workflow changes easily
- Enables verification of app creation logic
- Permits testing without initializing the template
- No need to remember special checkboxes
- More secure with specific pattern matching

**End users in production projects will never see this behavior** - their repositories won't match the template detection patterns and won't have the `is_template` flag set.

______________________________________________________________________

## 🆘 Need More Help?

### Quick Questions

**Q: Can I create multiple apps at once?**
A: No, run the workflow once for each app. Takes 5 minutes per app.

**Q: What if I spelled the app name wrong?**
A: Close the PR without merging, then run the workflow again with the correct name.

**Q: Do I need to fill in all fields?**
A: No! Only these are required: App Name, ID Range From, ID Range To, Target, Folder Structure.

**Q: How many objects can I create in one app?**
A: It depends on your ID range. If you use 50100-50199, you can create 100 objects.

**Q: Can I change the folder structure later?**
A: Yes! You can move files between folders. Business Central only cares about the object IDs, not the folder structure.

______________________________________________________________________

## ✅ Success Checklist

After completing all steps, you should have:

- ✅ A new folder with your app name
- ✅ An `app.json` file with correct ID range
- ✅ A proper folder structure (Tables, Pages, etc. OR module folders)
- ✅ A README.md with documentation
- ✅ Ability to press F5 and publish to Business Central

**If you have all of these, you're ready to start developing! 🎉**

______________________________________________________________________

## 📖 What to Do Next

1. **Open VS Code** and navigate to your app folder
1. **Create your first table** in the appropriate folder
1. **Create a page** to display the table
1. **Press F5** to publish to Business Central
1. **Test in BC** to see your extension working

**Example first table:**

```al
table 50200 "My Customer"
{
    DataClassification = CustomerContent;
    
    fields
    {
        field(1; "No."; Code[20])
        {
            DataClassification = CustomerContent;
        }
        field(2; Name; Text[100])
        {
            DataClassification = CustomerContent;
        }
    }
    
    keys
    {
        key(PK; "No.")
        {
            Clustered = true;
        }
    }
}
```

______________________________________________________________________

**Last Updated**: January 23, 2026\
**Difficulty Level**: ⭐ Beginner Friendly\
**Estimated Time**: 5-10 minutes

**You've got this! Follow the steps and you'll have a new app in no time. ��**
