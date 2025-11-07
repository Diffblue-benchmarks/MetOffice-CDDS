# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`get_variables_to_process` in :mod:`cdds.archive.store`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.store import get_variables_to_process


class TestGetVariablesToProcess(unittest.TestCase):
    """
    Tests for :func:`get_variables_to_process` in :mod:`cdds.archive.store`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create a mock request object
        self.mock_request = MagicMock()

        self.mip_approved_variables_file = '/path/to/approved_vars.txt'
        self.selected_stream = 'ap5'

        # Sample active variables (from requested variables list)
        self.active_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'ap5'
            },
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'ap5'
            },
            {
                'variable_id': 'hus',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'ap6'
            }
        ]

        # Sample approved variables (from approved variables file)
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
            },
            {
                'variable_id': 'hus',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/hus',
                'out_var_name': 'hus'
            }
        ]

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_merges_active_and_approved(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process merges active and approved variables."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = self.active_variables.copy()
        mock_get_approved_variables.return_value = self.approved_variables.copy()

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify that all three variables are returned (all are in both lists)
        self.assertEqual(len(result), 3)

        # Verify that merged variables contain fields from both lists
        for var in result:
            self.assertIn('variable_id', var)
            self.assertIn('mip_table_id', var)
            self.assertIn('frequency', var)  # From active
            self.assertIn('stream', var)  # From active
            self.assertIn('output_dir', var)  # From approved
            self.assertIn('out_var_name', var)  # From approved

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_only_returns_variables_in_both_lists(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that only variables in both active and approved lists are returned."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'

        # Active has tas and pr, approved only has tas
        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap5'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap5'}
        ]
        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/tas',
             'out_var_name': 'tas'}
        ]

        mock_get_active_variables.return_value = active_vars
        mock_get_approved_variables.return_value = approved_vars

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Only tas should be returned (in both lists)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['variable_id'], 'tas')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_adds_stream_id_field(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process adds stream_id field."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = self.active_variables.copy()
        mock_get_approved_variables.return_value = self.approved_variables.copy()

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify that all variables have stream_id field
        for var in result:
            self.assertIn('stream_id', var)
            self.assertEqual(var['stream_id'], var['stream'])

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_extracts_stream_id_from_stream_with_slash(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that stream_id is extracted correctly when stream contains '/'."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'

        # Active variable with stream containing '/'
        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon',
             'stream': 'ap5/substream'}
        ]
        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/tas',
             'out_var_name': 'tas'}
        ]

        mock_get_active_variables.return_value = active_vars
        mock_get_approved_variables.return_value = approved_vars

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify stream_id is extracted correctly (before the '/')
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['stream'], 'ap5/substream')
        self.assertEqual(result[0]['stream_id'], 'ap5')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_filters_by_selected_stream(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process filters by selected_stream."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = self.active_variables.copy()
        mock_get_approved_variables.return_value = self.approved_variables.copy()

        # Call the function with selected_stream='ap5'
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, 'ap5')

        # Only variables with stream_id='ap5' should be returned (tas and pr)
        self.assertEqual(len(result), 2)
        for var in result:
            self.assertEqual(var['stream_id'], 'ap5')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_with_none_selected_stream(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process returns all streams when selected_stream is None."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = self.active_variables.copy()
        mock_get_approved_variables.return_value = self.approved_variables.copy()

        # Call the function with selected_stream=None
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # All variables should be returned (no filtering by stream)
        self.assertEqual(len(result), 3)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_with_empty_string_selected_stream(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test get_variables_to_process with empty string selected_stream (falsy)."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = self.active_variables.copy()
        mock_get_approved_variables.return_value = self.approved_variables.copy()

        # Call the function with selected_stream='' (empty string is falsy)
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, '')

        # All variables should be returned (empty string is falsy, so no filtering)
        self.assertEqual(len(result), 3)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_returns_empty_list_when_no_matches(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that empty list is returned when no variables match."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'

        # Active and approved have no overlap
        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap5'}
        ]
        approved_vars = [
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/pr',
             'out_var_name': 'pr'}
        ]

        mock_get_active_variables.return_value = active_vars
        mock_get_approved_variables.return_value = approved_vars

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # No variables should be returned
        self.assertEqual(len(result), 0)
        self.assertEqual(result, [])

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_returns_empty_list_when_stream_not_found(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that empty list is returned when selected_stream has no matches."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = self.active_variables.copy()
        mock_get_approved_variables.return_value = self.approved_variables.copy()

        # Call the function with a stream that doesn't exist
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, 'nonexistent_stream')

        # No variables should be returned
        self.assertEqual(len(result), 0)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_calls_requested_variables_file_with_request(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process calls requested_variables_file with request."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = []
        mock_get_approved_variables.return_value = []

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify requested_variables_file was called with request
        mock_requested_variables_file.assert_called_once_with(self.mock_request)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_calls_get_active_variables_with_file_path(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process calls get_active_variables with file path."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = []
        mock_get_approved_variables.return_value = []

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify get_active_variables was called with the file path
        mock_get_active_variables.assert_called_once_with('/path/to/requested_vars.txt')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_calls_get_approved_variables_correctly(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process calls get_approved_variables with correct args."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = []
        mock_get_approved_variables.return_value = []

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, 'ap5')

        # Verify get_approved_variables was called with correct parameters
        mock_get_approved_variables.assert_called_once_with(
            self.mock_request, self.mip_approved_variables_file, 'ap5')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_preserves_variable_order(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process preserves order from active variables list."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'

        # Active variables in specific order
        active_vars = [
            {'variable_id': 'hus', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap5'},
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap5'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap5'}
        ]
        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/tas',
             'out_var_name': 'tas'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/pr',
             'out_var_name': 'pr'},
            {'variable_id': 'hus', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/hus',
             'out_var_name': 'hus'}
        ]

        mock_get_active_variables.return_value = active_vars
        mock_get_approved_variables.return_value = approved_vars

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify order is preserved from active list (hus, tas, pr)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['variable_id'], 'hus')
        self.assertEqual(result[1]['variable_id'], 'tas')
        self.assertEqual(result[2]['variable_id'], 'pr')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_handles_different_mip_tables(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that variables with same variable_id but different mip_table_id are handled correctly."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'

        # tas appears in both Amon and Amon (same name, different tables)
        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap5'},
            {'variable_id': 'tas', 'mip_table_id': 'day', 'frequency': 'day', 'stream': 'ap5'}
        ]
        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/tas',
             'out_var_name': 'tas'},
            # day table tas is not approved
        ]

        mock_get_active_variables.return_value = active_vars
        mock_get_approved_variables.return_value = approved_vars

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Only Amon/tas should be returned (day/tas is not approved)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[0]['mip_table_id'], 'Amon')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_logs_when_filtering_by_stream(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process logs when filtering by stream."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = self.active_variables.copy()
        mock_get_approved_variables.return_value = self.approved_variables.copy()

        # Call the function with selected_stream
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, 'ap5')

        # Verify logger.info was called with stream filtering message
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('ap5' in str(call) for call in info_calls))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_logs_debug_with_selected_variables(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process logs debug info with selected variables."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = self.active_variables.copy()
        mock_get_approved_variables.return_value = self.approved_variables.copy()

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify logger.debug was called
        self.assertTrue(mock_logger.debug.called)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_with_multiple_streams_in_same_variable(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test handling of variables with different streams."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'

        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap5'},
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap6'}
        ]
        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'output_dir': '/output/Amon/tas',
             'out_var_name': 'tas'}
        ]

        mock_get_active_variables.return_value = active_vars
        mock_get_approved_variables.return_value = approved_vars

        # Call the function filtering by ap5
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, 'ap5')

        # Only the ap5 stream should be returned
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['stream_id'], 'ap5')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_returns_list(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that get_variables_to_process returns a list."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'
        mock_get_active_variables.return_value = []
        mock_get_approved_variables.return_value = []

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify return type
        self.assertIsInstance(result, list)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_approved_fields_override_active_fields(
            self, mock_requested_variables_file, mock_get_active_variables,
            mock_get_approved_variables, mock_get_logger):
        """Test that approved variable fields override active variable fields when they conflict."""
        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_requested_variables_file.return_value = '/path/to/requested_vars.txt'

        # Both have a field that might conflict, but approved should win
        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon',
             'stream': 'ap5', 'output_dir': 'active_dir'}
        ]
        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'output_dir': 'approved_dir',
             'out_var_name': 'tas'}
        ]

        mock_get_active_variables.return_value = active_vars
        mock_get_approved_variables.return_value = approved_vars

        # Call the function
        result = get_variables_to_process(
            self.mock_request, self.mip_approved_variables_file, None)

        # Verify approved field wins (dict.update overwrites)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['output_dir'], 'approved_dir')


if __name__ == '__main__':
    unittest.main()
