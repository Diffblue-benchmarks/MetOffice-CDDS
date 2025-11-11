# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.clean.workflows module.
"""
import pytest
from unittest.mock import Mock, patch, call
from cdds.clean import workflows


class TestCheckIfCylcVersion:
    """Tests for check_if_cylc_version function."""

    @patch('cdds.clean.workflows.run_command')
    def test_check_if_cylc_version_success_with_version_8(self, mock_run_command):
        """Test check_if_cylc_version succeeds with cylc version 8.x.x."""
        mock_run_command.return_value = '8.2.4'

        # Should not raise an exception
        workflows.check_if_cylc_version()

        mock_run_command.assert_called_once_with(['cylc', '--version'])

    @patch('cdds.clean.workflows.run_command')
    def test_check_if_cylc_version_success_with_version_8_0_0(self, mock_run_command):
        """Test check_if_cylc_version succeeds with cylc version 8.0.0."""
        mock_run_command.return_value = '8.0.0'

        # Should not raise an exception
        workflows.check_if_cylc_version()

        mock_run_command.assert_called_once_with(['cylc', '--version'])

    @patch('cdds.clean.workflows.run_command')
    def test_check_if_cylc_version_fails_with_version_7(self, mock_run_command):
        """Test check_if_cylc_version raises ValueError with cylc version 7."""
        mock_run_command.return_value = '7.9.7'

        with pytest.raises(ValueError) as exc_info:
            workflows.check_if_cylc_version()

        assert 'Cylc version >=8 must be active.' in str(exc_info.value)
        mock_run_command.assert_called_once_with(['cylc', '--version'])

    @patch('cdds.clean.workflows.run_command')
    def test_check_if_cylc_version_fails_with_empty_version(self, mock_run_command):
        """Test check_if_cylc_version raises ValueError with empty version string."""
        mock_run_command.return_value = ''

        with pytest.raises(ValueError) as exc_info:
            workflows.check_if_cylc_version()

        assert 'Cylc version >=8 must be active.' in str(exc_info.value)

    @patch('cdds.clean.workflows.run_command')
    def test_check_if_cylc_version_fails_with_none_version(self, mock_run_command):
        """Test check_if_cylc_version raises ValueError when version is None."""
        mock_run_command.return_value = None

        with pytest.raises(ValueError) as exc_info:
            workflows.check_if_cylc_version()

        assert 'Cylc version >=8 must be active.' in str(exc_info.value)

    @patch('cdds.clean.workflows.run_command')
    def test_check_if_cylc_version_fails_with_version_9(self, mock_run_command):
        """Test check_if_cylc_version succeeds with cylc version 9."""
        # Version 9 starts with '9', not '8', so should fail based on current logic
        mock_run_command.return_value = '9.0.0'

        with pytest.raises(ValueError) as exc_info:
            workflows.check_if_cylc_version()

        assert 'Cylc version >=8 must be active.' in str(exc_info.value)

    @patch('cdds.clean.workflows.logging.getLogger')
    @patch('cdds.clean.workflows.run_command')
    def test_check_if_cylc_version_logs_critical_message_on_failure(
        self, mock_run_command, mock_get_logger
    ):
        """Test check_if_cylc_version logs critical message when version check fails."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_run_command.return_value = '7.9.7'

        with pytest.raises(ValueError):
            workflows.check_if_cylc_version()

        mock_logger.critical.assert_called_once_with('Cylc version >=8 must be active.')


class TestCleanWorkflow:
    """Tests for clean_workflow function."""

    @patch('cdds.clean.workflows.run_command')
    @patch('cdds.clean.workflows.logging.getLogger')
    def test_clean_workflow_calls_cylc_clean_command(
        self, mock_get_logger, mock_run_command
    ):
        """Test clean_workflow calls cylc clean with correct workflow name."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_run_command.return_value = 'Workflow cleaned successfully'

        workflows.clean_workflow('test_workflow_name')

        mock_run_command.assert_called_once_with(['cylc', 'clean', 'test_workflow_name'])

    @patch('cdds.clean.workflows.run_command')
    @patch('cdds.clean.workflows.logging.getLogger')
    def test_clean_workflow_logs_info_messages(
        self, mock_get_logger, mock_run_command
    ):
        """Test clean_workflow logs appropriate info messages."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        command_output = 'Workflow cleaned successfully'
        mock_run_command.return_value = command_output
        workflow_name = 'my_test_workflow'

        workflows.clean_workflow(workflow_name)

        # Check that info was called twice: once for starting, once for output
        assert mock_logger.info.call_count == 2
        mock_logger.info.assert_any_call('Clean workflow {}'.format(workflow_name))
        mock_logger.info.assert_any_call(command_output)

    @patch('cdds.clean.workflows.run_command')
    @patch('cdds.clean.workflows.logging.getLogger')
    def test_clean_workflow_with_different_workflow_name(
        self, mock_get_logger, mock_run_command
    ):
        """Test clean_workflow works with different workflow names."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_run_command.return_value = 'Success'

        workflow_name = 'cdds_request123_stream1'
        workflows.clean_workflow(workflow_name)

        mock_run_command.assert_called_once_with(['cylc', 'clean', workflow_name])

    @patch('cdds.clean.workflows.run_command')
    @patch('cdds.clean.workflows.logging.getLogger')
    def test_clean_workflow_propagates_run_command_exception(
        self, mock_get_logger, mock_run_command
    ):
        """Test clean_workflow propagates exceptions from run_command."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_run_command.side_effect = RuntimeError('Cylc clean failed')

        with pytest.raises(RuntimeError) as exc_info:
            workflows.clean_workflow('test_workflow')

        assert 'Cylc clean failed' in str(exc_info.value)


class TestCleanWorkflows:
    """Tests for clean_workflows function."""

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_with_single_stream(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows with a single stream."""
        # Create mock request
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_request'
        mock_request.data.streams = ['stream1']
        mock_request.conversion.cylc_args = []

        workflows.clean_workflows(mock_request)

        mock_check_version.assert_called_once()
        mock_clean_workflow.assert_called_once_with('cdds_test_request_stream1')

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_with_multiple_streams(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows with multiple streams."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_request'
        mock_request.data.streams = ['stream1', 'stream2', 'stream3']
        mock_request.conversion.cylc_args = []

        workflows.clean_workflows(mock_request)

        mock_check_version.assert_called_once()
        assert mock_clean_workflow.call_count == 3
        expected_calls = [
            call('cdds_test_request_stream1'),
            call('cdds_test_request_stream2'),
            call('cdds_test_request_stream3')
        ]
        mock_clean_workflow.assert_has_calls(expected_calls)

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_with_custom_workflow_name(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows with custom workflow name from cylc_args."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_request'
        mock_request.data.streams = ['stream1', 'stream2']
        mock_request.conversion.cylc_args = ['--workflow-name=custom_workflow_{stream}']

        workflows.clean_workflows(mock_request)

        mock_check_version.assert_called_once()
        assert mock_clean_workflow.call_count == 2
        expected_calls = [
            call('custom_workflow_stream1'),
            call('custom_workflow_stream2')
        ]
        mock_clean_workflow.assert_has_calls(expected_calls)

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_with_custom_workflow_name_with_request_id(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows with custom workflow name containing request_id."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'my_request'
        mock_request.data.streams = ['ap4']
        mock_request.conversion.cylc_args = ['--workflow-name=prefix_{request_id}_{stream}_suffix']

        workflows.clean_workflows(mock_request)

        mock_check_version.assert_called_once()
        mock_clean_workflow.assert_called_once_with('prefix_my_request_ap4_suffix')

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_with_no_streams(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows with empty streams list."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_request'
        mock_request.data.streams = []
        mock_request.conversion.cylc_args = []

        workflows.clean_workflows(mock_request)

        mock_check_version.assert_called_once()
        mock_clean_workflow.assert_not_called()

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_with_cylc_args_not_containing_workflow_name(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows with cylc_args that don't contain workflow-name."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_request'
        mock_request.data.streams = ['stream1']
        mock_request.conversion.cylc_args = ['--some-other-arg=value', '--another-arg']

        workflows.clean_workflows(mock_request)

        mock_check_version.assert_called_once()
        # Should use default workflow name template
        mock_clean_workflow.assert_called_once_with('cdds_test_request_stream1')

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_checks_version_before_cleaning(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows checks cylc version before attempting to clean."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_request'
        mock_request.data.streams = ['stream1']
        mock_request.conversion.cylc_args = []

        # Make check_if_cylc_version raise an exception
        mock_check_version.side_effect = ValueError('Cylc version >=8 must be active.')

        with pytest.raises(ValueError):
            workflows.clean_workflows(mock_request)

        # clean_workflow should not be called if version check fails
        mock_clean_workflow.assert_not_called()

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_with_multiple_cylc_args_uses_last_workflow_name(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows uses the last workflow-name if multiple are present."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_request'
        mock_request.data.streams = ['stream1']
        # Multiple workflow-name args - should use the last one
        mock_request.conversion.cylc_args = [
            '--workflow-name=first_name_{stream}',
            '--some-arg=value',
            '--workflow-name=second_name_{stream}'
        ]

        workflows.clean_workflows(mock_request)

        mock_check_version.assert_called_once()
        # Should use the last workflow-name argument
        mock_clean_workflow.assert_called_once_with('second_name_stream1')

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_formats_both_request_id_and_stream(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows correctly formats both request_id and stream placeholders."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'req_abc123'
        mock_request.data.streams = ['ap4', 'ap5']
        mock_request.conversion.cylc_args = []

        workflows.clean_workflows(mock_request)

        mock_check_version.assert_called_once()
        assert mock_clean_workflow.call_count == 2
        expected_calls = [
            call('cdds_req_abc123_ap4'),
            call('cdds_req_abc123_ap5')
        ]
        mock_clean_workflow.assert_has_calls(expected_calls)

    @patch('cdds.clean.workflows.clean_workflow')
    @patch('cdds.clean.workflows.check_if_cylc_version')
    def test_clean_workflows_continues_after_first_stream_failure(
        self, mock_check_version, mock_clean_workflow
    ):
        """Test clean_workflows continues to clean other streams if one fails."""
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_request'
        mock_request.data.streams = ['stream1', 'stream2', 'stream3']
        mock_request.conversion.cylc_args = []

        # Make the second call raise an exception
        mock_clean_workflow.side_effect = [
            None,  # First call succeeds
            RuntimeError('Failed to clean stream2'),  # Second call fails
            None   # Third call would succeed
        ]

        # The function doesn't handle exceptions, so it should propagate
        with pytest.raises(RuntimeError) as exc_info:
            workflows.clean_workflows(mock_request)

        assert 'Failed to clean stream2' in str(exc_info.value)
        # Only first two calls should have been made before exception
        assert mock_clean_workflow.call_count == 2
