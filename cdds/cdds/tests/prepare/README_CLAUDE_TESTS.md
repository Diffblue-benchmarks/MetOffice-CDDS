# Claude-Generated Tests for cdds/prepare Module

## Overview

This document describes the comprehensive pytest test suite created for the `cdds/prepare` module. The tests were generated to provide thorough coverage of the key functionality in the prepare module.

## Test Files Created

### 1. test_claude_mapping_status.py
**Module Under Test:** `cdds/prepare/mapping_status.py`

**Test Classes:**
- `TestProducibleState`: Tests for the ProducibleState enum
  - Tests enum values (PRODUCE, NOT_PRODUCE, UNKNOWN)
  - Tests conversion to variables data values ('yes', 'no', 'unknown')

- `TestMappingStatus`: Tests for the MappingStatus singleton class
  - Singleton instance creation and enforcement
  - Loading of mapping_status_data.json
  - Producible state determination for variables
  - Handling of unknown variables

- `TestMappingStatusIntegration`: Integration tests with actual data file
  - Validates loading of actual mapping file
  - Tests with real mapping data

**Key Features:**
- Tests singleton pattern implementation
- Validates enum-to-string conversions
- Tests file loading and data retrieval
- No mocking required for most tests

### 2. test_claude_user_variable.py
**Module Under Test:** `cdds/prepare/user_variable.py`

**Test Classes:**
- `TestBlankToNone`: Tests for helper function `_blank_to_none()`
  - Empty string to None conversion
  - Non-empty string passthrough

- `TestUserDefinedVariable`: Tests for UserDefinedVariable class
  - Variable creation from MIP tables
  - Attribute setting from variable metadata
  - Dimension string parsing into lists
  - Stream parameter handling

- `TestValidateVariableList`: Tests for variable list validation
  - Successful validation with valid variables
  - Error handling for invalid MIP tables
  - Error handling for invalid variable names
  - Stream information parsing

- `TestListAllVariables`: Tests for building complete variable lists
  - Dictionary structure validation
  - Multiple MIP table handling

- `TestUserDefinedVariableIntegration`: Integration tests (skipped by default)

**Key Features:**
- Most tests are skipped by default due to MIP table requirements
- Comprehensive mocking for isolated testing
- Tests dataclass-like behavior

### 3. test_claude_alter.py
**Module Under Test:** `cdds/prepare/alter.py`

**Test Classes:**
- `TestGetNowIsoString`: Tests for ISO timestamp generation
  - ISO format validation
  - Current time verification

- `TestConstructChangeRules`: Tests for change rule construction
  - Single and multiple variable rules
  - Semicolon comment stripping
  - Empty list handling

- `TestCheckRules`: Tests for rule matching logic
  - Matching and non-matching rules
  - Multiple rule priority
  - Partial match rejection

- `TestApplyActivateDeactivate`: Tests for variable activation/deactivation
  - Activating inactive variables
  - Deactivating active variables
  - Override functionality
  - Error handling for unavailable variables
  - Comment formatting

- `TestSelectVariables`: Tests for variable selection
  - Single and multiple variable selection
  - History tracking
  - Checksum updates

- `TestAlterVariableList`: Tests for main alter function
  - Activation and deactivation workflows
  - History entry creation
  - Checksum management

**Key Features:**
- Uses temporary files for testing
- Tests without mocking where possible
- Validates JSON structure modifications
- Tests error conditions

### 4. test_claude_parameters.py
**Module Under Test:** `cdds/prepare/parameters.py`

**Test Classes:**
- `TestVariableParameters`: Tests for VariableParameters class
  - Initialization with Request object
  - All property accessors (experiment_id, variant_label, etc.)
  - Model type concatenation
  - Variable list retrieval
  - Enabled/disabled suite variables
  - Mappings retrieval
  - Method call verification

**Key Features:**
- Most tests are skipped due to plugin requirements
- Comprehensive property testing
- Mock Request objects for isolated testing
- Validates integration with other modules

### 5. test_claude_generate.py
**Module Under Test:** `cdds/prepare/generate.py`

**Test Classes:**
- `TestVariablesConstructor`: Tests for base VariablesConstructor class
  - Initialization
  - Requested variables list construction
  - History entry creation
  - Variable checks (in_model, in_mappings, producible)
  - Variable resolution
  - Clean up

- `TestInventoryVariablesConstructor`: Tests for inventory-aware constructor
  - Initialization with database
  - Additional active checks
  - Database closure

- `TestGenerateVariableList`: Tests for main generation function
  - File creation
  - No-overwrite protection
  - Reconfiguration flag handling

- `TestReconfigureMipCfgFile`: Tests for configuration file management
  - Existing file removal
  - New configuration creation

**Key Features:**
- Most tests are skipped due to complex dependencies
- Tests singleton MappingStatus interaction
- Validates complete workflow
- Tests both with and without inventory database

### 6. test_claude_directory_structure.py
**Module Under Test:** `cdds/prepare/directory_structure.py`

**Test Classes:**
- `TestCreateCddsDirectoryStructure`: Tests for directory creation
  - Data directory creation
  - Proc directory creation
  - Existing directory deletion
  - Request file reading
  - Plugin instance retrieval

- `TestDirectoryStructureIntegration`: Integration tests (skipped)
  - Full directory creation
  - Permission verification
  - Component directory creation

- `TestDirectoryStructureEdgeCases`: Edge case tests (skipped)
  - Existing directory handling
  - Permission error handling
  - Partial deletion recovery

**Key Features:**
- Uses temporary directories for testing
- Most tests are skipped due to plugin requirements
- Tests filesystem operations
- Validates error handling

## Running the Tests

### Prerequisites
The tests require:
1. CDDS package installed or PYTHONPATH set correctly
2. pytest and required dependencies
3. Access to MIP tables (for some tests)
4. PluginStore configured (for some tests)

### Basic Execution
```bash
# Run all Claude-generated tests
pytest cdds/tests/prepare/test_claude_*.py -v

# Run specific test file
pytest cdds/tests/prepare/test_claude_mapping_status.py -v

# Run specific test class
pytest cdds/tests/prepare/test_claude_alter.py::TestApplyActivateDeactivate -v

# Run specific test
pytest cdds/tests/prepare/test_claude_mapping_status.py::TestProducibleState::test_enum_values -v

# Run with coverage
pytest cdds/tests/prepare/test_claude_*.py --cov=cdds.prepare --cov-report=html
```

### Using the Custom Script
A helper script has been created:
```bash
python run_claude_tests.py
```

## Test Coverage

### Modules with Direct Tests:
1. **mapping_status.py** - ProducibleState enum and MappingStatus singleton
2. **user_variable.py** - UserDefinedVariable class and validation functions
3. **alter.py** - Variable list alteration and selection
4. **parameters.py** - VariableParameters configuration class
5. **generate.py** - VariablesConstructor classes and generation function
6. **directory_structure.py** - Directory creation functions

### Test Statistics:
- **Total test files:** 6
- **Total test classes:** 20+
- **Total test methods:** 80+
- **Skipped tests:** ~40 (due to environment requirements)
- **Runnable tests:** ~40

## Challenges Encountered

### 1. Complex Dependencies
Many modules in cdds/prepare have complex dependencies:
- PluginStore singleton requiring configuration
- MIP tables requiring filesystem access
- Request objects requiring full configuration files
- Database connections for inventory features

**Solution:** Most complex tests are marked with `@pytest.mark.skip` and include detailed reason strings. They can be enabled when proper environment is available.

### 2. Singleton Pattern Testing
The MappingStatus singleton requires careful handling between tests.

**Solution:** Added `@pytest.fixture(autouse=True)` to reset singleton state before each test.

### 3. File System Operations
Several functions create/delete directories and files.

**Solution:** Used `tempfile` module for temporary directories and files, with proper cleanup in fixtures.

### 4. Mock Complexity
Some classes have deep dependency chains.

**Solution:** Balanced approach - mock where necessary for isolation, use real objects where practical.

### 5. Import Path Issues
Tests require proper Python path setup for imports.

**Solution:** Tests assume execution from package root with proper PYTHONPATH or installed package.

## Best Practices Demonstrated

1. **Fixture Usage:** Extensive use of pytest fixtures for setup/teardown
2. **Temporary Files:** All file operations use temporary files with cleanup
3. **Descriptive Names:** Test names clearly describe what is being tested
4. **Documentation:** Each test has docstring explaining its purpose
5. **Isolation:** Tests are independent and can run in any order
6. **Skip Markers:** Complex tests marked with skip and detailed reasons
7. **Mock Strategy:** Minimal mocking - only where necessary
8. **Edge Cases:** Tests cover normal cases, edge cases, and error conditions

## Future Improvements

1. **Environment Setup:** Create fixtures/conftest.py for shared setup
2. **Integration Tests:** Enable skipped tests with proper environment configuration
3. **Coverage Analysis:** Measure actual code coverage and add missing tests
4. **Performance Tests:** Add tests for performance-critical functions
5. **Data Fixtures:** Create sample MIP tables and request files for testing
6. **CI/CD Integration:** Configure tests to run in CI pipeline

## Maintenance Notes

- Tests are prefixed with `test_claude_` to distinguish from existing tests
- Can be run independently or alongside existing test suite
- Skipped tests can be gradually enabled as environment setup improves
- Mock objects should be updated if actual class signatures change

## Contact

These tests were generated to provide comprehensive coverage of the cdds/prepare module. For questions or issues with the tests, refer to the inline documentation and docstrings within each test file.
