# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.delete_convert_workflow method.
"""
import os
import tempfile
import shutil
import pytest
from unittest.mock import Mock, patch, PropertyMock

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.common.request.request import Request


class TestWorkflowManagerDeleteConvertWorkflow:
    """Tests for WorkflowManager.delete_convert_workflow method."""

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

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing."""
        temp_directory = tempfile.mkdtemp()
        yield temp_directory
        # Cleanup after test
        if os.path.exists(temp_directory):
            shutil.rmtree(temp_directory)

    @pytest.fixture
    def temp_file(self):
        """Create a temporary file for testing."""
        fd, temp_filepath = tempfile.mkstemp()
        os.close(fd)
        yield temp_filepath
        # Cleanup after test
        if os.path.exists(temp_filepath):
            os.unlink(temp_filepath)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_with_nonexistent_path(self, mock_component_dir, workflow_manager):
        """Test delete_convert_workflow when workflow_destination doesn't exist."""
        mock_component_dir.return_value = '/nonexistent/path/that/does/not/exist'

        # Should not raise any exception
        workflow_manager.delete_convert_workflow()

        # Method should complete without error

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_with_existing_directory(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow successfully deletes an existing directory."""
        # Create the actual workflow destination directory
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)

        mock_component_dir.return_value = temp_dir

        # Verify directory exists before deletion
        assert os.path.exists(workflow_dest)
        assert os.path.isdir(workflow_dest)

        workflow_manager.delete_convert_workflow()

        # Verify directory was deleted
        assert not os.path.exists(workflow_dest)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_with_existing_file(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow successfully deletes an existing file."""
        # Create a file at the workflow destination location
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        with open(workflow_dest, 'w') as f:
            f.write('test content')

        mock_component_dir.return_value = temp_dir

        # Verify file exists before deletion
        assert os.path.exists(workflow_dest)
        assert os.path.isfile(workflow_dest)

        workflow_manager.delete_convert_workflow()

        # Verify file was deleted
        assert not os.path.exists(workflow_dest)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_with_directory_containing_files(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow deletes directory with files inside."""
        # Create workflow destination directory with files inside
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)

        file1 = os.path.join(workflow_dest, 'file1.txt')
        file2 = os.path.join(workflow_dest, 'file2.txt')
        subdir = os.path.join(workflow_dest, 'subdir')
        os.mkdir(subdir)
        file3 = os.path.join(subdir, 'file3.txt')

        with open(file1, 'w') as f:
            f.write('content1')
        with open(file2, 'w') as f:
            f.write('content2')
        with open(file3, 'w') as f:
            f.write('content3')

        mock_component_dir.return_value = temp_dir

        # Verify directory and contents exist
        assert os.path.exists(workflow_dest)
        assert os.path.exists(file1)
        assert os.path.exists(file2)
        assert os.path.exists(subdir)
        assert os.path.exists(file3)

        workflow_manager.delete_convert_workflow()

        # Verify everything was deleted
        assert not os.path.exists(workflow_dest)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_logs_info_when_path_exists(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow logs info message when path exists."""
        # Get the actual workflow destination path
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)

        mock_component_dir.return_value = temp_dir

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.delete_convert_workflow()

            # Verify info was logged
            mock_info.assert_called()
            # Check that the log message mentions workflow_destination
            call_args = mock_info.call_args_list[0][0][0]
            assert workflow_dest in call_args

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_does_not_log_when_path_nonexistent(
        self, mock_component_dir, workflow_manager
    ):
        """Test delete_convert_workflow doesn't log when path doesn't exist."""
        mock_component_dir.return_value = '/nonexistent/path'

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.delete_convert_workflow()

            # Verify info was not logged
            mock_info.assert_not_called()

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_catches_oserror_on_directory(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow catches OSError when deleting directory."""
        # Create the workflow destination directory
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)

        mock_component_dir.return_value = temp_dir

        # Mock shutil.rmtree to raise OSError
        with patch('cdds.convert.configure_workflow.workflow_manager.shutil.rmtree') as mock_rmtree:
            mock_rmtree.side_effect = OSError("Permission denied")

            with patch.object(workflow_manager.logger, 'error') as mock_error:
                with patch.object(workflow_manager.logger, 'info') as mock_info:
                    # Should not raise exception
                    workflow_manager.delete_convert_workflow()

                    # Verify error was logged
                    mock_error.assert_called_once()
                    error_msg = mock_error.call_args[0][0]
                    assert 'Permission denied' in error_msg

                    # Verify "Attempting to continue" was logged
                    assert mock_info.call_count >= 2  # Initial info + continue info
                    continue_logged = any('continue' in str(call).lower() for call in mock_info.call_args_list)
                    assert continue_logged

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_catches_oserror_on_file(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow catches OSError when deleting file."""
        # Create a file at workflow destination
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        with open(workflow_dest, 'w') as f:
            f.write('test')

        mock_component_dir.return_value = temp_dir

        # Mock os.unlink to raise OSError
        with patch('cdds.convert.configure_workflow.workflow_manager.os.unlink') as mock_unlink:
            mock_unlink.side_effect = OSError("Permission denied")

            with patch.object(workflow_manager.logger, 'error') as mock_error:
                with patch.object(workflow_manager.logger, 'info') as mock_info:
                    # Should not raise exception
                    workflow_manager.delete_convert_workflow()

                    # Verify error was logged
                    mock_error.assert_called_once()
                    error_msg = mock_error.call_args[0][0]
                    assert 'Permission denied' in error_msg

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_returns_none(self, mock_component_dir, workflow_manager, temp_dir):
        """Test delete_convert_workflow returns None."""
        mock_component_dir.return_value = temp_dir

        result = workflow_manager.delete_convert_workflow()

        assert result is None

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_uses_shutil_rmtree_for_directory(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow uses shutil.rmtree for directories."""
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)

        mock_component_dir.return_value = temp_dir

        with patch('cdds.convert.configure_workflow.workflow_manager.shutil.rmtree') as mock_rmtree:
            workflow_manager.delete_convert_workflow()

            # Verify rmtree was called with the workflow destination path
            mock_rmtree.assert_called_once_with(workflow_dest)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_uses_os_unlink_for_file(
        self, mock_component_dir, workflow_manager
    ):
        """Test delete_convert_workflow uses os.unlink for files."""
        # Create a temp file that represents the workflow destination
        fd, temp_file = tempfile.mkstemp()
        os.close(fd)

        try:
            # Mock component_directory to return a path where workflow_destination will be a file
            parent_dir = os.path.dirname(temp_file)
            mock_component_dir.return_value = parent_dir

            # Rename the file to match what workflow_name would produce
            workflow_dest = os.path.join(parent_dir, 'cdds_test_workflow')
            os.rename(temp_file, workflow_dest)

            with patch('cdds.convert.configure_workflow.workflow_manager.os.unlink') as mock_unlink:
                workflow_manager.delete_convert_workflow()

                # Verify unlink was called with the file path
                mock_unlink.assert_called_once_with(workflow_dest)
        finally:
            # Cleanup
            if os.path.exists(workflow_dest):
                os.unlink(workflow_dest)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_checks_path_existence(
        self, mock_component_dir, workflow_manager
    ):
        """Test delete_convert_workflow checks if path exists."""
        fake_path = '/fake/path/that/does/not/exist'
        mock_component_dir.return_value = fake_path

        with patch('cdds.convert.configure_workflow.workflow_manager.os.path.exists') as mock_exists:
            mock_exists.return_value = False

            workflow_manager.delete_convert_workflow()

            # Verify exists was called with the workflow destination
            workflow_dest = os.path.join(fake_path, 'cdds_test_workflow')
            mock_exists.assert_called_once_with(workflow_dest)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_checks_if_directory(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow checks if path is a directory."""
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)

        mock_component_dir.return_value = temp_dir

        with patch('cdds.convert.configure_workflow.workflow_manager.os.path.isdir') as mock_isdir:
            mock_isdir.return_value = True

            with patch('cdds.convert.configure_workflow.workflow_manager.shutil.rmtree'):
                workflow_manager.delete_convert_workflow()

                # Verify isdir was called
                mock_isdir.assert_called_once_with(workflow_dest)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_multiple_calls(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow can be called multiple times safely."""
        mock_component_dir.return_value = temp_dir

        # First call should delete the directory
        workflow_manager.delete_convert_workflow()
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        assert not os.path.exists(workflow_dest)

        # Second call should not raise any error (path no longer exists)
        workflow_manager.delete_convert_workflow()

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_error_message_format(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow error message format."""
        # Create workflow destination directory
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)

        mock_component_dir.return_value = temp_dir

        test_error = OSError("Test error message")

        with patch('cdds.convert.configure_workflow.workflow_manager.shutil.rmtree') as mock_rmtree:
            mock_rmtree.side_effect = test_error

            with patch.object(workflow_manager.logger, 'error') as mock_error:
                workflow_manager.delete_convert_workflow()

                # Verify error message contains the error details
                error_call = mock_error.call_args[0][0]
                assert 'Permission denied' in error_call
                assert 'Error:' in error_call

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_continues_after_error(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow continues execution after OSError."""
        mock_component_dir.return_value = temp_dir

        with patch('cdds.convert.configure_workflow.workflow_manager.shutil.rmtree') as mock_rmtree:
            mock_rmtree.side_effect = OSError("Test error")

            # Should not raise exception - method should complete
            try:
                workflow_manager.delete_convert_workflow()
                exception_raised = False
            except OSError:
                exception_raised = True

            assert not exception_raised, "OSError should be caught and not re-raised"

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_delete_convert_workflow_info_message_format(
        self, mock_component_dir, workflow_manager, temp_dir
    ):
        """Test delete_convert_workflow info message format."""
        workflow_dest = os.path.join(temp_dir, 'cdds_test_workflow')
        os.makedirs(workflow_dest)

        mock_component_dir.return_value = temp_dir

        with patch.object(workflow_manager.logger, 'info') as mock_info:
            workflow_manager.delete_convert_workflow()

            # Verify first info call contains expected message
            first_call = mock_info.call_args_list[0][0][0]
            assert 'Found existing files' in first_call
            assert 'Attempting to delete' in first_call
            assert workflow_dest in first_call
