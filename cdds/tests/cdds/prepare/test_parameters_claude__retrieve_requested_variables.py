# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.parameters._retrieve_requested_variables method.
"""
import pytest
import tempfile
import os
import logging
from unittest.mock import Mock, patch

from cdds.prepare.parameters import VariableParameters
from cdds.prepare.user_variable import UserDefinedVariable


class TestVariableParametersRetrieveRequestedVariables:
    """Tests for VariableParameters._retrieve_requested_variables method."""

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_returns_tuple(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables returns a tuple."""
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

            # Execute - initialization calls _retrieve_requested_variables
            params = VariableParameters(mock_request)

            # Access the results via properties
            variables = params.request_variables
            metadata = params.experiment_metadata

            # Verify it's a tuple-like structure (two separate properties)
            assert isinstance(variables, dict)
            assert isinstance(metadata, dict)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_calls_list_all_variables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables calls list_all_variables function."""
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

            # Execute - initialization calls _retrieve_requested_variables
            params = VariableParameters(mock_request)

            # Verify list_all_variables was called with correct parameters
            mock_list_all_variables.assert_called_once_with(
                temp_file,
                '/path/to/mip/tables'
            )
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_uses_variable_list_file_from_request(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables uses variable_list_file from request.data."""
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

        # Create temporary file with specific path
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)

            # Verify list_all_variables was called with the specific file path
            mock_list_all_variables.assert_called_once()
            call_args = mock_list_all_variables.call_args[0]
            assert call_args[0] == temp_file
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_uses_mip_table_dir_from_request(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables uses mip_table_dir from request.common."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with specific mip_table_dir
        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.mip_table_dir = '/custom/mip/tables/path'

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

            # Verify list_all_variables was called with the specific mip_table_dir
            mock_list_all_variables.assert_called_once()
            call_args = mock_list_all_variables.call_args[0]
            assert call_args[1] == '/custom/mip/tables/path'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_returns_result_from_list_all_variables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables returns variables from list_all_variables."""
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
        expected_variables = {
            'Amon': {
                'tas': Mock(spec=UserDefinedVariable),
                'pr': Mock(spec=UserDefinedVariable)
            },
            'Omon': {
                'tos': Mock(spec=UserDefinedVariable)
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

            # Execute - accessing via request_variables property
            # which returns _request_variables set by _retrieve_requested_variables
            params = VariableParameters(mock_request)
            result = params.request_variables

            # Verify
            assert result == expected_variables
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_returns_empty_metadata_dict(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables returns empty metadata dictionary."""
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

            # Execute - accessing via experiment_metadata property
            # which returns _experiment_metadata set by _retrieve_requested_variables
            params = VariableParameters(mock_request)
            result = params.experiment_metadata

            # Verify it's an empty dict
            assert result == {}
            assert isinstance(result, dict)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_called_during_init(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables is called during initialization."""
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

            # Execute - _retrieve_requested_variables is called in __init__
            params = VariableParameters(mock_request)

            # Verify list_all_variables was called (indicating _retrieve_requested_variables was called)
            mock_list_all_variables.assert_called_once()
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_stores_results_in_instance_attributes(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables stores results in _request_variables and _experiment_metadata."""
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

        # Setup expected variables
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

            # Verify both attributes are set correctly
            assert params.request_variables == expected_variables
            assert params.experiment_metadata == {}
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_with_empty_variables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test _retrieve_requested_variables with empty variables from list_all_variables."""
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

        # Empty variables
        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_file = f.name

        try:
            mock_request.data.variable_list_file = temp_file

            # Execute
            params = VariableParameters(mock_request)

            # Verify empty variables are returned
            assert params.request_variables == {}
            assert params.experiment_metadata == {}
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_with_multiple_tables_and_variables(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test _retrieve_requested_variables with multiple MIP tables and variables."""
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

        # Multiple tables and variables
        expected_variables = {
            'Amon': {
                'tas': Mock(spec=UserDefinedVariable),
                'pr': Mock(spec=UserDefinedVariable),
                'psl': Mock(spec=UserDefinedVariable)
            },
            'Omon': {
                'tos': Mock(spec=UserDefinedVariable),
                'so': Mock(spec=UserDefinedVariable)
            },
            'day': {
                'tasmax': Mock(spec=UserDefinedVariable),
                'tasmin': Mock(spec=UserDefinedVariable)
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

            # Verify all tables and variables are present
            assert result == expected_variables
            assert 'Amon' in result
            assert 'Omon' in result
            assert 'day' in result
            assert len(result['Amon']) == 3
            assert len(result['Omon']) == 2
            assert len(result['day']) == 2
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_logs_info_message(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings, caplog
    ):
        """Test that _retrieve_requested_variables logs an info message."""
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

            # Execute with log capture
            with caplog.at_level(logging.INFO):
                params = VariableParameters(mock_request)

            # Verify log message was created
            assert any('Building MIP variables' in record.message for record in caplog.records)
            assert any('/path/to/mip/tables' in record.message for record in caplog.records)
            assert any(temp_file in record.message for record in caplog.records)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_retrieve_requested_variables_metadata_always_empty_dict(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that _retrieve_requested_variables always returns empty metadata dict regardless of variables."""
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

        # Test with various variable configurations
        test_cases = [
            {},
            {'Amon': {'tas': Mock(spec=UserDefinedVariable)}},
            {'Amon': {'tas': Mock(spec=UserDefinedVariable), 'pr': Mock(spec=UserDefinedVariable)},
             'Omon': {'tos': Mock(spec=UserDefinedVariable)}}
        ]

        for variables in test_cases:
            mock_list_all_variables.return_value = variables
            mock_retrieve_mappings.return_value = {}

            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
                f.write('Amon/tas\n')
                temp_file = f.name

            try:
                mock_request.data.variable_list_file = temp_file

                # Execute
                params = VariableParameters(mock_request)
                metadata = params.experiment_metadata

                # Verify metadata is always empty dict
                assert metadata == {}
                assert isinstance(metadata, dict)
            finally:
                os.unlink(temp_file)
