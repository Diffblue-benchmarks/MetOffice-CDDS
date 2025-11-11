# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.spice.submit_spice_job_script function.
"""
import os
import pytest
from unittest.mock import patch, Mock, call
from cdds.common.spice import submit_spice_job_script


class TestSubmitSpiceJobScript:
    """Tests for submit_spice_job_script function."""

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_successful_submission_and_deletion(self, mock_run_command, tmp_path, caplog):
        """Test successful job submission and script deletion."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = "Submitted batch job 12345\n"

        # Execute
        with caplog.at_level('INFO'):
            submit_spice_job_script(str(job_script_path))

        # Verify sbatch command was called correctly
        mock_run_command.assert_called_once_with(['sbatch', str(job_script_path)])

        # Verify file was deleted
        assert not job_script_path.exists()

        # Verify logging
        info_messages = [record.message for record in caplog.records if record.levelname == 'INFO']
        assert any(f'Submitting job script "{job_script_path}"' in msg for msg in info_messages)
        assert any('Output from sbatch command: "Submitted batch job 12345"' in msg for msg in info_messages)
        assert any('Deleting job script' in msg for msg in info_messages)

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_with_output_whitespace(self, mock_run_command, tmp_path, caplog):
        """Test that output whitespace is stripped in logging."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        # Output with leading/trailing whitespace
        mock_run_command.return_value = "\n  Submitted batch job 67890  \n\n"

        # Execute
        with caplog.at_level('INFO'):
            submit_spice_job_script(str(job_script_path))

        # Verify output was stripped in log
        info_messages = [record.message for record in caplog.records if record.levelname == 'INFO']
        assert any('Output from sbatch command: "Submitted batch job 67890"' in msg for msg in info_messages)

        # Verify file was deleted
        assert not job_script_path.exists()

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_file_already_deleted(self, mock_run_command, tmp_path, caplog):
        """Test when file is already deleted (OSError during unlink)."""
        # Setup
        job_script_path = tmp_path / "nonexistent_job.sh"
        # File doesn't exist
        mock_run_command.return_value = "Submitted batch job 11111\n"

        # Execute
        with caplog.at_level('CRITICAL'):
            submit_spice_job_script(str(job_script_path))

        # Verify critical log was written
        critical_messages = [record.message for record in caplog.records if record.levelname == 'CRITICAL']
        assert any('Deleting job script failed' in msg for msg in critical_messages)

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_deletion_fails_permission_error(self, mock_run_command, tmp_path, caplog):
        """Test when file deletion fails due to permissions."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = "Submitted batch job 22222\n"

        # Mock os.unlink to raise OSError
        with patch('cdds.common.spice.os.unlink') as mock_unlink:
            mock_unlink.side_effect = OSError("Permission denied")

            # Execute
            with caplog.at_level('CRITICAL'):
                submit_spice_job_script(str(job_script_path))

        # Verify unlink was attempted
        mock_unlink.assert_called_once_with(str(job_script_path))

        # Verify critical log was written
        critical_messages = [record.message for record in caplog.records if record.levelname == 'CRITICAL']
        assert any('Deleting job script failed' in msg for msg in critical_messages)

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_run_command_exception_propagates(self, mock_run_command, tmp_path):
        """Test that exceptions from run_command propagate."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.side_effect = RuntimeError("sbatch command failed")

        # Execute and verify exception propagates
        with pytest.raises(RuntimeError, match="sbatch command failed"):
            submit_spice_job_script(str(job_script_path))

        # Verify file still exists (deletion not attempted if run_command fails)
        assert job_script_path.exists()

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_with_absolute_path(self, mock_run_command, tmp_path):
        """Test submission with absolute path."""
        # Setup
        job_script_path = tmp_path / "subdir" / "test_job.sh"
        job_script_path.parent.mkdir(parents=True)
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = "Submitted batch job 33333\n"

        # Execute
        submit_spice_job_script(str(job_script_path))

        # Verify correct path was used
        mock_run_command.assert_called_once_with(['sbatch', str(job_script_path)])

        # Verify file was deleted
        assert not job_script_path.exists()

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_with_special_characters_in_path(self, mock_run_command, tmp_path, caplog):
        """Test with special characters in file path."""
        # Setup
        job_script_path = tmp_path / "test-job_v2.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = "Submitted batch job 44444\n"

        # Execute
        with caplog.at_level('INFO'):
            submit_spice_job_script(str(job_script_path))

        # Verify command was called with correct path
        mock_run_command.assert_called_once_with(['sbatch', str(job_script_path)])

        # Verify file was deleted
        assert not job_script_path.exists()

        # Verify path appears in log
        info_messages = [record.message for record in caplog.records if record.levelname == 'INFO']
        assert any(str(job_script_path) in msg for msg in info_messages)

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_logs_in_correct_order(self, mock_run_command, tmp_path, caplog):
        """Test that logging happens in correct order."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = "Submitted batch job 55555\n"

        # Execute
        with caplog.at_level('INFO'):
            submit_spice_job_script(str(job_script_path))

        # Verify log order
        info_messages = [record.message for record in caplog.records if record.levelname == 'INFO']
        assert len(info_messages) == 3

        # Check order
        assert 'Submitting job script' in info_messages[0]
        assert 'Output from sbatch command' in info_messages[1]
        assert 'Deleting job script' in info_messages[2]

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_with_empty_output(self, mock_run_command, tmp_path, caplog):
        """Test handling of empty output from sbatch."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = ""

        # Execute
        with caplog.at_level('INFO'):
            submit_spice_job_script(str(job_script_path))

        # Verify empty output is logged
        info_messages = [record.message for record in caplog.records if record.levelname == 'INFO']
        assert any('Output from sbatch command: ""' in msg for msg in info_messages)

        # Verify file was deleted
        assert not job_script_path.exists()

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_with_multiline_output(self, mock_run_command, tmp_path, caplog):
        """Test handling of multiline output from sbatch."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = "Submitted batch job 66666\nWarning: Some warning\n"

        # Execute
        with caplog.at_level('INFO'):
            submit_spice_job_script(str(job_script_path))

        # Verify multiline output is logged (with strip applied)
        info_messages = [record.message for record in caplog.records if record.levelname == 'INFO']
        assert any('Output from sbatch command: "Submitted batch job 66666\nWarning: Some warning"' in msg
                   for msg in info_messages)

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_different_job_ids(self, mock_run_command, tmp_path):
        """Test multiple submissions with different job IDs."""
        job_ids = [12345, 67890, 11111, 99999]

        for job_id in job_ids:
            # Setup
            job_script_path = tmp_path / f"test_job_{job_id}.sh"
            job_script_path.write_text("#!/bin/bash\necho 'test'")
            mock_run_command.return_value = f"Submitted batch job {job_id}\n"

            # Execute
            submit_spice_job_script(str(job_script_path))

            # Verify file was deleted
            assert not job_script_path.exists()

        # Verify run_command was called correct number of times
        assert mock_run_command.call_count == len(job_ids)

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_command_format(self, mock_run_command, tmp_path):
        """Test that command is formatted as a list with correct structure."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = "Submitted batch job 77777\n"

        # Execute
        submit_spice_job_script(str(job_script_path))

        # Verify command structure
        call_args = mock_run_command.call_args[0][0]
        assert isinstance(call_args, list)
        assert len(call_args) == 2
        assert call_args[0] == 'sbatch'
        assert call_args[1] == str(job_script_path)

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_deletion_with_readonly_file(self, mock_run_command, tmp_path, caplog):
        """Test deletion attempt with read-only file."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        # Make file read-only
        job_script_path.chmod(0o444)
        mock_run_command.return_value = "Submitted batch job 88888\n"

        # Execute
        with caplog.at_level('CRITICAL'):
            submit_spice_job_script(str(job_script_path))

        # The deletion may or may not fail depending on directory permissions
        # If it fails, critical log should be present
        if job_script_path.exists():
            critical_messages = [record.message for record in caplog.records if record.levelname == 'CRITICAL']
            assert any('Deleting job script failed' in msg for msg in critical_messages)

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_with_symlink(self, mock_run_command, tmp_path):
        """Test submission of a symlinked script."""
        # Setup
        real_script = tmp_path / "real_job.sh"
        real_script.write_text("#!/bin/bash\necho 'test'")

        symlink_script = tmp_path / "symlink_job.sh"
        symlink_script.symlink_to(real_script)

        mock_run_command.return_value = "Submitted batch job 99999\n"

        # Execute
        submit_spice_job_script(str(symlink_script))

        # Verify symlink was deleted (not the target)
        assert not symlink_script.exists()
        # Real file should still exist
        assert real_script.exists()

    @patch('cdds.common.spice.run_command')
    def test_submit_spice_job_script_continues_on_deletion_error(self, mock_run_command, tmp_path, caplog):
        """Test that function completes even if deletion fails (doesn't raise)."""
        # Setup
        job_script_path = tmp_path / "test_job.sh"
        job_script_path.write_text("#!/bin/bash\necho 'test'")
        mock_run_command.return_value = "Submitted batch job 10101\n"

        # Mock os.unlink to raise OSError
        with patch('cdds.common.spice.os.unlink') as mock_unlink:
            mock_unlink.side_effect = OSError("Deletion failed")

            # Execute - should not raise exception
            with caplog.at_level('CRITICAL'):
                submit_spice_job_script(str(job_script_path))

        # Verify critical log was written but function completed
        critical_messages = [record.message for record in caplog.records if record.levelname == 'CRITICAL']
        assert any('Deleting job script failed' in msg for msg in critical_messages)
