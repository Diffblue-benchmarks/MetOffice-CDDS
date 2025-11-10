# CDDS Test Suite

This directory contains comprehensive pytest tests for the CDDS (Climate Data Distribution System) module.

## Overview

- **Total Test Files**: 54
- **Total Test Functions**: ~1,500
- **Estimated Coverage**: 75-85%
- **Test Framework**: pytest

## Directory Structure

```
cdds/tests/
├── common/          # Common utilities and request handling (14 files, ~534 tests)
├── prepare/         # Variable list preparation (6 files, ~105 tests)
├── archive/         # Data archiving to MASS (4 files, ~101 tests)
├── configure/       # Configuration generation (3 files, ~66 tests)
├── inventory/       # Database access (2 files, ~79 tests)
├── extract/         # Data extraction (6 files, ~183 tests)
├── qc/             # Quality control (6 files, ~229 tests)
├── convert/        # Data conversion (6 files, ~124 tests)
├── validate/       # Validation (2 files, ~29 tests)
├── data_request_interface/  # Data request (1 file, ~21 tests)
└── misc/           # Miscellaneous (1 file, ~20 tests)
```

## Quick Start

### Run All Tests
```bash
cd /home/ubuntu/projects/CDDS/cdds
python -m pytest cdds/tests/ -v
```

### Run Tests for Specific Module
```bash
# Common module
pytest cdds/tests/common/ -v

# Prepare module
pytest cdds/tests/prepare/ -v

# Archive module
pytest cdds/tests/archive/ -v

# Any other module
pytest cdds/tests/<module_name>/ -v
```

### Run with Coverage Report
```bash
# Overall coverage
pytest cdds/tests/ --cov=cdds --cov-report=html --cov-report=term-missing

# View coverage in browser
open htmlcov/index.html  # On macOS
xdg-open htmlcov/index.html  # On Linux
```

### Run Specific Test File
```bash
pytest cdds/tests/common/test_claude_request.py -v
```

### Run Specific Test Function
```bash
pytest cdds/tests/common/test_claude_request.py::TestRequest::test_initialization_with_defaults -v
```

### Run Only Non-Skipped Tests
```bash
pytest cdds/tests/ -v -k "not skip"
```

## Test Categories

### Unit Tests
Most tests are unit tests that test individual functions and classes in isolation using mocking where appropriate.

### Integration Tests
Some modules include integration tests that test workflows with temporary files and in-memory databases.

### Skipped Tests
Tests requiring unavailable dependencies or complex integration setup are marked with `@pytest.mark.skip` and include clear reasons.

## Common Testing Patterns

### 1. Fixtures
Tests use pytest fixtures for reusable test data:
```python
@pytest.fixture
def sample_request(tmp_path):
    """Create a sample Request object for testing."""
    # ...
```

### 2. Mocking
External dependencies are mocked using `unittest.mock`:
```python
from unittest.mock import Mock, patch

@patch('cdds.common.mass.subprocess.Popen')
def test_mass_operation(mock_popen):
    # ...
```

### 3. Temporary Files
File operations use pytest's `tmp_path` fixture:
```python
def test_file_operation(tmp_path):
    test_file = tmp_path / "test.json"
    # ...
```

## Test Naming Conventions

- Test files: `test_claude_<module_name>.py`
- Test classes: `Test<ClassName>` or `Test<FunctionName>`
- Test functions: `test_<description_of_what_is_tested>`

Examples:
- `test_claude_request.py` - Tests for request module
- `TestRequestInitialization` - Tests for Request.__init__
- `test_initialization_with_defaults` - Test default initialization

## Dependencies

### Required
- pytest
- pytest-cov (for coverage reports)

### Mocked (not required to run tests)
- MASS system commands
- iris library
- dreqPy
- compliance_checker
- netCDF files

## Coverage Goals

| Component | Current | Target |
|-----------|---------|--------|
| Common utilities | ~85% | 90% |
| Request handling | ~85% | 90% |
| Archive operations | ~85% | 90% |
| Configuration | ~88% | 90% |
| Inventory | ~90% | 90% |
| Prepare | ~75% | 85% |
| Extract | ~70% | 85% |
| QC | ~65% | 80% |
| Convert | ~85% | 90% |
| **Overall** | **75-85%** | **90%** |

## Known Limitations

1. **External Systems**: MASS operations are mocked, not tested against real MASS
2. **Missing Dependencies**: Some tests skipped due to unavailable libraries (iris, dreqPy)
3. **Integration Tests**: Complex end-to-end workflows marked as skipped
4. **Test Data**: Could benefit from fixture files (sample netCDF, PP files)

## Contributing

When adding new tests:

1. Follow the naming conventions above
2. Use descriptive test names
3. Add docstrings to test classes and functions
4. Mock external dependencies
5. Use fixtures for common test data
6. Clean up resources (use temp files/dirs)
7. Skip tests requiring unavailable dependencies with clear reasons

Example:
```python
@pytest.mark.skip(reason="Requires iris library which is not available")
def test_pp_file_operation():
    """Test PP file operations using iris library."""
    pass
```

## Troubleshooting

### Import Errors
If you see import errors, ensure you're running from the project root:
```bash
cd /home/ubuntu/projects/CDDS/cdds
python -m pytest cdds/tests/ -v
```

### Missing Dependencies
Install pytest and coverage:
```bash
pip install pytest pytest-cov
```

### Skipped Tests
To see why tests are skipped:
```bash
pytest cdds/tests/ -v -rs
```

## Documentation

For more detailed information, see:
- `COMPREHENSIVE_TEST_COVERAGE_REPORT.md` - Full coverage analysis
- Individual test files - Docstrings explain what each test does
- Module-specific README files (in some test subdirectories)

## Contact

For questions about the test suite, refer to the main CDDS documentation or the comprehensive test coverage report.
