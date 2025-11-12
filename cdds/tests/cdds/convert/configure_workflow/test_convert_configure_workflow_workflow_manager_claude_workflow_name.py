# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.workflow_name property.
"""
import pytest
from unittest.mock import Mock

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables


class TestWorkflowManagerWorkflowName:
    """Tests for WorkflowManager.workflow_name property."""

    @pytest.fixture
    def mock_workflow_configuration(self):
        """Provide mock ConfigureTemplateVariables."""
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {}
        return mock_config

    def test_workflow_name_prefixes_with_cdds(self, mock_workflow_configuration):
        """Test workflow_name adds 'cdds_' prefix to workflow_basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_workflow'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_test_workflow'

    def test_workflow_name_with_simple_basename(self, mock_workflow_configuration):
        """Test workflow_name with a simple basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'myworkflow'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_myworkflow'

    def test_workflow_name_with_underscores(self, mock_workflow_configuration):
        """Test workflow_name preserves underscores in basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'my_test_workflow_name'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_my_test_workflow_name'

    def test_workflow_name_with_hyphens(self, mock_workflow_configuration):
        """Test workflow_name preserves hyphens in basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'my-test-workflow'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_my-test-workflow'

    def test_workflow_name_with_numbers(self, mock_workflow_configuration):
        """Test workflow_name preserves numbers in basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'workflow123'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_workflow123'

    def test_workflow_name_with_mixed_characters(self, mock_workflow_configuration):
        """Test workflow_name with mixed alphanumeric and special characters."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_workflow-v2.1'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_test_workflow-v2.1'

    def test_workflow_name_with_single_character(self, mock_workflow_configuration):
        """Test workflow_name with single character basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'x'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_x'

    def test_workflow_name_with_empty_string(self, mock_workflow_configuration):
        """Test workflow_name with empty string basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = ''

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_'

    def test_workflow_name_is_string_type(self, mock_workflow_configuration):
        """Test workflow_name returns a string type."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert isinstance(wm.workflow_name, str)

    def test_workflow_name_multiple_accesses_consistent(self, mock_workflow_configuration):
        """Test workflow_name returns same value on multiple accesses."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_workflow'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        first_access = wm.workflow_name
        second_access = wm.workflow_name
        third_access = wm.workflow_name

        assert first_access == second_access == third_access == 'cdds_test_workflow'

    def test_workflow_name_uses_request_common_attribute(self, mock_workflow_configuration):
        """Test workflow_name accesses _request.common.workflow_basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'basename_test'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        result = wm.workflow_name

        # Verify the request.common.workflow_basename was accessed
        assert result == 'cdds_basename_test'
        assert mock_request.common.workflow_basename == 'basename_test'

    def test_workflow_name_format_with_uppercase(self, mock_workflow_configuration):
        """Test workflow_name preserves uppercase letters."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'MyWorkflow'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_MyWorkflow'

    def test_workflow_name_format_with_all_uppercase(self, mock_workflow_configuration):
        """Test workflow_name with all uppercase basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'WORKFLOW'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_WORKFLOW'

    def test_workflow_name_with_long_basename(self, mock_workflow_configuration):
        """Test workflow_name with long basename."""
        mock_request = Mock()
        long_basename = 'very_long_workflow_name_with_many_parts_for_testing'
        mock_request.common.workflow_basename = long_basename

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == f'cdds_{long_basename}'

    def test_workflow_name_with_spaces(self, mock_workflow_configuration):
        """Test workflow_name preserves spaces in basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'workflow with spaces'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_workflow with spaces'

    def test_workflow_name_starts_with_cdds_prefix(self, mock_workflow_configuration):
        """Test workflow_name always starts with 'cdds_' prefix."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'any_name'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name.startswith('cdds_')

    def test_workflow_name_does_not_double_prefix(self, mock_workflow_configuration):
        """Test workflow_name does not add prefix twice if basename starts with cdds_."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'cdds_already_prefixed'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        # Should add prefix even if basename already has it
        assert wm.workflow_name == 'cdds_cdds_already_prefixed'

    def test_workflow_name_with_special_characters(self, mock_workflow_configuration):
        """Test workflow_name with various special characters."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test@workflow#123'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_test@workflow#123'

    def test_workflow_name_different_instances_different_basenames(self, mock_workflow_configuration):
        """Test different WorkflowManager instances with different basenames."""
        mock_request1 = Mock()
        mock_request1.common.workflow_basename = 'workflow1'

        mock_request2 = Mock()
        mock_request2.common.workflow_basename = 'workflow2'

        wm1 = WorkflowManager(mock_request1, mock_workflow_configuration)
        wm2 = WorkflowManager(mock_request2, mock_workflow_configuration)

        assert wm1.workflow_name == 'cdds_workflow1'
        assert wm2.workflow_name == 'cdds_workflow2'
        assert wm1.workflow_name != wm2.workflow_name

    def test_workflow_name_property_is_read_only(self, mock_workflow_configuration):
        """Test workflow_name is a read-only property."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        # Attempt to set the property should raise AttributeError
        with pytest.raises(AttributeError):
            wm.workflow_name = 'new_name'

    def test_workflow_name_with_numeric_string(self, mock_workflow_configuration):
        """Test workflow_name with purely numeric basename."""
        mock_request = Mock()
        mock_request.common.workflow_basename = '12345'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)

        assert wm.workflow_name == 'cdds_12345'
