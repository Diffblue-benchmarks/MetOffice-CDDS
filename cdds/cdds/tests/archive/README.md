# Archive Module Tests

Comprehensive pytest test suite for the `cdds.archive` module.

## Quick Start

```bash
# Run all archive tests
cd /home/ubuntu/projects/CDDS/cdds
python -m pytest cdds/tests/archive/ -v

# Run with coverage
python -m pytest cdds/tests/archive/ -v --cov=cdds.archive --cov-report=term-missing

# Run specific test file
python -m pytest cdds/tests/archive/test_claude_exceptions.py -v

# Run specific test class
python -m pytest cdds/tests/archive/test_claude_store.py::TestStoreMainFunction -v

# Run specific test
python -m pytest cdds/tests/archive/test_claude_store.py::TestStoreMainFunction::test_store_mip_output_data_success -v
```

## Test Files

- **conftest.py** - Shared fixtures and configuration
- **test_claude_exceptions.py** - Tests for exception.py (10 tests)
- **test_claude_store.py** - Tests for store.py (22 tests)
- **test_claude_mass_operations.py** - Tests for mass.py (30 tests)
- **test_claude_stored_state_checks.py** - Tests for stored_state_checks.py (39 tests)

**Total: 101 tests across 32 test classes**

## Key Fixtures

Available in `conftest.py`:

- `temp_dir` - Temporary directory for file operations
- `mock_request` - Mock Request object
- `sample_variable_dict` - Sample variable dictionary
- `mock_mass_commands` - Mocked MASS commands (mkdir, put, move, etc.)
- `mock_plugin_store` - Mocked PluginStore singleton

## Coverage Areas

### store.py (85% estimated)
- store_mip_output_data
- get_variables_to_process
- get_approved_variables
- retrieve_file_paths
- read_approved_vars_from_file

### mass.py (80% estimated)
- construct_mass_paths
- check_stored_status
- archive_files
- cleanup_archive_dir
- filter_data_files

### exception.py (100%)
- NoDataToArchiveError

### stored_state_checks.py (90% estimated)
- All state checker functions
- get_stored_state
- get_stored_state_checkers

## Test Categories

### Success Path Tests
Tests verify correct behavior with valid inputs and expected workflows.

### Error Path Tests
Tests verify proper error handling and exception raising.

### Edge Case Tests
Tests verify behavior with:
- Empty directories
- Missing files
- Invalid formats
- Boundary conditions

## Mocking Strategy

All external dependencies are mocked:
- ✅ MASS commands (mass_put, mass_mkdir, etc.)
- ✅ File system operations
- ✅ PluginStore singleton
- ✅ Request objects
- ✅ Date/time operations

## Common Test Patterns

### Testing with Mock Request
```python
def test_example(mock_request, mock_plugin_store):
    result = some_function(mock_request)
    assert result is not None
```

### Testing with Temp Directory
```python
def test_file_operation(temp_dir):
    test_file = os.path.join(temp_dir, 'test.txt')
    with open(test_file, 'w') as f:
        f.write('test')
    assert os.path.exists(test_file)
```

### Testing MASS Commands
```python
def test_archive(mock_mass_commands):
    archive_files(variables, simulation=False)
    mock_mass_commands['put'].assert_called()
```

## Troubleshooting

### Import Errors
Ensure CDDS_ETC environment variable is set:
```bash
export CDDS_ETC=/tmp
```

### Missing Dependencies
Install required packages:
```bash
pip install pytest pytest-cov
```

### Module Not Found
Run from the correct directory:
```bash
cd /home/ubuntu/projects/CDDS/cdds
```

## Adding New Tests

1. Create test function with descriptive name:
```python
def test_specific_behavior(fixture1, fixture2):
    """Test description."""
    # Arrange
    setup_data = ...

    # Act
    result = function_under_test(setup_data)

    # Assert
    assert result == expected
```

2. Use existing fixtures from conftest.py
3. Add new fixtures to conftest.py if needed
4. Follow existing naming conventions (test_claude_*.py)

## Best Practices

- ✅ One assertion per test (when possible)
- ✅ Descriptive test names
- ✅ Use fixtures for setup
- ✅ Mock external dependencies
- ✅ Test both success and failure cases
- ✅ Include docstrings for complex tests

## Contact

For questions about these tests, refer to the main documentation or the ARCHIVE_TESTS_SUMMARY.md file in the project root.
