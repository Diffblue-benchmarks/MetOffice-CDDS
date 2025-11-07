# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`retrieve_file_paths` in :mod:`cdds.archive.store`.
"""
import os
import tempfile
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.store import retrieve_file_paths
from cdds.archive.exception import NoDataToArchiveError


class TestRetrieveFilePaths(unittest.TestCase):
    """
    Tests for :func:`retrieve_file_paths` in :mod:`cdds.archive.store`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create a mock request object
        self.mock_request = MagicMock()

        # Create temporary directory for test files
        self.test_dir = tempfile.mkdtemp()

        # Sample approved variables
        self.sample_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': os.path.join(self.test_dir, 'Amon', 'tas'),
                'out_var_name': 'tas',
                'frequency': 'mon'
            }
        ]

    def tearDown(self):
        """Clean up test files."""
        # Remove test directory and files
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def _create_test_directory_with_files(self, var_dict, filenames):
        """Helper to create directory structure with files."""
        output_dir = var_dict['output_dir']
        os.makedirs(output_dir, exist_ok=True)
        for filename in filenames:
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w') as f:
                f.write('test data')
        return output_dir

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_returns_list(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths returns a list."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with files
        self._create_test_directory_with_files(self.sample_variables[0], ['tas_file1.nc'])

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify return type
        self.assertIsInstance(result, list)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_adds_mip_output_files_field(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths adds mip_output_files field to var_dict."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with files
        filenames = ['tas_file1.nc', 'tas_file2.nc']
        self._create_test_directory_with_files(self.sample_variables[0], filenames)

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify mip_output_files field is added
        self.assertEqual(len(result), 1)
        self.assertIn('mip_output_files', result[0])
        self.assertIsInstance(result[0]['mip_output_files'], list)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_adds_date_range_field(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths adds date_range field to var_dict."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with files
        self._create_test_directory_with_files(self.sample_variables[0], ['tas_file1.nc'])

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify date_range field is added
        self.assertEqual(len(result), 1)
        self.assertIn('date_range', result[0])
        self.assertEqual(result[0]['date_range'], ('2000-01-01', '2000-12-31'))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_includes_full_file_paths(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths includes full paths to files."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with files
        filenames = ['tas_file1.nc']
        output_dir = self._create_test_directory_with_files(self.sample_variables[0], filenames)

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify full paths are included
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]['mip_output_files']), 1)
        expected_path = os.path.join(output_dir, 'tas_file1.nc')
        self.assertEqual(result[0]['mip_output_files'][0], expected_path)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_filters_files_using_is_relevant_for_archiving(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths filters files using is_relevant_for_archiving."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        # Only first file is relevant
        mock_model_file_info.is_relevant_for_archiving.side_effect = lambda req, var_dict, fname: fname == 'tas_file1.nc'
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with multiple files
        filenames = ['tas_file1.nc', 'tas_file2.nc', 'other_file.txt']
        self._create_test_directory_with_files(self.sample_variables[0], filenames)

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify only relevant file is included
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]['mip_output_files']), 1)
        self.assertTrue(result[0]['mip_output_files'][0].endswith('tas_file1.nc'))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_raises_error_when_no_valid_variables(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths raises NoDataToArchiveError when no valid variables."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Don't create the directory, so variable is invalid
        # Call the function and expect NoDataToArchiveError
        with self.assertRaises(NoDataToArchiveError) as context:
            retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify error message
        self.assertIn('No data found to archive', str(context.exception))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_logs_critical_when_no_valid_variables(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths logs critical when no valid variables."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Don't create the directory
        # Call the function and expect NoDataToArchiveError
        with self.assertRaises(NoDataToArchiveError):
            retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify logger.critical was called
        self.assertTrue(mock_logger.critical.called)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_logs_critical_for_problem_variables(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths logs critical for problem variables."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create two variables, only create directory for first
        var1 = self.sample_variables[0].copy()
        var2 = {
            'variable_id': 'pr',
            'mip_table_id': 'Amon',
            'output_dir': os.path.join(self.test_dir, 'Amon', 'pr'),
            'out_var_name': 'pr',
            'frequency': 'mon'
        }
        self._create_test_directory_with_files(var1, ['tas_file1.nc'])
        # Don't create directory for var2

        # Call the function
        result = retrieve_file_paths([var1, var2], self.mock_request)

        # Verify logger.critical was called for problem variable
        critical_calls = [call[0][0] for call in mock_logger.critical.call_args_list]
        self.assertTrue(any('pr' in str(call) for call in critical_calls))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_only_returns_valid_variables(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths only returns variables with valid data."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create two variables, only create directory with files for first
        var1 = self.sample_variables[0].copy()
        var2 = {
            'variable_id': 'pr',
            'mip_table_id': 'Amon',
            'output_dir': os.path.join(self.test_dir, 'Amon', 'pr'),
            'out_var_name': 'pr',
            'frequency': 'mon'
        }
        self._create_test_directory_with_files(var1, ['tas_file1.nc'])

        # Call the function
        result = retrieve_file_paths([var1, var2], self.mock_request)

        # Verify only valid variable is returned
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['variable_id'], 'tas')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_with_empty_directory(
            self, mock_plugin_store, mock_get_logger):
        """Test retrieve_file_paths with empty directory (no files)."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create empty directory
        os.makedirs(self.sample_variables[0]['output_dir'], exist_ok=True)

        # Call the function and expect NoDataToArchiveError
        with self.assertRaises(NoDataToArchiveError):
            retrieve_file_paths(self.sample_variables, self.mock_request)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_with_no_relevant_files(
            self, mock_plugin_store, mock_get_logger):
        """Test retrieve_file_paths when no files are relevant for archiving."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        # No files are relevant
        mock_model_file_info.is_relevant_for_archiving.return_value = False
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create directory with files
        self._create_test_directory_with_files(self.sample_variables[0], ['tas_file1.nc'])

        # Call the function and expect NoDataToArchiveError
        with self.assertRaises(NoDataToArchiveError):
            retrieve_file_paths(self.sample_variables, self.mock_request)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_calls_get_date_range_with_correct_params(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths calls get_date_range with correct parameters."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with files
        filenames = ['tas_file1.nc']
        self._create_test_directory_with_files(self.sample_variables[0], filenames)

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify get_date_range was called with file_list and frequency
        mock_model_file_info.get_date_range.assert_called_once()
        call_args = mock_model_file_info.get_date_range.call_args[0]
        self.assertIsInstance(call_args[0], list)  # file_list
        self.assertEqual(call_args[1], 'mon')  # frequency

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_preserves_original_var_dict_fields(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths preserves original var_dict fields."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with files
        self._create_test_directory_with_files(self.sample_variables[0], ['tas_file1.nc'])

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify original fields are preserved
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[0]['mip_table_id'], 'Amon')
        self.assertEqual(result[0]['frequency'], 'mon')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_with_multiple_valid_variables(
            self, mock_plugin_store, mock_get_logger):
        """Test retrieve_file_paths with multiple valid variables."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create multiple variables with directories
        var1 = self.sample_variables[0].copy()
        var2 = {
            'variable_id': 'pr',
            'mip_table_id': 'Amon',
            'output_dir': os.path.join(self.test_dir, 'Amon', 'pr'),
            'out_var_name': 'pr',
            'frequency': 'mon'
        }
        self._create_test_directory_with_files(var1, ['tas_file1.nc'])
        self._create_test_directory_with_files(var2, ['pr_file1.nc'])

        # Call the function
        result = retrieve_file_paths([var1, var2], self.mock_request)

        # Verify both variables are returned
        self.assertEqual(len(result), 2)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_logs_debug_for_found_files(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths logs debug info for found files."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with files
        self._create_test_directory_with_files(self.sample_variables[0], ['tas_file1.nc'])

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify logger.debug was called
        self.assertTrue(mock_logger.debug.called)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_with_multiple_files_for_variable(
            self, mock_plugin_store, mock_get_logger):
        """Test retrieve_file_paths with multiple files for a single variable."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Create test directory with multiple files
        filenames = ['tas_file1.nc', 'tas_file2.nc', 'tas_file3.nc']
        self._create_test_directory_with_files(self.sample_variables[0], filenames)

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify all files are included
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]['mip_output_files']), 3)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_with_empty_input_list(
            self, mock_plugin_store, mock_get_logger):
        """Test retrieve_file_paths with empty input list."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_plugin_store.instance.return_value.get_plugin.return_value.model_file_info.return_value = mock_model_file_info

        # Call the function with empty list and expect NoDataToArchiveError
        with self.assertRaises(NoDataToArchiveError):
            retrieve_file_paths([], self.mock_request)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.PluginStore')
    def test_retrieve_file_paths_calls_plugin_store(
            self, mock_plugin_store, mock_get_logger):
        """Test that retrieve_file_paths calls PluginStore to get model_file_info."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_model_file_info = MagicMock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01-01', '2000-12-31')
        mock_plugin = MagicMock()
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Create test directory with files
        self._create_test_directory_with_files(self.sample_variables[0], ['tas_file1.nc'])

        # Call the function
        result = retrieve_file_paths(self.sample_variables, self.mock_request)

        # Verify PluginStore was accessed correctly
        mock_plugin_store.instance.assert_called_once()
        mock_plugin_store.instance.return_value.get_plugin.assert_called_once()
        mock_plugin.model_file_info.assert_called_once()


if __name__ == '__main__':
    unittest.main()
