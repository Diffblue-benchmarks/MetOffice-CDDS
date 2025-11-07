# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`get_approved_variables` in :mod:`cdds.archive.store`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.store import get_approved_variables


class TestGetApprovedVariables(unittest.TestCase):
    """
    Tests for :func:`get_approved_variables` in :mod:`cdds.archive.store`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create a mock request object
        self.mock_request = MagicMock()

        self.mip_approved_variables_path = '/path/to/approved_vars.txt'
        self.selected_stream = 'ap5'

        # Sample approved variables data
        self.approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'out_var_name': 'tas'
            },
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/pr',
                'out_var_name': 'pr'
            }
        ]

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    def test_get_approved_variables_with_supplied_path(
            self, mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables with supplied path."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function with supplied path
        result = get_approved_variables(
            self.mock_request, self.mip_approved_variables_path, None)

        # Verify read_approved_vars_from_file was called with the supplied path
        mock_read_approved_vars.assert_called_once_with(self.mip_approved_variables_path)

        # Verify result
        self.assertEqual(len(result), 2)
        self.assertEqual(result, self.approved_variables)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    def test_get_approved_variables_logs_supplied_path(
            self, mock_read_approved_vars, mock_get_logger):
        """Test that get_approved_variables logs when using supplied path."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function with supplied path
        result = get_approved_variables(
            self.mock_request, self.mip_approved_variables_path, None)

        # Verify logger.info was called with the path
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any(self.mip_approved_variables_path in str(call) for call in info_calls))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_searches_proc_directory_when_no_path(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables searches proc directory when no path supplied."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_20250101.txt'
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function without supplied path
        result = get_approved_variables(self.mock_request, None, None)

        # Verify get_most_recent_file was called
        mock_get_most_recent_file.assert_called_once()
        call_args = mock_get_most_recent_file.call_args[0]
        self.assertEqual(call_args[0], '/proc/dir/qualitycheck')
        self.assertEqual(call_args[1], 'approved_variables')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_uses_stream_prefix_when_selected_stream_provided(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables uses stream-specific prefix when selected_stream provided."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_ap5_20250101.txt'
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function with selected_stream
        result = get_approved_variables(self.mock_request, None, 'ap5')

        # Verify get_most_recent_file was called with stream-specific prefix
        mock_get_most_recent_file.assert_called_once()
        call_args = mock_get_most_recent_file.call_args[0]
        self.assertEqual(call_args[0], '/proc/dir/qualitycheck')
        self.assertEqual(call_args[1], 'approved_variables_ap5')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_uses_correct_regex_with_selected_stream(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables uses stream regex when selected_stream provided."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_ap5_20250101.txt'
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function with selected_stream
        result = get_approved_variables(self.mock_request, None, 'ap5')

        # Verify get_most_recent_file was called with stream regex
        mock_get_most_recent_file.assert_called_once()
        call_args = mock_get_most_recent_file.call_args[0]
        # The third argument is the regex pattern
        # APPROVED_VARS_FILENAME_STREAM_REGEX is used
        self.assertIn('approved_variables_', call_args[2])

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_raises_error_when_no_file_found(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables raises RuntimeError when no file found."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # get_most_recent_file returns None (no file found)
        mock_get_most_recent_file.return_value = None

        # Call the function and expect RuntimeError
        with self.assertRaises(RuntimeError) as context:
            get_approved_variables(self.mock_request, None, None)

        # Verify error message
        self.assertIn('No approved variables file found', str(context.exception))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_logs_critical_when_no_file_found(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables logs critical error when no file found."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = None

        # Call the function and expect RuntimeError
        with self.assertRaises(RuntimeError):
            get_approved_variables(self.mock_request, None, None)

        # Verify logger.critical was called
        self.assertTrue(mock_logger.critical.called)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_logs_proc_directory_path(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables logs path when using proc directory."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        found_path = '/proc/dir/qualitycheck/approved_variables_20250101.txt'
        mock_get_most_recent_file.return_value = found_path
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function
        result = get_approved_variables(self.mock_request, None, None)

        # Verify logger.info was called with the found path
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any(found_path in str(call) for call in info_calls))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_reads_found_file(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables reads the file found in proc directory."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        found_path = '/proc/dir/qualitycheck/approved_variables_20250101.txt'
        mock_get_most_recent_file.return_value = found_path
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function
        result = get_approved_variables(self.mock_request, None, None)

        # Verify read_approved_vars_from_file was called with the found path
        mock_read_approved_vars.assert_called_once_with(found_path)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    def test_get_approved_variables_with_empty_string_path(
            self, mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables with empty string path (falsy)."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Empty string is falsy, so should trigger proc directory search
        # But we need to mock the proc directory search components
        with patch('cdds.archive.store.get_most_recent_file') as mock_get_most_recent_file, \
             patch('cdds.archive.store.PluginStore') as mock_plugin_store:

            mock_plugin = MagicMock()
            mock_plugin.proc_directory.return_value = '/proc/dir'
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_20250101.txt'
            mock_read_approved_vars.return_value = self.approved_variables.copy()

            # Call with empty string
            result = get_approved_variables(self.mock_request, '', None)

            # Verify it searched in proc directory (empty string is falsy)
            mock_get_most_recent_file.assert_called_once()

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_returns_list(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test that get_approved_variables returns a list."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_read_approved_vars.return_value = []

        # Call the function with supplied path
        result = get_approved_variables(
            self.mock_request, self.mip_approved_variables_path, None)

        # Verify return type
        self.assertIsInstance(result, list)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_returns_empty_list_when_file_empty(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables returns empty list when file is empty."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_20250101.txt'
        mock_read_approved_vars.return_value = []

        # Call the function
        result = get_approved_variables(self.mock_request, None, None)

        # Verify empty list returned
        self.assertEqual(result, [])
        self.assertEqual(len(result), 0)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_with_none_selected_stream(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables with None selected_stream uses general regex."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_20250101.txt'
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function with None selected_stream
        result = get_approved_variables(self.mock_request, None, None)

        # Verify get_most_recent_file was called with general prefix
        mock_get_most_recent_file.assert_called_once()
        call_args = mock_get_most_recent_file.call_args[0]
        self.assertEqual(call_args[1], 'approved_variables')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_calls_plugin_proc_directory(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables calls plugin.proc_directory with request."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_20250101.txt'
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function
        result = get_approved_variables(self.mock_request, None, None)

        # Verify plugin.proc_directory was called with request
        mock_plugin.proc_directory.assert_called_once_with(self.mock_request)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_searches_qualitycheck_subdirectory(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables searches in qualitycheck subdirectory."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_20250101.txt'
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function
        result = get_approved_variables(self.mock_request, None, None)

        # Verify get_most_recent_file was called with qualitycheck subdirectory
        mock_get_most_recent_file.assert_called_once()
        call_args = mock_get_most_recent_file.call_args[0]
        self.assertIn('qualitycheck', call_args[0])
        self.assertTrue(call_args[0].endswith('qualitycheck'))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    def test_get_approved_variables_with_supplied_path_ignores_selected_stream(
            self, mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables with supplied path ignores selected_stream parameter."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Call the function with both supplied path and selected_stream
        result = get_approved_variables(
            self.mock_request, self.mip_approved_variables_path, 'ap5')

        # Verify read_approved_vars_from_file was called with the supplied path
        # (selected_stream should be ignored when path is supplied)
        mock_read_approved_vars.assert_called_once_with(self.mip_approved_variables_path)

        # Verify result
        self.assertEqual(len(result), 2)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_with_different_stream_ids(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables with different stream IDs."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_read_approved_vars.return_value = self.approved_variables.copy()

        # Test with different stream IDs
        for stream_id in ['ap5', 'ap6', 'ap7']:
            with self.subTest(stream_id=stream_id):
                mock_get_most_recent_file.return_value = f'/proc/dir/qualitycheck/approved_variables_{stream_id}_20250101.txt'

                result = get_approved_variables(self.mock_request, None, stream_id)

                # Verify correct prefix was used
                call_args = mock_get_most_recent_file.call_args[0]
                self.assertEqual(call_args[1], f'approved_variables_{stream_id}')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.PluginStore')
    def test_get_approved_variables_preserves_order_from_file(
            self, mock_plugin_store, mock_get_most_recent_file,
            mock_read_approved_vars, mock_get_logger):
        """Test get_approved_variables preserves order from read_approved_vars_from_file."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_plugin = MagicMock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_most_recent_file.return_value = '/proc/dir/qualitycheck/approved_variables_20250101.txt'

        # Return variables in specific order
        ordered_vars = [
            {'variable_id': 'hus', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/hus', 'out_var_name': 'hus'},
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/tas', 'out_var_name': 'tas'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/pr', 'out_var_name': 'pr'}
        ]
        mock_read_approved_vars.return_value = ordered_vars

        # Call the function
        result = get_approved_variables(self.mock_request, None, None)

        # Verify order is preserved
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['variable_id'], 'hus')
        self.assertEqual(result[1]['variable_id'], 'tas')
        self.assertEqual(result[2]['variable_id'], 'pr')


if __name__ == '__main__':
    unittest.main()
