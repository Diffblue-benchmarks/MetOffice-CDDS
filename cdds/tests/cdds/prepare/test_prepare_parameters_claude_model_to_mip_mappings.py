# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.parameters.model_to_mip_mappings property.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch

from cdds.prepare.parameters import VariableParameters
from mip_convert.new_variable import VariableModelToMIPMapping


class TestVariableParametersModelToMipMappings:
    """Tests for VariableParameters.model_to_mip_mappings property."""

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_returns_dict_from_retrieve_mappings(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that model_to_mip_mappings returns the dict from retrieve_mappings."""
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

        # Setup mock request variables
        mock_request_variables = {
            'Amon': {'tas': Mock(), 'pr': Mock()}
        }
        mock_list_all_variables.return_value = mock_request_variables

        # Setup expected mappings
        mock_mapping_tas = Mock(spec=VariableModelToMIPMapping)
        mock_mapping_pr = Mock(spec=VariableModelToMIPMapping)
        expected_mappings = {
            'Amon': {
                'tas': mock_mapping_tas,
                'pr': mock_mapping_pr
            }
        }
        mock_retrieve_mappings.return_value = expected_mappings

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.model_to_mip_mappings

            # Verify
            assert result == expected_mappings
            assert 'Amon' in result
            assert 'tas' in result['Amon']
            assert 'pr' in result['Amon']
            assert result['Amon']['tas'] is mock_mapping_tas
            assert result['Amon']['pr'] is mock_mapping_pr
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_empty_dict(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test model_to_mip_mappings when no mappings are available."""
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

        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = {}

        # Create empty temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.model_to_mip_mappings

            # Verify
            assert result == {}
            assert isinstance(result, dict)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_multiple_tables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test model_to_mip_mappings with multiple MIP tables."""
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

        # Setup mock request variables
        mock_request_variables = {
            'Amon': {'tas': Mock(), 'pr': Mock()},
            'Omon': {'tos': Mock()},
            'day': {'tasmax': Mock()}
        }
        mock_list_all_variables.return_value = mock_request_variables

        # Setup expected mappings
        expected_mappings = {
            'Amon': {
                'tas': Mock(spec=VariableModelToMIPMapping),
                'pr': Mock(spec=VariableModelToMIPMapping)
            },
            'Omon': {
                'tos': Mock(spec=VariableModelToMIPMapping)
            },
            'day': {
                'tasmax': Mock(spec=VariableModelToMIPMapping)
            }
        }
        mock_retrieve_mappings.return_value = expected_mappings

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.model_to_mip_mappings

            # Verify
            assert result == expected_mappings
            assert len(result) == 3
            assert 'Amon' in result
            assert 'Omon' in result
            assert 'day' in result
            assert len(result['Amon']) == 2
            assert len(result['Omon']) == 1
            assert len(result['day']) == 1
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_property_is_read_only(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that model_to_mip_mappings property returns the internal _model_to_mip_mappings."""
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

        # Setup return values
        mock_list_all_variables.return_value = {}
        expected_mappings = {'Amon': {'tas': Mock(spec=VariableModelToMIPMapping)}}
        mock_retrieve_mappings.return_value = expected_mappings

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result1 = params.model_to_mip_mappings
            result2 = params.model_to_mip_mappings

            # Verify that the same object is returned both times
            assert result1 is result2
            assert result1 == expected_mappings
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_calls_retrieve_mappings_with_correct_args(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_model_to_mip_mappings calls retrieve_mappings with correct arguments."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with specific values
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'

        # Setup mock request variables
        mock_request_variables = {'Amon': {'tas': Mock()}}
        mock_list_all_variables.return_value = mock_request_variables
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            _ = params.model_to_mip_mappings

            # Verify retrieve_mappings was called with the correct arguments
            mock_retrieve_mappings.assert_called_once_with(
                mock_request_variables,
                'CMIP6',
                'HadGEM3-GC31-LL'
            )
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_preserves_nested_dict_structure(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that model_to_mip_mappings preserves the nested dict structure."""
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

        mock_list_all_variables.return_value = {}

        # Create a complex nested structure
        expected_mappings = {
            'Amon': {
                'tas': Mock(spec=VariableModelToMIPMapping),
                'pr': Mock(spec=VariableModelToMIPMapping),
                'ua': Mock(spec=VariableModelToMIPMapping)
            },
            'Lmon': {
                'mrso': Mock(spec=VariableModelToMIPMapping)
            }
        }
        mock_retrieve_mappings.return_value = expected_mappings

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.model_to_mip_mappings

            # Verify structure is preserved
            assert isinstance(result, dict)
            assert all(isinstance(v, dict) for v in result.values())
            assert result == expected_mappings
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_uses_request_variables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that model_to_mip_mappings is based on request_variables."""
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

        # Setup specific request variables
        mock_request_variables = {
            'Amon': {'tas': Mock(), 'pr': Mock()},
            'Omon': {'tos': Mock()}
        }
        mock_list_all_variables.return_value = mock_request_variables

        # Mock retrieve_mappings to return mappings based on the request variables
        expected_mappings = {
            'Amon': {
                'tas': Mock(spec=VariableModelToMIPMapping),
                'pr': Mock(spec=VariableModelToMIPMapping)
            },
            'Omon': {
                'tos': Mock(spec=VariableModelToMIPMapping)
            }
        }
        mock_retrieve_mappings.return_value = expected_mappings

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            mappings = params.model_to_mip_mappings
            req_vars = params.request_variables

            # Verify mappings are based on request_variables
            # The retrieve_mappings should have been called with request_variables
            mock_retrieve_mappings.assert_called_once()
            call_args = mock_retrieve_mappings.call_args[0]
            assert call_args[0] == mock_request_variables
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_uses_mip_era_from_request(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that model_to_mip_mappings uses mip_era from request metadata."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with specific mip_era
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP7'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'

        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            _ = params.model_to_mip_mappings

            # Verify retrieve_mappings was called with the correct mip_era
            mock_retrieve_mappings.assert_called_once()
            call_args = mock_retrieve_mappings.call_args[0]
            assert call_args[1] == 'CMIP7'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_uses_model_id_from_request(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that model_to_mip_mappings uses model_id from request metadata."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with specific model_id
        mock_request = Mock()
        mock_request.metadata.model_id = 'CustomModel-v1.0'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/path/to/mip/tables'

        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            _ = params.model_to_mip_mappings

            # Verify retrieve_mappings was called with the correct model_id
            mock_retrieve_mappings.assert_called_once()
            call_args = mock_retrieve_mappings.call_args[0]
            assert call_args[2] == 'CustomModel-v1.0'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_model_to_mip_mappings_single_mapping(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test model_to_mip_mappings with a single mapping."""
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

        # Setup single mapping
        mock_mapping = Mock(spec=VariableModelToMIPMapping)
        mock_mapping.mip_table_id = 'Amon'
        mock_mapping.mip_requested_variable_name = 'tas'

        mock_list_all_variables.return_value = {'Amon': {'tas': Mock()}}
        expected_mappings = {'Amon': {'tas': mock_mapping}}
        mock_retrieve_mappings.return_value = expected_mappings

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)
            result = params.model_to_mip_mappings

            # Verify
            assert len(result) == 1
            assert 'Amon' in result
            assert len(result['Amon']) == 1
            assert 'tas' in result['Amon']
            assert result['Amon']['tas'] is mock_mapping
        finally:
            os.unlink(temp_file)
