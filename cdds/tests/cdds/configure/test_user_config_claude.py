# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.configure.user_config module.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch, call
from collections import OrderedDict
from argparse import Namespace
import os

from cdds.configure.user_config import (
    produce_user_config_files,
    create_user_config_files,
    produce_user_configs,
    get_halo_removal_attributes,
    get_masking_attributes,
    get_slicing_periods,
    get_global_attributes,
    get_further_info_url,
)
from cdds.configure.constants import FILENAME_TEMPLATE
from cdds.common.plugins.grid import GridType


class TestProduceUserConfigFiles:
    """Tests for produce_user_config_files function."""

    def test_produce_user_config_files_calls_create_with_correct_params(self):
        """Test that produce_user_config_files calls create_user_config_files with correct parameters."""
        mock_request = Mock()
        mock_arguments = Namespace(
            requested_variables_list_file='/path/to/variables.json',
            output_dir='/path/to/output'
        )

        with patch('cdds.configure.user_config.create_user_config_files') as mock_create:
            produce_user_config_files(mock_request, mock_arguments)

            mock_create.assert_called_once_with(
                mock_request,
                '/path/to/variables.json',
                '/path/to/output'
            )

    def test_produce_user_config_files_with_none_output_dir(self):
        """Test produce_user_config_files handles None output_dir."""
        mock_request = Mock()
        mock_arguments = Namespace(
            requested_variables_list_file='/path/to/variables.json',
            output_dir=None
        )

        with patch('cdds.configure.user_config.create_user_config_files') as mock_create:
            produce_user_config_files(mock_request, mock_arguments)

            mock_create.assert_called_once_with(
                mock_request,
                '/path/to/variables.json',
                None
            )


class TestCreateUserConfigFiles:
    """Tests for create_user_config_files function."""

    def test_create_user_config_files_basic_workflow(self):
        """Test that create_user_config_files follows the expected workflow."""
        mock_request = Mock()
        requested_variables_file = '/path/to/variables.json'

        with patch('cdds.configure.user_config.RequestedVariablesList') as mock_rvl:
            with patch('cdds.configure.user_config.produce_user_configs') as mock_produce:
                with patch('cdds.configure.user_config.PythonConfig') as mock_python_config:
                    mock_rvl_instance = Mock()
                    mock_rvl.return_value = mock_rvl_instance

                    mock_produce.return_value = {
                        'mip_convert.cfg.gn': {'section': {'key': 'value'}}
                    }

                    mock_python_config_instance = Mock()
                    mock_python_config.return_value = mock_python_config_instance

                    create_user_config_files(mock_request, requested_variables_file, output_dir=None)

                    # Verify RequestedVariablesList was initialized
                    mock_rvl.assert_called_once_with(requested_variables_file)

                    # Verify produce_user_configs was called
                    mock_produce.assert_called_once_with(
                        mock_request,
                        mock_rvl_instance,
                        FILENAME_TEMPLATE
                    )

                    # Verify PythonConfig.write was called
                    mock_python_config_instance.write.assert_called_once()

    def test_create_user_config_files_with_output_dir(self):
        """Test that create_user_config_files uses output_dir when provided."""
        mock_request = Mock()
        requested_variables_file = '/path/to/variables.json'
        output_dir = '/output/dir'

        with patch('cdds.configure.user_config.RequestedVariablesList'):
            with patch('cdds.configure.user_config.produce_user_configs') as mock_produce:
                with patch('cdds.configure.user_config.PythonConfig') as mock_python_config:
                    mock_produce.return_value = {
                        'mip_convert.cfg.gn': {'section': {'key': 'value'}}
                    }

                    mock_python_config_instance = Mock()
                    mock_python_config.return_value = mock_python_config_instance

                    create_user_config_files(mock_request, requested_variables_file, output_dir=output_dir)

                    # Verify write was called with output_dir path
                    expected_filename = os.path.join(output_dir, 'mip_convert.cfg.gn')
                    mock_python_config_instance.write.assert_called_once()
                    call_args = mock_python_config_instance.write.call_args
                    assert call_args[0][0] == expected_filename

    def test_create_user_config_files_without_output_dir(self):
        """Test that create_user_config_files uses bare filename when output_dir is None."""
        mock_request = Mock()
        requested_variables_file = '/path/to/variables.json'

        with patch('cdds.configure.user_config.RequestedVariablesList'):
            with patch('cdds.configure.user_config.produce_user_configs') as mock_produce:
                with patch('cdds.configure.user_config.PythonConfig') as mock_python_config:
                    mock_produce.return_value = {
                        'mip_convert.cfg.gn': {'section': {'key': 'value'}}
                    }

                    mock_python_config_instance = Mock()
                    mock_python_config.return_value = mock_python_config_instance

                    create_user_config_files(mock_request, requested_variables_file, output_dir=None)

                    # Verify write was called with bare filename
                    mock_python_config_instance.write.assert_called_once()
                    call_args = mock_python_config_instance.write.call_args
                    assert call_args[0][0] == 'mip_convert.cfg.gn'

    def test_create_user_config_files_multiple_configs(self):
        """Test create_user_config_files handles multiple user config files."""
        mock_request = Mock()
        requested_variables_file = '/path/to/variables.json'

        with patch('cdds.configure.user_config.RequestedVariablesList'):
            with patch('cdds.configure.user_config.produce_user_configs') as mock_produce:
                with patch('cdds.configure.user_config.PythonConfig') as mock_python_config:
                    mock_produce.return_value = {
                        'mip_convert.cfg.gn': {'section1': {'key1': 'value1'}},
                        'mip_convert.cfg.gr': {'section2': {'key2': 'value2'}},
                        'mip_convert.cfg.gm': {'section3': {'key3': 'value3'}}
                    }

                    mock_python_config_instances = [Mock(), Mock(), Mock()]
                    mock_python_config.side_effect = mock_python_config_instances

                    create_user_config_files(mock_request, requested_variables_file, output_dir=None)

                    # Verify write was called for each config
                    assert mock_python_config_instances[0].write.called
                    assert mock_python_config_instances[1].write.called
                    assert mock_python_config_instances[2].write.called

    def test_create_user_config_files_header_format(self):
        """Test that create_user_config_files includes version in header."""
        mock_request = Mock()
        requested_variables_file = '/path/to/variables.json'

        with patch('cdds.configure.user_config.RequestedVariablesList'):
            with patch('cdds.configure.user_config.produce_user_configs') as mock_produce:
                with patch('cdds.configure.user_config.PythonConfig') as mock_python_config:
                    with patch('cdds.configure.user_config.__version__', '1.2.3'):
                        mock_produce.return_value = {
                            'mip_convert.cfg.gn': {'section': {'key': 'value'}}
                        }

                        mock_python_config_instance = Mock()
                        mock_python_config.return_value = mock_python_config_instance

                        create_user_config_files(mock_request, requested_variables_file, output_dir=None)

                        # Verify header includes version
                        call_args = mock_python_config_instance.write.call_args
                        assert 'header' in call_args[1]
                        header = call_args[1]['header']
                        assert '1.2.3' in header


class TestProduceUserConfigs:
    """Tests for produce_user_configs function."""

    def test_produce_user_configs_basic_structure(self):
        """Test that produce_user_configs returns OrderedDict with correct structure."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.misc.atmos_timestep = 1800
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = ''
        mock_request.conversion.mip_convert_external_plugin_location = ''
        mock_request.misc.force_coordinate_rotation = False
        mock_request.conversion.slicing = []
        mock_request.items_global_attributes = {}
        mock_request.data.streams = []

        mock_requested_variables_list = Mock()

        with patch('cdds.configure.user_config.retrieve_request_metadata') as mock_retrieve_metadata:
            with patch('cdds.configure.user_config.retrieve_variables_by_grid') as mock_retrieve_vars:
                with patch('cdds.configure.user_config.retrieve_streams_by_grid') as mock_retrieve_streams:
                    with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
                        with patch('cdds.configure.user_config.get_masking_attributes', return_value={}):
                            with patch('cdds.configure.user_config.get_halo_removal_attributes', return_value={}):
                                with patch('cdds.configure.user_config.get_slicing_periods', return_value={}):
                                    with patch('cdds.configure.user_config.get_global_attributes', return_value=OrderedDict()):
                                        mock_retrieve_metadata.return_value = OrderedDict({
                                            'cmor_dataset': {'model_type': ['AGCM', 'OGCM']},
                                            'request': {}
                                        })

                                        mock_retrieve_streams.return_value = []

                                        mock_plugin = Mock()
                                        mock_model_file_info = Mock()
                                        mock_model_file_info.output_file_template = None
                                        mock_plugin.model_file_info.return_value = mock_model_file_info
                                        mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

                                        grid_info = ('gn', 'native', 'gn', '250 km', None)
                                        mock_retrieve_vars.return_value = {
                                            grid_info: {'stream_ap4': {'CMIP6_Amon': 'tas tas'}}
                                        }

                                        result = produce_user_configs(
                                            mock_request,
                                            mock_requested_variables_list,
                                            FILENAME_TEMPLATE
                                        )

        assert isinstance(result, OrderedDict)
        assert 'mip_convert.cfg.gn' in result
        user_config = result['mip_convert.cfg.gn']
        assert 'cmor_dataset' in user_config
        assert 'global_attributes' in user_config
        assert 'request' in user_config

    def test_produce_user_configs_with_substream(self):
        """Test produce_user_configs handles substreams correctly."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.misc.atmos_timestep = 1800
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = ''
        mock_request.conversion.mip_convert_external_plugin_location = ''
        mock_request.misc.force_coordinate_rotation = False
        mock_request.conversion.slicing = []
        mock_request.items_global_attributes = {}
        mock_request.data.streams = []

        mock_requested_variables_list = Mock()

        with patch('cdds.configure.user_config.retrieve_request_metadata') as mock_retrieve_metadata:
            with patch('cdds.configure.user_config.retrieve_variables_by_grid') as mock_retrieve_vars:
                with patch('cdds.configure.user_config.retrieve_streams_by_grid') as mock_retrieve_streams:
                    with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
                        with patch('cdds.configure.user_config.get_masking_attributes', return_value={}):
                            with patch('cdds.configure.user_config.get_halo_removal_attributes', return_value={}):
                                with patch('cdds.configure.user_config.get_slicing_periods', return_value={}):
                                    with patch('cdds.configure.user_config.get_global_attributes', return_value=OrderedDict()):
                                        mock_retrieve_metadata.return_value = OrderedDict({
                                            'cmor_dataset': {'model_type': ['AGCM']},
                                            'request': {}
                                        })

                                        mock_retrieve_streams.return_value = []

                                        mock_plugin = Mock()
                                        mock_model_file_info = Mock()
                                        mock_model_file_info.output_file_template = None
                                        mock_plugin.model_file_info.return_value = mock_model_file_info
                                        mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

                                        # Grid info with substream
                                        grid_info = ('gn', 'native', 'gn', '250 km', 'sub1')
                                        mock_retrieve_vars.return_value = {
                                            grid_info: {'stream_ap4': {'CMIP6_Amon': 'tas'}}
                                        }

                                        result = produce_user_configs(
                                            mock_request,
                                            mock_requested_variables_list,
                                            FILENAME_TEMPLATE
                                        )

        # Verify filename includes substream
        assert 'mip_convert.cfg.gn-sub1' in result

    def test_produce_user_configs_with_output_file_template(self):
        """Test produce_user_configs includes output_file_template when available."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.misc.atmos_timestep = 1800
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = ''
        mock_request.conversion.mip_convert_external_plugin_location = ''
        mock_request.misc.force_coordinate_rotation = False
        mock_request.conversion.slicing = []
        mock_request.items_global_attributes = {}
        mock_request.data.streams = []

        mock_requested_variables_list = Mock()

        with patch('cdds.configure.user_config.retrieve_request_metadata') as mock_retrieve_metadata:
            with patch('cdds.configure.user_config.retrieve_variables_by_grid') as mock_retrieve_vars:
                with patch('cdds.configure.user_config.retrieve_streams_by_grid') as mock_retrieve_streams:
                    with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
                        with patch('cdds.configure.user_config.get_masking_attributes', return_value={}):
                            with patch('cdds.configure.user_config.get_halo_removal_attributes', return_value={}):
                                with patch('cdds.configure.user_config.get_slicing_periods', return_value={}):
                                    with patch('cdds.configure.user_config.get_global_attributes', return_value=OrderedDict()):
                                        mock_retrieve_metadata.return_value = OrderedDict({
                                            'cmor_dataset': {'model_type': ['AGCM']},
                                            'request': {}
                                        })

                                        mock_retrieve_streams.return_value = []

                                        mock_plugin = Mock()
                                        mock_model_file_info = Mock()
                                        mock_model_file_info.output_file_template = 'custom_template_{var}.nc'
                                        mock_plugin.model_file_info.return_value = mock_model_file_info
                                        mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

                                        grid_info = ('gn', 'native', 'gn', '250 km', None)
                                        mock_retrieve_vars.return_value = {
                                            grid_info: {'stream_ap4': {'CMIP6_Amon': 'tas'}}
                                        }

                                        result = produce_user_configs(
                                            mock_request,
                                            mock_requested_variables_list,
                                            FILENAME_TEMPLATE
                                        )

        user_config = result['mip_convert.cfg.gn']
        assert 'output_file_template' in user_config['cmor_dataset']
        assert user_config['cmor_dataset']['output_file_template'] == 'custom_template_{var}.nc'

    def test_produce_user_configs_with_masking(self):
        """Test produce_user_configs includes masking when available."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.misc.atmos_timestep = 1800
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = ''
        mock_request.conversion.mip_convert_external_plugin_location = ''
        mock_request.misc.force_coordinate_rotation = False
        mock_request.conversion.slicing = []
        mock_request.items_global_attributes = {}
        mock_request.data.streams = []

        mock_requested_variables_list = Mock()

        with patch('cdds.configure.user_config.retrieve_request_metadata') as mock_retrieve_metadata:
            with patch('cdds.configure.user_config.retrieve_variables_by_grid') as mock_retrieve_vars:
                with patch('cdds.configure.user_config.retrieve_streams_by_grid') as mock_retrieve_streams:
                    with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
                        with patch('cdds.configure.user_config.get_masking_attributes') as mock_get_masking:
                            with patch('cdds.configure.user_config.get_halo_removal_attributes', return_value={}):
                                with patch('cdds.configure.user_config.get_slicing_periods', return_value={}):
                                    with patch('cdds.configure.user_config.get_global_attributes', return_value=OrderedDict()):
                                        mock_retrieve_metadata.return_value = OrderedDict({
                                            'cmor_dataset': {'model_type': ['AGCM']},
                                            'request': {}
                                        })

                                        mock_retrieve_streams.return_value = []

                                        mock_get_masking.return_value = {
                                            'stream_op1_gn': '0:330:1,0:360:1'
                                        }

                                        mock_plugin = Mock()
                                        mock_model_file_info = Mock()
                                        mock_model_file_info.output_file_template = None
                                        mock_plugin.model_file_info.return_value = mock_model_file_info
                                        mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

                                        grid_info = ('gn', 'native', 'gn', '250 km', None)
                                        mock_retrieve_vars.return_value = {
                                            grid_info: {'stream_ap4': {'CMIP6_Amon': 'tas'}}
                                        }

                                        result = produce_user_configs(
                                            mock_request,
                                            mock_requested_variables_list,
                                            FILENAME_TEMPLATE
                                        )

        user_config = result['mip_convert.cfg.gn']
        assert 'masking' in user_config
        assert user_config['masking']['stream_op1_gn'] == '0:330:1,0:360:1'

    def test_produce_user_configs_with_halo_removal(self):
        """Test produce_user_configs includes halo_removal when available."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.misc.atmos_timestep = 1800
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = ''
        mock_request.conversion.mip_convert_external_plugin_location = ''
        mock_request.misc.force_coordinate_rotation = False
        mock_request.conversion.slicing = []
        mock_request.items_global_attributes = {}
        mock_request.data.streams = []

        mock_requested_variables_list = Mock()

        with patch('cdds.configure.user_config.retrieve_request_metadata') as mock_retrieve_metadata:
            with patch('cdds.configure.user_config.retrieve_variables_by_grid') as mock_retrieve_vars:
                with patch('cdds.configure.user_config.retrieve_streams_by_grid') as mock_retrieve_streams:
                    with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
                        with patch('cdds.configure.user_config.get_masking_attributes', return_value={}):
                            with patch('cdds.configure.user_config.get_halo_removal_attributes') as mock_get_halo:
                                with patch('cdds.configure.user_config.get_slicing_periods', return_value={}):
                                    with patch('cdds.configure.user_config.get_global_attributes', return_value=OrderedDict()):
                                        mock_retrieve_metadata.return_value = OrderedDict({
                                            'cmor_dataset': {'model_type': ['AGCM']},
                                            'request': {}
                                        })

                                        mock_retrieve_streams.return_value = []

                                        mock_get_halo.return_value = {
                                            'stream_ap4': '1:-1:1,1:-1:1'
                                        }

                                        mock_plugin = Mock()
                                        mock_model_file_info = Mock()
                                        mock_model_file_info.output_file_template = None
                                        mock_plugin.model_file_info.return_value = mock_model_file_info
                                        mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

                                        grid_info = ('gn', 'native', 'gn', '250 km', None)
                                        mock_retrieve_vars.return_value = {
                                            grid_info: {'stream_ap4': {'CMIP6_Amon': 'tas'}}
                                        }

                                        result = produce_user_configs(
                                            mock_request,
                                            mock_requested_variables_list,
                                            FILENAME_TEMPLATE
                                        )

        user_config = result['mip_convert.cfg.gn']
        assert 'halo_removal' in user_config
        assert user_config['halo_removal']['stream_ap4'] == '1:-1:1,1:-1:1'

    def test_produce_user_configs_with_slicing(self):
        """Test produce_user_configs includes slicing_periods when available."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.misc.atmos_timestep = 1800
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = ''
        mock_request.conversion.mip_convert_external_plugin_location = ''
        mock_request.misc.force_coordinate_rotation = False
        mock_request.conversion.slicing = ['ap4=month']
        mock_request.items_global_attributes = {}
        mock_request.data.streams = []

        mock_requested_variables_list = Mock()

        with patch('cdds.configure.user_config.retrieve_request_metadata') as mock_retrieve_metadata:
            with patch('cdds.configure.user_config.retrieve_variables_by_grid') as mock_retrieve_vars:
                with patch('cdds.configure.user_config.retrieve_streams_by_grid') as mock_retrieve_streams:
                    with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
                        with patch('cdds.configure.user_config.get_masking_attributes', return_value={}):
                            with patch('cdds.configure.user_config.get_halo_removal_attributes', return_value={}):
                                with patch('cdds.configure.user_config.get_slicing_periods') as mock_get_slicing:
                                    with patch('cdds.configure.user_config.get_global_attributes', return_value=OrderedDict()):
                                        mock_retrieve_metadata.return_value = OrderedDict({
                                            'cmor_dataset': {'model_type': ['AGCM']},
                                            'request': {}
                                        })

                                        mock_retrieve_streams.return_value = []

                                        mock_get_slicing.return_value = {
                                            'stream_ap4': 'month'
                                        }

                                        mock_plugin = Mock()
                                        mock_model_file_info = Mock()
                                        mock_model_file_info.output_file_template = None
                                        mock_plugin.model_file_info.return_value = mock_model_file_info
                                        mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

                                        grid_info = ('gn', 'native', 'gn', '250 km', None)
                                        mock_retrieve_vars.return_value = {
                                            grid_info: {'stream_ap4': {'CMIP6_Amon': 'tas'}}
                                        }

                                        result = produce_user_configs(
                                            mock_request,
                                            mock_requested_variables_list,
                                            FILENAME_TEMPLATE
                                        )

        user_config = result['mip_convert.cfg.gn']
        assert 'slicing_periods' in user_config
        assert user_config['slicing_periods']['stream_ap4'] == 'month'

    def test_produce_user_configs_skips_empty_grids(self):
        """Test produce_user_configs skips grids with no mip_requested_variables."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.misc.atmos_timestep = 1800
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = ''
        mock_request.conversion.mip_convert_external_plugin_location = ''
        mock_request.misc.force_coordinate_rotation = False
        mock_request.conversion.slicing = []
        mock_request.items_global_attributes = {}
        mock_request.data.streams = []

        mock_requested_variables_list = Mock()

        with patch('cdds.configure.user_config.retrieve_request_metadata') as mock_retrieve_metadata:
            with patch('cdds.configure.user_config.retrieve_variables_by_grid') as mock_retrieve_vars:
                with patch('cdds.configure.user_config.retrieve_streams_by_grid') as mock_retrieve_streams:
                    with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
                        with patch('cdds.configure.user_config.get_masking_attributes', return_value={}):
                            with patch('cdds.configure.user_config.get_halo_removal_attributes', return_value={}):
                                with patch('cdds.configure.user_config.get_slicing_periods', return_value={}):
                                    with patch('cdds.configure.user_config.get_global_attributes', return_value=OrderedDict()):
                                        mock_retrieve_metadata.return_value = OrderedDict({
                                            'cmor_dataset': {'model_type': ['AGCM']},
                                            'request': {}
                                        })

                                        mock_retrieve_streams.return_value = []

                                        mock_plugin = Mock()
                                        mock_model_file_info = Mock()
                                        mock_model_file_info.output_file_template = None
                                        mock_plugin.model_file_info.return_value = mock_model_file_info
                                        mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

                                        # Grid with no variables
                                        grid_info = ('gn', 'native', 'gn', '250 km', None)
                                        mock_retrieve_vars.return_value = {
                                            grid_info: {}
                                        }

                                        result = produce_user_configs(
                                            mock_request,
                                            mock_requested_variables_list,
                                            FILENAME_TEMPLATE
                                        )

        # Should return empty dict
        assert len(result) == 0

    def test_produce_user_configs_model_type_string_conversion(self):
        """Test produce_user_configs converts model_type list to space-separated string."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.misc.atmos_timestep = 1800
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = ''
        mock_request.conversion.mip_convert_external_plugin_location = ''
        mock_request.misc.force_coordinate_rotation = False
        mock_request.conversion.slicing = []
        mock_request.items_global_attributes = {}
        mock_request.data.streams = []

        mock_requested_variables_list = Mock()

        with patch('cdds.configure.user_config.retrieve_request_metadata') as mock_retrieve_metadata:
            with patch('cdds.configure.user_config.retrieve_variables_by_grid') as mock_retrieve_vars:
                with patch('cdds.configure.user_config.retrieve_streams_by_grid') as mock_retrieve_streams:
                    with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
                        with patch('cdds.configure.user_config.get_masking_attributes', return_value={}):
                            with patch('cdds.configure.user_config.get_halo_removal_attributes', return_value={}):
                                with patch('cdds.configure.user_config.get_slicing_periods', return_value={}):
                                    with patch('cdds.configure.user_config.get_global_attributes', return_value=OrderedDict()):
                                        mock_retrieve_metadata.return_value = OrderedDict({
                                            'cmor_dataset': {'model_type': ['AGCM', 'OGCM', 'AER']},
                                            'request': {}
                                        })

                                        mock_retrieve_streams.return_value = []

                                        mock_plugin = Mock()
                                        mock_model_file_info = Mock()
                                        mock_model_file_info.output_file_template = None
                                        mock_plugin.model_file_info.return_value = mock_model_file_info
                                        mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

                                        grid_info = ('gn', 'native', 'gn', '250 km', None)
                                        mock_retrieve_vars.return_value = {
                                            grid_info: {'stream_ap4': {'CMIP6_Amon': 'tas'}}
                                        }

                                        result = produce_user_configs(
                                            mock_request,
                                            mock_requested_variables_list,
                                            FILENAME_TEMPLATE
                                        )

        user_config = result['mip_convert.cfg.gn']
        assert user_config['cmor_dataset']['model_type'] == 'AGCM OGCM AER'


class TestGetHaloRemovalAttributes:
    """Tests for get_halo_removal_attributes function."""

    def test_get_halo_removal_attributes_basic_functionality(self):
        """Test get_halo_removal_attributes returns correct structure."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.data.streams = ['ap4', 'ap5']

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.halo_removal_info = {
            'ap4': {'latitude': '1:-1:1', 'longitude': '1:-1:1'},
            'ap5': {'latitude': '2:-2:1', 'longitude': '2:-2:1'}
        }
        mock_plugin.models_parameters.return_value = mock_models_params

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_halo_removal_attributes(mock_request)

        assert 'stream_ap4' in result
        assert result['stream_ap4'] == '1:-1:1,1:-1:1'
        assert 'stream_ap5' in result
        assert result['stream_ap5'] == '2:-2:1,2:-2:1'

    def test_get_halo_removal_attributes_stream_not_in_info(self):
        """Test get_halo_removal_attributes handles streams not in halo_removal_info."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.data.streams = ['ap4', 'ap5', 'op1']

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.halo_removal_info = {
            'ap4': {'latitude': '1:-1:1', 'longitude': '1:-1:1'}
        }
        mock_plugin.models_parameters.return_value = mock_models_params

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_halo_removal_attributes(mock_request)

        # Only stream_ap4 should be in result
        assert 'stream_ap4' in result
        assert 'stream_ap5' not in result
        assert 'stream_op1' not in result

    def test_get_halo_removal_attributes_empty_streams(self):
        """Test get_halo_removal_attributes with empty streams list."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.data.streams = []

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.halo_removal_info = {}
        mock_plugin.models_parameters.return_value = mock_models_params

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_halo_removal_attributes(mock_request)

        assert result == {}

    def test_get_halo_removal_attributes_format(self):
        """Test get_halo_removal_attributes formats values correctly."""
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.data.streams = ['ap4']

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.halo_removal_info = {
            'ap4': {'latitude': '0:100:2', 'longitude': '0:200:3'}
        }
        mock_plugin.models_parameters.return_value = mock_models_params

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_halo_removal_attributes(mock_request)

        # Verify format is lat,lon
        assert result['stream_ap4'] == '0:100:2,0:200:3'


class TestGetMaskingAttributes:
    """Tests for get_masking_attributes function."""

    def test_get_masking_attributes_basic_functionality(self):
        """Test get_masking_attributes returns correct structure."""
        model_id = 'HadGEM3-GC31-LL'
        streams = ['op1', 'op2']

        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.masks = {
            'gn': '0:330:1,0:360:1',
            'gr': '0:180:1,0:360:1'
        }
        mock_plugin.grid_info.return_value = mock_grid_info

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_masking_attributes(model_id, streams)

        # Should create entries for each stream and grid combination
        assert 'stream_op1_gn' in result
        assert result['stream_op1_gn'] == '0:330:1,0:360:1'
        assert 'stream_op1_gr' in result
        assert result['stream_op1_gr'] == '0:180:1,0:360:1'
        assert 'stream_op2_gn' in result
        assert 'stream_op2_gr' in result

    def test_get_masking_attributes_no_masks(self):
        """Test get_masking_attributes handles no masks."""
        model_id = 'HadGEM3-GC31-LL'
        streams = ['op1']

        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.masks = None
        mock_plugin.grid_info.return_value = mock_grid_info

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_masking_attributes(model_id, streams)

        assert result == OrderedDict()

    def test_get_masking_attributes_empty_streams(self):
        """Test get_masking_attributes with empty streams list."""
        model_id = 'HadGEM3-GC31-LL'
        streams = []

        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.masks = {'gn': '0:330:1,0:360:1'}
        mock_plugin.grid_info.return_value = mock_grid_info

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_masking_attributes(model_id, streams)

        # Should be empty since no streams
        assert result == OrderedDict()

    def test_get_masking_attributes_uses_ocean_grid_type(self):
        """Test get_masking_attributes uses OCEAN grid type."""
        model_id = 'HadGEM3-GC31-LL'
        streams = ['op1']

        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.masks = {}
        mock_plugin.grid_info.return_value = mock_grid_info

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_masking_attributes(model_id, streams)

            # Verify GridType.OCEAN was used
            mock_plugin.grid_info.assert_called_once_with(model_id, GridType.OCEAN)


class TestGetSlicingPeriods:
    """Tests for get_slicing_periods function."""

    def test_get_slicing_periods_basic_functionality(self):
        """Test get_slicing_periods parses slicing attributes correctly."""
        mock_request = Mock()
        mock_request.conversion.slicing = ['ap4=month', 'ap5=year']

        result = get_slicing_periods(mock_request)

        assert 'stream_ap4' in result
        assert result['stream_ap4'] == 'month'
        assert 'stream_ap5' in result
        assert result['stream_ap5'] == 'year'

    def test_get_slicing_periods_empty_list(self):
        """Test get_slicing_periods with empty slicing list."""
        mock_request = Mock()
        mock_request.conversion.slicing = []

        result = get_slicing_periods(mock_request)

        assert result == OrderedDict()

    def test_get_slicing_periods_single_entry(self):
        """Test get_slicing_periods with single slicing entry."""
        mock_request = Mock()
        mock_request.conversion.slicing = ['op1=month']

        result = get_slicing_periods(mock_request)

        assert len(result) == 1
        assert result['stream_op1'] == 'month'

    def test_get_slicing_periods_format(self):
        """Test get_slicing_periods formats keys correctly."""
        mock_request = Mock()
        mock_request.conversion.slicing = ['mystream=month']

        result = get_slicing_periods(mock_request)

        # Key should have 'stream_' prefix
        assert 'stream_mystream' in result
        assert result['stream_mystream'] == 'month'


class TestGetGlobalAttributes:
    """Tests for get_global_attributes function."""

    def test_get_global_attributes_basic_functionality(self):
        """Test get_global_attributes includes further_info_url."""
        mock_request = Mock()
        mock_request.items_global_attributes = {}

        with patch('cdds.configure.user_config.get_further_info_url') as mock_get_url:
            mock_get_url.return_value = 'http://example.com/further_info'

            result = get_global_attributes(mock_request)

        assert 'further_info_url' in result
        assert result['further_info_url'] == 'http://example.com/further_info'

    def test_get_global_attributes_with_additional_attributes(self):
        """Test get_global_attributes includes additional attributes from request."""
        mock_request = Mock()
        mock_request.items_global_attributes = {
            'comment': 'Test comment',
            'references': 'Test references'
        }

        with patch('cdds.configure.user_config.get_further_info_url') as mock_get_url:
            mock_get_url.return_value = 'http://example.com/further_info'

            result = get_global_attributes(mock_request)

        assert 'further_info_url' in result
        assert 'comment' in result
        assert result['comment'] == 'Test comment'
        assert 'references' in result
        assert result['references'] == 'Test references'

    def test_get_global_attributes_empty_additional_attributes(self):
        """Test get_global_attributes with empty additional attributes."""
        mock_request = Mock()
        mock_request.items_global_attributes = {}

        with patch('cdds.configure.user_config.get_further_info_url') as mock_get_url:
            mock_get_url.return_value = 'http://example.com/further_info'

            result = get_global_attributes(mock_request)

        # Should only contain further_info_url
        assert len(result) == 1
        assert 'further_info_url' in result

    def test_get_global_attributes_returns_ordered_dict(self):
        """Test get_global_attributes returns OrderedDict."""
        mock_request = Mock()
        mock_request.items_global_attributes = {}

        with patch('cdds.configure.user_config.get_further_info_url') as mock_get_url:
            mock_get_url.return_value = 'http://example.com/further_info'

            result = get_global_attributes(mock_request)

        assert isinstance(result, OrderedDict)


class TestGetFurtherInfoUrl:
    """Tests for get_further_info_url function."""

    def test_get_further_info_url_basic_functionality(self):
        """Test get_further_info_url returns URL from plugin."""
        mock_request = Mock()

        mock_plugin = Mock()
        mock_global_attributes = Mock()
        mock_global_attributes.further_info_url.return_value = 'http://example.com/info'
        mock_plugin.global_attributes.return_value = mock_global_attributes

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_further_info_url(mock_request)

        assert result == 'http://example.com/info'
        mock_plugin.global_attributes.assert_called_once_with(mock_request)

    def test_get_further_info_url_passes_request(self):
        """Test get_further_info_url passes request to plugin."""
        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'

        mock_plugin = Mock()
        mock_global_attributes = Mock()
        mock_global_attributes.further_info_url.return_value = 'http://example.com/piControl'
        mock_plugin.global_attributes.return_value = mock_global_attributes

        with patch('cdds.configure.user_config.PluginStore.instance') as mock_plugin_store:
            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_further_info_url(mock_request)

        # Verify request was passed to global_attributes
        mock_plugin.global_attributes.assert_called_once_with(mock_request)
        assert result == 'http://example.com/piControl'
