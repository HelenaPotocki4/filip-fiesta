# Security Best Practices Guide

**Domain**: Application Security, Authentication, Authorization\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides security best practices, authentication patterns, authorization checks, and secure coding guidelines.

**Target Audience**: GitHub Copilot AI agents implementing security-sensitive features

**Related Guides**:

- **Error Handling**: See `ERROR_HANDLING_GUIDE.md` for secure error messaging
- **Database**: See `DATABASE_GUIDE.md` for SQL injection prevention
- **Testing**: See `TESTING_GUIDE.md` for security testing patterns

**Key Topics**:

- RBAC (Role-Based Access Control) enforcement
- Authentication & password hashing
- Authorization checks
- Input validation
- SQL injection prevention
- Secure error handling
- Audit logging
- Data encryption

______________________________________________________________________

## RBAC Enforcement (CRITICAL)

**Check**: ALL sensitive methods MUST have permission checks at the start.

**Generic Pattern:**

```
1. Check user permissions FIRST
2. If unauthorized → Throw exception or return error
3. Only then proceed with business logic
```

**Example for Python:**

```python
# ❌ WRONG - Missing permission check
def delete_entity(self, entity_id: int):
    entity = self.db.query(Entity).get(entity_id)
    self.db.delete(entity)
    self.db.commit()
    return True

# ✅ CORRECT - Permission check first
def delete_entity(self, entity_id: int):
    # FIRST: Check permission
    if not self.can_delete_entity(entity_id):
        raise PermissionError("User not authorized to delete entities")
    
    # THEN: Business logic
    entity = self.db.query(Entity).get(entity_id)
    self.db.delete(entity)
    self.db.commit()
    return True

def can_delete_entity(self, entity_id: int) -> bool:
    """Check if current user can delete entity."""
    return self.user.role in ['admin', 'manager']
```

**Example for C#:**

```csharp
// ❌ WRONG - Missing permission check
public bool DeleteEntity(int entityId)
{
    var entity = _context.Entities.Find(entityId);
    _context.Entities.Remove(entity);
    _context.SaveChanges();
    return true;
}

// ✅ CORRECT - Permission check first
public bool DeleteEntity(int entityId)
{
    // FIRST: Check permission
    if (!CanDeleteEntity(entityId))
    {
        throw new UnauthorizedAccessException("User not authorized to delete entities");
    }
    
    // THEN: Business logic
    var entity = _context.Entities.Find(entityId);
    _context.Entities.Remove(entity);
    _context.SaveChanges();
    return true;
}

private bool CanDeleteEntity(int entityId)
{
    return _currentUser.Role == Role.Admin || _currentUser.Role == Role.Manager;
}
```

**Example for AL Language:**

```al
// ✅ CORRECT - Permission check in AL Language
procedure DeleteEntity(EntityId: Integer): Boolean
var
    Entity: Record "Entity Table";
begin
    // FIRST: Check permission
    if not CanDeleteEntity(EntityId) then
        Error('User not authorized to delete entities');
    
    // THEN: Business logic
    Entity.Get(EntityId);
    Entity.Delete(true);
    exit(true);
end;

local procedure CanDeleteEntity(EntityId: Integer): Boolean
var
    UserSetup: Record "User Setup";
begin
    UserSetup.Get(UserId);
    exit(UserSetup."Allow Delete");
end;
```

**Sensitive Methods Requiring RBAC:**

______________________________________________________________________

## Security Guidelines

<!-- TODO: Customize security requirements for your application -->

### OWASP Top 10 Considerations

1. **Injection**: Use parameterized queries / ORM
1. **Broken Authentication**: Use strong password hashing
1. **Sensitive Data Exposure**: Encrypt data at rest and in transit
1. **Broken Access Control**: Implement RBAC
1. **Security Misconfiguration**: Disable debug in production
1. **Cross-Site Scripting (XSS)**: Escape output in templates
1. **Using Components with Known Vulnerabilities**: Update dependencies
1. **Insufficient Logging & Monitoring**: Log security events

### Input Validation

**Always validate:**

- Length (min/max)
- Format (regex patterns)
- Type (expected data type)
- Range (numeric bounds)
- Allowed values (enum/whitelist)

______________________________________________________________________

### Multi-Language RBAC Patterns

#### TypeScript Example (Decorators)

```typescript
// ❌ WRONG - Missing permission check
class EntityServiceBad {
    async deleteEntity(entityId: number): Promise<boolean> {
        const entity = await this.repository.findOne(entityId);
        await this.repository.remove(entity);
        return true;
    }
}

// ✅ CORRECT - Permission check with decorator
function RequirePermission(permission: string) {
    return function (target: any, propertyKey: string, descriptor: PropertyDescriptor) {
        const originalMethod = descriptor.value;
        descriptor.value = async function (...args: any[]) {
            if (!this.hasPermission(permission)) {
                throw new ForbiddenError(`Permission denied: ${permission}`);
            }
            return await originalMethod.apply(this, args);
        };
    };
}

class EntityService {
    @RequirePermission('entity:delete')
    async deleteEntity(entityId: number): Promise<boolean> {
        const entity = await this.repository.findOne(entityId);
        await this.repository.remove(entity);
        return true;
    }
    
    hasPermission(permission: string): boolean {
        return this.currentUser.permissions.includes(permission);
    }
}
```

#### AL Language Example

```al
// ❌ WRONG - Missing permission check
procedure DeleteDocument(DocumentNo: Code[20])
var
    Document: Record "Document Header";
begin
    Document.Get(DocumentNo);
    Document.Delete(true);
end;

// ✅ CORRECT - Permission check first
procedure DeleteDocument(DocumentNo: Code[20])
var
    Document: Record "Document Header";
    NoPermissionErr: Label 'You do not have permission to delete documents.';
begin
    // FIRST: Check permission
    if not CanDeleteDocument(DocumentNo) then
        Error(NoPermissionErr);
    
    // THEN: Business logic
    Document.Get(DocumentNo);
    Document.Delete(true);
end;

procedure CanDeleteDocument(DocumentNo: Code[20]): Boolean
var
    UserSetup: Record "User Setup";
begin
    if not UserSetup.Get(UserId) then
        exit(false);
    
    exit(UserSetup."Allow Document Deletion");
end;
```

### Sensitive Methods Requiring RBAC

**Always check permissions for:**

- `delete_*()` / `Delete*()` - Deletion operations
- `activate_*()` / `Activate*()` - Status changes
- `deactivate_*()` / `Deactivate*()` - Status changes
- `approve_*()` / `Approve*()` - Approval workflows
- `reject_*()` / `Reject*()` - Rejection workflows
- `override_*()` / `Override*()` - Override operations
- `export_*()` / `Export*()` - Data export operations
- `update_*_status()` / `UpdateStatus()` - Status modifications
- Any method that modifies critical business data

### RBAC Implementation Checklist

- [ ] Permission check is FIRST line of business logic
- [ ] Permission denied throws exception or returns error
- [ ] Permission methods are testable (separated logic)
- [ ] Unauthorized access is logged for audit
- [ ] User context is available in all methods
- [ ] Permission denied shows helpful message (but not security details)
- [ ] Tests verify both authorized and unauthorized scenarios

### How to Verify RBAC

**During Code Review:**

1. Search for sensitive method names (`delete_*`, `activate_*`, etc.)
1. Verify each has permission check at start
1. Check that permission methods exist
1. Ensure tests cover unauthorized scenarios

**During Testing:**

1. Test with authorized user (should succeed)
1. Test with unauthorized user (should fail with clear message)
1. Test with missing user context (should fail safely)
1. Verify audit logs capture unauthorized attempts

______________________________________________________________________

## Forward Reference Prevention

**Check**: Variables/methods/classes must be defined before they're referenced.

This is a code quality check that prevents runtime errors from initialization order issues.

### Python Example

```python
# ❌ WRONG - Forward reference
class MyDialog:
    def __init__(self):
        self.setup_ui()
        self.status_label.setText("Ready")  # AttributeError!
    
    def setup_ui(self):
        self.status_label = QLabel("Status")

# ✅ CORRECT - Define before use
class MyDialog:
    def __init__(self):
        self.status_label = QLabel("Status")  # Define first
        self.setup_ui()
        self.status_label.setText("Ready")  # Now safe
    
    def setup_ui(self):
        # Additional setup
        pass
```

### JavaScript/TypeScript Example

```javascript
// ❌ WRONG - Using before declaration
console.log(myValue); // undefined (hoisting issue)
var myValue = 42;

// ✅ CORRECT - Declare before use
const myValue = 42;
console.log(myValue);
```

### How to Check

- Run the code path (manual test)
- Check initialization order
- Use linters (ESLint, Pylint, ReSharper, etc.)
- Static analysis tools catch most issues

______________________________________________________________________

## Import/Reference Validation

**Check**: All imported/referenced symbols must actually be imported/available.

### Python Example

```python
# ❌ WRONG - Missing import
def process_data(data):
    result = json.dumps(data)  # NameError: json not defined
    return result

# ✅ CORRECT - Complete imports
import json

def process_data(data):
    result = json.dumps(data)
    return result
```

### C# Example

```csharp
// ❌ WRONG - Missing using directive
public class DataProcessor
{
    public string ProcessData(object data)
    {
        return JsonSerializer.Serialize(data); // Error: JsonSerializer not found
    }
}

// ✅ CORRECT - Complete using directives
using System.Text.Json;

public class DataProcessor
{
    public string ProcessData(object data)
    {
        return JsonSerializer.Serialize(data);
    }
}
```

### AL Language Example

```al
// ❌ WRONG - Missing table reference
procedure ProcessData()
var
    MyRecord: Record "My Table";  // Error if table not defined
begin
    MyRecord.FindFirst();
end;

// ✅ CORRECT - Table exists and is referenced properly
// (Verified at compile time in AL)
```

### How to Check

- Compile/build the code
- Use IDE/LSP warnings (red underlines)
- Run static analysis tools
- Check at development time, not just before commit

______________________________________________________________________

## File Replacement Safety Pattern

**🔴 CRITICAL: Always create backups BEFORE modifying or deleting files**

### The Problem

**Anti-Pattern** (What NOT to do):

```
1. Delete file
2. Try to create backup from deleted file (impossible!)
3. ❌ FAIL - No way to recover
```

**Why This Is Bad**:

- 🔴 **Data loss**: File is gone before backup created
- 🔴 **No recovery**: Can't backup what doesn't exist
- 🔴 **Wrong order**: Destructive action before safety action
- 🔴 **Risky**: If backup fails, original is already lost

### The Solution

**Correct Pattern**:

```
1. Create backup FIRST
2. Verify backup exists
3. Modify/replace the file
4. Verify new file is correct
5. (Optional) Delete backup after verification
```

**Why This Works**:

- ✅ **Backup exists** before any destructive operation
- ✅ **Verification** before considering success
- ✅ **Rollback plan** ready (restore from backup)
- ✅ **Safe failure** - If modification fails, original is safe

### Pattern 1: File Replacement (Overwrite)

**Use Case**: Replacing file content while keeping filename

#### Python Example

```python
import shutil
from pathlib import Path
from datetime import datetime

def replace_file_safely(filepath: str, new_content: str):
    # Step 1: Create backup FIRST
    backup_path = f"{filepath}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(filepath, backup_path)
    
    # Step 1a: Verify backup exists
    if not Path(backup_path).exists():
        raise FileNotFoundError(f"Backup failed: {backup_path} not created")
    print(f"✅ Backup created: {backup_path}")
    
    try:
        # Step 2: Modify/replace the file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        # Step 3: Verify new file is correct
        if Path(filepath).exists():
            lines = len(Path(filepath).read_text().splitlines())
            print(f"✅ New file has {lines} lines")
        else:
            raise FileNotFoundError("Replacement failed!")
            
    except Exception as e:
        # Rollback: Restore from backup
        print(f"❌ Error: {e}")
        print("Restoring from backup...")
        shutil.copy2(backup_path, filepath)
        raise
```

#### PowerShell Example

```powershell
# Example: Safe file replacement pattern in PowerShell
param(
    [string]$FilePath = "file.txt",
    [string]$NewContent
)

# Step 1: Create backup FIRST
$backupPath = "$FilePath.backup.$(Get-Date -Format 'yyyyMMdd_HHmmss')"
Copy-Item $FilePath $backupPath

# Step 1a: Verify backup exists
if (-not (Test-Path $backupPath)) {
    throw "Backup failed: $backupPath not created"
}
Write-Host "✅ Backup created: $backupPath"

try {
    # Step 2: Modify/replace the file (preserve UTF-8 encoding explicitly)
    $NewContent | Out-File -FilePath $FilePath -Encoding utf8 -Force
    
    # Step 3: Verify new file is correct
    if (Test-Path $FilePath) {
        $lines = (Get-Content $FilePath).Count
        Write-Host "✅ New file has $lines lines"
    }
} catch {
    # Rollback: Restore from backup
    Copy-Item $backupPath $FilePath -Force
    throw
}
```

### File Safety Checklist

**Before any file operation:**

- [ ] Backup created BEFORE modification?
- [ ] Backup verified to exist?
- [ ] Original file still exists during modification?
- [ ] New file verified after modification?
- [ ] Rollback plan ready if failure?

**Red Flags** (STOP if you see these):

- ❌ Delete before backup
- ❌ Modify before backup
- ❌ No verification step
- ❌ No rollback plan

**Key Principles**:

1. **Safety first** - Backup before destructive operations
1. **Verify, don't assume** - Check each step succeeded
1. **Rollback ready** - Plan for failure before starting
1. **Order matters** - Create → Verify → Modify → Verify → Delete

**Reference**: See `docs/articles/FILE_REPLACEMENT_PATTERN_TEACHABLE_MOMENT.md` for complete pattern.

______________________________________________________________________
