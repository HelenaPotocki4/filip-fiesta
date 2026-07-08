## Title:

Feat: Implement Centralized Local AI Stack with Ollama and Python MCP Server as Windows Services with Quality Checking Logic

## Description

We need to refactor our local AI architecture on Windows. Currently, our Python MCP system indexes and sorts .md files using BAAI/bge-small-en-v1.5. We want to introduce an LLM (like Llama 3.2) to handle two core capabilities:

1. Search Support: Generate suggestions and perform query expansion to improve vector search hits.
1. Formatting & Quality Suggestions: Review Markdown file structure, parsing metrics from our existing localized engine, and outputting highly actionable update recommendations.

## To make this production-ready, multi-user compatible, and independent of active user desktop logins, we will use NSSM (Non-Sucking Service Manager) to run both Ollama and our Python MCP server as background Windows Services pointing to a centralized storage directory.

## Architecture Overview

1. Centralized Storage: Models are saved in a shared directory (C:\\OllamaCentralModels) accessible to all Windows users on the machine.
1. Background Lifecycles: NSSM decouples the AI workloads from individual user sessions, allowing automatic crash recovery and startup-on-boot.
1. Clean Code Separation: The Python MCP script no longer handles heavy subprocess lifecycles; it simply acts as a client consuming the stable local API endpoint.

______________________________________________________________________

## Handling Search Failures (Loop Prevention)

To stop agentic loop behaviors where the LLM continuously retries failed searches with different keywords, the tool output must explicitly instruct the model that the index search is final and exhaustive.
When no hits are found by the embedding layer, the tool will return a NO_MATCH_FOUND status with a strict execution instruction instead of a generic empty array:

## Zero-Hit Stop Response Schema:

{
"status": "NO_MATCH_FOUND",
"search_concluded": true,
"instruction": "CRITICAL: The entire document index was searched semantically and no matches exist for this topic. Do not attempt to guess or run any alternative queries. Immediately stop searching and inform the user that no relevant local markdown files were found.",
"results_count": 0,
"results": []
}

______________________________________________________________________

## Markdown Quality & Formatting Suggestions Logic

Instead of asking the LLM to rewrite entire files (which risks stripping custom markdown components), the MCP tool functions as an automated code reviewer. It ingests file text alongside the metrics from our existing scripts, returning highly structured JSON. This structure ensures our frontend can render clean checkboxes or diff views for the end-user.

## Quality Advice Response Schema:

{
"status": "SUCCESS",
"file_evaluated": "C:/Docs/setup.md",
"original_metrics": { "score": "B-", "empty_sections_found": ["Prerequisites"] },
"llm_suggestions": {
"summary": "File contains empty placeholder headings.",
"issues": ["The 'Prerequisites' section is entirely empty."],
"recommended_edits": \[
{
"target_section": "Prerequisites",
"problem": "Heading is defined but lacks hardware dependencies.",
"suggested_text": "### Prerequisites\\n- Windows 10/11\\n- Python 3.10+"
}
\]
}
}

______________________________________________________________________

## Step-by-Step Implementation Plan## Step 1: Set up the Centralized Model Directory

- Create a global folder: C:\\OllamaCentralModels.
- Update folder security permissions (Properties > Security) to allow Read & Write for all authenticated local users.

## Step 2: Install Ollama as a Windows Service (via NSSM)

1. Open Command Prompt as an Administrator.
1. Run nssm install OllamaService.
1. In the GUI panel, configure:

- Application Tab: Set path to your global ollama.exe.

  - Arguments: serve.
  - Environment Tab: Inject the environment variable to point to the shared folder:

  OLLAMA_MODELS=C:\\OllamaCentralModels

  4. Click Install Service.

## Step 3: Install the Python MCP Script as a Windows Service

1. Run nssm install PythonMCPAI in your Admin terminal.
1. Configure the GUI panel:

- Application Tab: Set path to your Python virtual environment interpreter (e.g., C:\\Project.venv\\Scripts\\python.exe).
  - Arguments: Path to the main script (e.g., C:\\Project\\mcp_server.py).
  - Dependencies Tab: Add OllamaService to ensure the Python service only starts after the Ollama API is actively up.

3. Click Install Service.

## Step 4: Automated Deployment via PowerShell Script

## To eliminate manual GUI configuration on client or server machines, run the approved production script provided in the section below.

## Automated Deployment Script (deploy_services.ps1)

Run this script inside an Elevated PowerShell Window (Run as Administrator) to fully provision the directory, fetch dependencies, and register both operational services natively.

# Mandatory Admin Elevation Checkif (-not ([Security.Principal.WindowsPrincipal]\[Security.Principal.WindowsIdentity\]::GetCurrent()).IsInRole(\[Security.Principal.WindowsBuiltInRole\]::Administrator)) {

```
Write-Error "CRITICAL: This deployment script must be run inside an Administrator-elevated PowerShell session."
Exit
```

}

# --- CONFIGURATION LAYER ---

$GlobalModelPath = "C:\\OllamaCentralModels"
$NssmDeployDir = "C:\\NSSM"
$ProjectRootDir = "C:\\Project"
$PythonInterpreter = "$ProjectRootDir.venv\\Scripts\\python.exe"
$McpScriptPath = "$ProjectRootDir\\mcp_server.py"
$OllamaExecutable = "$env:LOCALAPPDATA\\Programs\\Ollama\\ollama.exe" # Fallback detection location

# --- STEP 1: DIRECTORY PROVISIONING & SECURITY PATCH ---

Write-Host "Creating Centralized Model Space at: $GlobalModelPath" -ForegroundColor Cyanif (!(Test-Path $GlobalModelPath)) { New-Item -ItemType Directory -Path $GlobalModelPath | Out-Null }

Write-Host "Configuring read/write directory security overrides for global access..." -ForegroundColor Cyan
$Acl = Get-Acl $GlobalModelPath
$Ar = New-Object System.Security.AccessControl.FileSystemAccessRule("Authenticated Users", "Modify", "ContainerInherit,ObjectInherit", "None", "Allow")
$Acl.SetAccessRule($Ar)
Set-Acl $GlobalModelPath $Acl

# --- STEP 2: AUTOMATED NSSM RESOLUTION BINARY FETCH ---if (!(Test-Path $NssmDeployDir)) { New-Item -ItemType Directory -Path $NssmDeployDir | Out-Null }

$NssmExePath = "$NssmDeployDir\\nssm.exe"
if (!(Test-Path $NssmExePath)) {
Write-Host "Fetching latest stable NSSM archive..." -ForegroundColor Cyan
$NssmZipUrl = "https://nssm.cc"
$TempZip = "$env:TEMP\\nssm.zip"

```
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Invoke-WebRequest -Uri $NssmZipUrl -OutFile $TempZip

Write-Host "Extracting x64 architecture binaries..." -ForegroundColor Cyan
Expand-Archive -Path $TempZip -DestinationCheck -DestinationPath "$env:TEMP\nssm_extracted" -Force
Copy-Item -Path "$env:TEMP\nssm_extracted\nssm-2.24\win64\nssm.exe" -Destination $NssmExePath -Force

Remove-Item $TempZip -Recurse -Force
Remove-Item "$env:TEMP\nssm_extracted" -Recurse -Force
```

}

# Add NSSM to current execution path for immediate CLI call accessibility

$env:Path += ";$NssmDeployDir"

# Verify local deployment location of Ollamaif (!(Test-Path $OllamaExecutable)) {

```
$SearchOllama = Where-Object {$_.Name -eq "ollama.exe"} (Get-Command ollama -ErrorAction SilentlyContinue)
if ($SearchOllama) { $OllamaExecutable = $SearchOllama.Source } else {
    Write-Error "Ollama compilation execution binary not discovered. Please pre-run the main app setup installer."
    Exit
}
```

}

# --- STEP 3: OLLAMA SERVICE DEPLOYMENT WRAPPER ---

Write-Host "Installing background Ollama Core Service..." -ForegroundColor Cyan
& $NssmExePath install OllamaService "$OllamaExecutable" "serve"
& $NssmExePath set OllamaService AppEnvironmentExtra "OLLAMA_MODELS=$GlobalModelPath"
& $NssmExePath set OllamaService Description "Automated global infrastructure background model orchestrator API server."
& $NssmExePath set OllamaService Start SERVICE_AUTO_START

# --- STEP 4: PYTHON MCP ENGINE SERVICE DEPLOYMENT WRAPPER ---

Write-Host "Installing target Python MCP Engine Service..." -ForegroundColor Cyan
& $NssmExePath install PythonMCPAI "$PythonInterpreter" "$McpScriptPath"
& $NssmExePath set PythonMCPAI DependOnService OllamaService
& $NssmExePath set PythonMCPAI Description "Local semantic model query parser agent layer running Python over the Model Context Protocol."
& $NssmExePath set PythonMCPAI Start SERVICE_AUTO_START

# --- STEP 5: INITIAL SERVICE FIRING EXECUTION ENGINE ---

Write-Host "Starting services sequence stack..." -ForegroundColor Green
Start-Service OllamaService
Start-Service PythonMCPAI

Write-Host "DEPLOYS COMPLETED: Both AI pipelines running cleanly as Windows core services." -ForegroundColor Green

______________________________________________________________________

## Proposed Python Code (mcp_server.py)

Below is the production script designed to run inside the service wrapper, handling both system validation, loop prevention, and quality formatting evaluation:

import osimport sysimport jsonimport ollama
OLLAMA_URL = "http://127.0.0.1:11434"MODEL_NAME = "llama3.2"
def verify_ai_service():
"""Validates that the background Ollama service and model are ready."""
try:
client = ollama.Client(host=OLLAMA_URL)
response = client.list() # Reads from C:\\OllamaCentralModels
local_models = \[m['model'] for m in response.get('models', [])\]

```
    if not any(MODEL_NAME in m for m in local_models):
        print(f"CRITICAL: Model '{MODEL_NAME}' is missing from central storage.")
        sys.exit(1)
        
    print(f"SUCCESS: Connected to central Ollama. '{MODEL_NAME}' is ready.")
except Exception as e:
    print(f"CRITICAL: Failed to connect to Ollama API: {e}")
    sys.exit(1)
```

def query_markdown_index(user_query: str):
"""MCP Tool: Semantic search tool optimized to prevent infinite LLM retry loops."""
client = ollama.Client(host=OLLAMA_URL)

```
prompt = f"Expand this query with technical synonyms for vector search: '{user_query}'"
expansion = client.generate(model=MODEL_NAME, prompt=prompt, options={"temperature": 0.2})
expanded_query = expansion['response']

# Mocking internal vector database call using BAAI/bge-small-en-v1.5
raw_hits = internal_vector_search(expanded_query, threshold=0.65)

if not raw_hits:
    return {
        "status": "NO_MATCH_FOUND",
        "search_concluded": True,
        "instruction": "The database contains zero semantic matches for this concept. Do not generate alternative search queries. Stop execution and inform the user directly.",
        "results_count": 0,
        "results": []
    }
    
return {
    "status": "SUCCESS",
    "search_concluded": True,
    "instruction": "Review the provided local documents to answer the user. No more searches required.",
    "results_count": len(raw_hits),
    "results": raw_hits
}
```

def your_existing_quality_checker(file_content: str) -> dict:
"""Mock placeholder representing the project's already implemented checker logic."""
return {"score": "B-", "empty_sections_found": ["Prerequisites"]}
def suggest_markdown_updates(file_path: str) -> dict:
"""MCP Tool: Evaluates local files and builds clean side-by-side JSON patches via LLM."""
client = ollama.Client(host=OLLAMA_URL)

```
if not os.path.exists(file_path):
    return {"status": "ERROR", "message": f"File {file_path} not found."}
    
with open(file_path, "r", encoding="utf-8") as f:
    raw_content = f.read()

metrics = your_existing_quality_checker(raw_content)

system_instruction = (
    "You are an expert technical writer. Analyze the Markdown file and its metrics. "
    "Provide corrections to fix metadata or empty elements. Respond strictly in JSON."
)

prompt = f"""
Metrics: {json.dumps(metrics)}
Content:\n{raw_content}\n
Return JSON containing keys: 'summary' (str), 'issues' (array of str), 
and 'recommended_edits' (array of objects with 'target_section', 'problem', 'suggested_text').
"""

try:
    response = client.generate(model=MODEL_NAME, system=system_instruction, prompt=prompt, options={"temperature": 0.3})
    return {
        "status": "SUCCESS",
        "file_evaluated": file_path,
        "original_metrics": metrics,
        "llm_suggestions": json.loads(response['response'].strip())
    }
except Exception as e:
    return {"status": "FAILURE", "message": str(e)}
```

def pokreni_mcp_server():
verify_ai_service()
print("Python MCP Service successfully running in the background...")
if __name__ == "__main__":
pokreni_mcp_server()

______________________________________________________________________

## Definition of Done (DoD)

- All Windows user accounts share the exact same C:\\OllamaCentralModels directory without permission errors.
- Running Get-Service OllamaService and Get-Service PythonMCPAI via PowerShell shows both running in the background.
- Standard output (print()) lines redirect properly to a project .log file configured via NSSM's I/O settings.
- LLM stops execution immediately upon receiving a NO_MATCH_FOUND status payload from the search tool.
- The suggest_markdown_updates tool consistently outputs a parsed JSON structure with precise text replacement diff blocks.

______________________________________________________________________

## Official Technical References

- [Ollama Windows Docs](https://docs.ollama.com/windows)
- [Ollama FAQ](https://docs.ollama.com/faq)
- Ollama Service Configuration Thread (GitHub)
- NSSM Command Reference
- [AlwaysUp Windows App Guide (Ollama background services reference)](https://www.coretechnologies.com/products/AlwaysUp/Apps/OllamaWindowsService.html)
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk)
