---
applyTo: "src/services/**"
---

# Service Layer Instructions

## Core Rules

- Services are the **single source of truth** for business logic. GUI and API must not duplicate logic.
- Service methods accept a `db: Session` parameter — never create sessions internally.
- Use `with get_db_context() as db:` only in scripts or background jobs, never inside a service method.
- All public service methods must have type hints and a docstring.

## SQLAlchemy Patterns

```python
# ✅ CORRECT — boolean comparisons
db.query(Product).filter(Product.is_active.is_(True)).all()

# ❌ WRONG — never use == True/False with SQLAlchemy columns
db.query(Product).filter(Product.is_active == True).all()
```

## Enum Usage

- Enums live in `src/enums/` and inherit from `str` — compare directly, never call `.value`.

```python
# ✅ CORRECT
if user.role == RoleType.ADMIN:

# ❌ WRONG
if user.role == RoleType.ADMIN.value:
```

## RBAC Enforcement

Sensitive methods (delete, activate, deactivate, role changes) MUST check permissions as the **first line**.

### `RoleType.is_admin_or_manager()` Helper

Use the helper instead of repeating the tuple membership check inline:

```python
# ✅ CORRECT — use the helper
def delete_product(self, db: Session, product_id: int, current_user: User) -> None:
    if not current_user.role.is_admin_or_manager():
        raise PermissionError("Insufficient permissions")
    # ... rest of implementation

# ❌ AVOID — verbose inline tuple check
def delete_product(self, db: Session, product_id: int, current_user: User) -> None:
    if current_user.role not in (RoleType.ADMIN, RoleType.MANAGER):
        raise PermissionError("Insufficient permissions")
```

The helper is defined on the `RoleType` enum and centralises the admin/manager decision in one place.

## Return Pattern — Raise on Failure, Return on Success

Services **raise exceptions** on failure. They never return `(success, error_msg)` tuples.

```python
# ✅ CORRECT — raise on failure, return the result on success
def create_product(self, db: Session, data: dict) -> Product:
    """Create a new product. Raises ValueError on invalid data."""
    if not data.get("name"):
        raise ValueError("Product name is required")
    product = Product(**data)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

# ❌ WRONG — tuple return pattern (legacy, do not use)
def create_product(self, db: Session, data: dict):
    if not data.get("name"):
        return False, "Product name is required"
    ...
    return True, None
```

Callers (API handlers, GUI controllers) catch exceptions and translate them into user-facing messages. Services do not format or swallow errors.

## Transaction Pattern

```python
def save_entity(self, db: Session, data: dict) -> Entity:
    entity = Entity(**data)
    db.add(entity)
    db.commit()
    db.refresh(entity)
    return entity
```
