# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch
from cdds.common.mass import mass_mkdir
from cdds.common.mass_exception import DirAlreadyExistMassError, VariableArchivingError


class TestMassMkdir:
    """Tests for mass_mkdir function"""

    def test_simulation_mode_without_create_parents(self, caplog):
        """Test that simulation mode logs command without -p flag"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_mkdir(mass_path, simulation=True, create_parents=False)

        assert result is None
        assert "simulating mass command: moo mkdir moose:/test/path" in caplog.text

    def test_simulation_mode_with_create_parents(self, caplog):
        """Test that simulation mode logs command with -p flag"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_mkdir(mass_path, simulation=True, create_parents=True)

        assert result is None
        assert "simulating mass command: moo mkdir -p moose:/test/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_directory_creation_without_parents(self, mock_run_mass_command, caplog):
        """Test successful directory creation without -p flag"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Directory created"

        result = mass_mkdir(mass_path, simulation=False, create_parents=False)

        assert result is None
        mock_run_mass_command.assert_called_once_with(['moo', 'mkdir', mass_path])
        assert f"creating directory in mass {mass_path}" in caplog.text
        assert "moo mkdir output:" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_directory_creation_with_parents(self, mock_run_mass_command, caplog):
        """Test successful directory creation with -p flag"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Directory created"

        result = mass_mkdir(mass_path, simulation=False, create_parents=True)

        assert result is None
        mock_run_mass_command.assert_called_once_with(['moo', 'mkdir', '-p', mass_path])
        assert f"creating directory in mass {mass_path}" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_dir_already_exists_error_with_exist_ok_false(self, mock_run_mass_command, caplog):
        """Test that DirAlreadyExistMassError is re-raised when exist_ok=False"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = DirAlreadyExistMassError(['moo', 'mkdir', mass_path])

        with pytest.raises(DirAlreadyExistMassError):
            mass_mkdir(mass_path, simulation=False, create_parents=False, exist_ok=False)

        assert caplog.text  # Should have logged the error message

    @patch('cdds.common.mass.run_mass_command')
    def test_dir_already_exists_error_with_exist_ok_true(self, mock_run_mass_command):
        """Test that DirAlreadyExistMassError is ignored when exist_ok=True"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = DirAlreadyExistMassError(['moo', 'mkdir', mass_path])

        # Should not raise an exception
        result = mass_mkdir(mass_path, simulation=False, create_parents=False, exist_ok=True)

        assert result is None

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_raises_variable_archiving_error(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError raises VariableArchivingError"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo mkdir')

        with pytest.raises(VariableArchivingError):
            mass_mkdir(mass_path, simulation=False, create_parents=False)

        assert f"error creating directory in MASS {mass_path}" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_raises_variable_archiving_error(self, mock_run_mass_command, caplog):
        """Test that RuntimeError raises VariableArchivingError"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(VariableArchivingError):
            mass_mkdir(mass_path, simulation=False, create_parents=False)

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

        mock_run_mass_command.return_value = "Directory created"

        for mass_path in test_cases:
            result = mass_mkdir(mass_path, simulation=False, create_parents=False)
            assert result is None

    @patch('cdds.common.mass.run_mass_command')
    def test_default_exist_ok_is_false(self, mock_run_mass_command):
        """Test that exist_ok defaults to False"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = DirAlreadyExistMassError(['moo', 'mkdir', mass_path])

        # Should raise because exist_ok defaults to False
        with pytest.raises(DirAlreadyExistMassError):
            mass_mkdir(mass_path, simulation=False, create_parents=False)

    @patch('cdds.common.mass.run_mass_command')
    def test_create_parents_false_does_not_add_p_flag(self, mock_run_mass_command):
        """Test that create_parents=False doesn't add -p flag to command"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Directory created"

        mass_mkdir(mass_path, simulation=False, create_parents=False)

        # Verify -p is not in the command
        call_args = mock_run_mass_command.call_args[0][0]
        assert '-p' not in call_args
        assert call_args == ['moo', 'mkdir', mass_path]

    @patch('cdds.common.mass.run_mass_command')
    def test_create_parents_true_adds_p_flag(self, mock_run_mass_command):
        """Test that create_parents=True adds -p flag to command"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Directory created"

        mass_mkdir(mass_path, simulation=False, create_parents=True)

        # Verify -p is in the command
        call_args = mock_run_mass_command.call_args[0][0]
        assert '-p' in call_args
        assert call_args == ['moo', 'mkdir', '-p', mass_path]

    @patch('cdds.common.mass.run_mass_command')
    def test_exist_ok_with_create_parents(self, mock_run_mass_command):
        """Test exist_ok=True with create_parents=True"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = DirAlreadyExistMassError(['moo', 'mkdir', '-p', mass_path])

        # Should not raise
        result = mass_mkdir(mass_path, simulation=False, create_parents=True, exist_ok=True)

        assert result is None
        # Verify command had -p flag
        call_args = mock_run_mass_command.call_args[0][0]
        assert call_args == ['moo', 'mkdir', '-p', mass_path]

    def test_simulation_mode_with_exist_ok_true(self, caplog):
        """Test simulation mode with exist_ok=True (should just log, no error)"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_mkdir(mass_path, simulation=True, create_parents=False, exist_ok=True)

        assert result is None
        assert "simulating mass command: moo mkdir moose:/test/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_empty_stdout_is_handled(self, mock_run_mass_command, caplog):
        """Test that empty stdout is handled correctly"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = ""

        result = mass_mkdir(mass_path, simulation=False, create_parents=False)

        assert result is None
        assert "moo mkdir output:" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_multiline_stdout_is_logged(self, mock_run_mass_command, caplog):
        """Test that multiline stdout is logged correctly"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Line 1\nDirectory created\nLine 3"

        result = mass_mkdir(mass_path, simulation=False, create_parents=False)

        assert result is None
        assert "moo mkdir output:" in caplog.text
        assert "Line 1" in caplog.text
