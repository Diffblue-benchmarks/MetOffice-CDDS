# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.parameters._retrieve_model_to_mip_mappings method.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch

from cdds.prepare.parameters import VariableParameters
from mip_convert.new_variable import VariableModelToMIPMapping


class TestVariableParametersRetrieveModelToMipMappings:
    """Tests for VariableParameters._retrieve_model_to_mip_mappings method."""

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_model_to_mip_mappings_calls_retrieve_mappings(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_model_to_mip_mappings calls retrieve_mappings function."""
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
        mock_request_variables = {'Amon': {'tas': Mock()}}
        mock_list_all_variables.return_value = mock_request_variables
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute - initialization calls _retrieve_model_to_mip_mappings
            params = VariableParameters(mock_request)

            # Verify retrieve_mappings was called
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
    def test_retrieve_model_to_mip_mappings_returns_result_from_retrieve_mappings(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_model_to_mip_mappings returns result from retrieve_mappings."""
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

        # Setup expected return value
        expected_mappings = {
            'Amon': {
                'tas': Mock(spec=VariableModelToMIPMapping),
                'pr': Mock(spec=VariableModelToMIPMapping)
            }
        }
        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = expected_mappings

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute - accessing via model_to_mip_mappings property
            # which returns _model_to_mip_mappings set by _retrieve_model_to_mip_mappings
            params = VariableParameters(mock_request)
            result = params.model_to_mip_mappings

            # Verify
            assert result == expected_mappings
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_model_to_mip_mappings_uses_request_variables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_model_to_mip_mappings uses self._request_variables."""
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
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)

            # Verify retrieve_mappings was called with the request_variables
            mock_retrieve_mappings.assert_called_once()
            call_args = mock_retrieve_mappings.call_args[0]
            assert call_args[0] == mock_request_variables
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_model_to_mip_mappings_uses_mip_era_from_request(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_model_to_mip_mappings uses mip_era from request.metadata."""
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

            # Verify retrieve_mappings was called with correct mip_era
            mock_retrieve_mappings.assert_called_once()
            call_args = mock_retrieve_mappings.call_args[0]
            assert call_args[1] == 'CMIP7'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_model_to_mip_mappings_uses_model_id_from_request(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_model_to_mip_mappings uses model_id from request.metadata."""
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

            # Verify retrieve_mappings was called with correct model_id
            mock_retrieve_mappings.assert_called_once()
            call_args = mock_retrieve_mappings.call_args[0]
            assert call_args[2] == 'CustomModel-v1.0'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_model_to_mip_mappings_called_during_init(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_model_to_mip_mappings is called during initialization."""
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

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute - _retrieve_model_to_mip_mappings is called in __init__
            params = VariableParameters(mock_request)

            # Verify retrieve_mappings was called (indicating _retrieve_model_to_mip_mappings was called)
            mock_retrieve_mappings.assert_called_once()
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_model_to_mip_mappings_with_empty_request_variables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test _retrieve_model_to_mip_mappings with empty request variables."""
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

        # Empty request variables
        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)

            # Verify retrieve_mappings was called with empty dict
            mock_retrieve_mappings.assert_called_once()
            call_args = mock_retrieve_mappings.call_args[0]
            assert call_args[0] == {}
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_model_to_mip_mappings_result_stored_in_model_to_mip_mappings(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that result of _retrieve_model_to_mip_mappings is stored in _model_to_mip_mappings."""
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

        # Setup expected mappings
        expected_mappings = {
            'Amon': {'tas': Mock(spec=VariableModelToMIPMapping)}
        }
        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = expected_mappings

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)

            # Verify the result is accessible via model_to_mip_mappings property
            result = params.model_to_mip_mappings
            assert result == expected_mappings
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_model_to_mip_mappings_with_multiple_tables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test _retrieve_model_to_mip_mappings with multiple MIP tables."""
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

        # Multiple tables in request variables
        mock_request_variables = {
            'Amon': {'tas': Mock(), 'pr': Mock()},
            'Omon': {'tos': Mock()},
            'day': {'tasmax': Mock()}
        }
        mock_list_all_variables.return_value = mock_request_variables

        expected_mappings = {
            'Amon': {
                'tas': Mock(spec=VariableModelToMIPMapping),
                'pr': Mock(spec=VariableModelToMIPMapping)
            },
            'Omon': {'tos': Mock(spec=VariableModelToMIPMapping)},
            'day': {'tasmax': Mock(spec=VariableModelToMIPMapping)}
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

            # Verify all tables are in the result
            assert result == expected_mappings
            assert 'Amon' in result
            assert 'Omon' in result
            assert 'day' in result
        finally:
            os.unlink(temp_file)
