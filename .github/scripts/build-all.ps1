# {{PROJECT_NAME}} - Master Build Script
# Builds all deployment packages in one command
# Usage: .\build-all.ps1 [-Target <target>] [-SkipTranslations] [-SkipZip] [-Force]

param(
    [ValidateSet('All', 'App', 'AppDemo', 'AppProd', 'Translations')]
    [string]$Target = 'All',
    [switch]$SkipTranslations,
    [switch]$SkipZip,
    [switch]$Force,
    [switch]$Parallel
)

# Script configuration
$ErrorActionPreference = "Continue"
$projectRoot = $PSScriptRoot
$logFile = Join-Path $projectRoot "logs\build-all-$(Get-Date -Format 'yyyyMMdd-HHmmss').log"

# Ensure logs directory exists
$logsDir = Join-Path $projectRoot "logs"
if (!(Test-Path $logsDir)) {
    New-Item -ItemType Directory -Path $logsDir -Force | Out-Null
}

# ANSI color codes for better output
$ColorReset = "`e[0m"
$ColorGreen = "`e[32m"
$ColorYellow = "`e[33m"
$ColorRed = "`e[31m"
$ColorBlue = "`e[34m"
$ColorCyan = "`e[36m"

# Logging function
function Write-Log {
    param(
        [string]$Message,
        [ValidateSet('Info', 'Success', 'Warning', 'Error', 'Header')]
        [string]$Level = 'Info'
    )
    
    $timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    $logMessage = "[$timestamp] [$Level] $Message"
    
    # Write to log file
    Add-Content -Path $logFile -Value $logMessage
    
    # Write to console with colors
    switch ($Level) {
        'Header'  { Write-Host "${ColorCyan}$Message${ColorReset}" }
        'Success' { Write-Host "${ColorGreen}✓ $Message${ColorReset}" }
        'Warning' { Write-Host "${ColorYellow}⚠ $Message${ColorReset}" }
        'Error'   { Write-Host "${ColorRed}✗ $Message${ColorReset}" }
        default   { Write-Host "${ColorBlue}→ $Message${ColorReset}" }
    }
}

# Build statistics
$buildStats = @{
    Total = 0
    Success = 0
    Failed = 0
    Skipped = 0
    StartTime = Get-Date
}

# Build task definition
class BuildTask {
    [string]$Name
    [string]$Script
    [hashtable]$Parameters
    [bool]$Success = $false
    [string]$Error = ""
    [timespan]$Duration
}

# Function to execute a build task
function Invoke-BuildTask {
    param(
        [BuildTask]$Task
    )
    
    $buildStats.Total++
    
    Write-Log "Building $($Task.Name)..." -Level Info
    $taskStart = Get-Date
    
    try {
        # Build parameter string
        $paramString = ""
        foreach ($key in $Task.Parameters.Keys) {
            if ($Task.Parameters[$key] -is [switch] -or $Task.Parameters[$key] -eq $true) {
                $paramString += " -$key"
            } else {
                $paramString += " -$key $($Task.Parameters[$key])"
            }
        }
        
        # Execute the build script
        $scriptPath = Join-Path $projectRoot $Task.Script
        
        if (!(Test-Path $scriptPath)) {
            throw "Build script not found: $scriptPath"
        }
        
        Write-Log "Executing: $scriptPath $paramString" -Level Info
        
        # Run the script and capture output
        $taskParams = $Task.Parameters
        $output = & $scriptPath @taskParams 2>&1
        
        if ($LASTEXITCODE -eq 0 -or $LASTEXITCODE -eq $null) {
            $Task.Success = $true
            $buildStats.Success++
            $Task.Duration = (Get-Date) - $taskStart
            Write-Log "✓ $($Task.Name) completed successfully in $([math]::Round($Task.Duration.TotalSeconds, 2))s" -Level Success
        } else {
            throw "Build script exited with code $LASTEXITCODE"
        }
    }
    catch {
        $Task.Success = $false
        $Task.Error = $_.Exception.Message
        $buildStats.Failed++
        $Task.Duration = (Get-Date) - $taskStart
        Write-Log "✗ $($Task.Name) failed: $($Task.Error)" -Level Error
        Write-Log "Duration: $([math]::Round($Task.Duration.TotalSeconds, 2))s" -Level Info
    }
    
    return $Task
}

# Define build tasks based on target
function Get-BuildTasks {
    param([string]$Target)
    
    $tasks = @()
    
    # Translations (always first if not skipped)
    if (!$SkipTranslations -and ($Target -eq 'All' -or $Target -eq 'Translations')) {
        $tasks += [BuildTask]@{
            Name = "Translations"
            Script = "build-translations.ps1"
            Parameters = @{}
        }
    }
    
    # Application builds
    if ($Target -eq 'All' -or $Target -eq 'App' -or $Target -eq 'AppDemo') {
        $params = @{}
        if ($SkipZip) { $params['SkipZip'] = $true }
        if ($Force) { $params['Force'] = $true }
        
        $tasks += [BuildTask]@{
            Name = "App Demo"
            Script = "build-demo.ps1"
            Parameters = $params
        }
    }
    
    if ($Target -eq 'All' -or $Target -eq 'App' -or $Target -eq 'AppProd') {
        $tasks += [BuildTask]@{
            Name = "App Production"
            Script = "build-prod.ps1"
            Parameters = @{}
        }
    }
    
    return $tasks
}

# Main execution
Write-Log "═══════════════════════════════════════════════════════" -Level Header
Write-Log "     {{PROJECT_NAME}} - Master Build Script" -Level Header
Write-Log "═══════════════════════════════════════════════════════" -Level Header
Write-Log ""
Write-Log "Target: $Target" -Level Info
Write-Log "Skip Translations: $SkipTranslations" -Level Info
Write-Log "Skip Zip: $SkipZip" -Level Info
Write-Log "Force: $Force" -Level Info
Write-Log "Parallel: $Parallel" -Level Info
Write-Log "Log File: $logFile" -Level Info
Write-Log ""

# Get build tasks
$tasks = Get-BuildTasks -Target $Target

if ($tasks.Count -eq 0) {
    Write-Log "No build tasks to execute for target: $Target" -Level Warning
    exit 0
}

Write-Log "Found $($tasks.Count) build task(s) to execute" -Level Info
Write-Log ""

# Execute builds
$results = @()

if ($Parallel -and $tasks.Count -gt 1) {
    Write-Log "Running builds in parallel..." -Level Info
    
    # Run builds in parallel using PowerShell jobs
    $jobs = @()
    foreach ($task in $tasks) {
        $job = Start-Job -ScriptBlock {
            param($Task, $ProjectRoot)
            
            $scriptPath = Join-Path $ProjectRoot $Task.Script
            $taskParams = $Task.Parameters
            & $scriptPath @taskParams 2>&1
            
        } -ArgumentList $task, $projectRoot
        
        $jobs += @{
            Job = $job
            Task = $task
        }
        
        Write-Log "Started job for $($task.Name)" -Level Info
    }
    
    # Wait for all jobs and collect results
    Write-Log ""
    Write-Log "Waiting for all builds to complete..." -Level Info
    
    foreach ($jobInfo in $jobs) {
        $job = $jobInfo.Job
        $task = $jobInfo.Task
        
        Wait-Job $job | Out-Null
        $output = Receive-Job $job
        
        if ($job.State -eq 'Completed') {
            $task.Success = $true
            $buildStats.Success++
            Write-Log "✓ $($task.Name) completed" -Level Success
        } else {
            $task.Success = $false
            $task.Error = "Job failed with state: $($job.State)"
            $buildStats.Failed++
            Write-Log "✗ $($task.Name) failed" -Level Error
        }
        
        Remove-Job $job
        $results += $task
    }
} else {
    # Sequential execution
    Write-Log "Running builds sequentially..." -Level Info
    Write-Log ""
    
    foreach ($task in $tasks) {
        $result = Invoke-BuildTask -Task $task
        $results += $result
        Write-Log ""
    }
}

# Calculate total duration
$buildStats.Duration = (Get-Date) - $buildStats.StartTime

# Print summary
Write-Log "═══════════════════════════════════════════════════════" -Level Header
Write-Log "     Build Summary" -Level Header
Write-Log "═══════════════════════════════════════════════════════" -Level Header
Write-Log ""
Write-Log "Total Tasks: $($buildStats.Total)" -Level Info
Write-Log "Successful: $($buildStats.Success)" -Level Success
$failedLevel = if ($buildStats.Failed -gt 0) { 'Error' } else { 'Info' }
Write-Log "Failed: $($buildStats.Failed)" -Level $failedLevel
Write-Log "Total Duration: $([math]::Round($buildStats.Duration.TotalMinutes, 2)) minutes" -Level Info
Write-Log ""

# Print individual task results
Write-Log "Task Details:" -Level Info
foreach ($task in $results) {
    $status = if ($task.Success) { "✓ SUCCESS" } else { "✗ FAILED" }
    $level = if ($task.Success) { "Success" } else { "Error" }
    $duration = if ($task.Duration) { " ($([math]::Round($task.Duration.TotalSeconds, 2))s)" } else { "" }
    
    Write-Log "  $($task.Name): $status$duration" -Level $level
    
    if (!$task.Success -and $task.Error) {
        Write-Log "    Error: $($task.Error)" -Level Error
    }
}

Write-Log ""
Write-Log "Log file saved to: $logFile" -Level Info
Write-Log ""

# Exit with appropriate code
if ($buildStats.Failed -gt 0) {
    Write-Log "Build completed with errors" -Level Error
    exit 1
} else {
    Write-Log "All builds completed successfully!" -Level Success
    exit 0
}
