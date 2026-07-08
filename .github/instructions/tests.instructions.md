---
applyTo: "tests/**"
---

# Testing Instructions (pytest)

## Philosophy

- Test **your** code, not the framework. Don't write tests that only prove SQLAlchemy or PyQt6 work.
- Focus on: happy path, error/edge cases, RBAC enforcement, rollback on failure.
- Use **AAA pattern**: Arrange → Act → Assert, with blank lines separating sections.

## Test Structure

```python
def test_create_product_success(db_session, sample_product_data):
    # Arrange
    service = ProductService()

    # Act
    product = service.create_product(db_session, sample_product_data)

    # Assert
    assert product.id is not None
    assert product.name == sample_product_data["name"]
```

## Fixtures (`conftest.py`)

- `db_session` — in-memory SQLite session, rolled back after each test
- `admin_user`, `manager_user`, `cashier_user` — pre-built user fixtures per role
- Never rely on test execution order; each test must be fully isolated

## Naming

- `test_{function}_{scenario}` — e.g., `test_delete_product_requires_admin`
- File: `test_{module}.py` — e.g., `test_product_service.py`

## Test Categories

### `tests/services/` — Service layer logic
Business rules, RBAC, DB integrity, enum handling.

### `tests/api/` — API endpoint behaviour
Request validation, response shapes, auth/key rejection.

### `tests/test_docs/` — Documentation correctness tests
Verify that documented examples actually work. Each test in this folder corresponds to a documented pattern (e.g., a code snippet in a `.instructions.md` or README). These tests exist to prevent documentation from drifting out of sync with real behaviour. Name them `test_doc_{topic}.py`.

## What to Test

- ✅ Service methods: happy path + error cases
- ✅ RBAC: confirm non-admin/manager roles are rejected
- ✅ DB integrity: FK violations, unique constraints
- ✅ Enum handling: invalid status values
- ✅ Documented examples (in `test_docs/`)
- ❌ Do NOT test: PyQt6 widget rendering, SQLAlchemy internals, Python stdlib

## Parametrize Pattern

Use `@pytest.mark.parametrize` for exhaustive edge-case coverage without duplicating test bodies:

```python
import pytest

@pytest.mark.parametrize("role,should_raise", [
    ("admin",   False),
    ("manager", False),
    ("cashier", True),
])
def test_delete_product_rbac(db_session, role, should_raise, request):
    user = request.getfixturevalue(f"{role}_user")
    service = ProductService()

    if should_raise:
        with pytest.raises(PermissionError):
            service.delete_product(db_session, product_id=1, current_user=user)
    else:
        service.delete_product(db_session, product_id=1, current_user=user)
```

Use `parametrize` whenever you have the same logic exercised across multiple values, roles, or states. Prefer it over copy-pasting test functions.

## Running Tests

```powershell
# Always use the venv binary — plain `pytest` may resolve to the wrong interpreter
.venv\Scripts\pytest.exe tests/ -v
.venv\Scripts\pytest.exe tests/services/ -v      # specific module
.venv\Scripts\pytest.exe tests/test_docs/ -v     # documentation tests only
.venv\Scripts\pytest.exe -k "test_product" -v    # filter by name
```
