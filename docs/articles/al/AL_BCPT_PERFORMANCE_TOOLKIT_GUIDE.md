# AL Performance: BC Performance Toolkit (BCPT)

**Category**: Pattern
**Doc Type**: AL Language
**Date Added**: 2026-07-02
**Status**: Active
**Tags**: AL Language, Business Central, BCPT, BC Performance Toolkit, Performance Testing, Scenario Codeunit, Benchmark, Load Testing, Telemetry

______________________________________________________________________

## Overview

BC Performance Toolkit (BCPT) is a free extension built for ISVs and VARs who develop vertical solutions or customise Business Central. It lets developers simulate realistic concurrent user workloads and compare performance between builds, catching regressions before they reach customers.

It answers: "Does my solution support X users doing Y and Z simultaneously?"
It does NOT answer: "How many orders per hour can Business Central process?" (absolute throughput measurement is out of scope).

## Key Terms

| Term                    | Definition                                                                                                                                     |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| Test suite              | Configuration of which test codeunits to run, with what parameters, how many concurrent sessions, and for how long                             |
| Test suite tag          | Label applied before a run; used to find and compare results across configurations (e.g. before/after installing an extension)                 |
| Test codeunit           | AL codeunit containing one or more test scenarios                                                                                              |
| Test codeunit parameter | Optional parameters to modify codeunit behaviour (e.g. number of sales lines); no spaces allowed                                               |
| Test scenario           | A named block delimited by `StartScenario`/`EndScenario` on `BCPT Test Context`; logged to telemetry and the test log; scenarios can be nested |
| Test suite run          | One execution of a suite; versioned so runs can be compared                                                                                    |
| Baseline run            | A chosen run that subsequent runs are compared against for delta reporting                                                                     |

## Components

| Component                               | Description                                                                                                                                                                                                                         |
| --------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Performance Toolkit (VS Code extension) | Recommended starting point. Free from VS Code Extension Marketplace. Scaffolds a BCPT project targeting your BC environment; includes sample tests and PowerShell scripts. **Sandbox and Docker only — not production, not Linux.** |
| Performance Toolkit (BC extension)      | Free, install from AppSource.                                                                                                                                                                                                       |
| PowerShell scripts                      | Command-line tool for simulating multiple users signing in and running scenarios concurrently. Must be launched from outside BC.                                                                                                    |
| BCPT-SampleTests                        | Free, from ALAppExtensions GitHub. Inspiration only — not intended for real testing.                                                                                                                                                |

## Writing Scenario Codeunits

### Normal Subtype (code-only, no page interactions)

All test logic goes in the `OnRun` trigger. Use this when the scenario does not require UI page interactions.

```al
codeunit 50000 "Create Sales Order"
{
    var
        BCPTTestContext: Codeunit "BCPT Test Context";

    trigger OnRun()
    var
        Customer: Record Customer;
        SalesHeader: Record "Sales Header";
    begin
        Customer.FindFirst();
        SalesHeader.Init();
        SalesHeader."Document Type" := SalesHeader."Document Type"::Order;
        SalesHeader.Insert(true);
        BCPTTestContext.EndScenario('Add Order');
        BCPTTestContext.UserWait();
        BCPTTestContext.StartScenario('Enter Account No.');
        SalesHeader.Validate("Sell-to Customer No.", Customer."No.");
        SalesHeader.Modify(true);
        BCPTTestContext.EndScenario('Enter Account No.');
        BCPTTestContext.UserWait();
    end;
}
```

Key APIs on `BCPT Test Context`:

- `StartScenario('name')` / `EndScenario('name')` — marks a measured block; logged to telemetry; scenarios can be nested
- `UserWait()` — simulates a pause between user actions; calls `Commit()` implicitly — do not call `Commit()` separately

Note: the **first scenario implicitly starts at the beginning of `OnRun`** — use only `EndScenario` to mark its end (as shown above for `'Add Order'`). Use the full `StartScenario`/`EndScenario` pair for all subsequent named scenarios within the same `OnRun`.

### Test Subtype (UI interactions via Test Pages)

Set `Subtype = Test` to gain access to Test Page variables for realistic client simulation.

```al
codeunit 50000 "Create Sales Order"
{
    Subtype = Test;

    var
        BCPTTestContext: Codeunit "BCPT Test Context";

    trigger OnRun()
    var
        Customer: Record Customer;
        SalesOrder: TestPage "Sales Order";
    begin
        Customer.FindFirst();
        SalesOrder.OpenNew();
        SalesOrder."No.".SetValue('');
        BCPTTestContext.EndScenario('Add Order');
        BCPTTestContext.UserWait();
        BCPTTestContext.StartScenario('Enter Account No.');
        SalesOrder."Sell-to Customer No.".SetValue(Customer."No.");
        BCPTTestContext.EndScenario('Enter Account No.');
        BCPTTestContext.UserWait();
    end;
}
```

**Only use Test subtype when client behaviour is predictable.** Unexpected dialogs (confirmation, error) will cause the test to fail.

### Parameterizing Tests

Implement the `BCPT Test Param. Provider` interface to pass runtime parameters (e.g. number of lines) without creating separate codeunits.

```al
codeunit 50000 "Create PO with N Lines" implements "BCPT Test Param. Provider"
{
    var
        BCPTTestContext: Codeunit "BCPT Test Context";
        NoOfLinesParamLbl: Label 'Lines';
        ParamValidationErr: Label 'Parameter is not defined in the correct format. The expected format is "%1"', Comment = '%1 = Format';
        NoOfLinesToCreate: Integer;

    trigger OnRun()
    begin
        // test logic here
    end;

    procedure GetDefaultParameters(): Text[1000]
    begin
        exit(CopyStr(NoOfLinesParamLbl + '=' + Format(10), 1, 1000));
    end;

    procedure ValidateParameters(Parameters: Text[1000])
    begin
        if StrPos(Parameters, NoOfLinesParamLbl) > 0 then begin
            Parameters := DelStr(Parameters, 1, StrLen(NoOfLinesParamLbl + '='));
            if Evaluate(NoOfLinesToCreate, Parameters) then
                exit;
        end;
        Error(ParamValidationErr, GetDefaultParameters());
    end;
}
```

Register parameterized codeunits via an enum extension on `BCPT Test Param. Enum`:

```al
enumextension 50000 "Test Codeunits with Params" extends "BCPT Test Param. Enum"
{
    value(50000; "50000")
    {
        Implementation = "BCPT Test Param. Provider" = "Create PO with N Lines";
    }
}
```

## Suite Configuration

Configure a BCPT Suite (search **BCPT Suites** in BC) before running tests.

| Setting                        | Description                                                                     |
| ------------------------------ | ------------------------------------------------------------------------------- |
| Code / Description             | Suite identifier and label                                                      |
| Tag                            | Label used to find and compare results in Log Entries and telemetry             |
| Duration (minutes)             | How long the suite runs; max 240 minutes                                        |
| Default Min./Max. User Delay   | Simulated pause between actions (ms)                                            |
| Delay between iterations (sec) | Controls simulated throughput — 240 sec = 15 iterations/user/hour               |
| Delay Type                     | Fixed or Random                                                                 |
| No. of Sessions                | Concurrent users to simulate per codeunit                                       |
| Run in Foreground              | Runs test in foreground (required for UI tests); only one at a time from client |

**Session limits:**

- Maximum 500 sessions total in one suite
- Online: default background session limit is 10; exceeding it requires VS Code extension or PowerShell
- Foreground: only one at a time from the BC client; use VS Code/PowerShell to run multiple foreground tests concurrently

## Running Tests

### 1. From Business Central (UI)

- **Start** — full multi-session run; simulates concurrent users for the configured duration
- **Start in Single Run mode** — one pass per codeunit, no user delays, instant SQL count and timing feedback; ideal during active development for fast baseline and regression checking

Single Run mode is the recommended first step: set a baseline (`Base Version = 1`), make a change, run again — delta fields update immediately.

### 2. VS Code Extension

Run command **BCPT: Run BCPT (PowerShell)** in VS Code. Select environment and suite code. An internal PowerShell process starts and streams output to the VS Code output window. This is the only way to run multiple foreground tests in parallel from a single machine.

```powershell
# Online sandbox
RunBCPTTests.ps1 -Environment PROD -AuthorizationType AAD -Credential $Credential `
  -SandboxName <sandbox name> -ClientId <AAD app ID> `
  -TestRunnerPage 149002 -SuiteCode "TRADE-50U" `
  -BCPTTestRunnerInternalFolderPath <path to Internal folder>

# On-premises
RunBCPTTests.ps1 -Environment OnPrem -AuthorizationType Windows -Credential $Credential `
  -TestRunnerPage 149002 -SuiteCode "TRADE-50U" `
  -ServiceUrl <webclient address> `
  -BCPTTestRunnerInternalFolderPath <path to Internal folder>
```

Note: there is a **2-second delay between opening new sessions** to prevent locking during sign-in.

### 3. AL-Go for GitHub Pipeline

BCPT integrates with AL-Go for GitHub via the **Create new Performance Test App** workflow. This enables automated regression detection in CI/CD pipelines — run suites on every build and alert when delta thresholds are exceeded.

## Analyzing Results

### Suite Lines Fields

| Field                               | Description                                                                           |
| ----------------------------------- | ------------------------------------------------------------------------------------- |
| No. of Iterations                   | How many times the codeunit ran                                                       |
| Total Duration (ms)                 | Time for **one iteration** (per-pass time, not cumulative — despite the name "Total") |
| Average Duration (ms)               | Averaged across runs since the baseline; equals Total Duration on the first run       |
| No. of SQL Statements               | SQL statements generated for one run                                                  |
| Avg. No. of SQL Statements          | Averaged SQL statements                                                               |
| No. of Iterations Base              | Iterations in the baseline run                                                        |
| Total Duration Base (ms)            | Duration of the baseline run                                                          |
| Change in No. of SQL Statements (%) | Percent difference baseline vs latest                                                 |
| Changes in Duration (%)             | Time change baseline vs latest                                                        |

**Important**: the first iteration always shows a higher SQL statement count because nothing is cached yet. This is expected — use subsequent runs or averaged values for meaningful comparison.

### Log Entries

Choose **Log Entries** to investigate individual runs:

- **Show Errors** — filter to failed iterations
- **Show sessions running at the same time as this** — correlate errors with concurrent activity
- Filter on **Session No.** to drill into a single user's behaviour
- Use **Open in Excel** for pivot analysis across runs
- Remove the default Version No. filter to compare across runs

### Telemetry Analysis

If Application Insights is configured on the test environment, BCPT emits run-start, run-complete, and scenario-complete events. Analyse via:

- Power BI Performance report (install the BC telemetry Power BI app)
- KQL queries: `https://github.com/microsoft/BCTech/blob/master/samples/AppInsights/KQL/Queries/ExampleQueriesForEachArea/PerformanceToolkit.kql`

## Use Cases

Use BCPT for:

- **Regression detection between builds** — tag before/after, compare delta fields
- **Pre-go-live scale testing** — simulate expected concurrent user load against a prod copy
- **Pre-upgrade validation** — copy prod to sandbox, run baseline, upgrade, compare
- **CI/CD pipeline integration** — AL-Go workflow; fail the build on SQL count regressions
- **ISV/VAR presales** — demonstrate scalability to prospect customers
- **Building test databases** — run suites to populate companies at small/medium/large data sizes, then snapshot for repeatable future runs

Do not use BCPT for:

- **Production environments** — blocked by design
- **Absolute throughput measurement** — "how many orders per hour" is out of scope
- **BCPT-SampleTests as real tests** — they are inspiration only; write your own scenario codeunits

## Related Knowledge

- `BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md` — test isolation patterns for AL test codeunits
- `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` — telemetry setup required for BCPT Power BI / KQL analysis
- `AL_PERFORMANCE_READ_SCALEOUT.md` — complementary read-path performance optimization
- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — event subscriber row-by-row cost to quantify with BCPT
- `AL_PERFORMANCE_BULK_INSERT_OPTIMIZATION.md` — use BCPT Single Run mode to measure SQL counts before/after bulk insert fixes

## References

- Microsoft Learn: "Performance Toolkit Extension" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-performance-toolkit
- Microsoft Learn: "Analyzing Performance Toolkit Telemetry" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/telemetry-performance-toolkit-trace
- Microsoft Learn: "Testing the Application Overview" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-testing-application
- Microsoft Learn: "Operational Limits for Business Central Online" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/operational-limits-online
- GitHub: BCPT-SampleTests — github.com/microsoft/ALAppExtensions/tree/main/Other/Tests/BCPT-SampleTests
- GitHub: BCTech KQL sample queries — github.com/microsoft/BCTech/blob/master/samples/AppInsights/KQL/Queries/ExampleQueriesForEachArea/PerformanceToolkit.kql
- GitHub: AL-Go Performance Test workflow — github.com/microsoft/AL-Go/blob/main/RELEASENOTES.md#new-workflow-create-new-performance-test-app
- GitHub: BCPT presentations and videos — github.com/microsoft/BCTech/blob/master/samples/BCPT/presentations/README.md
