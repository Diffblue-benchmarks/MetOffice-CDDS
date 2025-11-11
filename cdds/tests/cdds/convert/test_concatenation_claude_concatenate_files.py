# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.concatenation.concatenate_files function.
"""
import os
import pytest
import tempfile
import logging
from unittest.mock import patch, MagicMock

from cdds.convert.concatenation import concatenate_files
from cdds.convert.exceptions import ConcatenationError


class TestConcatenateFiles:
    """Tests for concatenate_files function."""

    def test_concatenate_files_dummy_run_returns_command(self, caplog):
        """Test that dummy_run=True returns the command string without executing."""
        input_files = ["input1.nc", "input2.nc", "input3.nc"]
        output_file = "output.nc"
        candidate_file = "candidate.nc"

        with caplog.at_level(logging.INFO):
            result = concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

        # Verify the command string is returned
        assert isinstance(result, str)
        assert "ncrcat" in result
        assert "input1.nc" in result
        assert "input2.nc" in result
        assert "input3.nc" in result
        assert "-o" in result
        assert "candidate.nc" in result

        # Verify appropriate log message
        assert "Dummy command:" in caplog.text
        assert "ncrcat" in caplog.text

    def test_concatenate_files_dummy_run_single_input_file(self):
        """Test dummy_run with single input file."""
        input_files = ["single_input.nc"]
        output_file = "output.nc"
        candidate_file = "candidate.nc"

        result = concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

        assert isinstance(result, str)
        assert "ncrcat" in result
        assert "single_input.nc" in result
        assert "-o candidate.nc" in result

    def test_concatenate_files_dummy_run_many_input_files(self):
        """Test dummy_run with many input files."""
        input_files = [f"input_{i}.nc" for i in range(20)]
        output_file = "output.nc"
        candidate_file = "candidate.nc"

        result = concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

        assert isinstance(result, str)
        assert "ncrcat" in result
        # Check a few of the input files are in the command
        assert "input_0.nc" in result
        assert "input_10.nc" in result
        assert "input_19.nc" in result

    def test_concatenate_files_dummy_run_with_paths_containing_spaces(self):
        """Test dummy_run with file paths containing spaces."""
        input_files = ["path with spaces/input1.nc", "another path/input2.nc"]
        output_file = "output path/output.nc"
        candidate_file = "candidate path/candidate.nc"

        result = concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

        assert isinstance(result, str)
        assert "path with spaces/input1.nc" in result
        assert "another path/input2.nc" in result
        assert "candidate path/candidate.nc" in result

    def test_concatenate_files_command_includes_ncrcat_flags(self):
        """Test that the command includes expected ncrcat flags."""
        input_files = ["input.nc"]
        output_file = "output.nc"
        candidate_file = "candidate.nc"

        result = concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

        # Verify ncrcat flags are included (from NCRCAT constant)
        assert "-h" in result
        assert "--no_tmp_fl" in result
        assert "--no_cell_methods" in result
        assert "-O" in result

    def test_concatenate_files_command_format_correct(self):
        """Test that the command format is correct (ncrcat flags, then files, then -o output)."""
        input_files = ["input1.nc", "input2.nc"]
        output_file = "output.nc"
        candidate_file = "candidate.nc"

        result = concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

        # Split the command string to check order
        parts = result.split()
        assert parts[0] == "ncrcat"
        # Flags come first
        assert "-h" in parts[:5]
        assert "--no_tmp_fl" in parts[:5]
        # Input files come after flags
        assert "input1.nc" in parts
        assert "input2.nc" in parts
        # -o and candidate file come last
        assert "-o" in parts
        assert parts[-1] == "candidate.nc"

    def test_concatenate_files_dummy_run_does_not_create_files(self):
        """Test that dummy_run does not create any actual files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_files = [os.path.join(tmpdir, "input1.nc")]
            output_file = os.path.join(tmpdir, "output.nc")
            candidate_file = os.path.join(tmpdir, "candidate.nc")

            concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

            # Verify no files were created
            assert not os.path.exists(output_file)
            assert not os.path.exists(candidate_file)

    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_calls_run_command_with_correct_args(self, mock_run_command):
        """Test that run_command is called with correct arguments when dummy_run=False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a fake candidate file that will be renamed
            candidate_file = os.path.join(tmpdir, "candidate.nc")
            with open(candidate_file, 'w') as f:
                f.write("fake netcdf data")

            input_files = ["input1.nc", "input2.nc"]
            output_file = os.path.join(tmpdir, "output.nc")

            result = concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

            # Verify run_command was called
            assert mock_run_command.called
            call_args = mock_run_command.call_args[0]

            # Check the command passed to run_command
            command = call_args[0]
            assert command[0] == "ncrcat"
            assert "input1.nc" in command
            assert "input2.nc" in command
            assert "-o" in command
            assert candidate_file in command

            # Check error message parameter
            assert "Failed to concatenate netCDF data" in call_args[1]

            # Check exception type parameter
            assert call_args[2] == ConcatenationError

    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_renames_candidate_to_output(self, mock_run_command):
        """Test that candidate file is renamed to output file after successful concatenation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            candidate_file = os.path.join(tmpdir, "candidate.nc")
            output_file = os.path.join(tmpdir, "output.nc")
            input_files = ["input1.nc"]

            # Create the candidate file (simulating ncrcat creating it)
            with open(candidate_file, 'w') as f:
                f.write("fake netcdf data")

            # Mock run_command to succeed (no exception)
            mock_run_command.return_value = "stdout"

            concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

            # Verify the file was renamed
            assert os.path.exists(output_file)
            assert not os.path.exists(candidate_file)

            # Verify content was preserved
            with open(output_file, 'r') as f:
                assert f.read() == "fake netcdf data"

    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_raises_concatenation_error_on_failure(self, mock_run_command):
        """Test that ConcatenationError is raised when run_command fails."""
        with tempfile.TemporaryDirectory() as tmpdir:
            candidate_file = os.path.join(tmpdir, "candidate.nc")
            output_file = os.path.join(tmpdir, "output.nc")
            input_files = ["input1.nc"]

            # Mock run_command to raise ConcatenationError
            mock_run_command.side_effect = ConcatenationError("ncrcat failed")

            with pytest.raises(ConcatenationError) as excinfo:
                concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

            assert "ncrcat failed" in str(excinfo.value)

    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_logs_exception_on_failure(self, mock_run_command, caplog):
        """Test that exceptions are logged when concatenation fails."""
        with tempfile.TemporaryDirectory() as tmpdir:
            candidate_file = os.path.join(tmpdir, "candidate.nc")
            output_file = os.path.join(tmpdir, "output.nc")
            input_files = ["input1.nc"]

            # Mock run_command to raise ConcatenationError
            mock_run_command.side_effect = ConcatenationError("ncrcat command failed")

            with caplog.at_level(logging.ERROR):
                with pytest.raises(ConcatenationError):
                    concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

            # Verify exception was logged
            assert "ncrcat command failed" in caplog.text

    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_returns_command_string_on_success(self, mock_run_command):
        """Test that the command string is returned even when execution succeeds."""
        with tempfile.TemporaryDirectory() as tmpdir:
            candidate_file = os.path.join(tmpdir, "candidate.nc")
            output_file = os.path.join(tmpdir, "output.nc")
            input_files = ["input1.nc", "input2.nc"]

            # Create candidate file
            with open(candidate_file, 'w') as f:
                f.write("data")

            mock_run_command.return_value = "stdout"

            result = concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

            # Verify command string is returned
            assert isinstance(result, str)
            assert "ncrcat" in result
            assert "input1.nc" in result
            assert "input2.nc" in result

    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_logs_running_command(self, mock_run_command, caplog):
        """Test that the command being run is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            candidate_file = os.path.join(tmpdir, "candidate.nc")
            output_file = os.path.join(tmpdir, "output.nc")
            input_files = ["input1.nc"]

            # Create candidate file
            with open(candidate_file, 'w') as f:
                f.write("data")

            mock_run_command.return_value = "stdout"

            with caplog.at_level(logging.INFO):
                concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

            # Verify command was logged
            assert "Running command:" in caplog.text
            assert "ncrcat" in caplog.text

    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_uses_os_environ(self, mock_run_command):
        """Test that os.environ is passed to run_command."""
        with tempfile.TemporaryDirectory() as tmpdir:
            candidate_file = os.path.join(tmpdir, "candidate.nc")
            output_file = os.path.join(tmpdir, "output.nc")
            input_files = ["input1.nc"]

            # Create candidate file
            with open(candidate_file, 'w') as f:
                f.write("data")

            mock_run_command.return_value = "stdout"

            concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

            # Check that os.environ was passed as the environment parameter
            call_kwargs = mock_run_command.call_args[1]
            assert 'environment' in call_kwargs
            assert call_kwargs['environment'] == os.environ

    def test_concatenate_files_dummy_run_default_false(self):
        """Test that dummy_run parameter defaults to False (implicit in signature)."""
        # This test verifies the function signature has dummy_run=False as default
        # We can't test actual execution without mocking, but we can verify the signature
        import inspect
        sig = inspect.signature(concatenate_files)
        assert 'dummy_run' in sig.parameters
        assert sig.parameters['dummy_run'].default is False

    def test_concatenate_files_empty_input_files_list_dummy_run(self):
        """Test with empty input files list in dummy_run mode."""
        input_files = []
        output_file = "output.nc"
        candidate_file = "candidate.nc"

        result = concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

        # Should still return a command string, just without input files
        assert isinstance(result, str)
        assert "ncrcat" in result
        assert "-o candidate.nc" in result
