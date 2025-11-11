# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.arguments module.
"""
import os
import pytest
from unittest.mock import Mock, MagicMock, patch

from cdds.convert.arguments import (
    ConvertArguments,
    add_user_config_data_files,
    get_component_dir,
    get_ancil_files,
    get_replacement_coordinates_file,
    get_hybrid_heights_files,
)
from cdds.common.plugins.grid import GridType


class TestConvertArguments:
    """Tests for ConvertArguments dataclass."""

    def test_convert_arguments_default_values(self):
        """Test that ConvertArguments has correct default values."""
        args = ConvertArguments()
        assert args.request_path == ''
        assert args.streams == []
        assert args.no_submit is False
        assert args.ancil_files == ''
        assert args.replacement_coordinates_file == ''
        assert args.hybrid_heights_files == ''
        assert args.requested_variables_list_file == ''
        assert args.output_cfg_dir == ''
        assert args.user_config_template_name == 'mip_convert.cfg.{}'

    def test_convert_arguments_with_custom_values(self):
        """Test ConvertArguments with custom values."""
        args = ConvertArguments(
            request_path='/path/to/request',
            streams=['stream1', 'stream2'],
            no_submit=True,
            ancil_files='file1.nc file2.nc',
            replacement_coordinates_file='coord.nc',
            hybrid_heights_files='heights.nc',
            requested_variables_list_file='vars.txt',
            output_cfg_dir='/output/cfg',
            user_config_template_name='custom_template.{}'
        )
        assert args.request_path == '/path/to/request'
        assert args.streams == ['stream1', 'stream2']
        assert args.no_submit is True
        assert args.ancil_files == 'file1.nc file2.nc'
        assert args.replacement_coordinates_file == 'coord.nc'
        assert args.hybrid_heights_files == 'heights.nc'
        assert args.requested_variables_list_file == 'vars.txt'
        assert args.output_cfg_dir == '/output/cfg'
        assert args.user_config_template_name == 'custom_template.{}'


class TestAddUserConfigDataFiles:
    """Tests for add_user_config_data_files function."""

    @patch('cdds.convert.arguments.get_hybrid_heights_files')
    @patch('cdds.convert.arguments.get_replacement_coordinates_file')
    @patch('cdds.convert.arguments.get_ancil_files')
    @patch('cdds.convert.arguments.get_component_dir')
    @patch('cdds.convert.arguments.requested_variables_file')
    def test_add_user_config_data_files_all_files_present(
        self,
        mock_requested_variables_file,
        mock_get_component_dir,
        mock_get_ancil_files,
        mock_get_replacement_coordinates_file,
        mock_get_hybrid_heights_files
    ):
        """Test add_user_config_data_files updates all file paths."""
        # Setup mocks
        mock_get_ancil_files.return_value = 'ancil1.nc ancil2.nc'
        mock_get_replacement_coordinates_file.return_value = 'coord.nc'
        mock_get_hybrid_heights_files.return_value = 'hybrid1.nc hybrid2.nc'
        mock_get_component_dir.return_value = '/proc/configure'
        mock_requested_variables_file.return_value = '/proc/prepare/vars.txt'

        # Create test objects
        arguments = ConvertArguments()
        mock_request = Mock()

        # Execute
        result = add_user_config_data_files(arguments, mock_request)

        # Verify
        assert result.ancil_files == 'ancil1.nc ancil2.nc'
        assert result.replacement_coordinates_file == 'coord.nc'
        assert result.hybrid_heights_files == 'hybrid1.nc hybrid2.nc'
        assert result.requested_variables_list_file == '/proc/prepare/vars.txt'
        assert result.output_cfg_dir == '/proc/configure'

        # Verify function calls
        mock_get_ancil_files.assert_called_once_with(mock_request)
        mock_get_replacement_coordinates_file.assert_called_once_with(mock_request)
        mock_get_hybrid_heights_files.assert_called_once_with(mock_request)
        mock_get_component_dir.assert_called_once_with(mock_request, 'configure')
        mock_requested_variables_file.assert_called_once_with(mock_request)

    @patch('cdds.convert.arguments.get_hybrid_heights_files')
    @patch('cdds.convert.arguments.get_replacement_coordinates_file')
    @patch('cdds.convert.arguments.get_ancil_files')
    @patch('cdds.convert.arguments.get_component_dir')
    @patch('cdds.convert.arguments.requested_variables_file')
    def test_add_user_config_data_files_empty_files(
        self,
        mock_requested_variables_file,
        mock_get_component_dir,
        mock_get_ancil_files,
        mock_get_replacement_coordinates_file,
        mock_get_hybrid_heights_files
    ):
        """Test add_user_config_data_files when files are empty."""
        # Setup mocks to return empty strings
        mock_get_ancil_files.return_value = ''
        mock_get_replacement_coordinates_file.return_value = ''
        mock_get_hybrid_heights_files.return_value = ''
        mock_get_component_dir.return_value = '/proc/configure'
        mock_requested_variables_file.return_value = '/proc/prepare/vars.txt'

        # Create test objects
        arguments = ConvertArguments()
        mock_request = Mock()

        # Execute
        result = add_user_config_data_files(arguments, mock_request)

        # Verify empty strings are set correctly
        assert result.ancil_files == ''
        assert result.replacement_coordinates_file == ''
        assert result.hybrid_heights_files == ''
        assert result.requested_variables_list_file == '/proc/prepare/vars.txt'
        assert result.output_cfg_dir == '/proc/configure'

    @patch('cdds.convert.arguments.get_hybrid_heights_files')
    @patch('cdds.convert.arguments.get_replacement_coordinates_file')
    @patch('cdds.convert.arguments.get_ancil_files')
    @patch('cdds.convert.arguments.get_component_dir')
    @patch('cdds.convert.arguments.requested_variables_file')
    def test_add_user_config_data_files_preserves_other_fields(
        self,
        mock_requested_variables_file,
        mock_get_component_dir,
        mock_get_ancil_files,
        mock_get_replacement_coordinates_file,
        mock_get_hybrid_heights_files
    ):
        """Test add_user_config_data_files preserves other ConvertArguments fields."""
        # Setup mocks
        mock_get_ancil_files.return_value = 'ancil.nc'
        mock_get_replacement_coordinates_file.return_value = 'coord.nc'
        mock_get_hybrid_heights_files.return_value = 'hybrid.nc'
        mock_get_component_dir.return_value = '/proc/configure'
        mock_requested_variables_file.return_value = '/proc/prepare/vars.txt'

        # Create test objects with existing values
        arguments = ConvertArguments(
            request_path='/custom/path',
            streams=['stream1', 'stream2'],
            no_submit=True,
            user_config_template_name='custom.{}'
        )
        mock_request = Mock()

        # Execute
        result = add_user_config_data_files(arguments, mock_request)

        # Verify original fields are preserved
        assert result.request_path == '/custom/path'
        assert result.streams == ['stream1', 'stream2']
        assert result.no_submit is True
        assert result.user_config_template_name == 'custom.{}'

        # Verify new fields are set
        assert result.ancil_files == 'ancil.nc'
        assert result.replacement_coordinates_file == 'coord.nc'
        assert result.hybrid_heights_files == 'hybrid.nc'


class TestGetComponentDir:
    """Tests for get_component_dir function."""

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_component_dir_configure(self, mock_plugin_store):
        """Test get_component_dir returns correct path for configure component."""
        # Setup mocks
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/base/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()

        # Execute
        result = get_component_dir(mock_request, 'configure')

        # Verify
        assert result == '/base/proc/configure'
        mock_plugin.proc_directory.assert_called_once_with(mock_request)

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_component_dir_prepare(self, mock_plugin_store):
        """Test get_component_dir returns correct path for prepare component."""
        # Setup mocks
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/data/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()

        # Execute
        result = get_component_dir(mock_request, 'prepare')

        # Verify
        assert result == '/data/proc/prepare'

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_component_dir_custom_component(self, mock_plugin_store):
        """Test get_component_dir works with custom component names."""
        # Setup mocks
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/custom/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()

        # Execute
        result = get_component_dir(mock_request, 'my_component')

        # Verify
        assert result == '/custom/proc/my_component'


class TestGetAncilFiles:
    """Tests for get_ancil_files function."""

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_ancil_files_multiple_files(self, mock_plugin_store):
        """Test get_ancil_files returns space-separated list of files."""
        # Setup mocks
        mock_plugin = Mock()
        mock_models_parameters = Mock()
        mock_models_parameters.all_ancil_files.return_value = [
            '/ancil/file1.nc',
            '/ancil/file2.nc',
            '/ancil/file3.nc'
        ]
        mock_plugin.models_parameters.return_value = mock_models_parameters
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model123'
        mock_request.common.root_ancil_dir = '/ancil'

        # Execute
        result = get_ancil_files(mock_request)

        # Verify
        assert result == '/ancil/file1.nc /ancil/file2.nc /ancil/file3.nc'
        mock_plugin.models_parameters.assert_called_once_with('model123')
        mock_models_parameters.all_ancil_files.assert_called_once_with('/ancil')

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_ancil_files_single_file(self, mock_plugin_store):
        """Test get_ancil_files with a single file."""
        # Setup mocks
        mock_plugin = Mock()
        mock_models_parameters = Mock()
        mock_models_parameters.all_ancil_files.return_value = ['/ancil/single.nc']
        mock_plugin.models_parameters.return_value = mock_models_parameters
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model456'
        mock_request.common.root_ancil_dir = '/root/ancil'

        # Execute
        result = get_ancil_files(mock_request)

        # Verify
        assert result == '/ancil/single.nc'

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_ancil_files_no_files(self, mock_plugin_store):
        """Test get_ancil_files when no ancillary files are available."""
        # Setup mocks
        mock_plugin = Mock()
        mock_models_parameters = Mock()
        mock_models_parameters.all_ancil_files.return_value = []
        mock_plugin.models_parameters.return_value = mock_models_parameters
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model789'
        mock_request.common.root_ancil_dir = '/empty'

        # Execute
        result = get_ancil_files(mock_request)

        # Verify
        assert result == ''


class TestGetReplacementCoordinatesFile:
    """Tests for get_replacement_coordinates_file function."""

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_replacement_coordinates_file_with_filename(self, mock_plugin_store):
        """Test get_replacement_coordinates_file returns full path when filename exists."""
        # Setup mocks
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = 'ocean_coords.nc'
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model123'
        mock_request.common.root_replacement_coordinates_dir = '/coords'

        # Execute
        result = get_replacement_coordinates_file(mock_request)

        # Verify
        assert result == '/coords/ocean_coords.nc'
        mock_plugin.grid_info.assert_called_once_with('model123', GridType.OCEAN)

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_replacement_coordinates_file_no_filename(self, mock_plugin_store):
        """Test get_replacement_coordinates_file returns empty string when no filename."""
        # Setup mocks
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = None
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model456'
        mock_request.common.root_replacement_coordinates_dir = '/coords'

        # Execute
        result = get_replacement_coordinates_file(mock_request)

        # Verify
        assert result == ''

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_replacement_coordinates_file_empty_string_filename(self, mock_plugin_store):
        """Test get_replacement_coordinates_file returns empty string for empty filename."""
        # Setup mocks
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = ''
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model789'
        mock_request.common.root_replacement_coordinates_dir = '/coords'

        # Execute
        result = get_replacement_coordinates_file(mock_request)

        # Verify
        assert result == ''

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_replacement_coordinates_file_different_paths(self, mock_plugin_store):
        """Test get_replacement_coordinates_file with different directory paths."""
        # Setup mocks
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = 'coord_file.nc'
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'modelABC'
        mock_request.common.root_replacement_coordinates_dir = '/custom/path/to/coords'

        # Execute
        result = get_replacement_coordinates_file(mock_request)

        # Verify
        assert result == '/custom/path/to/coords/coord_file.nc'


class TestGetHybridHeightsFiles:
    """Tests for get_hybrid_heights_files function."""

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_hybrid_heights_files_multiple_files(self, mock_plugin_store):
        """Test get_hybrid_heights_files returns space-separated list of files."""
        # Setup mocks
        mock_plugin = Mock()
        mock_models_parameters = Mock()
        mock_models_parameters.all_hybrid_heights_files.return_value = [
            '/hybrid/height1.nc',
            '/hybrid/height2.nc'
        ]
        mock_plugin.models_parameters.return_value = mock_models_parameters
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model123'
        mock_request.common.root_hybrid_heights_dir = '/hybrid'

        # Execute
        result = get_hybrid_heights_files(mock_request)

        # Verify
        assert result == '/hybrid/height1.nc /hybrid/height2.nc'
        mock_plugin.models_parameters.assert_called_once_with('model123')
        mock_models_parameters.all_hybrid_heights_files.assert_called_once_with('/hybrid')

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_hybrid_heights_files_single_file(self, mock_plugin_store):
        """Test get_hybrid_heights_files with a single file."""
        # Setup mocks
        mock_plugin = Mock()
        mock_models_parameters = Mock()
        mock_models_parameters.all_hybrid_heights_files.return_value = ['/hybrid/single.nc']
        mock_plugin.models_parameters.return_value = mock_models_parameters
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model456'
        mock_request.common.root_hybrid_heights_dir = '/root/hybrid'

        # Execute
        result = get_hybrid_heights_files(mock_request)

        # Verify
        assert result == '/hybrid/single.nc'

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_hybrid_heights_files_no_files(self, mock_plugin_store):
        """Test get_hybrid_heights_files when no files are available."""
        # Setup mocks
        mock_plugin = Mock()
        mock_models_parameters = Mock()
        mock_models_parameters.all_hybrid_heights_files.return_value = []
        mock_plugin.models_parameters.return_value = mock_models_parameters
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'model789'
        mock_request.common.root_hybrid_heights_dir = '/empty'

        # Execute
        result = get_hybrid_heights_files(mock_request)

        # Verify
        assert result == ''

    @patch('cdds.convert.arguments.PluginStore')
    def test_get_hybrid_heights_files_different_model_ids(self, mock_plugin_store):
        """Test get_hybrid_heights_files uses correct model_id."""
        # Setup mocks
        mock_plugin = Mock()
        mock_models_parameters = Mock()
        mock_models_parameters.all_hybrid_heights_files.return_value = ['/hybrid/file.nc']
        mock_plugin.models_parameters.return_value = mock_models_parameters
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_request = Mock()
        mock_request.metadata.model_id = 'specific_model_xyz'
        mock_request.common.root_hybrid_heights_dir = '/data/hybrid'

        # Execute
        result = get_hybrid_heights_files(mock_request)

        # Verify
        assert result == '/hybrid/file.nc'
        mock_plugin.models_parameters.assert_called_once_with('specific_model_xyz')
