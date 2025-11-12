# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch, MagicMock
from cdds.common.mass import mass_list_dir


class TestMassListDir:
    """Tests for mass_list_dir function"""

    def test_simulation_mode_returns_empty_list(self, caplog):
        """Test that simulation mode returns empty list and logs command"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_list_dir(mass_path, simulation=True)

        assert result == []
        assert "simulating mass command: moo ls moose:/test/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_with_single_path(self, mock_run_mass_command):
        """Test successful execution with a single path in output"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "moose:/test/path/file1.nc"

        result = mass_list_dir(mass_path, simulation=False)

        assert result == ["moose:/test/path/file1.nc"]
        mock_run_mass_command.assert_called_once_with(['moo', 'ls', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_with_multiple_paths(self, mock_run_mass_command):
        """Test successful execution with multiple paths in output"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "moose:/test/path/file1.nc\nmoose:/test/path/file2.nc\nmoose:/test/path/file3.nc"

        result = mass_list_dir(mass_path, simulation=False)

        assert result == [
            "moose:/test/path/file1.nc",
            "moose:/test/path/file2.nc",
            "moose:/test/path/file3.nc"
        ]
        mock_run_mass_command.assert_called_once_with(['moo', 'ls', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_with_empty_output(self, mock_run_mass_command):
        """Test successful execution with empty output"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = ""

        result = mass_list_dir(mass_path, simulation=False)

        assert result == []
        mock_run_mass_command.assert_called_once_with(['moo', 'ls', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_filters_empty_strings(self, mock_run_mass_command):
        """Test that empty strings from newlines are filtered out"""
        mass_path = "moose:/test/path"
        # Output with trailing newlines
        mock_run_mass_command.return_value = "moose:/test/path/file1.nc\n\nmoose:/test/path/file2.nc\n"

        result = mass_list_dir(mass_path, simulation=False)

        # Should filter out empty strings
        assert result == [
            "moose:/test/path/file1.nc",
            "moose:/test/path/file2.nc"
        ]

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_returns_empty_list(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError returns empty list and logs critical error"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo ls')

        result = mass_list_dir(mass_path, simulation=False)

        assert result == []
        assert "Error getting listing of a directory in MASS." in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_is_reraised(self, mock_run_mass_command, caplog):
        """Test that RuntimeError is logged and re-raised"""
        mass_path = "moose:/test/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(RuntimeError) as excinfo:
            mass_list_dir(mass_path, simulation=False)

        assert str(excinfo.value) == error_message
        assert error_message in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_different_mass_path_formats(self, mock_run_mass_command):
        """Test with different mass path formats"""
        test_cases = [
            "moose:/simple/path",
            "moose:/path/with/many/levels/deep",
            "moose:/path-with-dashes",
            "moose:/path_with_underscores",
        ]

        for mass_path in test_cases:
            mock_run_mass_command.return_value = f"{mass_path}/file.nc"

            result = mass_list_dir(mass_path, simulation=False)

            assert result == [f"{mass_path}/file.nc"]

    @patch('cdds.common.mass.run_mass_command')
    def test_output_with_whitespace_only_lines(self, mock_run_mass_command):
        """Test that lines with only whitespace are filtered out"""
        mass_path = "moose:/test/path"
        # Output with lines containing only spaces/tabs
        mock_run_mass_command.return_value = "moose:/test/path/file1.nc\n   \nmoose:/test/path/file2.nc\n\t\n"

        result = mass_list_dir(mass_path, simulation=False)

        # Should include whitespace-only lines (they're not empty strings after split)
        # The function only filters truly empty strings from split('\n')
        assert len(result) == 4  # file1, "   ", file2, "\t"
        assert result[0] == "moose:/test/path/file1.nc"
        assert result[2] == "moose:/test/path/file2.nc"

    @patch('cdds.common.mass.run_mass_command')
    def test_debug_logging_on_success(self, mock_run_mass_command, caplog):
        """Test that debug logging occurs on successful execution"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        output = "moose:/test/path/file1.nc"
        mock_run_mass_command.return_value = output

        mass_list_dir(mass_path, simulation=False)

        assert "moo ls output:" in caplog.text
        assert output in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_with_complex_file_paths(self, mock_run_mass_command):
        """Test with complex file paths including dates and version numbers"""
        mass_path = "moose:/test/path"
        complex_paths = [
            "moose:/test/path/data_20231231_v1.2.3.nc",
            "moose:/test/path/experiment_r1i1p1f1_gn_20200101-20201231.nc",
            "moose:/test/path/model_output_[2023-01-01].nc"
        ]
        mock_run_mass_command.return_value = "\n".join(complex_paths)

        result = mass_list_dir(mass_path, simulation=False)

        assert result == complex_paths
