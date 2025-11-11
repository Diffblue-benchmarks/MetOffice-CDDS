# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common module.
"""
import argparse
import hashlib
import json
import logging
import os
import re
import subprocess
import tempfile
from datetime import datetime
from unittest.mock import Mock, MagicMock, patch, call

import pytest
from cftime import datetime as cf_datetime
from metomi.isodatetime.data import Calendar, TimePoint
from metomi.isodatetime.parsers import TimePointParser

from cdds.common import (
    get_log_datestamp,
    configure_logger,
    common_command_line_args,
    mass_output_args,
    root_dir_args,
    meta_dir_args,
    determine_rose_suite_url,
    check_svn_location,
    run_command,
    construct_string_from_facet_string,
    check_directory,
    check_file,
    check_files,
    check_date_format,
    check_run_bounds_format,
    check_variant_label_format,
    check_number,
    compare_versions,
    remove_newlines,
    netCDF_regexp,
    set_checksum,
    validate_checksum,
    _checksum,
    get_most_recent_file,
    get_most_recent_file_by_stream,
    cmp,
    retry,
    set_calendar,
    generate_datestamps_pp,
    generate_datestamps_nc,
    generate_time_points,
)
from cdds.convert.exceptions import IncompatibleCalendarMode
from cdds.common.constants import DATE_TIME_REGEX, LOG_TIMESTAMP_FORMAT


class TestGetLogDatestamp:
    """Tests for get_log_datestamp function."""

    def test_get_log_datestamp_returns_string(self):
        """Test that get_log_datestamp returns a string."""
        result = get_log_datestamp()
        assert isinstance(result, str)

    def test_get_log_datestamp_format(self):
        """Test that get_log_datestamp returns correct format."""
        result = get_log_datestamp()
        # Should match LOG_TIMESTAMP_FORMAT: '%Y-%m-%dT%H%MZ'
        pattern = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{4}Z$')
        assert pattern.match(result)


class TestConfigureLogger:
    """Tests for configure_logger function."""

    def test_configure_logger_creates_logger(self, tmp_path):
        """Test that configure_logger creates a logger."""
        log_file = tmp_path / "test"
        configure_logger(str(log_file), logging.INFO, False)
        logger = logging.getLogger()
        assert logger is not None
        assert logger.level == logging.DEBUG

    def test_configure_logger_with_stream(self, tmp_path):
        """Test that configure_logger handles stream parameter."""
        log_file = tmp_path / "test"
        datestamp = "2025-01-01T1200Z"
        configure_logger(str(log_file), logging.INFO, False, stream="test_stream", datestamp=datestamp)
        expected_file = tmp_path / "test_test_stream_2025-01-01T1200Z.log"
        assert expected_file.exists()

    def test_configure_logger_without_stream(self, tmp_path):
        """Test that configure_logger works without stream parameter."""
        log_file = tmp_path / "test"
        datestamp = "2025-01-01T1200Z"
        configure_logger(str(log_file), logging.INFO, False, datestamp=datestamp)
        expected_file = tmp_path / "test_2025-01-01T1200Z.log"
        assert expected_file.exists()

    def test_configure_logger_no_log_file(self):
        """Test that configure_logger works without log file."""
        configure_logger(None, logging.INFO, False)
        logger = logging.getLogger()
        assert logger is not None

    def test_configure_logger_append_mode(self, tmp_path):
        """Test that configure_logger uses append mode when requested."""
        log_file = tmp_path / "test"
        datestamp = "2025-01-01T1200Z"
        expected_file = tmp_path / "test_2025-01-01T1200Z.log"

        # Write first time
        configure_logger(str(log_file), logging.INFO, False, datestamp=datestamp)
        logger = logging.getLogger()
        logger.info("First message")

        # Write second time with append
        configure_logger(str(log_file), logging.INFO, True, datestamp=datestamp)
        logger = logging.getLogger()
        logger.info("Second message")

        # Check both messages are in file
        content = expected_file.read_text()
        assert "First message" in content
        assert "Second message" in content

    def test_configure_logger_threaded_format(self, tmp_path):
        """Test that configure_logger uses threaded format when requested."""
        log_file = tmp_path / "test"
        datestamp = "2025-01-01T1200Z"
        configure_logger(str(log_file), logging.INFO, False, threaded=True, datestamp=datestamp)
        logger = logging.getLogger()
        logger.info("Test message")

        expected_file = tmp_path / "test_2025-01-01T1200Z.log"
        content = expected_file.read_text()
        # Threaded format includes processName
        assert "MainProcess" in content or "Process" in content

    def test_configure_logger_without_stacktrace(self, tmp_path):
        """Test that configure_logger can disable stacktrace."""
        log_file = tmp_path / "test"
        configure_logger(str(log_file), logging.INFO, False, show_stacktrace=False)
        logger = logging.getLogger()
        # Check that stderr handler is not added
        stderr_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler) and h.level == logging.ERROR]
        assert len(stderr_handlers) == 0


class TestCommonCommandLineArgs:
    """Tests for common_command_line_args function."""

    def test_common_command_line_args_adds_log_name(self):
        """Test that common_command_line_args adds log_name argument."""
        parser = argparse.ArgumentParser()
        common_command_line_args(parser, "default_log", logging.INFO, "1.0.0")
        args = parser.parse_args([])
        assert args.log_name == "default_log"

    def test_common_command_line_args_adds_append_log(self):
        """Test that common_command_line_args adds append_log argument."""
        parser = argparse.ArgumentParser()
        common_command_line_args(parser, "default_log", logging.INFO, "1.0.0")
        args = parser.parse_args([])
        assert args.append_log is False
        args = parser.parse_args(['--append_log'])
        assert args.append_log is True

    def test_common_command_line_args_adds_verbose(self):
        """Test that common_command_line_args adds verbose argument."""
        parser = argparse.ArgumentParser()
        common_command_line_args(parser, "default_log", logging.INFO, "1.0.0")
        args = parser.parse_args(['--verbose'])
        assert args.log_level == logging.DEBUG

    def test_common_command_line_args_adds_quiet(self):
        """Test that common_command_line_args adds quiet argument."""
        parser = argparse.ArgumentParser()
        common_command_line_args(parser, "default_log", logging.INFO, "1.0.0")
        args = parser.parse_args(['--quiet'])
        assert args.log_level == logging.WARNING

    def test_common_command_line_args_default_log_level(self):
        """Test that common_command_line_args uses default log level."""
        parser = argparse.ArgumentParser()
        common_command_line_args(parser, "default_log", logging.ERROR, "1.0.0")
        args = parser.parse_args([])
        assert args.log_level == logging.ERROR


class TestMassOutputArgs:
    """Tests for mass_output_args function."""

    def test_mass_output_args_adds_arguments(self):
        """Test that mass_output_args adds the expected arguments."""
        parser = argparse.ArgumentParser()
        mass_output_args(parser, "/default/suffix", "/default/root")
        args = parser.parse_args([])
        assert args.output_mass_suffix == "/default/suffix"
        assert args.output_mass_root == "/default/root"

    def test_mass_output_args_custom_values(self):
        """Test that mass_output_args accepts custom values."""
        parser = argparse.ArgumentParser()
        mass_output_args(parser, "/default/suffix", "/default/root")
        args = parser.parse_args(['--output_mass_suffix', '/custom/suffix', '--output_mass_root', '/custom/root'])
        assert args.output_mass_suffix == "/custom/suffix"
        assert args.output_mass_root == "/custom/root"


class TestRootDirArgs:
    """Tests for root_dir_args function."""

    def test_root_dir_args_adds_arguments(self):
        """Test that root_dir_args adds the expected arguments."""
        parser = argparse.ArgumentParser()
        root_dir_args(parser, "/default/proc", "/default/data")
        args = parser.parse_args([])
        assert args.root_proc_dir == "/default/proc"
        assert args.root_data_dir == "/default/data"

    def test_root_dir_args_custom_values(self):
        """Test that root_dir_args accepts custom values."""
        parser = argparse.ArgumentParser()
        root_dir_args(parser, "/default/proc", "/default/data")
        args = parser.parse_args(['-c', '/custom/proc', '-t', '/custom/data'])
        assert args.root_proc_dir == "/custom/proc"
        assert args.root_data_dir == "/custom/data"


class TestMetaDirArgs:
    """Tests for meta_dir_args function."""

    def test_meta_dir_args_adds_arguments(self):
        """Test that meta_dir_args adds the expected arguments."""
        parser = argparse.ArgumentParser()
        meta_dir_args(parser, "/default/standard_names")
        args = parser.parse_args([])
        assert args.standard_names_dir == "/default/standard_names"

    def test_meta_dir_args_custom_values(self):
        """Test that meta_dir_args accepts custom values."""
        parser = argparse.ArgumentParser()
        meta_dir_args(parser, "/default/standard_names")
        args = parser.parse_args(['-S', '/custom/standard_names'])
        assert args.standard_names_dir == "/custom/standard_names"


class TestDetermineRoseSuiteUrl:
    """Tests for determine_rose_suite_url function."""

    def test_determine_rose_suite_url_internal_u(self):
        """Test that determine_rose_suite_url works for internal u- suites."""
        url = determine_rose_suite_url('u-abcde', internal=True)
        assert url == 'https://metomi/svn/roses-u.xm/a/b/c/d/e/'

    def test_determine_rose_suite_url_external_u(self):
        """Test that determine_rose_suite_url works for external u- suites."""
        url = determine_rose_suite_url('u-abcde', internal=False)
        assert url == 'https://code.metoffice.gov.uk/svn/roses-u/a/b/c/d/e/'

    def test_determine_rose_suite_url_internal_mi(self):
        """Test that determine_rose_suite_url works for internal mi- suites."""
        url = determine_rose_suite_url('mi-abcde', internal=True)
        assert url == 'https://metomi/svn/roses_mi/a/b/c/d/e/'

    def test_determine_rose_suite_url_no_dash_raises_error(self):
        """Test that determine_rose_suite_url raises ValueError when no dash."""
        with pytest.raises(ValueError) as exc_info:
            determine_rose_suite_url('abcde')
        assert 'Unable to determine the URL from suite id "abcde"' in str(exc_info.value)


class TestCheckSvnLocation:
    """Tests for check_svn_location function."""

    @patch('subprocess.Popen')
    def test_check_svn_location_accessible(self, mock_popen):
        """Test that check_svn_location returns True for accessible location."""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = ('', '')
        mock_popen.return_value = mock_process

        result = check_svn_location('http://example.com/svn')
        assert result is True
        mock_popen.assert_called_once()

    @patch('subprocess.Popen')
    def test_check_svn_location_not_accessible(self, mock_popen):
        """Test that check_svn_location returns False for inaccessible location."""
        mock_process = Mock()
        mock_process.returncode = 1
        mock_process.communicate.return_value = ('', 'Error')
        mock_popen.return_value = mock_process

        result = check_svn_location('http://example.com/svn')
        assert result is False


class TestRunCommand:
    """Tests for run_command function."""

    @patch('subprocess.Popen')
    def test_run_command_success(self, mock_popen):
        """Test that run_command returns stdout on success."""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = ('output', '')
        mock_popen.return_value = mock_process

        result = run_command(['echo', 'test'])
        assert result == 'output'

    @patch('subprocess.Popen')
    def test_run_command_failure_raises_runtime_error(self, mock_popen):
        """Test that run_command raises RuntimeError on failure."""
        mock_process = Mock()
        mock_process.returncode = 1
        mock_process.communicate.return_value = ('', 'error message')
        mock_popen.return_value = mock_process

        with pytest.raises(RuntimeError) as exc_info:
            run_command(['false'])
        assert 'Problem running command' in str(exc_info.value)
        assert 'error message' in str(exc_info.value)

    @patch('subprocess.Popen')
    def test_run_command_failure_with_custom_exception(self, mock_popen):
        """Test that run_command raises custom exception on failure."""
        mock_process = Mock()
        mock_process.returncode = 1
        mock_process.communicate.return_value = ('', 'error message')
        mock_popen.return_value = mock_process

        with pytest.raises(ValueError) as exc_info:
            run_command(['false'], exception=ValueError)
        assert 'Problem running command' in str(exc_info.value)

    @patch('subprocess.Popen')
    def test_run_command_failure_with_custom_message(self, mock_popen):
        """Test that run_command includes custom message on failure."""
        mock_process = Mock()
        mock_process.returncode = 1
        mock_process.communicate.return_value = ('', 'error message')
        mock_popen.return_value = mock_process

        with pytest.raises(RuntimeError) as exc_info:
            run_command(['false'], msg='Custom message')
        assert 'Custom message' in str(exc_info.value)

    @patch('subprocess.Popen')
    def test_run_command_with_environment(self, mock_popen):
        """Test that run_command passes environment to subprocess."""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = ('output', '')
        mock_popen.return_value = mock_process

        custom_env = {'TEST_VAR': 'test_value'}
        run_command(['echo', 'test'], environment=custom_env)

        mock_popen.assert_called_once()
        call_kwargs = mock_popen.call_args[1]
        assert call_kwargs['env'] == custom_env


class TestConstructStringFromFacetString:
    """Tests for construct_string_from_facet_string function."""

    def test_construct_string_from_facet_string_path(self):
        """Test that construct_string_from_facet_string constructs paths."""
        facet_values = {'project': 'CMIP', 'experiment': 'amip', 'package': 'phase1'}
        result = construct_string_from_facet_string('project|experiment|package', facet_values)
        assert result == os.path.join('CMIP', 'amip', 'phase1')

    def test_construct_string_from_facet_string_filename(self):
        """Test that construct_string_from_facet_string constructs filenames."""
        facet_values = {'project': 'CMIP', 'experiment': 'amip', 'package': 'phase1'}
        result = construct_string_from_facet_string(
            'experiment|package|project', facet_values, string_type='filename')
        assert result == 'amip_phase1_CMIP'

    def test_construct_string_from_facet_string_missing_facet(self):
        """Test that construct_string_from_facet_string raises ValueError for missing facet."""
        facet_values = {'project': 'CMIP', 'experiment': 'amip'}
        with pytest.raises(ValueError) as exc_info:
            construct_string_from_facet_string('project|experiment|package', facet_values)
        assert 'Unable to construct path' in str(exc_info.value)
        assert '"package" not available' in str(exc_info.value)

    def test_construct_string_from_facet_string_invalid_string_type(self):
        """Test that construct_string_from_facet_string raises RuntimeError for invalid string_type."""
        facet_values = {'project': 'CMIP'}
        with pytest.raises(RuntimeError) as exc_info:
            construct_string_from_facet_string('project', facet_values, string_type='invalid')
        assert 'string_type must be either "path" or "filename"' in str(exc_info.value)

    def test_construct_string_from_facet_string_with_space(self):
        """Test that construct_string_from_facet_string handles spaces in values."""
        facet_values = {'project': 'CMIP 6', 'experiment': 'amip'}
        result = construct_string_from_facet_string('project|experiment', facet_values)
        # Should use only the first part before space
        assert result == os.path.join('CMIP', 'amip')


class TestCheckDirectory:
    """Tests for check_directory function."""

    def test_check_directory_existing(self, tmp_path):
        """Test that check_directory returns absolute path for existing directory."""
        result = check_directory(str(tmp_path))
        assert result == str(tmp_path.resolve())

    def test_check_directory_non_existing(self):
        """Test that check_directory raises OSError for non-existing directory."""
        with pytest.raises(OSError) as exc_info:
            check_directory('/non/existent/directory')
        assert 'Directory "/non/existent/directory" does not exist' in str(exc_info.value)


class TestCheckFile:
    """Tests for check_file function."""

    def test_check_file_existing(self, tmp_path):
        """Test that check_file does not raise for existing file."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        check_file(str(test_file))

    def test_check_file_non_existing(self):
        """Test that check_file raises IOError for non-existing file."""
        with pytest.raises(IOError) as exc_info:
            check_file('/non/existent/file.txt')
        assert 'File "/non/existent/file.txt" does not exist' in str(exc_info.value)


class TestCheckFiles:
    """Tests for check_files function."""

    def test_check_files_all_existing(self, tmp_path):
        """Test that check_files does not raise when all files exist."""
        file1 = tmp_path / "file1.txt"
        file2 = tmp_path / "file2.txt"
        file1.write_text("content1")
        file2.write_text("content2")

        check_files(f"{file1} {file2}")

    def test_check_files_one_missing(self, tmp_path):
        """Test that check_files raises IOError when one file is missing."""
        file1 = tmp_path / "file1.txt"
        file1.write_text("content1")

        with pytest.raises(IOError) as exc_info:
            check_files(f"{file1} /non/existent/file.txt")
        assert 'File "/non/existent/file.txt" does not exist' in str(exc_info.value)


class TestCheckDateFormat:
    """Tests for check_date_format function."""

    def test_check_date_format_valid(self):
        """Test that check_date_format does not raise for valid date."""
        check_date_format('1970-01-01T00:00:00')

    def test_check_date_format_invalid(self):
        """Test that check_date_format raises ValueError for invalid date."""
        with pytest.raises(ValueError) as exc_info:
            check_date_format('1970-01-01T00:00:00', r'(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})')
        assert 'Date "1970-01-01T00:00:00" does not match' in str(exc_info.value)

    def test_check_date_format_custom_regex(self):
        """Test that check_date_format works with custom regex."""
        check_date_format('01011970', r'(?P<day>\d{2})(?P<month>\d{2})(?P<year>\d{4})')

    def test_check_date_format_na_allowed(self):
        """Test that check_date_format allows 'N/A'."""
        check_date_format('N/A')


class TestCheckRunBoundsFormat:
    """Tests for check_run_bounds_format function."""

    def test_check_run_bounds_format_valid(self):
        """Test that check_run_bounds_format does not raise for valid run bounds."""
        check_run_bounds_format('1950-03-10T00:00:00 1950-03-20T00:00:00')

    def test_check_run_bounds_format_single_date(self):
        """Test that check_run_bounds_format raises ValueError for single date."""
        with pytest.raises(ValueError) as exc_info:
            check_run_bounds_format('1950-03-10T00:00:00')
        assert 'Run bounds "1950-03-10T00:00:00" does not match the expected format' in str(exc_info.value)

    def test_check_run_bounds_format_too_many_values(self):
        """Test that check_run_bounds_format raises ValueError for too many values."""
        with pytest.raises(ValueError) as exc_info:
            check_run_bounds_format('1950-03-10T00:00:00 1950-03-20 00:00:00')
        assert 'Run bounds "1950-03-10T00:00:00 1950-03-20 00:00:00" does not match the expected format' in str(exc_info.value)


class TestCheckVariantLabelFormat:
    """Tests for check_variant_label_format function."""

    def test_check_variant_label_format_valid(self):
        """Test that check_variant_label_format does not raise for valid variant label."""
        check_variant_label_format('r1i1p1f1')

    def test_check_variant_label_format_invalid_order(self):
        """Test that check_variant_label_format raises ValueError for wrong order."""
        with pytest.raises(ValueError) as exc_info:
            check_variant_label_format('r1p2i3f4')
        assert 'Variant label "r1p2i3f4" does not match the expected format' in str(exc_info.value)

    def test_check_variant_label_format_incomplete(self):
        """Test that check_variant_label_format raises ValueError for incomplete variant label."""
        with pytest.raises(ValueError) as exc_info:
            check_variant_label_format('r3i2p1')
        assert 'Variant label "r3i2p1" does not match the expected format' in str(exc_info.value)


class TestCheckNumber:
    """Tests for check_number function."""

    def test_check_number_integer(self):
        """Test that check_number does not raise for integer."""
        check_number(3)

    def test_check_number_float(self):
        """Test that check_number does not raise for float."""
        check_number(4.56)

    def test_check_number_scientific_notation(self):
        """Test that check_number does not raise for scientific notation."""
        check_number(1e-7)

    def test_check_number_string_number(self):
        """Test that check_number does not raise for string that is a number."""
        check_number('3')

    def test_check_number_invalid_string(self):
        """Test that check_number raises TypeError for non-numeric string."""
        with pytest.raises(TypeError) as exc_info:
            check_number('some string')
        assert '"some string" is not a number' in str(exc_info.value)


class TestCompareVersions:
    """Tests for compare_versions function."""

    def test_compare_versions_greater_than(self):
        """Test that compare_versions works with greater than."""
        assert compare_versions('2.0', '>1.0') is True
        assert compare_versions('1.0', '>2.0') is False

    def test_compare_versions_less_than(self):
        """Test that compare_versions works with less than."""
        assert compare_versions('1.0', '<2.0') is True
        assert compare_versions('2.0', '<1.0') is False

    def test_compare_versions_equal(self):
        """Test that compare_versions works with equal."""
        assert compare_versions('1.0', '==1.0') is True
        assert compare_versions('1.0', '==2.0') is False

    def test_compare_versions_greater_equal(self):
        """Test that compare_versions works with greater or equal."""
        assert compare_versions('2.0', '>=2.0') is True
        assert compare_versions('2.0', '>=1.0') is True
        assert compare_versions('1.0', '>=2.0') is False

    def test_compare_versions_less_equal(self):
        """Test that compare_versions works with less or equal."""
        assert compare_versions('1.0', '<=1.0') is True
        assert compare_versions('1.0', '<=2.0') is True
        assert compare_versions('2.0', '<=1.0') is False

    def test_compare_versions_range(self):
        """Test that compare_versions works with ranges."""
        assert compare_versions('1.5', '1.0-2.0') is True
        assert compare_versions('0.9', '1.0-2.0') is False
        assert compare_versions('2.1', '1.0-2.0') is False

    def test_compare_versions_invalid_format(self):
        """Test that compare_versions raises RuntimeError for invalid format."""
        with pytest.raises(RuntimeError) as exc_info:
            compare_versions('1.0.0', 'invalid')
        assert 'No support available for version with the format "invalid"' in str(exc_info.value)


class TestRemoveNewlines:
    """Tests for remove_newlines function."""

    def test_remove_newlines_single_newline(self):
        """Test that remove_newlines replaces single newline."""
        result = remove_newlines('This\nhas')
        assert result == 'This has'

    def test_remove_newlines_multiple_newlines(self):
        """Test that remove_newlines replaces multiple newlines."""
        result = remove_newlines('This\nhas\nmany\nnew\nlines.')
        assert result == 'This has many new lines.'

    def test_remove_newlines_no_newlines(self):
        """Test that remove_newlines handles strings without newlines."""
        result = remove_newlines('No newlines here')
        assert result == 'No newlines here'


class TestNetCDFRegexp:
    """Tests for netCDF_regexp function."""

    def test_netcdf_regexp_valid_pattern(self):
        """Test that netCDF_regexp returns a valid regex pattern."""
        pattern = netCDF_regexp()
        regex = re.compile(pattern)

        # Test valid filename - pattern expects: model_suite[ensemble]domain_frequency_start-end[_substream].nc
        # suite is 5 chars, domain is single char (i or o), frequency is 2 chars
        assert regex.match('nemo_ab123o_1m_19700101-19700131.nc')
        assert regex.match('cice_xy789i_1d_20200101-20200131.nc')
        assert regex.match('medusa_test1o_1y_19500101-19501231.nc')

    def test_netcdf_regexp_with_ensemble(self):
        """Test that netCDF_regexp matches files with ensemble."""
        pattern = netCDF_regexp()
        regex = re.compile(pattern)

        # ensemble is optional and comes after suite, before domain
        assert regex.match('nemo_ab123-ens1o_1m_19700101-19700131.nc')

    def test_netcdf_regexp_with_substream(self):
        """Test that netCDF_regexp matches files with substream."""
        pattern = netCDF_regexp()
        regex = re.compile(pattern)

        # substream is optional and comes at the end before .nc
        assert regex.match('nemo_ab123o_1m_19700101-19700131_stream1.nc')

    def test_netcdf_regexp_invalid_model(self):
        """Test that netCDF_regexp does not match invalid model."""
        pattern = netCDF_regexp()
        regex = re.compile(pattern)

        assert not regex.match('invalid_ab123o_1m_19700101-19700131.nc')


class TestSetChecksum:
    """Tests for set_checksum function."""

    def test_set_checksum_adds_checksum(self):
        """Test that set_checksum adds checksum to dictionary."""
        data = {'key1': 'value1', 'key2': 'value2'}
        set_checksum(data)
        assert 'checksum' in data
        assert data['checksum'].startswith('md5: ')

    def test_set_checksum_overwrite_true(self):
        """Test that set_checksum overwrites existing checksum when overwrite=True."""
        data = {'key1': 'value1', 'checksum': 'old_checksum'}
        set_checksum(data, overwrite=True)
        assert data['checksum'] != 'old_checksum'
        assert data['checksum'].startswith('md5: ')

    def test_set_checksum_overwrite_false_raises_error(self):
        """Test that set_checksum raises RuntimeError when overwrite=False and checksum exists."""
        data = {'key1': 'value1', 'checksum': 'old_checksum'}
        with pytest.raises(RuntimeError) as exc_info:
            set_checksum(data, overwrite=False)
        assert 'Checksum already exists' in str(exc_info.value)


class TestValidateChecksum:
    """Tests for validate_checksum function."""

    def test_validate_checksum_valid(self):
        """Test that validate_checksum does not raise for valid checksum."""
        data = {'key1': 'value1', 'key2': 'value2'}
        set_checksum(data)
        validate_checksum(data)

    def test_validate_checksum_missing_raises_key_error(self):
        """Test that validate_checksum raises KeyError when checksum is missing."""
        data = {'key1': 'value1', 'key2': 'value2'}
        with pytest.raises(KeyError) as exc_info:
            validate_checksum(data)
        assert 'No checksum to validate' in str(exc_info.value)

    def test_validate_checksum_invalid_raises_runtime_error(self):
        """Test that validate_checksum raises RuntimeError for invalid checksum."""
        data = {'key1': 'value1', 'key2': 'value2'}
        set_checksum(data)
        data['key1'] = 'modified_value'
        with pytest.raises(RuntimeError) as exc_info:
            validate_checksum(data)
        assert 'Expected checksum' in str(exc_info.value)


class TestPrivateChecksum:
    """Tests for _checksum function."""

    def test_checksum_consistent(self):
        """Test that _checksum produces consistent results."""
        data = {'key1': 'value1', 'key2': 'value2'}
        checksum1 = _checksum(data)
        checksum2 = _checksum(data)
        assert checksum1 == checksum2

    def test_checksum_different_for_different_data(self):
        """Test that _checksum produces different results for different data."""
        data1 = {'key1': 'value1', 'key2': 'value2'}
        data2 = {'key1': 'value1', 'key2': 'value3'}
        checksum1 = _checksum(data1)
        checksum2 = _checksum(data2)
        assert checksum1 != checksum2

    def test_checksum_order_independent(self):
        """Test that _checksum is order-independent (uses sort_keys=True)."""
        data1 = {'key1': 'value1', 'key2': 'value2'}
        data2 = {'key2': 'value2', 'key1': 'value1'}
        checksum1 = _checksum(data1)
        checksum2 = _checksum(data2)
        assert checksum1 == checksum2


class TestGetMostRecentFile:
    """Tests for get_most_recent_file function."""

    def test_get_most_recent_file_single_file(self, tmp_path):
        """Test that get_most_recent_file returns single matching file."""
        file1 = tmp_path / "test_2025-01-01T120000.log"
        file1.write_text("content")

        pattern = r'test_(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})T(?P<hour>\d{2})(?P<minute>\d{2})(?P<second>\d{2})\.log'
        result = get_most_recent_file(str(tmp_path), "test", pattern)
        assert result == str(file1)

    def test_get_most_recent_file_multiple_files(self, tmp_path):
        """Test that get_most_recent_file returns most recent file."""
        file1 = tmp_path / "test_2025-01-01T120000.log"
        file2 = tmp_path / "test_2025-01-02T120000.log"
        file3 = tmp_path / "test_2025-01-03T120000.log"
        file1.write_text("content1")
        file2.write_text("content2")
        file3.write_text("content3")

        pattern = r'test_(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})T(?P<hour>\d{2})(?P<minute>\d{2})(?P<second>\d{2})\.log'
        result = get_most_recent_file(str(tmp_path), "test", pattern)
        assert result == str(file3)

    def test_get_most_recent_file_no_matches(self, tmp_path):
        """Test that get_most_recent_file returns None when no matches."""
        pattern = r'test_(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})T(?P<hour>\d{2})(?P<minute>\d{2})(?P<second>\d{2})\.log'
        result = get_most_recent_file(str(tmp_path), "test", pattern)
        assert result is None


class TestGetMostRecentFileByStream:
    """Tests for get_most_recent_file_by_stream function."""

    def test_get_most_recent_file_by_stream_single_stream(self, tmp_path):
        """Test that get_most_recent_file_by_stream handles single stream."""
        file1 = tmp_path / "test_stream1_2025-01-01T120000.log"
        file1.write_text("content")

        pattern = r'test_(?P<stream>[a-z0-9]+)_(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})T(?P<hour>\d{2})(?P<minute>\d{2})(?P<second>\d{2})\.log'
        result = get_most_recent_file_by_stream(str(tmp_path), "test", pattern)
        assert 'stream1' in result
        assert result['stream1'] == str(file1)

    def test_get_most_recent_file_by_stream_multiple_streams(self, tmp_path):
        """Test that get_most_recent_file_by_stream handles multiple streams."""
        file1 = tmp_path / "test_stream1_2025-01-01T120000.log"
        file2 = tmp_path / "test_stream2_2025-01-01T120000.log"
        file1.write_text("content1")
        file2.write_text("content2")

        pattern = r'test_(?P<stream>[a-z0-9]+)_(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})T(?P<hour>\d{2})(?P<minute>\d{2})(?P<second>\d{2})\.log'
        result = get_most_recent_file_by_stream(str(tmp_path), "test", pattern)
        assert 'stream1' in result
        assert 'stream2' in result
        assert result['stream1'] == str(file1)
        assert result['stream2'] == str(file2)

    def test_get_most_recent_file_by_stream_multiple_files_per_stream(self, tmp_path):
        """Test that get_most_recent_file_by_stream returns most recent per stream."""
        file1 = tmp_path / "test_stream1_2025-01-01T120000.log"
        file2 = tmp_path / "test_stream1_2025-01-02T120000.log"
        file3 = tmp_path / "test_stream2_2025-01-01T120000.log"
        file1.write_text("content1")
        file2.write_text("content2")
        file3.write_text("content3")

        pattern = r'test_(?P<stream>[a-z0-9]+)_(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})T(?P<hour>\d{2})(?P<minute>\d{2})(?P<second>\d{2})\.log'
        result = get_most_recent_file_by_stream(str(tmp_path), "test", pattern)
        assert result['stream1'] == str(file2)
        assert result['stream2'] == str(file3)


class TestCmp:
    """Tests for cmp function."""

    def test_cmp_less_than(self):
        """Test that cmp returns -1 when a < b."""
        assert cmp(1, 2) == -1

    def test_cmp_equal(self):
        """Test that cmp returns 0 when a == b."""
        assert cmp(2, 2) == 0

    def test_cmp_greater_than(self):
        """Test that cmp returns 1 when a > b."""
        assert cmp(3, 2) == 1

    def test_cmp_strings(self):
        """Test that cmp works with strings."""
        assert cmp('a', 'b') == -1
        assert cmp('b', 'b') == 0
        assert cmp('c', 'b') == 1


class TestRetry:
    """Tests for retry decorator."""

    def test_retry_success_on_first_try(self):
        """Test that retry returns success on first try."""
        @retry
        def successful_function():
            return "success"

        success, result = successful_function()
        assert success is True
        assert result == "success"

    def test_retry_success_after_failures(self):
        """Test that retry retries after failures."""
        call_count = {'count': 0}

        @retry(exception=ValueError, retries=3)
        def function_fails_once():
            call_count['count'] += 1
            if call_count['count'] < 2:
                raise ValueError("Temporary failure")
            return "success"

        success, result = function_fails_once()
        assert success is True
        assert result == "success"
        # Function fails once, then succeeds on the second try (within the while loop)
        assert call_count['count'] == 2

    def test_retry_exhausts_retries(self):
        """Test that retry stops after exhausting retries."""
        call_count = {'count': 0}

        @retry(exception=ValueError, retries=3)
        def always_fails():
            call_count['count'] += 1
            raise ValueError("Always fails")

        # The decorator calls the function retries times total
        # With retries=3: retries-1 in loop (2), then 1 more outside = 3 total
        # The last call (line 932) raises the exception
        with pytest.raises(ValueError):
            always_fails()
        assert call_count['count'] == 3

    def test_retry_does_not_catch_other_exceptions(self):
        """Test that retry does not catch exceptions not specified."""
        @retry(exception=ValueError, retries=3)
        def raises_type_error():
            raise TypeError("Different exception")

        with pytest.raises(TypeError):
            raises_type_error()

    def test_retry_with_args_and_kwargs(self):
        """Test that retry passes args and kwargs correctly."""
        @retry
        def function_with_params(a, b, c=None):
            return a + b + (c or 0)

        success, result = function_with_params(1, 2, c=3)
        assert success is True
        assert result == 6


class TestSetCalendar:
    """Tests for set_calendar function."""

    def test_set_calendar_gregorian(self):
        """Test that set_calendar sets gregorian calendar."""
        mock_request = Mock()
        mock_request.metadata.calendar = "gregorian"

        set_calendar(mock_request)
        # Calendar is set globally, we just verify no exception is raised

    def test_set_calendar_360_day(self):
        """Test that set_calendar sets 360_day calendar."""
        mock_request = Mock()
        mock_request.metadata.calendar = "360_day"

        set_calendar(mock_request)
        # Calendar is set globally, we just verify no exception is raised

    def test_set_calendar_unsupported(self):
        """Test that set_calendar raises IncompatibleCalendarMode for unsupported calendar."""
        mock_request = Mock()
        mock_request.metadata.calendar = "unsupported_calendar"

        with pytest.raises(IncompatibleCalendarMode):
            set_calendar(mock_request)


class TestGenerateDatestampsPp:
    """Tests for generate_datestamps_pp function."""

    def test_generate_datestamps_pp_daily(self):
        """Test that generate_datestamps_pp generates daily datestamps."""
        Calendar.default().set_mode("gregorian")
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890105T000000Z")

        datestamps, timepoints = generate_datestamps_pp(start, end, "daily")

        assert len(datestamps) == 4
        assert datestamps[0] == "19890101"
        assert datestamps[1] == "19890102"
        assert datestamps[2] == "19890103"
        assert datestamps[3] == "19890104"

    def test_generate_datestamps_pp_monthly(self):
        """Test that generate_datestamps_pp generates monthly datestamps."""
        Calendar.default().set_mode("gregorian")
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890401T000000Z")

        datestamps, timepoints = generate_datestamps_pp(start, end, "monthly")

        assert len(datestamps) == 3
        assert datestamps[0] == "1989jan"
        assert datestamps[1] == "1989feb"
        assert datestamps[2] == "1989mar"

    def test_generate_datestamps_pp_season(self):
        """Test that generate_datestamps_pp generates seasonal datestamps."""
        Calendar.default().set_mode("gregorian")
        start = TimePointParser().parse("19890301T000000Z")
        end = TimePointParser().parse("19900301T000000Z")

        datestamps, timepoints = generate_datestamps_pp(start, end, "season")

        assert len(datestamps) == 4
        assert datestamps[0] == "1989mam"
        assert datestamps[1] == "1989jja"
        assert datestamps[2] == "1989son"
        assert datestamps[3] == "1989djf"

    def test_generate_datestamps_pp_10day_360day_calendar(self):
        """Test that generate_datestamps_pp generates 10-day datestamps with 360_day calendar."""
        Calendar.default().set_mode("360_day")
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890201T000000Z")

        datestamps, timepoints = generate_datestamps_pp(start, end, "10 day")

        assert len(datestamps) == 3

    def test_generate_datestamps_pp_10day_gregorian_raises_error(self):
        """Test that generate_datestamps_pp raises error for 10 day with gregorian calendar."""
        Calendar.default().set_mode("gregorian")
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890201T000000Z")

        with pytest.raises(IncompatibleCalendarMode):
            generate_datestamps_pp(start, end, "10 day")

    def test_generate_datestamps_pp_hourly(self):
        """Test that generate_datestamps_pp generates hourly datestamps."""
        Calendar.default().set_mode("gregorian")
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890101T030000Z")

        datestamps, timepoints = generate_datestamps_pp(start, end, "hourly")

        assert len(datestamps) == 3
        assert datestamps[0] == "19890101_00"
        assert datestamps[1] == "19890101_01"
        assert datestamps[2] == "19890101_02"


class TestGenerateDatestampsNc:
    """Tests for generate_datestamps_nc function."""

    def test_generate_datestamps_nc_monthly(self):
        """Test that generate_datestamps_nc generates monthly datestamps."""
        Calendar.default().set_mode("gregorian")
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890401T000000Z")

        datestamps, timepoints = generate_datestamps_nc(start, end, "monthly")

        assert len(datestamps) == 3
        assert datestamps[0] == "19890101-19890201"
        assert datestamps[1] == "19890201-19890301"
        assert datestamps[2] == "19890301-19890401"

    def test_generate_datestamps_nc_quarterly(self):
        """Test that generate_datestamps_nc generates quarterly datestamps."""
        Calendar.default().set_mode("gregorian")
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19900101T000000Z")

        datestamps, timepoints = generate_datestamps_nc(start, end, "quarterly")

        assert len(datestamps) == 4
        assert datestamps[0] == "19890101-19890401"
        assert datestamps[1] == "19890401-19890701"
        assert datestamps[2] == "19890701-19891001"
        assert datestamps[3] == "19891001-19900101"


class TestGenerateTimePoints:
    """Tests for generate_time_points function."""

    def test_generate_time_points_daily(self):
        """Test that generate_time_points generates daily time points."""
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890105T000000Z")

        timepoints = generate_time_points(start, end, "P1D")

        assert len(timepoints) == 4
        assert str(timepoints[0]) == "1989-01-01T00:00:00Z"
        assert str(timepoints[1]) == "1989-01-02T00:00:00Z"
        assert str(timepoints[2]) == "1989-01-03T00:00:00Z"
        assert str(timepoints[3]) == "1989-01-04T00:00:00Z"

    def test_generate_time_points_monthly(self):
        """Test that generate_time_points generates monthly time points."""
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890401T000000Z")

        timepoints = generate_time_points(start, end, "P1M")

        assert len(timepoints) == 3
        assert str(timepoints[0]) == "1989-01-01T00:00:00Z"
        assert str(timepoints[1]) == "1989-02-01T00:00:00Z"
        assert str(timepoints[2]) == "1989-03-01T00:00:00Z"

    def test_generate_time_points_hourly(self):
        """Test that generate_time_points generates hourly time points."""
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890101T030000Z")

        timepoints = generate_time_points(start, end, "PT1H")

        assert len(timepoints) == 3
        assert str(timepoints[0]) == "1989-01-01T00:00:00Z"
        assert str(timepoints[1]) == "1989-01-01T01:00:00Z"
        assert str(timepoints[2]) == "1989-01-01T02:00:00Z"

    def test_generate_time_points_stops_at_end(self):
        """Test that generate_time_points stops before end date."""
        start = TimePointParser().parse("19890101T000000Z")
        end = TimePointParser().parse("19890103T120000Z")

        timepoints = generate_time_points(start, end, "P1D")

        # Should only include days 1, 2, 3 (not including the end or beyond)
        assert len(timepoints) == 3
        assert str(timepoints[-1]) == "1989-01-03T00:00:00Z"
