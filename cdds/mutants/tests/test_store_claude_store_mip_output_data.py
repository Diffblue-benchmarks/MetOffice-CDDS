# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`store_mip_output_data` in :mod:`cdds.archive.store`.
"""
import datetime
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.store import store_mip_output_data


class TestStoreMipOutputData(unittest.TestCase):
    """
    Tests for :func:`store_mip_output_data` in :mod:`cdds.archive.store`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create a mock request object
        self.mock_request = MagicMock()
        self.mock_request.data.data_version = None
        self.mock_request.data.model_workflow_id = 'test_workflow_123'
        self.mock_request.data.output_mass_root = '/mass/root'
        self.mock_request.data.output_mass_suffix = 'suffix'
        self.mock_request.common.package = 'test_package'
        self.mock_request.common.simulation = 'test_simulation'

        self.stream = 'ap5'
        self.mip_approved_variables_file = '/path/to/approved_vars.txt'

        # Sample variables data
        self.sample_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'ap5',
                'stream_id': 'ap5',
            },
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'ap5',
                'stream_id': 'ap5',
            }
        ]

        self.sample_variables_with_files = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'ap5',
                'stream_id': 'ap5',
                'mip_output_files': ['/path/to/tas_file.nc'],
                'date_range': ('2000-01-01', '2000-12-31')
            }
        ]

        self.sample_variables_with_mass_paths = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'ap5',
                'stream_id': 'ap5',
                'mip_output_files': ['/path/to/tas_file.nc'],
                'date_range': ('2000-01-01', '2000-12-31'),
                'mass_path': '/mass/root/suffix/path/to/tas',
                'new_datestamp': 'v20250101',
                'mass_status_suffix': 'embargoed/v20250101'
            }
        ]

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_success_no_critical_issues(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test store_mip_output_data with successful execution and no critical issues."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify return value
        self.assertEqual(result, 0)

        # Verify all helper functions were called
        mock_get_variables.assert_called_once_with(
            self.mock_request, self.mip_approved_variables_file, self.stream)
        mock_retrieve_file_paths.assert_called_once()
        mock_construct_mass_paths.assert_called_once()
        mock_cleanup_archive_dir.assert_called_once()
        mock_check_stored_status.assert_called_once()
        mock_archive_files.assert_called_once()

        # Verify logging
        self.assertTrue(mock_logger.info.called)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_with_critical_issues(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test store_mip_output_data when critical issues are found."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'

        # Set up check_stored_status to return invalid variables
        invalid_variables = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon'},
            {'variable_id': 'hus', 'mip_table_id': 'Amon'}
        ]
        mock_check_stored_status.return_value = ([], invalid_variables)

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify return value - should be number of invalid variables
        self.assertEqual(result, 3)

        # Verify critical issues were logged
        self.assertTrue(mock_logger.info.called)
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('3 critical issues' in str(call) for call in info_calls))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    def test_store_mip_output_data_with_valid_data_version(
            self, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test store_mip_output_data with a valid data_version provided."""
        # Set up request with a valid data_version
        self.mock_request.data.data_version = 'v20250101'

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify return value
        self.assertEqual(result, 0)

        # Verify construct_mass_paths was called with parsed datestamp
        self.assertTrue(mock_construct_mass_paths.called)
        call_args = mock_construct_mass_paths.call_args[0]
        datestamp = call_args[3]  # Fourth positional argument
        self.assertEqual(datestamp, 'v20250101')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    def test_store_mip_output_data_with_invalid_data_version_raises_error(
            self, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test store_mip_output_data raises RuntimeError with invalid data_version."""
        # Set up request with an invalid data_version
        self.mock_request.data.data_version = 'invalid_date'

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Call the function and expect RuntimeError
        with self.assertRaises(RuntimeError) as context:
            store_mip_output_data(
                self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify error message
        self.assertIn('Invalid data version timestamp supplied', str(context.exception))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_with_none_stream(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test store_mip_output_data with None stream (all streams)."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function with None stream
        result = store_mip_output_data(
            self.mock_request, None, self.mip_approved_variables_file)

        # Verify return value
        self.assertEqual(result, 0)

        # Verify get_variables_to_process was called with None stream
        mock_get_variables.assert_called_once_with(
            self.mock_request, self.mip_approved_variables_file, None)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_passes_correct_mass_path_root(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test that store_mip_output_data constructs correct mass_path_root."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify construct_mass_paths was called with correct mass_path_root
        self.assertTrue(mock_construct_mass_paths.called)
        call_args = mock_construct_mass_paths.call_args[0]
        mass_path_root = call_args[2]  # Third positional argument
        self.assertEqual(mass_path_root, '/mass/root/suffix')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_passes_embargoed_status(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test that store_mip_output_data uses EMBARGOED status."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify construct_mass_paths was called with EMBARGOED status
        self.assertTrue(mock_construct_mass_paths.called)
        call_args = mock_construct_mass_paths.call_args[0]
        new_status = call_args[4]  # Fifth positional argument
        self.assertEqual(new_status, 'embargoed')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_calls_cleanup_archive_dir(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test that store_mip_output_data calls cleanup_archive_dir correctly."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify cleanup_archive_dir was called with correct parameters
        mock_cleanup_archive_dir.assert_called_once()
        call_args = mock_cleanup_archive_dir.call_args[0]
        self.assertEqual(call_args[0], '/mass/root/suffix/archive')  # archive_dir
        self.assertEqual(call_args[2], 'test_simulation')  # simulation

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_calls_archive_files_with_valid_vars(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test that store_mip_output_data calls archive_files with valid variables only."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'

        # Set up check_stored_status to return only valid variables
        valid_vars = [self.sample_variables_with_mass_paths[0]]
        invalid_vars = [{'variable_id': 'pr', 'mip_table_id': 'Amon'}]
        mock_check_stored_status.return_value = (valid_vars, invalid_vars)

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify archive_files was called with only valid variables
        mock_archive_files.assert_called_once()
        call_args = mock_archive_files.call_args[0]
        self.assertEqual(len(call_args[0]), 1)  # Only one valid variable
        self.assertEqual(call_args[0][0]['variable_id'], 'tas')
        self.assertEqual(call_args[1], 'test_simulation')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_logs_package_and_request_id(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test that store_mip_output_data logs package and request_id."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify logging includes package and request_id
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('test_package' in str(call) for call in info_calls))
        self.assertTrue(any('test_workflow_123' in str(call) for call in info_calls))

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_with_empty_stream(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test store_mip_output_data with empty string stream."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function with empty stream
        result = store_mip_output_data(
            self.mock_request, '', self.mip_approved_variables_file)

        # Verify return value
        self.assertEqual(result, 0)

        # Verify get_variables_to_process was called with empty stream
        mock_get_variables.assert_called_once_with(
            self.mock_request, self.mip_approved_variables_file, '')

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_returns_correct_critical_issues_count(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test that store_mip_output_data returns correct count of critical issues."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'

        # Test with various numbers of invalid variables
        for num_invalid in [0, 1, 5, 10]:
            with self.subTest(num_invalid=num_invalid):
                invalid_vars = [{'variable_id': f'var{i}', 'mip_table_id': 'Amon'}
                                for i in range(num_invalid)]
                mock_check_stored_status.return_value = (
                    self.sample_variables_with_mass_paths.copy(), invalid_vars)

                result = store_mip_output_data(
                    self.mock_request, self.stream, self.mip_approved_variables_file)

                self.assertEqual(result, num_invalid)

    @patch('cdds.archive.store.logging.getLogger')
    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    @patch('cdds.archive.store.datetime')
    def test_store_mip_output_data_uses_current_time_when_no_data_version(
            self, mock_datetime, mock_get_variables, mock_retrieve_file_paths,
            mock_construct_mass_paths, mock_construct_archive_dir,
            mock_cleanup_archive_dir, mock_check_stored_status,
            mock_archive_files, mock_get_logger):
        """Test that store_mip_output_data uses datetime.now() when data_version is None."""
        # Set up datetime mock
        mock_now = datetime.datetime(2025, 3, 15, 14, 30, 45)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime = datetime.datetime.strptime

        # Set up mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        self.mock_request.data.data_version = None
        mock_get_variables.return_value = self.sample_variables.copy()
        mock_retrieve_file_paths.return_value = self.sample_variables_with_files.copy()
        mock_construct_mass_paths.return_value = self.sample_variables_with_mass_paths.copy()
        mock_construct_archive_dir.return_value = '/mass/root/suffix/archive'
        mock_check_stored_status.return_value = (self.sample_variables_with_mass_paths.copy(), [])

        # Call the function
        result = store_mip_output_data(
            self.mock_request, self.stream, self.mip_approved_variables_file)

        # Verify datetime.now() was called
        mock_datetime.datetime.now.assert_called_once()

        # Verify construct_mass_paths was called with datestamp from datetime.now()
        self.assertTrue(mock_construct_mass_paths.called)
        call_args = mock_construct_mass_paths.call_args[0]
        datestamp = call_args[3]  # Fourth positional argument
        self.assertEqual(datestamp, 'v20250315')


if __name__ == '__main__':
    unittest.main()
