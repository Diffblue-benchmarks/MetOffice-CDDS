# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch, call
from cdds.common.mass import mass_put
from cdds.common.mass_exception import VariableArchivingError


class TestMassPut:
    """Tests for mass_put function"""

    def test_simulation_mode_without_check_location(self, caplog):
        """Test that simulation mode logs command without checking location"""
        import logging
        caplog.set_level(logging.INFO)

        input_files = ["/path/to/file1.nc", "/path/to/file2.nc"]
        mass_path = "moose:/test/path"

        result = mass_put(input_files, mass_path, simulation=True, check_mass_location=False)

        assert result is None
        assert "simulating mass command: moo put /path/to/file1.nc /path/to/file2.nc moose:/test/path" in caplog.text

    @patch('cdds.common.mass.mass_mkdir')
    def test_simulation_mode_with_check_location(self, mock_mkdir, caplog):
        """Test that simulation mode with check_location calls mass_mkdir in simulation"""
        import logging
        caplog.set_level(logging.INFO)

        input_files = ["/path/to/file1.nc"]
        mass_path = "moose:/test/path"

        result = mass_put(input_files, mass_path, simulation=True, check_mass_location=True)

        assert result is None
        # Should call mass_mkdir with simulation=True, create_parents=True, exist_ok=True
        mock_mkdir.assert_called_once_with(mass_path, create_parents=True, simulation=True, exist_ok=True)
        assert "simulating mass command: moo put /path/to/file1.nc moose:/test/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_put_single_file(self, mock_run_mass_command, caplog):
        """Test successful archiving of a single file"""
        import logging
        caplog.set_level(logging.DEBUG)

        input_files = ["/path/to/file1.nc"]
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "File archived"

        result = mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        assert result is None
        mock_run_mass_command.assert_called_once_with(['moo', 'put', '/path/to/file1.nc', mass_path])
        assert "putting files in mass" in caplog.text
        assert "/path/to/file1.nc" in caplog.text
        assert f"dest:{mass_path}" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_put_multiple_files(self, mock_run_mass_command, caplog):
        """Test successful archiving of multiple files"""
        import logging
        caplog.set_level(logging.DEBUG)

        input_files = ["/path/to/file1.nc", "/path/to/file2.nc", "/path/to/file3.nc"]
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Files archived"

        result = mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        assert result is None
        mock_run_mass_command.assert_called_once_with([
            'moo', 'put', '/path/to/file1.nc', '/path/to/file2.nc', '/path/to/file3.nc', mass_path
        ])

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_mkdir')
    def test_with_check_mass_location_true(self, mock_mkdir, mock_run_mass_command):
        """Test that check_mass_location=True calls mass_mkdir before putting files"""
        input_files = ["/path/to/file1.nc"]
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "File archived"

        result = mass_put(input_files, mass_path, simulation=False, check_mass_location=True)

        assert result is None
        # Should call mass_mkdir first
        mock_mkdir.assert_called_once_with(mass_path, create_parents=True, simulation=False, exist_ok=True)
        # Then call run_mass_command
        mock_run_mass_command.assert_called_once_with(['moo', 'put', '/path/to/file1.nc', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_mkdir')
    def test_with_check_mass_location_false(self, mock_mkdir, mock_run_mass_command):
        """Test that check_mass_location=False does not call mass_mkdir"""
        input_files = ["/path/to/file1.nc"]
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "File archived"

        result = mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        assert result is None
        # Should NOT call mass_mkdir
        mock_mkdir.assert_not_called()
        # Should call run_mass_command
        mock_run_mass_command.assert_called_once()

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_raises_variable_archiving_error(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError raises VariableArchivingError"""
        import logging
        caplog.set_level(logging.CRITICAL)

        input_files = ["/path/to/file1.nc"]
        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo put')

        with pytest.raises(VariableArchivingError):
            mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        assert f"error putting files in MASS {mass_path}" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_raises_variable_archiving_error(self, mock_run_mass_command, caplog):
        """Test that RuntimeError raises VariableArchivingError"""
        import logging
        caplog.set_level(logging.CRITICAL)

        input_files = ["/path/to/file1.nc"]
        mass_path = "moose:/test/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(VariableArchivingError):
            mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        assert error_message in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_command_construction_with_files_and_destination(self, mock_run_mass_command):
        """Test that moo put command is correctly constructed"""
        input_files = ["/file1.nc", "/file2.nc"]
        mass_path = "moose:/dest"
        mock_run_mass_command.return_value = "Success"

        mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        # Verify command structure: ['moo', 'put', file1, file2, ..., destination]
        expected_cmd = ['moo', 'put', '/file1.nc', '/file2.nc', 'moose:/dest']
        mock_run_mass_command.assert_called_once_with(expected_cmd)

    @patch('cdds.common.mass.run_mass_command')
    def test_with_files_containing_spaces(self, mock_run_mass_command):
        """Test with file paths containing spaces"""
        input_files = ["/path/to/file with spaces.nc"]
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Success"

        mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        expected_cmd = ['moo', 'put', '/path/to/file with spaces.nc', mass_path]
        mock_run_mass_command.assert_called_once_with(expected_cmd)

    @patch('cdds.common.mass.run_mass_command')
    def test_empty_file_list(self, mock_run_mass_command):
        """Test with empty file list"""
        input_files = []
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Success"

        mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        # Command should still be called even with empty file list
        expected_cmd = ['moo', 'put', mass_path]
        mock_run_mass_command.assert_called_once_with(expected_cmd)

    @patch('cdds.common.mass.run_mass_command')
    def test_debug_logging_includes_all_files(self, mock_run_mass_command, caplog):
        """Test that debug logging includes all input files"""
        import logging
        caplog.set_level(logging.DEBUG)

        input_files = ["/file1.nc", "/file2.nc", "/file3.nc"]
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Success"

        mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        assert "putting files in mass" in caplog.text
        for file in input_files:
            assert file in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_stdout_is_logged(self, mock_run_mass_command, caplog):
        """Test that stdout from moo put is logged"""
        import logging
        caplog.set_level(logging.DEBUG)

        input_files = ["/file1.nc"]
        mass_path = "moose:/test/path"
        stdout_output = "File successfully archived to MASS"
        mock_run_mass_command.return_value = stdout_output

        mass_put(input_files, mass_path, simulation=False, check_mass_location=False)

        assert "moo put output:" in caplog.text
        assert stdout_output in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_mkdir')
    def test_mkdir_error_propagates(self, mock_mkdir, mock_run_mass_command):
        """Test that errors from mass_mkdir propagate correctly"""
        input_files = ["/file1.nc"]
        mass_path = "moose:/test/path"
        mock_mkdir.side_effect = VariableArchivingError("mkdir failed")

        with pytest.raises(VariableArchivingError) as excinfo:
            mass_put(input_files, mass_path, simulation=False, check_mass_location=True)

        assert "mkdir failed" in str(excinfo.value)
        # run_mass_command should not be called if mkdir fails
        mock_run_mass_command.assert_not_called()

    @patch('cdds.common.mass.run_mass_command')
    def test_with_different_mass_path_formats(self, mock_run_mass_command):
        """Test with different mass path formats"""
        test_cases = [
            "moose:/simple/path",
            "moose:/path/with/many/levels/deep",
            "moose:/path-with-dashes",
            "moose:/path_with_underscores",
        ]

        input_files = ["/file.nc"]
        mock_run_mass_command.return_value = "Success"

        for mass_path in test_cases:
            mass_put(input_files, mass_path, simulation=False, check_mass_location=False)
            # Verify last call used the correct mass_path
            call_args = mock_run_mass_command.call_args[0][0]
            assert call_args[-1] == mass_path

    def test_simulation_mode_with_empty_file_list(self, caplog):
        """Test simulation mode with empty file list"""
        import logging
        caplog.set_level(logging.INFO)

        input_files = []
        mass_path = "moose:/test/path"

        result = mass_put(input_files, mass_path, simulation=True, check_mass_location=False)

        assert result is None
        assert "simulating mass command: moo put moose:/test/path" in caplog.text
