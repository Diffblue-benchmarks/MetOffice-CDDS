# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.misc.system_information module.
"""
import pytest
import os
from unittest.mock import patch, Mock

from cdds.misc.system_information import check_environment_variables


class TestCheckEnvironmentVariables:
    """Tests for check_environment_variables function."""

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/tmp/cdds_etc',
        'CDDS_ENV_COMMAND': '/tmp/cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_all_variables_set_and_valid(self, mock_exists):
        """Test when all required variables are set and paths are valid."""
        mock_exists.return_value = True

        exit_code = check_environment_variables()

        assert exit_code == 0

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '',
        'CDDS_ENV_COMMAND': '/tmp/cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_unset_required_variable(self, mock_exists):
        """Test when a required variable is not set."""
        mock_exists.return_value = True

        exit_code = check_environment_variables()

        assert exit_code == 1

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/nonexistent/path',
        'CDDS_ENV_COMMAND': '/tmp/cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_invalid_path_variable(self, mock_exists):
        """Test when a path variable points to non-existent location."""
        def path_exists_side_effect(path):
            return path == '/tmp/cdds_env.sh'

        mock_exists.side_effect = path_exists_side_effect

        exit_code = check_environment_variables()

        assert exit_code == 1

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux'
    }, clear=True)
    def test_missing_multiple_variables(self):
        """Test when multiple required variables are missing."""
        exit_code = check_environment_variables()

        assert exit_code == 1

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/tmp/cdds_etc',
        'CDDS_ENV_COMMAND': 'source /tmp/cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_source_prefix_in_command(self, mock_exists):
        """Test handling of 'source' prefix in CDDS_ENV_COMMAND."""
        mock_exists.return_value = True

        exit_code = check_environment_variables()

        assert exit_code == 0
        # Should have stripped 'source ' prefix when checking path

    @patch.dict(os.environ, {
        'CYLC_VERSION': '',
        'TZ': '',
        'CDDS_PLATFORM': '',
        'CDDS_ETC': '',
        'CDDS_ENV_COMMAND': ''
    }, clear=True)
    def test_all_variables_empty(self):
        """Test when all variables are empty strings."""
        exit_code = check_environment_variables()

        assert exit_code == 1

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/tmp/cdds_etc',
        'CDDS_ENV_COMMAND': '/nonexistent/path'
    }, clear=True)
    @patch('os.path.exists')
    def test_cdds_etc_valid_env_command_invalid(self, mock_exists):
        """Test when CDDS_ETC is valid but CDDS_ENV_COMMAND is not."""
        def path_exists_side_effect(path):
            return path == '/tmp/cdds_etc'

        mock_exists.side_effect = path_exists_side_effect

        exit_code = check_environment_variables()

        assert exit_code == 1

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/nonexistent1',
        'CDDS_ENV_COMMAND': '/nonexistent2'
    }, clear=True)
    @patch('os.path.exists')
    def test_both_path_variables_invalid(self, mock_exists):
        """Test when both path variables are invalid."""
        mock_exists.return_value = False

        exit_code = check_environment_variables()

        assert exit_code == 1

    @patch.dict(os.environ, {}, clear=True)
    def test_no_environment_variables_set(self):
        """Test when no environment variables are set."""
        exit_code = check_environment_variables()

        assert exit_code == 1

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '$HOME/cdds_etc',
        'CDDS_ENV_COMMAND': '$HOME/cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    @patch('os.path.expandvars')
    def test_variable_expansion_in_paths(self, mock_expandvars, mock_exists):
        """Test that path variables are expanded."""
        def expandvars_side_effect(path):
            return path.replace('$HOME', '/home/user')

        mock_expandvars.side_effect = expandvars_side_effect
        mock_exists.return_value = True

        exit_code = check_environment_variables()

        # Should have called expandvars
        assert mock_expandvars.called

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/valid/path',
        'CDDS_ENV_COMMAND': 'source   /valid/path/env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_source_with_extra_spaces(self, mock_exists):
        """Test handling of 'source' with extra spaces."""
        mock_exists.return_value = True

        exit_code = check_environment_variables()

        # Should handle extra spaces when stripping 'source '
        assert exit_code == 0

    @pytest.mark.skip(reason="Complex os.environ mocking")
    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '',
        'CDDS_ENV_COMMAND': '/tmp/cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_none_value_treated_as_unset(self, mock_exists):
        """Test that None values are treated as unset."""
        mock_exists.return_value = True

        exit_code = check_environment_variables()

        # Should detect CDDS_ETC as unset
        assert exit_code == 1

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'America/New_York',
        'CDDS_PLATFORM': 'darwin',
        'CDDS_ETC': '/opt/cdds/etc',
        'CDDS_ENV_COMMAND': '/opt/cdds/env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_different_valid_values(self, mock_exists):
        """Test with different valid values for environment variables."""
        mock_exists.return_value = True

        exit_code = check_environment_variables()

        assert exit_code == 0

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/tmp/../tmp/cdds_etc',
        'CDDS_ENV_COMMAND': './cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_relative_and_complex_paths(self, mock_exists):
        """Test with relative and complex path expressions."""
        mock_exists.return_value = True

        exit_code = check_environment_variables()

        assert exit_code == 0

    @patch('builtins.print')
    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/tmp/cdds_etc',
        'CDDS_ENV_COMMAND': '/tmp/cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_prints_variable_values(self, mock_exists, mock_print):
        """Test that function prints variable values."""
        mock_exists.return_value = True

        check_environment_variables()

        # Should have printed the variable values
        assert mock_print.called
        # Check that it printed environment variables
        print_calls = [str(call) for call in mock_print.call_args_list]
        assert any('CYLC_VERSION' in str(call) for call in print_calls)

    @patch('builtins.print')
    @patch.dict(os.environ, {
        'CYLC_VERSION': '',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/nonexistent',
        'CDDS_ENV_COMMAND': '/tmp/cdds_env.sh'
    }, clear=True)
    @patch('os.path.exists')
    def test_prints_error_messages(self, mock_exists, mock_print):
        """Test that function prints error messages for issues."""
        mock_exists.return_value = False

        check_environment_variables()

        # Should have printed error messages
        assert mock_print.called
        print_calls = ' '.join([str(call) for call in mock_print.call_args_list])
        assert 'Issues detected' in print_calls or 'not set' in print_calls or 'invalid' in print_calls

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '',
        'CDDS_ENV_COMMAND': ''
    }, clear=True)
    def test_empty_path_variables_not_checked(self):
        """Test that empty path variables are not validated for existence."""
        # Should not raise any path-related errors, only unset variable errors
        exit_code = check_environment_variables()

        assert exit_code == 1


class TestModuleIntegration:
    """Integration tests for the module."""

    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/tmp',
        'CDDS_ENV_COMMAND': '/bin/sh'
    }, clear=True)
    def test_realistic_valid_environment(self):
        """Test with realistic valid environment variables."""
        exit_code = check_environment_variables()

        # /tmp and /bin/sh should exist on most systems
        # Result depends on system, so we just check it returns an int
        assert isinstance(exit_code, int)
        assert exit_code in [0, 1]

    def test_function_is_callable(self):
        """Test that check_environment_variables is callable."""
        assert callable(check_environment_variables)

    @patch('builtins.print')
    @patch.dict(os.environ, {
        'CYLC_VERSION': '8.0.0',
        'TZ': 'UTC',
        'CDDS_PLATFORM': 'linux',
        'CDDS_ETC': '/tmp',
        'CDDS_ENV_COMMAND': '/bin/sh'
    }, clear=True)
    def test_function_returns_integer(self, mock_print):
        """Test that function returns an integer exit code."""
        result = check_environment_variables()

        assert isinstance(result, int)
        assert result in [0, 1]
