# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.workflow_src_directory property.
"""
import os
import pytest
from pathlib import Path
from unittest.mock import Mock

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.common.request.request import Request


class TestWorkflowManagerWorkflowSrcDirectory:
    """Tests for WorkflowManager.workflow_src_directory property."""

    @pytest.fixture
    def workflow_manager(self):
        """Provide a WorkflowManager instance for testing."""
        mock_request = Mock(spec=Request)
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {}
        return WorkflowManager(mock_request, mock_config)

    def test_workflow_src_directory_returns_string(self, workflow_manager):
        """Test that workflow_src_directory returns a string."""
        result = workflow_manager.workflow_src_directory

        assert isinstance(result, str)

    def test_workflow_src_directory_is_absolute_path(self, workflow_manager):
        """Test that workflow_src_directory returns an absolute path."""
        result = workflow_manager.workflow_src_directory

        assert os.path.isabs(result)

    def test_workflow_src_directory_ends_with_workflows_conversion(self, workflow_manager):
        """Test that workflow_src_directory path ends with 'workflows/conversion'."""
        result = workflow_manager.workflow_src_directory

        # Normalize path separators for cross-platform compatibility
        normalized = result.replace('\\', '/')
        assert normalized.endswith('workflows/conversion')

    def test_workflow_src_directory_contains_workflows_directory(self, workflow_manager):
        """Test that workflow_src_directory contains 'workflows' in the path."""
        result = workflow_manager.workflow_src_directory

        assert 'workflows' in result

    def test_workflow_src_directory_contains_conversion(self, workflow_manager):
        """Test that workflow_src_directory contains 'conversion' in the path."""
        result = workflow_manager.workflow_src_directory

        assert 'conversion' in result

    def test_workflow_src_directory_is_consistent(self, workflow_manager):
        """Test that workflow_src_directory returns the same value when called multiple times."""
        result1 = workflow_manager.workflow_src_directory
        result2 = workflow_manager.workflow_src_directory

        assert result1 == result2

    def test_workflow_src_directory_for_multiple_instances(self):
        """Test that workflow_src_directory returns the same value for different instances."""
        mock_request1 = Mock(spec=Request)
        mock_config1 = Mock(spec=ConfigureTemplateVariables)
        mock_config1.template_variables = {}
        wm1 = WorkflowManager(mock_request1, mock_config1)

        mock_request2 = Mock(spec=Request)
        mock_config2 = Mock(spec=ConfigureTemplateVariables)
        mock_config2.template_variables = {}
        wm2 = WorkflowManager(mock_request2, mock_config2)

        # Both should return the same workflow_src_directory
        assert wm1.workflow_src_directory == wm2.workflow_src_directory

    def test_workflow_src_directory_path_structure(self, workflow_manager):
        """Test that workflow_src_directory has the expected path structure."""
        result = workflow_manager.workflow_src_directory

        # Split the path and check structure
        path_parts = Path(result).parts

        # Should contain 'workflows' and 'conversion' as consecutive parts
        assert 'workflows' in path_parts
        workflows_idx = path_parts.index('workflows')
        assert path_parts[workflows_idx + 1] == 'conversion'

    def test_workflow_src_directory_points_to_cdds_package(self, workflow_manager):
        """Test that workflow_src_directory is relative to the cdds package."""
        result = workflow_manager.workflow_src_directory

        # The path should contain 'cdds' as it's based on the package location
        assert 'cdds' in result

    def test_workflow_src_directory_directory_exists(self, workflow_manager):
        """Test that the workflow_src_directory actually exists in the filesystem."""
        result = workflow_manager.workflow_src_directory

        # This directory should exist in a properly configured installation
        assert os.path.exists(result), f"Expected directory {result} to exist"
        assert os.path.isdir(result), f"Expected {result} to be a directory"

    def test_workflow_src_directory_uses_resolved_path(self, workflow_manager):
        """Test that workflow_src_directory uses a resolved (canonical) path."""
        result = workflow_manager.workflow_src_directory

        # A resolved path should not contain '..' or '.'
        assert '..' not in result
        # On Unix-like systems, shouldn't contain symbolic link references
        # The path should be normalized

    def test_workflow_src_directory_calculated_from_module_location(self, workflow_manager):
        """Test that workflow_src_directory is calculated relative to the module file."""
        result = workflow_manager.workflow_src_directory

        # Import the module to get its location
        from cdds.convert.configure_workflow import workflow_manager as wm_module
        module_file = Path(wm_module.__file__)

        # Go up 3 levels: configure_workflow -> convert -> cdds
        expected_base = module_file.parent.parent.parent.resolve()
        expected_path = os.path.join(expected_base, 'workflows', 'conversion')

        assert result == expected_path

    def test_workflow_src_directory_independent_of_request(self):
        """Test that workflow_src_directory doesn't depend on the request object."""
        mock_request1 = Mock(spec=Request)
        mock_request1.some_attr = "value1"
        mock_config1 = Mock(spec=ConfigureTemplateVariables)
        mock_config1.template_variables = {}
        wm1 = WorkflowManager(mock_request1, mock_config1)

        mock_request2 = Mock(spec=Request)
        mock_request2.some_attr = "value2"
        mock_config2 = Mock(spec=ConfigureTemplateVariables)
        mock_config2.template_variables = {}
        wm2 = WorkflowManager(mock_request2, mock_config2)

        # Should be the same regardless of request content
        assert wm1.workflow_src_directory == wm2.workflow_src_directory

    def test_workflow_src_directory_independent_of_template_variables(self):
        """Test that workflow_src_directory doesn't depend on template_variables."""
        mock_request = Mock(spec=Request)

        mock_config1 = Mock(spec=ConfigureTemplateVariables)
        mock_config1.template_variables = {'var1': 'value1'}
        wm1 = WorkflowManager(mock_request, mock_config1)

        mock_config2 = Mock(spec=ConfigureTemplateVariables)
        mock_config2.template_variables = {'var2': 'value2'}
        wm2 = WorkflowManager(mock_request, mock_config2)

        # Should be the same regardless of template_variables
        assert wm1.workflow_src_directory == wm2.workflow_src_directory

    def test_workflow_src_directory_is_property(self, workflow_manager):
        """Test that workflow_src_directory is a property, not a method."""
        # Accessing it should not require calling it like a method
        result = workflow_manager.workflow_src_directory

        # Should work without parentheses
        assert isinstance(result, str)

    def test_workflow_src_directory_property_is_read_only(self, workflow_manager):
        """Test that workflow_src_directory cannot be directly modified."""
        original = workflow_manager.workflow_src_directory

        # Attempting to set it should raise AttributeError
        with pytest.raises(AttributeError):
            workflow_manager.workflow_src_directory = "/some/other/path"

    def test_workflow_src_directory_uses_os_path_join(self, workflow_manager):
        """Test that the path uses proper OS-specific path separators."""
        result = workflow_manager.workflow_src_directory

        # Should use the OS-appropriate separator
        # os.path.join ensures this
        assert os.sep in result or len(result.split(os.sep)) > 1

    def test_workflow_src_directory_conversion_dir_structure(self, workflow_manager):
        """Test that the conversion directory has expected structure."""
        result = workflow_manager.workflow_src_directory

        # If it exists, check for typical workflow files
        if os.path.exists(result):
            # A Cylc workflow directory typically contains certain files
            # We'll just verify it's a directory with contents
            contents = os.listdir(result)
            assert len(contents) > 0, "Conversion workflow directory should not be empty"

    def test_workflow_src_directory_path_normalization(self, workflow_manager):
        """Test that workflow_src_directory returns a normalized path."""
        result = workflow_manager.workflow_src_directory

        # The path should be normalized (no redundant separators, etc.)
        normalized = os.path.normpath(result)
        assert result == normalized
