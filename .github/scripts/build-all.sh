#!/bin/bash
# {{PROJECT_NAME}} - Master Build Script (Linux/Mac)
# Builds all deployment packages in one command
# Usage: ./build-all.sh [options]

set -e  # Exit on error

# Script configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$PROJECT_ROOT/logs"
LOG_FILE="$LOG_DIR/build-all-$(date +%Y%m%d-%H%M%S).log"

# Ensure logs directory exists
mkdir -p "$LOG_DIR"

# ANSI color codes
COLOR_RESET="\033[0m"
COLOR_GREEN="\033[32m"
COLOR_YELLOW="\033[33m"
COLOR_RED="\033[31m"
COLOR_BLUE="\033[34m"
COLOR_CYAN="\033[36m"

# Default parameters
TARGET="All"
SKIP_TRANSLATIONS=false
SKIP_ZIP=false
FORCE=false
PARALLEL=false

# Build statistics
TOTAL_TASKS=0
SUCCESS_COUNT=0
FAILED_COUNT=0
START_TIME=$(date +%s)

# Function to print usage
print_usage() {
    echo "Usage: $0 [options]"
    echo ""
    echo "Options:"
    echo "  -t, --target <target>       Build target (All, App, Translations, AppDemo, AppProd)"
    echo "  -s, --skip-translations     Skip building translations"
    echo "  -z, --skip-zip              Skip creating zip archives"
    echo "  -f, --force                 Force rebuild"
    echo "  -p, --parallel              Run builds in parallel"
    echo "  -h, --help                  Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                          # Build all targets"
    echo "  $0 -t App                   # Build only App targets"
    echo "  $0 -t AppProd -f            # Force rebuild production"
    echo "  $0 -p                       # Build all in parallel"
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -t|--target)
            TARGET="$2"
            shift 2
            ;;
        -s|--skip-translations)
            SKIP_TRANSLATIONS=true
            shift
            ;;
        -z|--skip-zip)
            SKIP_ZIP=true
            shift
            ;;
        -f|--force)
            FORCE=true
            shift
            ;;
        -p|--parallel)
            PARALLEL=true
            shift
            ;;
        -h|--help)
            print_usage
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            print_usage
            exit 1
            ;;
    esac
done

# Logging function
log_message() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    # Write to log file
    echo "[$timestamp] [$level] $message" >> "$LOG_FILE"
    
    # Write to console with colors
    case $level in
        HEADER)
            echo -e "${COLOR_CYAN}$message${COLOR_RESET}"
            ;;
        SUCCESS)
            echo -e "${COLOR_GREEN}✓ $message${COLOR_RESET}"
            ;;
        WARNING)
            echo -e "${COLOR_YELLOW}⚠ $message${COLOR_RESET}"
            ;;
        ERROR)
            echo -e "${COLOR_RED}✗ $message${COLOR_RESET}"
            ;;
        *)
            echo -e "${COLOR_BLUE}→ $message${COLOR_RESET}"
            ;;
    esac
}

# Function to check if PowerShell is available
check_powershell() {
    if ! command -v pwsh &> /dev/null && ! command -v powershell &> /dev/null; then
        log_message ERROR "PowerShell not found. Please install PowerShell Core (pwsh) or PowerShell."
        log_message INFO "Visit: https://docs.microsoft.com/en-us/powershell/scripting/install/installing-powershell"
        exit 1
    fi
    
    # Prefer pwsh (PowerShell Core) over powershell (Windows PowerShell)
    if command -v pwsh &> /dev/null; then
        echo "pwsh"
    else
        echo "powershell"
    fi
}

# Function to execute a build task
execute_build_task() {
    local name=$1
    local script=$2
    shift 2
    local params=("$@")
    
    ((TOTAL_TASKS++))
    
    log_message INFO "Building $name..."
    local task_start=$(date +%s)
    
    local script_path="$PROJECT_ROOT/$script"
    
    if [[ ! -f "$script_path" ]]; then
        log_message ERROR "Build script not found: $script_path"
        ((FAILED_COUNT++))
        return 1
    fi
    
    # Get PowerShell command
    local ps_cmd=$(check_powershell)
    
    # Execute the build script
    log_message INFO "Executing: $ps_cmd $script_path ${params[*]}"
    
    if $ps_cmd "$script_path" "${params[@]}" >> "$LOG_FILE" 2>&1; then
        ((SUCCESS_COUNT++))
        local task_end=$(date +%s)
        local duration=$((task_end - task_start))
        log_message SUCCESS "$name completed successfully in ${duration}s"
        return 0
    else
        ((FAILED_COUNT++))
        local task_end=$(date +%s)
        local duration=$((task_end - task_start))
        log_message ERROR "$name failed (Duration: ${duration}s)"
        return 1
    fi
}

# Function to get build parameters
get_build_params() {
    local params=()
    
    if [[ "$SKIP_ZIP" == true ]]; then
        params+=("-SkipZip")
    fi
    
    if [[ "$FORCE" == true ]]; then
        params+=("-Force")
    fi
    
    echo "${params[@]}"
}

# Main execution
log_message HEADER "═══════════════════════════════════════════════════════"
log_message HEADER "     {{PROJECT_NAME}} - Master Build Script"
log_message HEADER "═══════════════════════════════════════════════════════"
echo ""
log_message INFO "Target: $TARGET"
log_message INFO "Skip Translations: $SKIP_TRANSLATIONS"
log_message INFO "Skip Zip: $SKIP_ZIP"
log_message INFO "Force: $FORCE"
log_message INFO "Parallel: $PARALLEL"
log_message INFO "Log File: $LOG_FILE"
echo ""

# Check for PowerShell
PS_CMD=$(check_powershell)
log_message INFO "Using PowerShell: $PS_CMD"
echo ""

# Build tasks array
declare -a tasks=()
declare -a task_names=()
declare -a task_scripts=()
declare -a task_params=()

# Add tasks based on target
if [[ "$SKIP_TRANSLATIONS" == false ]] && [[ "$TARGET" == "All" || "$TARGET" == "Translations" ]]; then
    task_names+=("Translations")
    task_scripts+=("build-translations.ps1")
    task_params+=("")
fi

if [[ "$TARGET" == "All" || "$TARGET" == "App" || "$TARGET" == "AppDemo" ]]; then
    task_names+=("App Demo")
    task_scripts+=("build-demo.ps1")
    task_params+=("$(get_build_params)")
fi

if [[ "$TARGET" == "All" || "$TARGET" == "App" || "$TARGET" == "AppProd" ]]; then
    task_names+=("App Production")
    task_scripts+=("build-prod.ps1")
    task_params+=("")
fi
fi

# Check if we have tasks
if [[ ${#task_names[@]} -eq 0 ]]; then
    log_message WARNING "No build tasks to execute for target: $TARGET"
    exit 0
fi

log_message INFO "Found ${#task_names[@]} build task(s) to execute"
echo ""

# Execute builds
declare -a results=()
declare -a failed_tasks=()

if [[ "$PARALLEL" == true ]] && [[ ${#task_names[@]} -gt 1 ]]; then
    log_message INFO "Running builds in parallel..."
    echo ""
    
    # Run builds in parallel using background jobs
    declare -a pids=()
    
    for i in "${!task_names[@]}"; do
        (
            execute_build_task "${task_names[$i]}" "${task_scripts[$i]}" ${task_params[$i]}
        ) &
        pids+=($!)
        log_message INFO "Started job for ${task_names[$i]} (PID: ${pids[$i]})"
    done
    
    echo ""
    log_message INFO "Waiting for all builds to complete..."
    
    # Wait for all jobs and collect results
    for i in "${!pids[@]}"; do
        if wait ${pids[$i]}; then
            results+=("${task_names[$i]}:SUCCESS")
        else
            results+=("${task_names[$i]}:FAILED")
            failed_tasks+=("${task_names[$i]}")
        fi
    done
else
    # Sequential execution
    log_message INFO "Running builds sequentially..."
    echo ""
    
    for i in "${!task_names[@]}"; do
        if execute_build_task "${task_names[$i]}" "${task_scripts[$i]}" ${task_params[$i]}; then
            results+=("${task_names[$i]}:SUCCESS")
        else
            results+=("${task_names[$i]}:FAILED")
            failed_tasks+=("${task_names[$i]}")
        fi
        echo ""
    done
fi

# Calculate total duration
END_TIME=$(date +%s)
TOTAL_DURATION=$((END_TIME - START_TIME))
DURATION_MINUTES=$(echo "scale=2; $TOTAL_DURATION / 60" | bc)

# Print summary
echo ""
log_message HEADER "═══════════════════════════════════════════════════════"
log_message HEADER "     Build Summary"
log_message HEADER "═══════════════════════════════════════════════════════"
echo ""
log_message INFO "Total Tasks: $TOTAL_TASKS"
log_message SUCCESS "Successful: $SUCCESS_COUNT"
if [[ $FAILED_COUNT -gt 0 ]]; then
    log_message ERROR "Failed: $FAILED_COUNT"
else
    log_message INFO "Failed: $FAILED_COUNT"
fi
log_message INFO "Total Duration: ${DURATION_MINUTES} minutes"
echo ""

# Print individual task results
log_message INFO "Task Details:"
for result in "${results[@]}"; do
    IFS=':' read -r name status <<< "$result"
    if [[ "$status" == "SUCCESS" ]]; then
        log_message SUCCESS "  $name: ✓ SUCCESS"
    else
        log_message ERROR "  $name: ✗ FAILED"
    fi
done

echo ""
log_message INFO "Log file saved to: $LOG_FILE"
echo ""

# Exit with appropriate code
if [[ $FAILED_COUNT -gt 0 ]]; then
    log_message ERROR "Build completed with errors"
    exit 1
else
    log_message SUCCESS "All builds completed successfully!"
    exit 0
fi
