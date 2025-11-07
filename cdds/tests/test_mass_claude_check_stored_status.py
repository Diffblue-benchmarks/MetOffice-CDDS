# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`check_stored_status` in :mod:`cdds.archive.mass`.
"""
import unittest
from unittest.mock import Mock, patch, call

import pytest

from cdds.archive.mass import check_stored_status
from cdds.archive.constants import MASS_STATUS_DICT


class TestCheckStoredStatus(unittest.TestCase):
    """
    Tests for :func:`check_stored_status` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Sample variable dictionaries
        self.var_dict1 = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mass_path': '/mass/path/to/tas'
        }

        self.var_dict2 = {
            'variable_id': 'pr',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mass_path': '/mass/path/to/pr'
        }

        self.archive_dir = '/mass/archive/root'

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_all_valid(self, mock_get_stored_state,
                                            mock_get_stored_data, mock_mass_list_records):
        """Test check_stored_status when all variables are valid."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'FIRST_PUBLICATION'  # Valid state

        mip_approved_variables = [self.var_dict1.copy(), self.var_dict2.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify all variables are in valid list
        self.assertEqual(len(valid_vars), 2)
        self.assertEqual(len(invalid_vars), 0)

        # Verify mass_list_records was called
        mock_mass_list_records.assert_called_once_with(self.archive_dir)

        # Verify both variables were processed
        self.assertEqual(mock_get_stored_data.call_count, 2)
        self.assertEqual(mock_get_stored_state.call_count, 2)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_all_invalid(self, mock_get_stored_state,
                                              mock_get_stored_data, mock_mass_list_records):
        """Test check_stored_status when all variables are invalid."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'ALREADY_PUBLISHED'  # Invalid state

        mip_approved_variables = [self.var_dict1.copy(), self.var_dict2.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify all variables are in invalid list
        self.assertEqual(len(valid_vars), 0)
        self.assertEqual(len(invalid_vars), 2)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_mixed_valid_invalid(self, mock_get_stored_state,
                                                      mock_get_stored_data, mock_mass_list_records):
        """Test check_stored_status with mixed valid and invalid variables."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}

        # First call returns valid, second returns invalid
        mock_get_stored_state.side_effect = ['FIRST_PUBLICATION', 'ALREADY_PUBLISHED']

        mip_approved_variables = [self.var_dict1.copy(), self.var_dict2.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify correct split
        self.assertEqual(len(valid_vars), 1)
        self.assertEqual(len(invalid_vars), 1)

        # Verify correct variables are in each list
        self.assertEqual(valid_vars[0]['variable_id'], 'tas')
        self.assertEqual(invalid_vars[0]['variable_id'], 'pr')

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_empty_input(self, mock_get_stored_state,
                                              mock_get_stored_data, mock_mass_list_records):
        """Test check_stored_status with empty input list."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records

        mip_approved_variables = []

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify both lists are empty
        self.assertEqual(len(valid_vars), 0)
        self.assertEqual(len(invalid_vars), 0)

        # Verify get_stored_data was not called
        mock_get_stored_data.assert_not_called()
        mock_get_stored_state.assert_not_called()

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_updates_var_dict_with_stored_data(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test that check_stored_status adds stored_data to var_dict."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_stored_data = {'EMBARGOED': {'v20190101': ['/path/to/file.nc']}}
        mock_get_stored_data.return_value = mock_stored_data
        mock_get_stored_state.return_value = 'FIRST_PUBLICATION'

        mip_approved_variables = [self.var_dict1.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify stored_data was added to var_dict
        self.assertIn('stored_data', valid_vars[0])
        self.assertEqual(valid_vars[0]['stored_data'], mock_stored_data)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_updates_var_dict_with_mass_status(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test that check_stored_status adds mass_status to var_dict."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_status = 'PROCESSING_CONTINUATION'
        mock_get_stored_state.return_value = mock_status

        mip_approved_variables = [self.var_dict1.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify mass_status was added to var_dict
        self.assertIn('mass_status', valid_vars[0])
        self.assertEqual(valid_vars[0]['mass_status'], mock_status)

    @patch('cdds.archive.mass.logging.getLogger')
    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_logs_invalid_variables(
            self, mock_get_stored_state, mock_get_stored_data,
            mock_mass_list_records, mock_get_logger):
        """Test that check_stored_status logs critical errors for invalid variables."""
        # Set up logger mock
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'ALREADY_PUBLISHED'

        mip_approved_variables = [self.var_dict1.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify logger.critical was called
        self.assertTrue(mock_logger.critical.called)

        # Verify the error message contains variable info
        call_args = mock_logger.critical.call_args[0][0]
        self.assertIn('tas', call_args)
        self.assertIn('Amon', call_args)

    @patch('cdds.archive.mass.logging.getLogger')
    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_does_not_log_valid_variables(
            self, mock_get_stored_state, mock_get_stored_data,
            mock_mass_list_records, mock_get_logger):
        """Test that check_stored_status does not log errors for valid variables."""
        # Set up logger mock
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'FIRST_PUBLICATION'

        mip_approved_variables = [self.var_dict1.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify logger.critical was not called (only logger.info should be called)
        mock_logger.critical.assert_not_called()

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_passes_mass_records_to_get_stored_data(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test that check_stored_status passes mass_records to get_stored_data."""
        # Set up mocks
        mock_mass_records = {'record1': 'data1', 'record2': 'data2'}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'FIRST_PUBLICATION'

        mip_approved_variables = [self.var_dict1.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify get_stored_data was called with correct mass_records
        mock_get_stored_data.assert_called_once()
        call_args = mock_get_stored_data.call_args[0]
        self.assertEqual(call_args[1], mock_mass_records)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_returns_two_lists(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test that check_stored_status returns a tuple of two lists."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'FIRST_PUBLICATION'

        mip_approved_variables = [self.var_dict1.copy()]

        result = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify return type
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], list)
        self.assertIsInstance(result[1], list)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_with_different_valid_statuses(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test check_stored_status with different valid status values."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}

        # Test all valid statuses from MASS_STATUS_DICT
        valid_statuses = [key for key, value in MASS_STATUS_DICT.items() if value['valid']]

        for status in valid_statuses:
            with self.subTest(status=status):
                mock_get_stored_state.return_value = status
                mip_approved_variables = [self.var_dict1.copy()]

                valid_vars, invalid_vars = check_stored_status(
                    mip_approved_variables, self.archive_dir)

                # Verify variable is in valid list
                self.assertEqual(len(valid_vars), 1)
                self.assertEqual(len(invalid_vars), 0)
                self.assertEqual(valid_vars[0]['mass_status'], status)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_with_different_invalid_statuses(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test check_stored_status with different invalid status values."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}

        # Test all invalid statuses from MASS_STATUS_DICT
        invalid_statuses = [key for key, value in MASS_STATUS_DICT.items() if not value['valid']]

        for status in invalid_statuses:
            with self.subTest(status=status):
                mock_get_stored_state.return_value = status
                mip_approved_variables = [self.var_dict1.copy()]

                valid_vars, invalid_vars = check_stored_status(
                    mip_approved_variables, self.archive_dir)

                # Verify variable is in invalid list
                self.assertEqual(len(valid_vars), 0)
                self.assertEqual(len(invalid_vars), 1)
                self.assertEqual(invalid_vars[0]['mass_status'], status)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_preserves_original_var_dict_fields(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test that check_stored_status preserves all original var_dict fields."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'FIRST_PUBLICATION'

        # Create var_dict with extra fields
        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mass_path': '/mass/path/to/tas',
            'extra_field1': 'value1',
            'extra_field2': 'value2'
        }

        mip_approved_variables = [var_dict.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify all original fields are preserved
        self.assertEqual(valid_vars[0]['variable_id'], 'tas')
        self.assertEqual(valid_vars[0]['mip_table_id'], 'Amon')
        self.assertEqual(valid_vars[0]['frequency'], 'mon')
        self.assertEqual(valid_vars[0]['mass_path'], '/mass/path/to/tas')
        self.assertEqual(valid_vars[0]['extra_field1'], 'value1')
        self.assertEqual(valid_vars[0]['extra_field2'], 'value2')

        # Verify new fields are added
        self.assertIn('stored_data', valid_vars[0])
        self.assertIn('mass_status', valid_vars[0])

    @patch('cdds.archive.mass.logging.getLogger')
    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_logs_all_invalid_variables(
            self, mock_get_stored_state, mock_get_stored_data,
            mock_mass_list_records, mock_get_logger):
        """Test that check_stored_status logs all invalid variables."""
        # Set up logger mock
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'ALREADY_PUBLISHED'

        # Multiple invalid variables
        mip_approved_variables = [self.var_dict1.copy(), self.var_dict2.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify logger.critical was called for each invalid variable
        self.assertEqual(mock_logger.critical.call_count, 2)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_calls_mass_list_records_once(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test that check_stored_status calls mass_list_records only once."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'FIRST_PUBLICATION'

        # Multiple variables
        mip_approved_variables = [self.var_dict1.copy(), self.var_dict2.copy()]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify mass_list_records was called only once, not per variable
        mock_mass_list_records.assert_called_once_with(self.archive_dir)

    @patch('cdds.archive.mass.mass_list_records')
    @patch('cdds.archive.mass.get_stored_data')
    @patch('cdds.archive.mass.get_stored_state')
    def test_check_stored_status_processes_variables_in_order(
            self, mock_get_stored_state, mock_get_stored_data, mock_mass_list_records):
        """Test that check_stored_status processes variables in the order they appear."""
        # Set up mocks
        mock_mass_records = {}
        mock_mass_list_records.return_value = mock_mass_records
        mock_get_stored_data.return_value = {}
        mock_get_stored_state.return_value = 'FIRST_PUBLICATION'

        var_dict3 = {'variable_id': 'hus', 'mip_table_id': 'Amon',
                     'frequency': 'mon', 'mass_path': '/mass/path/to/hus'}

        mip_approved_variables = [self.var_dict1.copy(), self.var_dict2.copy(), var_dict3]

        valid_vars, invalid_vars = check_stored_status(mip_approved_variables, self.archive_dir)

        # Verify order is preserved
        self.assertEqual(valid_vars[0]['variable_id'], 'tas')
        self.assertEqual(valid_vars[1]['variable_id'], 'pr')
        self.assertEqual(valid_vars[2]['variable_id'], 'hus')


if __name__ == '__main__':
    unittest.main()
