# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.cdds_files.cdds_directories module.
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import shutil

from cdds.common.cdds_files import cdds_directories
from cdds.common.plugins.grid import GridType


class TestInputDataDirectory:
    """Tests for input_data_directory function."""

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_input_data_directory_basic(self, mock_plugin_store):
        """Test input_data_directory returns correct path with basic data directory."""
        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/base/data/dir'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        result = cdds_directories.input_data_directory(request)

        assert result == '/base/data/dir/input'
        mock_plugin.data_directory.assert_called_once_with(request)

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_input_data_directory_with_trailing_slash(self, mock_plugin_store):
        """Test input_data_directory handles data directory with trailing slash."""
        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/base/data/dir/'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        result = cdds_directories.input_data_directory(request)

        # os.path.join normalizes paths, so trailing slash is removed
        assert result == '/base/data/dir/input'

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_input_data_directory_with_complex_path(self, mock_plugin_store):
        """Test input_data_directory with complex nested path."""
        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/mnt/storage/project/mip/model/exp/variant/pkg'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        result = cdds_directories.input_data_directory(request)

        assert result == '/mnt/storage/project/mip/model/exp/variant/pkg/input'


class TestOutputDataDirectory:
    """Tests for output_data_directory function."""

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_output_data_directory_basic(self, mock_plugin_store):
        """Test output_data_directory returns correct path with basic data directory."""
        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/base/data/dir'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        result = cdds_directories.output_data_directory(request)

        assert result == '/base/data/dir/output'
        mock_plugin.data_directory.assert_called_once_with(request)

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_output_data_directory_different_from_input(self, mock_plugin_store):
        """Test output_data_directory differs from input_data_directory."""
        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/base/data/dir'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        output_result = cdds_directories.output_data_directory(request)
        input_result = cdds_directories.input_data_directory(request)

        assert output_result == '/base/data/dir/output'
        assert input_result == '/base/data/dir/input'
        assert output_result != input_result


class TestRequestedVariablesFile:
    """Tests for requested_variables_file function."""

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_requested_variables_file_basic(self, mock_plugin_store, mock_component_dir):
        """Test requested_variables_file returns correct path."""
        mock_plugin = Mock()
        mock_plugin.requested_variables_list_filename.return_value = 'variables.txt'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin
        mock_component_dir.return_value = '/proc/dir/prepare'

        request = Mock()

        result = cdds_directories.requested_variables_file(request)

        assert result == '/proc/dir/prepare/variables.txt'
        mock_plugin.requested_variables_list_filename.assert_called_once_with(request)
        mock_component_dir.assert_called_once_with(request, 'prepare')

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_requested_variables_file_with_custom_filename(self, mock_plugin_store, mock_component_dir):
        """Test requested_variables_file with custom filename."""
        mock_plugin = Mock()
        mock_plugin.requested_variables_list_filename.return_value = 'custom_vars_list.txt'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin
        mock_component_dir.return_value = '/custom/proc/prepare'

        request = Mock()

        result = cdds_directories.requested_variables_file(request)

        assert result == '/custom/proc/prepare/custom_vars_list.txt'


class TestAncilFiles:
    """Tests for ancil_files function."""

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_ancil_files_single_file(self, mock_plugin_store):
        """Test ancil_files with single ancillary file."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files.return_value = ['/path/to/ancil1.nc']
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_ancil_dir = '/root/ancil'

        result = cdds_directories.ancil_files(request)

        assert result == '/path/to/ancil1.nc'
        mock_plugin.models_parameters.assert_called_once_with('test_model')
        mock_models_params.all_ancil_files.assert_called_once_with('/root/ancil')

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_ancil_files_multiple_files(self, mock_plugin_store):
        """Test ancil_files with multiple ancillary files."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files.return_value = [
            '/path/to/ancil1.nc',
            '/path/to/ancil2.nc',
            '/path/to/ancil3.nc'
        ]
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_ancil_dir = '/root/ancil'

        result = cdds_directories.ancil_files(request)

        assert result == '/path/to/ancil1.nc /path/to/ancil2.nc /path/to/ancil3.nc'

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_ancil_files_empty_list(self, mock_plugin_store):
        """Test ancil_files with empty list of files."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files.return_value = []
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_ancil_dir = '/root/ancil'

        result = cdds_directories.ancil_files(request)

        assert result == ''


class TestReplacementCoordinatesFile:
    """Tests for replacement_coordinates_file function."""

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_replacement_coordinates_file_with_filename(self, mock_plugin_store):
        """Test replacement_coordinates_file when filename is provided."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = 'coords.nc'
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_replacement_coordinates_dir = '/root/coords'

        result = cdds_directories.replacement_coordinates_file(request)

        assert result == '/root/coords/coords.nc'
        mock_plugin.grid_info.assert_called_once_with('test_model', GridType.OCEAN)

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_replacement_coordinates_file_without_filename(self, mock_plugin_store):
        """Test replacement_coordinates_file when filename is not provided."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = None
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_replacement_coordinates_dir = '/root/coords'

        result = cdds_directories.replacement_coordinates_file(request)

        assert result == ''

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_replacement_coordinates_file_with_empty_string(self, mock_plugin_store):
        """Test replacement_coordinates_file when filename is empty string."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = ''
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_replacement_coordinates_dir = '/root/coords'

        result = cdds_directories.replacement_coordinates_file(request)

        assert result == ''

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_replacement_coordinates_file_uses_ocean_grid_type(self, mock_plugin_store):
        """Test replacement_coordinates_file uses GridType.OCEAN."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = 'ocean_coords.nc'
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'ocean_model'
        request.common.root_replacement_coordinates_dir = '/ocean/coords'

        result = cdds_directories.replacement_coordinates_file(request)

        # Verify GridType.OCEAN is passed
        mock_plugin.grid_info.assert_called_once_with('ocean_model', GridType.OCEAN)
        assert result == '/ocean/coords/ocean_coords.nc'


class TestHybridHeightsFiles:
    """Tests for hybrid_heights_files function."""

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_hybrid_heights_files_single_file(self, mock_plugin_store):
        """Test hybrid_heights_files with single file."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files.return_value = ['/path/to/heights1.nc']
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_hybrid_heights_dir = '/root/heights'

        result = cdds_directories.hybrid_heights_files(request)

        assert result == '/path/to/heights1.nc'
        mock_plugin.models_parameters.assert_called_once_with('test_model')
        mock_models_params.all_hybrid_heights_files.assert_called_once_with('/root/heights')

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_hybrid_heights_files_multiple_files(self, mock_plugin_store):
        """Test hybrid_heights_files with multiple files."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files.return_value = [
            '/path/to/heights1.nc',
            '/path/to/heights2.nc'
        ]
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_hybrid_heights_dir = '/root/heights'

        result = cdds_directories.hybrid_heights_files(request)

        assert result == '/path/to/heights1.nc /path/to/heights2.nc'

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_hybrid_heights_files_empty_list(self, mock_plugin_store):
        """Test hybrid_heights_files with empty list."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files.return_value = []
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()
        request.metadata.model_id = 'test_model'
        request.common.root_hybrid_heights_dir = '/root/heights'

        result = cdds_directories.hybrid_heights_files(request)

        assert result == ''


class TestComponentDirectory:
    """Tests for component_directory function."""

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_component_directory_prepare(self, mock_plugin_store):
        """Test component_directory for prepare component."""
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        result = cdds_directories.component_directory(request, 'prepare')

        assert result == '/proc/dir/prepare'
        mock_plugin.proc_directory.assert_called_once_with(request)

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_component_directory_extract(self, mock_plugin_store):
        """Test component_directory for extract component."""
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        result = cdds_directories.component_directory(request, 'extract')

        assert result == '/proc/dir/extract'

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_component_directory_convert(self, mock_plugin_store):
        """Test component_directory for convert component."""
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        result = cdds_directories.component_directory(request, 'convert')

        assert result == '/proc/dir/convert'

    @patch('cdds.common.cdds_files.cdds_directories.PluginStore')
    def test_component_directory_custom_component(self, mock_plugin_store):
        """Test component_directory with custom component name."""
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/base/proc'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        request = Mock()

        result = cdds_directories.component_directory(request, 'custom_component')

        assert result == '/base/proc/custom_component'


class TestLogDirectory:
    """Tests for log_directory function."""

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    def test_log_directory_basic_without_creation(self, mock_component_dir):
        """Test log_directory returns correct path without creating directory."""
        mock_component_dir.return_value = '/proc/dir/component'

        request = Mock()

        result = cdds_directories.log_directory(request, 'prepare', create_if_not_exist=False)

        assert result == '/proc/dir/component/log'
        mock_component_dir.assert_called_once_with(request, 'prepare')

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    def test_log_directory_when_component_dir_is_none(self, mock_component_dir):
        """Test log_directory returns None when component_directory returns None."""
        mock_component_dir.return_value = None

        request = Mock()

        result = cdds_directories.log_directory(request, 'prepare', create_if_not_exist=False)

        assert result is None

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    def test_log_directory_when_component_dir_is_empty(self, mock_component_dir):
        """Test log_directory returns None when component_directory returns empty string."""
        mock_component_dir.return_value = ''

        request = Mock()

        result = cdds_directories.log_directory(request, 'prepare', create_if_not_exist=False)

        assert result is None

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    def test_log_directory_creates_directory_when_requested(self, mock_component_dir):
        """Test log_directory creates directory when create_if_not_exist is True."""
        with tempfile.TemporaryDirectory() as tmpdir:
            component_dir = os.path.join(tmpdir, 'component')
            os.makedirs(component_dir)
            mock_component_dir.return_value = component_dir

            request = Mock()

            result = cdds_directories.log_directory(request, 'prepare', create_if_not_exist=True)

            expected_log_dir = os.path.join(component_dir, 'log')
            assert result == expected_log_dir
            assert os.path.exists(expected_log_dir)

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    def test_log_directory_does_not_create_when_not_requested(self, mock_component_dir):
        """Test log_directory does not create directory when create_if_not_exist is False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            component_dir = os.path.join(tmpdir, 'component')
            os.makedirs(component_dir)
            mock_component_dir.return_value = component_dir

            request = Mock()

            result = cdds_directories.log_directory(request, 'prepare', create_if_not_exist=False)

            expected_log_dir = os.path.join(component_dir, 'log')
            assert result == expected_log_dir
            # Directory should not be created
            assert not os.path.exists(expected_log_dir)

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    def test_log_directory_already_exists(self, mock_component_dir):
        """Test log_directory when log directory already exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            component_dir = os.path.join(tmpdir, 'component')
            log_dir = os.path.join(component_dir, 'log')
            os.makedirs(log_dir)
            mock_component_dir.return_value = component_dir

            request = Mock()

            result = cdds_directories.log_directory(request, 'prepare', create_if_not_exist=True)

            assert result == log_dir
            assert os.path.exists(log_dir)

    @patch('cdds.common.cdds_files.cdds_directories.component_directory')
    def test_log_directory_default_create_parameter(self, mock_component_dir):
        """Test log_directory with default create_if_not_exist parameter."""
        mock_component_dir.return_value = '/proc/dir/component'

        request = Mock()

        # Call without create_if_not_exist parameter (should default to False)
        result = cdds_directories.log_directory(request, 'component')

        assert result == '/proc/dir/component/log'


class TestUpdateLogDir:
    """Tests for update_log_dir function."""

    @patch('cdds.common.cdds_files.cdds_directories.log_directory')
    def test_update_log_dir_with_valid_log_directory(self, mock_log_dir):
        """Test update_log_dir when log_directory returns a valid path."""
        mock_log_dir.return_value = '/proc/dir/component/log'

        request = Mock()

        result = cdds_directories.update_log_dir('mylog.txt', request, 'prepare')

        assert result == '/proc/dir/component/log/mylog.txt'
        mock_log_dir.assert_called_once_with(request, 'prepare', True)

    @patch('cdds.common.cdds_files.cdds_directories.log_directory')
    def test_update_log_dir_when_log_directory_returns_none(self, mock_log_dir):
        """Test update_log_dir when log_directory returns None."""
        mock_log_dir.return_value = None

        request = Mock()

        result = cdds_directories.update_log_dir('mylog.txt', request, 'prepare')

        # Should return original log_name unchanged
        assert result == 'mylog.txt'

    @patch('cdds.common.cdds_files.cdds_directories.log_directory')
    def test_update_log_dir_with_different_log_names(self, mock_log_dir):
        """Test update_log_dir with different log file names."""
        mock_log_dir.return_value = '/logs'

        request = Mock()

        result1 = cdds_directories.update_log_dir('log1.txt', request, 'prepare')
        result2 = cdds_directories.update_log_dir('log2.out', request, 'extract')
        result3 = cdds_directories.update_log_dir('error.log', request, 'convert')

        assert result1 == '/logs/log1.txt'
        assert result2 == '/logs/log2.out'
        assert result3 == '/logs/error.log'

    @patch('cdds.common.cdds_files.cdds_directories.log_directory')
    def test_update_log_dir_with_absolute_path_log_name(self, mock_log_dir):
        """Test update_log_dir when log_name is already an absolute path."""
        mock_log_dir.return_value = '/proc/dir/log'

        request = Mock()

        # Even if log_name is absolute, it gets joined with log_dir
        result = cdds_directories.update_log_dir('/tmp/mylog.txt', request, 'prepare')

        # os.path.join with absolute second path returns the second path
        assert result == '/tmp/mylog.txt'

    @patch('cdds.common.cdds_files.cdds_directories.log_directory')
    def test_update_log_dir_passes_create_true(self, mock_log_dir):
        """Test update_log_dir passes create_if_not_exist=True to log_directory."""
        mock_log_dir.return_value = '/proc/dir/log'

        request = Mock()

        cdds_directories.update_log_dir('test.log', request, 'component')

        # Verify that log_directory was called with create_if_not_exist=True
        mock_log_dir.assert_called_once_with(request, 'component', True)

    @patch('cdds.common.cdds_files.cdds_directories.log_directory')
    def test_update_log_dir_with_nested_log_name(self, mock_log_dir):
        """Test update_log_dir with nested path in log_name."""
        mock_log_dir.return_value = '/proc/dir/log'

        request = Mock()

        result = cdds_directories.update_log_dir('subdir/mylog.txt', request, 'prepare')

        assert result == '/proc/dir/log/subdir/mylog.txt'


class TestConstants:
    """Tests to verify module constants are as expected."""

    def test_input_data_directory_constant(self):
        """Test INPUT_DATA_DIRECTORY constant value."""
        assert cdds_directories.INPUT_DATA_DIRECTORY == 'input'

    def test_output_data_directory_constant(self):
        """Test OUTPUT_DATA_DIRECTORY constant value."""
        assert cdds_directories.OUTPUT_DATA_DIRECTORY == 'output'
