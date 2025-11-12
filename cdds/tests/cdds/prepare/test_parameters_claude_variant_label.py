# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.parameters.variant_label property.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch

from cdds.prepare.parameters import VariableParameters


class TestVariableParametersVariantLabel:
    """Tests for VariableParameters.variant_label property."""

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_returns_value_from_request_metadata(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that variant_label returns the value from request.metadata.variant_label."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with specific variant_label
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r1i1p1f1'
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

            # Execute
            params = VariableParameters(mock_request)
            result = params.variant_label

            # Verify
            assert result == 'r1i1p1f1'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_different_values(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test variant_label with different variant label formats."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_list_all_variables.return_value = {}
        mock_retrieve_mappings.return_value = {}

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            # Test different variant labels
            test_variant_labels = [
                'r1i1p1f1',
                'r2i1p1f1',
                'r1i1p1f2',
                'r3i2p1f1',
                'r10i5p3f2'
            ]

            for variant in test_variant_labels:
                mock_request = Mock()
                mock_request.metadata.variant_label = variant
                mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
                mock_request.metadata.mip_era = 'CMIP6'
                mock_request.common.mip_table_dir = '/path/to/mip/tables'
                mock_request.data.variable_list_file = temp_file

                # Execute
                params = VariableParameters(mock_request)
                result = params.variant_label

                # Verify
                assert result == variant
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_property_returns_string(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that variant_label property returns a string type."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r1i1p1f1'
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

            # Execute
            params = VariableParameters(mock_request)
            result = params.variant_label

            # Verify it's a string
            assert isinstance(result, str)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_property_consistency(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that variant_label property returns the same value on multiple accesses."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r1i1p1f1'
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

            # Execute
            params = VariableParameters(mock_request)
            result1 = params.variant_label
            result2 = params.variant_label

            # Verify same value is returned
            assert result1 == result2
            assert result1 == 'r1i1p1f1'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_delegates_to_request_metadata(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that variant_label directly delegates to request.metadata.variant_label."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r2i1p1f1'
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

            # Execute
            params = VariableParameters(mock_request)
            result = params.variant_label

            # Verify it returns exactly what's in request.metadata.variant_label
            assert result == mock_request.metadata.variant_label
            assert result == 'r2i1p1f1'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_cmip5_format(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test variant_label with CMIP5 format (r#i#p#)."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with CMIP5-style variant label
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r1i1p1'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.mip_era = 'CMIP5'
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
            result = params.variant_label

            # Verify CMIP5 format is preserved
            assert result == 'r1i1p1'
            assert result.count('i') == 1
            assert result.count('p') == 1
            assert 'f' not in result
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_cmip6_format(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test variant_label with CMIP6 format (r#i#p#f#)."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with CMIP6-style variant label
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r1i1p1f1'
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

            # Execute
            params = VariableParameters(mock_request)
            result = params.variant_label

            # Verify CMIP6 format is preserved
            assert result == 'r1i1p1f1'
            assert result.count('i') == 1
            assert result.count('p') == 1
            assert result.count('f') == 1
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_independent_of_other_properties(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that variant_label is independent of other properties."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r1i1p1f1'
        mock_request.metadata.experiment_id = 'historical'
        mock_request.metadata.mip = 'CMIP'
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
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
            variant = params.variant_label
            exp_id = params.experiment_id
            mip = params.request_mip

            # Verify variant_label is independent
            assert variant == 'r1i1p1f1'
            assert exp_id == 'historical'
            assert mip == 'CMIP'
            # They should all be different
            assert variant != exp_id
            assert variant != mip
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_with_large_numbers(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test variant_label with large realization/initialization numbers."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with large numbers in variant label
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r100i50p25f10'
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

            # Execute
            params = VariableParameters(mock_request)
            result = params.variant_label

            # Verify large numbers are preserved
            assert result == 'r100i50p25f10'
            assert '100' in result
            assert '50' in result
            assert '25' in result
            assert '10' in result
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_variant_label_format_components(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that variant_label contains expected components (r, i, p)."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.metadata.variant_label = 'r3i2p1f1'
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

            # Execute
            params = VariableParameters(mock_request)
            result = params.variant_label

            # Verify it contains the expected components
            assert result == 'r3i2p1f1'
            assert 'r' in result
            assert 'i' in result
            assert 'p' in result
            assert 'f' in result
        finally:
            os.unlink(temp_file)
