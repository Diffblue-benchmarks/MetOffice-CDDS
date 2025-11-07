# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`move_files_for_prepending_and_appending_cmd` in :mod:`cdds.archive.mass`.
"""
import os
import unittest
from unittest.mock import Mock, patch, call

import pytest

from cdds.archive.mass import move_files_for_prepending_and_appending_cmd
from cdds.archive.constants import DATA_PUBLICATION_STATUS_DICT


class TestMoveFilesForPrependingAndAppendingCmd(unittest.TestCase):
    """
    Tests for :func:`move_files_for_prepending_and_appending_cmd` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.var_dict_base = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mass_path': '/mass/path/to/variable',
            'new_datestamp': 'v20190526',
            'stored_data': {
                'AVAILABLE': {
                    'v20180101': [
                        '/mass/path/to/variable/available/v20180101/file1.nc',
                        '/mass/path/to/variable/available/v20180101/file2.nc'
                    ]
                }
            }
        }

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_calls_mass_move(self, mock_mass_move, mock_mass_rmdir,
                                        mock_mkdtemp, mock_write_info, mock_mass_put,
                                        mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd calls mass_move."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify mass_move was called
        mock_mass_move.assert_called_once()
        call_args = mock_mass_move.call_args

        # Verify files_to_move argument
        files_to_move = call_args[0][0]
        self.assertEqual(len(files_to_move), 2)

        # Verify mass_dest argument
        expected_dest = os.path.join('/mass/path/to/variable', 'embargoed', 'v20190526')
        self.assertEqual(call_args[0][1], expected_dest)

        # Verify simulation flag
        self.assertEqual(call_args[1]['simulation'], False)
        self.assertEqual(call_args[1]['check_mass_location'], True)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_calls_mass_rmdir(self, mock_mass_move, mock_mass_rmdir,
                                         mock_mkdtemp, mock_write_info, mock_mass_put,
                                         mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd calls mass_rmdir."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify mass_rmdir was called
        mock_mass_rmdir.assert_called_once()
        call_args = mock_mass_rmdir.call_args

        # Verify directory to delete
        expected_dir = os.path.join('/mass/path/to/variable', 'available', 'v20180101')
        self.assertEqual(call_args[0][0], expected_dir)
        self.assertEqual(call_args[1]['simulation'], False)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_creates_superseded_info_file(self, mock_mass_move, mock_mass_rmdir,
                                                     mock_mkdtemp, mock_write_info,
                                                     mock_mass_put, mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd creates superseded info file."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify _write_superseded_info_file was called
        mock_write_info.assert_called_once()
        call_args = mock_write_info.call_args[0]

        # Verify files_to_move
        self.assertEqual(len(call_args[0]), 2)

        # Verify mass_dest
        expected_dest = os.path.join('/mass/path/to/variable', 'embargoed', 'v20190526')
        self.assertEqual(call_args[1], expected_dest)

        # Verify log_path
        expected_log_path = os.path.join('/tmp/test_dir', 'Amon_tas_superseded.log')
        self.assertEqual(call_args[2], expected_log_path)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_calls_mass_put(self, mock_mass_move, mock_mass_rmdir,
                                       mock_mkdtemp, mock_write_info, mock_mass_put,
                                       mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd calls mass_put."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify mass_put was called
        mock_mass_put.assert_called_once()
        call_args = mock_mass_put.call_args

        # Verify log file list
        expected_log_path = os.path.join('/tmp/test_dir', 'Amon_tas_superseded.log')
        self.assertEqual(call_args[0][0], [expected_log_path])

        # Verify superseded directory
        expected_superseded_dir = os.path.join('/mass/path/to/variable', 'superseded', 'v20180101')
        self.assertEqual(call_args[0][1], expected_superseded_dir)

        # Verify flags
        self.assertEqual(call_args[1]['simulation'], False)
        self.assertEqual(call_args[1]['check_mass_location'], True)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_cleans_up_temp_directory(self, mock_mass_move, mock_mass_rmdir,
                                                  mock_mkdtemp, mock_write_info,
                                                  mock_mass_put, mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd cleans up temp directory."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify shutil.rmtree was called with temp directory
        mock_rmtree.assert_called_once_with('/tmp/test_dir')

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_with_simulation_true(self, mock_mass_move, mock_mass_rmdir,
                                              mock_mkdtemp, mock_write_info, mock_mass_put,
                                              mock_rmtree):
        """Test move_files_for_prepending_and_appending_cmd with simulation=True."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=True)

        # Verify simulation flag is passed to mass operations
        self.assertEqual(mock_mass_move.call_args[1]['simulation'], True)
        self.assertEqual(mock_mass_rmdir.call_args[1]['simulation'], True)
        self.assertEqual(mock_mass_put.call_args[1]['simulation'], True)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_with_simulation_false(self, mock_mass_move, mock_mass_rmdir,
                                               mock_mkdtemp, mock_write_info, mock_mass_put,
                                               mock_rmtree):
        """Test move_files_for_prepending_and_appending_cmd with simulation=False."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify simulation flag is False
        self.assertEqual(mock_mass_move.call_args[1]['simulation'], False)
        self.assertEqual(mock_mass_rmdir.call_args[1]['simulation'], False)
        self.assertEqual(mock_mass_put.call_args[1]['simulation'], False)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_with_empty_available_files(self, mock_mass_move, mock_mass_rmdir,
                                                    mock_mkdtemp, mock_write_info,
                                                    mock_mass_put, mock_rmtree):
        """Test move_files_for_prepending_and_appending_cmd with empty AVAILABLE raises TypeError."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()
        var_dict['stored_data']['AVAILABLE'] = {}

        # When AVAILABLE is empty, old_datestamp becomes None and os.path.join fails
        with self.assertRaises(TypeError):
            move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

    @patch('cdds.archive.mass.logging.getLogger')
    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_logs_info_messages(self, mock_mass_move, mock_mass_rmdir,
                                            mock_mkdtemp, mock_write_info, mock_mass_put,
                                            mock_rmtree, mock_get_logger):
        """Test that move_files_for_prepending_and_appending_cmd logs info messages."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify logger.info was called
        self.assertGreaterEqual(mock_logger.info.call_count, 3)

        # Check for expected log messages
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Moving files to new datestamp' in msg for msg in info_calls))
        self.assertTrue(any('Deleting old directory' in msg for msg in info_calls))
        self.assertTrue(any('Creating superseded directory' in msg for msg in info_calls))

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_uses_correct_datestamps(self, mock_mass_move, mock_mass_rmdir,
                                                 mock_mkdtemp, mock_write_info, mock_mass_put,
                                                 mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd uses correct datestamps."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify mass_move destination uses new_datestamp
        mass_move_dest = mock_mass_move.call_args[0][1]
        self.assertIn('v20190526', mass_move_dest)

        # Verify mass_rmdir uses old_datestamp
        rmdir_path = mock_mass_rmdir.call_args[0][0]
        self.assertIn('v20180101', rmdir_path)

        # Verify mass_put superseded directory uses old_datestamp
        superseded_dir = mock_mass_put.call_args[0][1]
        self.assertIn('v20180101', superseded_dir)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_uses_data_publication_status_dict(self, mock_mass_move, mock_mass_rmdir,
                                                           mock_mkdtemp, mock_write_info,
                                                           mock_mass_put, mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd uses DATA_PUBLICATION_STATUS_DICT."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify paths use values from DATA_PUBLICATION_STATUS_DICT
        mass_move_dest = mock_mass_move.call_args[0][1]
        self.assertIn(DATA_PUBLICATION_STATUS_DICT['EMBARGOED'], mass_move_dest)

        rmdir_path = mock_mass_rmdir.call_args[0][0]
        self.assertIn(DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], rmdir_path)

        superseded_dir = mock_mass_put.call_args[0][1]
        self.assertIn(DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], superseded_dir)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_uses_mass_path_from_var_dict(self, mock_mass_move, mock_mass_rmdir,
                                                      mock_mkdtemp, mock_write_info,
                                                      mock_mass_put, mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd uses mass_path from var_dict."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()
        var_dict['mass_path'] = '/custom/mass/path'

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify all paths use the custom mass_path
        mass_move_dest = mock_mass_move.call_args[0][1]
        self.assertTrue(mass_move_dest.startswith('/custom/mass/path'))

        rmdir_path = mock_mass_rmdir.call_args[0][0]
        self.assertTrue(rmdir_path.startswith('/custom/mass/path'))

        superseded_dir = mock_mass_put.call_args[0][1]
        self.assertTrue(superseded_dir.startswith('/custom/mass/path'))

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_log_filename_format(self, mock_mass_move, mock_mass_rmdir,
                                             mock_mkdtemp, mock_write_info, mock_mass_put,
                                             mock_rmtree):
        """Test that move_files_for_prepending_and_appending_cmd creates correctly named log file."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify log filename format: {mip_table_id}_{variable_id}_superseded.log
        log_path = mock_write_info.call_args[0][2]
        expected_filename = 'Amon_tas_superseded.log'
        self.assertTrue(log_path.endswith(expected_filename))

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_operation_order(self, mock_mass_move, mock_mass_rmdir,
                                         mock_mkdtemp, mock_write_info, mock_mass_put,
                                         mock_rmtree):
        """Test that operations are performed in the correct order."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = self.var_dict_base.copy()

        # Track call order
        call_order = []
        mock_mass_move.side_effect = lambda *args, **kwargs: call_order.append('mass_move')
        mock_mass_rmdir.side_effect = lambda *args, **kwargs: call_order.append('mass_rmdir')
        mock_write_info.side_effect = lambda *args, **kwargs: call_order.append('write_info')
        mock_mass_put.side_effect = lambda *args, **kwargs: call_order.append('mass_put')
        mock_rmtree.side_effect = lambda *args: call_order.append('rmtree')

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify order: mass_move, mass_rmdir, write_info, mass_put, rmtree
        expected_order = ['mass_move', 'mass_rmdir', 'write_info', 'mass_put', 'rmtree']
        self.assertEqual(call_order, expected_order)

    @patch('cdds.archive.mass.shutil.rmtree')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass._write_superseded_info_file')
    @patch('cdds.archive.mass.tempfile.mkdtemp')
    @patch('cdds.archive.mass.mass_rmdir')
    @patch('cdds.archive.mass.mass_move')
    def test_move_files_with_different_variable(self, mock_mass_move, mock_mass_rmdir,
                                                 mock_mkdtemp, mock_write_info, mock_mass_put,
                                                 mock_rmtree):
        """Test move_files_for_prepending_and_appending_cmd with different variable."""
        mock_mkdtemp.return_value = '/tmp/test_dir'
        var_dict = {
            'variable_id': 'pr',
            'mip_table_id': 'day',
            'mass_path': '/mass/path/to/pr',
            'new_datestamp': 'v20200101',
            'stored_data': {
                'AVAILABLE': {
                    'v20190101': ['/mass/path/to/pr/available/v20190101/file.nc']
                }
            }
        }

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Verify log filename uses correct variable and mip_table
        log_path = mock_write_info.call_args[0][2]
        self.assertTrue(log_path.endswith('day_pr_superseded.log'))


if __name__ == '__main__':
    unittest.main()
