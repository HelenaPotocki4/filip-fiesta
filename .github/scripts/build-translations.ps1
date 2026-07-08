# {{PROJECT_NAME}} Build Translations Wrapper
# This script delegates to build-config/build_translations.ps1 with proper paths

# Get project root
$projectRoot = $PSScriptRoot
$scriptPath = Join-Path $projectRoot "build-config\build_translations.ps1"

# Call the actual script
& $scriptPath
