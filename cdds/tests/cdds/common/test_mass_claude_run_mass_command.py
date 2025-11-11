"""
Tests for cdds.common.mass.run_mass_command function.

The run_mass_command function runs a command using subprocess.Popen and processes
the return code to raise appropriate exceptions based on MASS error codes:
- return_code 0: Success, returns stdout
- return_code 2 with 'TSSC_FILE_DOES_NOT_EXIST' in stderr: raises FileNotExistMassError
- return_code 2: raises MassError with USER_ERROR
- return_code 3: raises MassError with SYSTEM_ERROR
- return_code 4: raises MassError with CLIENT_ERROR
- return_code 5: raises MassError with ACCESS_ERROR
- return_code 10: raises DirAlreadyExistMassError
- other non-zero: raises RuntimeError
"""

import subprocess
from unittest.mock import MagicMock, patch

import pytest

from cdds.common.mass import run_mass_command
from cdds.common.mass_exception import (
    DirAlreadyExistMassError,
    FileNotExistMassError,
    MassError,
    MassFailure,
)


class TestRunMassCommand:
    """Test suite for run_mass_command function."""

    @patch('subprocess.Popen')
    def test_successful_command_returns_stdout(self, mock_popen):
        """Test that successful command (return code 0) returns stdout."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('output data', '')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        result = run_mass_command(['moo', 'ls', 'moose:/path'])

        assert result == 'output data'
        mock_popen.assert_called_once_with(
            ['moo', 'ls', 'moose:/path'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True
        )

    @patch('subprocess.Popen')
    def test_return_code_2_with_file_not_exist_raises_file_not_exist_error(self, mock_popen, caplog):
        """Test that return code 2 with TSSC_FILE_DOES_NOT_EXIST raises FileNotExistMassError."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Error: TSSC_FILE_DOES_NOT_EXIST')
        mock_process.returncode = 2
        mock_popen.return_value = mock_process

        with caplog.at_level('DEBUG'):
            with pytest.raises(FileNotExistMassError):
                run_mass_command(['moo', 'test', 'moose:/nonexistent'])

        assert 'Not Exist Error' in caplog.text

    @patch('subprocess.Popen')
    def test_return_code_2_without_file_not_exist_raises_user_error(self, mock_popen, caplog):
        """Test that return code 2 without TSSC_FILE_DOES_NOT_EXIST raises MassError with USER_ERROR."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Some user error')
        mock_process.returncode = 2
        mock_popen.return_value = mock_process

        with caplog.at_level('CRITICAL'):
            with pytest.raises(MassError) as exc_info:
                run_mass_command(['moo', 'ls', 'moose:/path'])

        assert 'User Error' in str(exc_info.value)
        assert 'User Error' in caplog.text

    @patch('subprocess.Popen')
    def test_return_code_3_raises_system_error(self, mock_popen, caplog):
        """Test that return code 3 raises MassError with SYSTEM_ERROR."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'System outage')
        mock_process.returncode = 3
        mock_popen.return_value = mock_process

        with caplog.at_level('CRITICAL'):
            with pytest.raises(MassError) as exc_info:
                run_mass_command(['moo', 'get', 'moose:/path'])

        assert 'System Error' in str(exc_info.value)
        assert 'System Error' in caplog.text

    @patch('subprocess.Popen')
    def test_return_code_4_raises_client_error(self, mock_popen, caplog):
        """Test that return code 4 raises MassError with CLIENT_ERROR."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Client system error')
        mock_process.returncode = 4
        mock_popen.return_value = mock_process

        with caplog.at_level('CRITICAL'):
            with pytest.raises(MassError) as exc_info:
                run_mass_command(['moo', 'put', 'file.nc', 'moose:/path'])

        assert 'Client System Error' in str(exc_info.value)
        assert 'Client System Error' in caplog.text

    @patch('subprocess.Popen')
    def test_return_code_5_raises_access_error(self, mock_popen, caplog):
        """Test that return code 5 raises MassError with ACCESS_ERROR."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Access denied')
        mock_process.returncode = 5
        mock_popen.return_value = mock_process

        with caplog.at_level('CRITICAL'):
            with pytest.raises(MassError) as exc_info:
                run_mass_command(['moo', 'rm', 'moose:/path'])

        assert 'General Access Error' in str(exc_info.value)
        assert 'General Access Error' in caplog.text

    @patch('subprocess.Popen')
    def test_return_code_10_raises_dir_already_exist_error(self, mock_popen, caplog):
        """Test that return code 10 raises DirAlreadyExistMassError."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Directory already exists')
        mock_process.returncode = 10
        mock_popen.return_value = mock_process

        with caplog.at_level('DEBUG'):
            with pytest.raises(DirAlreadyExistMassError):
                run_mass_command(['moo', 'mkdir', 'moose:/existing'])

        assert 'Directory Already Exist Error' in caplog.text

    @patch('subprocess.Popen')
    def test_other_non_zero_return_code_raises_runtime_error(self, mock_popen):
        """Test that other non-zero return codes raise RuntimeError."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Unknown error')
        mock_process.returncode = 7
        mock_popen.return_value = mock_process

        with pytest.raises(RuntimeError, match='Problem running command'):
            run_mass_command(['moo', 'ls', 'moose:/path'])

    @patch('subprocess.Popen')
    def test_runtime_error_includes_return_code_and_stderr(self, mock_popen):
        """Test that RuntimeError message includes return code and stderr."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Specific error message')
        mock_process.returncode = 99
        mock_popen.return_value = mock_process

        with pytest.raises(RuntimeError) as exc_info:
            run_mass_command(['moo', 'test', 'moose:/path'])

        error_msg = str(exc_info.value)
        assert 'return code: 99' in error_msg
        assert 'Specific error message' in error_msg
        assert 'moo test moose:/path' in error_msg

    @patch('subprocess.Popen')
    def test_successful_command_with_multiline_stdout(self, mock_popen):
        """Test successful command with multiline output."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('line1\nline2\nline3', '')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        result = run_mass_command(['moo', 'ls', '-l', 'moose:/path'])

        assert result == 'line1\nline2\nline3'

    @patch('subprocess.Popen')
    def test_successful_command_with_empty_stdout(self, mock_popen):
        """Test successful command with empty stdout."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', '')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        result = run_mass_command(['moo', 'si'])

        assert result == ''

    @patch('subprocess.Popen')
    def test_command_with_multiple_arguments(self, mock_popen):
        """Test command with multiple arguments."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('success', '')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        result = run_mass_command(['moo', 'put', 'file1.nc', 'file2.nc', 'moose:/destination'])

        assert result == 'success'
        call_args = mock_popen.call_args[0][0]
        assert call_args == ['moo', 'put', 'file1.nc', 'file2.nc', 'moose:/destination']

    @patch('subprocess.Popen')
    def test_popen_called_with_universal_newlines(self, mock_popen):
        """Test that Popen is called with universal_newlines=True."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('output', '')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        run_mass_command(['moo', 'ls', 'moose:/path'])

        call_kwargs = mock_popen.call_args[1]
        assert call_kwargs['universal_newlines'] is True

    @patch('subprocess.Popen')
    def test_popen_called_with_pipe_for_stdout_and_stderr(self, mock_popen):
        """Test that Popen is called with PIPE for stdout and stderr."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('output', '')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        run_mass_command(['moo', 'test', 'moose:/path'])

        call_kwargs = mock_popen.call_args[1]
        assert call_kwargs['stdout'] == subprocess.PIPE
        assert call_kwargs['stderr'] == subprocess.PIPE

    @patch('subprocess.Popen')
    def test_file_not_exist_error_checks_stderr_contains_keyword(self, mock_popen):
        """Test that FileNotExistMassError requires TSSC_FILE_DOES_NOT_EXIST in stderr."""
        mock_process = MagicMock()
        # This should raise FileNotExistMassError
        mock_process.communicate.return_value = ('', 'prefix TSSC_FILE_DOES_NOT_EXIST suffix')
        mock_process.returncode = 2
        mock_popen.return_value = mock_process

        with pytest.raises(FileNotExistMassError):
            run_mass_command(['moo', 'test', 'moose:/path'])

    @patch('subprocess.Popen')
    def test_user_error_when_tssc_keyword_not_in_stderr(self, mock_popen):
        """Test that MassError with USER_ERROR is raised when TSSC keyword not in stderr."""
        mock_process = MagicMock()
        # Should raise MassError with USER_ERROR, not FileNotExistMassError
        mock_process.communicate.return_value = ('', 'some error without keyword')
        mock_process.returncode = 2
        mock_popen.return_value = mock_process

        with pytest.raises(MassError) as exc_info:
            run_mass_command(['moo', 'ls', 'moose:/path'])

        assert not isinstance(exc_info.value, FileNotExistMassError)
        assert 'User Error' in str(exc_info.value)

    @patch('subprocess.Popen')
    def test_error_messages_include_command_string(self, mock_popen):
        """Test that error messages include the command string."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'error output')
        mock_process.returncode = 3
        mock_popen.return_value = mock_process

        with pytest.raises(MassError) as exc_info:
            run_mass_command(['moo', 'get', 'moose:/source', 'destination'])

        error_msg = str(exc_info.value)
        assert 'moo get moose:/source destination' in error_msg

    @patch('subprocess.Popen')
    def test_error_messages_log_stderr(self, mock_popen, caplog):
        """Test that stderr content is logged when errors occur."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'detailed error information')
        mock_process.returncode = 4
        mock_popen.return_value = mock_process

        with caplog.at_level('CRITICAL'):
            with pytest.raises(MassError):
                run_mass_command(['moo', 'put', 'file.nc', 'moose:/path'])

        # stderr is included in the log message, not the exception message
        assert 'detailed error information' in caplog.text

    @patch('subprocess.Popen')
    def test_successful_command_with_stderr_but_zero_return_code(self, mock_popen):
        """Test that stderr content doesn't affect success if return code is 0."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('output', 'warning message')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        result = run_mass_command(['moo', 'ls', 'moose:/path'])

        assert result == 'output'

    @patch('subprocess.Popen')
    def test_return_code_1_raises_runtime_error(self, mock_popen):
        """Test that return code 1 raises RuntimeError (not a special MASS error code)."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'general error')
        mock_process.returncode = 1
        mock_popen.return_value = mock_process

        with pytest.raises(RuntimeError, match='return code: 1'):
            run_mass_command(['moo', 'invalid'])

    @patch('subprocess.Popen')
    def test_negative_return_code_raises_runtime_error(self, mock_popen):
        """Test that negative return code raises RuntimeError."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'signal error')
        mock_process.returncode = -9
        mock_popen.return_value = mock_process

        with pytest.raises(RuntimeError, match='return code: -9'):
            run_mass_command(['moo', 'ls', 'moose:/path'])

    @patch('subprocess.Popen')
    def test_command_list_is_passed_directly_to_popen(self, mock_popen):
        """Test that command list is passed directly to Popen without modification."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', '')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        command = ['moo', 'ls', '-l', 'moose:/path/with spaces']
        run_mass_command(command)

        # First argument to Popen should be the exact command list
        assert mock_popen.call_args[0][0] == command

    @patch('subprocess.Popen')
    def test_stdout_returned_preserves_whitespace(self, mock_popen):
        """Test that stdout preserves leading/trailing whitespace."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('  output with spaces  \n', '')
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        result = run_mass_command(['moo', 'ls', 'moose:/path'])

        assert result == '  output with spaces  \n'

    @patch('subprocess.Popen')
    def test_file_not_exist_error_command_attribute(self, mock_popen):
        """Test that FileNotExistMassError includes command in exception."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Error: TSSC_FILE_DOES_NOT_EXIST')
        mock_process.returncode = 2
        mock_popen.return_value = mock_process

        command = ['moo', 'test', 'moose:/nonexistent']
        with pytest.raises(FileNotExistMassError) as exc_info:
            run_mass_command(command)

        # Check that command is mentioned in the error message
        error_msg = str(exc_info.value)
        assert 'moo test moose:/nonexistent' in error_msg

    @patch('subprocess.Popen')
    def test_dir_already_exist_error_command_attribute(self, mock_popen):
        """Test that DirAlreadyExistMassError includes command in exception."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('', 'Directory exists')
        mock_process.returncode = 10
        mock_popen.return_value = mock_process

        command = ['moo', 'mkdir', 'moose:/existing']
        with pytest.raises(DirAlreadyExistMassError) as exc_info:
            run_mass_command(command)

        # Check that command is mentioned in the error message
        error_msg = str(exc_info.value)
        assert 'moo mkdir moose:/existing' in error_msg

    @patch('subprocess.Popen')
    def test_mass_error_logs_stdout_and_stderr(self, mock_popen, caplog):
        """Test that stdout and stderr are logged when MassError occurs."""
        mock_process = MagicMock()
        mock_process.communicate.return_value = ('partial output', 'error details')
        mock_process.returncode = 3
        mock_popen.return_value = mock_process

        with caplog.at_level('CRITICAL'):
            with pytest.raises(MassError):
                run_mass_command(['moo', 'get', 'moose:/path'])

        # stdout and stderr are included in the log message, not the exception message
        assert 'partial output' in caplog.text
        assert 'error details' in caplog.text
