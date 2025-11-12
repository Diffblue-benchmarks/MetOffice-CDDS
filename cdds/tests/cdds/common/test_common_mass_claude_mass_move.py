# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch
from cdds.common.mass import mass_move
from cdds.common.mass_exception import VariableArchivingError


class TestMassMove:
    """Tests for mass_move function"""

    def test_simulation_mode_without_check_location(self, caplog):
        """Test that simulation mode logs command without checking location"""
        import logging
        caplog.set_level(logging.INFO)

        src_mass_files = ["moose:/source/file1.nc", "moose:/source/file2.nc"]
        dest_mass_path = "moose:/dest/path"

        result = mass_move(src_mass_files, dest_mass_path, simulation=True, check_mass_location=False)

        assert result is None
        assert "simulating mass command: moo mv moose:/source/file1.nc moose:/source/file2.nc moose:/dest/path" in caplog.text

    @patch('cdds.common.mass.mass_mkdir')
    def test_simulation_mode_with_check_location(self, mock_mkdir, caplog):
        """Test that simulation mode with check_location calls mass_mkdir in simulation"""
        import logging
        caplog.set_level(logging.INFO)

        src_mass_files = ["moose:/source/file1.nc"]
        dest_mass_path = "moose:/dest/path"

        result = mass_move(src_mass_files, dest_mass_path, simulation=True, check_mass_location=True)

        assert result is None
        # Should call mass_mkdir with simulation=True, create_parents=True, exist_ok=True
        mock_mkdir.assert_called_once_with(dest_mass_path, create_parents=True, simulation=True, exist_ok=True)
        assert "simulating mass command: moo mv moose:/source/file1.nc moose:/dest/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_move_single_file(self, mock_run_mass_command, caplog):
        """Test successful moving of a single file"""
        import logging
        caplog.set_level(logging.DEBUG)

        src_mass_files = ["moose:/source/file1.nc"]
        dest_mass_path = "moose:/dest/path"
        mock_run_mass_command.return_value = "File moved"

        result = mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        assert result is None
        mock_run_mass_command.assert_called_once_with(['moo', 'mv', 'moose:/source/file1.nc', dest_mass_path])
        assert "moving files in mass" in caplog.text
        assert "moose:/source/file1.nc" in caplog.text
        assert f"dest:{dest_mass_path}" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_move_multiple_files(self, mock_run_mass_command, caplog):
        """Test successful moving of multiple files"""
        import logging
        caplog.set_level(logging.DEBUG)

        src_mass_files = ["moose:/source/file1.nc", "moose:/source/file2.nc", "moose:/source/file3.nc"]
        dest_mass_path = "moose:/dest/path"
        mock_run_mass_command.return_value = "Files moved"

        result = mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        assert result is None
        mock_run_mass_command.assert_called_once_with([
            'moo', 'mv', 'moose:/source/file1.nc', 'moose:/source/file2.nc', 'moose:/source/file3.nc', dest_mass_path
        ])

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_mkdir')
    def test_with_check_mass_location_true(self, mock_mkdir, mock_run_mass_command):
        """Test that check_mass_location=True calls mass_mkdir before moving files"""
        src_mass_files = ["moose:/source/file1.nc"]
        dest_mass_path = "moose:/dest/path"
        mock_run_mass_command.return_value = "File moved"

        result = mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=True)

        assert result is None
        # Should call mass_mkdir first
        mock_mkdir.assert_called_once_with(dest_mass_path, create_parents=True, simulation=False, exist_ok=True)
        # Then call run_mass_command
        mock_run_mass_command.assert_called_once_with(['moo', 'mv', 'moose:/source/file1.nc', dest_mass_path])

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_mkdir')
    def test_with_check_mass_location_false(self, mock_mkdir, mock_run_mass_command):
        """Test that check_mass_location=False does not call mass_mkdir"""
        src_mass_files = ["moose:/source/file1.nc"]
        dest_mass_path = "moose:/dest/path"
        mock_run_mass_command.return_value = "File moved"

        result = mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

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

        src_mass_files = ["moose:/source/file1.nc"]
        dest_mass_path = "moose:/dest/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo mv')

        with pytest.raises(VariableArchivingError):
            mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        # Note: The error message uses the list representation
        assert "error moving files in MASS" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_raises_variable_archiving_error(self, mock_run_mass_command, caplog):
        """Test that RuntimeError raises VariableArchivingError"""
        import logging
        caplog.set_level(logging.CRITICAL)

        src_mass_files = ["moose:/source/file1.nc"]
        dest_mass_path = "moose:/dest/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(VariableArchivingError):
            mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        assert error_message in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_command_construction_with_files_and_destination(self, mock_run_mass_command):
        """Test that moo mv command is correctly constructed"""
        src_mass_files = ["moose:/src/file1.nc", "moose:/src/file2.nc"]
        dest_mass_path = "moose:/dest"
        mock_run_mass_command.return_value = "Success"

        mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        # Verify command structure: ['moo', 'mv', file1, file2, ..., destination]
        expected_cmd = ['moo', 'mv', 'moose:/src/file1.nc', 'moose:/src/file2.nc', 'moose:/dest']
        mock_run_mass_command.assert_called_once_with(expected_cmd)

    @patch('cdds.common.mass.run_mass_command')
    def test_empty_source_file_list(self, mock_run_mass_command):
        """Test with empty source file list"""
        src_mass_files = []
        dest_mass_path = "moose:/dest/path"
        mock_run_mass_command.return_value = "Success"

        mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        # Command should still be called even with empty file list
        expected_cmd = ['moo', 'mv', dest_mass_path]
        mock_run_mass_command.assert_called_once_with(expected_cmd)

    @patch('cdds.common.mass.run_mass_command')
    def test_debug_logging_includes_all_source_files(self, mock_run_mass_command, caplog):
        """Test that debug logging includes all source files"""
        import logging
        caplog.set_level(logging.DEBUG)

        src_mass_files = ["moose:/src/file1.nc", "moose:/src/file2.nc", "moose:/src/file3.nc"]
        dest_mass_path = "moose:/dest/path"
        mock_run_mass_command.return_value = "Success"

        mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        assert "moving files in mass" in caplog.text
        for file in src_mass_files:
            assert file in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_stdout_is_logged(self, mock_run_mass_command, caplog):
        """Test that stdout from moo mv is logged"""
        import logging
        caplog.set_level(logging.DEBUG)

        src_mass_files = ["moose:/src/file1.nc"]
        dest_mass_path = "moose:/dest/path"
        stdout_output = "File successfully moved in MASS"
        mock_run_mass_command.return_value = stdout_output

        mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        assert "moo mv output:" in caplog.text
        assert stdout_output in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_mkdir')
    def test_mkdir_error_propagates(self, mock_mkdir, mock_run_mass_command):
        """Test that errors from mass_mkdir propagate correctly"""
        src_mass_files = ["moose:/src/file1.nc"]
        dest_mass_path = "moose:/dest/path"
        mock_mkdir.side_effect = VariableArchivingError("mkdir failed")

        with pytest.raises(VariableArchivingError) as excinfo:
            mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=True)

        assert "mkdir failed" in str(excinfo.value)
        # run_mass_command should not be called if mkdir fails
        mock_run_mass_command.assert_not_called()

    @patch('cdds.common.mass.run_mass_command')
    def test_with_different_mass_path_formats(self, mock_run_mass_command):
        """Test with different mass path formats"""
        test_cases = [
            ("moose:/simple/path", "moose:/dest/simple"),
            ("moose:/path/with/many/levels/deep", "moose:/dest/deep"),
            ("moose:/path-with-dashes", "moose:/dest-dashes"),
            ("moose:/path_with_underscores", "moose:/dest_underscores"),
        ]

        mock_run_mass_command.return_value = "Success"

        for src, dest in test_cases:
            mass_move([src], dest, simulation=False, check_mass_location=False)
            # Verify last call used the correct paths
            call_args = mock_run_mass_command.call_args[0][0]
            assert call_args[-1] == dest
            assert src in call_args

    def test_simulation_mode_with_empty_source_list(self, caplog):
        """Test simulation mode with empty source file list"""
        import logging
        caplog.set_level(logging.INFO)

        src_mass_files = []
        dest_mass_path = "moose:/dest/path"

        result = mass_move(src_mass_files, dest_mass_path, simulation=True, check_mass_location=False)

        assert result is None
        assert "simulating mass command: moo mv moose:/dest/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_moving_files_from_different_source_locations(self, mock_run_mass_command):
        """Test moving files from different source locations to single destination"""
        src_mass_files = [
            "moose:/source1/file1.nc",
            "moose:/source2/file2.nc",
            "moose:/source3/file3.nc"
        ]
        dest_mass_path = "moose:/dest/path"
        mock_run_mass_command.return_value = "Success"

        mass_move(src_mass_files, dest_mass_path, simulation=False, check_mass_location=False)

        expected_cmd = ['moo', 'mv', 'moose:/source1/file1.nc', 'moose:/source2/file2.nc',
                        'moose:/source3/file3.nc', dest_mass_path]
        mock_run_mass_command.assert_called_once_with(expected_cmd)
