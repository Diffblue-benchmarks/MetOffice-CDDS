"""Tests for cdds.archive.mass.cleanup_archive_dir function."""
import logging
import unittest
from unittest.mock import Mock, patch, call

from cdds.archive.mass import cleanup_archive_dir


class TestCleanupArchiveDir(unittest.TestCase):
    """Test suite for cleanup_archive_dir function."""

    def setUp(self):
        """Set up test fixtures."""
        self.var_dict_base = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status': 'FIRST_PUBLICATION',
        }
        self.archive_root_dir = '/mass/root/archive'

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_calls_mass_rm_empty_dirs(self, mock_get_logger,
                                                           mock_get_mass_path,
                                                           mock_rm_empty_dirs):
        """Test cleanup_archive_dir calls mass_rm_empty_dirs with correct arguments."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify mass_rm_empty_dirs was called
        mock_rm_empty_dirs.assert_called_once_with(
            self.archive_root_dir,
            ['/mass/path/to/variable'],
            False
        )

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_calls_get_mass_path_for_each_variable(self, mock_get_logger,
                                                                         mock_get_mass_path,
                                                                         mock_rm_empty_dirs):
        """Test cleanup_archive_dir calls get_mass_path for each variable."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.side_effect = ['/mass/path1', '/mass/path2', '/mass/path3']
        mock_rm_empty_dirs.return_value = []

        var_dict_2 = self.var_dict_base.copy()
        var_dict_2['variable_id'] = 'pr'

        var_dict_3 = self.var_dict_base.copy()
        var_dict_3['variable_id'] = 'tos'

        mip_approved_variables = [self.var_dict_base.copy(), var_dict_2, var_dict_3]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify get_mass_path was called 3 times
        self.assertEqual(mock_get_mass_path.call_count, 3)

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_passes_simulation_flag(self, mock_get_logger,
                                                         mock_get_mass_path,
                                                         mock_rm_empty_dirs):
        """Test cleanup_archive_dir passes simulation flag to mass_rm_empty_dirs."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=True)

        # Verify simulation flag was passed
        mock_rm_empty_dirs.assert_called_once_with(
            self.archive_root_dir,
            ['/mass/path/to/variable'],
            True
        )

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_logs_cleanup_start(self, mock_get_logger,
                                                     mock_get_mass_path,
                                                     mock_rm_empty_dirs):
        """Test cleanup_archive_dir logs cleanup start message."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify cleanup start message was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Clean up archive directory' in msg for msg in info_calls))
        self.assertTrue(any(self.archive_root_dir in msg for msg in info_calls))

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_logs_removing_message(self, mock_get_logger,
                                                        mock_get_mass_path,
                                                        mock_rm_empty_dirs):
        """Test cleanup_archive_dir logs removing empty directories message."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify removing message was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Removing all empty directories' in msg for msg in info_calls))

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_logs_removed_directories(self, mock_get_logger,
                                                           mock_get_mass_path,
                                                           mock_rm_empty_dirs):
        """Test cleanup_archive_dir logs removed directories."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        removed_dirs = ['/mass/dir1', '/mass/dir2', '/mass/dir3']
        mock_rm_empty_dirs.return_value = removed_dirs

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify removed directories were logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Remove following directories' in msg for msg in info_calls))
        # Check that all directories appear in the log
        joined_msg = ' '.join(info_calls)
        for dir_path in removed_dirs:
            self.assertIn(dir_path, joined_msg)

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_logs_completion_with_simulation_true(self, mock_get_logger,
                                                                       mock_get_mass_path,
                                                                       mock_rm_empty_dirs):
        """Test cleanup_archive_dir logs simulation complete when simulation=True."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=True)

        # Verify simulation complete message was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Clean up simulation complete' in msg for msg in info_calls))

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_logs_completion_with_simulation_false(self, mock_get_logger,
                                                                        mock_get_mass_path,
                                                                        mock_rm_empty_dirs):
        """Test cleanup_archive_dir logs complete when simulation=False."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify complete message was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        self.assertTrue(any('Clean up complete' in msg for msg in info_calls))
        # Should NOT have simulation message
        self.assertFalse(any('simulation complete' in msg.lower() for msg in info_calls))

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_with_empty_variable_list(self, mock_get_logger,
                                                           mock_get_mass_path,
                                                           mock_rm_empty_dirs):
        """Test cleanup_archive_dir with empty list of variables."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = []

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify mass_rm_empty_dirs was called with empty search_paths
        mock_rm_empty_dirs.assert_called_once_with(self.archive_root_dir, [], False)
        # get_mass_path should not be called
        mock_get_mass_path.assert_not_called()

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_passes_search_paths_list(self, mock_get_logger,
                                                           mock_get_mass_path,
                                                           mock_rm_empty_dirs):
        """Test cleanup_archive_dir passes list of search paths to mass_rm_empty_dirs."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.side_effect = ['/mass/path1', '/mass/path2']
        mock_rm_empty_dirs.return_value = []

        var_dict_2 = self.var_dict_base.copy()
        var_dict_2['variable_id'] = 'pr'

        mip_approved_variables = [self.var_dict_base.copy(), var_dict_2]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify search_paths list was passed
        call_args = mock_rm_empty_dirs.call_args
        self.assertEqual(call_args[0][1], ['/mass/path1', '/mass/path2'])

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_returns_none(self, mock_get_logger,
                                               mock_get_mass_path,
                                               mock_rm_empty_dirs):
        """Test cleanup_archive_dir returns None."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        result = cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify return value is None
        self.assertIsNone(result)

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_with_no_removed_directories(self, mock_get_logger,
                                                              mock_get_mass_path,
                                                              mock_rm_empty_dirs):
        """Test cleanup_archive_dir when no directories are removed."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify empty list logged (join on empty list produces empty string)
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        # Should still have the "Remove following directories" message
        self.assertTrue(any('Remove following directories' in msg for msg in info_calls))

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_with_different_archive_root_dirs(self, mock_get_logger,
                                                                   mock_get_mass_path,
                                                                   mock_rm_empty_dirs):
        """Test cleanup_archive_dir with different archive root directories."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = []

        mip_approved_variables = [self.var_dict_base.copy()]

        test_dirs = ['/mass/archive1', '/mass/archive2', '/different/root']

        for archive_dir in test_dirs:
            with self.subTest(archive_dir=archive_dir):
                mock_rm_empty_dirs.reset_mock()
                cleanup_archive_dir(archive_dir, mip_approved_variables, simulation=False)
                # Verify correct archive_dir was passed
                call_args = mock_rm_empty_dirs.call_args
                self.assertEqual(call_args[0][0], archive_dir)

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_uses_map_for_get_mass_path(self, mock_get_logger,
                                                             mock_get_mass_path,
                                                             mock_rm_empty_dirs):
        """Test cleanup_archive_dir uses map to get mass paths."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        paths = ['/mass/path1', '/mass/path2', '/mass/path3']
        mock_get_mass_path.side_effect = paths
        mock_rm_empty_dirs.return_value = []

        var_dict_2 = self.var_dict_base.copy()
        var_dict_2['variable_id'] = 'pr'

        var_dict_3 = self.var_dict_base.copy()
        var_dict_3['variable_id'] = 'tos'

        mip_approved_variables = [self.var_dict_base.copy(), var_dict_2, var_dict_3]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify all paths were collected and passed
        call_args = mock_rm_empty_dirs.call_args
        self.assertEqual(call_args[0][1], paths)

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_logs_single_removed_directory(self, mock_get_logger,
                                                                mock_get_mass_path,
                                                                mock_rm_empty_dirs):
        """Test cleanup_archive_dir logs single removed directory correctly."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = ['/mass/single/dir']

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify single directory was logged
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        joined_msg = ' '.join(info_calls)
        self.assertIn('/mass/single/dir', joined_msg)

    @patch('cdds.archive.mass.mass_rm_empty_dirs')
    @patch('cdds.archive.mass.get_mass_path')
    @patch('cdds.archive.mass.logging.getLogger')
    def test_cleanup_archive_dir_logging_order(self, mock_get_logger,
                                                mock_get_mass_path,
                                                mock_rm_empty_dirs):
        """Test cleanup_archive_dir logs messages in correct order."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_get_mass_path.return_value = '/mass/path/to/variable'
        mock_rm_empty_dirs.return_value = ['/mass/dir1']

        mip_approved_variables = [self.var_dict_base.copy()]

        cleanup_archive_dir(self.archive_root_dir, mip_approved_variables, simulation=False)

        # Verify logging order
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        # Should have at least 4 info calls in order
        self.assertGreaterEqual(len(info_calls), 4)
        # 1. Clean up archive directory
        self.assertIn('Clean up archive directory', info_calls[0])
        # 2. Removing all empty directories
        self.assertIn('Removing all empty directories', info_calls[1])
        # 3. Remove following directories
        self.assertIn('Remove following directories', info_calls[2])
        # 4. Clean up complete
        self.assertIn('Clean up complete', info_calls[3])


if __name__ == '__main__':
    unittest.main()
