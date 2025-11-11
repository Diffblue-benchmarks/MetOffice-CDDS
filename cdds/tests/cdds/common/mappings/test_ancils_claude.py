# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.mappings.ancils module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from cdds.common.mappings.ancils import remove_ancils_from_mapping


class TestRemoveAncilsFromMapping:
    """Tests for remove_ancils_from_mapping function."""

    def test_remove_ancils_no_ancils_in_mapping(self):
        """Test that mapping without ancils remains unchanged."""
        # Create mock loadables that are NOT ancillaries
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        loadable2 = Mock()
        loadable2.name = 'pr'
        loadable2.stash = 'm01s05i216'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that loadables are unchanged
            assert result.loadables == [loadable1, loadable2]
            assert len(result.loadables) == 2

    def test_remove_ancils_with_ancils_in_name(self):
        """Test removing ancils when loadable name matches ancil variable."""
        # Create mock loadables - one regular, one ancil by name
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        loadable2 = Mock()
        loadable2.name = 'areacello'  # This is in ANCIL_VARIABLES
        loadable2.stash = 'm01s99i999'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that only non-ancil loadables remain
            assert result.loadables == [loadable1]
            assert len(result.loadables) == 1
            assert result.loadables[0].name == 'tas'

    def test_remove_ancils_with_ancils_in_stash(self):
        """Test removing ancils when loadable stash matches ancil variable."""
        # Create mock loadables - one regular, one ancil by stash
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        loadable2 = Mock()
        loadable2.name = 'some_var'
        loadable2.stash = 'm01s00i505'  # This is in ANCIL_VARIABLES

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that only non-ancil loadables remain
            assert result.loadables == [loadable1]
            assert len(result.loadables) == 1
            assert result.loadables[0].stash == 'm01s03i236'

    def test_remove_ancils_from_model_params(self):
        """Test removing ancils from model-specific ancil variables."""
        # Create mock loadables
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        loadable2 = Mock()
        loadable2.name = 'model_specific_ancil'
        loadable2.stash = 'm01s99i999'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore with model-specific ancils
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = ['model_specific_ancil']
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that only non-ancil loadables remain
            assert result.loadables == [loadable1]
            assert len(result.loadables) == 1

    def test_remove_ancils_all_loadables_are_ancils(self):
        """Test when all loadables are ancils - should return empty list."""
        # Create mock loadables - all ancils
        loadable1 = Mock()
        loadable1.name = 'areacello'
        loadable1.stash = 'm01s00i505'

        loadable2 = Mock()
        loadable2.name = 'deptho'
        loadable2.stash = 'm01s00i008'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2]
        mapping.mip_table_id = 'Omon'
        mapping.mip_requested_variable_name = 'tos'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that all loadables are removed
            assert result.loadables == []
            assert len(result.loadables) == 0

    def test_remove_ancils_mixed_ancils_and_regular(self):
        """Test removing mix of ancils from both ANCIL_VARIABLES and model params."""
        # Create mock loadables - mix of regular and ancils
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        loadable2 = Mock()
        loadable2.name = 'areacello'  # From ANCIL_VARIABLES
        loadable2.stash = 'm01s99i998'

        loadable3 = Mock()
        loadable3.name = 'pr'
        loadable3.stash = 'm01s05i216'

        loadable4 = Mock()
        loadable4.name = 'model_ancil'  # From model params
        loadable4.stash = 'm01s99i997'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2, loadable3, loadable4]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = ['model_ancil']
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that only regular loadables remain
            assert result.loadables == [loadable1, loadable3]
            assert len(result.loadables) == 2
            assert result.loadables[0].name == 'tas'
            assert result.loadables[1].name == 'pr'

    def test_remove_ancils_logging_occurs(self):
        """Test that debug logging occurs when ancils are removed."""
        # Create mock loadables
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        loadable2 = Mock()
        loadable2.name = 'areacello'
        loadable2.stash = 'm01s99i999'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore and logger
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store, \
             patch('cdds.common.mappings.ancils.logging.getLogger') as mock_logger:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            mock_log = Mock()
            mock_logger.return_value = mock_log

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that debug logging was called
            mock_log.debug.assert_called_once()
            call_args = mock_log.debug.call_args[0][0]
            assert 'Removed the following ancillaries' in call_args
            assert 'Amon/tas' in call_args
            assert 'areacello' in call_args

    def test_remove_ancils_no_logging_when_no_ancils(self):
        """Test that no debug logging occurs when no ancils are removed."""
        # Create mock loadables - no ancils
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore and logger
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store, \
             patch('cdds.common.mappings.ancils.logging.getLogger') as mock_logger:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            mock_log = Mock()
            mock_logger.return_value = mock_log

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that debug logging was NOT called
            mock_log.debug.assert_not_called()

    def test_remove_ancils_empty_loadables_list(self):
        """Test handling of mapping with empty loadables list."""
        # Create mock mapping with no loadables
        mapping = Mock()
        mapping.loadables = []
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that result is unchanged
            assert result.loadables == []

    def test_remove_ancils_returns_same_mapping_object(self):
        """Test that the function returns the same mapping object (modified)."""
        # Create mock loadables
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that the same object is returned
            assert result is mapping

    def test_remove_ancils_plugin_store_called_correctly(self):
        """Test that PluginStore is called with correct parameters."""
        # Create mock loadables
        loadable1 = Mock()
        loadable1.name = 'tas'
        loadable1.stash = 'm01s03i236'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            remove_ancils_from_mapping(mapping, 'my_test_model')

            # Verify that models_parameters was called with correct model_id
            mock_plugin.models_parameters.assert_called_once_with('my_test_model')
            mock_model_params.all_ancil_variables.assert_called_once()

    def test_remove_ancils_both_name_and_stash_match(self):
        """Test when both name and stash match different ancils."""
        # Create mock loadable where name matches one ancil and stash matches another
        loadable1 = Mock()
        loadable1.name = 'areacello'  # In ANCIL_VARIABLES
        loadable1.stash = 'm01s00i505'  # Also in ANCIL_VARIABLES

        loadable2 = Mock()
        loadable2.name = 'tas'
        loadable2.stash = 'm01s03i236'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that the loadable with matching name or stash is removed
            assert result.loadables == [loadable2]
            assert len(result.loadables) == 1

    def test_remove_ancils_preserves_order(self):
        """Test that order of non-ancil loadables is preserved."""
        # Create mock loadables in specific order
        loadable1 = Mock()
        loadable1.name = 'var1'
        loadable1.stash = 'm01s01i001'

        loadable2 = Mock()
        loadable2.name = 'areacello'  # ancil
        loadable2.stash = 'm01s99i998'

        loadable3 = Mock()
        loadable3.name = 'var2'
        loadable3.stash = 'm01s01i002'

        loadable4 = Mock()
        loadable4.name = 'deptho'  # ancil
        loadable4.stash = 'm01s99i997'

        loadable5 = Mock()
        loadable5.name = 'var3'
        loadable5.stash = 'm01s01i003'

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2, loadable3, loadable4, loadable5]
        mapping.mip_table_id = 'Amon'
        mapping.mip_requested_variable_name = 'tas'

        # Mock the PluginStore
        with patch('cdds.common.mappings.ancils.PluginStore') as mock_plugin_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.all_ancil_variables.return_value = []
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            result = remove_ancils_from_mapping(mapping, 'test_model')

            # Verify that order is preserved
            assert len(result.loadables) == 3
            assert result.loadables[0].name == 'var1'
            assert result.loadables[1].name == 'var2'
            assert result.loadables[2].name == 'var3'
