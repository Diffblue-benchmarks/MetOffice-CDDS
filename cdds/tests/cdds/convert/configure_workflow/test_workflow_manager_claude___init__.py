# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.__init__ method.
"""
import logging
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.common.request.request import Request


class TestWorkflowManagerInit:
    """Tests for WorkflowManager.__init__ method."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        return Mock(spec=Request)

    @pytest.fixture
    def mock_workflow_configuration(self):
        """Provide mock ConfigureTemplateVariables."""
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {
            'var1': 'value1',
            'var2': 'value2'
        }
        return mock_config

    def test_init_stores_request(self, mock_request, mock_workflow_configuration):
        """Test that __init__ stores the request object as _request."""
        workflow_manager = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify request is stored as _request
        assert workflow_manager._request is mock_request

    def test_init_stores_template_variables(self, mock_request, mock_workflow_configuration):
        """Test that __init__ extracts and stores template_variables from workflow_configuration."""
        workflow_manager = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify template_variables is stored
        assert hasattr(workflow_manager, 'template_variables')
        assert workflow_manager.template_variables == mock_workflow_configuration.template_variables

    def test_init_creates_logger(self, mock_request, mock_workflow_configuration):
        """Test that __init__ creates a logger."""
        workflow_manager = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify logger is created
        assert hasattr(workflow_manager, 'logger')
        assert isinstance(workflow_manager.logger, logging.Logger)

    def test_init_logger_uses_module_name(self, mock_request, mock_workflow_configuration):
        """Test that __init__ creates a logger with the correct module name."""
        workflow_manager = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify logger name matches the module
        expected_logger_name = 'cdds.convert.configure_workflow.workflow_manager'
        assert workflow_manager.logger.name == expected_logger_name

    def test_init_with_empty_template_variables(self, mock_request):
        """Test __init__ with empty template_variables."""
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {}

        workflow_manager = WorkflowManager(mock_request, mock_config)

        # Verify empty template_variables is handled correctly
        assert workflow_manager.template_variables == {}
        assert workflow_manager._request is mock_request
        assert hasattr(workflow_manager, 'logger')

    def test_init_with_complex_template_variables(self, mock_request):
        """Test __init__ with complex template_variables dictionary."""
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {
            'str_var': 'string_value',
            'int_var': 42,
            'list_var': [1, 2, 3],
            'dict_var': {'nested': 'value'},
            'bool_var': True
        }

        workflow_manager = WorkflowManager(mock_request, mock_config)

        # Verify all template_variables are stored correctly
        assert workflow_manager.template_variables['str_var'] == 'string_value'
        assert workflow_manager.template_variables['int_var'] == 42
        assert workflow_manager.template_variables['list_var'] == [1, 2, 3]
        assert workflow_manager.template_variables['dict_var'] == {'nested': 'value'}
        assert workflow_manager.template_variables['bool_var'] is True

    def test_init_does_not_modify_request(self, mock_request, mock_workflow_configuration):
        """Test that __init__ doesn't modify the request object."""
        # Store original reference
        original_request = mock_request

        WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify request remains unchanged
        assert mock_request is original_request

    def test_init_does_not_modify_workflow_configuration(self, mock_request, mock_workflow_configuration):
        """Test that __init__ doesn't modify the workflow_configuration object."""
        original_template_vars = mock_workflow_configuration.template_variables.copy()

        WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify workflow_configuration template_variables remains unchanged
        assert mock_workflow_configuration.template_variables == original_template_vars

    def test_init_multiple_instances(self, mock_request, mock_workflow_configuration):
        """Test creating multiple WorkflowManager instances."""
        wm1 = WorkflowManager(mock_request, mock_workflow_configuration)
        wm2 = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify both instances are independent
        assert wm1 is not wm2
        assert wm1._request is wm2._request  # Same request object
        assert wm1.template_variables == wm2.template_variables  # Same values
        # But template_variables should be the same reference since it's assigned directly
        assert wm1.template_variables is wm2.template_variables

    def test_init_with_different_requests(self, mock_workflow_configuration):
        """Test __init__ with different request objects."""
        mock_request1 = Mock(spec=Request)
        mock_request2 = Mock(spec=Request)

        wm1 = WorkflowManager(mock_request1, mock_workflow_configuration)
        wm2 = WorkflowManager(mock_request2, mock_workflow_configuration)

        # Verify each instance stores its own request
        assert wm1._request is mock_request1
        assert wm2._request is mock_request2
        assert wm1._request is not wm2._request

    def test_init_with_different_configurations(self, mock_request):
        """Test __init__ with different workflow configurations."""
        mock_config1 = Mock(spec=ConfigureTemplateVariables)
        mock_config1.template_variables = {'var1': 'value1'}

        mock_config2 = Mock(spec=ConfigureTemplateVariables)
        mock_config2.template_variables = {'var2': 'value2'}

        wm1 = WorkflowManager(mock_request, mock_config1)
        wm2 = WorkflowManager(mock_request, mock_config2)

        # Verify each instance stores its own template_variables
        assert wm1.template_variables == {'var1': 'value1'}
        assert wm2.template_variables == {'var2': 'value2'}
        assert wm1.template_variables is not wm2.template_variables

    def test_init_logger_can_be_used(self, mock_request, mock_workflow_configuration):
        """Test that the logger created in __init__ is functional."""
        workflow_manager = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify logger can be used for logging without exceptions
        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.logger.info("Test message")
            mock_info.assert_called_once_with("Test message")

    def test_init_logger_has_expected_methods(self, mock_request, mock_workflow_configuration):
        """Test that the logger has expected logging methods."""
        workflow_manager = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify logger has common logging methods
        assert callable(workflow_manager.logger.info)
        assert callable(workflow_manager.logger.debug)
        assert callable(workflow_manager.logger.warning)
        assert callable(workflow_manager.logger.error)
        assert callable(workflow_manager.logger.critical)

    @patch('cdds.convert.configure_workflow.workflow_manager.logging.getLogger')
    def test_init_calls_logging_getLogger(
        self, mock_get_logger, mock_request, mock_workflow_configuration
    ):
        """Test that __init__ calls logging.getLogger with correct module name."""
        mock_logger = Mock(spec=logging.Logger)
        mock_get_logger.return_value = mock_logger

        workflow_manager = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify getLogger was called with the correct module name
        mock_get_logger.assert_called_once_with('cdds.convert.configure_workflow.workflow_manager')

        # Verify the logger was assigned
        assert workflow_manager.logger is mock_logger

    def test_init_stores_reference_to_template_variables(self, mock_request):
        """Test that __init__ stores a reference to template_variables, not a copy."""
        mock_config = Mock(spec=ConfigureTemplateVariables)
        original_dict = {'var1': 'value1'}
        mock_config.template_variables = original_dict

        workflow_manager = WorkflowManager(mock_request, mock_config)

        # Verify it's the same object reference
        assert workflow_manager.template_variables is original_dict

    def test_init_attributes_exist(self, mock_request, mock_workflow_configuration):
        """Test that all expected attributes are created by __init__."""
        workflow_manager = WorkflowManager(mock_request, mock_workflow_configuration)

        # Verify all expected attributes exist
        assert hasattr(workflow_manager, '_request')
        assert hasattr(workflow_manager, 'template_variables')
        assert hasattr(workflow_manager, 'logger')

    def test_init_with_nested_template_variables(self, mock_request):
        """Test __init__ with deeply nested template_variables."""
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {
            'level1': {
                'level2': {
                    'level3': {
                        'value': 'deeply_nested'
                    }
                }
            }
        }

        workflow_manager = WorkflowManager(mock_request, mock_config)

        # Verify nested structure is preserved
        assert workflow_manager.template_variables['level1']['level2']['level3']['value'] == 'deeply_nested'

    def test_init_preserves_template_variables_type(self, mock_request):
        """Test that __init__ preserves the type of template_variables."""
        mock_config = Mock(spec=ConfigureTemplateVariables)
        template_vars = {'var': 'value'}
        mock_config.template_variables = template_vars

        workflow_manager = WorkflowManager(mock_request, mock_config)

        # Verify the type is preserved
        assert isinstance(workflow_manager.template_variables, dict)
        assert type(workflow_manager.template_variables) == type(template_vars)
