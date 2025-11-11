# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
from unittest.mock import patch, call
from cdds.common.mass import mass_rm_empty_dirs


class TestMassRmEmptyDirs:
    """Tests for mass_rm_empty_dirs function"""

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_no_empty_directories_returns_empty_list(self, mock_list_empty, mock_rmdir, caplog):
        """Test that when no empty directories found, returns empty list and logs info"""
        import logging
        caplog.set_level(logging.INFO)

        mass_root_path = "moose:/test/path"
        mock_list_empty.return_value = []

        result = mass_rm_empty_dirs(mass_root_path, simulation=False)

        assert result == []
        assert "No empty directories found. Nothing to delete." in caplog.text
        mock_list_empty.assert_called_once_with(mass_root_path, None, False)
        mock_rmdir.assert_not_called()

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_none_empty_directories_causes_attribute_error(self, mock_list_empty, mock_rmdir):
        """Test that when None is returned for empty directories, raises AttributeError

        Note: This test documents a bug in the mass_rm_empty_dirs function where
        if mass_list_empty_dirs returns None, the code tries to call .sort() on None
        causing an AttributeError on line 109.
        """
        mass_root_path = "moose:/test/path"
        mock_list_empty.return_value = None

        with pytest.raises(AttributeError) as excinfo:
            mass_rm_empty_dirs(mass_root_path, simulation=False)

        assert "'NoneType' object has no attribute 'sort'" in str(excinfo.value)
        mock_rmdir.assert_not_called()

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_single_empty_directory_removed(self, mock_list_empty, mock_rmdir, caplog):
        """Test that single empty directory is removed"""
        import logging
        caplog.set_level(logging.INFO)

        mass_root_path = "moose:/test/path"
        empty_dir = "moose:/test/path/empty"
        mock_list_empty.return_value = [empty_dir]

        result = mass_rm_empty_dirs(mass_root_path, simulation=False)

        assert result == [empty_dir]
        assert f"Deleting following empty directories: {empty_dir}" in caplog.text
        mock_list_empty.assert_called_once_with(mass_root_path, None, False)
        mock_rmdir.assert_called_once_with(empty_dir, False)

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_multiple_empty_directories_sorted_by_depth(self, mock_list_empty, mock_rmdir, caplog):
        """Test that multiple empty directories are removed in order from deepest to shallowest"""
        import logging
        caplog.set_level(logging.INFO)

        mass_root_path = "moose:/test/path"
        # Unsorted list - different depths
        empty_dirs = [
            "moose:/test/path/a",
            "moose:/test/path/b/c/d/e",
            "moose:/test/path/b/c",
            "moose:/test/path/b/c/d",
        ]
        mock_list_empty.return_value = empty_dirs

        result = mass_rm_empty_dirs(mass_root_path, simulation=False)

        # Should be sorted by length (longest first)
        expected_order = [
            "moose:/test/path/b/c/d/e",  # length 24
            "moose:/test/path/b/c/d",    # length 22
            "moose:/test/path/b/c",      # length 20
            "moose:/test/path/a",        # length 18
        ]

        assert result == expected_order
        assert "Deleting following empty directories:" in caplog.text

        # Verify rmdir called for each directory in correct order
        expected_calls = [call(d, False) for d in expected_order]
        mock_rmdir.assert_has_calls(expected_calls)
        assert mock_rmdir.call_count == 4

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_simulation_mode(self, mock_list_empty, mock_rmdir):
        """Test that simulation mode is passed to mass_list_empty_dirs and mass_rmdir"""
        mass_root_path = "moose:/test/path"
        empty_dirs = ["moose:/test/path/empty1", "moose:/test/path/empty2"]
        mock_list_empty.return_value = empty_dirs

        result = mass_rm_empty_dirs(mass_root_path, simulation=True)

        assert result == sorted(empty_dirs, key=len, reverse=True)
        mock_list_empty.assert_called_once_with(mass_root_path, None, True)
        # Verify simulation=True passed to mass_rmdir
        for empty_dir in sorted(empty_dirs, key=len, reverse=True):
            assert call(empty_dir, True) in mock_rmdir.call_args_list

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_with_search_mass_paths_parameter(self, mock_list_empty, mock_rmdir):
        """Test that search_mass_paths parameter is passed through to mass_list_empty_dirs"""
        mass_root_path = "moose:/test/path"
        search_paths = ["moose:/test/path/a", "moose:/test/path/b"]
        empty_dirs = ["moose:/test/path/a/empty"]
        mock_list_empty.return_value = empty_dirs

        result = mass_rm_empty_dirs(mass_root_path, search_mass_paths=search_paths, simulation=False)

        assert result == empty_dirs
        mock_list_empty.assert_called_once_with(mass_root_path, search_paths, False)
        mock_rmdir.assert_called_once_with(empty_dirs[0], False)

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_debug_logging_for_each_deletion(self, mock_list_empty, mock_rmdir, caplog):
        """Test that debug logging occurs for each deleted directory"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_root_path = "moose:/test/path"
        empty_dirs = ["moose:/test/path/a", "moose:/test/path/b"]
        mock_list_empty.return_value = empty_dirs

        mass_rm_empty_dirs(mass_root_path, simulation=False)

        # Check debug logs for each deletion
        for empty_dir in empty_dirs:
            assert f"Deleted empty directory: {empty_dir}" in caplog.text

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_directories_with_same_length_maintain_relative_order(self, mock_list_empty, mock_rmdir):
        """Test that directories with same length maintain their relative order after sorting"""
        mass_root_path = "moose:/test/path"
        # Directories with same length
        empty_dirs = [
            "moose:/test/path/aaa",
            "moose:/test/path/bbb",
            "moose:/test/path/ccc",
        ]
        mock_list_empty.return_value = empty_dirs

        result = mass_rm_empty_dirs(mass_root_path, simulation=False)

        # All have same length, so order should be maintained (stable sort)
        assert result == empty_dirs
        mock_rmdir.assert_has_calls([call(d, False) for d in empty_dirs])

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_deeply_nested_directories(self, mock_list_empty, mock_rmdir):
        """Test with deeply nested directory structure"""
        mass_root_path = "moose:/test"
        empty_dirs = [
            "moose:/test/a",
            "moose:/test/a/b",
            "moose:/test/a/b/c",
            "moose:/test/a/b/c/d",
            "moose:/test/a/b/c/d/e",
            "moose:/test/a/b/c/d/e/f",
        ]
        mock_list_empty.return_value = empty_dirs

        result = mass_rm_empty_dirs(mass_root_path, simulation=False)

        # Should be sorted by length in reverse (longest/deepest paths first)
        # Since these paths are nested, longest = deepest
        expected_order = [
            "moose:/test/a/b/c/d/e/f",  # length 25
            "moose:/test/a/b/c/d/e",    # length 23
            "moose:/test/a/b/c/d",      # length 21
            "moose:/test/a/b/c",        # length 19
            "moose:/test/a/b",          # length 17
            "moose:/test/a",            # length 15
        ]
        assert result == expected_order

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_default_parameters(self, mock_list_empty, mock_rmdir):
        """Test function with only required parameter (defaults for optional parameters)"""
        mass_root_path = "moose:/test/path"
        empty_dirs = ["moose:/test/path/empty"]
        mock_list_empty.return_value = empty_dirs

        result = mass_rm_empty_dirs(mass_root_path)

        assert result == empty_dirs
        # Verify defaults: search_mass_paths=None, simulation=False
        mock_list_empty.assert_called_once_with(mass_root_path, None, False)
        mock_rmdir.assert_called_once_with(empty_dirs[0], False)

    @patch('cdds.common.mass.mass_rmdir')
    @patch('cdds.common.mass.mass_list_empty_dirs')
    def test_logging_includes_all_directories_in_deletion_message(self, mock_list_empty, mock_rmdir, caplog):
        """Test that the info log message includes all directories to be deleted"""
        import logging
        caplog.set_level(logging.INFO)

        mass_root_path = "moose:/test/path"
        empty_dirs = [
            "moose:/test/path/a",
            "moose:/test/path/b",
            "moose:/test/path/c",
        ]
        mock_list_empty.return_value = empty_dirs

        mass_rm_empty_dirs(mass_root_path, simulation=False)

        # The log message should contain all directories joined with ', '
        assert "Deleting following empty directories:" in caplog.text
        for empty_dir in empty_dirs:
            assert empty_dir in caplog.text
