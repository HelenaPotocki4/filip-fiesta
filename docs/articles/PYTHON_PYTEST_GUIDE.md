# Python pytest Guide

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, pytest, testing, fixtures, parametrize, markers, conftest.py, monkeypatch, test discovery, plugins, pytest-cov, assertions
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

pytest is the standard Python testing framework. It discovers and runs tests automatically, provides rich assertion introspection, and supports a powerful fixture system for setup/teardown.

______________________________________________________________________

## Test Discovery

pytest discovers tests by scanning for:

- Files matching `test_*.py` or `*_test.py`
- Classes starting with `Test` (no `__init__`)
- Functions starting with `test_`

```text
project/
├── src/
│   └── mymodule.py
└── tests/
    ├── conftest.py          # shared fixtures
    ├── test_mymodule.py
    └── unit/
        └── test_utils.py
```

Run tests:

```bash
pytest                       # all tests
pytest tests/test_mymodule.py
pytest tests/ -v             # verbose output
pytest -x                    # stop on first failure
pytest -k "auth"             # run tests whose name matches 'auth'
```

______________________________________________________________________

## Writing Tests

pytest uses plain `assert` — no `self.assertEqual` boilerplate. pytest rewrites assertions to show the failing values.

```python
def test_add():
    assert 1 + 1 == 2

def test_raises():
    with pytest.raises(ValueError, match='negative'):
        parse_value(-1)

def test_approx():
    assert 0.1 + 0.2 == pytest.approx(0.3)   # float comparison with tolerance
```

______________________________________________________________________

## Fixtures

Fixtures are functions decorated with `@pytest.fixture` that provide setup and teardown for tests. They are injected by name as function parameters.

```python
import pytest

@pytest.fixture
def sample_user():
    return {'id': 1, 'name': 'Alice', 'email': 'alice@example.com'}

def test_user_name(sample_user):
    assert sample_user['name'] == 'Alice'
```

### Teardown with `yield`

```python
@pytest.fixture
def db_connection():
    conn = create_connection('sqlite:///:memory:')
    conn.execute('CREATE TABLE users (id INTEGER, name TEXT)')
    yield conn                  # test runs here
    conn.close()               # teardown

def test_insert(db_connection):
    db_connection.execute("INSERT INTO users VALUES (1, 'Bob')")
    row = db_connection.execute("SELECT name FROM users").fetchone()
    assert row[0] == 'Bob'
```

### Fixture Scope

Controls how often a fixture is created and destroyed.

```python
@pytest.fixture(scope='session')    # created once for the entire test session
def app_config():
    return load_config('test.yaml')

@pytest.fixture(scope='module')     # once per test module
def db():
    ...

@pytest.fixture(scope='function')   # default: once per test
def client(app_config):
    ...
```

Available scopes: `function` (default), `class`, `module`, `package`, `session`.

______________________________________________________________________

## `conftest.py` — Shared Fixtures

Fixtures defined in `conftest.py` are automatically available to all tests in the same directory and subdirectories — no import needed.

```python
# tests/conftest.py
import pytest
from myapp import create_app

@pytest.fixture(scope='session')
def app():
    app = create_app({'TESTING': True})
    return app

@pytest.fixture
def client(app):
    return app.test_client()
```

______________________________________________________________________

## Parametrize

`@pytest.mark.parametrize` runs a test with multiple input sets, reporting each separately.

```python
@pytest.mark.parametrize('x, y, expected', [
    (1, 2, 3),
    (0, 0, 0),
    (-1, 1, 0),
    (100, -50, 50),
])
def test_add(x, y, expected):
    assert add(x, y) == expected
```

Parametrize can stack for combinatorial inputs:

```python
@pytest.mark.parametrize('a', [1, 2])
@pytest.mark.parametrize('b', [10, 20])
def test_product(a, b):
    assert multiply(a, b) == a * b   # runs 4 tests: (1,10), (1,20), (2,10), (2,20)
```

______________________________________________________________________

## Markers

Markers categorise tests; use `-m` to filter.

```python
import pytest

@pytest.mark.slow
def test_heavy_computation():
    ...

@pytest.mark.skip(reason='not implemented yet')
def test_future_feature():
    ...

@pytest.mark.skipif(sys.platform == 'win32', reason='Unix only')
def test_unix_permissions():
    ...

@pytest.mark.xfail(reason='known bug #123')
def test_broken_edge_case():
    ...
```

Register custom markers in `pytest.ini` or `pyproject.toml` to avoid warnings:

```toml
# pyproject.toml
[tool.pytest.ini_options]
markers = [
    "slow: marks tests as slow",
    "integration: marks integration tests",
]
```

Run only slow tests: `pytest -m slow`\
Exclude slow tests: `pytest -m "not slow"`

______________________________________________________________________

## `monkeypatch`

`monkeypatch` is a built-in fixture for safely patching objects, environment variables, and files during a test. Patches are automatically undone after the test.

```python
def test_env_var(monkeypatch):
    monkeypatch.setenv('API_KEY', 'test-key-123')
    assert get_api_key() == 'test-key-123'

def test_patch_function(monkeypatch):
    monkeypatch.setattr('mymodule.requests.get', lambda url: MockResponse(200))
    result = fetch_data('http://example.com')
    assert result.status_code == 200

def test_patch_dict(monkeypatch):
    monkeypatch.setitem(config, 'debug', True)
    assert is_debug_mode() is True
```

______________________________________________________________________

## Useful Plugins

| Plugin           | Purpose                                  | Install                      |
| ---------------- | ---------------------------------------- | ---------------------------- |
| `pytest-cov`     | Coverage reporting                       | `pip install pytest-cov`     |
| `pytest-mock`    | `mocker` fixture (wraps `unittest.mock`) | `pip install pytest-mock`    |
| `pytest-asyncio` | `async def` test support                 | `pip install pytest-asyncio` |
| `pytest-xdist`   | Parallel test execution                  | `pip install pytest-xdist`   |

```bash
# Coverage report
pytest --cov=src --cov-report=html

# Async tests (requires pytest-asyncio)
@pytest.mark.asyncio
async def test_async_fetch():
    result = await fetch_data('http://example.com')
    assert result is not None

# Parallel execution
pytest -n auto   # use all CPU cores
```

______________________________________________________________________

## Quick Reference

```bash
pytest -v                    # verbose
pytest -x                    # stop on first failure
pytest --tb=short            # shorter tracebacks
pytest -s                    # show print output (no capture)
pytest --lf                  # rerun last failed tests only
pytest --co                  # collect/list tests without running
pytest -k "not slow"         # exclude by marker or name
```

Run `pytest --help` for the full flag reference. See `conftest.py` for project-specific fixtures and markers.
