# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import os
from unittest.mock import patch
from io import StringIO
from cdds.misc.system_information import check_environment_variables


class TestCheckEnvironmentVariables:
    """Tests for check_environment_variables function"""

    def test_all_variables_set_with_valid_paths(self, tmp_path, capsys):
        """Test when all required environment variables are set with valid paths"""
        # Create temporary files for path validation
        etc_dir = tmp_path / "etc"
        etc_dir.mkdir()
        env_command = tmp_path / "env_command.sh"
        env_command.write_text("#!/bin/bash\n")

        env_vars = {
            'CYLC_VERSION': '8.0.0',
            'TZ': 'UTC',
            'CDDS_PLATFORM': 'linux',
            'CDDS_ETC': str(etc_dir),
            'CDDS_ENV_COMMAND': str(env_command),
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Check that all variables are printed
        assert 'CYLC_VERSION: 8.0.0' in captured.out
        assert 'TZ: UTC' in captured.out
        assert 'CDDS_PLATFORM: linux' in captured.out
        assert f'CDDS_ETC: {etc_dir}' in captured.out
        assert f'CDDS_ENV_COMMAND: {env_command}' in captured.out

        # Check no issues are reported
        assert 'Issues detected' not in captured.out

        # Check exit code is 0 (success)
        assert exit_code == 0

    def test_all_variables_unset(self, capsys):
        """Test when all required environment variables are unset"""
        with patch.dict(os.environ, {}, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Check that all variables are shown as None
        assert 'CYLC_VERSION: None' in captured.out
        assert 'TZ: None' in captured.out
        assert 'CDDS_PLATFORM: None' in captured.out
        assert 'CDDS_ETC: None' in captured.out
        assert 'CDDS_ENV_COMMAND: None' in captured.out

        # Check issues are reported
        assert 'Issues detected with environment variables:' in captured.out
        assert "Required environment variable 'CYLC_VERSION' is not set." in captured.out
        assert "Required environment variable 'TZ' is not set." in captured.out
        assert "Required environment variable 'CDDS_PLATFORM' is not set." in captured.out
        assert "Required environment variable 'CDDS_ETC' is not set." in captured.out
        assert "Required environment variable 'CDDS_ENV_COMMAND' is not set." in captured.out

        # Check exit code is 1 (failure)
        assert exit_code == 1

    def test_some_variables_unset(self, tmp_path, capsys):
        """Test when some required environment variables are unset"""
        etc_dir = tmp_path / "etc"
        etc_dir.mkdir()

        env_vars = {
            'CYLC_VERSION': '8.0.0',
            'CDDS_ETC': str(etc_dir),
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Check that set variables are shown
        assert 'CYLC_VERSION: 8.0.0' in captured.out

        # Check that unset variables are shown as None
        assert 'TZ: None' in captured.out
        assert 'CDDS_PLATFORM: None' in captured.out
        assert 'CDDS_ENV_COMMAND: None' in captured.out

        # Check issues are reported
        assert 'Issues detected with environment variables:' in captured.out
        assert "Required environment variable 'TZ' is not set." in captured.out
        assert "Required environment variable 'CDDS_PLATFORM' is not set." in captured.out
        assert "Required environment variable 'CDDS_ENV_COMMAND' is not set." in captured.out

        # CDDS_ETC is set but CDDS_ENV_COMMAND is not, so no path error for CDDS_ENV_COMMAND
        assert "Filepath for environment variable 'CDDS_ENV_COMMAND' is invalid." not in captured.out

        # Check exit code is 1 (failure)
        assert exit_code == 1

    def test_invalid_path_for_cdds_etc(self, tmp_path, capsys):
        """Test when CDDS_ETC has an invalid path"""
        env_vars = {
            'CYLC_VERSION': '8.0.0',
            'TZ': 'UTC',
            'CDDS_PLATFORM': 'linux',
            'CDDS_ETC': '/non/existent/path',
            'CDDS_ENV_COMMAND': '/another/invalid/path',
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Check issues are reported
        assert 'Issues detected with environment variables:' in captured.out
        assert "Filepath for environment variable 'CDDS_ETC' is invalid." in captured.out
        assert "Filepath for environment variable 'CDDS_ENV_COMMAND' is invalid." in captured.out

        # Check exit code is 1 (failure)
        assert exit_code == 1

    def test_valid_cdds_etc_invalid_cdds_env_command(self, tmp_path, capsys):
        """Test when CDDS_ETC is valid but CDDS_ENV_COMMAND is invalid"""
        etc_dir = tmp_path / "etc"
        etc_dir.mkdir()

        env_vars = {
            'CYLC_VERSION': '8.0.0',
            'TZ': 'UTC',
            'CDDS_PLATFORM': 'linux',
            'CDDS_ETC': str(etc_dir),
            'CDDS_ENV_COMMAND': '/non/existent/command.sh',
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Check issues are reported
        assert 'Issues detected with environment variables:' in captured.out
        assert "Filepath for environment variable 'CDDS_ENV_COMMAND' is invalid." in captured.out
        assert "Filepath for environment variable 'CDDS_ETC' is invalid." not in captured.out

        # Check exit code is 1 (failure)
        assert exit_code == 1

    def test_empty_string_variables(self, capsys):
        """Test when environment variables are set to empty strings"""
        env_vars = {
            'CYLC_VERSION': '',
            'TZ': '',
            'CDDS_PLATFORM': '',
            'CDDS_ETC': '',
            'CDDS_ENV_COMMAND': '',
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Empty strings should be treated as unset
        assert 'Issues detected with environment variables:' in captured.out
        assert "Required environment variable 'CYLC_VERSION' is not set." in captured.out
        assert "Required environment variable 'TZ' is not set." in captured.out
        assert "Required environment variable 'CDDS_PLATFORM' is not set." in captured.out
        assert "Required environment variable 'CDDS_ETC' is not set." in captured.out
        assert "Required environment variable 'CDDS_ENV_COMMAND' is not set." in captured.out

        # Empty paths should not trigger path validation (they're caught as unset)
        assert "Filepath for environment variable" not in captured.out

        # Check exit code is 1 (failure)
        assert exit_code == 1

    def test_path_with_environment_variable_expansion(self, tmp_path, capsys):
        """Test path validation with environment variable expansion"""
        base_dir = tmp_path / "base"
        base_dir.mkdir()
        etc_dir = base_dir / "etc"
        etc_dir.mkdir()
        env_command = base_dir / "env_command.sh"
        env_command.write_text("#!/bin/bash\n")

        env_vars = {
            'CYLC_VERSION': '8.0.0',
            'TZ': 'UTC',
            'CDDS_PLATFORM': 'linux',
            'BASE_DIR': str(base_dir),
            'CDDS_ETC': '$BASE_DIR/etc',
            'CDDS_ENV_COMMAND': '$BASE_DIR/env_command.sh',
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Paths should be expanded and validated correctly
        assert 'Issues detected' not in captured.out
        assert exit_code == 0

    def test_path_with_source_prefix(self, tmp_path, capsys):
        """Test path validation when CDDS_ENV_COMMAND starts with 'source '"""
        env_command = tmp_path / "env_command.sh"
        env_command.write_text("#!/bin/bash\n")
        etc_dir = tmp_path / "etc"
        etc_dir.mkdir()

        env_vars = {
            'CYLC_VERSION': '8.0.0',
            'TZ': 'UTC',
            'CDDS_PLATFORM': 'linux',
            'CDDS_ETC': str(etc_dir),
            'CDDS_ENV_COMMAND': f'source {env_command}',
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # The 'source ' prefix should be stripped before path validation
        assert 'Issues detected' not in captured.out
        assert exit_code == 0

    def test_path_with_source_prefix_invalid_path(self, tmp_path, capsys):
        """Test path validation when CDDS_ENV_COMMAND starts with 'source ' but path is invalid"""
        etc_dir = tmp_path / "etc"
        etc_dir.mkdir()

        env_vars = {
            'CYLC_VERSION': '8.0.0',
            'TZ': 'UTC',
            'CDDS_PLATFORM': 'linux',
            'CDDS_ETC': str(etc_dir),
            'CDDS_ENV_COMMAND': 'source /non/existent/command.sh',
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Should detect invalid path even after stripping 'source '
        assert 'Issues detected with environment variables:' in captured.out
        assert "Filepath for environment variable 'CDDS_ENV_COMMAND' is invalid." in captured.out
        assert exit_code == 1

    def test_mixed_issues_unset_and_invalid_paths(self, tmp_path, capsys):
        """Test when both unset variables and invalid paths are present"""
        env_vars = {
            'CYLC_VERSION': '8.0.0',
            # TZ is unset
            'CDDS_PLATFORM': 'linux',
            'CDDS_ETC': '/invalid/path',
            'CDDS_ENV_COMMAND': '/another/invalid/path',
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # Check both types of issues are reported
        assert 'Issues detected with environment variables:' in captured.out
        assert "Required environment variable 'TZ' is not set." in captured.out
        assert "Required environment variable 'CDDS_ENV_COMMAND' is not set." not in captured.out  # It's set, just invalid
        assert "Filepath for environment variable 'CDDS_ETC' is invalid." in captured.out
        assert "Filepath for environment variable 'CDDS_ENV_COMMAND' is invalid." in captured.out

        # Check exit code is 1 (failure)
        assert exit_code == 1

    def test_path_with_source_and_whitespace(self, tmp_path, capsys):
        """Test path validation when CDDS_ENV_COMMAND has 'source ' with extra whitespace"""
        env_command = tmp_path / "env_command.sh"
        env_command.write_text("#!/bin/bash\n")
        etc_dir = tmp_path / "etc"
        etc_dir.mkdir()

        env_vars = {
            'CYLC_VERSION': '8.0.0',
            'TZ': 'UTC',
            'CDDS_PLATFORM': 'linux',
            'CDDS_ETC': str(etc_dir),
            'CDDS_ENV_COMMAND': f'source   {env_command}  ',
        }

        with patch.dict(os.environ, env_vars, clear=True):
            exit_code = check_environment_variables()

        captured = capsys.readouterr()

        # The 'source ' prefix should be stripped and whitespace trimmed
        assert 'Issues detected' not in captured.out
        assert exit_code == 0
