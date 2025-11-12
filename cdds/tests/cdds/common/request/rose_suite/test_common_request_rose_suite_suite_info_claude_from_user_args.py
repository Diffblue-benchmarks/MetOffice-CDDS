"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteArguments.from_user_args method.

This module tests the from_user_args static method which:
- Takes a Namespace object with command line arguments
- Creates a RoseSuiteArguments object
- Copies most fields directly from command_line_args
- Expands paths for output_dir, root_proc_dir, root_data_dir using expand_path()
- Parses dates for start_date and end_date to TimePoint objects
- Returns the populated RoseSuiteArguments object
"""

import os
import pytest
from argparse import Namespace
from metomi.isodatetime.data import TimePoint

from cdds.common.request.rose_suite.suite_info import RoseSuiteArguments


class TestRoseSuiteArgumentsFromUserArgs:
    """Tests for the RoseSuiteArguments.from_user_args static method."""

    def test_from_user_args_basic(self):
        """Test from_user_args with basic arguments."""
        command_line_args = Namespace(
            external_plugin='CMIP6',
            external_plugin_location='/path/to/plugin',
            suite='u-ab123',
            branch='main',
            revision='12345',
            package='cdds',
            streams=['mon', 'day'],
            mass_data_class='class1',
            mass_ensemble_member='r1i1p1f1',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert isinstance(result, RoseSuiteArguments)
        assert result.external_plugin == 'CMIP6'
        assert result.external_plugin_location == '/path/to/plugin'
        assert result.suite == 'u-ab123'
        assert result.branch == 'main'
        assert result.revision == '12345'
        assert result.package == 'cdds'
        assert result.streams == ['mon', 'day']
        assert result.mass_data_class == 'class1'
        assert result.mass_ensemble_member == 'r1i1p1f1'

    def test_from_user_args_returns_rose_suite_arguments(self):
        """Test that from_user_args returns a RoseSuiteArguments instance."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert isinstance(result, RoseSuiteArguments)

    def test_from_user_args_with_output_dir(self):
        """Test from_user_args with output_dir that gets expanded."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir='/tmp/output',
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.output_dir == '/tmp/output'

    def test_from_user_args_with_output_dir_tilde(self):
        """Test from_user_args with output_dir containing tilde."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir='~/output',
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        # Tilde should be expanded
        assert result.output_dir.startswith('/')
        assert '~' not in result.output_dir
        assert result.output_dir.endswith('/output')

    def test_from_user_args_with_output_dir_env_var(self):
        """Test from_user_args with output_dir containing environment variable."""
        os.environ['TEST_OUTPUT_DIR'] = '/test/output'
        try:
            command_line_args = Namespace(
                external_plugin='',
                external_plugin_location='',
                suite='',
                branch='',
                revision='',
                package='',
                streams=[],
                mass_data_class='',
                mass_ensemble_member='',
                output_dir='$TEST_OUTPUT_DIR/subdir',
                output_file_name=None,
                start_date=None,
                end_date=None,
                root_proc_dir=None,
                root_data_dir=None
            )

            result = RoseSuiteArguments.from_user_args(command_line_args)

            # Environment variable should be expanded
            assert result.output_dir == '/test/output/subdir'
        finally:
            del os.environ['TEST_OUTPUT_DIR']

    def test_from_user_args_without_output_dir(self):
        """Test from_user_args when output_dir is None."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        # Should use default value from RoseSuiteArguments class
        assert result.output_dir is not None

    def test_from_user_args_with_output_file_name(self):
        """Test from_user_args with output_file_name."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name='my_request.cfg',
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.output_file_name == 'my_request.cfg'

    def test_from_user_args_without_output_file_name(self):
        """Test from_user_args when output_file_name is None."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        # Should use default value from RoseSuiteArguments class
        assert result.output_file_name is not None

    def test_from_user_args_with_start_date(self):
        """Test from_user_args with start_date that gets parsed to TimePoint."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date='1850-01-01',
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert isinstance(result.start_date, TimePoint)
        assert result.start_date.year == 1850
        assert result.start_date.month_of_year == 1
        assert result.start_date.day_of_month == 1
        assert result.start_date.hour_of_day == 0
        assert result.start_date.minute_of_hour == 0
        assert result.start_date.second_of_minute == 0

    def test_from_user_args_with_end_date(self):
        """Test from_user_args with end_date that gets parsed to TimePoint."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date='2014-12-31',
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert isinstance(result.end_date, TimePoint)
        assert result.end_date.year == 2014
        assert result.end_date.month_of_year == 12
        assert result.end_date.day_of_month == 31
        assert result.end_date.hour_of_day == 0
        assert result.end_date.minute_of_hour == 0
        assert result.end_date.second_of_minute == 0

    def test_from_user_args_with_both_dates(self):
        """Test from_user_args with both start_date and end_date."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date='1850-01-01',
            end_date='2014-12-31',
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert isinstance(result.start_date, TimePoint)
        assert isinstance(result.end_date, TimePoint)
        assert result.start_date < result.end_date
        assert result.start_date.year == 1850
        assert result.end_date.year == 2014

    def test_from_user_args_without_dates(self):
        """Test from_user_args when dates are None."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.start_date is None
        assert result.end_date is None

    def test_from_user_args_with_root_proc_dir(self):
        """Test from_user_args with root_proc_dir that gets expanded."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir='/proc/data',
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.root_proc_dir == '/proc/data'

    def test_from_user_args_with_root_data_dir(self):
        """Test from_user_args with root_data_dir that gets expanded."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir='/data/root'
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.root_data_dir == '/data/root'

    def test_from_user_args_with_root_dirs_tilde(self):
        """Test from_user_args with root directories containing tilde."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir='~/proc',
            root_data_dir='~/data'
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        # Tildes should be expanded
        assert result.root_proc_dir.startswith('/')
        assert '~' not in result.root_proc_dir
        assert result.root_proc_dir.endswith('/proc')

        assert result.root_data_dir.startswith('/')
        assert '~' not in result.root_data_dir
        assert result.root_data_dir.endswith('/data')

    def test_from_user_args_with_root_dirs_env_var(self):
        """Test from_user_args with root directories containing environment variables."""
        os.environ['TEST_PROC_DIR'] = '/test/proc'
        os.environ['TEST_DATA_DIR'] = '/test/data'
        try:
            command_line_args = Namespace(
                external_plugin='',
                external_plugin_location='',
                suite='',
                branch='',
                revision='',
                package='',
                streams=[],
                mass_data_class='',
                mass_ensemble_member='',
                output_dir=None,
                output_file_name=None,
                start_date=None,
                end_date=None,
                root_proc_dir='$TEST_PROC_DIR/subdir',
                root_data_dir='$TEST_DATA_DIR/subdir'
            )

            result = RoseSuiteArguments.from_user_args(command_line_args)

            # Environment variables should be expanded
            assert result.root_proc_dir == '/test/proc/subdir'
            assert result.root_data_dir == '/test/data/subdir'
        finally:
            del os.environ['TEST_PROC_DIR']
            del os.environ['TEST_DATA_DIR']

    def test_from_user_args_without_root_dirs(self):
        """Test from_user_args when root directories are None."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        # Should use default values from RoseSuiteArguments class
        assert result.root_proc_dir == ''
        assert result.root_data_dir == ''

    def test_from_user_args_with_empty_streams(self):
        """Test from_user_args with empty streams list."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.streams == []

    def test_from_user_args_with_multiple_streams(self):
        """Test from_user_args with multiple streams."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=['mon', 'day', '6hr', '3hr'],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.streams == ['mon', 'day', '6hr', '3hr']

    def test_from_user_args_comprehensive(self):
        """Test from_user_args with all fields populated."""
        command_line_args = Namespace(
            external_plugin='CMIP6',
            external_plugin_location='/plugins/cmip6',
            suite='u-ab123',
            branch='main',
            revision='12345',
            package='cdds',
            streams=['mon', 'day'],
            mass_data_class='class1',
            mass_ensemble_member='r1i1p1f1',
            output_dir='/output',
            output_file_name='request.cfg',
            start_date='1850-01-01',
            end_date='2014-12-31',
            root_proc_dir='/proc',
            root_data_dir='/data'
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.external_plugin == 'CMIP6'
        assert result.external_plugin_location == '/plugins/cmip6'
        assert result.suite == 'u-ab123'
        assert result.branch == 'main'
        assert result.revision == '12345'
        assert result.package == 'cdds'
        assert result.streams == ['mon', 'day']
        assert result.mass_data_class == 'class1'
        assert result.mass_ensemble_member == 'r1i1p1f1'
        assert result.output_dir == '/output'
        assert result.output_file_name == 'request.cfg'
        assert isinstance(result.start_date, TimePoint)
        assert result.start_date.year == 1850
        assert isinstance(result.end_date, TimePoint)
        assert result.end_date.year == 2014
        assert result.root_proc_dir == '/proc'
        assert result.root_data_dir == '/data'

    def test_from_user_args_typical_cmip6_scenario(self):
        """Test from_user_args with typical CMIP6 scenario."""
        command_line_args = Namespace(
            external_plugin='CMIP6',
            external_plugin_location='',
            suite='u-cd456',
            branch='main',
            revision='HEAD',
            package='cdds',
            streams=['mon'],
            mass_data_class='moose:/adhoc/users/username',
            mass_ensemble_member='r1i1p1f2',
            output_dir='/tmp/requests',
            output_file_name='historical_request.cfg',
            start_date='1850-01-01',
            end_date='2014-12-31',
            root_proc_dir='~/cylc-run/u-cd456',
            root_data_dir='/work/scratch/data'
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.external_plugin == 'CMIP6'
        assert result.suite == 'u-cd456'
        assert result.streams == ['mon']
        assert result.start_date.year == 1850
        assert result.end_date.year == 2014
        assert '~' not in result.root_proc_dir  # Should be expanded

    def test_from_user_args_is_static_method(self):
        """Test that from_user_args can be called without instance."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        # Should be callable on class without instance
        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert isinstance(result, RoseSuiteArguments)

    def test_from_user_args_creates_new_instance(self):
        """Test that from_user_args creates a new RoseSuiteArguments instance each time."""
        command_line_args = Namespace(
            external_plugin='CMIP6',
            external_plugin_location='',
            suite='u-ab123',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result1 = RoseSuiteArguments.from_user_args(command_line_args)
        result2 = RoseSuiteArguments.from_user_args(command_line_args)

        # Should be different instances
        assert result1 is not result2
        # But with same values
        assert result1.external_plugin == result2.external_plugin
        assert result1.suite == result2.suite

    def test_from_user_args_with_empty_strings(self):
        """Test from_user_args with empty string values."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.external_plugin == ''
        assert result.external_plugin_location == ''
        assert result.suite == ''
        assert result.branch == ''
        assert result.revision == ''
        assert result.package == ''
        assert result.mass_data_class == ''
        assert result.mass_ensemble_member == ''

    def test_from_user_args_date_format_validation(self):
        """Test that from_user_args correctly formats dates with time at midnight."""
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date='2000-06-15',
            end_date='2000-12-31',
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        # Both dates should have time set to midnight
        assert result.start_date.hour_of_day == 0
        assert result.start_date.minute_of_hour == 0
        assert result.start_date.second_of_minute == 0
        assert result.end_date.hour_of_day == 0
        assert result.end_date.minute_of_hour == 0
        assert result.end_date.second_of_minute == 0

    def test_from_user_args_with_special_characters_in_strings(self):
        """Test from_user_args with special characters in string fields."""
        command_line_args = Namespace(
            external_plugin='CMIP6-Plus',
            external_plugin_location='/path/to/plugin_v2.0',
            suite='u-ab123-test',
            branch='feature/new-capability',
            revision='abc123def',
            package='cdds-core',
            streams=['Amon', 'Omon', 'LImon'],
            mass_data_class='moose:/crum/cssp-china',
            mass_ensemble_member='r1i1p1f1',
            output_dir=None,
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        assert result.external_plugin == 'CMIP6-Plus'
        assert result.suite == 'u-ab123-test'
        assert result.branch == 'feature/new-capability'
        assert result.streams == ['Amon', 'Omon', 'LImon']

    def test_from_user_args_paths_only_expanded_if_present(self):
        """Test that paths are only expanded if they are truthy (not None or empty string)."""
        # Test with empty strings - should not trigger expansion
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir='',  # Empty string
            output_file_name=None,
            start_date=None,
            end_date=None,
            root_proc_dir='',  # Empty string
            root_data_dir=''   # Empty string
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        # Empty strings are falsy, so expand_path should not be called
        # Should use default values from class
        assert result.output_dir is not None or result.output_dir == ''
        assert result.root_proc_dir == ''
        assert result.root_data_dir == ''

    def test_from_user_args_dates_only_parsed_if_present(self):
        """Test that dates are only parsed if they are truthy."""
        # Test with empty strings - should not trigger parsing
        command_line_args = Namespace(
            external_plugin='',
            external_plugin_location='',
            suite='',
            branch='',
            revision='',
            package='',
            streams=[],
            mass_data_class='',
            mass_ensemble_member='',
            output_dir=None,
            output_file_name=None,
            start_date='',  # Empty string
            end_date='',    # Empty string
            root_proc_dir=None,
            root_data_dir=None
        )

        result = RoseSuiteArguments.from_user_args(command_line_args)

        # Empty strings are falsy, so parsing should not be attempted
        assert result.start_date is None
        assert result.end_date is None
