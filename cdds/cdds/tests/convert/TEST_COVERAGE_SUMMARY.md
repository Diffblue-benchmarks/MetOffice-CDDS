# CDDS Convert Module - Test Coverage Summary

## Overview
Comprehensive pytest test suite for the cdds/convert module, created by Claude Code.

## Test Files Created

### 1. test_claude_wrapper.py (8 tests)
**Module:** `cdds.convert.mip_convert_wrapper.wrapper`
**Main Function:** `run_mip_convert_wrapper`

**Test Coverage:**
- Successful wrapper execution without staging
- Successful wrapper execution with staging directory
- Missing environment variable handling
- No files processed error handling
- No work to do early exit
- MIP convert failure handling
- Continue on MIP convert failure configuration
- Dummy run mode

**Key Areas:**
- Environment variable validation
- Request object handling
- Date bound calculations
- File linking/copying operations
- MIP convert execution
- Log management
- Disk usage checking (with staging)
- Critical issues logging

### 2. test_claude_actions.py (20 tests)
**Module:** `cdds.convert.mip_convert_wrapper.actions`

**Functions Tested:**
- `copy_logs` - Log file copying
- `manage_logs` - Log directory management and archiving
- `run_mip_convert` - MIP convert subprocess execution
- `get_disk_usage_in_mb` - Disk usage calculation
- `check_disk_usage` - Disk space validation
- `report_disk_usage` - Disk usage reporting
- `manage_critical_issues` - Critical issue logging

**Test Coverage:**
- Log copying with paths
- Directory creation for log archiving
- File gzipping and archiving
- Subprocess execution (success/failure)
- Dummy run mode
- External plugin support
- Relaxed CMOR mode
- Disk usage checking (within/exceeding limits)
- Critical message extraction from logs
- Multiple critical issues handling

### 3. test_claude_config_updater.py (13 tests)
**Module:** `cdds.convert.mip_convert_wrapper.config_updater`

**Functions Tested:**
- `calculate_mip_convert_run_bounds` - Date range calculation
- `setup_cfg_file` - Configuration file creation

**Test Coverage:**
- Run bounds within simulation period
- Run bounds exceeding simulation end
- Various cycle durations (daily, monthly, yearly)
- Output directory creation
- Component directory creation
- Jinja2 template rendering
- Configuration file writing
- OSError handling (EEXIST)
- Missing parent directory handling
- Component path inclusion

### 4. test_claude_file_management.py (29 tests)
**Module:** `cdds.convert.mip_convert_wrapper.file_management`

**Functions Tested:**
- `filter_streams` - File filtering by stream type
- `find_stream_prefix` - Stream prefix identification
- `get_paths` - Path construction and file listing
- `copy_to_staging_dir` - File copying with retry logic
- `link_data` - Symlink creation
- `_setup_symlink_directory` - Symlink directory setup
- `_create_symlinks` - Individual symlink creation
- `_assemble_file_dicts` - File dictionary assembly

**Test Coverage:**
- Atmospheric/ocean/ice stream filtering
- Variant ID handling
- Stream prefix detection (monthly/daily/hourly/10-day)
- Met Office vs JASMIN file structures
- File copying with retry mechanism
- Symlink creation and cleanup
- Cycle directory handling
- Date range filtering
- Substream filtering
- Missing file handling

### 5. test_claude_concatenation_setup.py (29 tests)
**Module:** `cdds.convert.concatenation.concatenation_setup`

**Functions Tested:**
- `organise_concatenations` - File grouping by time chunks
- `list_cmor_files` - CMOR file discovery
- `write_concatenation_work_db` - SQLite database creation
- `times_from_filename` - Date extraction from filenames
- `get_maximal_days_in_month` - Month length calculation
- `to_iso_format` - ISO date format conversion
- `get_reinitialisation_period` - Sizing period retrieval
- `get_file_frequency_shape` - NetCDF metadata extraction
- `build_concatenation_work_dict` - Work dictionary construction
- `load_concatenation_setup_config` - Configuration loading
- `concatenation_setup` - Main setup workflow

**Test Coverage:**
- Simple concatenation organization
- Multiple time chunk handling
- Date range filtering
- Output path construction
- Climatology file handling
- Recursive vs non-recursive file listing
- MIP table filtering
- Database schema creation
- Multiple task handling
- Time extraction (monthly/yearly/daily)
- Leap year handling
- ISO format conversions
- NetCDF frequency and shape extraction

### 6. test_claude_concatenation.py (25 tests)
**Module:** `cdds.convert.concatenation`

**Functions Tested:**
- `prepare_to_concatenate_files` - Output directory preparation
- `concatenate_files` - ncrcat execution
- `move_single_file` - Single file renaming
- `batch_concatenation` - Parallel concatenation management
- `concatenation_task` - Variable-specific task processing
- `run_single_concatenation_task` - Individual concatenation execution
- `delete_originals` - Source file cleanup

**Test Coverage:**
- Directory creation for output
- ncrcat command construction and execution
- Candidate file renaming
- Single vs multiple file handling
- Dummy run mode
- Single worker processing
- Multi-worker parallel processing
- Exception handling in workers
- Task status management
- Completed task skipping
- Empty input file handling
- Source file deletion
- Deletion safety checks (status/output existence)
- OSError handling during deletion

## Test Statistics

- **Total Test Files:** 6
- **Total Test Classes:** 34
- **Total Test Functions:** 124
- **Lines of Test Code:** ~2,750

## Testing Approach

### Mocking Strategy
- **External tools:** mip_convert, ncrcat mocked via subprocess
- **File operations:** os, shutil operations mocked
- **NetCDF files:** netCDF4.Dataset mocked
- **Database operations:** sqlite3 mocked where appropriate
- **Environment variables:** Mocked via monkeypatch or patch

### Test Fixtures
- Mock environment variables for wrapper tests
- Mock request objects with metadata
- Mock TimePoint objects for date handling
- Mock database connections and cursors

### Test Patterns
1. **Success path testing** - Normal operation
2. **Error handling** - Exception raising and handling
3. **Edge cases** - Empty lists, missing files, boundary conditions
4. **Configuration variations** - Different modes (dummy run, staging, etc.)
5. **State management** - Task status transitions

## Coverage Areas

### High Coverage Areas (>90% estimated)
- Wrapper orchestration logic
- Action functions (logging, disk usage, mip_convert execution)
- Config file setup and templating
- File management and symlink operations
- Concatenation setup and organization
- Batch concatenation workflow

### Moderate Coverage Areas (70-90% estimated)
- Error recovery mechanisms
- Plugin system integration
- Calendar and date handling edge cases

### Areas Not Covered
- Actual mip_convert execution (external tool)
- Actual ncrcat execution (external tool)
- Physical file I/O operations (mocked)
- Network operations (if any)
- MCP server integration (if applicable)

## Running the Tests

### Run all convert tests
```bash
pytest cdds/tests/convert/ -v
```

### Run specific test file
```bash
pytest cdds/tests/convert/test_claude_wrapper.py -v
```

### Run specific test class
```bash
pytest cdds/tests/convert/test_claude_actions.py::TestRunMipConvert -v
```

### Run specific test
```bash
pytest cdds/tests/convert/test_claude_actions.py::TestRunMipConvert::test_run_mip_convert_success -v
```

### Run with coverage report
```bash
pytest cdds/tests/convert/ --cov=cdds.convert --cov-report=html
```

## Known Issues and Limitations

1. **External Dependencies:** Tests mock external tools (mip_convert, ncrcat) so actual tool execution is not tested
2. **File I/O:** File operations are mocked, so actual filesystem behavior is not validated
3. **Timing Issues:** No tests for race conditions or concurrent access
4. **Integration:** These are primarily unit tests; integration tests with real files would be beneficial
5. **Plugin System:** Plugin-specific behavior is mocked, actual plugin execution not tested

## Recommendations for Future Enhancement

1. **Integration Tests:** Add tests that use temporary files and directories
2. **Performance Tests:** Test with large file lists and time ranges
3. **Plugin Tests:** Add specific tests for each plugin if applicable
4. **Error Injection:** More comprehensive error injection testing
5. **Parameterized Tests:** Use pytest.mark.parametrize for testing multiple similar scenarios
6. **Fixtures:** Create more shared fixtures to reduce code duplication
7. **Documentation:** Add docstrings to all test functions explaining what they test

## Maintenance Notes

- Tests use unittest.mock extensively
- Tests are independent and can run in any order
- No external resources required (databases in-memory, files mocked)
- Tests should be updated when function signatures change
- Mock behavior should match actual implementation behavior

## Test Execution Guidelines

1. Run tests before committing changes
2. Add new tests when adding new features
3. Update tests when changing function behavior
4. Use @pytest.mark.skip for temporarily broken tests with explanation
5. Maintain test independence - no shared state between tests
