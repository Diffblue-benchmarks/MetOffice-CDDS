# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.workflow_destination property.
"""
import os
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.common.request.request import Request


class TestWorkflowManagerWorkflowDestination:
    """Tests for WorkflowManager.workflow_destination property."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request with common.workflow_basename."""
        mock_req = Mock()
        mock_req.common.workflow_basename = 'test_workflow'
        return mock_req

    @pytest.fixture
    def mock_workflow_configuration(self):
        """Provide mock ConfigureTemplateVariables."""
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {}
        return mock_config

    @pytest.fixture
    def workflow_manager(self, mock_request, mock_workflow_configuration):
        """Provide a WorkflowManager instance for testing."""
        return WorkflowManager(mock_request, mock_workflow_configuration)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_returns_string(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination returns a string."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.workflow_destination

        assert isinstance(result, str)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_combines_component_dir_and_workflow_name(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination combines component directory and workflow name."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.workflow_destination

        # Should be component_dir + workflow_name (cdds_test_workflow)
        assert result == '/proc/dir/convert/cdds_test_workflow'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_calls_component_directory(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination calls component_directory with correct arguments."""
        mock_component_dir.return_value = '/proc/dir/convert'

        _ = workflow_manager.workflow_destination

        # Should call component_directory with request and 'convert'
        mock_component_dir.assert_called_once_with(workflow_manager._request, 'convert')

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_uses_workflow_name(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test that workflow_destination uses the workflow_name property."""
        mock_component_dir.return_value = '/base/dir'

        mock_req = Mock()
        mock_req.common.workflow_basename = 'my_custom_workflow'

        wm = WorkflowManager(mock_req, mock_workflow_configuration)
        result = wm.workflow_destination

        # workflow_name adds 'cdds_' prefix
        assert result.endswith('cdds_my_custom_workflow')

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_with_different_basenames(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test workflow_destination with different workflow basenames."""
        mock_component_dir.return_value = '/proc/dir/convert'

        # Test with first basename
        mock_req1 = Mock()
        mock_req1.common.workflow_basename = 'workflow_a'
        wm1 = WorkflowManager(mock_req1, mock_workflow_configuration)
        result1 = wm1.workflow_destination

        # Test with second basename
        mock_req2 = Mock()
        mock_req2.common.workflow_basename = 'workflow_b'
        wm2 = WorkflowManager(mock_req2, mock_workflow_configuration)
        result2 = wm2.workflow_destination

        # Results should be different
        assert result1 == '/proc/dir/convert/cdds_workflow_a'
        assert result2 == '/proc/dir/convert/cdds_workflow_b'
        assert result1 != result2

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_with_different_component_dirs(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test workflow_destination with different component directories."""
        # First call returns one directory
        mock_component_dir.side_effect = ['/dir1/convert', '/dir2/convert']

        wm1 = WorkflowManager(mock_request, mock_workflow_configuration)
        result1 = wm1.workflow_destination

        wm2 = WorkflowManager(mock_request, mock_workflow_configuration)
        result2 = wm2.workflow_destination

        # Results should reflect different component directories
        assert result1 == '/dir1/convert/cdds_test_workflow'
        assert result2 == '/dir2/convert/cdds_test_workflow'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_is_absolute_path(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination returns an absolute path."""
        mock_component_dir.return_value = '/absolute/path/convert'

        result = workflow_manager.workflow_destination

        assert os.path.isabs(result)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_is_consistent(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination returns the same value when called multiple times."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result1 = workflow_manager.workflow_destination
        result2 = workflow_manager.workflow_destination

        assert result1 == result2

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_with_trailing_slash_in_component_dir(
        self, mock_component_dir, workflow_manager
    ):
        """Test workflow_destination handles trailing slash in component directory."""
        mock_component_dir.return_value = '/proc/dir/convert/'

        result = workflow_manager.workflow_destination

        # os.path.join should normalize this
        assert result == '/proc/dir/convert/cdds_test_workflow'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_path_structure(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination has expected path structure."""
        mock_component_dir.return_value = '/base/proc/convert'

        result = workflow_manager.workflow_destination

        # Should contain all parts
        assert 'convert' in result
        assert 'cdds_test_workflow' in result

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_is_property(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination is a property, not a method."""
        mock_component_dir.return_value = '/proc/dir/convert'

        # Should work without parentheses
        result = workflow_manager.workflow_destination

        assert isinstance(result, str)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_property_is_read_only(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination cannot be directly modified."""
        mock_component_dir.return_value = '/proc/dir/convert'

        # Attempting to set it should raise AttributeError
        with pytest.raises(AttributeError):
            workflow_manager.workflow_destination = "/some/other/path"

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_uses_os_path_join(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination uses os.path.join for proper path construction."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.workflow_destination

        # Should use OS-appropriate path separator
        assert os.sep in result

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_with_complex_component_dir(
        self, mock_component_dir, workflow_manager
    ):
        """Test workflow_destination with complex nested component directory."""
        mock_component_dir.return_value = '/mnt/storage/projects/cdds/proc/instance1/convert'

        result = workflow_manager.workflow_destination

        expected = '/mnt/storage/projects/cdds/proc/instance1/convert/cdds_test_workflow'
        assert result == expected

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_depends_on_request(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test that workflow_destination depends on the request object."""
        mock_component_dir.return_value = '/proc/dir/convert'

        # Create two different requests
        mock_req1 = Mock()
        mock_req1.common.workflow_basename = 'workflow_x'
        wm1 = WorkflowManager(mock_req1, mock_workflow_configuration)

        mock_req2 = Mock()
        mock_req2.common.workflow_basename = 'workflow_y'
        wm2 = WorkflowManager(mock_req2, mock_workflow_configuration)

        # Results should be different because of different basenames
        assert wm1.workflow_destination != wm2.workflow_destination

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_independent_of_template_variables(
        self, mock_component_dir, mock_request
    ):
        """Test that workflow_destination doesn't depend on template_variables."""
        mock_component_dir.return_value = '/proc/dir/convert'

        mock_config1 = Mock(spec=ConfigureTemplateVariables)
        mock_config1.template_variables = {'var1': 'value1'}
        wm1 = WorkflowManager(mock_request, mock_config1)

        mock_config2 = Mock(spec=ConfigureTemplateVariables)
        mock_config2.template_variables = {'var2': 'value2'}
        wm2 = WorkflowManager(mock_request, mock_config2)

        # Should be the same regardless of template_variables
        assert wm1.workflow_destination == wm2.workflow_destination

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_with_special_characters_in_basename(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test workflow_destination with special characters in workflow basename."""
        mock_component_dir.return_value = '/proc/dir/convert'

        mock_req = Mock()
        mock_req.common.workflow_basename = 'my-workflow_v2.0'
        wm = WorkflowManager(mock_req, mock_workflow_configuration)

        result = wm.workflow_destination

        # Should preserve special characters in the basename
        assert result == '/proc/dir/convert/cdds_my-workflow_v2.0'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_includes_cdds_prefix(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination includes the 'cdds_' prefix from workflow_name."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.workflow_destination

        # workflow_name property adds 'cdds_' prefix
        assert 'cdds_' in result

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_path_ends_with_workflow_name(
        self, mock_component_dir, workflow_manager
    ):
        """Test that workflow_destination path ends with the workflow name."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.workflow_destination

        # Should end with cdds_test_workflow
        assert result.endswith('cdds_test_workflow')

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_workflow_destination_component_directory_called_once_per_access(
        self, mock_component_dir, workflow_manager
    ):
        """Test that component_directory is called each time workflow_destination is accessed."""
        mock_component_dir.return_value = '/proc/dir/convert'

        # Access the property multiple times
        _ = workflow_manager.workflow_destination
        _ = workflow_manager.workflow_destination
        _ = workflow_manager.workflow_destination

        # component_directory should be called each time (property is not cached)
        assert mock_component_dir.call_count == 3
