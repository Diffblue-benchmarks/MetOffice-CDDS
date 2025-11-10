"""Tests for cdds.archive.spice.run_store_spice_job function."""
import os
import sys
import unittest
from unittest.mock import Mock, patch, MagicMock, call

from cdds.archive.spice import run_store_spice_job


class TestRunStoreSpiceJob(unittest.TestCase):
    """Test suite for run_store_spice_job function."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_request = Mock()
        self.mock_plugin = Mock()
        self.proc_directory = '/path/to/proc/directory'
        self.component_directory = os.path.join(self.proc_directory, 'archive')
        self.job_script_path = os.path.join(self.component_directory, 'cdds_store_spice.sh')
        self.log_directory_path = '/path/to/logs/archive'

        # Mock plugin methods
        self.mock_plugin.proc_directory.return_value = self.proc_directory

        # Store original sys.argv to restore later
        self.original_argv = sys.argv.copy()

    def tearDown(self):
        """Clean up after tests."""
        # Restore original sys.argv
        sys.argv = self.original_argv

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_basic_execution(self, mock_plugin_store, mock_log_directory,
                                                   mock_write_script, mock_submit_script):
        """Test run_store_spice_job with basic execution."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg']

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify plugin was called correctly
        mock_plugin_store.instance.assert_called_once()
        mock_plugin_store.instance.return_value.get_plugin.assert_called_once()
        self.mock_plugin.proc_directory.assert_called_once_with(self.mock_request)

        # Verify log_directory was called
        mock_log_directory.assert_called_once_with(self.mock_request, 'archive')

        # Verify write_spice_job_script was called with correct arguments
        mock_write_script.assert_called_once()
        call_args = mock_write_script.call_args
        self.assertEqual(call_args[0][0], self.job_script_path)
        substitutions = call_args[0][1]
        self.assertEqual(substitutions['log_directory'], self.log_directory_path)
        self.assertEqual(substitutions['component'], 'transfer')
        self.assertEqual(substitutions['wall_time'], '06:00:00')
        self.assertEqual(substitutions['queue'], 'normal')
        self.assertEqual(substitutions['memory'], '1G')
        self.assertEqual(substitutions['env_setup'], 'source /path/to/env.sh')
        self.assertIn('cdds_store', substitutions['command'])

        # Verify submit_spice_job_script was called
        mock_submit_script.assert_called_once_with(self.job_script_path)

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_with_multiple_arguments(self, mock_plugin_store, mock_log_directory,
                                                          mock_write_script, mock_submit_script):
        """Test run_store_spice_job passes through multiple command line arguments."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg', '--stream', 'ap5', '-m', 'approved_vars.txt']

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify write_spice_job_script was called with arguments passed through
        mock_write_script.assert_called_once()
        substitutions = mock_write_script.call_args[0][1]
        command = substitutions['command']
        self.assertIn('test_request.cfg', command)
        self.assertIn('--stream', command)
        self.assertIn('ap5', command)
        self.assertIn('-m', command)
        self.assertIn('approved_vars.txt', command)

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'module load cdds'})
    def test_run_store_spice_job_uses_env_command(self, mock_plugin_store, mock_log_directory,
                                                    mock_write_script, mock_submit_script):
        """Test run_store_spice_job uses CDDS_ENV_COMMAND from environment."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg']

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify env_setup includes the environment command
        substitutions = mock_write_script.call_args[0][1]
        self.assertEqual(substitutions['env_setup'], 'module load cdds')

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_constructs_correct_paths(self, mock_plugin_store, mock_log_directory,
                                                            mock_write_script, mock_submit_script):
        """Test run_store_spice_job constructs correct directory and file paths."""
        # Set up mocks with a different proc_directory
        different_proc_dir = '/another/proc/path'
        self.mock_plugin.proc_directory.return_value = different_proc_dir
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg']

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify correct path construction
        expected_component_dir = os.path.join(different_proc_dir, 'archive')
        expected_job_script_path = os.path.join(expected_component_dir, 'cdds_store_spice.sh')
        mock_write_script.assert_called_once()
        actual_job_script_path = mock_write_script.call_args[0][0]
        self.assertEqual(actual_job_script_path, expected_job_script_path)

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_uses_correct_constants(self, mock_plugin_store, mock_log_directory,
                                                          mock_write_script, mock_submit_script):
        """Test run_store_spice_job uses correct constant values."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg']

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify constant values are used correctly
        substitutions = mock_write_script.call_args[0][1]
        # From SPICE_STORE_WALLTIME
        self.assertEqual(substitutions['wall_time'], '06:00:00')
        # From SPICE_STORE_QUEUE
        self.assertEqual(substitutions['queue'], 'normal')
        # From SPICE_STORE_MEMORY
        self.assertEqual(substitutions['memory'], '1G')
        # Component should be 'transfer'
        self.assertEqual(substitutions['component'], 'transfer')

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_with_no_extra_arguments(self, mock_plugin_store, mock_log_directory,
                                                           mock_write_script, mock_submit_script):
        """Test run_store_spice_job with only the script name in argv."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice']

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify command is formed with empty args
        substitutions = mock_write_script.call_args[0][1]
        command = substitutions['command']
        # Should just be 'cdds_store ' with empty args
        self.assertEqual(command, 'cdds_store ')

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_calls_functions_in_order(self, mock_plugin_store, mock_log_directory,
                                                            mock_write_script, mock_submit_script):
        """Test run_store_spice_job calls functions in correct order."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg']

        # Create a call order tracker
        call_order = []
        mock_write_script.side_effect = lambda *args, **kwargs: call_order.append('write')
        mock_submit_script.side_effect = lambda *args, **kwargs: call_order.append('submit')

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify write is called before submit
        self.assertEqual(call_order, ['write', 'submit'])

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_with_special_characters_in_arguments(self, mock_plugin_store,
                                                                        mock_log_directory,
                                                                        mock_write_script,
                                                                        mock_submit_script):
        """Test run_store_spice_job handles special characters in arguments."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg', '--comment', 'Test with spaces']

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify arguments with spaces are preserved
        substitutions = mock_write_script.call_args[0][1]
        command = substitutions['command']
        self.assertIn('Test with spaces', command)

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_log_directory_called_with_archive(self, mock_plugin_store,
                                                                     mock_log_directory,
                                                                     mock_write_script,
                                                                     mock_submit_script):
        """Test run_store_spice_job calls log_directory with 'archive' component."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg']

        # Execute the function
        run_store_spice_job(self.mock_request)

        # Verify log_directory was called with correct arguments
        mock_log_directory.assert_called_once_with(self.mock_request, 'archive')

    @patch('cdds.archive.spice.submit_spice_job_script')
    @patch('cdds.archive.spice.write_spice_job_script')
    @patch('cdds.archive.spice.log_directory')
    @patch('cdds.archive.spice.PluginStore')
    @patch.dict(os.environ, {'CDDS_ENV_COMMAND': 'source /path/to/env.sh'})
    def test_run_store_spice_job_returns_none(self, mock_plugin_store, mock_log_directory,
                                                mock_write_script, mock_submit_script):
        """Test run_store_spice_job returns None."""
        # Set up mocks
        mock_plugin_store.instance.return_value.get_plugin.return_value = self.mock_plugin
        mock_log_directory.return_value = self.log_directory_path
        sys.argv = ['cdds_store_spice', 'test_request.cfg']

        # Execute the function
        result = run_store_spice_job(self.mock_request)

        # Verify return value is None
        self.assertIsNone(result)


if __name__ == '__main__':
    unittest.main()
