# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.rose_suite_conf property.
"""
import os
import pytest
from unittest.mock import Mock, patch, PropertyMock

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.common.request.request import Request


class TestWorkflowManagerRoseSuiteConf:
    """Tests for WorkflowManager.rose_suite_conf property."""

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
    def test_rose_suite_conf_returns_string(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf returns a string."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        assert isinstance(result, str)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_appends_filename_to_workflow_destination(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf appends 'rose-suite.conf' to workflow_destination."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        # Should be workflow_destination + rose-suite.conf
        assert result == '/proc/dir/convert/cdds_test_workflow/rose-suite.conf'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_ends_with_rose_suite_conf(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf path ends with 'rose-suite.conf'."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        assert result.endswith('rose-suite.conf')

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_contains_workflow_name(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf contains the workflow name in the path."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        assert 'cdds_test_workflow' in result

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_is_absolute_path(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf returns an absolute path."""
        mock_component_dir.return_value = '/absolute/path/convert'

        result = workflow_manager.rose_suite_conf

        assert os.path.isabs(result)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_is_consistent(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf returns the same value when called multiple times."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result1 = workflow_manager.rose_suite_conf
        result2 = workflow_manager.rose_suite_conf

        assert result1 == result2

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_with_different_workflow_destinations(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test rose_suite_conf with different workflow destinations."""
        # First workflow manager
        mock_component_dir.return_value = '/dir1/convert'
        mock_req1 = Mock()
        mock_req1.common.workflow_basename = 'workflow_a'
        wm1 = WorkflowManager(mock_req1, mock_workflow_configuration)
        result1 = wm1.rose_suite_conf

        # Second workflow manager with different basename
        mock_req2 = Mock()
        mock_req2.common.workflow_basename = 'workflow_b'
        wm2 = WorkflowManager(mock_req2, mock_workflow_configuration)
        result2 = wm2.rose_suite_conf

        # Results should be different
        assert result1 == '/dir1/convert/cdds_workflow_a/rose-suite.conf'
        assert result2 == '/dir1/convert/cdds_workflow_b/rose-suite.conf'
        assert result1 != result2

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_uses_workflow_destination_property(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf uses the workflow_destination property."""
        mock_component_dir.return_value = '/base/dir/convert'

        rose_conf = workflow_manager.rose_suite_conf
        workflow_dest = workflow_manager.workflow_destination

        # rose_suite_conf should be workflow_destination + filename
        expected = os.path.join(workflow_dest, 'rose-suite.conf')
        assert rose_conf == expected

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_path_structure(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf has expected path structure."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        # Should contain convert, workflow name, and rose-suite.conf
        assert 'convert' in result
        assert 'cdds_test_workflow' in result
        assert 'rose-suite.conf' in result

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_is_property(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf is a property, not a method."""
        mock_component_dir.return_value = '/proc/dir/convert'

        # Should work without parentheses
        result = workflow_manager.rose_suite_conf

        assert isinstance(result, str)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_property_is_read_only(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf cannot be directly modified."""
        mock_component_dir.return_value = '/proc/dir/convert'

        # Attempting to set it should raise AttributeError
        with pytest.raises(AttributeError):
            workflow_manager.rose_suite_conf = "/some/other/path"

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_uses_os_path_join(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf uses os.path.join for proper path construction."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        # Should use OS-appropriate path separator
        assert os.sep in result

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_with_complex_paths(
        self, mock_component_dir, workflow_manager
    ):
        """Test rose_suite_conf with complex nested paths."""
        mock_component_dir.return_value = '/mnt/storage/projects/cdds/proc/instance1/convert'

        result = workflow_manager.rose_suite_conf

        expected = '/mnt/storage/projects/cdds/proc/instance1/convert/cdds_test_workflow/rose-suite.conf'
        assert result == expected

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_depends_on_request_basename(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test that rose_suite_conf depends on the request's workflow_basename."""
        mock_component_dir.return_value = '/proc/dir/convert'

        # Create two managers with different basenames
        mock_req1 = Mock()
        mock_req1.common.workflow_basename = 'workflow_x'
        wm1 = WorkflowManager(mock_req1, mock_workflow_configuration)

        mock_req2 = Mock()
        mock_req2.common.workflow_basename = 'workflow_y'
        wm2 = WorkflowManager(mock_req2, mock_workflow_configuration)

        # Results should be different
        assert wm1.rose_suite_conf != wm2.rose_suite_conf
        assert 'cdds_workflow_x' in wm1.rose_suite_conf
        assert 'cdds_workflow_y' in wm2.rose_suite_conf

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_independent_of_template_variables(
        self, mock_component_dir, mock_request
    ):
        """Test that rose_suite_conf doesn't depend on template_variables."""
        mock_component_dir.return_value = '/proc/dir/convert'

        mock_config1 = Mock(spec=ConfigureTemplateVariables)
        mock_config1.template_variables = {'var1': 'value1'}
        wm1 = WorkflowManager(mock_request, mock_config1)

        mock_config2 = Mock(spec=ConfigureTemplateVariables)
        mock_config2.template_variables = {'var2': 'value2'}
        wm2 = WorkflowManager(mock_request, mock_config2)

        # Should be the same regardless of template_variables
        assert wm1.rose_suite_conf == wm2.rose_suite_conf

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_filename_is_exact(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf uses exact filename 'rose-suite.conf'."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        # Extract the filename from the path
        filename = os.path.basename(result)
        assert filename == 'rose-suite.conf'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_path_parent_is_workflow_destination(
        self, mock_component_dir, workflow_manager
    ):
        """Test that the parent directory of rose_suite_conf is workflow_destination."""
        mock_component_dir.return_value = '/proc/dir/convert'

        rose_conf = workflow_manager.rose_suite_conf
        workflow_dest = workflow_manager.workflow_destination

        # The parent of rose_suite_conf should be workflow_destination
        parent_dir = os.path.dirname(rose_conf)
        assert parent_dir == workflow_dest

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_with_special_characters_in_basename(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test rose_suite_conf with special characters in workflow basename."""
        mock_component_dir.return_value = '/proc/dir/convert'

        mock_req = Mock()
        mock_req.common.workflow_basename = 'my-workflow_v2.0'
        wm = WorkflowManager(mock_req, mock_workflow_configuration)

        result = wm.rose_suite_conf

        # Should preserve special characters and still append rose-suite.conf
        assert result == '/proc/dir/convert/cdds_my-workflow_v2.0/rose-suite.conf'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_for_multiple_instances(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test that rose_suite_conf returns the same value for instances with same config."""
        mock_component_dir.return_value = '/proc/dir/convert'

        mock_req1 = Mock()
        mock_req1.common.workflow_basename = 'test_workflow'
        wm1 = WorkflowManager(mock_req1, mock_workflow_configuration)

        mock_req2 = Mock()
        mock_req2.common.workflow_basename = 'test_workflow'
        wm2 = WorkflowManager(mock_req2, mock_workflow_configuration)

        # Should be the same since they have the same basename
        assert wm1.rose_suite_conf == wm2.rose_suite_conf

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_path_normalization(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf returns a normalized path."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        # The path should be normalized (no redundant separators)
        normalized = os.path.normpath(result)
        assert result == normalized

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_file_extension(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf has the correct file extension."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        # Should end with .conf extension
        assert result.endswith('.conf')

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_rose_suite_conf_is_file_path_not_directory(
        self, mock_component_dir, workflow_manager
    ):
        """Test that rose_suite_conf represents a file path, not a directory."""
        mock_component_dir.return_value = '/proc/dir/convert'

        result = workflow_manager.rose_suite_conf

        # Should have a file extension (not end with separator)
        assert not result.endswith(os.sep)
        assert '.' in os.path.basename(result)
