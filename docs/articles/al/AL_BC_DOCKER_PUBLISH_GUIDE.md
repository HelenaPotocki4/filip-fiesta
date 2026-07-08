# Publishing AL Apps to a BC Docker Container — Working Reference

**Doc Type**: AL Language
**Tags**: AL Language, Business Central, BC Docker, al publishapp, al publish, tenant, ForceSync, schemaupdatemode, al-language-server MCP, NavUserPassword
**Date Added**: 2026-06-26
**Applies To**: All sessions publishing to on-premise BC Docker containers

______________________________________________________________________

## TL;DR

Use `al publishapp` CLI, not `al_publish` MCP. Always pass `--tenant default`.

```bash
BC_SERVER_USERNAME=Admin BC_SERVER_PASSWORD='<password>' \
  al publishapp "<path-to.app>" \
  --server https://<your-bc-server> \
  --serverinstance BC \
  --authentication UserPassword \
  --tenant default \
  --forceupgrade \
  --schemaupdatemode ForceSync
```

______________________________________________________________________

## Prerequisites

### 1. Build the .app first

```python
al_build(projectPath="C:\...\<YourProject>", onlyErrors=true)
```

Output: `<YourProject>\<Publisher>_<AppName>_<Version>.app`

For a test app, build after the main app (test depends on main):

```python
al_build(projectPath="C:\...\<YourProject>.Test", onlyErrors=true)
```

### 2. Register the project (required before al_build via MCP)

```python
al_addproject(projectPath="C:\...\<YourProject>")
al_addproject(projectPath="C:\...\<YourProject>.Test")
```

______________________________________________________________________

## Full Publish Sequence

```bash
# Step 1: Build main app (MCP call — not a shell command)
# al_build(projectPath="C:\path\to\<YourProject>", onlyErrors=true)

# Step 2: Publish main app
BC_SERVER_USERNAME=Admin BC_SERVER_PASSWORD='<password>' \
  al publishapp "C:\path\to\<YourProject>\<Publisher>_<AppName>_<Version>.app" \
  --server https://<your-bc-server> \
  --serverinstance BC \
  --authentication UserPassword \
  --tenant default \
  --forceupgrade \
  --schemaupdatemode ForceSync

# Step 3: Build test app (MCP call — not a shell command)
# al_build(projectPath="C:\path\to\<YourProject>.Test", onlyErrors=true)

# Step 4: Publish test app (only after main succeeds)
BC_SERVER_USERNAME=Admin BC_SERVER_PASSWORD='<password>' \
  al publishapp "C:\path\to\<YourProject>.Test\<Publisher>_<AppName> Tests_<Version>.app" \
  --server https://<your-bc-server> \
  --serverinstance BC \
  --authentication UserPassword \
  --tenant default \
  --forceupgrade \
  --schemaupdatemode ForceSync
```

______________________________________________________________________

## Parameter Reference

| Parameter            | Value                      | Why                                                                                         |
| -------------------- | -------------------------- | ------------------------------------------------------------------------------------------- |
| `--server`           | `https://<your-bc-server>` | No port needed — al CLI auto-uses 7049                                                      |
| `--serverinstance`   | `BC`                       | Standard BC Docker default instance name                                                    |
| `--authentication`   | `UserPassword`             | BC Docker uses NavUserPassword auth                                                         |
| `--tenant`           | `default`                  | **REQUIRED** — container is multi-tenant; omitting causes opaque "Publish operation failed" |
| `--forceupgrade`     | (flag)                     | Skips version increment requirement; needed when republishing same version during dev       |
| `--schemaupdatemode` | `ForceSync`                | Handles schema changes without manual sync; safe for dev containers                         |
| `BC_SERVER_USERNAME` | `Admin`                    | Passed via env var, not `--username` flag                                                   |
| `BC_SERVER_PASSWORD` | `<password>`               | Passed via env var, not `--password` flag                                                   |

______________________________________________________________________

## Known Issues

### `al_publish` MCP tool ignores all parameters

**Symptom**: Every call returns `"ProjectPath is required when AppPath is not specified."` regardless of input — even when `projectPath` and `appPath` are both provided.

**Root cause**: The MCP tool wraps all parameters in a `parameters` object in its schema. The MCP layer does not unwrap it, so the tool always receives null input.

**Workaround**: Use `al publishapp` CLI directly (shown above). Do not use `al_publish` MCP for publishing.

### Generic "Publish operation failed" with no details

**Symptom**: CLI shows `Publish failed: Publish operation failed. Check the output for details.` but gives no error detail.

**Root cause**: Missing `--tenant default`. The BC dev service is multi-tenant and cannot route the request without a tenant.

**Fix**: Add `--tenant default` to the command.

### Direct REST API returns 401

**Symptom**: `Invoke-WebRequest` POST to `/BC/dev/apps` with Basic auth header returns 401.

**Root cause**: The `al` CLI uses a different auth negotiation mechanism than raw Basic auth. Basic auth against the BC dev service may require Windows auth or a different header format depending on BC configuration.

**Fix**: Use `al publishapp` CLI — it handles auth negotiation correctly.

______________________________________________________________________

## Connectivity Diagnostics

```powershell
# 1. Check container is up and ports are open
Test-NetConnection <your-bc-server> -Port 7049   # dev service — must be True
Test-NetConnection <your-bc-server> -Port 7048   # OData/SOAP
Test-NetConnection <your-bc-server> -Port 443    # HTTPS

# 2. Verify dev service path (expect 401 = path valid, auth needed; 404 = wrong instance name)
Invoke-WebRequest -Uri "https://<your-bc-server>:7049/BC/dev/apps?tenant=default" `
  -SkipCertificateCheck -UseBasicParsing -ErrorAction SilentlyContinue

# 3. Verify env vars are set
echo $BC_SERVER_USERNAME   # bash; expect: Admin
# $env:BC_SERVER_USERNAME  # PowerShell equivalent
```

______________________________________________________________________

## launch.json Reference

```json
{
  "name": "<your-bc-server>",
  "request": "launch",
  "type": "al",
  "environmentType": "OnPrem",
  "server": "https://<your-bc-server>",
  "serverInstance": "BC",
  "authentication": "UserPassword",
  "tenant": "default",
  "schemaUpdateMode": "ForceSync"
}
```

The `al publishapp --project <path>` flag reads `launch.json` but picks the **first** config in the array. If your target config is not first, pass all parameters explicitly on the CLI.

______________________________________________________________________

## Related

- `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md` — full AL MCP tool reference
- `docs/articles/tools/AL_LSP_MCP_SERVER.md` — semantic navigation (go-to-def, references)
