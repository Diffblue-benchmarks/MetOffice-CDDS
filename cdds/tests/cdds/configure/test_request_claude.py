# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.configure.request module.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from collections import OrderedDict
from metomi.isodatetime.data import TimePoint

from cdds.configure.request import (
    retrieve_request_metadata,
    _get_value,
    _add_items,
    get_ancil_files,
    get_ancil_variables,
    get_replacement_coordinates_file,
    get_hybrid_heights_files,
)
from cdds.configure.constants import (
    TEMPLATE_OPTIONS,
    NETCDF_FILE_ACTION,
    CREATE_SUBDIRECTORIES,
    DEFLATE_LEVEL,
    SHUFFLE,
)
from cdds.common.plugins.grid import GridType


class TestRetrieveRequestMetadata:
    """Tests for retrieve_request_metadata function."""

    def test_retrieve_request_metadata_basic_structure(self):
        """Test that retrieve_request_metadata returns OrderedDict with correct sections."""
        mock_request = Mock()
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.common.sites_file = '/path/to/sites.txt'
        mock_request.metadata.branch_method = 'no parent'
        mock_request.metadata.license = 'CC BY 4.0'
        mock_request.metadata.experiment_id = 'experiment1'
        mock_request.metadata.sub_experiment_id = 'sub1'
        mock_request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.data.model_workflow_id = 'u-ab123'

        # Mock the functions that are called within retrieve_request_metadata
        with patch('cdds.configure.request.get_ancil_files', return_value='ancil1.nc ancil2.nc'):
            with patch('cdds.configure.request.get_ancil_variables', return_value='var1 var2'):
                with patch('cdds.configure.request.get_hybrid_heights_files', return_value='hybrid1.nc'):
                    with patch('cdds.configure.request.get_replacement_coordinates_file', return_value='coord.nc'):
                        # Mock USER_CONFIG_OPTIONS required items
                        with patch('cdds.configure.request.USER_CONFIG_OPTIONS', {
                            'cmor_dataset': {
                                'required': ['branch_method', 'calendar'],
                                'branch': []
                            }
                        }):
                            mock_request.metadata.branch_method = 'no parent'
                            mock_request.metadata.calendar = '360_day'

                            result = retrieve_request_metadata(mock_request)

        assert isinstance(result, OrderedDict)
        assert 'cmor_setup' in result
        assert 'cmor_dataset' in result
        assert 'request' in result
        assert result['cmor_setup']['mip_table_dir'] == '/path/to/mip/tables'

    def test_retrieve_request_metadata_with_branch_method(self):
        """Test retrieve_request_metadata includes branch info when branch_method is set."""
        mock_request = Mock()
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.common.sites_file = '/path/to/sites.txt'
        mock_request.metadata.license = 'CC BY 4.0'
        mock_request.metadata.experiment_id = 'experiment1'
        mock_request.metadata.sub_experiment_id = 'sub1'
        mock_request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.metadata.branch_method = 'standard'
        mock_request.metadata.branch_date_in_child = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.data.model_workflow_id = 'u-ab123'

        with patch('cdds.configure.request.get_ancil_files', return_value=''):
            with patch('cdds.configure.request.get_ancil_variables', return_value=''):
                with patch('cdds.configure.request.get_hybrid_heights_files', return_value=''):
                    with patch('cdds.configure.request.get_replacement_coordinates_file', return_value=''):
                        with patch('cdds.configure.request.USER_CONFIG_OPTIONS', {
                            'cmor_dataset': {
                                'required': ['calendar'],
                                'branch': ['branch_date_in_child']
                            }
                        }):
                            mock_request.metadata.calendar = '360_day'
                            result = retrieve_request_metadata(mock_request)

        # Verify branch_date_in_child was processed
        assert 'branch_date_in_child' in result['cmor_dataset']

    def test_retrieve_request_metadata_timepoint_conversion(self):
        """Test that TimePoint values are converted to strings."""
        mock_request = Mock()
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.common.sites_file = '/path/to/sites.txt'
        mock_request.metadata.license = 'CC BY 4.0'
        mock_request.metadata.experiment_id = None
        mock_request.metadata.sub_experiment_id = None
        mock_request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.metadata.branch_method = ''
        mock_request.data.model_workflow_id = 'u-ab123'

        with patch('cdds.configure.request.get_ancil_files', return_value=''):
            with patch('cdds.configure.request.get_ancil_variables', return_value=''):
                with patch('cdds.configure.request.get_hybrid_heights_files', return_value=''):
                    with patch('cdds.configure.request.get_replacement_coordinates_file', return_value=''):
                        with patch('cdds.configure.request.USER_CONFIG_OPTIONS', {
                            'cmor_dataset': {
                                'required': ['calendar'],
                                'branch': []
                            }
                        }):
                            mock_request.metadata.calendar = '360_day'
                            result = retrieve_request_metadata(mock_request)

        # Verify base_date is a string
        assert isinstance(result['request']['base_date'], str)
        assert '1850-01-01' in result['request']['base_date']

    def test_retrieve_request_metadata_template_values(self):
        """Test that certain values use template placeholders."""
        mock_request = Mock()
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.common.sites_file = '/path/to/sites.txt'
        mock_request.metadata.license = 'CC BY 4.0'
        mock_request.metadata.experiment_id = None
        mock_request.metadata.branch_method = ''
        mock_request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.data.model_workflow_id = 'u-ab123'

        with patch('cdds.configure.request.get_ancil_files', return_value=''):
            with patch('cdds.configure.request.get_ancil_variables', return_value=''):
                with patch('cdds.configure.request.get_hybrid_heights_files', return_value=''):
                    with patch('cdds.configure.request.get_replacement_coordinates_file', return_value=''):
                        with patch('cdds.configure.request.USER_CONFIG_OPTIONS', {
                            'cmor_dataset': {
                                'required': ['calendar'],
                                'branch': []
                            }
                        }):
                            mock_request.metadata.calendar = '360_day'
                            result = retrieve_request_metadata(mock_request)

        assert result['cmor_setup']['cmor_log_file'] == '{{ cmor_log }}'
        assert result['cmor_dataset']['output_dir'] == '{{ output_dir }}'
        assert result['request']['model_output_dir'] == '{{ input_dir }}'
        assert result['request']['run_bounds'] == '{{ start_date }} {{ end_date }}'

    def test_retrieve_request_metadata_constants(self):
        """Test that constants are properly set in the metadata."""
        mock_request = Mock()
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.common.sites_file = '/path/to/sites.txt'
        mock_request.metadata.license = 'CC BY 4.0'
        mock_request.metadata.experiment_id = None
        mock_request.metadata.branch_method = ''
        mock_request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.data.model_workflow_id = 'u-ab123'

        with patch('cdds.configure.request.get_ancil_files', return_value=''):
            with patch('cdds.configure.request.get_ancil_variables', return_value=''):
                with patch('cdds.configure.request.get_hybrid_heights_files', return_value=''):
                    with patch('cdds.configure.request.get_replacement_coordinates_file', return_value=''):
                        with patch('cdds.configure.request.USER_CONFIG_OPTIONS', {
                            'cmor_dataset': {
                                'required': ['calendar'],
                                'branch': []
                            }
                        }):
                            mock_request.metadata.calendar = '360_day'
                            result = retrieve_request_metadata(mock_request)

        assert result['cmor_setup']['netcdf_file_action'] == NETCDF_FILE_ACTION
        assert result['cmor_setup']['create_subdirectories'] == CREATE_SUBDIRECTORIES
        assert result['request']['deflate_level'] == DEFLATE_LEVEL
        assert result['request']['shuffle'] == SHUFFLE

    def test_retrieve_request_metadata_experiment_id_handling(self):
        """Test that experiment_id and sub_experiment_id are added when experiment_id is set."""
        mock_request = Mock()
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.common.sites_file = '/path/to/sites.txt'
        mock_request.metadata.license = 'CC BY 4.0'
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.sub_experiment_id = 'none'
        mock_request.metadata.branch_method = ''
        mock_request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.data.model_workflow_id = 'u-ab123'

        with patch('cdds.configure.request.get_ancil_files', return_value=''):
            with patch('cdds.configure.request.get_ancil_variables', return_value=''):
                with patch('cdds.configure.request.get_hybrid_heights_files', return_value=''):
                    with patch('cdds.configure.request.get_replacement_coordinates_file', return_value=''):
                        with patch('cdds.configure.request.USER_CONFIG_OPTIONS', {
                            'cmor_dataset': {
                                'required': ['calendar'],
                                'branch': []
                            }
                        }):
                            mock_request.metadata.calendar = '360_day'
                            result = retrieve_request_metadata(mock_request)

        assert result['cmor_dataset']['experiment_id'] == 'piControl'
        assert result['cmor_dataset']['sub_experiment_id'] == 'none'

    def test_retrieve_request_metadata_skips_output_dir_in_required(self):
        """Test that output_dir in required list is skipped (line 27 coverage)."""
        mock_request = Mock()
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.common.sites_file = '/path/to/sites.txt'
        mock_request.metadata.license = 'CC BY 4.0'
        mock_request.metadata.experiment_id = None
        mock_request.metadata.branch_method = ''
        mock_request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.metadata.calendar = '360_day'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.data.model_workflow_id = 'u-ab123'

        with patch('cdds.configure.request.get_ancil_files', return_value=''):
            with patch('cdds.configure.request.get_ancil_variables', return_value=''):
                with patch('cdds.configure.request.get_hybrid_heights_files', return_value=''):
                    with patch('cdds.configure.request.get_replacement_coordinates_file', return_value=''):
                        # Include 'output_dir' in required list to trigger the continue
                        with patch('cdds.configure.request.USER_CONFIG_OPTIONS', {
                            'cmor_dataset': {
                                'required': ['calendar', 'output_dir', 'model_id'],
                                'branch': []
                            }
                        }):
                            result = retrieve_request_metadata(mock_request)

        # Verify that output_dir is set to template value (not from required loop)
        assert result['cmor_dataset']['output_dir'] == '{{ output_dir }}'
        # Verify other required items were processed
        assert result['cmor_dataset']['calendar'] == '360_day'
        assert result['cmor_dataset']['model_id'] == 'HadGEM3-GC31-LL'

    def test_retrieve_request_metadata_timepoint_in_required_items(self):
        """Test TimePoint conversion for items in required list (line 30 coverage)."""
        mock_request = Mock()
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.common.sites_file = '/path/to/sites.txt'
        mock_request.metadata.license = 'CC BY 4.0'
        mock_request.metadata.experiment_id = None
        mock_request.metadata.branch_method = ''
        mock_request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        mock_request.metadata.calendar = '360_day'
        # Create a TimePoint for a required field to test line 30
        mock_request.metadata.some_date_field = TimePoint(year=2000, month_of_year=6, day_of_month=15, hour_of_day=12, minute_of_hour=30, second_of_minute=45)
        mock_request.data.model_workflow_id = 'u-ab123'

        with patch('cdds.configure.request.get_ancil_files', return_value=''):
            with patch('cdds.configure.request.get_ancil_variables', return_value=''):
                with patch('cdds.configure.request.get_hybrid_heights_files', return_value=''):
                    with patch('cdds.configure.request.get_replacement_coordinates_file', return_value=''):
                        # Include a TimePoint field in required list
                        with patch('cdds.configure.request.USER_CONFIG_OPTIONS', {
                            'cmor_dataset': {
                                'required': ['calendar', 'some_date_field'],
                                'branch': []
                            }
                        }):
                            result = retrieve_request_metadata(mock_request)

        # Verify the TimePoint was converted to string
        assert isinstance(result['cmor_dataset']['some_date_field'], str)
        assert result['cmor_dataset']['some_date_field'] == '2000-06-15T12:30:45'


class TestGetValue:
    """Tests for _get_value function."""

    def test_get_value_with_template_and_option_in_template_options(self):
        """Test _get_value returns template when template=True and option in TEMPLATE_OPTIONS."""
        mock_request = Mock()
        mock_request.items = {'cmor_log_file': '/path/to/log.txt'}

        # cmor_log_file is in TEMPLATE_OPTIONS
        result = _get_value(mock_request, 'cmor_log_file', template=True)

        # Should return template format
        assert '{{' in result
        assert '}}' in result
        assert 'cmor_log' in result

    def test_get_value_with_template_and_option_not_in_template_options(self):
        """Test _get_value gets value from request when option not in TEMPLATE_OPTIONS."""
        mock_request = Mock()
        mock_request.items = Mock()
        mock_request.items.get = Mock(return_value='some_value')

        result = _get_value(mock_request, 'unknown_option', template=True)

        assert result == 'some_value'
        mock_request.items.get.assert_called_once_with('unknown_option')

    def test_get_value_without_template(self):
        """Test _get_value gets value from request when template=False."""
        mock_request = Mock()
        mock_request.items = Mock()
        mock_request.items.get = Mock(return_value='actual_value')

        result = _get_value(mock_request, 'some_option', template=False)

        assert result == 'actual_value'
        mock_request.items.get.assert_called_once_with('some_option')

    def test_get_value_template_format_for_run_bounds(self):
        """Test _get_value formats run_bounds template correctly."""
        mock_request = Mock()
        mock_request.items = {'run_bounds': '2020-01-01 2020-12-31'}

        result = _get_value(mock_request, 'run_bounds', template=True)

        # run_bounds is in TEMPLATE_OPTIONS with ['start_date', 'end_date']
        assert '{{' in result
        assert '}}' in result
        assert 'start_date' in result
        assert 'end_date' in result

    def test_get_value_returns_none_when_not_in_request(self):
        """Test _get_value returns None when option not in request."""
        mock_request = Mock()
        mock_request.items = Mock()
        mock_request.items.get = Mock(return_value=None)

        result = _get_value(mock_request, 'nonexistent_option', template=False)

        assert result is None


class TestAddItems:
    """Tests for _add_items function."""

    def test_add_items_adds_value_to_config(self):
        """Test that _add_items adds option to config section."""
        config = {'section1': {}}

        _add_items(config, 'section1', 'option1', 'value1')

        assert config['section1']['option1'] == 'value1'

    def test_add_items_with_different_types(self):
        """Test _add_items with different value types."""
        config = {'section1': {}}

        _add_items(config, 'section1', 'string_option', 'string_value')
        _add_items(config, 'section1', 'int_option', 42)
        _add_items(config, 'section1', 'bool_option', True)
        _add_items(config, 'section1', 'list_option', [1, 2, 3])

        assert config['section1']['string_option'] == 'string_value'
        assert config['section1']['int_option'] == 42
        assert config['section1']['bool_option'] is True
        assert config['section1']['list_option'] == [1, 2, 3]

    def test_add_items_overwrites_existing_value(self):
        """Test that _add_items overwrites existing option value."""
        config = {'section1': {'option1': 'old_value'}}

        _add_items(config, 'section1', 'option1', 'new_value')

        assert config['section1']['option1'] == 'new_value'

    def test_add_items_with_empty_string(self):
        """Test _add_items handles empty string value."""
        config = {'section1': {}}

        _add_items(config, 'section1', 'empty_option', '')

        assert config['section1']['empty_option'] == ''

    def test_add_items_logging(self):
        """Test that _add_items logs the operation."""
        config = {'section1': {}}

        with patch('cdds.configure.request.logging.getLogger') as mock_get_logger:
            mock_logger = Mock()
            mock_get_logger.return_value = mock_logger

            _add_items(config, 'section1', 'option1', 'value1')

            mock_logger.debug.assert_called_once()
            call_args = mock_logger.debug.call_args[0][0]
            assert 'option1' in call_args
            assert 'section1' in call_args
            assert 'value1' in call_args


class TestGetAncilFiles:
    """Tests for get_ancil_files function."""

    def test_get_ancil_files_returns_space_separated_files(self):
        """Test get_ancil_files returns space-separated file paths."""
        mock_request = Mock()
        mock_request.common.root_ancil_dir = '/path/to/ancil'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files = Mock(return_value=['file1.nc', 'file2.nc', 'file3.nc'])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_ancil_files(mock_request)

        assert result == 'file1.nc file2.nc file3.nc'
        mock_models_params.all_ancil_files.assert_called_once_with('/path/to/ancil')

    def test_get_ancil_files_with_empty_list(self):
        """Test get_ancil_files returns empty string when no files."""
        mock_request = Mock()
        mock_request.common.root_ancil_dir = '/path/to/ancil'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files = Mock(return_value=[])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_ancil_files(mock_request)

        assert result == ''

    def test_get_ancil_files_uses_correct_root_dir(self):
        """Test get_ancil_files passes correct root directory to plugin."""
        mock_request = Mock()
        mock_request.common.root_ancil_dir = '/custom/ancil/path'
        mock_request.metadata.model_id = 'model123'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files = Mock(return_value=['file.nc'])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_ancil_files(mock_request)

        mock_models_params.all_ancil_files.assert_called_once_with('/custom/ancil/path')


class TestGetAncilVariables:
    """Tests for get_ancil_variables function."""

    def test_get_ancil_variables_returns_space_separated_variables(self):
        """Test get_ancil_variables returns space-separated variable names."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_variables = Mock(return_value=['var1', 'var2', 'var3'])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_ancil_variables(mock_request)

        assert result == 'var1 var2 var3'
        mock_models_params.all_ancil_variables.assert_called_once()

    def test_get_ancil_variables_with_empty_list(self):
        """Test get_ancil_variables returns empty string when no variables."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_variables = Mock(return_value=[])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_ancil_variables(mock_request)

        assert result == ''

    def test_get_ancil_variables_uses_correct_model_id(self):
        """Test get_ancil_variables uses correct model_id from request."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'specific_model_id'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_variables = Mock(return_value=['var1'])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_ancil_variables(mock_request)

        mock_plugin.models_parameters.assert_called_once_with('specific_model_id')


class TestGetReplacementCoordinatesFile:
    """Tests for get_replacement_coordinates_file function."""

    def test_get_replacement_coordinates_file_with_filename(self):
        """Test get_replacement_coordinates_file returns full path when filename exists."""
        mock_request = Mock()
        mock_request.common.root_replacement_coordinates_dir = '/path/to/coords'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = 'coordinates.nc'
        mock_plugin.grid_info = Mock(return_value=mock_grid_info)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_replacement_coordinates_file(mock_request)

        assert result == '/path/to/coords/coordinates.nc'
        mock_plugin.grid_info.assert_called_once_with('HadGEM3-GC31-LL', GridType.OCEAN)

    def test_get_replacement_coordinates_file_with_no_filename(self):
        """Test get_replacement_coordinates_file returns empty string when no filename."""
        mock_request = Mock()
        mock_request.common.root_replacement_coordinates_dir = '/path/to/coords'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = None
        mock_plugin.grid_info = Mock(return_value=mock_grid_info)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_replacement_coordinates_file(mock_request)

        assert result == ''

    def test_get_replacement_coordinates_file_with_empty_string_filename(self):
        """Test get_replacement_coordinates_file returns empty string when filename is empty."""
        mock_request = Mock()
        mock_request.common.root_replacement_coordinates_dir = '/path/to/coords'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = ''
        mock_plugin.grid_info = Mock(return_value=mock_grid_info)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_replacement_coordinates_file(mock_request)

        assert result == ''

    def test_get_replacement_coordinates_file_uses_ocean_grid_type(self):
        """Test get_replacement_coordinates_file uses OCEAN grid type."""
        mock_request = Mock()
        mock_request.common.root_replacement_coordinates_dir = '/path/to/coords'
        mock_request.metadata.model_id = 'model123'

        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = 'ocean_coords.nc'
        mock_plugin.grid_info = Mock(return_value=mock_grid_info)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_replacement_coordinates_file(mock_request)

        # Verify GridType.OCEAN was passed
        mock_plugin.grid_info.assert_called_once_with('model123', GridType.OCEAN)


class TestGetHybridHeightsFiles:
    """Tests for get_hybrid_heights_files function."""

    def test_get_hybrid_heights_files_returns_space_separated_files(self):
        """Test get_hybrid_heights_files returns space-separated file paths."""
        mock_request = Mock()
        mock_request.common.root_hybrid_heights_dir = '/path/to/hybrid'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files = Mock(return_value=['height1.nc', 'height2.nc'])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_hybrid_heights_files(mock_request)

        assert result == 'height1.nc height2.nc'
        mock_models_params.all_hybrid_heights_files.assert_called_once_with('/path/to/hybrid')

    def test_get_hybrid_heights_files_with_empty_list(self):
        """Test get_hybrid_heights_files returns empty string when no files."""
        mock_request = Mock()
        mock_request.common.root_hybrid_heights_dir = '/path/to/hybrid'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files = Mock(return_value=[])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_hybrid_heights_files(mock_request)

        assert result == ''

    def test_get_hybrid_heights_files_uses_correct_root_dir(self):
        """Test get_hybrid_heights_files passes correct root directory to plugin."""
        mock_request = Mock()
        mock_request.common.root_hybrid_heights_dir = '/custom/hybrid/path'
        mock_request.metadata.model_id = 'model123'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files = Mock(return_value=['file.nc'])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_hybrid_heights_files(mock_request)

        mock_models_params.all_hybrid_heights_files.assert_called_once_with('/custom/hybrid/path')

    def test_get_hybrid_heights_files_with_single_file(self):
        """Test get_hybrid_heights_files with single file."""
        mock_request = Mock()
        mock_request.common.root_hybrid_heights_dir = '/path/to/hybrid'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files = Mock(return_value=['single_height.nc'])
        mock_plugin.models_parameters = Mock(return_value=mock_models_params)

        with patch('cdds.configure.request.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_hybrid_heights_files(mock_request)

        assert result == 'single_height.nc'
