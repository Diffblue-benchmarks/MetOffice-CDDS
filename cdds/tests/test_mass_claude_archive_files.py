"""Tests for cdds.archive.mass.archive_files function."""
import logging
import unittest
from unittest.mock import Mock, patch, call

from cdds.archive.mass import archive_files


class TestArchiveFiles(unittest.TestCase):
    """Test suite for archive_files function."""

    def setUp(self):
        """Set up test fixtures."""
        self.var_dict_base = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mass_status': 'FIRST_PUBLICATION',
            'mip_output_files': ['/path/to/file1.nc', '/path/to/file2.nc'],
            'mass_path': '/mass/path/to/variable',
            'mass_status_suffix': 'embargoed/v20190526',
        }

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_processes_single_variable(self, mock_get_logger,
                                                      mock_filter, mock_run_archiving):
        """Test archive_files processes a single variable."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x
        mip_approved_variables = [self.var_dict_base.copy()]

        archive_files(mip_approved_variables, simulation=False)

        # Verify filter_data_files was called
        mock_filter.assert_called_once()
        # Verify run_archiving_commands was called
        mock_run_archiving.assert_called_once_with(self.var_dict_base, False)

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_processes_multiple_variables(self, mock_get_logger,
                                                         mock_filter, mock_run_archiving):
        """Test archive_files processes multiple variables."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x

        var_dict_2 = self.var_dict_base.copy()
        var_dict_2.update({'variable_id': 'pr', 'mip_table_id': 'Amon'})

        var_dict_3 = self.var_dict_base.copy()
        var_dict_3.update({'variable_id': 'tos', 'mip_table_id': 'Omon'})

        mip_approved_variables = [self.var_dict_base.copy(), var_dict_2, var_dict_3]

        archive_files(mip_approved_variables, simulation=False)

        # Verify filter_data_files was called for each variable
        self.assertEqual(mock_filter.call_count, 3)
        # Verify run_archiving_commands was called for each variable
        self.assertEqual(mock_run_archiving.call_count, 3)

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_with_empty_list(self, mock_get_logger,
                                            mock_filter, mock_run_archiving):
        """Test archive_files with empty list of variables."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mip_approved_variables = []

        archive_files(mip_approved_variables, simulation=False)

        # Verify nothing was processed
        mock_filter.assert_not_called()
        mock_run_archiving.assert_not_called()
        # Verify completion message was logged
        mock_logger.info.assert_called()

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_with_simulation_true(self, mock_get_logger,
                                                  mock_filter, mock_run_archiving):
        """Test archive_files with simulation=True."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x
        mip_approved_variables = [self.var_dict_base.copy()]

        archive_files(mip_approved_variables, simulation=True)

        # Verify run_archiving_commands was called with simulation=True
        mock_run_archiving.assert_called_once_with(self.var_dict_base, True)
        # Verify simulation message was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('simulated' in msg for msg in info_calls))
        self.assertTrue(any('simulation complete' in msg.lower() for msg in info_calls))

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_with_simulation_false(self, mock_get_logger,
                                                   mock_filter, mock_run_archiving):
        """Test archive_files with simulation=False."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x
        mip_approved_variables = [self.var_dict_base.copy()]

        archive_files(mip_approved_variables, simulation=False)

        # Verify run_archiving_commands was called with simulation=False
        mock_run_archiving.assert_called_once_with(self.var_dict_base, False)
        # Verify completion message was logged (not simulation)
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Archiving complete' in msg for msg in info_calls))
        # Should NOT have simulation messages
        self.assertFalse(any('simulation' in msg.lower() and 'complete' in msg.lower() for msg in info_calls))

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_logs_variable_info(self, mock_get_logger,
                                                mock_filter, mock_run_archiving):
        """Test that archive_files logs variable information."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x
        mip_approved_variables = [self.var_dict_base.copy()]

        archive_files(mip_approved_variables, simulation=False)

        # Verify variable info was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Processing variable' in msg for msg in info_calls))
        self.assertTrue(any('Amon/tas' in msg for msg in info_calls))

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_logs_archiving_mode(self, mock_get_logger,
                                                 mock_filter, mock_run_archiving):
        """Test that archive_files logs archiving mode description."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x
        mip_approved_variables = [self.var_dict_base.copy()]

        archive_files(mip_approved_variables, simulation=False)

        # Verify archiving mode was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Archiving mode' in msg for msg in info_calls))

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_filters_data_files_before_archiving(self, mock_get_logger,
                                                                 mock_filter, mock_run_archiving):
        """Test that archive_files calls filter_data_files before run_archiving_commands."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Track call order
        call_order = []
        mock_filter.side_effect = lambda x: (call_order.append('filter'), x)[1]
        mock_run_archiving.side_effect = lambda x, y: call_order.append('archive')

        mip_approved_variables = [self.var_dict_base.copy()]

        archive_files(mip_approved_variables, simulation=False)

        # Verify order
        self.assertEqual(call_order, ['filter', 'archive'])

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_passes_filtered_dict_to_archiving(self, mock_get_logger,
                                                               mock_filter, mock_run_archiving):
        """Test that archive_files passes the filtered var_dict to run_archiving_commands."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Simulate filter_data_files modifying the dict
        filtered_dict = self.var_dict_base.copy()
        filtered_dict['filtered'] = True
        mock_filter.return_value = filtered_dict

        mip_approved_variables = [self.var_dict_base.copy()]

        archive_files(mip_approved_variables, simulation=False)

        # Verify run_archiving_commands received the filtered dict
        mock_run_archiving.assert_called_once_with(filtered_dict, False)

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_logs_count_of_variables(self, mock_get_logger,
                                                     mock_filter, mock_run_archiving):
        """Test that archive_files logs the count of variables processed."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x

        var_dict_2 = self.var_dict_base.copy()
        var_dict_2.update({'variable_id': 'pr'})

        mip_approved_variables = [self.var_dict_base.copy(), var_dict_2]

        archive_files(mip_approved_variables, simulation=False)

        # Verify count was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('2 variables' in msg for msg in info_calls))

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_with_different_mass_statuses(self, mock_get_logger,
                                                          mock_filter, mock_run_archiving):
        """Test archive_files with different mass_status values."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x

        statuses = ['FIRST_PUBLICATION', 'APPENDING', 'PREPENDING', 'PROCESSING_CONTINUATION']
        mip_approved_variables = []

        for status in statuses:
            var_dict = self.var_dict_base.copy()
            var_dict['mass_status'] = status
            mip_approved_variables.append(var_dict)

        archive_files(mip_approved_variables, simulation=False)

        # Verify all variables were processed
        self.assertEqual(mock_filter.call_count, 4)
        self.assertEqual(mock_run_archiving.call_count, 4)

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_returns_none(self, mock_get_logger,
                                         mock_filter, mock_run_archiving):
        """Test that archive_files returns None."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x
        mip_approved_variables = [self.var_dict_base.copy()]

        result = archive_files(mip_approved_variables, simulation=False)

        # Verify return value is None
        self.assertIsNone(result)

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_with_zero_variables_logs_zero(self, mock_get_logger,
                                                           mock_filter, mock_run_archiving):
        """Test that archive_files logs '0 variables' when given empty list."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mip_approved_variables = []

        archive_files(mip_approved_variables, simulation=False)

        # Verify zero count was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('0 variables' in msg for msg in info_calls))

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_processes_variables_in_order(self, mock_get_logger,
                                                          mock_filter, mock_run_archiving):
        """Test that archive_files processes variables in the order given."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x

        var_dict_1 = self.var_dict_base.copy()
        var_dict_1['variable_id'] = 'tas'

        var_dict_2 = self.var_dict_base.copy()
        var_dict_2['variable_id'] = 'pr'

        var_dict_3 = self.var_dict_base.copy()
        var_dict_3['variable_id'] = 'tos'

        mip_approved_variables = [var_dict_1, var_dict_2, var_dict_3]

        archive_files(mip_approved_variables, simulation=False)

        # Verify order of calls
        calls = mock_run_archiving.call_args_list
        self.assertEqual(calls[0][0][0]['variable_id'], 'tas')
        self.assertEqual(calls[1][0][0]['variable_id'], 'pr')
        self.assertEqual(calls[2][0][0]['variable_id'], 'tos')

    @patch('cdds.archive.mass.run_archiving_commands')
    @patch('cdds.archive.mass.filter_data_files')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_archive_files_handles_missing_fields_gracefully(self, mock_get_logger,
                                                               mock_filter, mock_run_archiving):
        """Test archive_files handles var_dict with minimal required fields."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_filter.side_effect = lambda x: x

        # Minimal var_dict with only required fields for string formatting
        minimal_var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'mass_status': 'FIRST_PUBLICATION',
        }

        mip_approved_variables = [minimal_var_dict]

        # This should not raise an exception
        archive_files(mip_approved_variables, simulation=False)

        # Verify it was processed
        mock_filter.assert_called_once()
        mock_run_archiving.assert_called_once()


if __name__ == '__main__':
    unittest.main()
