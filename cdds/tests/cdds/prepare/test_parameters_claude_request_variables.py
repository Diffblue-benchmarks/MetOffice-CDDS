# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.parameters.request_variables property.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from collections import defaultdict

from cdds.prepare.parameters import VariableParameters
from cdds.prepare.user_variable import UserDefinedVariable


class TestVariableParametersRequestVariables:
    """Tests for VariableParameters.request_variables property."""

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_request_variables_returns_dict_from_list_all_variables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that request_variables returns the dict from list_all_variables."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.data.variable_list_file = '/path/to/variables.txt'

        # Setup expected return value
        expected_variables = {
            'Amon': {
                'tas': Mock(spec=UserDefinedVariable),
                'pr': Mock(spec=UserDefinedVariable)
            }
        }
        mock_list_all_variables.return_value = expected_variables
        mock_retrieve_mappings.return_value = {}

        # Create temporary file for variable list
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            f.write('Amon/pr\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.request_variables

            # Verify
            assert result == expected_variables
            assert 'Amon' in result
            assert 'tas' in result['Amon']
            assert 'pr' in result['Amon']
            mock_list_all_variables.assert_called_once_with(
                temp_file,
                '/path/to/mip/tables'
            )
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_request_variables_empty_dict(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test request_variables when no variables are defined."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'

        # Setup empty return value
        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = {}

        # Create empty temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.request_variables

            # Verify
            assert result == {}
            assert isinstance(result, dict)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_request_variables_multiple_tables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test request_variables with multiple MIP tables."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.data.variable_list_file = '/path/to/variables.txt'

        # Setup variables from multiple tables
        expected_variables = {
            'Amon': {
                'tas': Mock(spec=UserDefinedVariable),
                'pr': Mock(spec=UserDefinedVariable)
            },
            'Omon': {
                'tos': Mock(spec=UserDefinedVariable)
            },
            'day': {
                'tasmax': Mock(spec=UserDefinedVariable),
                'tasmin': Mock(spec=UserDefinedVariable)
            }
        }
        mock_list_all_variables.return_value = expected_variables
        mock_retrieve_mappings.return_value = {}

        # Create temporary file for variable list
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            f.write('Amon/pr\n')
            f.write('Omon/tos\n')
            f.write('day/tasmax\n')
            f.write('day/tasmin\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.request_variables

            # Verify
            assert result == expected_variables
            assert len(result) == 3
            assert 'Amon' in result
            assert 'Omon' in result
            assert 'day' in result
            assert len(result['Amon']) == 2
            assert len(result['Omon']) == 1
            assert len(result['day']) == 2
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_request_variables_property_is_read_only(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that request_variables property returns the internal _request_variables."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.data.variable_list_file = '/path/to/variables.txt'

        # Setup return value
        expected_variables = {
            'Amon': {'tas': Mock(spec=UserDefinedVariable)}
        }
        mock_list_all_variables.return_value = expected_variables
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result1 = params.request_variables
            result2 = params.request_variables

            # Verify that the same object is returned both times
            assert result1 is result2
            assert result1 == expected_variables
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_request_variables_with_stream_info(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test request_variables handles variables with stream information."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.data.variable_list_file = '/path/to/variables.txt'

        # Setup variables with stream info
        mock_var_with_stream = Mock(spec=UserDefinedVariable)
        mock_var_with_stream.stream = 'atmos/main'
        expected_variables = {
            'Amon': {'tas': mock_var_with_stream}
        }
        mock_list_all_variables.return_value = expected_variables
        mock_retrieve_mappings.return_value = {}

        # Create temporary file with stream info
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:atmos/main\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.request_variables

            # Verify
            assert result == expected_variables
            assert 'Amon' in result
            assert 'tas' in result['Amon']
            assert result['Amon']['tas'].stream == 'atmos/main'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_request_variables_calls_list_all_variables_with_correct_args(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables calls list_all_variables with correct arguments."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with specific paths
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/custom/mip/tables/path'
        mock_request.data.variable_list_file = '/custom/variables/file.txt'

        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            _ = params.request_variables

            # Verify list_all_variables was called with the correct arguments
            mock_list_all_variables.assert_called_once_with(
                temp_file,
                '/custom/mip/tables/path'
            )
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_request_variables_single_variable_single_table(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test request_variables with a single variable in a single table."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.data.variable_list_file = '/path/to/variables.txt'

        # Setup single variable
        mock_var = Mock(spec=UserDefinedVariable)
        mock_var.mip_table = 'Amon'
        mock_var.var_name = 'tas'
        expected_variables = {
            'Amon': {'tas': mock_var}
        }
        mock_list_all_variables.return_value = expected_variables
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.request_variables

            # Verify
            assert len(result) == 1
            assert 'Amon' in result
            assert len(result['Amon']) == 1
            assert 'tas' in result['Amon']
            assert result['Amon']['tas'] is mock_var
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_request_variables_preserves_dict_structure(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that request_variables preserves the nested dict structure from list_all_variables."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'
        mock_request.data.variable_list_file = '/path/to/variables.txt'

        # Create a complex nested structure
        expected_variables = {
            'Amon': {
                'tas': Mock(spec=UserDefinedVariable),
                'pr': Mock(spec=UserDefinedVariable),
                'ua': Mock(spec=UserDefinedVariable)
            },
            'Lmon': {
                'mrso': Mock(spec=UserDefinedVariable)
            }
        }
        mock_list_all_variables.return_value = expected_variables
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.request_variables

            # Verify structure is preserved
            assert isinstance(result, dict)
            assert all(isinstance(v, dict) for v in result.values())
            assert result == expected_variables
        finally:
            os.unlink(temp_file)
