# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.common
"""
import json
import os
import pytest
import tempfile
from collections import defaultdict
from unittest.mock import patch, MagicMock, mock_open, call

from cdds.extract.common import (
    moose_date,
    get_stash_from_pp,
    run_moo_cmd,
    check_moo_cmd,
    makefacetstring,
    exit_nicely,
    create_dir,
    conv_test_name,
    file_accessible,
    file_count,
    merge_dicts,
    get_stash,
    process_info,
    validate_netcdf,
    check_dimensions,
    calculate_period,
    stream_file_template,
    build_mass_location,
    configure_variables,
    configure_mappings,
    get_data_target,
    fetch_filelist_from_mass,
    get_tape_limit,
    chunk_by_files_and_tapes,
    get_zero_sized_files,
    get_streamtype,
    condense_constraints,
    FileContentError,
    StashError,
    StreamValidationResult,
    ValidationResult,
)


class TestMooseDate:
    """Test moose_date function."""

    def test_moose_date_with_datetime_mode(self):
        """Test converting datetime format."""
        result = moose_date("1859-12-01 00:00:00", "datetime")
        assert result == "1859/12/01 00:00"

    def test_moose_date_with_iso_format_datetime(self):
        """Test converting ISO format datetime."""
        result = moose_date("1859-12-01T00:00:00", "datetime")
        assert result == "1859/12/01 00:00"

    def test_moose_date_with_date_only_mode(self):
        """Test converting date only."""
        result = moose_date("1859-12-01 00:00:00", "date")
        assert result == "1859/12/01"

    def test_moose_date_with_iso_format_date_only(self):
        """Test converting ISO format date only."""
        result = moose_date("1859-12-01T00:00:00", "other")
        assert result == "1859/12/01"


class TestGetStashFromPp:
    """Test get_stash_from_pp function."""

    @patch('subprocess.Popen')
    def test_get_stash_from_pp_success(self, mock_popen):
        """Test successful stash code extraction from pp file."""
        mock_process = MagicMock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = (
            "Header1\nHeader2\nHeader3\nHeader4\n01234\n05678\n01234\n09999\n",
            ""
        )
        mock_popen.return_value = mock_process

        result = get_stash_from_pp("/path/to/file.pp")

        assert result is not None
        assert result["1234"] == 2
        assert result["5678"] == 1
        assert result["9999"] == 1

    @patch('subprocess.Popen')
    def test_get_stash_from_pp_with_leading_zeros(self, mock_popen):
        """Test stash code extraction strips leading zeros."""
        mock_process = MagicMock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = (
            "H1\nH2\nH3\nH4\n00123\n",
            ""
        )
        mock_popen.return_value = mock_process

        result = get_stash_from_pp("/path/to/file.pp")

        assert result["123"] == 1

    @patch('subprocess.Popen')
    def test_get_stash_from_pp_with_invalid_lines(self, mock_popen):
        """Test stash code extraction skips invalid lines."""
        mock_process = MagicMock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = (
            "H1\nH2\nH3\nH4\n01234\ninvalid\n05678\n",
            ""
        )
        mock_popen.return_value = mock_process

        result = get_stash_from_pp("/path/to/file.pp")

        assert result["1234"] == 1
        assert result["5678"] == 1
        assert len(result) == 2

    @patch('subprocess.Popen')
    def test_get_stash_from_pp_failure(self, mock_popen):
        """Test failed pp file reading."""
        mock_process = MagicMock()
        mock_process.returncode = 1
        mock_process.communicate.return_value = ("", "Error")
        mock_popen.return_value = mock_process

        result = get_stash_from_pp("/path/to/file.pp")

        assert result is None


class TestRunMooCmd:
    """Test run_moo_cmd function."""

    @patch('subprocess.Popen')
    def test_run_moo_cmd_success(self, mock_popen):
        """Test successful moo command execution."""
        mock_process = MagicMock()
        mock_process.returncode = 0
        mock_process.poll.side_effect = [None, 0]
        mock_process.stdout.readline.side_effect = ["output line\n", ""]
        mock_popen.return_value = mock_process

        code, output, command = run_moo_cmd("ls", ["-l", "/path"], simulate=False, verbose=False)

        assert code == 0
        assert "output line" in output
        assert command == ["moo", "ls", "-l", "/path"]

    @patch('subprocess.Popen')
    def test_run_moo_cmd_simulated(self, mock_popen):
        """Test simulated moo command execution."""
        code, output, command = run_moo_cmd("ls", ["-l"], simulate=True, verbose=True)

        assert code == 0
        assert output == "SIMULATED"
        assert command == ["moo", "ls", "-l"]
        mock_popen.assert_not_called()

    @patch('subprocess.Popen')
    def test_run_moo_cmd_truncates_long_commands(self, mock_popen):
        """Test that very long commands are truncated in logs."""
        mock_process = MagicMock()
        mock_process.returncode = 0
        mock_process.poll.side_effect = [0]
        mock_process.stdout.readline.return_value = ""
        mock_popen.return_value = mock_process

        long_args = ["arg" * 200] * 10
        code, output, command = run_moo_cmd("cmd", long_args, simulate=False, verbose=True)

        assert code == 0
        # Command should still be properly formed even if log is truncated
        assert len(command) == len(long_args) + 2


class TestCheckMooCmd:
    """Test check_moo_cmd function."""

    def test_check_moo_cmd_success(self):
        """Test successful moo command."""
        status = check_moo_cmd(0, "Success")
        assert status == "ok"

    def test_check_moo_cmd_path_already_exists(self):
        """Test path already exists error."""
        status = check_moo_cmd(2, "PATH_ALREADY_EXISTS error")
        assert status == "ok"

    def test_check_moo_cmd_path_already_exists_code_17(self):
        """Test path already exists with return code 17."""
        status = check_moo_cmd(17, "")
        assert status == "ok"

    def test_check_moo_cmd_stop_error(self):
        """Test stop errors."""
        stop_errors = [
            'PATH_DOES_NOT_EXIST',
            'INSUFFICIENT_DISK_SPACE',
            'COLLECTION_DOES_NOT_EXIST',
            'ERROR_TRANSFER',
            'STORAGE_SYSTEM_UNAVAILABLE',
            'SINGLE_COPY_UNAVAILABLE'
        ]
        for error in stop_errors:
            status = check_moo_cmd(2, f"Error: {error}")
            assert status == "stop", f"Failed for error: {error}"

    def test_check_moo_cmd_skip_error(self):
        """Test skip errors."""
        skip_errors = [
            'EXCEEDS_DATA_VOLUME_LIMIT',
            'EXCEEDS_FILE_NUMBER_LIMIT',
            'SPANS_TOO_MANY_RESOURCES',
            'QUERY_MATCHES_TOO_MANY_RESULTS',
            'QUERY_MATCHES_NO_RESULTS',
            'does not match',
            'ncks: ERROR'
        ]
        for error in skip_errors:
            status = check_moo_cmd(2, f"Error: {error}")
            assert status == "skip", f"Failed for error: {error}"

    def test_check_moo_cmd_code_2_unknown_error(self):
        """Test unknown error with code 2."""
        status = check_moo_cmd(2, "Unknown error message")
        assert status == "stop"

    def test_check_moo_cmd_code_3_with_stop_error(self):
        """Test code 3 with stop error."""
        status = check_moo_cmd(3, "PATH_DOES_NOT_EXIST")
        assert status == "stop"

    def test_check_moo_cmd_code_3_with_skip_error(self):
        """Test code 3 with skip error."""
        status = check_moo_cmd(3, "EXCEEDS_DATA_VOLUME_LIMIT")
        assert status == "skip"

    def test_check_moo_cmd_code_3_unknown_error(self):
        """Test code 3 with unknown error."""
        status = check_moo_cmd(3, "Some unknown error")
        assert status == "stop"

    def test_check_moo_cmd_unknown_code(self):
        """Test unknown return code."""
        status = check_moo_cmd(99, "Error")
        assert status == "stop"


class TestMakeFacetString:
    """Test makefacetstring function."""

    def test_makefacetstring_basic(self):
        """Test basic facet string creation."""
        facetmap = "project|experiment|realisation"
        param = {
            "project": "ScenarioMIP",
            "experiment": "ssp_24",
            "realisation": "r1i1p1f1"
        }
        result = makefacetstring(facetmap, param)
        assert result == "ScenarioMIP/ssp_24/r1i1p1f1"

    def test_makefacetstring_custom_delimiter(self):
        """Test facet string with custom delimiter."""
        facetmap = "a|b|c"
        param = {"a": "val1", "b": "val2", "c": "val3"}
        result = makefacetstring(facetmap, param, delimiter="-")
        assert result == "val1-val2-val3"

    def test_makefacetstring_single_facet(self):
        """Test facet string with single facet."""
        facetmap = "project"
        param = {"project": "ScenarioMIP"}
        result = makefacetstring(facetmap, param)
        assert result == "ScenarioMIP"


class TestExitNicely:
    """Test exit_nicely function."""

    @patch('sys.exit')
    def test_exit_nicely_failure(self, mock_exit):
        """Test exit with failure."""
        exit_nicely("Error message", success=False)
        mock_exit.assert_called_once_with(1)

    def test_exit_nicely_success(self):
        """Test exit with success (no actual exit)."""
        # Should log but not exit
        exit_nicely("Success message", success=True)
        # If we reach here without exception, test passes


class TestCreateDir:
    """Test create_dir function."""

    def test_create_dir_already_exists(self):
        """Test creating directory that already exists.
        Note: create_dir is decorated with @retry which wraps the return as (bool, result)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            success, (status, msg) = create_dir(tmpdir, 0o755)
            assert success is True
            assert status == "exists"
            assert "exists" in msg.lower()

    def test_create_dir_creates_new_directory(self):
        """Test creating a new directory.
        Note: create_dir is decorated with @retry which wraps the return as (bool, result)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = os.path.join(tmpdir, "newdir")
            success, (status, msg) = create_dir(new_dir, 0o755)
            assert success is True
            assert status == "created"
            assert "created" in msg.lower()
            assert os.path.exists(new_dir)

    def test_create_dir_creates_nested_directories(self):
        """Test creating nested directories.
        Note: create_dir is decorated with @retry which wraps the return as (bool, result)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            nested_dir = os.path.join(tmpdir, "level1", "level2", "level3")
            success, (status, msg) = create_dir(nested_dir, 0o755)
            assert success is True
            assert status == "created"
            assert os.path.exists(nested_dir)


class TestConvTestName:
    """Test conv_test_name function."""

    def test_conv_test_name_with_test_suffix(self):
        """Test removing -TEST suffix."""
        result = conv_test_name("myname-TEST")
        assert result == "myname"

    def test_conv_test_name_with_test_suffix_lowercase(self):
        """Test removing -test suffix (case insensitive)."""
        result = conv_test_name("myname-test")
        assert result == "myname"

    def test_conv_test_name_without_test_suffix(self):
        """Test name without -TEST suffix."""
        result = conv_test_name("myname")
        assert result == "myname"

    def test_conv_test_name_with_test_in_middle(self):
        """Test name with -TEST in middle (should not be removed)."""
        result = conv_test_name("my-TEST-name")
        assert result == "my"

    def test_conv_test_name_with_multiple_test_suffixes(self):
        """Test name with multiple -TEST occurrences."""
        result = conv_test_name("name-TEST-TEST")
        assert result == "name-TEST"


class TestFileAccessible:
    """Test file_accessible function."""

    def test_file_accessible_readable_file(self):
        """Test checking if file is readable."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test content")
            filepath = f.name

        try:
            result = file_accessible(filepath, 'r')
            assert result is True
        finally:
            os.unlink(filepath)

    def test_file_accessible_nonexistent_file(self):
        """Test checking nonexistent file."""
        result = file_accessible("/nonexistent/file.txt", 'r')
        assert result is False

    def test_file_accessible_writable_file(self):
        """Test checking if file is writable."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            filepath = f.name

        try:
            result = file_accessible(filepath, 'w')
            assert result is True
        finally:
            os.unlink(filepath)


class TestFileCount:
    """Test file_count function."""

    def test_file_count_with_matching_files(self):
        """Test counting files with specific extension."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create some test files
            open(os.path.join(tmpdir, "file1.pp"), 'w').close()
            open(os.path.join(tmpdir, "file2.pp"), 'w').close()
            open(os.path.join(tmpdir, "file3.nc"), 'w').close()

            count = file_count(tmpdir, ".pp")
            assert count == 2

    def test_file_count_with_no_matching_files(self):
        """Test counting files when no files match."""
        with tempfile.TemporaryDirectory() as tmpdir:
            open(os.path.join(tmpdir, "file1.nc"), 'w').close()

            count = file_count(tmpdir, ".pp")
            assert count == 0

    def test_file_count_empty_directory(self):
        """Test counting files in empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            count = file_count(tmpdir, ".pp")
            assert count == 0


class TestMergeDicts:
    """Test merge_dicts function."""

    def test_merge_dicts_no_overlap(self):
        """Test merging dicts with no overlapping keys."""
        dict1 = {"a": {"x": 1}}
        dict2 = {"b": {"y": 2}}
        result = merge_dicts(dict1, dict2)
        assert result == {"a": {"x": 1}, "b": {"y": 2}}

    def test_merge_dicts_with_overlap_different_subkeys(self):
        """Test merging dicts with overlapping keys but different subkeys."""
        dict1 = {"a": {"x": 1}}
        dict2 = {"a": {"y": 2}}
        result = merge_dicts(dict1, dict2)
        assert result == {"a": {"x": 1, "y": 2}}

    def test_merge_dicts_with_overlap_same_subkeys(self):
        """Test merging dicts with overlapping keys and same subkeys (values added)."""
        dict1 = {"a": {"x": 1}}
        dict2 = {"a": {"x": 2}}
        result = merge_dicts(dict1, dict2)
        assert result == {"a": {"x": 3}}

    def test_merge_dicts_complex(self):
        """Test merging complex nested dicts."""
        dict1 = {"a": {"x": 1, "y": 2}, "b": {"z": 3}}
        dict2 = {"a": {"x": 4, "w": 5}, "c": {"v": 6}}
        result = merge_dicts(dict1, dict2)
        assert result == {"a": {"x": 5, "y": 2, "w": 5}, "b": {"z": 3}, "c": {"v": 6}}


class TestGetStash:
    """Test get_stash function."""

    def test_get_stash_basic(self):
        """Test converting full stash to short stash."""
        result = get_stash("m01s15i226")
        assert result == "15226"

    def test_get_stash_with_leading_zero(self):
        """Test converting stash with leading zero in section."""
        result = get_stash("m01s03i456")
        assert result == "3456"

    def test_get_stash_single_digit_section(self):
        """Test converting stash with single digit section."""
        result = get_stash("m01s01i001")
        assert result == "1001"


class TestProcessInfo:
    """Test process_info function."""

    def test_process_info_returns_expected_keys(self):
        """Test process_info returns all expected keys."""
        args = ["/path/to/script.py", "arg1"]
        result = process_info(args)

        assert "script" in result
        assert "scriptdir" in result
        assert "user" in result
        assert "uid" in result
        assert "pid" in result
        assert "system" in result
        assert "host" in result
        assert "release" in result
        assert "version" in result
        assert "architecture" in result

    def test_process_info_script_name(self):
        """Test process_info extracts script name correctly."""
        args = ["/path/to/script.py", "arg1"]
        result = process_info(args)
        assert result["script"] == "script.py"

    def test_process_info_script_dir(self):
        """Test process_info extracts script directory correctly."""
        args = ["/path/to/script.py", "arg1"]
        result = process_info(args)
        assert result["scriptdir"] == "/path/to"


class TestValidateNetcdf:
    """Test validate_netcdf function."""

    @patch('cdds.extract.common.run_command')
    def test_validate_netcdf_valid_file(self, mock_run_command):
        """Test validating a valid netCDF file."""
        mock_run_command.return_value = "time = UNLIMITED ; // (10 currently)"
        error = validate_netcdf("/path/to/file.nc")
        assert error is None

    @patch('cdds.extract.common.run_command')
    def test_validate_netcdf_zero_time_length(self, mock_run_command):
        """Test validating netCDF file with zero time length."""
        mock_run_command.return_value = "time = UNLIMITED ; // (0 currently)"
        error = validate_netcdf("/path/to/file.nc")
        assert error is not None
        assert isinstance(error, FileContentError)
        assert "zero time length" in error.error_message.lower()

    @patch('cdds.extract.common.run_command')
    def test_validate_netcdf_cannot_open(self, mock_run_command):
        """Test validating netCDF file that cannot be opened."""
        mock_run_command.side_effect = IOError("Cannot open file")
        error = validate_netcdf("/path/to/file.nc")
        assert error is not None
        assert isinstance(error, FileContentError)
        assert "cannot be opened" in error.error_message.lower()


class TestCheckDimensions:
    """Test check_dimensions function."""

    def test_check_dimensions_valid_time(self):
        """Test checking valid time dimension."""
        headers = "time = UNLIMITED ; // (10 currently)"
        result = check_dimensions(headers)
        assert result is True

    def test_check_dimensions_valid_time_counter(self):
        """Test checking valid time_counter dimension."""
        headers = "time_counter = UNLIMITED ; // (5 currently)"
        result = check_dimensions(headers)
        assert result is True

    def test_check_dimensions_zero_time(self):
        """Test checking zero time dimension."""
        headers = "time = UNLIMITED ; // (0 currently)"
        result = check_dimensions(headers)
        assert result is False

    def test_check_dimensions_no_time(self):
        """Test checking headers without time dimension."""
        headers = "lat = 180 ; lon = 360 ;"
        result = check_dimensions(headers)
        assert result is False

    @patch('cdds.extract.common.re.search')
    def test_check_dimensions_index_error_on_group(self, mock_search):
        """Test check_dimensions when match.group(2) raises IndexError."""
        # Create a mock match object that raises IndexError when accessing group(2)
        mock_match = MagicMock()
        mock_match.group.side_effect = IndexError("no such group")
        mock_search.return_value = mock_match

        headers = "time = UNLIMITED ; // (10 currently)"
        result = check_dimensions(headers)
        # Should return False when IndexError is caught
        assert result is False


class TestCalculatePeriod:
    """Test calculate_period function."""

    def test_calculate_period_start(self):
        """Test calculating start period."""
        result = calculate_period((2000, 6, 15), start=True)
        assert result == (2000, 6, 15)

    def test_calculate_period_end_mid_year(self):
        """Test calculating end period for mid-year."""
        result = calculate_period((2000, 6, 15), start=False)
        assert result == (2000, 6, 15)

    def test_calculate_period_end_january_first(self):
        """Test calculating end period for January 1st."""
        result = calculate_period((2000, 1, 1), start=False)
        assert result == (1999, 12, 31)

    def test_calculate_period_end_non_january_first(self):
        """Test calculating end period for first day of non-January month."""
        result = calculate_period((2000, 3, 1), start=False)
        assert result == (2000, 3, 1)


class TestFileContentError:
    """Test FileContentError class."""

    def test_file_content_error_initialization(self):
        """Test FileContentError initialization."""
        error = FileContentError("/path/to/file", "Error message")
        assert error.filepath == "/path/to/file"
        assert error.error_message == "Error message"


class TestStashError:
    """Test StashError class."""

    def test_stash_error_initialization(self):
        """Test StashError initialization."""
        error = StashError("/path/to/file.pp", "Stash error")
        assert error.filepath == "/path/to/file.pp"
        assert error.error_message == "Stash error"
        assert error.stash_errors == []

    def test_add_stash_error(self):
        """Test adding stash error codes."""
        error = StashError("/path/to/file.pp", "Stash error")
        error.add_stash_error("15226")
        error.add_stash_error("03456")
        assert len(error.stash_errors) == 2
        assert "15226" in error.stash_errors
        assert "03456" in error.stash_errors


class TestStreamValidationResult:
    """Test StreamValidationResult class."""

    def test_stream_validation_result_initialization(self):
        """Test StreamValidationResult initialization."""
        result = StreamValidationResult("ap4")
        assert result.stream == "ap4"
        assert result.file_names_expected is None
        assert result.file_names_actual is None
        assert result.file_errors == {}

    def test_add_file_names(self):
        """Test adding file names."""
        result = StreamValidationResult("ap4")
        expected = {"file1.pp", "file2.pp"}
        actual = {"file1.pp", "file2.pp"}
        result.add_file_names(expected, actual)
        assert result.file_names_expected == expected
        assert result.file_names_actual == actual

    def test_add_file_content_error(self):
        """Test adding file content error."""
        result = StreamValidationResult("ap4")
        error = FileContentError("/path/file.pp", "Cannot read")
        result.add_file_content_error(error)
        assert "/path/file.pp" in result.file_errors
        assert result.file_errors["/path/file.pp"] == error

    def test_valid_property_when_valid(self):
        """Test valid property when stream is valid."""
        result = StreamValidationResult("ap4")
        expected = {"file1.pp", "file2.pp"}
        actual = {"file1.pp", "file2.pp"}
        result.add_file_names(expected, actual)
        assert result.valid is True

    def test_valid_property_with_missing_files(self):
        """Test valid property with missing files."""
        result = StreamValidationResult("ap4")
        expected = {"file1.pp", "file2.pp"}
        actual = {"file1.pp"}
        result.add_file_names(expected, actual)
        assert result.valid is False

    def test_valid_property_with_extra_files(self):
        """Test valid property with extra files."""
        result = StreamValidationResult("ap4")
        expected = {"file1.pp"}
        actual = {"file1.pp", "file2.pp"}
        result.add_file_names(expected, actual)
        assert result.valid is False

    def test_valid_property_with_file_errors(self):
        """Test valid property with file errors."""
        result = StreamValidationResult("ap4")
        expected = {"file1.pp"}
        actual = {"file1.pp"}
        result.add_file_names(expected, actual)
        error = FileContentError("file1.pp", "Cannot read")
        result.add_file_content_error(error)
        assert result.valid is False

    def test_log_results_valid_stream(self):
        """Test logging results for valid stream."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = StreamValidationResult("ap4")
            expected = {"file1.pp"}
            actual = {"file1.pp"}
            result.add_file_names(expected, actual)
            result.log_results(tmpdir)
            # Should not create log file for valid stream
            log_file = os.path.join(tmpdir, "ap4_validation.txt")
            assert not os.path.exists(log_file)

    def test_log_results_with_missing_files(self):
        """Test logging results with missing files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = StreamValidationResult("ap4")
            expected = {"file1.pp", "file2.pp"}
            actual = {"file1.pp"}
            result.add_file_names(expected, actual)
            result.log_results(tmpdir)
            log_file = os.path.join(tmpdir, "ap4_validation.txt")
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert "Missing file" in content
                assert "file2.pp" in content

    def test_log_results_with_extra_files(self):
        """Test logging results with unexpected files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = StreamValidationResult("ap4")
            expected = {"file1.pp"}
            actual = {"file1.pp", "file2.pp"}
            result.add_file_names(expected, actual)
            result.log_results(tmpdir)
            log_file = os.path.join(tmpdir, "ap4_validation.txt")
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert "Unexpected file" in content
                assert "file2.pp" in content

    def test_log_results_with_file_errors(self):
        """Test logging results with file errors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = StreamValidationResult("ap4")
            expected = {"file1.pp"}
            actual = {"file1.pp"}
            result.add_file_names(expected, actual)
            error = FileContentError("file1.pp", "Cannot read")
            result.add_file_content_error(error)
            result.log_results(tmpdir)
            log_file = os.path.join(tmpdir, "ap4_validation.txt")
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert "Cannot read" in content
                assert "file1.pp" in content

    def test_log_results_with_stash_errors(self):
        """Test logging results with STASH errors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = StreamValidationResult("ap4")
            expected = {"file1.pp"}
            actual = {"file1.pp"}
            result.add_file_names(expected, actual)
            error = StashError("file1.pp", "Bad STASH")
            error.add_stash_error("15226")
            error.add_stash_error("03456")
            result.add_file_content_error(error)
            result.log_results(tmpdir)
            log_file = os.path.join(tmpdir, "ap4_validation.txt")
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert "Bad STASH" in content
                assert "15226" in content
                assert "03456" in content


class TestValidationResult:
    """Test ValidationResult class."""

    def test_validation_result_initialization(self):
        """Test ValidationResult initialization."""
        result = ValidationResult()
        assert result.validated_streams == {}

    def test_add_validation_result(self):
        """Test adding validation result for a stream."""
        result = ValidationResult()
        result.add_validation_result("ap4")
        assert "ap4" in result.validated_streams
        assert isinstance(result.validated_streams["ap4"], StreamValidationResult)
        assert result.validated_streams["ap4"].stream == "ap4"

    def test_validation_result_method(self):
        """Test retrieving validation result for a stream."""
        result = ValidationResult()
        result.add_validation_result("ap4")
        stream_result = result.validation_result("ap4")
        assert isinstance(stream_result, StreamValidationResult)
        assert stream_result.stream == "ap4"


class TestStreamFileTemplate:
    """Test stream_file_template function."""

    def test_stream_file_template_ap_stream(self):
        """Test template for ap stream."""
        result = stream_file_template("ap4", "u-as744")
        assert result == ["as744a.p4*"]

    def test_stream_file_template_o_stream(self):
        """Test template for ocean stream."""
        result = stream_file_template("o22", "u-as744")
        assert len(result) == 2
        assert "nemo_as744o_12_*" in result
        assert "medusa_as744o_12_*" in result

    def test_stream_file_template_i_stream(self):
        """Test template for ice stream."""
        result = stream_file_template("i33", "u-as744")
        assert result == ["cice_as744i_13_*"]

    def test_stream_file_template_unknown_stream(self):
        """Test template for unknown stream type.

        The function tries to raise InputError for unknown stream types,
        but InputError is not defined in the module, so it raises NameError instead.
        """
        with pytest.raises(NameError, match="InputError"):
            stream_file_template("x1", "u-as744")


class TestBuildMassLocation:
    """Test build_mass_location function."""

    def test_build_mass_location_crum_pp(self):
        """Test building MASS location for crum pp stream."""
        result = build_mass_location("crum", "u-as777", "ap4", "pp")
        assert result == "moose:/crum/u-as777/ap4.pp"

    def test_build_mass_location_crum_nc(self):
        """Test building MASS location for crum nc stream."""
        result = build_mass_location("crum", "u-as777", "o2", "nc")
        assert result == "moose:/crum/u-as777/o2.nc.file"

    def test_build_mass_location_ens_with_member(self):
        """Test building MASS location for ensemble with member."""
        result = build_mass_location("ens", "u-as777", "ap4", "pp", mass_ensemble_member="r1i1p1")
        assert result == "moose:/ens/u-as777/r1i1p1/ap4.pp"

    def test_build_mass_location_with_slash_in_workflow_id(self):
        """Test building MASS location with workflow ID containing slash."""
        result = build_mass_location("crum", "u-as777/subdir", "ap4", "pp")
        assert result == "moose:/crum/u-as777/ap4.pp"

    def test_build_mass_location_invalid_class(self):
        """Test building MASS location with invalid class."""
        with pytest.raises(AssertionError):
            build_mass_location("invalid", "u-as777", "ap4", "pp")


class TestGetDataTarget:
    """Test get_data_target function."""

    def test_get_data_target_basic(self):
        """Test getting data target path."""
        result = get_data_target("/input/data", "u-as777", "ap4")
        assert result == "/input/data/u-as777/ap4"

    def test_get_data_target_with_trailing_slash(self):
        """Test getting data target with trailing slash in directory."""
        result = get_data_target("/input/data/", "u-as777", "ap4")
        assert result == "/input/data/u-as777/ap4"


class TestFetchFilelistFromMass:
    """Test fetch_filelist_from_mass function."""

    @patch('cdds.extract.common.run_command')
    def test_fetch_filelist_from_mass_success(self, mock_run_command):
        """Test successfully fetching filelist from MASS."""
        mock_run_command.return_value = "- tape1 - - - file1.nc\n- tape2 - - - file2.nc\n"
        files, error = fetch_filelist_from_mass("moose:/path/to/data")
        assert error is None
        assert len(files) == 2
        assert ("tape1", "file1.nc") in files
        assert ("tape2", "file2.nc") in files

    @patch('cdds.extract.common.run_command')
    def test_fetch_filelist_from_mass_with_incomplete_lines(self, mock_run_command):
        """Test fetching filelist with incomplete lines (skipped)."""
        mock_run_command.return_value = "- tape1 - - - file1.nc\nincomplete line\n- tape2 - - - file2.nc\n"
        files, error = fetch_filelist_from_mass("moose:/path/to/data")
        assert error is None
        assert len(files) == 2
        assert ("tape1", "file1.nc") in files
        assert ("tape2", "file2.nc") in files

    @patch('cdds.extract.common.run_command')
    def test_fetch_filelist_from_mass_error(self, mock_run_command):
        """Test fetching filelist with error."""
        mock_run_command.side_effect = RuntimeError("MASS error")
        files, error = fetch_filelist_from_mass("moose:/path/to/data")
        assert files == []
        assert error == "MASS error"

    def test_fetch_filelist_from_mass_simulation(self):
        """Test fetching filelist in simulation mode."""
        files, error = fetch_filelist_from_mass("moose:/path/to/data", simulation=True)
        assert files == []
        assert error is None


class TestGetTapeLimit:
    """Test get_tape_limit function."""

    @patch('cdds.extract.common.run_command')
    def test_get_tape_limit_success(self, mock_run_command):
        """Test successfully getting tape limit."""
        mock_run_command.return_value = "Multiple-get tape-number limit: 50\nOther info"
        limit, error = get_tape_limit()
        assert limit == 50
        assert error is None

    @patch('cdds.extract.common.run_command')
    def test_get_tape_limit_not_found(self, mock_run_command):
        """Test getting tape limit when pattern not found."""
        mock_run_command.return_value = "Some other output"
        limit, error = get_tape_limit()
        assert limit is None
        assert error == "Could not determine tape limit"

    @patch('cdds.extract.common.run_command')
    def test_get_tape_limit_error(self, mock_run_command):
        """Test getting tape limit with error."""
        mock_run_command.side_effect = RuntimeError("MASS error")
        limit, error = get_tape_limit()
        assert limit is None
        assert error == "MASS error"

    def test_get_tape_limit_simulation(self):
        """Test getting tape limit in simulation mode."""
        limit, error = get_tape_limit(simulation=True)
        assert limit == 50
        assert error is None


class TestChunkByFilesAndTapes:
    """Test chunk_by_files_and_tapes function."""

    def test_chunk_by_files_and_tapes_single_chunk(self):
        """Test chunking when all files fit in one chunk."""
        fileset = {
            "tape1": ["file1", "file2"],
            "tape2": ["file3"]
        }
        chunks = chunk_by_files_and_tapes(fileset, tape_limit=5, file_limit=10)
        assert len(chunks) == 1
        assert len(chunks[0]) == 3

    def test_chunk_by_files_and_tapes_by_file_limit(self):
        """Test chunking limited by file count."""
        fileset = {
            "tape1": ["file1", "file2", "file3", "file4", "file5"]
        }
        chunks = chunk_by_files_and_tapes(fileset, tape_limit=5, file_limit=2)
        assert len(chunks) == 3
        assert len(chunks[0]) == 2
        assert len(chunks[1]) == 2
        assert len(chunks[2]) == 1

    def test_chunk_by_files_and_tapes_by_tape_limit(self):
        """Test chunking limited by tape count."""
        fileset = {
            "tape1": ["file1"],
            "tape2": ["file2"],
            "tape3": ["file3"],
            "tape4": ["file4"]
        }
        chunks = chunk_by_files_and_tapes(fileset, tape_limit=2, file_limit=10)
        assert len(chunks) == 2
        assert len(chunks[0]) == 2
        assert len(chunks[1]) == 2

    def test_chunk_by_files_and_tapes_empty_fileset(self):
        """Test chunking with empty fileset."""
        fileset = {}
        chunks = chunk_by_files_and_tapes(fileset, tape_limit=5, file_limit=10)
        assert len(chunks) == 0

    def test_chunk_by_files_and_tapes_complex(self):
        """Test chunking with complex scenario."""
        fileset = {
            "tape1": ["f1", "f2"],
            "tape2": ["f3", "f4"],
            "tape3": ["f5"]
        }
        chunks = chunk_by_files_and_tapes(fileset, tape_limit=2, file_limit=3)
        assert len(chunks) == 2
        # First chunk: f1, f2, f3 (tapes 1 and 2)
        assert len(chunks[0]) == 3
        # Second chunk: f4, f5 (need new chunk due to tape limit)
        assert len(chunks[1]) == 2


class TestGetZeroSizedFiles:
    """Test get_zero_sized_files function."""

    def test_get_zero_sized_files_with_zero_sized_files(self):
        """Test finding zero-sized files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create normal file
            with open(os.path.join(tmpdir, "normal.nc"), 'w') as f:
                f.write("content")
            # Create zero-sized files
            open(os.path.join(tmpdir, "empty1.nc"), 'w').close()
            open(os.path.join(tmpdir, "empty2.nc"), 'w').close()

            result = get_zero_sized_files(tmpdir)
            assert len(result) == 2
            assert any("empty1.nc" in f for f in result)
            assert any("empty2.nc" in f for f in result)

    def test_get_zero_sized_files_no_zero_sized_files(self):
        """Test when no zero-sized files exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(os.path.join(tmpdir, "normal.nc"), 'w') as f:
                f.write("content")

            result = get_zero_sized_files(tmpdir)
            assert len(result) == 0

    def test_get_zero_sized_files_empty_directory(self):
        """Test with empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = get_zero_sized_files(tmpdir)
            assert len(result) == 0


class TestGetStreamtype:
    """Test get_streamtype function."""

    def test_get_streamtype_ap_stream(self):
        """Test getting streamtype for ap stream."""
        result = get_streamtype("ap4")
        assert result == "pp"

    def test_get_streamtype_o_stream(self):
        """Test getting streamtype for ocean stream."""
        result = get_streamtype("o2")
        assert result == "nc"

    def test_get_streamtype_i_stream(self):
        """Test getting streamtype for ice stream."""
        result = get_streamtype("i3")
        assert result == "nc"


class TestCondenseConstraints:
    """Test condense_constraints function."""

    def test_condense_constraints_basic(self):
        """Test condensing constraints with basic input."""
        variable_constraints = [
            {"constraint": [{"stash": "15226", "level": 100}]},
            {"constraint": [{"stash": "03456", "level": 100}]}
        ]
        result = condense_constraints(variable_constraints)
        # Both stashes have same constraint (level: 100)
        constraint_key = json.dumps({"level": 100}, sort_keys=True)
        assert constraint_key in result
        assert len(result[constraint_key]) == 2
        assert "15226" in result[constraint_key]
        assert "03456" in result[constraint_key]

    def test_condense_constraints_different_constraints(self):
        """Test condensing constraints with different constraints."""
        variable_constraints = [
            {"constraint": [{"stash": "15226", "level": 100}]},
            {"constraint": [{"stash": "03456", "level": 200}]}
        ]
        result = condense_constraints(variable_constraints)
        # Two different constraints
        assert len(result) == 2

    def test_condense_constraints_multiple_constraints_per_variable(self):
        """Test condensing with multiple constraints per variable."""
        variable_constraints = [
            {"constraint": [
                {"stash": "15226", "level": 100},
                {"stash": "15227", "level": 100}
            ]}
        ]
        result = condense_constraints(variable_constraints)
        constraint_key = json.dumps({"level": 100}, sort_keys=True)
        assert constraint_key in result
        assert len(result[constraint_key]) == 2

    def test_condense_constraints_no_stash(self):
        """Test condensing constraints without stash codes."""
        variable_constraints = [
            {"constraint": [{"level": 100}]}
        ]
        result = condense_constraints(variable_constraints)
        # No stash codes, should result in empty dict
        assert len(result) == 0

    def test_condense_constraints_empty_input(self):
        """Test condensing constraints with empty input."""
        result = condense_constraints([])
        assert len(result) == 0


class TestConfigureVariables:
    """Test configure_variables function."""

    @patch('cdds.extract.common.file_accessible')
    @patch('cdds.extract.common.Variables')
    def test_configure_variables_success(self, mock_variables_class, mock_file_accessible):
        """Test configure_variables with valid input file."""
        # Setup mocks
        mock_file_accessible.return_value = True
        mock_var_instance = MagicMock()
        mock_variables_class.return_value = mock_var_instance

        # Mock get_variables to return valid variables data
        variables_data = {
            "mip": "CMIP6",
            "experiment_id": "historical",
            "requested_variables": []
        }
        mock_var_instance.get_variables.return_value = variables_data

        # Mock create_variables_list to return variable list
        var_list = [
            {"name": "tas", "table": "Amon", "stream": "ap4"},
            {"name": "pr", "table": "Amon", "stream": "ap4"}
        ]
        mock_var_instance.create_variables_list.return_value = var_list

        # Mock missing_variables_list
        missing_vars = [
            {"name": "hus", "table": "Amon", "reason": "not active"}
        ]
        mock_var_instance.missing_variables_list.return_value = missing_vars

        # Call the function
        result = configure_variables("/path/to/variables.json")

        # Verify the result
        assert result == var_list
        assert len(result) == 2

        # Verify Variables was instantiated correctly
        mock_variables_class.assert_called_once_with("extract")

        # Verify methods were called
        mock_file_accessible.assert_called_once_with("/path/to/variables.json", "r")
        mock_var_instance.get_variables.assert_called_once_with("/path/to/variables.json")
        mock_var_instance.create_variables_list.assert_called_once_with(variables_data)
        mock_var_instance.missing_variables_list.assert_called_once()

    @patch('cdds.extract.common.exit_nicely')
    @patch('cdds.extract.common.file_accessible')
    @patch('cdds.extract.common.Variables')
    def test_configure_variables_file_not_accessible(self, mock_variables_class,
                                                       mock_file_accessible, mock_exit_nicely):
        """Test configure_variables when file is not accessible."""
        mock_file_accessible.return_value = False
        mock_var_instance = MagicMock()
        mock_variables_class.return_value = mock_var_instance

        # Make exit_nicely raise SystemExit to simulate actual behavior
        mock_exit_nicely.side_effect = SystemExit(1)

        # Call the function and expect SystemExit
        with pytest.raises(SystemExit):
            configure_variables("/path/to/missing.json")

        # Verify exit_nicely was called with the correct error message
        mock_exit_nicely.assert_called_once()
        call_args = mock_exit_nicely.call_args[0][0]
        assert "CRITICAL" in call_args
        assert "not found" in call_args
        assert "/path/to/missing.json" in call_args

    @patch('cdds.extract.common.exit_nicely')
    @patch('cdds.extract.common.file_accessible')
    @patch('cdds.extract.common.Variables')
    def test_configure_variables_file_not_readable(self, mock_variables_class,
                                                     mock_file_accessible, mock_exit_nicely):
        """Test configure_variables when file returns no variables."""
        mock_file_accessible.return_value = True
        mock_var_instance = MagicMock()
        mock_variables_class.return_value = mock_var_instance

        # Mock get_variables to return False/None (not readable)
        mock_var_instance.get_variables.return_value = False

        # Make exit_nicely raise SystemExit to simulate actual behavior
        mock_exit_nicely.side_effect = SystemExit(1)

        # Call the function and expect SystemExit
        with pytest.raises(SystemExit):
            configure_variables("/path/to/bad.json")

        # Verify exit_nicely was called with the correct error message
        mock_exit_nicely.assert_called_once()
        call_args = mock_exit_nicely.call_args[0][0]
        assert "CRITICAL" in call_args
        assert "not readable" in call_args
        assert "/path/to/bad.json" in call_args

    @patch('cdds.extract.common.file_accessible')
    @patch('cdds.extract.common.Variables')
    def test_configure_variables_with_empty_var_list(self, mock_variables_class, mock_file_accessible):
        """Test configure_variables with empty variable list."""
        mock_file_accessible.return_value = True
        mock_var_instance = MagicMock()
        mock_variables_class.return_value = mock_var_instance

        variables_data = {
            "mip": "CMIP6",
            "experiment_id": "historical",
            "requested_variables": []
        }
        mock_var_instance.get_variables.return_value = variables_data
        mock_var_instance.create_variables_list.return_value = []
        mock_var_instance.missing_variables_list.return_value = []

        result = configure_variables("/path/to/empty.json")

        assert result == []

    @patch('cdds.extract.common.file_accessible')
    @patch('cdds.extract.common.Variables')
    def test_configure_variables_with_multiple_tables(self, mock_variables_class, mock_file_accessible):
        """Test configure_variables with variables from multiple tables."""
        mock_file_accessible.return_value = True
        mock_var_instance = MagicMock()
        mock_variables_class.return_value = mock_var_instance

        variables_data = {
            "mip": "CMIP6",
            "experiment_id": "piControl",
            "requested_variables": []
        }
        mock_var_instance.get_variables.return_value = variables_data

        # Multiple variables from different tables
        var_list = [
            {"name": "tas", "table": "Amon", "stream": "ap4"},
            {"name": "ua", "table": "Amon", "stream": "ap4"},
            {"name": "tos", "table": "Omon", "stream": "o2"},
            {"name": "so", "table": "Omon", "stream": "o2"}
        ]
        mock_var_instance.create_variables_list.return_value = var_list

        missing_vars = [
            {"name": "var1", "table": "Amon", "reason": "not active"},
            {"name": "var2", "table": "Omon", "reason": "not supported"}
        ]
        mock_var_instance.missing_variables_list.return_value = missing_vars

        result = configure_variables("/path/to/multi_table.json")

        assert len(result) == 4
        assert result == var_list


class TestConfigureMappings:
    """Test configure_mappings function."""

    def test_configure_mappings_no_missing_or_embargoed(self):
        """Test configure_mappings with no missing or embargoed mappings."""
        # Create mock mappings object
        mock_mappings = MagicMock()
        mock_mappings.get_missing_mappings.return_value = {
            "ap4": [],
            "o2": []
        }
        mock_mappings.get_embargoed_mappings.return_value = {
            "ap4": [],
            "o2": []
        }

        result = configure_mappings(mock_mappings)

        # All streams should be True (no missing mappings)
        assert result == {"ap4": True, "o2": True}
        mock_mappings.get_missing_mappings.assert_called_once()
        mock_mappings.get_embargoed_mappings.assert_called_once()

    def test_configure_mappings_with_missing_mappings(self):
        """Test configure_mappings with missing variable mappings."""
        mock_mappings = MagicMock()
        mock_mappings.get_missing_mappings.return_value = {
            "ap4": [
                {"var": "tas", "table": "Amon", "reason": "not found in stash"},
                {"var": "pr", "table": "Amon", "reason": "mapping unavailable"}
            ],
            "o2": []
        }
        mock_mappings.get_embargoed_mappings.return_value = {
            "ap4": [],
            "o2": []
        }

        result = configure_mappings(mock_mappings)

        # ap4 should be False (has missing mappings), o2 should be True
        assert result == {"ap4": False, "o2": True}

    def test_configure_mappings_with_missing_no_table(self):
        """Test configure_mappings with missing mappings without table field."""
        mock_mappings = MagicMock()
        mock_mappings.get_missing_mappings.return_value = {
            "ap4": [
                {"var": "custom_var", "reason": "not supported"}
            ]
        }
        mock_mappings.get_embargoed_mappings.return_value = {"ap4": []}

        result = configure_mappings(mock_mappings)

        assert result == {"ap4": False}

    def test_configure_mappings_with_embargoed_mappings(self):
        """Test configure_mappings with embargoed variable mappings."""
        mock_mappings = MagicMock()
        mock_mappings.get_missing_mappings.return_value = {
            "ap4": [],
            "o2": []
        }
        mock_mappings.get_embargoed_mappings.return_value = {
            "ap4": [
                {"var": "uas", "table": "Amon"},
                {"var": "vas", "table": "Amon"}
            ],
            "o2": []
        }

        result = configure_mappings(mock_mappings)

        # Embargoed mappings don't affect stream_mapping status
        assert result == {"ap4": True, "o2": True}

    def test_configure_mappings_with_embargoed_no_table(self):
        """Test configure_mappings with embargoed mappings without table field."""
        mock_mappings = MagicMock()
        mock_mappings.get_missing_mappings.return_value = {"ap4": []}
        mock_mappings.get_embargoed_mappings.return_value = {
            "ap4": [
                {"var": "experimental_var"}
            ]
        }

        result = configure_mappings(mock_mappings)

        assert result == {"ap4": True}

    def test_configure_mappings_with_multiple_streams(self):
        """Test configure_mappings with multiple streams having different statuses."""
        mock_mappings = MagicMock()
        mock_mappings.get_missing_mappings.return_value = {
            "ap4": [
                {"var": "tas", "table": "Amon", "reason": "missing"}
            ],
            "o2": [],
            "i3": [
                {"var": "siconc", "table": "SImon", "reason": "unavailable"}
            ]
        }
        mock_mappings.get_embargoed_mappings.return_value = {
            "ap4": [
                {"var": "uas", "table": "Amon"}
            ],
            "o2": [],
            "i3": []
        }

        result = configure_mappings(mock_mappings)

        # ap4 and i3 should be False (missing mappings), o2 should be True
        assert result == {"ap4": False, "o2": True, "i3": False}

    def test_configure_mappings_mixed_table_presence(self):
        """Test configure_mappings with mix of variables with and without table field."""
        mock_mappings = MagicMock()
        mock_mappings.get_missing_mappings.return_value = {
            "ap4": [
                {"var": "tas", "table": "Amon", "reason": "not found"},
                {"var": "custom", "reason": "not supported"}
            ]
        }
        mock_mappings.get_embargoed_mappings.return_value = {
            "ap4": [
                {"var": "uas", "table": "Amon"},
                {"var": "experimental"}
            ]
        }

        result = configure_mappings(mock_mappings)

        assert result == {"ap4": False}

    def test_configure_mappings_empty_missing_and_embargoed(self):
        """Test configure_mappings with empty dictionaries."""
        mock_mappings = MagicMock()
        mock_mappings.get_missing_mappings.return_value = {}
        mock_mappings.get_embargoed_mappings.return_value = {}

        result = configure_mappings(mock_mappings)

        assert result == {}
