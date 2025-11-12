# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.parameters.suite_revision property.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch

from cdds.prepare.parameters import VariableParameters


class TestVariableParametersSuiteRevision:
    """Tests for VariableParameters.suite_revision property."""

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_returns_value_from_request_data(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_revision returns the value from request.data.model_workflow_revision."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with specific suite_revision
        mock_request = Mock()
        mock_request.data.model_workflow_revision = 'r12345'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            result = params.suite_revision

            # Verify
            assert result == 'r12345'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_different_values(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test suite_revision with different revision identifiers."""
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
            # Test different revision identifiers
            test_revisions = [
                'r12345',
                'r67890',
                'abc123def',
                '1a2b3c4d5e',
                'rev-100'
            ]

            for revision in test_revisions:
                mock_request = Mock()
                mock_request.data.model_workflow_revision = revision
                mock_request.data.model_workflow_id = 'u-ab123'
                mock_request.data.model_workflow_branch = 'main'
                mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
                mock_request.metadata.mip_era = 'CMIP6'
                mock_request.common.mip_table_dir = '/path/to/mip/tables'
                mock_request.data.variable_list_file = temp_file

                # Execute
                params = VariableParameters(mock_request)
                result = params.suite_revision

                # Verify
                assert result == revision
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_property_returns_string(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_revision property returns a string type."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.data.model_workflow_revision = 'r12345'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            result = params.suite_revision

            # Verify it's a string
            assert isinstance(result, str)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_property_consistency(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_revision property returns the same value on multiple accesses."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.data.model_workflow_revision = 'r67890'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            result1 = params.suite_revision
            result2 = params.suite_revision

            # Verify same value is returned
            assert result1 == result2
            assert result1 == 'r67890'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_delegates_to_request_data(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_revision directly delegates to request.data.model_workflow_revision."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.data.model_workflow_revision = 'abc123def'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            result = params.suite_revision

            # Verify it returns exactly what's in request.data.model_workflow_revision
            assert result == mock_request.data.model_workflow_revision
            assert result == 'abc123def'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_with_r_prefix(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test suite_revision with typical 'r' prefix format (SVN-style)."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with r-prefixed revision
        mock_request = Mock()
        mock_request.data.model_workflow_revision = 'r12345'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            result = params.suite_revision

            # Verify r-prefix is preserved
            assert result == 'r12345'
            assert result.startswith('r')
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_independent_of_other_properties(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_revision is independent of other properties."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request
        mock_request = Mock()
        mock_request.data.model_workflow_revision = 'r12345'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            suite_revision = params.suite_revision
            suite_id = params.suite_id
            suite_branch = params.suite_branch

            # Verify suite_revision is independent
            assert suite_revision == 'r12345'
            assert suite_id == 'u-ab123'
            assert suite_branch == 'main'
            # They should all be different
            assert suite_revision != suite_id
            assert suite_revision != suite_branch
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_from_data_not_metadata(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test that suite_revision comes from request.data, not request.metadata."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request - emphasize data vs metadata difference
        mock_request = Mock()
        mock_request.data.model_workflow_revision = 'r12345'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            result = params.suite_revision

            # Verify it comes from request.data, not metadata
            assert result == mock_request.data.model_workflow_revision
            assert result == 'r12345'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_case_sensitivity(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test suite_revision preserves case sensitivity."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with mixed case revision
        mock_request = Mock()
        mock_request.data.model_workflow_revision = 'R12345'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            result = params.suite_revision

            # Verify case is preserved
            assert result == 'R12345'
            assert result != 'r12345'
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.parameters.retrieve_mappings')
    @patch('cdds.prepare.parameters.list_all_variables')
    @patch('cdds.prepare.parameters.PluginStore')
    def test_suite_revision_git_commit_hash_format(
        self, mock_plugin_store, mock_list_all_variables, mock_retrieve_mappings
    ):
        """Test suite_revision with Git commit hash format."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup mock request with Git-style hash
        mock_request = Mock()
        mock_request.data.model_workflow_revision = '1a2b3c4d5e'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.model_workflow_branch = 'main'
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
            result = params.suite_revision

            # Verify Git hash format is preserved
            assert result == '1a2b3c4d5e'
            assert any(char.isalpha() for char in result)
            assert any(char.isdigit() for char in result)
        finally:
            os.unlink(temp_file)
