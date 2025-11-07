# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`main_store_spice` in :mod:`cdds.archive.command_line`.
"""
import logging
import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import pytest

from cdds.archive.command_line import main_store_spice


class TestMainStoreSpice(unittest.TestCase):
    """
    Tests for :func:`main_store_spice` in :mod:`cdds.archive.command_line`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.request_path = 'test_request.cfg'
        self.log_datestamp = '2019-11-23T1432Z'
        self.log_name = 'cdds_store_spice'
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
    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_spice_success(self, mock_log_datestamp, mock_configure_logger,
                                       mock_update_log_dir, mock_run_store_spice_job,
                                       mock_read_request):
        """Test main_store_spice returns 0 on successful execution."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_run_store_spice_job.return_value = None  # Successful execution

        arguments = [self.request_path]
        exit_code = main_store_spice(arguments)

        self.assertEqual(exit_code, 0)
        mock_run_store_spice_job.assert_called_once()
        mock_configure_logger.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_spice_exception_handling(self, mock_log_datestamp, mock_configure_logger,
                                                  mock_update_log_dir, mock_run_store_spice_job,
                                                  mock_read_request):
        """Test main_store_spice returns 1 when an exception is raised."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_run_store_spice_job.side_effect = RuntimeError("Test error")

        arguments = [self.request_path]
        exit_code = main_store_spice(arguments)

        self.assertEqual(exit_code, 1)
        mock_run_store_spice_job.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_spice_with_stream_argument(self, mock_log_datestamp, mock_configure_logger,
                                                    mock_update_log_dir, mock_run_store_spice_job,
                                                    mock_read_request):
        """Test main_store_spice with stream argument."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_run_store_spice_job.return_value = None

        arguments = [self.request_path, '--stream', 'ap5']
        exit_code = main_store_spice(arguments)

        self.assertEqual(exit_code, 0)
        mock_run_store_spice_job.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_spice_with_mip_approved_variables_path(self, mock_log_datestamp,
                                                                mock_configure_logger,
                                                                mock_update_log_dir,
                                                                mock_run_store_spice_job,
                                                                mock_read_request):
        """Test main_store_spice with mip_approved_variables_path argument."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_run_store_spice_job.return_value = None

        arguments = [self.request_path, '-m', self.mip_approved_variables_path]
        exit_code = main_store_spice(arguments)

        self.assertEqual(exit_code, 0)
        mock_run_store_spice_job.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_spice_with_all_arguments(self, mock_log_datestamp, mock_configure_logger,
                                                  mock_update_log_dir, mock_run_store_spice_job,
                                                  mock_read_request):
        """Test main_store_spice with all optional arguments."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_run_store_spice_job.return_value = None

        arguments = [
            self.request_path,
            '--stream', 'ap5',
            '-m', self.mip_approved_variables_path,
            '-l', 'custom_log_name'
        ]
        exit_code = main_store_spice(arguments)

        self.assertEqual(exit_code, 0)
        mock_run_store_spice_job.assert_called_once()

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_spice_logging_configuration(self, mock_log_datestamp, mock_configure_logger,
                                                     mock_update_log_dir, mock_run_store_spice_job,
                                                     mock_read_request):
        """Test that main_store_spice properly configures logging."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename
        mock_run_store_spice_job.return_value = None

        arguments = [self.request_path]
        exit_code = main_store_spice(arguments)

        self.assertEqual(exit_code, 0)
        # Verify configure_logger was called with correct parameters
        mock_configure_logger.assert_called_once()
        call_args = mock_configure_logger.call_args
        # Check that log_name, log_level, and stream arguments are passed
        self.assertEqual(call_args[0][0], self.log_filename)  # log_name
        self.assertFalse(call_args[0][2])  # third positional arg should be False

    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.common.get_log_datestamp')
    def test_main_store_spice_exception_with_different_exception_types(self, mock_log_datestamp,
                                                                        mock_configure_logger,
                                                                        mock_update_log_dir,
                                                                        mock_run_store_spice_job,
                                                                        mock_read_request):
        """Test main_store_spice handles different exception types correctly."""
        mock_log_datestamp.return_value = self.log_datestamp
        mock_read_request.return_value = self.mock_request
        mock_update_log_dir.return_value = self.log_filename

        # Test with ValueError
        mock_run_store_spice_job.side_effect = ValueError("Invalid value")
        arguments = [self.request_path]
        exit_code = main_store_spice(arguments)
        self.assertEqual(exit_code, 1)

        # Test with OSError
        mock_run_store_spice_job.side_effect = OSError("File not found")
        exit_code = main_store_spice(arguments)
        self.assertEqual(exit_code, 1)

        # Test with KeyboardInterrupt
        mock_run_store_spice_job.side_effect = KeyboardInterrupt()
        exit_code = main_store_spice(arguments)
        self.assertEqual(exit_code, 1)


if __name__ == '__main__':
    unittest.main()
