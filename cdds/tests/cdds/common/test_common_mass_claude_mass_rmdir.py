# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch
from cdds.common.mass import mass_rmdir
from cdds.common.mass_exception import VariableArchivingError


class TestMassRmdir:
    """Tests for mass_rmdir function"""

    def test_simulation_mode_logs_command(self, caplog):
        """Test that simulation mode logs command"""
        import logging
        caplog.set_level(logging.INFO)

        mass_dir = "moose:/test/path"

        result = mass_rmdir(mass_dir, simulation=True)

        assert result is None
        # Note: The code logs the list representation, not a joined string
        assert "simulating mass command: ['moo', 'rmdir', 'moose:/test/path']" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_directory_removal(self, mock_run_mass_command, caplog):
        """Test successful removal of a directory"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_dir = "moose:/test/path"
        mock_run_mass_command.return_value = "Directory removed"

        result = mass_rmdir(mass_dir, simulation=False)

        assert result is None
        mock_run_mass_command.assert_called_once_with(['moo', 'rmdir', mass_dir])
        assert f"deleting directory in mass: {mass_dir}" in caplog.text
        assert "moo rmdir output:" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_raises_variable_archiving_error(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError raises VariableArchivingError"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_dir = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo rmdir')

        with pytest.raises(VariableArchivingError):
            mass_rmdir(mass_dir, simulation=False)

        assert f"error deleting directory in MASS {mass_dir}" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_raises_variable_archiving_error(self, mock_run_mass_command, caplog):
        """Test that RuntimeError raises VariableArchivingError"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_dir = "moose:/test/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(VariableArchivingError):
            mass_rmdir(mass_dir, simulation=False)

        assert error_message in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_with_different_mass_path_formats(self, mock_run_mass_command):
        """Test with different mass path formats"""
        test_cases = [
            "moose:/simple/path",
            "moose:/path/with/many/levels/deep",
            "moose:/path-with-dashes",
            "moose:/path_with_underscores",
        ]

        mock_run_mass_command.return_value = "Success"

        for mass_dir in test_cases:
            result = mass_rmdir(mass_dir, simulation=False)
            assert result is None
            # Verify correct command was called for each path
            assert mock_run_mass_command.call_args[0][0] == ['moo', 'rmdir', mass_dir]

    @patch('cdds.common.mass.run_mass_command')
    def test_empty_stdout_is_handled(self, mock_run_mass_command, caplog):
        """Test that empty stdout is handled correctly"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_dir = "moose:/test/path"
        mock_run_mass_command.return_value = ""

        result = mass_rmdir(mass_dir, simulation=False)

        assert result is None
        assert "moo rmdir output:" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_multiline_stdout_is_logged(self, mock_run_mass_command, caplog):
        """Test that multiline stdout is logged correctly"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_dir = "moose:/test/path"
        mock_run_mass_command.return_value = "Line 1\nDirectory removed\nLine 3"

        result = mass_rmdir(mass_dir, simulation=False)

        assert result is None
        assert "moo rmdir output:" in caplog.text
        assert "Line 1" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_command_construction(self, mock_run_mass_command):
        """Test that moo rmdir command is correctly constructed"""
        mass_dir = "moose:/test/path/to/remove"
        mock_run_mass_command.return_value = "Success"

        mass_rmdir(mass_dir, simulation=False)

        # Verify command structure: ['moo', 'rmdir', directory]
        expected_cmd = ['moo', 'rmdir', mass_dir]
        mock_run_mass_command.assert_called_once_with(expected_cmd)

    @patch('cdds.common.mass.run_mass_command')
    def test_debug_logging_includes_directory_path(self, mock_run_mass_command, caplog):
        """Test that debug logging includes the directory path"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_dir = "moose:/test/path/to/delete"
        mock_run_mass_command.return_value = "Success"

        mass_rmdir(mass_dir, simulation=False)

        assert "deleting directory in mass:" in caplog.text
        assert mass_dir in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_stdout_content_is_logged(self, mock_run_mass_command, caplog):
        """Test that stdout content is logged at debug level"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_dir = "moose:/test/path"
        stdout_output = "Directory successfully removed from MASS"
        mock_run_mass_command.return_value = stdout_output

        mass_rmdir(mass_dir, simulation=False)

        assert "moo rmdir output:" in caplog.text
        assert stdout_output in caplog.text

    def test_simulation_mode_does_not_call_run_command(self, caplog):
        """Test that simulation mode does not actually run the command"""
        import logging
        caplog.set_level(logging.INFO)

        mass_dir = "moose:/test/path"

        # Should not raise any exception even though we're not mocking run_mass_command
        # because simulation mode should return early
        result = mass_rmdir(mass_dir, simulation=True)

        assert result is None

    @patch('cdds.common.mass.run_mass_command')
    def test_nested_directory_path(self, mock_run_mass_command):
        """Test with deeply nested directory path"""
        mass_dir = "moose:/very/deeply/nested/directory/structure/to/remove"
        mock_run_mass_command.return_value = "Success"

        result = mass_rmdir(mass_dir, simulation=False)

        assert result is None
        mock_run_mass_command.assert_called_once_with(['moo', 'rmdir', mass_dir])

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_none_on_success(self, mock_run_mass_command):
        """Test that function returns None on success"""
        mass_dir = "moose:/test/path"
        mock_run_mass_command.return_value = "Success"

        result = mass_rmdir(mass_dir, simulation=False)

        assert result is None

    @patch('cdds.common.mass.run_mass_command')
    def test_with_special_characters_in_path(self, mock_run_mass_command):
        """Test with special characters in directory path"""
        mass_dir = "moose:/test/path-with_special.chars"
        mock_run_mass_command.return_value = "Success"

        result = mass_rmdir(mass_dir, simulation=False)

        assert result is None
        mock_run_mass_command.assert_called_once_with(['moo', 'rmdir', mass_dir])
