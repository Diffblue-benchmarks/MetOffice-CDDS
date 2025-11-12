# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.common module.
"""
import configparser
import pytest
from collections import defaultdict
from unittest.mock import Mock, patch, MagicMock

from cdds.prepare.common import retrieve_mappings


class TestRetrieveMappings:
    """Tests for retrieve_mappings function."""

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_single_table_single_variable(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test retrieving mappings for a single table with one variable."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock mapping
        mock_mapping = Mock()
        mock_mapping.mip_table_id = 'Amon'
        mock_mapping.mip_requested_variable_name = 'tas'

        # Setup mock returns
        mock_model_to_mip_mappings = Mock()
        mock_plugin.load_model_to_mip_mapping.return_value = mock_model_to_mip_mappings
        mock_get_mapping.return_value = mock_mapping
        mock_remove_ancils.return_value = mock_mapping

        # Input data
        data_request_variables = {
            'Amon': ['tas']
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify
        assert 'Amon' in result
        assert 'tas' in result['Amon']
        assert result['Amon']['tas'] == mock_mapping

        # Verify calls
        mock_plugin.load_model_to_mip_mapping.assert_called_once_with('CMIP6_Amon')
        mock_get_mapping.assert_called_once_with(mock_model_to_mip_mappings, 'tas', 'Amon')
        mock_remove_ancils.assert_called_once_with(mock_mapping, model_id)

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_multiple_tables_multiple_variables(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test retrieving mappings for multiple tables with multiple variables."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock mappings for different variables
        mock_mapping_tas = Mock()
        mock_mapping_tas.mip_table_id = 'Amon'
        mock_mapping_tas.mip_requested_variable_name = 'tas'

        mock_mapping_pr = Mock()
        mock_mapping_pr.mip_table_id = 'Amon'
        mock_mapping_pr.mip_requested_variable_name = 'pr'

        mock_mapping_tos = Mock()
        mock_mapping_tos.mip_table_id = 'Omon'
        mock_mapping_tos.mip_requested_variable_name = 'tos'

        # Setup mock returns - different mappings for different calls
        mapping_dict = {
            ('Amon', 'tas'): mock_mapping_tas,
            ('Amon', 'pr'): mock_mapping_pr,
            ('Omon', 'tos'): mock_mapping_tos
        }

        def get_mapping_side_effect(model_to_mip_mappings, variable_name, mip_table_id):
            return mapping_dict.get((mip_table_id, variable_name))

        mock_get_mapping.side_effect = get_mapping_side_effect
        mock_remove_ancils.side_effect = lambda mapping, model_id: mapping

        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        # Input data
        data_request_variables = {
            'Amon': ['tas', 'pr'],
            'Omon': ['tos']
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify structure
        assert 'Amon' in result
        assert 'Omon' in result
        assert 'tas' in result['Amon']
        assert 'pr' in result['Amon']
        assert 'tos' in result['Omon']

        # Verify mappings
        assert result['Amon']['tas'] == mock_mapping_tas
        assert result['Amon']['pr'] == mock_mapping_pr
        assert result['Omon']['tos'] == mock_mapping_tos

        # Verify number of calls
        assert mock_plugin.load_model_to_mip_mapping.call_count == 2
        assert mock_get_mapping.call_count == 3
        assert mock_remove_ancils.call_count == 3

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_runtime_error_stored_as_exception(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test that RuntimeError during mapping retrieval is stored as exception."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        # Setup mock to raise RuntimeError
        error_message = "Variable not found in mapping"
        mock_get_mapping.side_effect = RuntimeError(error_message)

        # Input data
        data_request_variables = {
            'Amon': ['tas']
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify exception is stored
        assert 'Amon' in result
        assert 'tas' in result['Amon']
        assert isinstance(result['Amon']['tas'], RuntimeError)
        assert str(result['Amon']['tas']) == error_message

        # Verify remove_ancils was not called since exception occurred
        mock_remove_ancils.assert_not_called()

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_configparser_error_stored_as_exception(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test that configparser.Error during mapping retrieval is stored as exception."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        # Setup mock to raise configparser.Error
        error_message = "Config parsing failed"
        mock_get_mapping.side_effect = configparser.ParsingError(error_message)

        # Input data
        data_request_variables = {
            'Amon': ['pr']
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify exception is stored
        assert 'Amon' in result
        assert 'pr' in result['Amon']
        assert isinstance(result['Amon']['pr'], configparser.Error)

        # Verify remove_ancils was not called since exception occurred
        mock_remove_ancils.assert_not_called()

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_remove_ancils_raises_runtime_error(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test that RuntimeError from remove_ancils_from_mapping is stored as exception."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        # Setup mocks - get_mapping succeeds, remove_ancils fails
        mock_mapping = Mock()
        mock_get_mapping.return_value = mock_mapping

        error_message = "Failed to remove ancils"
        mock_remove_ancils.side_effect = RuntimeError(error_message)

        # Input data
        data_request_variables = {
            'Amon': ['tas']
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify exception is stored
        assert 'Amon' in result
        assert 'tas' in result['Amon']
        assert isinstance(result['Amon']['tas'], RuntimeError)
        assert str(result['Amon']['tas']) == error_message

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_empty_data_request_variables(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test retrieving mappings with empty data_request_variables."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Input data
        data_request_variables = {}
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify empty result
        assert isinstance(result, defaultdict)
        assert len(result) == 0

        # Verify no calls to load_model_to_mip_mapping
        mock_plugin.load_model_to_mip_mapping.assert_not_called()
        mock_get_mapping.assert_not_called()
        mock_remove_ancils.assert_not_called()

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_table_with_empty_variable_list(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test retrieving mappings for a table with no variables.

        Note: When a table has no variables, the inner loop doesn't execute,
        so no entry is added to the result dict for that table.
        """
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        # Input data
        data_request_variables = {
            'Amon': []
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify that the table key is NOT in result (since inner loop never executes)
        # However, since result is a defaultdict, accessing it creates an empty dict
        assert isinstance(result, defaultdict)
        # The table won't be in result since no variables were processed
        assert len(result) == 0

        # Verify plugin was called but mapping retrieval was not
        mock_plugin.load_model_to_mip_mapping.assert_called_once_with('CMIP6_Amon')
        mock_get_mapping.assert_not_called()
        mock_remove_ancils.assert_not_called()

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_mixed_success_and_failures(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test retrieving mappings with some successes and some failures."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        # Setup mock mappings
        mock_mapping_tas = Mock()
        mock_mapping_tas.mip_table_id = 'Amon'
        mock_mapping_tas.mip_requested_variable_name = 'tas'

        # Setup side effects - tas succeeds, pr fails, huss succeeds
        def get_mapping_side_effect(model_to_mip_mappings, variable_name, mip_table_id):
            if variable_name == 'tas':
                return mock_mapping_tas
            elif variable_name == 'pr':
                raise RuntimeError("Variable pr not found")
            elif variable_name == 'huss':
                return Mock()

        mock_get_mapping.side_effect = get_mapping_side_effect
        mock_remove_ancils.side_effect = lambda mapping, model_id: mapping

        # Input data
        data_request_variables = {
            'Amon': ['tas', 'pr', 'huss']
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify structure
        assert 'Amon' in result
        assert 'tas' in result['Amon']
        assert 'pr' in result['Amon']
        assert 'huss' in result['Amon']

        # Verify tas and huss succeeded
        assert result['Amon']['tas'] == mock_mapping_tas
        assert not isinstance(result['Amon']['tas'], Exception)
        assert not isinstance(result['Amon']['huss'], Exception)

        # Verify pr failed
        assert isinstance(result['Amon']['pr'], RuntimeError)
        assert str(result['Amon']['pr']) == "Variable pr not found"

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_constructs_correct_mip_table_name(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test that mip_table_name is correctly constructed from mip_era and mip_table_id."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        mock_mapping = Mock()
        mock_get_mapping.return_value = mock_mapping
        mock_remove_ancils.return_value = mock_mapping

        # Input data with different mip_era and table IDs
        data_request_variables = {
            'Amon': ['tas'],
            'Omon': ['tos'],
            'LImon': ['snw']
        }
        mip_era = 'CMIP7'
        model_id = 'TestModel'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify correct mip_table_name construction
        expected_calls = [
            (('CMIP7_Amon',),),
            (('CMIP7_Omon',),),
            (('CMIP7_LImon',),)
        ]

        actual_calls = [call for call in mock_plugin.load_model_to_mip_mapping.call_args_list]

        # Check all expected table names were used
        assert len(actual_calls) == 3
        for expected_call in expected_calls:
            assert expected_call in actual_calls

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_returns_defaultdict(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test that retrieve_mappings returns a defaultdict structure."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        mock_mapping = Mock()
        mock_get_mapping.return_value = mock_mapping
        mock_remove_ancils.return_value = mock_mapping

        # Input data
        data_request_variables = {
            'Amon': ['tas']
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify it's a defaultdict
        assert isinstance(result, defaultdict)

        # Verify defaultdict behavior - accessing non-existent key returns dict
        assert isinstance(result['NonExistentTable'], dict)

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_passes_correct_parameters_to_get_variable_mapping(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test that correct parameters are passed to get_variable_model_to_mip_mapping."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_model_to_mip_mappings = Mock()
        mock_plugin.load_model_to_mip_mapping.return_value = mock_model_to_mip_mappings

        mock_mapping = Mock()
        mock_get_mapping.return_value = mock_mapping
        mock_remove_ancils.return_value = mock_mapping

        # Input data
        data_request_variables = {
            'Amon': ['tas']
        }
        mip_era = 'CMIP6'
        model_id = 'HadGEM3-GC31-LL'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify correct parameters were passed
        mock_get_mapping.assert_called_once_with(
            mock_model_to_mip_mappings,  # First parameter: loaded mappings
            'tas',                        # Second parameter: variable_name
            'Amon'                        # Third parameter: mip_table_id
        )

    @patch('cdds.prepare.common.remove_ancils_from_mapping')
    @patch('cdds.prepare.common.get_variable_model_to_mip_mapping')
    @patch('cdds.prepare.common.MappingPluginStore')
    def test_retrieve_mappings_passes_correct_parameters_to_remove_ancils(
        self, mock_plugin_store, mock_get_mapping, mock_remove_ancils
    ):
        """Test that correct parameters are passed to remove_ancils_from_mapping."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_plugin.load_model_to_mip_mapping.return_value = Mock()

        mock_mapping = Mock()
        mock_get_mapping.return_value = mock_mapping
        mock_remove_ancils.return_value = mock_mapping

        # Input data
        data_request_variables = {
            'Amon': ['tas']
        }
        mip_era = 'CMIP6'
        model_id = 'TestModelID'

        # Execute
        result = retrieve_mappings(data_request_variables, mip_era, model_id)

        # Verify correct parameters were passed
        mock_remove_ancils.assert_called_once_with(
            mock_mapping,      # First parameter: the mapping from get_variable_model_to_mip_mapping
            'TestModelID'      # Second parameter: model_id
        )
