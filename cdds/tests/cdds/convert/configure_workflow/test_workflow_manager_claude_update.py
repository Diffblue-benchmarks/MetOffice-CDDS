# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.update method.
"""
import os
import tempfile
import shutil
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.common.request.request import Request


class TestWorkflowManagerUpdate:
    """Tests for WorkflowManager.update method."""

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
        mock_config.template_variables = {
            'var1': 'value1',
            'var2': 'value2'
        }
        return mock_config

    @pytest.fixture
    def workflow_manager(self, mock_request, mock_workflow_configuration):
        """Provide a WorkflowManager instance for testing."""
        return WorkflowManager(mock_request, mock_workflow_configuration)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_calls_update_suite_conf_file(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update calls update_suite_conf_file with correct parameters."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "changes applied"

        workflow_manager.update()

        # Verify update_suite_conf_file was called
        mock_update_suite.assert_called_once()

    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_update_passes_correct_arguments(
        self, mock_component_dir, mock_update_suite, workflow_manager
    ):
        """Test update passes correct arguments to update_suite_conf_file."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "changes applied"

        workflow_manager.update()

        # Verify correct arguments were passed
        call_args = mock_update_suite.call_args
        # First argument should be rose_suite_conf path
        assert 'rose-suite.conf' in call_args[0][0]
        # Second argument should be section name
        assert call_args[0][1] == "template variables"
        # Third argument should be template_variables
        assert call_args[0][2] == workflow_manager.template_variables
        # raw_value keyword argument should be False
        assert call_args[1]['raw_value'] is False

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_uses_template_variables_section(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update uses 'template variables' as section name."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "changes applied"

        workflow_manager.update()

        # Verify section name
        call_args = mock_update_suite.call_args
        assert call_args[0][1] == "template variables"

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_uses_raw_value_false(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update uses raw_value=False."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "changes applied"

        workflow_manager.update()

        # Verify raw_value parameter
        call_args = mock_update_suite.call_args
        assert call_args[1]['raw_value'] is False

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_logs_success_on_completion(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update logs success message when completed."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "changes applied"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.update()

            # Verify success was logged
            mock_info.assert_called_once()
            log_message = mock_info.call_args[0][0]
            assert 'successful' in log_message.lower()
            assert 'changes applied' in log_message

    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_update_logs_rose_suite_conf_path(
        self, mock_component_dir, mock_update_suite, workflow_manager
    ):
        """Test update logs the rose_suite_conf path."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "changes applied"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.update()

            # Verify rose_suite_conf path is in log message
            log_message = mock_info.call_args[0][0]
            assert 'rose-suite.conf' in log_message

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_catches_exception(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update catches exceptions from update_suite_conf_file."""
        mock_component_dir.return_value = '/test/dir'
        test_exception = Exception("Test error")
        mock_update_suite.side_effect = test_exception

        with patch.object(workflow_manager.logger, 'exception') as mock_exception:
            # Should not raise the exception
            workflow_manager.update()

            # Verify exception was logged
            mock_exception.assert_called_once_with(test_exception)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_does_not_raise_exception(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update does not raise exception even when update_suite_conf_file fails."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.side_effect = Exception("Test error")

        # Should not raise exception
        try:
            workflow_manager.update()
            exception_raised = False
        except Exception:
            exception_raised = True

        assert not exception_raised, "update() should not raise exceptions"

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_does_not_log_success_on_exception(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update does not log success when exception occurs."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.side_effect = Exception("Test error")

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.update()

            # Verify success info was NOT logged
            mock_info.assert_not_called()

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_returns_none(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update returns None."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "changes applied"

        result = workflow_manager.update()

        assert result is None

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_with_empty_template_variables(
        self, mock_update_suite, mock_component_dir, mock_request
    ):
        """Test update with empty template_variables."""
        mock_component_dir.return_value = '/test/dir'
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {}
        wm = WorkflowManager(mock_request, mock_config)

        mock_update_suite.return_value = "no changes"

        wm.update()

        # Should still call update_suite_conf_file with empty dict
        call_args = mock_update_suite.call_args
        assert call_args[0][2] == {}

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_with_complex_template_variables(
        self, mock_update_suite, mock_component_dir, mock_request
    ):
        """Test update with complex template_variables."""
        mock_component_dir.return_value = '/test/dir'
        mock_config = Mock(spec=ConfigureTemplateVariables)
        mock_config.template_variables = {
            'string_var': 'value',
            'int_var': 42,
            'list_var': [1, 2, 3],
            'dict_var': {'nested': 'value'}
        }
        wm = WorkflowManager(mock_request, mock_config)

        mock_update_suite.return_value = "changes applied"

        wm.update()

        # Should pass the complex dict
        call_args = mock_update_suite.call_args
        assert call_args[0][2]['string_var'] == 'value'
        assert call_args[0][2]['int_var'] == 42

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_logs_changes_applied(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update logs the changes_applied return value."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "5 variables updated"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.update()

            log_message = mock_info.call_args[0][0]
            assert '5 variables updated' in log_message

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_catches_value_error(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update catches ValueError from update_suite_conf_file."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.side_effect = ValueError("Invalid value")

        with patch.object(workflow_manager.logger, 'exception') as mock_exception:
            workflow_manager.update()

            # Verify exception was logged
            mock_exception.assert_called_once()

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_catches_io_error(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update catches IOError from update_suite_conf_file."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.side_effect = IOError("File not found")

        with patch.object(workflow_manager.logger, 'exception') as mock_exception:
            workflow_manager.update()

            # Verify exception was logged
            mock_exception.assert_called_once()

    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_update_uses_rose_suite_conf_property(
        self, mock_component_dir, mock_update_suite, workflow_manager
    ):
        """Test update uses the rose_suite_conf property."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "changes applied"

        # Get the expected rose_suite_conf value
        expected_path = workflow_manager.rose_suite_conf

        workflow_manager.update()

        # Verify the correct path was passed
        call_args = mock_update_suite.call_args
        assert call_args[0][0] == expected_path

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_exception_includes_error_details(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update logs the actual exception object."""
        mock_component_dir.return_value = '/test/dir'
        test_error = ValueError("Specific error message")
        mock_update_suite.side_effect = test_error

        with patch.object(workflow_manager.logger, 'exception') as mock_exception:
            workflow_manager.update()

            # Verify the actual exception object was passed to logger
            mock_exception.assert_called_once_with(test_error)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.update_suite_conf_file')
    def test_update_success_message_format(
        self, mock_update_suite, mock_component_dir, workflow_manager
    ):
        """Test update success message format."""
        mock_component_dir.return_value = '/test/dir'
        mock_update_suite.return_value = "test changes"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.update()

            log_message = mock_info.call_args[0][0]
            # Should contain key elements
            assert 'Update to' in log_message
            assert 'successful' in log_message
            assert 'Changes made:' in log_message
            assert 'test changes' in log_message
