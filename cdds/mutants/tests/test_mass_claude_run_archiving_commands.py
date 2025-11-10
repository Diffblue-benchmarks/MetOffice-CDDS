# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`run_archiving_commands` in :mod:`cdds.archive.mass`.
"""
import unittest
from unittest.mock import Mock, patch, call

import pytest

from cdds.archive.mass import run_archiving_commands, MASS_PREPROC_CMD


class TestRunArchivingCommands(unittest.TestCase):
    """
    Tests for :func:`run_archiving_commands` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.var_dict_base = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mass_path': '/mass/path/to/variable',
            'mass_status_suffix': 'embargoed/v20190526',
            'mass_status': 'FIRST_PUBLICATION',
            'mip_output_files': ['/local/path/file1.nc', '/local/path/file2.nc']
        }

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_calls_get_mass_path(self, mock_get_mass_path,
                                                         mock_mass_mkdir, mock_mass_put):
        """Test that run_archiving_commands calls get_mass_path."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()

        run_archiving_commands(var_dict, simulation=False)

        # Verify get_mass_path was called
        mock_get_mass_path.assert_called_once_with(var_dict)

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_calls_mass_mkdir(self, mock_get_mass_path,
                                                      mock_mass_mkdir, mock_mass_put):
        """Test that run_archiving_commands calls mass_mkdir."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()

        run_archiving_commands(var_dict, simulation=False)

        # Verify mass_mkdir was called
        mock_mass_mkdir.assert_called_once()
        call_args = mock_mass_mkdir.call_args

        # Verify arguments
        self.assertEqual(call_args[0][0], '/mass/destination')
        self.assertEqual(call_args[1]['simulation'], False)
        self.assertEqual(call_args[1]['create_parents'], True)
        self.assertEqual(call_args[1]['exist_ok'], True)

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_calls_mass_put_when_files_present(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put):
        """Test that run_archiving_commands calls mass_put when files are present."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()

        run_archiving_commands(var_dict, simulation=False)

        # Verify mass_put was called
        mock_mass_put.assert_called_once()
        call_args = mock_mass_put.call_args

        # Verify arguments
        self.assertEqual(call_args[0][0], ['/local/path/file1.nc', '/local/path/file2.nc'])
        self.assertEqual(call_args[0][1], '/mass/destination')
        self.assertEqual(call_args[1]['simulation'], False)
        self.assertEqual(call_args[1]['check_mass_location'], False)

    @patch('cdds.archive.mass.logging.getLogger')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_does_not_call_mass_put_when_no_files(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put, mock_get_logger):
        """Test that run_archiving_commands does not call mass_put when mip_output_files is empty."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = []

        run_archiving_commands(var_dict, simulation=False)

        # Verify mass_put was NOT called
        mock_mass_put.assert_not_called()

        # Verify log message about files already in MASS
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('All files already found in MASS' in msg for msg in info_calls))

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_with_simulation_true(self, mock_get_mass_path,
                                                          mock_mass_mkdir, mock_mass_put):
        """Test run_archiving_commands with simulation=True."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()

        run_archiving_commands(var_dict, simulation=True)

        # Verify simulation flag is passed
        self.assertEqual(mock_mass_mkdir.call_args[1]['simulation'], True)
        self.assertEqual(mock_mass_put.call_args[1]['simulation'], True)

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_with_simulation_false(self, mock_get_mass_path,
                                                           mock_mass_mkdir, mock_mass_put):
        """Test run_archiving_commands with simulation=False."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()

        run_archiving_commands(var_dict, simulation=False)

        # Verify simulation flag is passed
        self.assertEqual(mock_mass_mkdir.call_args[1]['simulation'], False)
        self.assertEqual(mock_mass_put.call_args[1]['simulation'], False)

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_no_preprocessing_for_first_publication(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put):
        """Test run_archiving_commands with FIRST_PUBLICATION (no preprocessing)."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'FIRST_PUBLICATION'

        # Should not raise exception
        run_archiving_commands(var_dict, simulation=False)

        # Verify main operations were still called
        mock_get_mass_path.assert_called_once()
        mock_mass_mkdir.assert_called_once()
        mock_mass_put.assert_called_once()

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_with_appending_preprocessing(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put):
        """Test run_archiving_commands with APPENDING status (has preprocessing)."""
        mock_get_mass_path.return_value = '/mass/destination'
        mock_preproc = Mock(return_value=None)

        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'APPENDING'

        # Patch the MASS_PREPROC_CMD dictionary
        with patch.dict('cdds.archive.mass.MASS_PREPROC_CMD', {'APPENDING': mock_preproc}):
            run_archiving_commands(var_dict, simulation=False)

        # Verify preprocessing was called
        mock_preproc.assert_called_once_with(var_dict, False)

        # Verify main operations were also called
        mock_get_mass_path.assert_called_once()
        mock_mass_mkdir.assert_called_once()
        mock_mass_put.assert_called_once()

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_with_prepending_preprocessing(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put):
        """Test run_archiving_commands with PREPENDING status (has preprocessing)."""
        mock_get_mass_path.return_value = '/mass/destination'
        mock_preproc = Mock(return_value=None)

        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'PREPENDING'

        # Patch the MASS_PREPROC_CMD dictionary
        with patch.dict('cdds.archive.mass.MASS_PREPROC_CMD', {'PREPENDING': mock_preproc}):
            run_archiving_commands(var_dict, simulation=False)

        # Verify preprocessing was called
        mock_preproc.assert_called_once_with(var_dict, False)

        # Verify main operations were also called
        mock_get_mass_path.assert_called_once()
        mock_mass_mkdir.assert_called_once()
        mock_mass_put.assert_called_once()

    @patch('cdds.archive.mass.logging.getLogger')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_logs_info_message(self, mock_get_mass_path,
                                                       mock_mass_mkdir, mock_mass_put,
                                                       mock_get_logger):
        """Test that run_archiving_commands logs info message."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()

        run_archiving_commands(var_dict, simulation=False)

        # Verify info was logged
        mock_logger.info.assert_called()
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Running archive command for variable' in msg for msg in info_calls))
        self.assertTrue(any('Amon/tas' in msg for msg in info_calls))

    @patch('cdds.archive.mass.logging.getLogger')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_logs_debug_when_preprocessing(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put,
            mock_get_logger):
        """Test that run_archiving_commands logs debug messages when preprocessing is executed."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/destination'
        mock_preproc = Mock(return_value='some_return_value')

        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'APPENDING'

        # Patch the MASS_PREPROC_CMD dictionary
        with patch.dict('cdds.archive.mass.MASS_PREPROC_CMD', {'APPENDING': mock_preproc}):
            run_archiving_commands(var_dict, simulation=False)

        # Verify debug was called (should have 3 debug calls when preprocessing is present)
        self.assertGreaterEqual(mock_logger.debug.call_count, 3)

        # Check debug messages
        debug_calls = [call[0][0] for call in mock_logger.debug.call_args_list]
        self.assertTrue(any('mass preprocessing' in msg for msg in debug_calls))

    @patch('cdds.archive.mass.logging.getLogger')
    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_logs_debug_when_no_preprocessing(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put, mock_get_logger):
        """Test that run_archiving_commands logs debug when no preprocessing is needed."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'FIRST_PUBLICATION'

        run_archiving_commands(var_dict, simulation=False)

        # Verify debug was called
        mock_logger.debug.assert_called()
        debug_calls = [call[0][0] for call in mock_logger.debug.call_args_list]
        self.assertTrue(any('No Mass Preprocessing command required' in msg for msg in debug_calls))

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_returns_none(self, mock_get_mass_path,
                                                  mock_mass_mkdir, mock_mass_put):
        """Test that run_archiving_commands returns None."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()

        result = run_archiving_commands(var_dict, simulation=False)

        # Verify return value is None
        self.assertIsNone(result)

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_mass_preproc_cmd_content(self, mock_get_mass_path,
                                                              mock_mass_mkdir, mock_mass_put):
        """Test that MASS_PREPROC_CMD has expected content."""
        # Verify MASS_PREPROC_CMD structure
        self.assertIn('APPENDING', MASS_PREPROC_CMD)
        self.assertIn('PREPENDING', MASS_PREPROC_CMD)

        # Verify they're callable
        self.assertTrue(callable(MASS_PREPROC_CMD['APPENDING']))
        self.assertTrue(callable(MASS_PREPROC_CMD['PREPENDING']))

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_with_different_variables(self, mock_get_mass_path,
                                                              mock_mass_mkdir, mock_mass_put):
        """Test run_archiving_commands with different variables."""
        mock_get_mass_path.return_value = '/mass/destination'

        test_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon'},
            {'variable_id': 'pr', 'mip_table_id': 'day'},
            {'variable_id': 'hus', 'mip_table_id': 'Omon'},
        ]

        for var_info in test_vars:
            with self.subTest(variable=var_info['variable_id']):
                var_dict = self.var_dict_base.copy()
                var_dict.update(var_info)

                run_archiving_commands(var_dict, simulation=False)

                # Verify operations were called
                self.assertTrue(mock_get_mass_path.called)
                self.assertTrue(mock_mass_mkdir.called)
                self.assertTrue(mock_mass_put.called)

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_preprocessing_receives_simulation_flag(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put):
        """Test that preprocessing command receives simulation flag."""
        mock_get_mass_path.return_value = '/mass/destination'
        mock_preproc = Mock(return_value=None)

        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'APPENDING'

        # Patch the MASS_PREPROC_CMD dictionary
        with patch.dict('cdds.archive.mass.MASS_PREPROC_CMD', {'APPENDING': mock_preproc}):
            run_archiving_commands(var_dict, simulation=True)

        # Verify preprocessing received simulation flag
        call_args = mock_preproc.call_args
        self.assertEqual(call_args[0][1], True)  # simulation parameter

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_operation_order(self, mock_get_mass_path,
                                                     mock_mass_mkdir, mock_mass_put):
        """Test that operations are performed in the correct order."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()

        # Track call order
        call_order = []
        mock_get_mass_path.side_effect = lambda *args: (call_order.append('get_mass_path'), '/mass/destination')[1]
        mock_mass_mkdir.side_effect = lambda *args, **kwargs: call_order.append('mass_mkdir')
        mock_mass_put.side_effect = lambda *args, **kwargs: call_order.append('mass_put')

        run_archiving_commands(var_dict, simulation=False)

        # Verify order: get_mass_path, mass_mkdir, mass_put
        expected_order = ['get_mass_path', 'mass_mkdir', 'mass_put']
        self.assertEqual(call_order, expected_order)

    @patch('cdds.archive.mass.mass_put')
    @patch('cdds.archive.mass.mass_mkdir')
    @patch('cdds.archive.mass.get_mass_path')
    def test_run_archiving_commands_with_none_in_mip_output_files(
            self, mock_get_mass_path, mock_mass_mkdir, mock_mass_put):
        """Test run_archiving_commands behavior when mip_output_files evaluates to False."""
        mock_get_mass_path.return_value = '/mass/destination'
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = None

        run_archiving_commands(var_dict, simulation=False)

        # Verify mass_put was NOT called (None is falsy)
        mock_mass_put.assert_not_called()


if __name__ == '__main__':
    unittest.main()
