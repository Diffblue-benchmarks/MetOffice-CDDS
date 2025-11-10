# Request Module Test Suite

## Quick Reference

This directory contains comprehensive pytest tests for the `cdds.common.request` module.

## Test Files

### 1. test_claude_request.py
Tests for the main Request class and request reading functions.

**Key test areas**:
- Request dataclass initialization and properties
- Configuration file reading (read_request_config)
- Plugin loading (load_cdds_plugins)
- Request factory methods (from_config, from_rose_suite_info)
- Request writing to config files

**Run with**:
```bash
pytest cdds/tests/common/test_claude_request.py -v
```

### 2. test_claude_request_sections.py
Tests for all section classes (MetadataSection, CommonSection, DataSection, etc.)

**Key test areas**:
- Section initialization and validation
- Section factory methods (from_config)
- Default value functions
- Utility functions (load_types, expand_path, expand_paths)
- Platform-specific behavior

**Run with**:
```bash
pytest cdds/tests/common/test_claude_request_sections.py -v
```

### 3. test_claude_request_validations.py
Tests for validation functions and pre-validation logic.

**Key test areas**:
- Pre-validation functions (validate_time_point, validate_bool, etc.)
- Section validation functions
- Request-level validation
- CV (Controlled Vocabulary) validation integration

**Run with**:
```bash
pytest cdds/tests/common/test_claude_request_validations.py -v
```

## Running All Tests

Run all request module tests:
```bash
pytest cdds/tests/common/test_claude_request*.py -v
```

Run with coverage:
```bash
pytest cdds/tests/common/test_claude_request*.py --cov=cdds.common.request --cov-report=html
```

Run specific test class:
```bash
pytest cdds/tests/common/test_claude_request.py::TestRequest -v
```

Run specific test:
```bash
pytest cdds/tests/common/test_claude_request.py::TestRequest::test_request_default_initialization -v
```

## Test Statistics

- **Total Tests**: 111
- **Test Files**: 3
- **Test Classes**: 16
- **Lines of Test Code**: ~2,300

## Test Coverage

The test suite covers:
- ✅ Request class and all methods
- ✅ All section classes (7 sections)
- ✅ Section utility functions
- ✅ Validation functions
- ✅ Pre-validation logic
- ✅ Configuration reading/writing
- ✅ Error handling and edge cases

Estimated coverage: ~85% of request module code

## Test Design

### Naming Convention
All tests use `snake_case` naming: `test_<what_is_being_tested>`

### Test Structure
- **Arrange**: Set up test data and mocks
- **Act**: Execute the function/method being tested
- **Assert**: Verify the expected behavior

### Mocking Strategy
- Mock external dependencies (plugins, file system when needed)
- Use real code for core logic
- Mock validation in section initialization to test structure

### Fixtures
Tests use pytest patterns for common test data:
- Temporary files for file operations
- ConfigParser objects for config tests
- Mock objects for plugin infrastructure

## Common Test Patterns

### Testing Section Initialization
```python
@patch('cdds.common.request.metadata_section.validate_metadata_section')
def test_section_init(self, mock_validate):
    section = MetadataSection(model_id='TestModel', ...)
    assert section.model_id == 'TestModel'
    mock_validate.assert_called_once()
```

### Testing Configuration Loading
```python
def test_from_config(self):
    config = ConfigParser()
    config.add_section('metadata')
    config.set('metadata', 'model_id', 'TestModel')

    section = MetadataSection.from_config(config)
    assert section.model_id == 'TestModel'
```

### Testing File Operations
```python
def test_read_config(self):
    with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
        f.write('[metadata]\nmodel_id = Test\n')
        config_path = f.name

    try:
        config = read_request_config(config_path)
        assert config.get('metadata', 'model_id') == 'Test'
    finally:
        os.unlink(config_path)
```

### Testing Validation
```python
def test_validation_error(self):
    with pytest.raises(ValueError) as exc_info:
        validate_bool('invalid', 'field', 'section')

    assert 'must be False or True' in str(exc_info.value)
```

## Skipped Tests

Two integration tests are marked with `@pytest.mark.skip`:

1. **test_read_request_full_integration**: Requires complete CDDS environment
2. **test_validate_request_full_integration**: Requires CV files and full plugin setup

These can be enabled when running in a full CDDS environment.

## Troubleshooting

### Import Errors
If you get import errors, ensure:
- PYTHONPATH includes the cdds directory
- All dependencies are installed (metomi.isodatetime, mip_convert, etc.)

### Plugin Errors
If tests fail due to plugin issues:
- Check if PluginStore is properly mocked in the test
- Verify CDDS_ETC environment variable if needed

### File Path Errors
If tests fail with file not found:
- Check if working directory is correct
- Ensure temporary files are being created properly

## Adding New Tests

When adding new functionality to the request module:

1. Identify which test file is most appropriate
2. Add test to existing test class or create new class
3. Follow existing naming conventions
4. Include docstring explaining what is tested
5. Test both success and failure cases
6. Update this README if adding significant new test areas

## Contact

For questions about these tests, refer to the main test coverage report in `TEST_COVERAGE_REPORT.md`.
