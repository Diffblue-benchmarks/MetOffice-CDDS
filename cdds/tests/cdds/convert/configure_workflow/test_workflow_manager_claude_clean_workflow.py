# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.clean_workflow method.
"""
import pytest
from unittest.mock import Mock, patch, call

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables


class TestWorkflowManagerCleanWorkflow:
    """Tests for WorkflowManager.clean_workflow method."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request with required attributes."""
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

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_calls_run_command(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow calls run_command."""
        mock_run_command.return_value = "Workflow cleaned"

        workflow_manager.clean_workflow()

        mock_run_command.assert_called_once()

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_uses_cylc_clean_command(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow uses 'cylc clean' command."""
        mock_run_command.return_value = "Workflow cleaned"

        workflow_manager.clean_workflow()

        call_args = mock_run_command.call_args[0][0]
        assert call_args[0] == 'cylc'
        assert call_args[1] == 'clean'

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_uses_workflow_name(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow uses workflow_name in command."""
        mock_run_command.return_value = "Workflow cleaned"

        workflow_manager.clean_workflow()

        call_args = mock_run_command.call_args[0][0]
        assert call_args[2] == workflow_manager.workflow_name
        assert call_args[2] == 'cdds_test_workflow'

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_command_format(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow constructs correct command format."""
        mock_run_command.return_value = "Workflow cleaned"

        workflow_manager.clean_workflow()

        expected_command = ['cylc', 'clean', 'cdds_test_workflow']
        mock_run_command.assert_called_once_with(expected_command)

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_logs_cleaning_action(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow logs the cleaning action."""
        mock_run_command.return_value = "Workflow cleaned"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            # Should log at least once
            assert mock_info.call_count >= 1
            # First log should contain cleaning message
            first_log = mock_info.call_args_list[0][0][0]
            assert 'Cleaning existing workflow' in first_log

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_logs_command(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow logs the cylc command."""
        mock_run_command.return_value = "Workflow cleaned"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            # First log should contain the command
            first_log = mock_info.call_args_list[0][0][0]
            assert 'cylc' in first_log
            assert 'clean' in first_log

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_logs_result(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow logs the result of run_command."""
        mock_run_command.return_value = "Workflow cleaned successfully"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            # Should log twice: before and after
            assert mock_info.call_count == 2
            # Second log should contain the result
            second_log = mock_info.call_args_list[1][0][0]
            assert 'Workflow cleaned successfully' in second_log

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_logs_output_message(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow logs with 'Cylc clean command output' message."""
        mock_run_command.return_value = "Output text"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            second_log = mock_info.call_args_list[1][0][0]
            assert 'Cylc clean command output' in second_log

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_returns_none(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow returns None."""
        mock_run_command.return_value = "Workflow cleaned"

        result = workflow_manager.clean_workflow()

        assert result is None

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_with_different_workflow_names(
        self, mock_run_command, mock_workflow_configuration
    ):
        """Test clean_workflow with different workflow names."""
        mock_run_command.return_value = "Workflow cleaned"

        mock_req1 = Mock()
        mock_req1.common.workflow_basename = 'workflow1'
        wm1 = WorkflowManager(mock_req1, mock_workflow_configuration)

        mock_req2 = Mock()
        mock_req2.common.workflow_basename = 'workflow2'
        wm2 = WorkflowManager(mock_req2, mock_workflow_configuration)

        wm1.clean_workflow()
        wm2.clean_workflow()

        # Check both workflows were cleaned with correct names
        calls = mock_run_command.call_args_list
        assert calls[0][0][0] == ['cylc', 'clean', 'cdds_workflow1']
        assert calls[1][0][0] == ['cylc', 'clean', 'cdds_workflow2']

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_with_empty_result(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow handles empty result from run_command."""
        mock_run_command.return_value = ""

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            # Should still log empty result
            second_log = mock_info.call_args_list[1][0][0]
            assert 'Cylc clean command output' in second_log

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_with_multiline_result(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow handles multiline result from run_command."""
        mock_run_command.return_value = "Line 1\nLine 2\nLine 3"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            second_log = mock_info.call_args_list[1][0][0]
            assert 'Line 1\nLine 2\nLine 3' in second_log

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_command_is_list(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow passes a list to run_command."""
        mock_run_command.return_value = "Workflow cleaned"

        workflow_manager.clean_workflow()

        call_args = mock_run_command.call_args[0][0]
        assert isinstance(call_args, list)

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_command_has_three_elements(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow command has exactly three elements."""
        mock_run_command.return_value = "Workflow cleaned"

        workflow_manager.clean_workflow()

        call_args = mock_run_command.call_args[0][0]
        assert len(call_args) == 3

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_run_command_called_with_single_arg(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow calls run_command with only the command list."""
        mock_run_command.return_value = "Workflow cleaned"

        workflow_manager.clean_workflow()

        # run_command should be called with just the command list (no error message or exception)
        assert len(mock_run_command.call_args[0]) == 1

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_exception_propagates(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow allows exceptions from run_command to propagate."""
        mock_run_command.side_effect = RuntimeError("Cylc clean failed")

        with pytest.raises(RuntimeError, match="Cylc clean failed"):
            workflow_manager.clean_workflow()

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_logs_before_running_command(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow logs before running the command."""
        call_order = []

        def track_run_command(cmd):
            call_order.append('run_command')
            return "Workflow cleaned"

        def track_log(msg):
            call_order.append('log')

        mock_run_command.side_effect = track_run_command

        with patch.object(workflow_manager.logger, 'info', side_effect=track_log):
            workflow_manager.clean_workflow()

        # First log should happen before run_command
        assert call_order[0] == 'log'
        assert call_order[1] == 'run_command'

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_logs_after_running_command(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow logs after running the command."""
        call_order = []

        def track_run_command(cmd):
            call_order.append('run_command')
            return "Workflow cleaned"

        def track_log(msg):
            call_order.append('log')

        mock_run_command.side_effect = track_run_command

        with patch.object(workflow_manager.logger, 'info', side_effect=track_log):
            workflow_manager.clean_workflow()

        # Second log should happen after run_command
        assert 'run_command' in call_order
        assert call_order.index('run_command') < call_order.index('log', call_order.index('run_command') + 1)

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_uses_workflow_name_property(
        self, mock_run_command, mock_request, mock_workflow_configuration
    ):
        """Test clean_workflow uses the workflow_name property."""
        mock_run_command.return_value = "Workflow cleaned"
        mock_request.common.workflow_basename = 'my_custom_workflow'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        wm.clean_workflow()

        expected_name = wm.workflow_name
        call_args = mock_run_command.call_args[0][0]
        assert call_args[2] == expected_name

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_with_special_chars_in_workflow_name(
        self, mock_run_command, mock_request, mock_workflow_configuration
    ):
        """Test clean_workflow with special characters in workflow name."""
        mock_run_command.return_value = "Workflow cleaned"
        mock_request.common.workflow_basename = 'test-workflow_v2.1'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        wm.clean_workflow()

        call_args = mock_run_command.call_args[0][0]
        assert call_args[2] == 'cdds_test-workflow_v2.1'

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_result_includes_stdout(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow logs result that includes stdout."""
        mock_run_command.return_value = "stdout: workflow cleaned\nstderr: none"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            second_log = mock_info.call_args_list[1][0][0]
            assert 'stdout: workflow cleaned' in second_log
            assert 'stderr: none' in second_log

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_log_format_first_message(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow first log message format."""
        mock_run_command.return_value = "Workflow cleaned"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            first_log = mock_info.call_args_list[0][0][0]
            # Should use .format() style with command list
            assert 'Cleaning existing workflow.' in first_log
            assert "['cylc', 'clean', 'cdds_test_workflow']" in first_log

    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_clean_workflow_log_format_second_message(
        self, mock_run_command, workflow_manager
    ):
        """Test clean_workflow second log message format."""
        mock_run_command.return_value = "Test output"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.clean_workflow()

            second_log = mock_info.call_args_list[1][0][0]
            # Should use .format() style with result
            assert 'Cylc clean command output.' in second_log
            assert 'Test output' in second_log
