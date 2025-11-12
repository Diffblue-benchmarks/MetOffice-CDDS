# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.generate module.
"""
import os
import pytest
import json
import tempfile
from datetime import datetime
from argparse import Namespace
from unittest.mock import Mock, patch, MagicMock, call, mock_open

from cdds.prepare.generate import (
    generate_variable_list,
    reconfigure_mip_cfg_file,
    VariablesConstructor,
    InventoryVariablesConstructor
)
from cdds.prepare.mapping_status import ProducibleState
from cdds.prepare.parameters import VariableParameters


class TestGenerateVariableList:
    """Tests for generate_variable_list function."""

    @patch('cdds.prepare.generate.write_json')
    @patch('cdds.prepare.generate.VariablesConstructor')
    @patch('cdds.prepare.generate.VariableParameters')
    @patch('cdds.prepare.generate.PluginStore')
    @patch('cdds.prepare.generate.read_request')
    def test_generate_variable_list_basic(
        self, mock_read_request, mock_plugin_store, mock_var_params,
        mock_constructor_class, mock_write_json
    ):
        """Test basic variable list generation without reconfiguration."""
        # Setup mocks
        mock_request = Mock()
        mock_request.misc.no_overwrite = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.requested_variables_list_filename.return_value = 'requested_vars.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_config = Mock()
        mock_var_params.return_value = mock_config

        mock_constructor = Mock()
        mock_constructor.construct_requested_variables_list.return_value = {'variables': []}
        mock_constructor_class.return_value = mock_constructor

        arguments = Namespace(request='request.json', output_dir=None, reconfigure=False)

        # Execute
        generate_variable_list(arguments)

        # Verify
        mock_read_request.assert_called_once_with('request.json')
        mock_var_params.assert_called_once_with(mock_request)
        mock_constructor_class.assert_called_once_with(mock_config)
        mock_constructor.construct_requested_variables_list.assert_called_once()
        mock_constructor.clean_up.assert_called_once()
        mock_write_json.assert_called_once()

    @patch('cdds.prepare.generate.write_json')
    @patch('cdds.prepare.generate.VariablesConstructor')
    @patch('cdds.prepare.generate.VariableParameters')
    @patch('cdds.prepare.generate.PluginStore')
    @patch('cdds.prepare.generate.read_request')
    def test_generate_variable_list_with_output_dir(
        self, mock_read_request, mock_plugin_store, mock_var_params,
        mock_constructor_class, mock_write_json
    ):
        """Test variable list generation with custom output directory."""
        # Setup mocks
        mock_request = Mock()
        mock_request.misc.no_overwrite = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.requested_variables_list_filename.return_value = 'requested_vars.json'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_config = Mock()
        mock_var_params.return_value = mock_config

        mock_constructor = Mock()
        mock_constructor.construct_requested_variables_list.return_value = {'variables': []}
        mock_constructor_class.return_value = mock_constructor

        arguments = Namespace(
            request='request.json',
            output_dir='/custom/output',
            reconfigure=False
        )

        # Execute
        generate_variable_list(arguments)

        # Verify output path
        expected_output = '/custom/output/requested_vars.json'
        call_args = mock_write_json.call_args[0]
        assert call_args[0] == expected_output

    @patch('cdds.prepare.generate.os.path.exists')
    @patch('cdds.prepare.generate.PluginStore')
    @patch('cdds.prepare.generate.read_request')
    def test_generate_variable_list_file_exists_no_overwrite(
        self, mock_read_request, mock_plugin_store, mock_exists
    ):
        """Test that IOError is raised when output file exists and no_overwrite is True."""
        # Setup mocks
        mock_request = Mock()
        mock_request.misc.no_overwrite = True
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.requested_variables_list_filename.return_value = 'requested_vars.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_exists.return_value = True

        arguments = Namespace(request='request.json', output_dir=None, reconfigure=False)

        # Execute and verify exception
        with pytest.raises(IOError, match='Output file .* already exists'):
            generate_variable_list(arguments)

    @patch('cdds.prepare.generate.reconfigure_mip_cfg_file')
    @patch('cdds.prepare.generate.write_json')
    @patch('cdds.prepare.generate.VariablesConstructor')
    @patch('cdds.prepare.generate.VariableParameters')
    @patch('cdds.prepare.generate.PluginStore')
    @patch('cdds.prepare.generate.read_request')
    def test_generate_variable_list_with_reconfigure(
        self, mock_read_request, mock_plugin_store, mock_var_params,
        mock_constructor_class, mock_write_json, mock_reconfigure
    ):
        """Test variable list generation with reconfiguration enabled."""
        # Setup mocks
        mock_request = Mock()
        mock_request.misc.no_overwrite = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.requested_variables_list_filename.return_value = 'requested_vars.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_config = Mock()
        mock_var_params.return_value = mock_config

        mock_constructor = Mock()
        mock_constructor.construct_requested_variables_list.return_value = {'variables': []}
        mock_constructor_class.return_value = mock_constructor

        arguments = Namespace(request='request.json', output_dir=None, reconfigure=True)

        # Execute
        generate_variable_list(arguments)

        # Verify reconfigure was called
        mock_reconfigure.assert_called_once()
        assert mock_reconfigure.call_args[0][0] == mock_request


class TestReconfigureMipCfgFile:
    """Tests for reconfigure_mip_cfg_file function."""

    @patch('cdds.prepare.generate.create_user_config_files')
    @patch('cdds.prepare.generate.os.remove')
    @patch('cdds.prepare.generate.glob.glob')
    @patch('cdds.prepare.generate.os.path.exists')
    @patch('cdds.prepare.generate.component_directory')
    def test_reconfigure_mip_cfg_file_with_existing_config(
        self, mock_component_dir, mock_exists, mock_glob, mock_remove,
        mock_create_config
    ):
        """Test reconfiguration with existing config files."""
        # Setup mocks
        mock_request = Mock()
        mock_component_dir.return_value = '/configure/dir'
        mock_exists.return_value = True
        mock_glob.return_value = [
            '/configure/dir/mip_convert.cfg',
            '/configure/dir/mip_convert.cfg.bak'
        ]

        # Execute
        reconfigure_mip_cfg_file(mock_request, '/path/to/requested_vars.json')

        # Verify
        mock_component_dir.assert_called_once_with(mock_request, 'configure')
        assert mock_remove.call_count == 2
        mock_create_config.assert_called_once_with(
            mock_request,
            '/path/to/requested_vars.json',
            '/configure/dir'
        )

    @patch('cdds.prepare.generate.create_user_config_files')
    @patch('cdds.prepare.generate.os.path.exists')
    @patch('cdds.prepare.generate.component_directory')
    def test_reconfigure_mip_cfg_file_without_existing_config(
        self, mock_component_dir, mock_exists, mock_create_config
    ):
        """Test reconfiguration without existing config directory."""
        # Setup mocks
        mock_request = Mock()
        mock_component_dir.return_value = '/configure/dir'
        mock_exists.return_value = False

        # Execute
        reconfigure_mip_cfg_file(mock_request, '/path/to/requested_vars.json')

        # Verify
        mock_create_config.assert_called_once_with(
            mock_request,
            '/path/to/requested_vars.json',
            '/configure/dir'
        )


class TestVariablesConstructor:
    """Tests for VariablesConstructor class."""

    def test_init(self):
        """Test VariablesConstructor initialization."""
        mock_config = Mock()
        with patch('cdds.prepare.generate.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            constructor = VariablesConstructor(mock_config)

            assert constructor._config == mock_config
            assert constructor._plugin == mock_plugin

    @patch('cdds.prepare.generate.set_checksum')
    def test_construct_requested_variables_list(self, mock_set_checksum):
        """Test construction of requested variables list."""
        mock_config = Mock()
        mock_config.experiment_id = 'exp1'
        mock_config.request_mip = 'CMIP'
        mock_config.request_mip_era = 'CMIP6'
        mock_config.model_id = 'HadGEM3'
        mock_config.model_type = 'AOGCM'
        mock_config.experiment_metadata = {'key': 'value'}
        mock_config.suite_branch = 'main'
        mock_config.suite_id = 'u-ab123'
        mock_config.suite_revision = '12345'

        with patch('cdds.prepare.generate.PluginStore'), \
             patch('cdds.prepare.generate.__version__', '1.0.0'):
            constructor = VariablesConstructor(mock_config)

            # Mock resolve_requested_variables
            mock_variables = [
                {'label': 'tas', 'active': True},
                {'label': 'pr', 'active': False}
            ]
            constructor.resolve_requested_variables = Mock(return_value=mock_variables)

            # Execute
            result = constructor.construct_requested_variables_list()

            # Verify structure
            assert result['experiment_id'] == 'exp1'
            assert result['mip'] == 'CMIP'
            assert result['mip_era'] == 'CMIP6'
            assert result['model_id'] == 'HadGEM3'
            assert result['model_type'] == 'AOGCM'
            assert result['metadata'] == {'key': 'value'}
            assert result['suite_branch'] == 'main'
            assert result['suite_id'] == 'u-ab123'
            assert result['suite_revision'] == '12345'
            assert result['status'] == 'ok'
            assert result['requested_variables'] == mock_variables
            assert 'history' in result
            assert len(result['history']) == 1
            assert 'production_info' in result

    def test_resolve_requested_variables_single_variable(self):
        """Test resolving a single requested variable."""
        mock_config = Mock()
        mock_variable = Mock()
        mock_variable.cell_methods = 'time: mean'
        mock_variable.dimensions = ['time', 'lat', 'lon']
        mock_variable.frequency = 'mon'
        mock_variable.stream = 'atmos'

        mock_config.request_variables = {
            'Amon': {'tas': mock_variable}
        }

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)
            constructor.check_in_model = Mock(return_value=True)
            constructor.check_mappings = Mock(return_value=(True, Mock()))
            constructor.check_producible = Mock(return_value='yes')

            # Execute
            result = constructor.resolve_requested_variables()

            # Verify
            assert len(result) == 1
            assert result[0]['label'] == 'tas'
            assert result[0]['miptable'] == 'Amon'
            assert result[0]['active'] is True
            assert result[0]['in_model'] is True
            assert result[0]['in_mappings'] is True
            assert result[0]['producible'] == 'yes'
            assert result[0]['cell_methods'] == 'time: mean'
            assert result[0]['dimensions'] == ['time', 'lat', 'lon']
            assert result[0]['frequency'] == 'mon'
            assert result[0]['stream'] == 'atmos'

    def test_resolve_requested_variables_inactive_variable(self):
        """Test resolving a variable that should be inactive."""
        mock_config = Mock()
        mock_variable = Mock()
        mock_variable.cell_methods = ''
        mock_variable.dimensions = []
        mock_variable.frequency = 'mon'
        mock_variable.stream = 'atmos'

        mock_config.request_variables = {
            'Amon': {'pr': mock_variable}
        }

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)
            constructor.check_in_model = Mock(return_value=False)
            constructor.check_mappings = Mock(return_value=(False, None))
            constructor.check_producible = Mock(return_value='no')

            # Execute
            result = constructor.resolve_requested_variables()

            # Verify
            assert len(result) == 1
            assert result[0]['active'] is False
            assert result[0]['in_model'] is False
            assert result[0]['in_mappings'] is False
            assert result[0]['producible'] == 'no'

    def test_resolve_requested_variables_multiple_tables(self):
        """Test resolving variables from multiple MIP tables."""
        mock_config = Mock()

        mock_var1 = Mock()
        mock_var1.cell_methods = 'time: mean'
        mock_var1.dimensions = ['time', 'lat', 'lon']
        mock_var1.frequency = 'mon'
        mock_var1.stream = 'atmos'

        mock_var2 = Mock()
        mock_var2.cell_methods = 'time: mean'
        mock_var2.dimensions = ['time', 'depth', 'lat', 'lon']
        mock_var2.frequency = 'mon'
        mock_var2.stream = 'ocean'

        mock_config.request_variables = {
            'Amon': {'tas': mock_var1},
            'Omon': {'tos': mock_var2}
        }

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)
            constructor.check_in_model = Mock(return_value=True)
            constructor.check_mappings = Mock(return_value=(True, Mock()))
            constructor.check_producible = Mock(return_value='yes')

            # Execute
            result = constructor.resolve_requested_variables()

            # Verify
            assert len(result) == 2
            # Results should be sorted by table name
            assert result[0]['label'] == 'tas'
            assert result[0]['miptable'] == 'Amon'
            assert result[1]['label'] == 'tos'
            assert result[1]['miptable'] == 'Omon'

    def test_check_in_model_enabled(self):
        """Test check_in_model when variable is enabled."""
        mock_config = Mock()
        mock_config.enabled_suite_variables = ['Amon/tas', 'Amon/pr']
        mock_config.disabled_suite_variables = []

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result = constructor.check_in_model(mock_variable, comments)

            # Verify
            assert result is True
            assert len(comments) == 0

    def test_check_in_model_disabled(self):
        """Test check_in_model when variable is disabled."""
        mock_config = Mock()
        mock_config.enabled_suite_variables = []
        mock_config.disabled_suite_variables = ['Amon/tas']

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result = constructor.check_in_model(mock_variable, comments)

            # Verify
            assert result is False
            assert len(comments) == 1
            assert 'not enabled in model suite' in comments[0]

    def test_check_in_model_not_in_suite(self):
        """Test check_in_model when variable doesn't exist in model suite."""
        mock_config = Mock()
        mock_config.enabled_suite_variables = ['Amon/pr']
        mock_config.disabled_suite_variables = []

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result = constructor.check_in_model(mock_variable, comments)

            # Verify
            assert result is False
            assert len(comments) == 1
            assert 'does not exist in model suite' in comments[0]

    def test_check_mappings_valid_mapping(self):
        """Test check_mappings with valid mapping."""
        mock_config = Mock()
        mock_mapping = Mock()
        mock_config.model_to_mip_mappings = {
            'Amon': {'tas': mock_mapping}
        }

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result, mapping = constructor.check_mappings(mock_variable, comments)

            # Verify
            assert result is True
            assert mapping == mock_mapping
            assert len(comments) == 0

    def test_check_mappings_exception_mapping(self):
        """Test check_mappings when mapping is an exception."""
        mock_config = Mock()
        error_msg = "Mapping not found"
        mock_config.model_to_mip_mappings = {
            'Amon': {'tas': RuntimeError(error_msg)}
        }

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result, mapping = constructor.check_mappings(mock_variable, comments)

            # Verify
            assert result is False
            assert mapping is None
            assert len(comments) == 1
            assert error_msg in comments[0]

    @patch('cdds.prepare.generate.MappingStatus')
    def test_check_producible_produce(self, mock_mapping_status):
        """Test check_producible when variable is producible."""
        mock_instance = Mock()
        mock_instance.producible.return_value = ProducibleState.PRODUCE
        mock_mapping_status.get_instance.return_value = mock_instance

        # Execute
        result = VariablesConstructor.check_producible('tas', 'Amon')

        # Verify
        assert result == 'yes'
        mock_instance.producible.assert_called_once_with('tas', 'Amon')

    @patch('cdds.prepare.generate.MappingStatus')
    def test_check_producible_not_produce(self, mock_mapping_status):
        """Test check_producible when variable is not producible."""
        mock_instance = Mock()
        mock_instance.producible.return_value = ProducibleState.NOT_PRODUCE
        mock_mapping_status.get_instance.return_value = mock_instance

        # Execute
        result = VariablesConstructor.check_producible('pr', 'Amon')

        # Verify
        assert result == 'no'

    @patch('cdds.prepare.generate.MappingStatus')
    def test_check_producible_unknown(self, mock_mapping_status):
        """Test check_producible when producibility is unknown."""
        mock_instance = Mock()
        mock_instance.producible.return_value = ProducibleState.UNKNOWN
        mock_mapping_status.get_instance.return_value = mock_instance

        # Execute
        result = VariablesConstructor.check_producible('tos', 'Omon')

        # Verify
        assert result == 'unknown'

    def test_clean_up(self):
        """Test clean_up method (should do nothing)."""
        mock_config = Mock()
        with patch('cdds.prepare.generate.PluginStore'):
            constructor = VariablesConstructor(mock_config)
            # Should not raise any exception
            constructor.clean_up()


class TestInventoryVariablesConstructor:
    """Tests for InventoryVariablesConstructor class."""

    @patch('cdds.prepare.generate.InventoryDAO')
    def test_init(self, mock_dao_class):
        """Test InventoryVariablesConstructor initialization."""
        mock_config = Mock()
        mock_config.model_id = 'HadGEM3'
        mock_config.experiment_id = 'exp1'
        mock_config.variant_label = 'r1i1p1f1'

        mock_dao = Mock()
        mock_db_data = Mock()
        mock_dao.get_variables_data.return_value = mock_db_data
        mock_dao_class.return_value = mock_dao

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = InventoryVariablesConstructor('/path/to/db.json', mock_config)

            # Verify
            mock_dao_class.assert_called_once_with('/path/to/db.json')
            mock_dao.get_variables_data.assert_called_once_with(
                'HadGEM3', 'exp1', 'r1i1p1f1'
            )
            assert constructor._dao == mock_dao
            assert constructor._db_data == mock_db_data

    @patch('cdds.prepare.generate.InventoryDAO')
    def test_additional_active_checks_variable_in_inventory_active(self, mock_dao_class):
        """Test additional_active_checks when variable is in inventory and active."""
        mock_config = Mock()
        mock_config.model_id = 'HadGEM3'
        mock_config.experiment_id = 'exp1'
        mock_config.variant_label = 'r1i1p1f1'

        mock_dao = Mock()
        mock_db_data = Mock()
        mock_dao.get_variables_data.return_value = mock_db_data
        mock_dao_class.return_value = mock_dao

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = InventoryVariablesConstructor('/path/to/db.json', mock_config)

            # Mock the internal check
            constructor._check_inventory_status = Mock(return_value=True)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result = constructor.additional_active_checks(mock_variable, comments)

            # Verify
            assert result is True
            constructor._check_inventory_status.assert_called_once_with(
                mock_variable, comments
            )

    @patch('cdds.prepare.generate.InventoryDAO')
    def test_additional_active_checks_variable_in_inventory_inactive(self, mock_dao_class):
        """Test additional_active_checks when variable is in inventory but inactive."""
        mock_config = Mock()
        mock_config.model_id = 'HadGEM3'
        mock_config.experiment_id = 'exp1'
        mock_config.variant_label = 'r1i1p1f1'

        mock_dao = Mock()
        mock_db_data = Mock()
        mock_dao.get_variables_data.return_value = mock_db_data
        mock_dao_class.return_value = mock_dao

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = InventoryVariablesConstructor('/path/to/db.json', mock_config)

            # Mock the internal check
            constructor._check_inventory_status = Mock(return_value=False)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result = constructor.additional_active_checks(mock_variable, comments)

            # Verify
            assert result is False

    @patch('cdds.prepare.generate.InventoryDAO')
    def test_additional_active_checks_variable_not_in_inventory(self, mock_dao_class):
        """Test additional_active_checks when variable is not in inventory."""
        mock_config = Mock()
        mock_config.model_id = 'HadGEM3'
        mock_config.experiment_id = 'exp1'
        mock_config.variant_label = 'r1i1p1f1'

        mock_dao = Mock()
        mock_db_data = Mock()
        mock_dao.get_variables_data.return_value = mock_db_data
        mock_dao_class.return_value = mock_dao

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = InventoryVariablesConstructor('/path/to/db.json', mock_config)

            # Mock the internal check to raise KeyError
            constructor._check_inventory_status = Mock(side_effect=KeyError('Not found'))

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result = constructor.additional_active_checks(mock_variable, comments)

            # Verify - should be active by default when not found
            assert result is True

    @patch('cdds.prepare.generate.InventoryDAO')
    @patch('cdds.prepare.generate.DBVariableStatus')
    def test_check_inventory_status_not_available(self, mock_db_status, mock_dao_class):
        """Test _check_inventory_status when variable is not available."""
        mock_config = Mock()
        mock_config.model_id = 'HadGEM3'
        mock_config.experiment_id = 'exp1'
        mock_config.variant_label = 'r1i1p1f1'

        mock_dao = Mock()
        mock_db_variable = Mock()
        mock_db_variable.id = 'dataset123'
        mock_db_variable.version = 'v20210101'
        mock_db_variable.status = 'requested'
        mock_db_variable.has_not_status.return_value = True

        mock_db_data = Mock()
        mock_db_data.get_variable.return_value = mock_db_variable
        mock_dao.get_variables_data.return_value = mock_db_data
        mock_dao_class.return_value = mock_dao

        mock_db_status.AVAILABLE = 'available'
        mock_db_status.IN_PROGRESS = 'in_progress'

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = InventoryVariablesConstructor('/path/to/db.json', mock_config)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result = constructor._check_inventory_status(mock_variable, comments)

            # Verify
            assert result is True
            mock_db_data.get_variable.assert_called_once_with('Amon', 'tas')

    @patch('cdds.prepare.generate.InventoryDAO')
    @patch('cdds.prepare.generate.DBVariableStatus')
    def test_check_inventory_status_available(self, mock_db_status, mock_dao_class):
        """Test _check_inventory_status when variable is available."""
        mock_config = Mock()
        mock_config.model_id = 'HadGEM3'
        mock_config.experiment_id = 'exp1'
        mock_config.variant_label = 'r1i1p1f1'

        mock_dao = Mock()
        mock_db_variable = Mock()
        mock_db_variable.id = 'dataset123'
        mock_db_variable.version = 'v20210101'
        mock_db_variable.status = 'available'
        mock_db_variable.has_not_status.return_value = False

        mock_db_data = Mock()
        mock_db_data.get_variable.return_value = mock_db_variable
        mock_dao.get_variables_data.return_value = mock_db_data
        mock_dao_class.return_value = mock_dao

        mock_db_status.AVAILABLE = 'available'
        mock_db_status.IN_PROGRESS = 'in_progress'

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = InventoryVariablesConstructor('/path/to/db.json', mock_config)

            mock_variable = Mock()
            mock_variable.mip_table = 'Amon'
            mock_variable.variable_name = 'tas'
            comments = []

            # Execute
            result = constructor._check_inventory_status(mock_variable, comments)

            # Verify
            assert result is False
            assert len(comments) == 1
            assert 'dataset123' in comments[0]
            assert 'v20210101' in comments[0]
            assert 'available' in comments[0]

    @patch('cdds.prepare.generate.InventoryDAO')
    def test_clean_up(self, mock_dao_class):
        """Test clean_up closes the database connection."""
        mock_config = Mock()
        mock_config.model_id = 'HadGEM3'
        mock_config.experiment_id = 'exp1'
        mock_config.variant_label = 'r1i1p1f1'

        mock_dao = Mock()
        mock_dao.get_variables_data.return_value = Mock()
        mock_dao_class.return_value = mock_dao

        with patch('cdds.prepare.generate.PluginStore'):
            constructor = InventoryVariablesConstructor('/path/to/db.json', mock_config)
            constructor.clean_up()

            # Verify
            mock_dao.close.assert_called_once()
