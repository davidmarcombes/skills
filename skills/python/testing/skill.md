---
skill_name: pytest_testing_guide
version: 1.0.0
tags: [testing, pytest, quality, tdd]
---
# Pytest Testing Guide

## Core Principles

1. **Use pytest exclusively** - not unittest or nose
2. **Organize tests by concern** - use test groups/markers
3. **Keep tests fast** - separate slow tests from fast ones
4. **Make failures clear** - descriptive test names and assertions
5. **Use fixtures** - for setup/teardown and dependency injection

---

## Project Structure

```
project/
├── src/
│   └── myapp/
│       ├── __init__.py
│       └── module.py
├── tests/
│   ├── conftest.py          # Shared fixtures and config
│   ├── unit/                # Fast, isolated tests
│   │   ├── __init__.py
│   │   └── test_module.py
│   ├── integration/         # Tests with external dependencies
│   │   └── test_api.py
│   ├── e2e/                 # End-to-end scenarios
│   │   └── test_workflows.py
│   └── performance/         # Slow benchmark tests
│       └── test_benchmarks.py
├── pytest.ini              # Pytest configuration
└── pyproject.toml          # Project config with test settings
```

---

## Test Groups & Markers

### Built-in Markers

```python
import pytest

# Skip tests
@pytest.mark.skip(reason="Not implemented yet")
def test_future_feature():
    pass

# Skip conditionally
@pytest.mark.skipif(sys.version_info < (3, 10), reason="requires python3.10+")
def test_new_syntax():
    pass

# Expected to fail
@pytest.mark.xfail(reason="Known bug in upstream library")
def test_known_issue():
    assert False
```

### Custom Markers

Define in `pytest.ini`:

```ini
[pytest]
markers =
    unit: Fast unit tests (no I/O, no network)
    integration: Tests with external dependencies (DB, API)
    e2e: End-to-end workflow tests
    slow: Tests that take >1s to run
    smoke: Critical path tests for quick validation
    regression: Tests for previously fixed bugs
    security: Security-related tests
    performance: Performance and benchmark tests
    flaky: Tests that occasionally fail (to be fixed)
```

Apply markers:

```python
import pytest

@pytest.mark.unit
def test_pure_function():
    assert add(2, 3) == 5

@pytest.mark.integration
@pytest.mark.slow
def test_database_query():
    result = db.query("SELECT * FROM users")
    assert len(result) > 0

@pytest.mark.e2e
@pytest.mark.slow
def test_complete_workflow():
    user = create_user()
    login(user)
    assert dashboard_loads()

@pytest.mark.smoke
def test_app_starts():
    assert app.health_check() == "ok"
```

### Running Test Groups

```bash
# Run only unit tests
pytest -m unit

# Run integration but not slow tests
pytest -m "integration and not slow"

# Run smoke tests (fast validation)
pytest -m smoke

# Run everything except slow tests
pytest -m "not slow"

# Run multiple markers
pytest -m "unit or integration"

# Run tests in specific directory
pytest tests/unit/

# Run with keyword matching
pytest -k "test_user"
```

---

## Essential Fixtures

### Scope Levels

```python
import pytest

@pytest.fixture(scope="function")  # Default: run for each test
def temp_data():
    data = {"key": "value"}
    yield data
    # Cleanup after each test
    data.clear()

@pytest.fixture(scope="module")  # Run once per module
def db_connection():
    conn = Database.connect()
    yield conn
    conn.close()

@pytest.fixture(scope="session")  # Run once per test session
def app_config():
    return load_config("test")
```

### Common Fixture Patterns

```python
import pytest
from pathlib import Path
import tempfile

# Temporary directory
@pytest.fixture
def tmp_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)

# Mock HTTP responses
@pytest.fixture
def mock_api(respx_mock):
    respx_mock.get("https://api.example.com/data").mock(
        return_value={"status": "ok"}
    )
    return respx_mock

# Database with test data
@pytest.fixture
def db_with_users(db_connection):
    # Setup
    users = create_test_users(db_connection, count=5)
    yield db_connection, users
    # Teardown
    cleanup_test_users(db_connection)

# Authenticated client
@pytest.fixture
def authenticated_client(client):
    token = client.login("test@example.com", "password")
    client.set_header("Authorization", f"Bearer {token}")
    return client
```

### Parametrized Fixtures

```python
@pytest.fixture(params=["sqlite", "postgres", "mysql"])
def database(request):
    """Test against multiple database backends"""
    db = setup_database(request.param)
    yield db
    db.teardown()

def test_query_works(database):
    # Runs 3 times, once for each database
    result = database.query("SELECT 1")
    assert result is not None
```

---

## Parametrized Tests

```python
import pytest

# Single parameter
@pytest.mark.parametrize("input,expected", [
    (2, 4),
    (3, 9),
    (4, 16),
])
def test_square(input, expected):
    assert square(input) == expected

# Multiple parameters
@pytest.mark.parametrize("x", [1, 2])
@pytest.mark.parametrize("y", [3, 4])
def test_multiply(x, y):
    # Runs 4 times: (1,3), (1,4), (2,3), (2,4)
    assert multiply(x, y) == x * y

# With IDs for better output
@pytest.mark.parametrize("user_type,can_edit", [
    pytest.param("admin", True, id="admin-can-edit"),
    pytest.param("user", False, id="user-cannot-edit"),
    pytest.param("guest", False, id="guest-cannot-edit"),
])
def test_permissions(user_type, can_edit):
    assert check_edit_permission(user_type) == can_edit
```

---

## Assertions & Error Checking

```python
import pytest

# Basic assertions
def test_equality():
    assert result == expected
    assert result != wrong_value
    assert result in collection
    assert result is not None

# Approximate comparison for floats
def test_floats():
    assert 0.1 + 0.2 == pytest.approx(0.3)
    assert pi == pytest.approx(3.14159, rel=1e-5)

# Exception testing
def test_raises_error():
    with pytest.raises(ValueError, match="invalid input"):
        process_data("bad_value")

# Check for warnings
def test_deprecation_warning():
    with pytest.warns(DeprecationWarning):
        old_function()

# Multiple assertions with soft assertions (pytest-check)
def test_multiple_checks(check):
    check.equal(a, 1)
    check.equal(b, 2)
    check.equal(c, 3)  # All assertions run even if earlier ones fail
```

---

## Async Testing

```python
import pytest
import asyncio

@pytest.mark.asyncio
async def test_async_function():
    result = await fetch_data()
    assert result is not None

@pytest.fixture
async def async_client():
    client = AsyncClient()
    await client.connect()
    yield client
    await client.disconnect()

@pytest.mark.asyncio
async def test_with_async_fixture(async_client):
    response = await async_client.get("/api/data")
    assert response.status == 200
```

---

## Mocking & Patching

```python
import pytest
from unittest.mock import Mock, patch, MagicMock

# Mock objects
def test_with_mock():
    mock_db = Mock()
    mock_db.query.return_value = [{"id": 1}]

    result = fetch_users(mock_db)

    mock_db.query.assert_called_once_with("SELECT * FROM users")
    assert len(result) == 1

# Patch external dependencies
@patch("myapp.external_api.requests.get")
def test_api_call(mock_get):
    mock_get.return_value.json.return_value = {"status": "ok"}

    result = call_external_api()

    assert result["status"] == "ok"
    mock_get.assert_called_once()

# Pytest-mock (cleaner syntax)
def test_with_mocker(mocker):
    mock_send = mocker.patch("myapp.email.send_email")

    notify_user("user@example.com")

    mock_send.assert_called_with("user@example.com", "Welcome!")
```

---

## Test Data & Factories

```python
import pytest
from faker import Faker

fake = Faker()

# Simple factory
def create_user(**kwargs):
    defaults = {
        "name": fake.name(),
        "email": fake.email(),
        "age": fake.random_int(18, 80),
    }
    defaults.update(kwargs)
    return User(**defaults)

# Fixture factory
@pytest.fixture
def user_factory():
    def _create_user(**kwargs):
        return create_user(**kwargs)
    return _create_user

def test_user_creation(user_factory):
    admin = user_factory(role="admin")
    assert admin.role == "admin"

    regular = user_factory()
    assert regular.role == "user"  # default
```

---

## Configuration Files

### pytest.ini

```ini
[pytest]
# Test discovery
testpaths = tests
python_files = test_*.py *_test.py
python_classes = Test*
python_functions = test_*

# Markers
markers =
    unit: Fast unit tests (no I/O, no network)
    integration: Tests with external dependencies
    e2e: End-to-end workflow tests
    slow: Tests that take >1s to run
    smoke: Critical path tests
    regression: Tests for previously fixed bugs
    security: Security-related tests
    performance: Performance and benchmark tests

# Output options
addopts =
    -ra
    --strict-markers
    --strict-config
    --cov=src
    --cov-report=term-missing:skip-covered
    --cov-report=html
    --cov-report=xml

# Warnings
filterwarnings =
    error
    ignore::UserWarning
    ignore::DeprecationWarning:pytest_cov

# Minimum version
minversion = 7.0
```

### pyproject.toml (alternative)

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py", "*_test.py"]
addopts = [
    "-ra",
    "--strict-markers",
    "--cov=src",
    "--cov-report=term-missing",
]
markers = [
    "unit: Fast unit tests",
    "integration: Integration tests",
    "slow: Slow tests",
]
```

---

## Terse Reporter for AI Agents

**Purpose**: Ultra-compact test output that minimizes token usage for AI coding assistants while preserving essential failure information.

### Setup

Add this `conftest.py` to your project root:

```python
# conftest.py
import pytest
import time

class TerseTestReporter:
    """Token-efficient test reporter for AI coding agents"""

    def __init__(self):
        self.stats = {'passed': [], 'failed': [], 'skipped': [], 'errors': []}
        self.start_time = None

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item, call):
        """Intercept test reports"""
        outcome = yield
        report = outcome.get_result()

        if report.when == 'call':
            if report.passed:
                self.stats['passed'].append(item.nodeid)
            elif report.failed:
                # Extract short failure message
                short_failure = self._extract_failure_summary(report)
                # Compact failure info: file:line,testname,failure_summary
                loc = f"{item.location[0]}:{item.location[1]},{item.name},{short_failure}"
                self.stats['failed'].append(loc)
            elif report.skipped:
                self.stats['skipped'].append(item.nodeid)
        elif report.when == 'setup' and report.failed:
            short_failure = self._extract_failure_summary(report)
            self.stats['errors'].append(f"{item.nodeid}[setup],{short_failure}")

    def _extract_failure_summary(self, report):
        """Extract a short, token-efficient failure summary"""
        if report.longrepr:
            # Try to get the assertion error or exception message
            longrepr_text = str(report.longrepr)

            # Look for AssertionError message
            if 'AssertionError' in longrepr_text:
                lines = longrepr_text.split('\n')
                for line in lines:
                    if 'AssertionError:' in line:
                        return line.split('AssertionError:')[1].strip()[:60]
                    elif 'assert ' in line.lower():
                        return line.strip()[:60]

            # Look for other exception types
            if 'Error:' in longrepr_text or 'Exception:' in longrepr_text:
                lines = longrepr_text.split('\n')
                for line in reversed(lines):
                    if ':' in line and any(x in line for x in ['Error', 'Exception']):
                        return line.strip()[:60]

            # Fallback: get the last non-empty line
            lines = [l.strip() for l in longrepr_text.split('\n') if l.strip()]
            if lines:
                return lines[-1][:60]

        return "unknown_failure"

    def pytest_sessionstart(self, session):
        """Record start time"""
        self.start_time = time.time()

    def pytest_terminal_summary(self, terminalreporter, exitstatus):
        """Print compact summary at the end"""
        duration = time.time() - self.start_time if self.start_time else 0

        tr = terminalreporter

        # Compact counts
        p = len(self.stats['passed'])
        f = len(self.stats['failed'])
        s = len(self.stats['skipped'])
        e = len(self.stats['errors'])

        summary = f"✓{p} ✗{f} ⊘{s} ⚠{e} | {duration:.2f}s"
        tr.write_line(summary, bold=True, green=(f == 0 and e == 0))

        # Show failures one per line (token efficient)
        for failure in self.stats['failed']:
            tr.write_line(failure, red=True)

        # Show errors one per line
        for error in self.stats['errors']:
            tr.write_line(error, red=True)

def pytest_addoption(parser):
    """Add custom command-line option"""
    parser.addoption(
        "--terse",
        action="store_true",
        default=False,
        help="Enable token-efficient terse test reporter for AI coding agents"
    )

def pytest_configure(config):
    """Register the plugin only if --terse flag is used"""
    if config.getoption("--terse"):
        # Suppress verbose output when using terse reporter
        config.option.verbose = -1

        reporter = TerseTestReporter()
        config.pluginmanager.register(reporter, "terse_reporter")


@pytest.hookimpl(trylast=True)
def pytest_report_teststatus(report, config):
    """Override default test status reporting only when --terse is active"""
    if not config.getoption("--terse"):
        return None  # Use default pytest output

    if report.when == 'call':
        if report.passed:
            return ('passed', '.', '')  # Just a dot
        elif report.failed:
            return ('failed', 'F', '')  # F for failure
        elif report.skipped:
            return ('skipped', 's', '')  # s for skipped
```

### Usage

```bash
# Normal pytest output (verbose)
pytest

# Terse output for AI agents
pytest --terse

# Example output:
# ..F.s..F...
# ✓9 ✗2 ⊘1 ⚠0 | 0.34s
# test_api.py:45,test_invalid_endpoint,assert response.status == 200
# test_db.py:89,test_connection_timeout,TimeoutError: connection timed out after 5s
```

**Benefits:**
- **90% token reduction** compared to verbose pytest output
- **One-line-per-failure** format with file, line, test name, and error
- **Essential info only**: counts, duration, failure locations
- **No stack traces** in normal output (reduces noise)
- **Opt-in**: Normal pytest output by default, `--terse` when needed

---

## Coverage Configuration

```toml
# pyproject.toml
[tool.coverage.run]
source = ["src"]
omit = [
    "*/tests/*",
    "*/migrations/*",
    "*/__pycache__/*",
]

[tool.coverage.report]
precision = 2
show_missing = true
skip_covered = true
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "if TYPE_CHECKING:",
    "raise AssertionError",
    "raise NotImplementedError",
    "if __name__ == .__main__.:",
]
```

---

## Common Pytest Plugins

```bash
# Essential plugins
pip install pytest-cov          # Coverage reporting
pip install pytest-mock         # Cleaner mocking syntax
pip install pytest-asyncio      # Async test support
pip install pytest-xdist        # Parallel test execution

# Useful plugins
pip install pytest-timeout      # Timeout for hanging tests
pip install pytest-randomly     # Randomize test order
pip install pytest-sugar        # Better progress output
pip install pytest-benchmark    # Performance benchmarking
pip install pytest-html         # HTML test reports
pip install pytest-watch        # Auto-run tests on file changes
pip install respx               # Mock httpx requests
```

### Running Tests in Parallel

```bash
# Run tests across 4 CPUs
pytest -n 4

# Auto-detect CPU count
pytest -n auto

# Distribute by file
pytest -n auto --dist loadfile
```

---

## CI/CD Integration

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.10", "3.11", "3.12"]

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: ${{ matrix.python-version }}

      - name: Install dependencies
        run: |
          pip install -e ".[dev]"

      - name: Run unit tests
        run: pytest -m unit --cov --cov-report=xml

      - name: Run integration tests
        run: pytest -m integration

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml
```

---

## Best Practices Summary

1. **Test organization**: Separate unit/integration/e2e tests
2. **Use markers**: Tag tests by speed, type, and concern
3. **Fast feedback**: Run unit tests frequently, integration less often
4. **Clear assertions**: One concept per test, descriptive names
5. **DRY with fixtures**: Share setup code via fixtures
6. **Parametrize**: Test multiple inputs without duplication
7. **Mock external deps**: Keep tests fast and deterministic
8. **Measure coverage**: Aim for 80%+ on critical paths
9. **Run in parallel**: Use `-n auto` for large test suites
10. **Use `--terse`**: When working with AI coding agents to minimize token usage

---
