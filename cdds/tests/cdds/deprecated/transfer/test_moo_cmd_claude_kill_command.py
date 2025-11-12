# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.kill_command function.
"""
import pytest
import logging
from unittest.mock import patch, call, Mock
from cdds.deprecated.transfer import moo_cmd, moo


class TestKillCommand:
    """Tests for the kill_command function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_calls_run_moo_cmd_with_correct_arguments(self, mock_run_moo_cmd):
        """Test kill_command calls run_moo_cmd with correct command and arguments"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = ["Kill command sent"]

        result = moo_cmd.kill_command(command_id)

        mock_run_moo_cmd.assert_called_once_with(
            "kill",
            [command_id],
            logger=None
        )
        assert result == ["Kill command sent"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_with_logger(self, mock_run_moo_cmd):
        """Test kill_command passes logger parameter to run_moo_cmd"""
        command_id = "12345"
        test_logger = logging.getLogger("test_logger")
        mock_run_moo_cmd.return_value = ["Kill command sent"]

        result = moo_cmd.kill_command(command_id, logger=test_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "kill",
            [command_id],
            logger=test_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_with_default_logger_parameter(self, mock_run_moo_cmd):
        """Test kill_command uses default logger=None when not specified"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.kill_command(command_id)

        mock_run_moo_cmd.assert_called_once_with(
            "kill",
            [command_id],
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_returns_output_from_run_moo_cmd(self, mock_run_moo_cmd):
        """Test kill_command returns the output from run_moo_cmd"""
        command_id = "12345"
        expected_output = ["Command killed successfully", "Additional info"]
        mock_run_moo_cmd.return_value = expected_output

        result = moo_cmd.kill_command(command_id)

        assert result == expected_output

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_returns_empty_list(self, mock_run_moo_cmd):
        """Test kill_command returns empty list when no output"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.kill_command(command_id)

        assert result == []
        assert isinstance(result, list)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test kill_command propagates MassError when run_moo_cmd raises it"""
        command_id = "12345"
        mock_run_moo_cmd.side_effect = moo.MassError("Command not found")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.kill_command(command_id)

        assert "Command not found" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_raises_retryable_mass_error_when_run_moo_cmd_fails_retryably(self, mock_run_moo_cmd):
        """Test kill_command propagates RetryableMassError when run_moo_cmd raises it"""
        command_id = "12345"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.kill_command(command_id)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_with_different_command_id_formats(self, mock_run_moo_cmd):
        """Test kill_command works with various command ID formats"""
        test_command_ids = [
            "12345",
            "67890",
            "cmd-12345",
            "command_id_123",
            "CMD-ABCDE",
        ]
        mock_run_moo_cmd.return_value = []

        for command_id in test_command_ids:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.kill_command(command_id)

            call_args = mock_run_moo_cmd.call_args[0][1]
            assert command_id in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple kill_command calls are independent and correctly tracked"""
        cmd1 = "12345"
        cmd2 = "67890"
        cmd3 = "abcde"
        mock_run_moo_cmd.side_effect = [
            ["Killed 12345"],
            ["Killed 67890"],
            ["Killed abcde"]
        ]

        result1 = moo_cmd.kill_command(cmd1)
        result2 = moo_cmd.kill_command(cmd2)
        result3 = moo_cmd.kill_command(cmd3)

        assert mock_run_moo_cmd.call_count == 3
        assert result1 == ["Killed 12345"]
        assert result2 == ["Killed 67890"]
        assert result3 == ["Killed abcde"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_uses_kill_command(self, mock_run_moo_cmd):
        """Test kill_command uses 'kill' command"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = []

        moo_cmd.kill_command(command_id)

        assert mock_run_moo_cmd.call_args[0][0] == "kill"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_passes_single_argument(self, mock_run_moo_cmd):
        """Test kill_command passes command_id as single argument"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = []

        moo_cmd.kill_command(command_id)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == [command_id]
        assert len(call_args) == 1

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_with_mock_logger(self, mock_run_moo_cmd):
        """Test kill_command correctly passes Mock logger object"""
        command_id = "12345"
        mock_logger = Mock(spec=logging.Logger)
        mock_run_moo_cmd.return_value = []

        moo_cmd.kill_command(command_id, logger=mock_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "kill",
            [command_id],
            logger=mock_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_does_not_have_simulation_parameter(self, mock_run_moo_cmd):
        """Test kill_command does not accept simulation parameter"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = []

        # kill_command only takes command_id and logger, no simulation
        moo_cmd.kill_command(command_id)

        # Verify simulation was not passed to run_moo_cmd
        call_kwargs = mock_run_moo_cmd.call_args[1]
        assert 'simulation' not in call_kwargs

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_with_numeric_command_id(self, mock_run_moo_cmd):
        """Test kill_command with numeric command ID"""
        command_id = "999999"
        mock_run_moo_cmd.return_value = ["Command 999999 terminated"]

        result = moo_cmd.kill_command(command_id)

        assert result == ["Command 999999 terminated"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_with_empty_command_id(self, mock_run_moo_cmd):
        """Test kill_command with empty string command ID"""
        command_id = ""
        mock_run_moo_cmd.return_value = []

        moo_cmd.kill_command(command_id)

        mock_run_moo_cmd.assert_called_once_with(
            "kill",
            [""],
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_returns_stdout_as_list(self, mock_run_moo_cmd):
        """Test kill_command returns stdout as list of strings"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = [
            "Attempting to kill command 12345",
            "Command killed successfully"
        ]

        result = moo_cmd.kill_command(command_id)

        assert isinstance(result, list)
        assert all(isinstance(line, str) for line in result)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_does_not_modify_return_value(self, mock_run_moo_cmd):
        """Test kill_command returns output directly without modification"""
        command_id = "12345"
        expected_output = ["line1", "line2", "line3"]
        mock_run_moo_cmd.return_value = expected_output

        result = moo_cmd.kill_command(command_id)

        # Should return exact same object/value
        assert result is expected_output

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_with_command_id_containing_special_characters(self, mock_run_moo_cmd):
        """Test kill_command with command ID containing special characters"""
        command_id = "cmd-123_abc.def"
        mock_run_moo_cmd.return_value = []

        moo_cmd.kill_command(command_id)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == [command_id]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_does_not_pass_additional_flags(self, mock_run_moo_cmd):
        """Test kill_command does not pass any additional flags"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = []

        moo_cmd.kill_command(command_id)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Should only contain command_id, no flags
        assert call_args == [command_id]
        assert len(call_args) == 1

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_logger_parameter_is_optional(self, mock_run_moo_cmd):
        """Test kill_command works without logger parameter (optional)"""
        command_id = "12345"
        mock_run_moo_cmd.return_value = []

        # Should work without logger
        result = moo_cmd.kill_command(command_id)

        assert result is not None

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_with_both_parameters(self, mock_run_moo_cmd):
        """Test kill_command with both command_id and logger specified"""
        command_id = "12345"
        test_logger = logging.getLogger("test_logger")
        mock_run_moo_cmd.return_value = ["Success"]

        result = moo_cmd.kill_command(command_id, logger=test_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "kill",
            [command_id],
            logger=test_logger
        )
        assert result == ["Success"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_docstring_describes_halt_operation(self, mock_run_moo_cmd):
        """Test kill_command function docstring describes it as halt operation"""
        # Verify docstring mentions halt/kill
        assert "halt" in moo_cmd.kill_command.__doc__.lower() or "kill" in moo_cmd.kill_command.__doc__.lower()

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_kill_command_docstring_mentions_return_type(self, mock_run_moo_cmd):
        """Test kill_command function docstring mentions return type as stdout"""
        # Verify docstring mentions stdout or return value
        assert "stdout" in moo_cmd.kill_command.__doc__.lower() or "return" in moo_cmd.kill_command.__doc__.lower()
