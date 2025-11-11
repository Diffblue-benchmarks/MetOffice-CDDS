"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteArguments.request_file property.

This module tests the request_file property which:
- Returns the full path to the request configuration file
- Joins output_dir and output_file_name using os.path.join
- Is a read-only property (no setter)
"""

import os
import pytest

from cdds.common.request.rose_suite.suite_info import RoseSuiteArguments


class TestRoseSuiteArgumentsRequestFile:
    """Tests for the RoseSuiteArguments.request_file property."""

    def test_request_file_basic(self):
        """Test request_file returns joined path of output_dir and output_file_name."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert result == '/tmp/output/request.cfg'

    def test_request_file_is_property(self):
        """Test that request_file is a property, not a method."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp'
        arguments.output_file_name = 'test.cfg'

        # Should be accessible without parentheses
        result = arguments.request_file

        assert isinstance(result, str)
        assert result == '/tmp/test.cfg'

    def test_request_file_with_absolute_path(self):
        """Test request_file with absolute path."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/home/user/projects/cdds/output'
        arguments.output_file_name = 'historical_request.cfg'

        result = arguments.request_file

        assert result == '/home/user/projects/cdds/output/historical_request.cfg'

    def test_request_file_with_relative_path(self):
        """Test request_file with relative path."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = 'output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert result == 'output/request.cfg'

    def test_request_file_uses_os_path_join(self):
        """Test that request_file uses os.path.join correctly."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file
        expected = os.path.join('/tmp/output', 'request.cfg')

        assert result == expected

    def test_request_file_with_trailing_slash_in_dir(self):
        """Test request_file when output_dir has trailing slash."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output/'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        # os.path.join handles trailing slashes correctly
        expected = os.path.join('/tmp/output/', 'request.cfg')
        assert result == expected

    def test_request_file_with_default_values(self):
        """Test request_file with default values from RoseSuiteArguments."""
        arguments = RoseSuiteArguments()

        result = arguments.request_file

        # Should use default output_dir and output_file_name
        assert isinstance(result, str)
        assert 'request.cfg' in result

    def test_request_file_consistency(self):
        """Test that accessing request_file multiple times returns same result."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = 'request.cfg'

        result1 = arguments.request_file
        result2 = arguments.request_file
        result3 = arguments.request_file

        assert result1 == result2 == result3

    def test_request_file_updates_with_output_dir_change(self):
        """Test that request_file reflects changes to output_dir."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output1'
        arguments.output_file_name = 'request.cfg'

        result1 = arguments.request_file
        assert result1 == '/tmp/output1/request.cfg'

        # Change output_dir
        arguments.output_dir = '/tmp/output2'

        result2 = arguments.request_file
        assert result2 == '/tmp/output2/request.cfg'
        assert result1 != result2

    def test_request_file_updates_with_output_file_name_change(self):
        """Test that request_file reflects changes to output_file_name."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = 'request1.cfg'

        result1 = arguments.request_file
        assert result1 == '/tmp/output/request1.cfg'

        # Change output_file_name
        arguments.output_file_name = 'request2.cfg'

        result2 = arguments.request_file
        assert result2 == '/tmp/output/request2.cfg'
        assert result1 != result2

    def test_request_file_with_nested_directories(self):
        """Test request_file with nested directory structure."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/home/user/projects/cdds/output/requests/historical'
        arguments.output_file_name = 'u-ab123_request.cfg'

        result = arguments.request_file

        assert result == '/home/user/projects/cdds/output/requests/historical/u-ab123_request.cfg'

    def test_request_file_with_dot_directories(self):
        """Test request_file with current/parent directory references."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = './output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert result == './output/request.cfg'

    def test_request_file_with_different_file_extensions(self):
        """Test request_file with various file extensions."""
        test_cases = [
            ('request.cfg', '/tmp/output/request.cfg'),
            ('request.conf', '/tmp/output/request.conf'),
            ('request.txt', '/tmp/output/request.txt'),
            ('request.json', '/tmp/output/request.json'),
            ('request', '/tmp/output/request'),
        ]

        for file_name, expected in test_cases:
            arguments = RoseSuiteArguments()
            arguments.output_dir = '/tmp/output'
            arguments.output_file_name = file_name

            result = arguments.request_file

            assert result == expected, f"Failed for file_name: {file_name}"

    def test_request_file_with_special_characters_in_filename(self):
        """Test request_file with special characters in filename."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = 'request_u-ab123_r1i1p1f1.cfg'

        result = arguments.request_file

        assert result == '/tmp/output/request_u-ab123_r1i1p1f1.cfg'

    def test_request_file_with_spaces_in_path(self):
        """Test request_file with spaces in directory path."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/home/user/my documents/output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert result == '/home/user/my documents/output/request.cfg'

    def test_request_file_typical_scenario(self):
        """Test request_file with typical CDDS usage."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/home/user/cylc-run/u-cd456/share/cdds/requests'
        arguments.output_file_name = 'historical_r1i1p1f2_request.cfg'

        result = arguments.request_file

        assert result == '/home/user/cylc-run/u-cd456/share/cdds/requests/historical_r1i1p1f2_request.cfg'
        assert os.path.isabs(result)

    def test_request_file_is_absolute_when_output_dir_is_absolute(self):
        """Test that request_file is absolute when output_dir is absolute."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert os.path.isabs(result)

    def test_request_file_is_relative_when_output_dir_is_relative(self):
        """Test that request_file is relative when output_dir is relative."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = 'output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert not os.path.isabs(result)

    def test_request_file_with_multiple_instances(self):
        """Test that request_file works independently for multiple instances."""
        arguments1 = RoseSuiteArguments()
        arguments1.output_dir = '/tmp/output1'
        arguments1.output_file_name = 'request1.cfg'

        arguments2 = RoseSuiteArguments()
        arguments2.output_dir = '/tmp/output2'
        arguments2.output_file_name = 'request2.cfg'

        result1 = arguments1.request_file
        result2 = arguments2.request_file

        assert result1 == '/tmp/output1/request1.cfg'
        assert result2 == '/tmp/output2/request2.cfg'
        assert result1 != result2

    def test_request_file_returns_string(self):
        """Test that request_file always returns a string."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert isinstance(result, str)

    def test_request_file_non_empty_result(self):
        """Test that request_file returns a non-empty string."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert len(result) > 0

    def test_request_file_contains_both_components(self):
        """Test that request_file contains both output_dir and output_file_name."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/unique/output/directory'
        arguments.output_file_name = 'unique_request_file.cfg'

        result = arguments.request_file

        # Should contain parts of both (accounting for path normalization)
        assert 'unique' in result
        assert 'output' in result
        assert 'directory' in result
        assert 'unique_request_file.cfg' in result

    def test_request_file_with_empty_output_dir(self):
        """Test request_file when output_dir is empty string."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = ''
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        # os.path.join with empty string should just return the file name
        assert result == 'request.cfg'

    def test_request_file_with_empty_output_file_name(self):
        """Test request_file when output_file_name is empty string."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = ''

        result = arguments.request_file

        # os.path.join should handle empty filename
        expected = os.path.join('/tmp/output', '')
        assert result == expected

    def test_request_file_path_separator(self):
        """Test that request_file uses correct path separator for OS."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/tmp/output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        # Should use os.sep (/ on Unix, \ on Windows)
        assert os.sep in result or result.count(os.sep) >= 1

    def test_request_file_with_long_paths(self):
        """Test request_file with very long directory paths."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/very/long/path/to/some/deeply/nested/directory/structure/for/output'
        arguments.output_file_name = 'request_with_very_long_descriptive_name.cfg'

        result = arguments.request_file

        assert result == '/very/long/path/to/some/deeply/nested/directory/structure/for/output/request_with_very_long_descriptive_name.cfg'
        assert len(result) > 80

    def test_request_file_from_user_args_integration(self):
        """Test request_file after creating RoseSuiteArguments from user args."""
        from argparse import Namespace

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
            output_dir='/tmp/test_output',
            output_file_name='test_request.cfg',
            start_date=None,
            end_date=None,
            root_proc_dir=None,
            root_data_dir=None
        )

        arguments = RoseSuiteArguments.from_user_args(command_line_args)
        result = arguments.request_file

        assert result == '/tmp/test_output/test_request.cfg'

    def test_request_file_with_hidden_directory(self):
        """Test request_file with hidden directory (starting with dot)."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/home/user/.cdds/output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        assert result == '/home/user/.cdds/output/request.cfg'

    def test_request_file_platform_agnostic(self):
        """Test that request_file works correctly regardless of platform."""
        arguments = RoseSuiteArguments()
        arguments.output_dir = 'output'
        arguments.output_file_name = 'request.cfg'

        result = arguments.request_file

        # Should work on any platform
        assert isinstance(result, str)
        assert 'output' in result
        assert 'request.cfg' in result
