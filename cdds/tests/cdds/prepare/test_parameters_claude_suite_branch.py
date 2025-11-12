# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.parameters.suite_branch property.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch

from cdds.prepare.parameters import VariableParameters


class TestVariableParametersSuiteBranch:
    """Tests for VariableParameters.suite_branch property."""

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_returns_value_from_request_data(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_branch returns the value from request.data.model_workflow_branch."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with specific suite_branch
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'main'
        mock_request.data.model_workflow_id = 'u-ab123'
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
            result = params.suite_branch

            # Verify
            assert result == 'main'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_different_values(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test suite_branch with different branch names."""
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
            # Test different branch names
            test_branches = [
                'main',
                'master',
                'develop',
                'feature/new-output',
                'release-v1.0'
            ]

            for branch in test_branches:
                mock_request = Mock()
                mock_request.data.model_workflow_branch = branch
                mock_request.data.model_workflow_id = 'u-ab123'
                mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
                mock_request.metadata.mip_era = 'CMIP6'
                mock_request.common.mip_table_dir = '/path/to/mip/tables'
                mock_request.data.variable_list_file = temp_file

                # Execute
                params = VariableParameters(mock_request)
                result = params.suite_branch

                # Verify
                assert result == branch
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_property_returns_string(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_branch property returns a string type."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'main'
        mock_request.data.model_workflow_id = 'u-ab123'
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
            result = params.suite_branch

            # Verify it's a string
            assert isinstance(result, str)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_property_consistency(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_branch property returns the same value on multiple accesses."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'develop'
        mock_request.data.model_workflow_id = 'u-ab123'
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
            result1 = params.suite_branch
            result2 = params.suite_branch

            # Verify same value is returned
            assert result1 == result2
            assert result1 == 'develop'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_delegates_to_request_data(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_branch directly delegates to request.data.model_workflow_branch."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'master'
        mock_request.data.model_workflow_id = 'u-ab123'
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
            result = params.suite_branch

            # Verify it returns exactly what's in request.data.model_workflow_branch
            assert result == mock_request.data.model_workflow_branch
            assert result == 'master'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_with_slashes(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test suite_branch with branch names containing slashes (feature/bugfix branches)."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with branch containing slashes
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'feature/new-output'
        mock_request.data.model_workflow_id = 'u-ab123'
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
            result = params.suite_branch

            # Verify slashes are preserved
            assert result == 'feature/new-output'
            assert '/' in result
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_independent_of_other_properties(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_branch is independent of other properties."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'main'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_revision = 'r12345'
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
            suite_branch = params.suite_branch
            suite_id = params.suite_id
            suite_revision = params.suite_revision

            # Verify suite_branch is independent
            assert suite_branch == 'main'
            assert suite_id == 'u-ab123'
            assert suite_revision == 'r12345'
            # They should all be different
            assert suite_branch != suite_id
            assert suite_branch != suite_revision
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_from_data_not_metadata(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_branch comes from request.data, not request.metadata."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request - emphasize data vs metadata difference
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'main'
        mock_request.data.model_workflow_id = 'u-ab123'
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
            result = params.suite_branch

            # Verify it comes from request.data, not metadata
            assert result == mock_request.data.model_workflow_branch
            assert result == 'main'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_case_sensitivity(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test suite_branch preserves case sensitivity."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with mixed case branch name
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'Main'
        mock_request.data.model_workflow_id = 'u-ab123'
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
            result = params.suite_branch

            # Verify case is preserved
            assert result == 'Main'
            assert result != 'main'
            assert result != 'MAIN'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_branch_with_hyphens(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test suite_branch with branch names containing hyphens."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with hyphenated branch name
        mock_request = Mock()
        mock_request.data.model_workflow_branch = 'release-v1.0'
        mock_request.data.model_workflow_id = 'u-ab123'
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
            result = params.suite_branch

            # Verify hyphens are preserved
            assert result == 'release-v1.0'
            assert '-' in result
        finally:
            os.unlink(temp_file)
