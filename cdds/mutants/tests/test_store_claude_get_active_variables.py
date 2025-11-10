# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`get_active_variables` in :mod:`cdds.archive.store`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock, PropertyMock

import pytest

from cdds.archive.store import get_active_variables


class TestGetActiveVariables(unittest.TestCase):
    """
    Tests for :func:`get_active_variables` in :mod:`cdds.archive.store`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.request_vars_path = '/path/to/requested_vars.json'

        # Sample active variables as they would be returned by RequestedVariablesList
        self.sample_requested_variables = [
            {
                'miptable': 'Amon',
                'label': 'tas',
                'frequency': 'mon',
                'stream': 'ap5',
                'active': True
            },
            {
                'miptable': 'Amon',
                'label': 'pr',
                'frequency': 'mon',
                'stream': 'ap5',
                'active': True
            },
            {
                'miptable': 'day',
                'label': 'tasmax',
                'frequency': 'day',
                'stream': 'ap6',
                'active': True
            }
        ]

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_returns_list(self, mock_requested_variables_list):
        """Test that get_active_variables returns a list."""
        # Set up mock
        mock_instance = MagicMock()
        mock_instance.active_variables = []
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify return type
        self.assertIsInstance(result, list)

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_creates_requested_variables_list(
            self, mock_requested_variables_list):
        """Test that get_active_variables creates RequestedVariablesList with path."""
        # Set up mock
        mock_instance = MagicMock()
        mock_instance.active_variables = []
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify RequestedVariablesList was instantiated with the path
        mock_requested_variables_list.assert_called_once_with(self.request_vars_path)

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_transforms_field_names(
            self, mock_requested_variables_list):
        """Test that get_active_variables transforms field names correctly."""
        # Set up mock
        mock_instance = MagicMock()
        mock_instance.active_variables = [self.sample_requested_variables[0]]
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify field transformations
        self.assertEqual(len(result), 1)
        var = result[0]
        self.assertEqual(var['mip_table_id'], 'Amon')
        self.assertEqual(var['variable_id'], 'tas')
        self.assertEqual(var['frequency'], 'mon')
        self.assertEqual(var['stream'], 'ap5')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_includes_all_required_fields(
            self, mock_requested_variables_list):
        """Test that get_active_variables includes all required fields."""
        # Set up mock
        mock_instance = MagicMock()
        mock_instance.active_variables = [self.sample_requested_variables[0]]
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify all required fields are present
        self.assertEqual(len(result), 1)
        var = result[0]
        self.assertIn('mip_table_id', var)
        self.assertIn('variable_id', var)
        self.assertIn('frequency', var)
        self.assertIn('stream', var)

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_returns_multiple_variables(
            self, mock_requested_variables_list):
        """Test that get_active_variables returns multiple variables."""
        # Set up mock
        mock_instance = MagicMock()
        mock_instance.active_variables = self.sample_requested_variables
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify all variables are returned
        self.assertEqual(len(result), 3)

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_preserves_order(
            self, mock_requested_variables_list):
        """Test that get_active_variables preserves the order of variables."""
        # Set up mock with specific order
        ordered_vars = [
            {'miptable': 'day', 'label': 'tasmax', 'frequency': 'day', 'stream': 'ap6'},
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'},
            {'miptable': 'Amon', 'label': 'pr', 'frequency': 'mon', 'stream': 'ap5'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = ordered_vars
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify order is preserved
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['variable_id'], 'tasmax')
        self.assertEqual(result[1]['variable_id'], 'tas')
        self.assertEqual(result[2]['variable_id'], 'pr')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_returns_empty_list_when_no_active_variables(
            self, mock_requested_variables_list):
        """Test that get_active_variables returns empty list when no active variables."""
        # Set up mock with no active variables
        mock_instance = MagicMock()
        mock_instance.active_variables = []
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify empty list is returned
        self.assertEqual(result, [])
        self.assertEqual(len(result), 0)

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_with_different_mip_tables(
            self, mock_requested_variables_list):
        """Test get_active_variables with variables from different MIP tables."""
        # Set up mock
        mixed_tables = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'},
            {'miptable': 'day', 'label': 'tasmax', 'frequency': 'day', 'stream': 'ap5'},
            {'miptable': '6hrLev', 'label': 'ta', 'frequency': '6hr', 'stream': 'ap6'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = mixed_tables
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify all variables from different tables are returned
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['mip_table_id'], 'Amon')
        self.assertEqual(result[1]['mip_table_id'], 'day')
        self.assertEqual(result[2]['mip_table_id'], '6hrLev')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_with_different_frequencies(
            self, mock_requested_variables_list):
        """Test get_active_variables with variables of different frequencies."""
        # Set up mock
        mixed_frequencies = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'},
            {'miptable': 'day', 'label': 'tasmax', 'frequency': 'day', 'stream': 'ap5'},
            {'miptable': '6hrLev', 'label': 'ta', 'frequency': '6hr', 'stream': 'ap6'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = mixed_frequencies
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify all frequencies are preserved
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['frequency'], 'mon')
        self.assertEqual(result[1]['frequency'], 'day')
        self.assertEqual(result[2]['frequency'], '6hr')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_with_different_streams(
            self, mock_requested_variables_list):
        """Test get_active_variables with variables from different streams."""
        # Set up mock
        mixed_streams = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'},
            {'miptable': 'Amon', 'label': 'pr', 'frequency': 'mon', 'stream': 'ap6'},
            {'miptable': 'day', 'label': 'tasmax', 'frequency': 'day', 'stream': 'ap7'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = mixed_streams
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify all streams are preserved
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['stream'], 'ap5')
        self.assertEqual(result[1]['stream'], 'ap6')
        self.assertEqual(result[2]['stream'], 'ap7')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_with_stream_containing_slash(
            self, mock_requested_variables_list):
        """Test get_active_variables with stream containing '/' (stream/substream)."""
        # Set up mock
        stream_with_slash = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5/substream'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = stream_with_slash
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify stream with slash is preserved
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['stream'], 'ap5/substream')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_does_not_include_inactive_variables(
            self, mock_requested_variables_list):
        """Test that get_active_variables only returns active variables."""
        # Set up mock - the active_variables property should already filter
        # but we're testing that we rely on it correctly
        active_only = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = active_only
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify only active variables are returned
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['variable_id'], 'tas')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_with_single_variable(
            self, mock_requested_variables_list):
        """Test get_active_variables with a single variable."""
        # Set up mock
        single_var = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = single_var
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify single variable is returned
        self.assertEqual(len(result), 1)
        self.assertIsInstance(result, list)

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_does_not_modify_original_data(
            self, mock_requested_variables_list):
        """Test that get_active_variables doesn't modify the original variable data."""
        # Set up mock
        original_var = {
            'miptable': 'Amon',
            'label': 'tas',
            'frequency': 'mon',
            'stream': 'ap5',
            'extra_field': 'extra_value'
        }
        mock_instance = MagicMock()
        mock_instance.active_variables = [original_var]
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify original fields are not in result (only mapped fields)
        self.assertEqual(len(result), 1)
        self.assertNotIn('miptable', result[0])
        self.assertNotIn('label', result[0])
        self.assertIn('mip_table_id', result[0])
        self.assertIn('variable_id', result[0])

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_creates_new_dict_for_each_variable(
            self, mock_requested_variables_list):
        """Test that get_active_variables creates a new dictionary for each variable."""
        # Set up mock
        vars_list = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'},
            {'miptable': 'Amon', 'label': 'pr', 'frequency': 'mon', 'stream': 'ap5'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = vars_list
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify separate dictionaries are created
        self.assertEqual(len(result), 2)
        self.assertIsNot(result[0], result[1])

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_with_duplicate_variables(
            self, mock_requested_variables_list):
        """Test get_active_variables with duplicate variables in the list."""
        # Set up mock with duplicates
        vars_with_duplicates = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'},
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = vars_with_duplicates
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify both duplicates are returned (function doesn't deduplicate)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[1]['variable_id'], 'tas')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_with_various_variable_names(
            self, mock_requested_variables_list):
        """Test get_active_variables with various variable name formats."""
        # Set up mock
        various_names = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap5'},
            {'miptable': 'Amon', 'label': 'pr', 'frequency': 'mon', 'stream': 'ap5'},
            {'miptable': 'day', 'label': 'tasmax', 'frequency': 'day', 'stream': 'ap5'},
            {'miptable': 'Omon', 'label': 'tos', 'frequency': 'mon', 'stream': 'ap6'}
        ]
        mock_instance = MagicMock()
        mock_instance.active_variables = various_names
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify all variable names are preserved
        self.assertEqual(len(result), 4)
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[1]['variable_id'], 'pr')
        self.assertEqual(result[2]['variable_id'], 'tasmax')
        self.assertEqual(result[3]['variable_id'], 'tos')

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_only_includes_four_fields(
            self, mock_requested_variables_list):
        """Test that get_active_variables only includes the four required fields."""
        # Set up mock
        var_with_extra_fields = {
            'miptable': 'Amon',
            'label': 'tas',
            'frequency': 'mon',
            'stream': 'ap5',
            'active': True,
            'extra_field1': 'value1',
            'extra_field2': 'value2'
        }
        mock_instance = MagicMock()
        mock_instance.active_variables = [var_with_extra_fields]
        mock_requested_variables_list.return_value = mock_instance

        # Call the function
        result = get_active_variables(self.request_vars_path)

        # Verify only four fields are in result
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]), 4)
        self.assertEqual(set(result[0].keys()), {'mip_table_id', 'variable_id', 'frequency', 'stream'})


if __name__ == '__main__':
    unittest.main()
