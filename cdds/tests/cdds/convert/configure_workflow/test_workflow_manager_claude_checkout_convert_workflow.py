# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.workflow_manager.checkout_convert_workflow method.
"""
import os
import tempfile
import shutil
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.workflow_manager import WorkflowManager
from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.common.request.request import Request


class TestWorkflowManagerCheckoutConvertWorkflow:
    """Tests for WorkflowManager.checkout_convert_workflow method."""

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
    def temp_dest_dir(self):
        """Create a temporary destination directory."""
        temp_directory = tempfile.mkdtemp()
        yield temp_directory
        # Cleanup
        if os.path.exists(temp_directory):
            shutil.rmtree(temp_directory)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_copies_directory(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow successfully copies the workflow directory."""
        mock_component_dir.return_value = temp_dest_dir
        workflow_dest = os.path.join(temp_dest_dir, 'cdds_test_workflow')

        # Use the real workflow_src_directory
        workflow_manager.checkout_convert_workflow()

        # Verify destination was created
        assert os.path.exists(workflow_dest)
        assert os.path.isdir(workflow_dest)

        # Verify some expected files were copied (based on actual workflow structure)
        assert os.path.exists(os.path.join(workflow_dest, 'flow.cylc'))
        assert os.path.exists(os.path.join(workflow_dest, 'rose-suite.conf'))

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_calls_delete_by_default(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow calls delete_convert_workflow by default."""
        mock_component_dir.return_value = temp_dest_dir

        with patch.object(workflow_manager, 'delete_convert_workflow') as mock_delete:
            workflow_manager.checkout_convert_workflow()

            # Verify delete was called
            mock_delete.assert_called_once()

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_with_delete_original_true(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow with delete_original=True."""
        mock_component_dir.return_value = temp_dest_dir

        with patch.object(workflow_manager, 'delete_convert_workflow') as mock_delete:
            workflow_manager.checkout_convert_workflow(delete_original=True)

            # Verify delete was called
            mock_delete.assert_called_once()

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_with_delete_original_false(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow with delete_original=False."""
        mock_component_dir.return_value = temp_dest_dir

        with patch.object(workflow_manager, 'delete_convert_workflow') as mock_delete:
            workflow_manager.checkout_convert_workflow(delete_original=False)

            # Verify delete was NOT called
            mock_delete.assert_not_called()

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_raises_ioerror_if_src_not_directory(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow raises IOError if source is not a directory."""
        mock_component_dir.return_value = temp_dest_dir

        # Mock os.path.isdir to return False
        with patch('cdds.convert.configure_workflow.workflow_manager.os.path.isdir') as mock_isdir:
            mock_isdir.return_value = False

            with pytest.raises(IOError) as exc_info:
                workflow_manager.checkout_convert_workflow()

            assert 'Cannot find conversion workflow at:' in str(exc_info.value)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_logs_error_on_missing_src(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow logs error when source directory is missing."""
        mock_component_dir.return_value = temp_dest_dir

        with patch('cdds.convert.configure_workflow.workflow_manager.os.path.isdir') as mock_isdir:
            mock_isdir.return_value = False

            with patch.object(workflow_manager.logger, 'error') as mock_error:
                with pytest.raises(IOError):
                    workflow_manager.checkout_convert_workflow()

                # Verify error was logged
                mock_error.assert_called_once()
                error_msg = mock_error.call_args[0][0]
                assert 'Cannot find conversion workflow at:' in error_msg

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_uses_shutil_copytree(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow uses shutil.copytree."""
        mock_component_dir.return_value = temp_dest_dir
        workflow_dest = os.path.join(temp_dest_dir, 'cdds_test_workflow')

        with patch('cdds.convert.configure_workflow.workflow_manager.shutil.copytree') as mock_copytree:
            workflow_manager.checkout_convert_workflow()

            # Verify copytree was called
            mock_copytree.assert_called_once()
            # First argument should be workflow_src_directory
            # Second argument should be workflow_dest
            call_args = mock_copytree.call_args[0]
            assert call_args[1] == workflow_dest

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_returns_none(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow returns None."""
        mock_component_dir.return_value = temp_dest_dir

        result = workflow_manager.checkout_convert_workflow()

        assert result is None

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_preserves_file_contents(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow preserves file contents during copy."""
        mock_component_dir.return_value = temp_dest_dir
        workflow_dest = os.path.join(temp_dest_dir, 'cdds_test_workflow')

        workflow_manager.checkout_convert_workflow()

        # Verify that files exist and have content
        rose_suite = os.path.join(workflow_dest, 'rose-suite.conf')
        assert os.path.exists(rose_suite)
        with open(rose_suite, 'r') as f:
            content = f.read()
        # rose-suite.conf should have some content
        assert len(content) > 0
        assert 'template variables' in content or '[' in content

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_checks_src_is_directory(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow checks if source is a directory."""
        mock_component_dir.return_value = temp_dest_dir

        with patch('cdds.convert.configure_workflow.workflow_manager.os.path.isdir') as mock_isdir:
            mock_isdir.return_value = True

            with patch('cdds.convert.configure_workflow.workflow_manager.shutil.copytree'):
                workflow_manager.checkout_convert_workflow()

                # Verify isdir was called with workflow_src_directory
                mock_isdir.assert_called_once()
                call_arg = mock_isdir.call_args[0][0]
                # Should end with 'workflows/conversion'
                assert 'workflows' in call_arg
                assert 'conversion' in call_arg

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_creates_nested_structure(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow creates nested directory structure."""
        mock_component_dir.return_value = temp_dest_dir
        workflow_dest = os.path.join(temp_dest_dir, 'cdds_test_workflow')

        workflow_manager.checkout_convert_workflow()

        # Verify nested structure was created (based on actual workflow structure)
        assert os.path.exists(os.path.join(workflow_dest, 'app'))
        assert os.path.exists(os.path.join(workflow_dest, 'bin'))
        assert os.path.exists(os.path.join(workflow_dest, 'meta'))

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_with_existing_destination_and_delete_true(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow replaces existing destination when delete_original=True."""
        mock_component_dir.return_value = temp_dest_dir
        workflow_dest = os.path.join(temp_dest_dir, 'cdds_test_workflow')

        # Create existing destination with different content
        os.makedirs(workflow_dest)
        old_file = os.path.join(workflow_dest, 'old_file.txt')
        with open(old_file, 'w') as f:
            f.write('old content')

        workflow_manager.checkout_convert_workflow(delete_original=True)

        # Verify old file is gone
        assert not os.path.exists(old_file)

        # Verify new files exist
        assert os.path.exists(os.path.join(workflow_dest, 'flow.cylc'))

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_ioerror_message_format(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow IOError message includes the path."""
        mock_component_dir.return_value = temp_dest_dir

        with patch('cdds.convert.configure_workflow.workflow_manager.os.path.isdir') as mock_isdir:
            mock_isdir.return_value = False

            with pytest.raises(IOError) as exc_info:
                workflow_manager.checkout_convert_workflow()

            error_message = str(exc_info.value)
            assert 'Cannot find conversion workflow at:' in error_message
            # Should contain the workflow_src_directory path
            assert 'workflows' in error_message
            assert 'conversion' in error_message

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_delete_before_copy(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow deletes before copying."""
        mock_component_dir.return_value = temp_dest_dir

        call_order = []

        original_delete = workflow_manager.delete_convert_workflow

        def track_delete():
            call_order.append('delete')
            return original_delete()

        def track_copytree(src, dst):
            call_order.append('copy')
            # Don't actually copy, just track the call

        with patch.object(workflow_manager, 'delete_convert_workflow', side_effect=track_delete):
            with patch('cdds.convert.configure_workflow.workflow_manager.shutil.copytree', side_effect=track_copytree):
                workflow_manager.checkout_convert_workflow(delete_original=True)

                # Verify both were called and in correct order
                assert len(call_order) == 2
                assert call_order == ['delete', 'copy']

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_copies_all_files(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow copies all files from source."""
        mock_component_dir.return_value = temp_dest_dir
        workflow_dest = os.path.join(temp_dest_dir, 'cdds_test_workflow')

        workflow_manager.checkout_convert_workflow()

        # Count files in source
        src_dir = workflow_manager.workflow_src_directory
        src_file_count = sum(len(files) for _, _, files in os.walk(src_dir))

        # Count files in destination
        dest_file_count = sum(len(files) for _, _, files in os.walk(workflow_dest))

        # Should have copied all files
        assert dest_file_count == src_file_count
        assert dest_file_count > 0  # Should have copied something

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_with_delete_false_raises_if_dest_exists(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow with delete_original=False raises if destination exists."""
        mock_component_dir.return_value = temp_dest_dir
        workflow_dest = os.path.join(temp_dest_dir, 'cdds_test_workflow')

        # Create existing destination
        os.makedirs(workflow_dest)

        # copytree should raise FileExistsError when destination exists
        with pytest.raises(FileExistsError):
            workflow_manager.checkout_convert_workflow(delete_original=False)

    @patch('cdds.convert.configure_workflow.workflow_manager.component_directory')
    def test_checkout_convert_workflow_error_message_includes_actual_path(
        self, mock_component_dir, workflow_manager, temp_dest_dir
    ):
        """Test checkout_convert_workflow error message includes actual workflow_src_directory."""
        mock_component_dir.return_value = temp_dest_dir

        # Get the actual workflow_src_directory path
        actual_src = workflow_manager.workflow_src_directory

        with patch('cdds.convert.configure_workflow.workflow_manager.os.path.isdir') as mock_isdir:
            mock_isdir.return_value = False

            with pytest.raises(IOError) as exc_info:
                workflow_manager.checkout_convert_workflow()

            # Error message should contain the actual path
            assert actual_src in str(exc_info.value)
