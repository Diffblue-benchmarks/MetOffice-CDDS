# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.spice module.
"""
import os
import sys
from unittest.mock import MagicMock, Mock, call, patch

import pytest

from cdds.archive.spice import run_store_spice_job
from cdds.archive.constants import (
    SPICE_STORE_MEMORY,
    SPICE_STORE_QUEUE,
    SPICE_STORE_SCRIPT_NAME,
    SPICE_STORE_WALLTIME,
    STORE_COMMAND,
)


class TestRunStoreSpiceJob:
    """Tests for run_store_spice_job function."""

    def test_run_store_spice_job_basic_execution(self, monkeypatch):
        """Test that run_store_spice_job executes with basic mocked dependencies."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store', '--arg1', '--arg2'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify PluginStore was called correctly
            mock_ps_class.instance.assert_called_once()
            mock_plugin_store.get_plugin.assert_called_once()

            # Verify plugin.proc_directory was called with request
            mock_plugin.proc_directory.assert_called_once_with(mock_request)

            # Verify write_spice_job_script was called
            assert mock_write_spice_job_script.call_count == 1

            # Verify submit_spice_job_script was called
            assert mock_submit_spice_job_script.call_count == 1

    def test_run_store_spice_job_correct_job_script_path(self, monkeypatch):
        """Test that run_store_spice_job constructs correct job script path."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify submit_spice_job_script was called with correct path
            expected_path = os.path.join("/test/proc/directory", "archive", SPICE_STORE_SCRIPT_NAME)
            mock_submit_spice_job_script.assert_called_once_with(expected_path)

    def test_run_store_spice_job_correct_substitutions(self, monkeypatch):
        """Test that run_store_spice_job passes correct substitutions to write_spice_job_script."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store', '--arg1', 'value1'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify write_spice_job_script was called with correct substitutions
            expected_job_script_path = os.path.join(
                "/test/proc/directory", "archive", SPICE_STORE_SCRIPT_NAME
            )
            expected_substitutions = {
                'log_directory': '/test/log/directory',
                'component': 'transfer',
                'wall_time': SPICE_STORE_WALLTIME,
                'queue': SPICE_STORE_QUEUE,
                'memory': SPICE_STORE_MEMORY,
                'env_setup': 'source /path/to/env',
                'command': 'cdds_store --arg1 value1',
            }

            mock_write_spice_job_script.assert_called_once_with(
                expected_job_script_path, expected_substitutions
            )

    def test_run_store_spice_job_pass_through_args_empty(self, monkeypatch):
        """Test that run_store_spice_job handles empty pass_through_args correctly."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv with no arguments
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify the command in substitutions has no args
            call_args = mock_write_spice_job_script.call_args
            substitutions = call_args[0][1]
            assert substitutions['command'] == 'cdds_store '

    def test_run_store_spice_job_pass_through_args_multiple(self, monkeypatch):
        """Test that run_store_spice_job handles multiple pass_through_args correctly."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv with multiple arguments
        monkeypatch.setattr(sys, 'argv', ['cdds_store', '--arg1', 'val1', '--arg2', 'val2'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify the command in substitutions has all args
            call_args = mock_write_spice_job_script.call_args
            substitutions = call_args[0][1]
            assert substitutions['command'] == 'cdds_store --arg1 val1 --arg2 val2'

    def test_run_store_spice_job_log_directory_called_correctly(self, monkeypatch):
        """Test that run_store_spice_job calls log_directory with correct arguments."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify log_directory was called with correct arguments
            mock_log_directory.assert_called_once_with(mock_request, 'archive')

    def test_run_store_spice_job_component_directory_construction(self, monkeypatch):
        """Test that run_store_spice_job constructs component_directory correctly."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        proc_dir = "/custom/proc/path"
        mock_plugin.proc_directory.return_value = proc_dir

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify job script path includes component_directory
            expected_path = os.path.join(proc_dir, "archive", SPICE_STORE_SCRIPT_NAME)
            mock_submit_spice_job_script.assert_called_once_with(expected_path)

    def test_run_store_spice_job_uses_constants_correctly(self, monkeypatch):
        """Test that run_store_spice_job uses constants from constants module correctly."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify the constants are used in substitutions
            call_args = mock_write_spice_job_script.call_args
            substitutions = call_args[0][1]

            assert substitutions['wall_time'] == SPICE_STORE_WALLTIME
            assert substitutions['queue'] == SPICE_STORE_QUEUE
            assert substitutions['memory'] == SPICE_STORE_MEMORY
            assert substitutions['component'] == 'transfer'

    def test_run_store_spice_job_env_command_used(self, monkeypatch):
        """Test that run_store_spice_job uses CDDS_ENV_COMMAND environment variable."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set custom environment variable
        custom_env_command = 'module load custom_env && source /custom/path'
        monkeypatch.setenv('CDDS_ENV_COMMAND', custom_env_command)

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify the env_setup in substitutions uses the environment variable
            call_args = mock_write_spice_job_script.call_args
            substitutions = call_args[0][1]
            assert substitutions['env_setup'] == custom_env_command

    def test_run_store_spice_job_store_command_format(self, monkeypatch):
        """Test that run_store_spice_job formats STORE_COMMAND correctly."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv with specific arguments
        test_args = ['cdds_store', '--config', 'test.yaml', '--verbose']
        monkeypatch.setattr(sys, 'argv', test_args)

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify the command is formatted correctly
            call_args = mock_write_spice_job_script.call_args
            substitutions = call_args[0][1]
            expected_command = STORE_COMMAND.format(args='--config test.yaml --verbose')
            assert substitutions['command'] == expected_command

    def test_run_store_spice_job_function_call_order(self, monkeypatch):
        """Test that run_store_spice_job calls functions in the correct order."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        call_order = []

        def track_write(*args, **kwargs):
            call_order.append('write')

        def track_submit(*args, **kwargs):
            call_order.append('submit')

        mock_write_spice_job_script = Mock(side_effect=track_write)
        mock_submit_spice_job_script = Mock(side_effect=track_submit)

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify write is called before submit
            assert call_order == ['write', 'submit']

    def test_run_store_spice_job_returns_none(self, monkeypatch):
        """Test that run_store_spice_job returns None."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            result = run_store_spice_job(mock_request)

            # Verify the function returns None
            assert result is None

    def test_run_store_spice_job_all_substitution_keys_present(self, monkeypatch):
        """Test that all required substitution keys are present in the dictionary."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify all required substitution keys are present
            call_args = mock_write_spice_job_script.call_args
            substitutions = call_args[0][1]

            expected_keys = {
                'log_directory', 'component', 'wall_time',
                'queue', 'memory', 'env_setup', 'command'
            }
            assert set(substitutions.keys()) == expected_keys

    def test_run_store_spice_job_substitution_values_are_strings(self, monkeypatch):
        """Test that all substitution values are strings."""
        # Setup mocks
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/test/proc/directory"

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        mock_write_spice_job_script = Mock()
        mock_submit_spice_job_script = Mock()

        # Set environment variable
        monkeypatch.setenv('CDDS_ENV_COMMAND', 'source /path/to/env')

        # Patch sys.argv
        monkeypatch.setattr(sys, 'argv', ['cdds_store'])

        # Patch the dependencies
        with patch('cdds.archive.spice.PluginStore') as mock_ps_class, \
             patch('cdds.archive.spice.write_spice_job_script', mock_write_spice_job_script), \
             patch('cdds.archive.spice.submit_spice_job_script', mock_submit_spice_job_script), \
             patch('cdds.archive.spice.log_directory') as mock_log_directory:

            mock_ps_class.instance.return_value = mock_plugin_store
            mock_log_directory.return_value = "/test/log/directory"

            # Execute the function
            run_store_spice_job(mock_request)

            # Verify all substitution values are strings
            call_args = mock_write_spice_job_script.call_args
            substitutions = call_args[0][1]

            for key, value in substitutions.items():
                assert isinstance(value, str), f"Substitution '{key}' has non-string value: {type(value)}"
