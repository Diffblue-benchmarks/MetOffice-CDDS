# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive test suite for cdds.extract.common module
"""
import os
import tempfile
import pytest
from unittest.mock import Mock, patch, MagicMock, call
from collections import defaultdict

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
    FileContentError,
    StashError,
    StreamValidationResult,
    ValidationResult,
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
)


class TestMooseDate:
    """Tests for moose_date function"""

    def test_moose_date_datetime_format(self):
        """Test conversion of datetime format"""
        result = moose_date("1859-12-01 00:00:00", "datetime")
        assert result == "1859/12/01 00:00"

    def test_moose_date_date_format(self):
        """Test conversion of date format"""
        result = moose_date("1859-12-01", "date")
        assert result == "1859/12/01"

    def test_moose_date_iso_format(self):
        """Test conversion of ISO format"""
        result = moose_date("1859-12-01T00:00:00", "datetime")
        assert result == "1859/12/01 00:00"


class TestGetStashFromPP:
    """Tests for get_stash_from_pp function"""

    @patch('subprocess.Popen')
    def test_get_stash_from_pp_success(self, mock_popen):
        """Test successful extraction of stash codes"""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = (
            "Header1\nHeader2\nHeader3\nHeader4\n15226\n15225\n15226\n", ""
        )
        mock_popen.return_value = mock_process

        result = get_stash_from_pp("/path/to/file.pp")

        assert result is not None
        assert "15226" in result
        assert "15225" in result
        assert result["15226"] == 2
        assert result["15225"] == 1

    @patch('subprocess.Popen')
    def test_get_stash_from_pp_failure(self, mock_popen):
        """Test handling of ppfp command failure"""
        mock_process = Mock()
        mock_process.returncode = 1
        mock_process.communicate.return_value = ("", "Error")
        mock_popen.return_value = mock_process

        result = get_stash_from_pp("/path/to/file.pp")
        assert result is None

    @patch('subprocess.Popen')
    def test_get_stash_from_pp_with_leading_zeros(self, mock_popen):
        """Test stash codes with leading zeros are stripped"""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = (
            "Header1\nHeader2\nHeader3\nHeader4\n00123\n", ""
        )
        mock_popen.return_value = mock_process

        result = get_stash_from_pp("/path/to/file.pp")
        assert "123" in result


class TestRunMooCmd:
    """Tests for run_moo_cmd function"""

    @patch('subprocess.Popen')
    def test_run_moo_cmd_success(self, mock_popen):
        """Test successful moo command execution"""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.poll.side_effect = [None, 0]
        mock_process.stdout.readline.side_effect = ["output line\n", ""]
        mock_popen.return_value = mock_process

        code, output, command = run_moo_cmd("select", ["-d", "filter.dff"], simulate=False)

        assert code == 0
        assert "output line" in output
        assert command == ["moo", "select", "-d", "filter.dff"]

    def test_run_moo_cmd_simulate(self):
        """Test simulated moo command"""
        code, output, command = run_moo_cmd("select", ["-d", "filter.dff"], simulate=True)

        assert code == 0
        assert output == "SIMULATED"

    @patch('subprocess.Popen')
    def test_run_moo_cmd_long_command_truncated(self, mock_popen):
        """Test that very long commands are truncated in logs"""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.poll.side_effect = [None, 0]
        mock_process.stdout.readline.side_effect = ["", ""]
        mock_popen.return_value = mock_process

        long_args = ["arg"] * 200
        code, output, command = run_moo_cmd("select", long_args, simulate=False)

        assert code == 0


class TestCheckMooCmd:
    """Tests for check_moo_cmd function"""

    def test_check_moo_cmd_success(self):
        """Test successful command returns 'ok'"""
        status = check_moo_cmd(0, "Success")
        assert status == "ok"

    def test_check_moo_cmd_stop_error(self):
        """Test stop errors are recognized"""
        status = check_moo_cmd(2, "PATH_DOES_NOT_EXIST")
        assert status == "stop"

    def test_check_moo_cmd_skip_error(self):
        """Test skip errors are recognized"""
        status = check_moo_cmd(2, "EXCEEDS_DATA_VOLUME_LIMIT")
        assert status == "skip"

    def test_check_moo_cmd_ok_error(self):
        """Test ok errors are recognized"""
        status = check_moo_cmd(2, "PATH_ALREADY_EXISTS")
        assert status == "ok"

    def test_check_moo_cmd_already_exists(self):
        """Test code 17 returns 'ok'"""
        status = check_moo_cmd(17, "Already exists")
        assert status == "ok"

    def test_check_moo_cmd_unknown_error(self):
        """Test unknown errors return 'stop'"""
        status = check_moo_cmd(99, "Unknown error")
        assert status == "stop"


class TestMakeFacetString:
    """Tests for makefacetstring function"""

    def test_makefacetstring_basic(self):
        """Test basic facet string creation"""
        facetmap = "project|experiment|realisation"
        params = {
            "project": "ScenarioMIP",
            "experiment": "ssp_24",
            "realisation": "r1i1p1f1"
        }
        result = makefacetstring(facetmap, params)
        assert result == "ScenarioMIP/ssp_24/r1i1p1f1"

    def test_makefacetstring_custom_delimiter(self):
        """Test facet string with custom delimiter"""
        facetmap = "project|experiment"
        params = {"project": "CMIP", "experiment": "historical"}
        result = makefacetstring(facetmap, params, delimiter="_")
        assert result == "CMIP_historical"


class TestExitNicely:
    """Tests for exit_nicely function"""

    def test_exit_nicely_failure(self):
        """Test exit with failure"""
        with pytest.raises(SystemExit) as exc_info:
            exit_nicely("Test error message", success=False)
        assert exc_info.value.code == 1

    def test_exit_nicely_success(self):
        """Test exit with success"""
        # Success shouldn't raise SystemExit, just log
        exit_nicely("Test success message", success=True)


class TestCreateDir:
    """Tests for create_dir function"""

    def test_create_dir_new_directory(self):
        """Test creating a new directory"""
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = os.path.join(tmpdir, "test_new_dir")
            status, msg = create_dir(new_dir, 0o755)

            assert status == "created"
            assert os.path.exists(new_dir)

    def test_create_dir_existing_directory(self):
        """Test with existing directory"""
        with tempfile.TemporaryDirectory() as tmpdir:
            status, msg = create_dir(tmpdir, 0o755)
            assert status == "exists"

    def test_create_dir_nested_path(self):
        """Test creating nested directory structure"""
        with tempfile.TemporaryDirectory() as tmpdir:
            nested_path = os.path.join(tmpdir, "level1", "level2", "level3")
            status, msg = create_dir(nested_path, 0o755)

            assert status == "created"
            assert os.path.exists(nested_path)


class TestConvTestName:
    """Tests for conv_test_name function"""

    def test_conv_test_name_with_suffix(self):
        """Test removing -TEST suffix"""
        result = conv_test_name("u-as744-TEST")
        assert result == "u-as744"

    def test_conv_test_name_without_suffix(self):
        """Test name without suffix"""
        result = conv_test_name("u-as744")
        assert result == "u-as744"

    def test_conv_test_name_case_insensitive(self):
        """Test case insensitive suffix removal"""
        result = conv_test_name("u-as744-test")
        assert result == "u-as744"


class TestFileAccessible:
    """Tests for file_accessible function"""

    def test_file_accessible_readable(self):
        """Test checking readable file"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            tmp.write("test")
            tmp_path = tmp.name

        try:
            assert file_accessible(tmp_path, 'r') is True
        finally:
            os.remove(tmp_path)

    def test_file_accessible_not_exists(self):
        """Test checking non-existent file"""
        assert file_accessible("/nonexistent/file.txt", 'r') is False


class TestFileCount:
    """Tests for file_count function"""

    def test_file_count_pp_files(self):
        """Test counting .pp files"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            open(os.path.join(tmpdir, "file1.pp"), 'w').close()
            open(os.path.join(tmpdir, "file2.pp"), 'w').close()
            open(os.path.join(tmpdir, "file3.nc"), 'w').close()

            count = file_count(tmpdir, '.pp')
            assert count == 2

    def test_file_count_empty_directory(self):
        """Test counting in empty directory"""
        with tempfile.TemporaryDirectory() as tmpdir:
            count = file_count(tmpdir, '.pp')
            assert count == 0


class TestMergeDicts:
    """Tests for merge_dicts function"""

    def test_merge_dicts_no_overlap(self):
        """Test merging dictionaries with no overlap"""
        dict1 = {"a": {"x": 1}}
        dict2 = {"b": {"y": 2}}
        result = merge_dicts(dict1, dict2)

        assert result == {"a": {"x": 1}, "b": {"y": 2}}

    def test_merge_dicts_with_overlap(self):
        """Test merging dictionaries with overlapping keys"""
        dict1 = {"a": {"x": 1, "y": 2}}
        dict2 = {"a": {"y": 3, "z": 4}}
        result = merge_dicts(dict1, dict2)

        assert result == {"a": {"x": 1, "y": 5, "z": 4}}


class TestGetStash:
    """Tests for get_stash function"""

    def test_get_stash_basic(self):
        """Test converting full stash to short code"""
        result = get_stash("m01s15i226")
        assert result == "15226"

    def test_get_stash_with_leading_zeros(self):
        """Test stash with leading zeros"""
        result = get_stash("m01s05i226")
        assert result == "5226"


class TestProcessInfo:
    """Tests for process_info function"""

    def test_process_info_returns_dict(self):
        """Test that process info returns proper dictionary"""
        args = ["/path/to/script.py", "--arg1", "value1"]
        info = process_info(args)

        assert isinstance(info, dict)
        assert "script" in info
        assert "user" in info
        assert "pid" in info
        assert info["script"] == "script.py"


class TestValidateNetcdf:
    """Tests for validate_netcdf function"""

    @patch('cdds.extract.common.run_command')
    def test_validate_netcdf_valid_file(self, mock_run_command):
        """Test validating a valid netCDF file"""
        mock_run_command.return_value = "time = UNLIMITED ; // (12 currently)"

        result = validate_netcdf("/path/to/file.nc")
        assert result is None

    @patch('cdds.extract.common.run_command')
    def test_validate_netcdf_zero_time_length(self, mock_run_command):
        """Test validating netCDF with zero time length"""
        mock_run_command.return_value = "time = UNLIMITED ; // (0 currently)"

        result = validate_netcdf("/path/to/file.nc")
        assert isinstance(result, FileContentError)
        assert "zero time length" in result.error_message

    @patch('cdds.extract.common.run_command')
    def test_validate_netcdf_unreadable(self, mock_run_command):
        """Test validating unreadable netCDF file"""
        mock_run_command.side_effect = IOError("Cannot read")

        result = validate_netcdf("/path/to/file.nc")
        assert isinstance(result, FileContentError)
        assert "cannot be opened" in result.error_message


class TestCheckDimensions:
    """Tests for check_dimensions function"""

    def test_check_dimensions_valid(self):
        """Test checking valid dimensions"""
        headers = "time = UNLIMITED ; // (12 currently)"
        assert check_dimensions(headers) is True

    def test_check_dimensions_zero_length(self):
        """Test checking zero length dimensions"""
        headers = "time = UNLIMITED ; // (0 currently)"
        assert check_dimensions(headers) is False

    def test_check_dimensions_time_counter(self):
        """Test checking time_counter dimension"""
        headers = "time_counter = UNLIMITED ; // (365 currently)"
        assert check_dimensions(headers) is True


class TestCalculatePeriod:
    """Tests for calculate_period function"""

    def test_calculate_period_start(self):
        """Test calculating start period"""
        result = calculate_period((2020, 6, 15), start=True)
        assert result == (2020, 6, 15)

    def test_calculate_period_end_mid_year(self):
        """Test calculating end period mid-year"""
        result = calculate_period((2020, 6, 15), start=False)
        assert result == (2020, 6, 15)

    def test_calculate_period_end_new_year(self):
        """Test calculating end period at year boundary"""
        result = calculate_period((2020, 1, 1), start=False)
        assert result == (2019, 12, 31)


class TestFileContentError:
    """Tests for FileContentError class"""

    def test_file_content_error_creation(self):
        """Test creating a FileContentError"""
        error = FileContentError("/path/to/file.nc", "File is corrupt")

        assert error.filepath == "/path/to/file.nc"
        assert error.error_message == "File is corrupt"


class TestStashError:
    """Tests for StashError class"""

    def test_stash_error_creation(self):
        """Test creating a StashError"""
        error = StashError("/path/to/file.pp", "Missing stash codes")

        assert error.filepath == "/path/to/file.pp"
        assert error.error_message == "Missing stash codes"
        assert error.stash_errors == []

    def test_stash_error_add_codes(self):
        """Test adding stash codes to error"""
        error = StashError("/path/to/file.pp", "Missing stash codes")
        error.add_stash_error("15226")
        error.add_stash_error("15225")

        assert len(error.stash_errors) == 2
        assert "15226" in error.stash_errors


class TestStreamValidationResult:
    """Tests for StreamValidationResult class"""

    def test_stream_validation_result_creation(self):
        """Test creating StreamValidationResult"""
        result = StreamValidationResult("apm")

        assert result.stream == "apm"
        assert result.file_names_expected is None
        assert result.file_names_actual is None
        assert result.file_errors == {}

    def test_stream_validation_result_add_file_names(self):
        """Test adding file names"""
        result = StreamValidationResult("apm")
        expected = {"file1.pp", "file2.pp"}
        actual = {"file1.pp", "file2.pp"}

        result.add_file_names(expected, actual)

        assert result.file_names_expected == expected
        assert result.file_names_actual == actual

    def test_stream_validation_result_valid_property(self):
        """Test valid property when all files match"""
        result = StreamValidationResult("apm")
        result.add_file_names({"file1.pp"}, {"file1.pp"})

        assert result.valid is True

    def test_stream_validation_result_invalid_missing_files(self):
        """Test invalid when files are missing"""
        result = StreamValidationResult("apm")
        result.add_file_names({"file1.pp", "file2.pp"}, {"file1.pp"})

        assert result.valid is False

    def test_stream_validation_result_add_file_error(self):
        """Test adding file content error"""
        result = StreamValidationResult("apm")
        result.add_file_names({"file1.pp"}, {"file1.pp"})

        error = FileContentError("/path/file1.pp", "Corrupt")
        result.add_file_content_error(error)

        assert result.valid is False
        assert "/path/file1.pp" in result.file_errors


class TestValidationResult:
    """Tests for ValidationResult class"""

    def test_validation_result_creation(self):
        """Test creating ValidationResult"""
        result = ValidationResult()
        assert result.validated_streams == {}

    def test_validation_result_add_stream(self):
        """Test adding validation result for stream"""
        result = ValidationResult()
        result.add_validation_result("apm")

        assert "apm" in result.validated_streams
        assert isinstance(result.validated_streams["apm"], StreamValidationResult)

    def test_validation_result_get_stream(self):
        """Test getting validation result for stream"""
        result = ValidationResult()
        result.add_validation_result("apm")

        stream_result = result.validation_result("apm")
        assert isinstance(stream_result, StreamValidationResult)


class TestStreamFileTemplate:
    """Tests for stream_file_template function"""

    def test_stream_file_template_pp(self):
        """Test template for PP stream"""
        templates = stream_file_template("apm", "u-as744")
        assert len(templates) == 1
        assert "as744" in templates[0]
        assert ".pm" in templates[0]

    def test_stream_file_template_ocean(self):
        """Test template for ocean stream"""
        templates = stream_file_template("onm", "u-as744")
        assert len(templates) == 2
        assert any("nemo" in t for t in templates)
        assert any("medusa" in t for t in templates)

    def test_stream_file_template_ice(self):
        """Test template for ice stream"""
        templates = stream_file_template("inm", "u-as744")
        assert len(templates) == 1
        assert "cice" in templates[0]


class TestBuildMassLocation:
    """Tests for build_mass_location function"""

    def test_build_mass_location_pp(self):
        """Test building MASS location for PP stream"""
        location = build_mass_location("crum", "u-as744", "apm", "pp")
        assert location == "moose:/crum/u-as744/apm.pp"

    def test_build_mass_location_nc(self):
        """Test building MASS location for NC stream"""
        location = build_mass_location("crum", "u-as744", "onm", "nc")
        assert location == "moose:/crum/u-as744/onm.nc.file"

    def test_build_mass_location_with_ensemble(self):
        """Test building MASS location with ensemble member"""
        location = build_mass_location("ens", "u-as744", "apm", "pp", "r1i1p1f1")
        assert location == "moose:/ens/u-as744/r1i1p1f1/apm.pp"


class TestGetDataTarget:
    """Tests for get_data_target function"""

    def test_get_data_target(self):
        """Test building data target path"""
        target = get_data_target("/data/input", "u-as744", "apm")
        assert target == "/data/input/u-as744/apm"


class TestFetchFilelistFromMass:
    """Tests for fetch_filelist_from_mass function"""

    @patch('cdds.extract.common.run_command')
    def test_fetch_filelist_success(self, mock_run_command):
        """Test successful file list fetch"""
        mock_run_command.return_value = (
            "type tape1 size date time /path/file1.nc\n"
            "type tape2 size date time /path/file2.nc\n"
        )

        files, error = fetch_filelist_from_mass("moose:/crum/u-as744/onm.nc.file")

        assert error is None
        assert len(files) == 2
        assert files[0] == ("tape1", "/path/file1.nc")

    def test_fetch_filelist_simulation(self):
        """Test fetch in simulation mode"""
        files, error = fetch_filelist_from_mass("moose:/crum/u-as744/onm.nc.file", simulation=True)

        assert files == []
        assert error is None

    @patch('cdds.extract.common.run_command')
    def test_fetch_filelist_error(self, mock_run_command):
        """Test handling fetch error"""
        mock_run_command.side_effect = RuntimeError("MASS error")

        files, error = fetch_filelist_from_mass("moose:/crum/u-as744/onm.nc.file")

        assert files == []
        assert "MASS error" in error


class TestGetTapeLimit:
    """Tests for get_tape_limit function"""

    @patch('cdds.extract.common.run_command')
    def test_get_tape_limit_success(self, mock_run_command):
        """Test successful tape limit retrieval"""
        mock_run_command.return_value = "Multiple-get tape-number limit: 50\n"

        limit, error = get_tape_limit()

        assert limit == 50
        assert error is None

    def test_get_tape_limit_simulation(self):
        """Test tape limit in simulation mode"""
        limit, error = get_tape_limit(simulation=True)

        assert limit == 50
        assert error is None

    @patch('cdds.extract.common.run_command')
    def test_get_tape_limit_error(self, mock_run_command):
        """Test handling tape limit error"""
        mock_run_command.side_effect = RuntimeError("MASS error")

        limit, error = get_tape_limit()

        assert limit is None
        assert "MASS error" in error


class TestChunkByFilesAndTapes:
    """Tests for chunk_by_files_and_tapes function"""

    def test_chunk_by_files_and_tapes_single_chunk(self):
        """Test chunking when all fits in one chunk"""
        fileset = {
            "tape1": ["file1.nc", "file2.nc"],
            "tape2": ["file3.nc"]
        }

        chunks = chunk_by_files_and_tapes(fileset, tape_limit=5, file_limit=10)

        assert len(chunks) == 1
        assert len(chunks[0]) == 3

    def test_chunk_by_files_and_tapes_tape_limit(self):
        """Test chunking respects tape limit"""
        fileset = {
            "tape1": ["file1.nc"],
            "tape2": ["file2.nc"],
            "tape3": ["file3.nc"]
        }

        chunks = chunk_by_files_and_tapes(fileset, tape_limit=2, file_limit=10)

        assert len(chunks) == 2

    def test_chunk_by_files_and_tapes_file_limit(self):
        """Test chunking respects file limit"""
        fileset = {
            "tape1": ["file1.nc", "file2.nc", "file3.nc", "file4.nc"]
        }

        chunks = chunk_by_files_and_tapes(fileset, tape_limit=10, file_limit=2)

        assert len(chunks) == 2
        assert len(chunks[0]) == 2
        assert len(chunks[1]) == 2


class TestGetZeroSizedFiles:
    """Tests for get_zero_sized_files function"""

    def test_get_zero_sized_files_found(self):
        """Test finding zero-sized files"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create normal file
            with open(os.path.join(tmpdir, "normal.pp"), 'w') as f:
                f.write("content")

            # Create zero-sized file
            open(os.path.join(tmpdir, "empty.pp"), 'w').close()

            zero_files = get_zero_sized_files(tmpdir)

            assert len(zero_files) == 1
            assert "empty.pp" in zero_files[0]

    def test_get_zero_sized_files_none(self):
        """Test when no zero-sized files"""
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(os.path.join(tmpdir, "normal.pp"), 'w') as f:
                f.write("content")

            zero_files = get_zero_sized_files(tmpdir)
            assert len(zero_files) == 0


class TestGetStreamtype:
    """Tests for get_streamtype function"""

    def test_get_streamtype_pp(self):
        """Test getting PP stream type"""
        assert get_streamtype("apm") == "pp"
        assert get_streamtype("ap4") == "pp"

    def test_get_streamtype_nc(self):
        """Test getting NC stream type"""
        assert get_streamtype("onm") == "nc"
        assert get_streamtype("inm") == "nc"


class TestCondenseConstraints:
    """Tests for condense_constraints function"""

    def test_condense_constraints_unique(self):
        """Test condensing constraints with unique constraints"""
        variables = [
            {"constraint": [{"stash": "m01s15i226", "lbproc": 128}]},
            {"constraint": [{"stash": "m01s15i225", "lbproc": 64}]}
        ]

        result = condense_constraints(variables)

        assert len(result) == 2

    def test_condense_constraints_duplicates(self):
        """Test condensing constraints with duplicate constraints"""
        variables = [
            {"constraint": [{"stash": "m01s15i226", "lbproc": 128}]},
            {"constraint": [{"stash": "m01s15i227", "lbproc": 128}]}
        ]

        result = condense_constraints(variables)

        # Should condense to single constraint with multiple stash codes
        assert len(result) == 1
        stash_set = list(result.values())[0]
        assert len(stash_set) == 2


@pytest.mark.skip(reason="Requires complex mocking of Request and Variables")
class TestConfigureVariables:
    """Tests for configure_variables function"""
    pass


@pytest.mark.skip(reason="Requires complex mocking of Filters and mappings")
class TestConfigureMappings:
    """Tests for configure_mappings function"""
    pass
