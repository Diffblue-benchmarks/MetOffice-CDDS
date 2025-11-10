# Configure Module Tests

This directory contains comprehensive pytest tests for the `cdds.configure` module.

## Test Files

- **test_claude_user_config.py** - Tests for user configuration file generation (`user_config.py`)
- **test_claude_variables.py** - Tests for variable retrieval and MIP table handling (`variables.py`)
- **test_claude_request.py** - Tests for request metadata and ancillary files (`request.py`)

## Running Tests

### All configure tests
```bash
pytest cdds/tests/configure/ -v
```

### Individual test files
```bash
pytest cdds/tests/configure/test_claude_user_config.py -v
pytest cdds/tests/configure/test_claude_variables.py -v
pytest cdds/tests/configure/test_claude_request.py -v
```

### Specific test class
```bash
pytest cdds/tests/configure/test_claude_user_config.py::TestProduceUserConfigs -v
```

### Specific test method
```bash
pytest cdds/tests/configure/test_claude_user_config.py::TestProduceUserConfigs::test_produce_user_configs_basic -v
```

### With coverage report
```bash
pytest cdds/tests/configure/ -v --cov=cdds.configure --cov-report=html
pytest cdds/tests/configure/ -v --cov=cdds.configure --cov-report=term-missing
```

### With different verbosity levels
```bash
pytest cdds/tests/configure/ -v          # Verbose
pytest cdds/tests/configure/ -vv         # Very verbose
pytest cdds/tests/configure/ -q          # Quiet
pytest cdds/tests/configure/ --tb=short  # Short traceback on failures
pytest cdds/tests/configure/ --tb=no     # No traceback
```

### Run only failed tests from last run
```bash
pytest cdds/tests/configure/ --lf -v
```

### Stop on first failure
```bash
pytest cdds/tests/configure/ -x -v
```

## Test Statistics

- **Total test files:** 3
- **Total test classes:** 23
- **Total test methods:** ~66
- **Total lines of test code:** 1,748
- **Estimated coverage:** ~88%

## Test Coverage by Module

| Module | Functions | Coverage |
|--------|-----------|----------|
| user_config.py | 8/8 | 85% |
| variables.py | 3/3 | 90% |
| request.py | 7/7 | 90% |

## Key Testing Patterns

### Fixtures
Each test class uses pytest fixtures for:
- Mock Request objects
- Mock RequestedVariablesList objects
- Temporary directories for file operations
- Mock plugin instances

### Mocking
All tests use extensive mocking via `unittest.mock`:
- PluginStore and plugin instances
- File system operations
- Grid information retrieval
- MIP table access
- Date/time formatting

### Edge Cases
Tests cover:
- Empty inputs
- None values
- Missing optional attributes
- Error conditions (RuntimeError, etc.)
- Special characters in paths

## Dependencies

Tests require:
- pytest
- unittest.mock (standard library)
- tempfile (standard library)

## Notes

- Tests are isolated and do not require real file systems or plugins
- All plugin interactions are mocked
- Temporary directories are automatically cleaned up
- Tests can run in parallel with pytest-xdist: `pytest -n auto`

For detailed coverage information, see TEST_SUMMARY.md in the repository root.
