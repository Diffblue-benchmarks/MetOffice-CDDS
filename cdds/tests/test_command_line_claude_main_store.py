# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`main_store` in :mod:`cdds.archive.command_line`.
"""
import logging
import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import pytest

from cdds.archive.command_line import main_store


class TestMainStore(unittest.TestCase):
    """
    Tests for :func:`main_store` in :mod:`cdds.archive.command_line`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.request_path = 'test_request.cfg'
        self.log_datestamp = '2019-11-23T1432Z'
        self.log_name = 'cdds_store'
        self.log_filename = f'{self.log_name}_{self.log_datestamp}.log'
        self.mip_approved_variables_path = 'test_approved_vars.txt'

        # Create a mock request object
        self.mock_request = MagicMock()
        self.mock_request.common.log_level = 'INFO'

    def tearDown(self):
        """Clean up test files."""
        filenames = [self.log_filename]
        for filename in filenames:
            if os.path.isfile(filename):
                os.remove(filename)

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_success(self, mock_log_datestamp, mock_configure_logger,
                                 mock_update_log_dir, mock_store_mip_output_data,
                                 mock_read_request):
        """Test main_store returns 0 on successful execution with no critical issues."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_store_mip_output_data.return_value = 0  # No critical issues

        arguments = [self.request_path]
        exit_code = main_store(arguments)

        self.assertEqual(exit_code, 0)
        mock_store_mip_output_data.assert_called_once()
        mock_configure_logger.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_critical_issues(self, mock_log_datestamp, mock_configure_logger,
                                        mock_update_log_dir, mock_store_mip_output_data,
                                        mock_read_request):
        """Test main_store returns 1 when critical issues are found."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_store_mip_output_data.return_value = 3  # 3 critical issues

        arguments = [self.request_path]
        exit_code = main_store(arguments)

        self.assertEqual(exit_code, 1)
        mock_store_mip_output_data.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_exception_handling(self, mock_log_datestamp, mock_configure_logger,
                                           mock_update_log_dir, mock_store_mip_output_data,
                                           mock_read_request):
        """Test main_store returns 2 when an exception is raised."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_store_mip_output_data.side_effect = RuntimeError("Test error")

        arguments = [self.request_path]
        exit_code = main_store(arguments)

        self.assertEqual(exit_code, 2)
        mock_store_mip_output_data.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_with_stream_argument(self, mock_log_datestamp, mock_configure_logger,
                                             mock_update_log_dir, mock_store_mip_output_data,
                                             mock_read_request):
        """Test main_store with stream argument."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_store_mip_output_data.return_value = 0

        arguments = [self.request_path, '--stream', 'ap5']
        exit_code = main_store(arguments)

        self.assertEqual(exit_code, 0)
        # Verify that store_mip_output_data was called with the stream argument
        call_args = mock_store_mip_output_data.call_args
        self.assertEqual(call_args[0][1], 'ap5')  # Second positional arg is stream

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_with_mip_approved_variables_path(self, mock_log_datestamp,
                                                          mock_configure_logger,
                                                          mock_update_log_dir,
                                                          mock_store_mip_output_data,
                                                          mock_read_request):
        """Test main_store with mip_approved_variables_path argument."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_store_mip_output_data.return_value = 0

        arguments = [self.request_path, '-m', self.mip_approved_variables_path]
        exit_code = main_store(arguments)

        self.assertEqual(exit_code, 0)
        # Verify that store_mip_output_data was called with the mip_approved_variables_path
        call_args = mock_store_mip_output_data.call_args
        self.assertEqual(call_args[0][2], self.mip_approved_variables_path)  # Third positional arg

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_with_all_arguments(self, mock_log_datestamp, mock_configure_logger,
                                           mock_update_log_dir, mock_store_mip_output_data,
                                           mock_read_request):
        """Test main_store with all optional arguments."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_store_mip_output_data.return_value = 0

        arguments = [
            self.request_path,
            '--stream', 'ap5',
            '-m', self.mip_approved_variables_path,
            '-l', 'custom_log_name'
        ]
        exit_code = main_store(arguments)

        self.assertEqual(exit_code, 0)
        mock_store_mip_output_data.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_logging_configuration(self, mock_log_datestamp, mock_configure_logger,
                                              mock_update_log_dir, mock_store_mip_output_data,
                                              mock_read_request):
        """Test that main_store properly configures logging."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_store_mip_output_data.return_value = 0

        arguments = [self.request_path]
        exit_code = main_store(arguments)

        self.assertEqual(exit_code, 0)
        # Verify configure_logger was called with correct parameters
        mock_configure_logger.assert_called_once()
        call_args = mock_configure_logger.call_args
        # Check that log_name, log_level, and stream arguments are passed
        self.assertEqual(call_args[0][0], self.log_filename)  # log_name
        self.assertFalse(call_args[0][2])  # third positional arg should be False


if __name__ == '__main__':
    unittest.main()
