# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.list_cmor_files
"""
import os
import pytest
import tempfile
from unittest.mock import Mock, patch

from cdds.convert.concatenation.concatenation_setup import list_cmor_files


class TestListCmorFiles:
    """Tests for the list_cmor_files function."""

    def setup_method(self):
        """Set up test fixtures with temporary directory and files."""
        self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """Clean up temporary files and directories."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _create_file(self, path):
        """Helper to create a file at the given path."""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write('')

    def _mock_plugin_with_pattern(self, cmor_pattern):
        """
        Helper to create a mock plugin that returns True for files matching pattern.

        Since we need to mock the plugin system to avoid external dependencies,
        we create a mock that simulates the is_cmor_file behavior.
        """
        mock_model_file_info = Mock()
        mock_model_file_info.is_cmor_file.side_effect = lambda filename: cmor_pattern in filename

        mock_plugin = Mock()
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        return mock_plugin_store

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_finds_matching_files(self, mock_plugin_store_class):
        """Test that list_cmor_files finds files matching the pattern."""
        # Create test files
        self._create_file(os.path.join(self.temp_dir, 'var_table_model_exp_r1_20000101-20001231.nc'))
        self._create_file(os.path.join(self.temp_dir, 'var_table_model_exp_r1_20010101-20011231.nc'))
        self._create_file(os.path.join(self.temp_dir, 'other_file.txt'))

        # Mock plugin to accept files with 'var_table' pattern
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('var_table')

        result = list_cmor_files(self.temp_dir, 'var_*.nc')

        assert len(result) == 2
        assert all('var_table' in f for f in result)
        assert not any('other_file.txt' in f for f in result)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_with_mip_table(self, mock_plugin_store_class):
        """Test that list_cmor_files searches in mip_table subdirectory."""
        # Create test files in mip_table subdirectory
        mip_dir = os.path.join(self.temp_dir, 'Amon')
        self._create_file(os.path.join(mip_dir, 'var_Amon_model_exp_r1_20000101-20001231.nc'))
        self._create_file(os.path.join(mip_dir, 'var_Amon_model_exp_r1_20010101-20011231.nc'))

        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('var_Amon')

        result = list_cmor_files(self.temp_dir, 'var_*.nc', mip_table='Amon')

        assert len(result) == 2
        assert all('Amon' in f for f in result)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_non_recursive_only_top_level(self, mock_plugin_store_class):
        """Test that non-recursive search only finds files in top-level directory."""
        # Create files in top level and subdirectory
        self._create_file(os.path.join(self.temp_dir, 'top_level.nc'))
        subdir = os.path.join(self.temp_dir, 'subdir')
        self._create_file(os.path.join(subdir, 'nested.nc'))

        # Mock plugin to accept all .nc files
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('.nc')

        result = list_cmor_files(self.temp_dir, '*.nc', recursive=False)

        # Should only find top-level file
        assert len(result) == 1
        assert 'top_level.nc' in result[0]
        assert not any('nested.nc' in f for f in result)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_recursive_finds_nested_files(self, mock_plugin_store_class):
        """Test that recursive search finds files in subdirectories."""
        # Create files in multiple levels
        self._create_file(os.path.join(self.temp_dir, 'top_level.nc'))
        subdir1 = os.path.join(self.temp_dir, 'subdir1')
        self._create_file(os.path.join(subdir1, 'nested1.nc'))
        subdir2 = os.path.join(subdir1, 'subdir2')
        self._create_file(os.path.join(subdir2, 'nested2.nc'))

        # Mock plugin to accept all .nc files
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('.nc')

        result = list_cmor_files(self.temp_dir, '*.nc', recursive=True)

        # Should find all files
        assert len(result) == 3
        assert any('top_level.nc' in f for f in result)
        assert any('nested1.nc' in f for f in result)
        assert any('nested2.nc' in f for f in result)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_filters_non_cmor_files(self, mock_plugin_store_class):
        """Test that files not matching CMOR pattern are filtered out."""
        # Create files that match glob but not CMOR pattern
        self._create_file(os.path.join(self.temp_dir, 'var_table_model_exp_r1_20000101-20001231.nc'))
        self._create_file(os.path.join(self.temp_dir, 'var_invalid_file.nc'))

        # Mock plugin to only accept files with specific pattern
        mock_model_file_info = Mock()
        mock_model_file_info.is_cmor_file.side_effect = lambda f: '20000101-20001231' in f

        mock_plugin = Mock()
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin
        mock_plugin_store_class.instance.return_value = mock_plugin_store

        result = list_cmor_files(self.temp_dir, 'var_*.nc')

        # Should only find the CMOR file
        assert len(result) == 1
        assert '20000101-20001231' in result[0]

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_empty_directory(self, mock_plugin_store_class):
        """Test that list_cmor_files returns empty list for empty directory."""
        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('.nc')

        result = list_cmor_files(self.temp_dir, '*.nc')

        assert result == []

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_no_matching_pattern(self, mock_plugin_store_class):
        """Test that list_cmor_files returns empty list when no files match pattern."""
        # Create files that don't match the pattern
        self._create_file(os.path.join(self.temp_dir, 'file1.txt'))
        self._create_file(os.path.join(self.temp_dir, 'file2.dat'))

        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('.nc')

        result = list_cmor_files(self.temp_dir, '*.nc')

        assert result == []

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_wildcard_patterns(self, mock_plugin_store_class):
        """Test list_cmor_files with various wildcard patterns."""
        # Create files with different prefixes
        self._create_file(os.path.join(self.temp_dir, 'tas_Amon_model_exp_r1_20000101-20001231.nc'))
        self._create_file(os.path.join(self.temp_dir, 'pr_Amon_model_exp_r1_20000101-20001231.nc'))
        self._create_file(os.path.join(self.temp_dir, 'tos_Omon_model_exp_r1_20000101-20001231.nc'))

        # Mock plugin to accept all
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('_')

        # Test with specific variable pattern
        result = list_cmor_files(self.temp_dir, 'tas_*.nc')
        assert len(result) == 1
        assert 'tas_' in result[0]

        # Test with table pattern
        result = list_cmor_files(self.temp_dir, '*_Amon_*.nc')
        assert len(result) == 2
        assert all('Amon' in f for f in result)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_returns_full_paths(self, mock_plugin_store_class):
        """Test that list_cmor_files returns full paths to files."""
        filename = 'var_table_model_exp_r1_20000101-20001231.nc'
        self._create_file(os.path.join(self.temp_dir, filename))

        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('var_table')

        result = list_cmor_files(self.temp_dir, 'var_*.nc')

        assert len(result) == 1
        # Should be full path
        assert result[0] == os.path.join(self.temp_dir, filename)
        assert os.path.isabs(result[0])

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_with_climatology_files(self, mock_plugin_store_class):
        """Test that list_cmor_files handles climatology files with -clim.nc extension."""
        # Create regular and climatology files
        self._create_file(os.path.join(self.temp_dir, 'var_table_model_exp_r1_20000101-20001231.nc'))
        self._create_file(os.path.join(self.temp_dir, 'var_table_model_exp_r1_20000101-20001231-clim.nc'))

        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('var_table')

        result = list_cmor_files(self.temp_dir, 'var_*.nc')

        # Should find both files
        assert len(result) == 2
        assert any('-clim.nc' in f for f in result)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_mip_table_nonexistent_directory(self, mock_plugin_store_class):
        """Test that list_cmor_files handles nonexistent mip_table directory gracefully."""
        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('.nc')

        # Search in nonexistent mip_table subdirectory
        result = list_cmor_files(self.temp_dir, '*.nc', mip_table='NonexistentTable')

        # Should return empty list without error
        assert result == []

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_multiple_mip_tables_structure(self, mock_plugin_store_class):
        """Test list_cmor_files with multiple mip table directories."""
        # Create files in different mip tables
        amon_dir = os.path.join(self.temp_dir, 'Amon')
        omon_dir = os.path.join(self.temp_dir, 'Omon')
        self._create_file(os.path.join(amon_dir, 'tas_Amon_model_exp_r1_20000101-20001231.nc'))
        self._create_file(os.path.join(omon_dir, 'tos_Omon_model_exp_r1_20000101-20001231.nc'))

        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('_')

        # Search only in Amon
        result = list_cmor_files(self.temp_dir, '*.nc', mip_table='Amon')
        assert len(result) == 1
        assert 'Amon' in result[0]
        assert 'Omon' not in result[0]

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_nested_in_mip_table_with_recursive(self, mock_plugin_store_class):
        """Test recursive search within mip_table directory."""
        # Create nested structure within mip_table
        amon_dir = os.path.join(self.temp_dir, 'Amon')
        var_dir = os.path.join(amon_dir, 'tas')
        self._create_file(os.path.join(amon_dir, 'file1.nc'))
        self._create_file(os.path.join(var_dir, 'file2.nc'))

        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('.nc')

        # Non-recursive should only find file1
        result = list_cmor_files(self.temp_dir, '*.nc', mip_table='Amon', recursive=False)
        assert len(result) == 1
        assert 'file1.nc' in result[0]

        # Recursive should find both
        result = list_cmor_files(self.temp_dir, '*.nc', mip_table='Amon', recursive=True)
        assert len(result) == 2

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    def test_list_cmor_files_case_sensitive_pattern(self, mock_plugin_store_class):
        """Test that pattern matching is case-sensitive."""
        # Create files with different cases
        self._create_file(os.path.join(self.temp_dir, 'var_table.nc'))
        self._create_file(os.path.join(self.temp_dir, 'VAR_table.nc'))

        # Mock plugin
        mock_plugin_store_class.instance.return_value = self._mock_plugin_with_pattern('_table')

        # Pattern should be case-sensitive
        result = list_cmor_files(self.temp_dir, 'var_*.nc')
        assert len(result) == 1
        assert 'var_table.nc' in result[0]
        assert not any('VAR_table.nc' in f for f in result)
