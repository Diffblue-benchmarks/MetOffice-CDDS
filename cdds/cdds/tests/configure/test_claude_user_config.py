# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.configure.user_config module.
Tests configuration file generation, attribute extraction, and helper functions.
"""
import pytest
import tempfile
import os
from collections import OrderedDict
from unittest.mock import Mock, patch, MagicMock, call
from argparse import Namespace

from cdds.configure.user_config import (
    produce_user_config_files,
    create_user_config_files,
    produce_user_configs,
    get_halo_removal_attributes,
    get_masking_attributes,
    get_slicing_periods,
    get_global_attributes,
    get_further_info_url
)
from cdds.common.request.request import Request
from cdds.common.variables import RequestedVariablesList


class TestProduceUserConfigFiles:
    """Tests for produce_user_config_files function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.common.mip_table_dir = '/tmp/mip_tables'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.misc.atmos_timestep = 1200
        request.data.model_workflow_id = 'u-test123'
        request.conversion.mip_convert_plugin = 'test_plugin'
        request.conversion.mip_convert_external_plugin = ''
        request.conversion.mip_convert_external_plugin_location = ''
        request.misc.force_coordinate_rotation = False
        request.data.streams = ['ap1', 'ap2']
        request.conversion.slicing = []
        request.items_global_attributes = {}
        return request

    @pytest.fixture
    def mock_arguments(self):
        """Create mock command-line arguments."""
        args = Namespace()
        args.requested_variables_list_file = '/tmp/variables.json'
        args.output_dir = '/tmp/output'
        return args

    @patch('cdds.configure.user_config.create_user_config_files')
    def test_produce_user_config_files_calls_create(self, mock_create, mock_request, mock_arguments):
        """Test that produce_user_config_files delegates to create_user_config_files."""
        produce_user_config_files(mock_request, mock_arguments)

        mock_create.assert_called_once_with(
            mock_request,
            mock_arguments.requested_variables_list_file,
            mock_arguments.output_dir
        )


class TestCreateUserConfigFiles:
    """Tests for create_user_config_files function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.common.mip_table_dir = '/tmp/mip_tables'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.misc.atmos_timestep = 1200
        request.data.model_workflow_id = 'u-test123'
        request.conversion.mip_convert_plugin = 'test_plugin'
        request.conversion.mip_convert_external_plugin = ''
        request.conversion.mip_convert_external_plugin_location = ''
        request.misc.force_coordinate_rotation = False
        request.data.streams = ['ap1']
        request.conversion.slicing = []
        request.items_global_attributes = {}
        return request

    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary output directory."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        # Cleanup
        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

    @patch('cdds.configure.user_config.RequestedVariablesList')
    @patch('cdds.configure.user_config.produce_user_configs')
    @patch('cdds.configure.user_config.PythonConfig')
    def test_create_user_config_files_basic(self, mock_python_config, mock_produce,
                                           mock_vars_list, mock_request, temp_output_dir):
        """Test basic user config file creation."""
        # Setup mocks
        mock_vars_instance = Mock()
        mock_vars_list.return_value = mock_vars_instance

        mock_produce.return_value = {
            'mip_convert.cfg.atmos-native': {'section1': {'key1': 'value1'}}
        }

        mock_config_instance = Mock()
        mock_python_config.return_value = mock_config_instance

        # Call function
        create_user_config_files(mock_request, '/tmp/variables.json', temp_output_dir)

        # Assertions
        mock_vars_list.assert_called_once_with('/tmp/variables.json')
        mock_produce.assert_called_once()
        mock_config_instance.write.assert_called_once()

    @patch('cdds.configure.user_config.RequestedVariablesList')
    @patch('cdds.configure.user_config.produce_user_configs')
    @patch('cdds.configure.user_config.PythonConfig')
    def test_create_user_config_files_without_output_dir(self, mock_python_config, mock_produce,
                                                         mock_vars_list, mock_request):
        """Test config file creation without specifying output directory."""
        mock_vars_instance = Mock()
        mock_vars_list.return_value = mock_vars_instance

        mock_produce.return_value = {
            'mip_convert.cfg.atmos-native': {'section1': {'key1': 'value1'}}
        }

        mock_config_instance = Mock()
        mock_python_config.return_value = mock_config_instance

        create_user_config_files(mock_request, '/tmp/variables.json')

        # Should still work without output_dir
        mock_config_instance.write.assert_called_once()
        # The filename should not have a directory prefix
        call_args = mock_config_instance.write.call_args
        assert 'mip_convert.cfg.atmos-native' in call_args[0][0]


class TestProduceUserConfigs:
    """Tests for produce_user_configs function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.common.mip_table_dir = '/tmp/mip_tables'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.misc.atmos_timestep = 1200
        request.data.model_workflow_id = 'u-test123'
        request.conversion.mip_convert_plugin = 'test_plugin'
        request.conversion.mip_convert_external_plugin = ''
        request.conversion.mip_convert_external_plugin_location = ''
        request.misc.force_coordinate_rotation = False
        request.data.streams = ['ap1']
        request.conversion.slicing = []
        request.items_global_attributes = {}
        return request

    @pytest.fixture
    def mock_requested_variables(self):
        """Create a mock RequestedVariablesList."""
        mock_vars = Mock(spec=RequestedVariablesList)
        mock_vars.model_id = 'HadGEM3-GC31-LL'
        return mock_vars

    @patch('cdds.configure.user_config.retrieve_request_metadata')
    @patch('cdds.configure.user_config.retrieve_variables_by_grid')
    @patch('cdds.configure.user_config.retrieve_streams_by_grid')
    @patch('cdds.configure.user_config.PluginStore')
    @patch('cdds.configure.user_config.get_masking_attributes')
    @patch('cdds.configure.user_config.get_halo_removal_attributes')
    @patch('cdds.configure.user_config.get_slicing_periods')
    @patch('cdds.configure.user_config.get_global_attributes')
    def test_produce_user_configs_basic(self, mock_global_attrs, mock_slicing, mock_halo,
                                       mock_masking, mock_plugin_store, mock_streams,
                                       mock_vars_by_grid, mock_metadata,
                                       mock_request, mock_requested_variables):
        """Test basic user config production."""
        # Setup mocks
        mock_metadata.return_value = OrderedDict({
            'cmor_dataset': {'model_type': ['AOGCM']},
            'request': {}
        })

        # Grid info: (grid_id, grid, grid_label, nominal_resolution, substream)
        grid_info = ('atmos-native', 'native', 'gn', '250 km', None)
        mock_vars_by_grid.return_value = {
            grid_info: {'stream_ap1': {'CMIP6_Amon': 'tas pr'}}
        }

        mock_streams.return_value = ['ap1']
        mock_masking.return_value = {}
        mock_halo.return_value = {}
        mock_slicing.return_value = {}
        mock_global_attrs.return_value = {'further_info_url': 'http://example.com'}

        # Mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.output_file_template = None
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Call function
        result = produce_user_configs(mock_request, mock_requested_variables, 'mip_convert.cfg.{}')

        # Assertions
        assert isinstance(result, OrderedDict)
        assert 'mip_convert.cfg.atmos-native' in result
        assert 'cmor_dataset' in result['mip_convert.cfg.atmos-native']
        assert 'stream_ap1' in result['mip_convert.cfg.atmos-native']

    @patch('cdds.configure.user_config.retrieve_request_metadata')
    @patch('cdds.configure.user_config.retrieve_variables_by_grid')
    @patch('cdds.configure.user_config.retrieve_streams_by_grid')
    @patch('cdds.configure.user_config.PluginStore')
    @patch('cdds.configure.user_config.get_masking_attributes')
    @patch('cdds.configure.user_config.get_halo_removal_attributes')
    @patch('cdds.configure.user_config.get_slicing_periods')
    @patch('cdds.configure.user_config.get_global_attributes')
    def test_produce_user_configs_with_substream(self, mock_global_attrs, mock_slicing, mock_halo,
                                                 mock_masking, mock_plugin_store, mock_streams,
                                                 mock_vars_by_grid, mock_metadata,
                                                 mock_request, mock_requested_variables):
        """Test user config production with substream."""
        mock_metadata.return_value = OrderedDict({
            'cmor_dataset': {'model_type': ['AOGCM']},
            'request': {}
        })

        # Grid info with substream
        grid_info = ('atmos-native', 'native', 'gn', '250 km', 'daily')
        mock_vars_by_grid.return_value = {
            grid_info: {'stream_ap1_daily': {'CMIP6_day': 'tas'}}
        }

        mock_streams.return_value = ['ap1']
        mock_masking.return_value = {}
        mock_halo.return_value = {}
        mock_slicing.return_value = {}
        mock_global_attrs.return_value = {'further_info_url': 'http://example.com'}

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.output_file_template = None
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = produce_user_configs(mock_request, mock_requested_variables, 'mip_convert.cfg.{}')

        # Should create config with substream suffix
        assert 'mip_convert.cfg.atmos-native-daily' in result


class TestGetHaloRemovalAttributes:
    """Tests for get_halo_removal_attributes function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.data.streams = ['ap1', 'ap2']
        return request

    @patch('cdds.configure.user_config.PluginStore')
    def test_get_halo_removal_basic(self, mock_plugin_store, mock_request):
        """Test basic halo removal attribute extraction."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.halo_removal_info = {
            'ap1': {
                'latitude': '1:10:1',
                'longitude': '2:20:1'
            }
        }
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_halo_removal_attributes(mock_request)

        assert isinstance(result, dict)
        assert 'stream_ap1' in result
        assert result['stream_ap1'] == '1:10:1,2:20:1'

    @patch('cdds.configure.user_config.PluginStore')
    def test_get_halo_removal_missing_stream(self, mock_plugin_store, mock_request):
        """Test halo removal when stream is not in halo_removal_info."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.halo_removal_info = {
            'ap1': {
                'latitude': '1:10:1',
                'longitude': '2:20:1'
            }
        }
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_halo_removal_attributes(mock_request)

        # ap2 is not in halo_removal_info, so should not be in result
        assert 'stream_ap2' not in result
        assert 'stream_ap1' in result

    @patch('cdds.configure.user_config.PluginStore')
    def test_get_halo_removal_empty(self, mock_plugin_store, mock_request):
        """Test halo removal with no matching streams."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.halo_removal_info = {}
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_halo_removal_attributes(mock_request)

        assert isinstance(result, dict)
        assert len(result) == 0


class TestGetMaskingAttributes:
    """Tests for get_masking_attributes function."""

    @patch('cdds.configure.user_config.PluginStore')
    def test_get_masking_basic(self, mock_plugin_store):
        """Test basic masking attribute extraction."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.masks = {
            'nemo': '0:10:1,0:20:1'
        }
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_masking_attributes('HadGEM3-GC31-LL', ['op1'])

        assert isinstance(result, OrderedDict)
        assert 'stream_op1_nemo' in result
        assert result['stream_op1_nemo'] == '0:10:1,0:20:1'

    @patch('cdds.configure.user_config.PluginStore')
    def test_get_masking_multiple_streams(self, mock_plugin_store):
        """Test masking with multiple streams."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.masks = {
            'nemo': '0:10:1,0:20:1',
            'orca': '1:11:1,1:21:1'
        }
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_masking_attributes('HadGEM3-GC31-LL', ['op1', 'op2'])

        assert len(result) == 4  # 2 streams * 2 grids
        assert 'stream_op1_nemo' in result
        assert 'stream_op1_orca' in result
        assert 'stream_op2_nemo' in result
        assert 'stream_op2_orca' in result

    @patch('cdds.configure.user_config.PluginStore')
    def test_get_masking_no_masks(self, mock_plugin_store):
        """Test masking when no masks are defined."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.masks = None
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_masking_attributes('HadGEM3-GC31-LL', ['op1'])

        assert isinstance(result, OrderedDict)
        assert len(result) == 0


class TestGetSlicingPeriods:
    """Tests for get_slicing_periods function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        return request

    def test_get_slicing_periods_basic(self, mock_request):
        """Test basic slicing period extraction."""
        mock_request.conversion.slicing = ['ap1=year', 'ap2=month']

        result = get_slicing_periods(mock_request)

        assert isinstance(result, OrderedDict)
        assert 'stream_ap1' in result
        assert result['stream_ap1'] == 'year'
        assert 'stream_ap2' in result
        assert result['stream_ap2'] == 'month'

    def test_get_slicing_periods_empty(self, mock_request):
        """Test slicing periods with empty list."""
        mock_request.conversion.slicing = []

        result = get_slicing_periods(mock_request)

        assert isinstance(result, OrderedDict)
        assert len(result) == 0

    def test_get_slicing_periods_single(self, mock_request):
        """Test slicing periods with single entry."""
        mock_request.conversion.slicing = ['ap1=year']

        result = get_slicing_periods(mock_request)

        assert len(result) == 1
        assert result['stream_ap1'] == 'year'


class TestGetGlobalAttributes:
    """Tests for get_global_attributes function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.items_global_attributes = {}
        return request

    @patch('cdds.configure.user_config.get_further_info_url')
    def test_get_global_attributes_basic(self, mock_url, mock_request):
        """Test basic global attributes extraction."""
        mock_url.return_value = 'http://example.com/info'

        result = get_global_attributes(mock_request)

        assert isinstance(result, OrderedDict)
        assert 'further_info_url' in result
        assert result['further_info_url'] == 'http://example.com/info'

    @patch('cdds.configure.user_config.get_further_info_url')
    def test_get_global_attributes_with_additional(self, mock_url, mock_request):
        """Test global attributes with additional request attributes."""
        mock_url.return_value = 'http://example.com/info'
        mock_request.items_global_attributes = {
            'custom_attr': 'custom_value',
            'another_attr': 'another_value'
        }

        result = get_global_attributes(mock_request)

        assert 'further_info_url' in result
        assert 'custom_attr' in result
        assert 'another_attr' in result
        assert result['custom_attr'] == 'custom_value'

    @patch('cdds.configure.user_config.get_further_info_url')
    def test_get_global_attributes_order(self, mock_url, mock_request):
        """Test that further_info_url comes first."""
        mock_url.return_value = 'http://example.com/info'
        mock_request.items_global_attributes = {'attr1': 'value1'}

        result = get_global_attributes(mock_request)

        keys = list(result.keys())
        assert keys[0] == 'further_info_url'


class TestGetFurtherInfoUrl:
    """Tests for get_further_info_url function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        return Mock(spec=Request)

    @patch('cdds.configure.user_config.PluginStore')
    def test_get_further_info_url_basic(self, mock_plugin_store, mock_request):
        """Test further info URL retrieval."""
        mock_plugin = Mock()
        mock_global_attrs = Mock()
        mock_global_attrs.further_info_url.return_value = 'http://example.com/further'
        mock_plugin.global_attributes.return_value = mock_global_attrs
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_further_info_url(mock_request)

        assert result == 'http://example.com/further'
        mock_plugin.global_attributes.assert_called_once_with(mock_request)
        mock_global_attrs.further_info_url.assert_called_once()


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    @pytest.fixture
    def mock_request(self):
        """Create a minimal mock Request object."""
        request = Mock(spec=Request)
        request.metadata.model_id = 'TestModel'
        request.common.mip_table_dir = '/tmp/tables'
        request.misc.atmos_timestep = 1200
        request.data.model_workflow_id = 'u-test'
        request.conversion.mip_convert_plugin = 'plugin'
        request.conversion.mip_convert_external_plugin = ''
        request.conversion.mip_convert_external_plugin_location = ''
        request.misc.force_coordinate_rotation = False
        request.data.streams = []
        request.conversion.slicing = []
        request.items_global_attributes = {}
        return request

    @patch('cdds.configure.user_config.retrieve_request_metadata')
    @patch('cdds.configure.user_config.retrieve_variables_by_grid')
    @patch('cdds.configure.user_config.retrieve_streams_by_grid')
    @patch('cdds.configure.user_config.PluginStore')
    @patch('cdds.configure.user_config.get_masking_attributes')
    @patch('cdds.configure.user_config.get_halo_removal_attributes')
    @patch('cdds.configure.user_config.get_slicing_periods')
    @patch('cdds.configure.user_config.get_global_attributes')
    def test_produce_user_configs_no_variables(self, mock_global_attrs, mock_slicing, mock_halo,
                                               mock_masking, mock_plugin_store, mock_streams,
                                               mock_vars_by_grid, mock_metadata, mock_request):
        """Test config production with no variables."""
        mock_metadata.return_value = OrderedDict({'cmor_dataset': {'model_type': ['AOGCM']}})
        mock_vars_by_grid.return_value = {}
        mock_streams.return_value = []

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.output_file_template = None
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_vars_list = Mock(spec=RequestedVariablesList)

        result = produce_user_configs(mock_request, mock_vars_list, 'mip_convert.cfg.{}')

        # Should return empty dict if no variables
        assert isinstance(result, OrderedDict)
        assert len(result) == 0

    @patch('cdds.configure.user_config.retrieve_request_metadata')
    @patch('cdds.configure.user_config.retrieve_variables_by_grid')
    @patch('cdds.configure.user_config.retrieve_streams_by_grid')
    @patch('cdds.configure.user_config.PluginStore')
    @patch('cdds.configure.user_config.get_masking_attributes')
    @patch('cdds.configure.user_config.get_halo_removal_attributes')
    @patch('cdds.configure.user_config.get_slicing_periods')
    @patch('cdds.configure.user_config.get_global_attributes')
    def test_produce_user_configs_with_output_template(self, mock_global_attrs, mock_slicing,
                                                       mock_halo, mock_masking, mock_plugin_store,
                                                       mock_streams, mock_vars_by_grid,
                                                       mock_metadata, mock_request):
        """Test config production with output file template."""
        mock_metadata.return_value = OrderedDict({
            'cmor_dataset': {'model_type': ['AOGCM']},
            'request': {}
        })

        grid_info = ('atmos-native', 'native', 'gn', '250 km', None)
        mock_vars_by_grid.return_value = {
            grid_info: {'stream_ap1': {'CMIP6_Amon': 'tas'}}
        }

        mock_streams.return_value = ['ap1']
        mock_masking.return_value = {}
        mock_halo.return_value = {}
        mock_slicing.return_value = {}
        mock_global_attrs.return_value = {}

        # Mock with output template
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.output_file_template = '<variable>_<date>.nc'
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_vars_list = Mock(spec=RequestedVariablesList)

        result = produce_user_configs(mock_request, mock_vars_list, 'mip_convert.cfg.{}')

        # Should include output_file_template in config
        config = result['mip_convert.cfg.atmos-native']
        assert 'output_file_template' in config['cmor_dataset']
        assert config['cmor_dataset']['output_file_template'] == '<variable>_<date>.nc'
