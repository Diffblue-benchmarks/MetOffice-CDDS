# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.run_workflow method.
"""
import os
import tempfile
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.exceptions import WorkflowSubmissionError


class TestWorkflowManagerRunWorkflow:
    """Tests for WorkflowManager.run_workflow method."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request with required attributes."""
        mock_req = Mock()
        mock_req.common.workflow_basename = 'test_workflow'
        mock_req.common.simulation = False
        mock_req.conversion.cylc_args = []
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
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_checks_workflow_destination_exists(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow checks if workflow_destination exists."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        # Should not raise exception when directory exists
        workflow_manager.run_workflow()

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_run_workflow_raises_filenotfounderror_when_destination_missing(
        self, mock_component_dir, workflow_manager
    ):
        """Test run_workflow raises FileNotFoundError when workflow_destination doesn't exist."""
        temp_dir = tempfile.mkdtemp()
        mock_component_dir.return_value = temp_dir
        # Don't create the workflow directory

        with pytest.raises(FileNotFoundError):
            workflow_manager.run_workflow()

        # Cleanup
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_run_workflow_filenotfounderror_includes_path(
        self, mock_component_dir, workflow_manager
    ):
        """Test FileNotFoundError message includes the workflow_destination path."""
        temp_dir = tempfile.mkdtemp()
        mock_component_dir.return_value = temp_dir

        with pytest.raises(FileNotFoundError) as exc_info:
            workflow_manager.run_workflow()

        error_message = str(exc_info.value)
        assert 'No directory' in error_message
        assert workflow_manager.workflow_destination in error_message

        # Cleanup
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_calls_run_command(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow calls run_command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        workflow_manager.run_workflow()

        mock_run_command.assert_called_once()

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_passes_cylc_command_to_run_command(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow passes cylc_command to run_command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        workflow_manager.run_workflow()

        call_args = mock_run_command.call_args[0]
        assert call_args[0] == workflow_manager.cylc_command

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_passes_error_message_to_run_command(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow passes error message to run_command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        workflow_manager.run_workflow()

        call_args = mock_run_command.call_args[0]
        assert call_args[1] == "Running workflow failed"

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_passes_exception_type_to_run_command(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow passes WorkflowSubmissionError to run_command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        workflow_manager.run_workflow()

        call_args = mock_run_command.call_args[0]
        assert call_args[2] == WorkflowSubmissionError

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_logs_submission_message(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow logs submitting workflow message."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            # Should log at least 4 times (submitting, command, success, output)
            assert mock_info.call_count >= 4
            # First log should contain submission message
            first_log = mock_info.call_args_list[0][0][0]
            assert 'Submitting workflow located in' in first_log

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_logs_workflow_destination(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow logs the workflow_destination path."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            first_log = mock_info.call_args_list[0][0][0]
            assert workflow_manager.workflow_destination in first_log

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_logs_cylc_command(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow logs the cylc command being used."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            second_log = mock_info.call_args_list[1][0][0]
            assert 'Using cylc command' in second_log

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_logs_success_message(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow logs success message after submission."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            third_log = mock_info.call_args_list[2][0][0]
            assert 'Workflow submitted successfully' in third_log

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_logs_standard_output(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow logs the standard output from run_command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow output here"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            fourth_log = mock_info.call_args_list[3][0][0]
            assert 'Workflow standard output:' in fourth_log
            assert 'Workflow output here' in fourth_log

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_returns_none(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow returns None."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        result = workflow_manager.run_workflow()

        assert result is None

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_logs_before_running_command(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow logs before running the command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir

        call_order = []

        def track_run_command(cmd, msg, exc):
            call_order.append('run_command')
            return "Workflow submitted"

        def track_log(msg):
            call_order.append('log')

        mock_run_command.side_effect = track_run_command

        with patch.object(workflow_manager.logger, 'info', side_effect=track_log):
            workflow_manager.run_workflow()

        # First two logs should happen before run_command
        assert call_order[0] == 'log'
        assert call_order[1] == 'log'
        assert call_order[2] == 'run_command'

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_logs_after_running_command(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow logs after running the command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir

        call_order = []

        def track_run_command(cmd, msg, exc):
            call_order.append('run_command')
            return "Workflow submitted"

        def track_log(msg):
            call_order.append('log')

        mock_run_command.side_effect = track_run_command

        with patch.object(workflow_manager.logger, 'info', side_effect=track_log):
            workflow_manager.run_workflow()

        # Last two logs should happen after run_command
        assert call_order[2] == 'run_command'
        assert call_order[3] == 'log'
        assert call_order[4] == 'log'

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_with_simulation_mode(
        self, mock_run_command, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test run_workflow with simulation mode enabled."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"
        mock_request.common.simulation = True

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        wm.run_workflow()

        # Verify cylc_command includes simulation mode
        call_args = mock_run_command.call_args[0][0]
        assert '--mode=simulation' in call_args

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_with_cylc_args(
        self, mock_run_command, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test run_workflow with additional cylc_args."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"
        mock_request.conversion.cylc_args = ['--verbose', '--debug']

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        wm.run_workflow()

        # Verify cylc_command includes extra args
        call_args = mock_run_command.call_args[0][0]
        assert '--verbose' in call_args
        assert '--debug' in call_args

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_with_empty_output(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow handles empty output from run_command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = ""

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            # Should still log empty output
            fourth_log = mock_info.call_args_list[3][0][0]
            assert 'Workflow standard output:' in fourth_log

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_with_multiline_output(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow handles multiline output from run_command."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Line 1\nLine 2\nLine 3"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            fourth_log = mock_info.call_args_list[3][0][0]
            assert 'Line 1\nLine 2\nLine 3' in fourth_log

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_exception_from_run_command_propagates(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow allows WorkflowSubmissionError from run_command to propagate."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.side_effect = WorkflowSubmissionError("Submission failed")

        with pytest.raises(WorkflowSubmissionError, match="Submission failed"):
            workflow_manager.run_workflow()

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_run_workflow_checks_existence_before_logging(
        self, mock_component_dir, workflow_manager
    ):
        """Test run_workflow checks existence before any logging."""
        temp_dir = tempfile.mkdtemp()
        mock_component_dir.return_value = temp_dir

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            with pytest.raises(FileNotFoundError):
                workflow_manager.run_workflow()

            # No logging should happen when directory doesn't exist
            mock_info.assert_not_called()

        # Cleanup
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_uses_workflow_destination_property(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow uses workflow_destination property."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        workflow_manager.run_workflow()

        # workflow_destination should be in the cylc_command
        call_args = mock_run_command.call_args[0][0]
        assert workflow_manager.workflow_destination in call_args

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_uses_cylc_command_property(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow uses cylc_command property."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        expected_command = workflow_manager.cylc_command
        workflow_manager.run_workflow()

        call_args = mock_run_command.call_args[0][0]
        assert call_args == expected_command

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_log_count(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow logs exactly 4 times on success."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Workflow submitted"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            assert mock_info.call_count == 4

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    @patch('cdds.convert.configure_workflow.workflow_manager.run_command')
    def test_run_workflow_log_message_formats(
        self, mock_run_command, mock_component_dir, workflow_manager
    ):
        """Test run_workflow log messages use correct format."""
        temp_dir = tempfile.mkdtemp()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)
        mock_component_dir.return_value = temp_dir
        mock_run_command.return_value = "Test output"

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.run_workflow()

            logs = [call[0][0] for call in mock_info.call_args_list]

            # Check each log message format
            assert 'Submitting workflow located in' in logs[0]
            assert workflow_manager.workflow_destination in logs[0]

            assert 'Using cylc command' in logs[1]

            assert 'Workflow submitted successfully' == logs[2]

            assert 'Workflow standard output:\n' in logs[3]
            assert 'Test output' in logs[3]

        # Cleanup
        os.rmdir(workflow_dest)
        os.rmdir(temp_dir)
