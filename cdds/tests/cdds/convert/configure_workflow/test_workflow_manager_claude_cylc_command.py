# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.cylc_command property.
"""
import os
import tempfile
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables


class TestWorkflowManagerCylcCommand:
    """Tests for WorkflowManager.cylc_command property."""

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
    def test_cylc_command_starts_with_cylc_vip(
        self, mock_component_dir, workflow_manager
    ):
        """Test cylc_command starts with 'cylc' and 'vip'."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        assert command[0] == 'cylc'
        assert command[1] == 'vip'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_includes_workflow_destination(
        self, mock_component_dir, workflow_manager
    ):
        """Test cylc_command includes workflow_destination."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        # workflow_destination should be third element
        assert command[2] == workflow_manager.workflow_destination

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_includes_no_run_name_flag(
        self, mock_component_dir, workflow_manager
    ):
        """Test cylc_command includes --no-run-name flag."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        assert '--no-run-name' in command

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_includes_workflow_name_flag(
        self, mock_component_dir, workflow_manager
    ):
        """Test cylc_command includes --workflow-name flag."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        assert '--workflow-name' in command

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_includes_workflow_name_value(
        self, mock_component_dir, workflow_manager
    ):
        """Test cylc_command includes workflow_name after --workflow-name flag."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        workflow_name_index = command.index('--workflow-name')
        assert command[workflow_name_index + 1] == workflow_manager.workflow_name

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_returns_list(
        self, mock_component_dir, workflow_manager
    ):
        """Test cylc_command returns a list."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        assert isinstance(command, list)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_with_simulation_false(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command without simulation mode."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.common.simulation = False

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        assert '--mode=simulation' not in command

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_with_simulation_true(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command includes --mode=simulation when simulation is True."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.common.simulation = True

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        assert '--mode=simulation' in command

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_with_empty_cylc_args(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command with empty cylc_args."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.conversion.cylc_args = []

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        # Should have base command with workflow name
        assert command[0] == 'cylc'
        assert command[1] == 'vip'
        assert '--workflow-name' in command

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_with_single_cylc_arg(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command appends single cylc_arg."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.conversion.cylc_args = ['--verbose']

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        assert '--verbose' in command
        assert command[-1] == '--verbose'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_with_multiple_cylc_args(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command appends multiple cylc_args."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.conversion.cylc_args = ['--verbose', '--debug', '--some-flag']

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        assert '--verbose' in command
        assert '--debug' in command
        assert '--some-flag' in command
        # Should be at the end of command
        assert command[-3:] == ['--verbose', '--debug', '--some-flag']

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_with_cylc_args_with_values(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command with cylc_args that have values."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.conversion.cylc_args = ['--option', 'value', '--another', 'data']

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        assert '--option' in command
        assert 'value' in command
        assert '--another' in command
        assert 'data' in command

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_simulation_and_cylc_args(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command with both simulation mode and cylc_args."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.common.simulation = True
        mock_request.conversion.cylc_args = ['--verbose', '--debug']

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        assert '--mode=simulation' in command
        assert '--verbose' in command
        assert '--debug' in command

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_order_of_elements(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command has correct order of elements."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.common.simulation = False
        mock_request.conversion.cylc_args = ['--extra']

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        # Verify order
        assert command[0] == 'cylc'
        assert command[1] == 'vip'
        # workflow_destination is command[2]
        assert command[3] == '--no-run-name'
        assert command[4] == '--workflow-name'
        # workflow_name is command[5]
        # extra args at the end
        assert command[-1] == '--extra'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_simulation_position(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test --mode=simulation appears before cylc_args."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.common.simulation = True
        mock_request.conversion.cylc_args = ['--extra']

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        simulation_index = command.index('--mode=simulation')
        extra_index = command.index('--extra')

        # simulation should come before extra args
        assert simulation_index < extra_index

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_multiple_accesses_consistent(
        self, mock_component_dir, workflow_manager
    ):
        """Test cylc_command returns consistent value on multiple accesses."""
        mock_component_dir.return_value = '/test/dir'

        command1 = workflow_manager.cylc_command
        command2 = workflow_manager.cylc_command
        command3 = workflow_manager.cylc_command

        assert command1 == command2 == command3

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_different_workflow_basenames(
        self, mock_component_dir, mock_workflow_configuration
    ):
        """Test cylc_command with different workflow basenames."""
        mock_component_dir.return_value = '/test/dir'

        mock_req1 = Mock()
        mock_req1.common.workflow_basename = 'workflow1'
        mock_req1.common.simulation = False
        mock_req1.conversion.cylc_args = []

        mock_req2 = Mock()
        mock_req2.common.workflow_basename = 'workflow2'
        mock_req2.common.simulation = False
        mock_req2.conversion.cylc_args = []

        wm1 = WorkflowManager(mock_req1, mock_workflow_configuration)
        wm2 = WorkflowManager(mock_req2, mock_workflow_configuration)

        command1 = wm1.cylc_command
        command2 = wm2.cylc_command

        # Commands should differ in workflow_name
        assert 'cdds_workflow1' in command1
        assert 'cdds_workflow2' in command2
        assert command1 != command2

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_all_elements_are_strings(
        self, mock_component_dir, workflow_manager
    ):
        """Test all elements in cylc_command are strings."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        for element in command:
            assert isinstance(element, str)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_property_is_read_only(
        self, mock_component_dir, workflow_manager
    ):
        """Test cylc_command is a read-only property."""
        mock_component_dir.return_value = '/test/dir'

        # Attempt to set the property should raise AttributeError
        with pytest.raises(AttributeError):
            workflow_manager.cylc_command = ['new', 'command']

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_minimum_length(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command has minimum expected length."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.conversion.cylc_args = []
        mock_request.common.simulation = False

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        # Minimum: ['cylc', 'vip', workflow_dest, '--no-run-name', '--workflow-name', workflow_name]
        assert len(command) >= 6

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_with_complex_cylc_args(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command with complex cylc_args including paths and special chars."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.conversion.cylc_args = [
            '--set-file', '/path/to/file.conf',
            '--initial-cycle-point=20240101',
            '--final-cycle-point=20241231'
        ]

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        assert '--set-file' in command
        assert '/path/to/file.conf' in command
        assert '--initial-cycle-point=20240101' in command
        assert '--final-cycle-point=20241231' in command

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_uses_workflow_destination_property(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command uses workflow_destination property."""
        test_dir = '/custom/test/dir'
        mock_component_dir.return_value = test_dir

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        expected_destination = wm.workflow_destination
        assert expected_destination in command
        assert expected_destination == os.path.join(test_dir, 'cdds_test_workflow')

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_uses_workflow_name_property(
        self, mock_component_dir, mock_request, mock_workflow_configuration
    ):
        """Test cylc_command uses workflow_name property."""
        mock_component_dir.return_value = '/test/dir'
        mock_request.common.workflow_basename = 'custom_name'

        wm = WorkflowManager(mock_request, mock_workflow_configuration)
        command = wm.cylc_command

        expected_name = wm.workflow_name
        assert expected_name in command
        assert expected_name == 'cdds_custom_name'

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_no_run_name_position(
        self, mock_component_dir, workflow_manager
    ):
        """Test --no-run-name appears after workflow_destination."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        no_run_name_index = command.index('--no-run-name')
        # Should be at index 3 (after cylc, vip, workflow_destination)
        assert no_run_name_index == 3

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_cylc_command_workflow_name_flag_position(
        self, mock_component_dir, workflow_manager
    ):
        """Test --workflow-name flag appears after --no-run-name."""
        mock_component_dir.return_value = '/test/dir'

        command = workflow_manager.cylc_command

        no_run_name_index = command.index('--no-run-name')
        workflow_name_flag_index = command.index('--workflow-name')

        assert workflow_name_flag_index > no_run_name_index
