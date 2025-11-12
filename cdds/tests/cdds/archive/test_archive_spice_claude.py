# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.archive.spice module.
"""
import os
import sys
import pytest
from unittest.mock import Mock, patch, call
from cdds.archive.spice import run_store_spice_job
from cdds.common.request.request import Request


class TestRunStoreSpiceJob:
    """Tests for run_store_spice_job function."""

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['/path/to/cdds_store_spice', '/request.conf', '--stream', 'mystream'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_basic_execution(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test run_store_spice_job with basic execution flow."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/log/dir'

        # Execute
        run_store_spice_job(mock_request)

        # Verify plugin was called correctly
        mock_plugin.proc_directory.assert_called_once_with(mock_request)

        # Verify log_directory was called correctly
        mock_log_directory.assert_called_once_with(mock_request, 'archive')

        # Verify write_spice_job_script was called with correct parameters
        expected_script_path = '/proc/dir/archive/cdds_store_spice.sh'
        mock_write_script.assert_called_once()
        actual_script_path = mock_write_script.call_args[0][0]
        assert actual_script_path == expected_script_path

        substitutions = mock_write_script.call_args[0][1]
        assert substitutions['log_directory'] == '/log/dir'
        assert substitutions['component'] == 'transfer'
        assert substitutions['wall_time'] == '06:00:00'
        assert substitutions['queue'] == 'normal'
        assert substitutions['memory'] == '1G'
        assert substitutions['env_setup'] == 'source /path/to/env.sh'
        assert substitutions['command'] == 'cdds_store /request.conf --stream mystream'

        # Verify submit_spice_job_script was called
        mock_submit_script.assert_called_once_with(expected_script_path)

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['/path/to/cdds_store_spice'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'module load cdds'})
    def test_run_store_spice_job_no_additional_arguments(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test run_store_spice_job with no additional command line arguments."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/different/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/different/log/dir'

        # Execute
        run_store_spice_job(mock_request)

        # Verify substitutions
        substitutions = mock_write_script.call_args[0][1]
        assert substitutions['command'] == 'cdds_store '
        assert substitutions['env_setup'] == 'module load cdds'

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', [
        'cdds_store_spice', '/req.conf', '-m', '/vars.txt', '--stream', 's1', '-l', 'log.txt'
    ])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'export PATH=/bin:$PATH'})
    def test_run_store_spice_job_with_multiple_arguments(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test run_store_spice_job with multiple command line arguments."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/test/log'

        # Execute
        run_store_spice_job(mock_request)

        # Verify command includes all arguments
        substitutions = mock_write_script.call_args[0][1]
        expected_command = 'cdds_store /req.conf -m /vars.txt --stream s1 -l log.txt'
        assert substitutions['command'] == expected_command

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['script_name', 'arg1', 'arg2'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source env.sh'})
    def test_run_store_spice_job_script_path_construction(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test that script path is correctly constructed."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/base/proc/directory'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/log'

        # Execute
        run_store_spice_job(mock_request)

        # Verify the script path construction
        expected_script_path = '/base/proc/directory/archive/cdds_store_spice.sh'
        actual_script_path = mock_write_script.call_args[0][0]
        assert actual_script_path == expected_script_path

        # Verify submit was called with same path
        mock_submit_script.assert_called_once_with(expected_script_path)

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['prog'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'env_cmd'})
    def test_run_store_spice_job_uses_constants(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test that run_store_spice_job uses correct constants."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/log'

        # Execute
        run_store_spice_job(mock_request)

        # Verify constants from archive.constants are used
        substitutions = mock_write_script.call_args[0][1]
        assert substitutions['wall_time'] == '06:00:00'  # SPICE_STORE_WALLTIME
        assert substitutions['queue'] == 'normal'  # SPICE_STORE_QUEUE
        assert substitutions['memory'] == '1G'  # SPICE_STORE_MEMORY
        assert substitutions['component'] == 'transfer'

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['cdds_store_spice', '/req.conf'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source setup.sh'})
    def test_run_store_spice_job_log_directory_called_with_archive(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test that log_directory is called with 'archive' component."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/specific/log/dir'

        # Execute
        run_store_spice_job(mock_request)

        # Verify log_directory called with correct arguments
        mock_log_directory.assert_called_once_with(mock_request, 'archive')

        # Verify log directory is in substitutions
        substitutions = mock_write_script.call_args[0][1]
        assert substitutions['log_directory'] == '/specific/log/dir'

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['prog'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'cmd'})
    def test_run_store_spice_job_calls_functions_in_order(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test that run_store_spice_job calls functions in correct order."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/log'

        # Create a mock manager to track call order
        manager = Mock()
        manager.attach_mock(mock_write_script, 'write_script')
        manager.attach_mock(mock_submit_script, 'submit_script')

        # Execute
        run_store_spice_job(mock_request)

        # Verify write_spice_job_script is called before submit_spice_job_script
        expected_calls = [
            call.write_script('/proc/archive/cdds_store_spice.sh', {
                'log_directory': '/log',
                'component': 'transfer',
                'wall_time': '06:00:00',
                'queue': 'normal',
                'memory': '1G',
                'env_setup': 'cmd',
                'command': 'cdds_store ',
            }),
            call.submit_script('/proc/archive/cdds_store_spice.sh'),
        ]
        manager.assert_has_calls(expected_calls, any_order=False)

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['prog', 'arg with spaces', 'arg2'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'env'})
    def test_run_store_spice_job_handles_arguments_with_spaces(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test run_store_spice_job handles command line arguments with spaces."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/log'

        # Execute
        run_store_spice_job(mock_request)

        # Verify command includes arguments (including one with spaces)
        substitutions = mock_write_script.call_args[0][1]
        assert substitutions['command'] == 'cdds_store arg with spaces arg2'

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['prog'])
    @patch.dict(os.environ, {})
    def test_run_store_spice_job_missing_env_variable(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test run_store_spice_job raises KeyError when CDDS_ENV_COMMAND is missing."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/log'

        # Execute and verify exception
        with pytest.raises(KeyError):
            run_store_spice_job(mock_request)

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['prog'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'env'})
    def test_run_store_spice_job_write_script_failure_propagates(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test that exceptions from write_spice_job_script propagate."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/log'
        mock_write_script.side_effect = IOError("Write failed")

        # Execute and verify exception propagates
        with pytest.raises(IOError, match="Write failed"):
            run_store_spice_job(mock_request)

        # Verify submit was not called
        mock_submit_script.assert_not_called()

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch('cdds.archive.spice.sys.argv', ['prog'])
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'env'})
    def test_run_store_spice_job_submit_script_failure_propagates(
        self, mock_plugin_store, mock_log_directory,
        mock_write_script, mock_submit_script
    ):
        """Test that exceptions from submit_spice_job_script propagate."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_log_directory.return_value = '/log'
        mock_submit_script.side_effect = RuntimeError("Submit failed")

        # Execute and verify exception propagates
        with pytest.raises(RuntimeError, match="Submit failed"):
            run_store_spice_job(mock_request)

        # Verify write was called
        mock_write_script.assert_called_once()
