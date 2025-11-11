"""
Tests for cdds.common.mass_exception module.

This module tests the exception classes used for MASS operations:
- MassFailure enum with custom attributes and message generation
- MassError base exception class
- FileNotExistMassError for non-existing MASS locations
- DirAlreadyExistMassError for directory creation conflicts
- VariableArchivingError for variable archiving issues
"""

import pytest

from cdds.common.mass_exception import (
    DirAlreadyExistMassError,
    FileNotExistMassError,
    MassError,
    MassFailure,
    VariableArchivingError,
)


class TestMassFailureEnum:
    """Test suite for MassFailure enum."""

    def test_enum_values_are_sequential(self):
        """Test that enum values are assigned sequentially starting from 1."""
        assert MassFailure.NOT_EXIST_ERROR.value == 1
        assert MassFailure.USER_ERROR.value == 2
        assert MassFailure.SYSTEM_ERROR.value == 3
        assert MassFailure.CLIENT_ERROR.value == 4
        assert MassFailure.ACCESS_ERROR.value == 5
        assert MassFailure.DIR_ALREADY_EXIST_ERROR.value == 6

    def test_not_exist_error_attributes(self):
        """Test NOT_EXIST_ERROR has correct label, code, and description."""
        failure = MassFailure.NOT_EXIST_ERROR
        assert failure.label == 'Not Exist Error'
        assert failure.code == 2
        assert failure.description == 'This could cause by a not existent mooseURI.'

    def test_user_error_attributes(self):
        """Test USER_ERROR has correct label, code, and description."""
        failure = MassFailure.USER_ERROR
        assert failure.label == 'User Error'
        assert failure.code == 2
        assert failure.description == 'This could cause by a wrong mooseURI, a wrong password or insufficient permissions on a data set.'

    def test_system_error_attributes(self):
        """Test SYSTEM_ERROR has correct label, code, and description."""
        failure = MassFailure.SYSTEM_ERROR
        assert failure.label == 'System Error'
        assert failure.code == 3
        assert failure.description == 'This could cause by a system outage or when the system times-out as a result of excessive load.'

    def test_client_error_attributes(self):
        """Test CLIENT_ERROR has correct label, code, and description."""
        failure = MassFailure.CLIENT_ERROR
        assert failure.label == 'Client System Error'
        assert failure.code == 4
        assert failure.description == 'An error in the client system external to MOOSE occurred, e.g. file I/O or format-conversion.'

    def test_access_error_attributes(self):
        """Test ACCESS_ERROR has correct label, code, and description."""
        failure = MassFailure.ACCESS_ERROR
        assert failure.label == 'General Access Error'
        assert failure.code == 5
        assert failure.description == 'The system is running, but general access, or the requested command-type has been temporarily disabled.'

    def test_dir_already_exist_error_attributes(self):
        """Test DIR_ALREADY_EXIST_ERROR has correct label, code, and description."""
        failure = MassFailure.DIR_ALREADY_EXIST_ERROR
        assert failure.label == 'Directory Already Exist Error'
        assert failure.code == 10
        assert failure.description == 'This could cause by trying to create a directory that already exists.'

    def test_get_message_basic(self):
        """Test get_message with command only, no stdout/stderr."""
        failure = MassFailure.NOT_EXIST_ERROR
        command = ['moo', 'ls', 'moose:/path/to/file']

        message = failure.get_message(command)

        assert 'Not Exist Error' in message
        assert 'moo ls moose:/path/to/file' in message
        assert 'This could cause by a not existent mooseURI.' in message
        assert 'standard output' not in message
        assert 'standard error' not in message

    def test_get_message_with_stdout(self):
        """Test get_message with command and stdout."""
        failure = MassFailure.SYSTEM_ERROR
        command = ['moo', 'get', 'moose:/data']
        stdout = 'Some output data'

        message = failure.get_message(command, stdout=stdout)

        assert 'System Error' in message
        assert 'moo get moose:/data' in message
        assert 'This could cause by a system outage' in message
        assert 'MOO command standard output: "Some output data"' in message
        assert 'standard error' not in message

    def test_get_message_with_stderr(self):
        """Test get_message with command and stderr."""
        failure = MassFailure.CLIENT_ERROR
        command = ['moo', 'put', '/local/file', 'moose:/remote']
        stderr = 'Connection failed'

        message = failure.get_message(command, stderr=stderr)

        assert 'Client System Error' in message
        assert 'moo put /local/file moose:/remote' in message
        assert 'An error in the client system external to MOOSE occurred' in message
        assert 'MOO command standard error "Connection failed"' in message
        assert 'standard output' not in message

    def test_get_message_with_both_stdout_and_stderr(self):
        """Test get_message with command, stdout, and stderr."""
        failure = MassFailure.ACCESS_ERROR
        command = ['moo', 'mkdir', 'moose:/newdir']
        stdout = 'Attempting to create directory'
        stderr = 'Access denied'

        message = failure.get_message(command, stdout=stdout, stderr=stderr)

        assert 'General Access Error' in message
        assert 'moo mkdir moose:/newdir' in message
        assert 'general access, or the requested command-type has been temporarily disabled' in message
        assert 'MOO command standard output: "Attempting to create directory"' in message
        assert 'MOO command standard error "Access denied"' in message

    def test_get_message_with_empty_stdout(self):
        """Test get_message with empty stdout is treated as falsy."""
        failure = MassFailure.USER_ERROR
        command = ['moo', 'test']

        message = failure.get_message(command, stdout='')

        # Empty string should be falsy, so stdout section shouldn't appear
        assert 'standard output' not in message

    def test_get_message_with_empty_stderr(self):
        """Test get_message with empty stderr is treated as falsy."""
        failure = MassFailure.USER_ERROR
        command = ['moo', 'test']

        message = failure.get_message(command, stderr='')

        # Empty string should be falsy, so stderr section shouldn't appear
        assert 'standard error' not in message

    def test_get_message_with_multiword_command(self):
        """Test get_message properly joins command with spaces."""
        failure = MassFailure.DIR_ALREADY_EXIST_ERROR
        command = ['moo', 'mkdir', '-p', 'moose:/path/to/directory']

        message = failure.get_message(command)

        assert 'moo mkdir -p moose:/path/to/directory' in message


class TestMassError:
    """Test suite for MassError exception."""

    def test_mass_error_creation(self):
        """Test MassError can be created with MassFailure and command."""
        command = ['moo', 'ls', 'moose:/path']
        error = MassError(MassFailure.NOT_EXIST_ERROR, command)

        assert isinstance(error, Exception)
        assert hasattr(error, 'msg')

    def test_mass_error_message_content(self):
        """Test MassError message contains expected content."""
        command = ['moo', 'get', 'moose:/data']
        error = MassError(MassFailure.SYSTEM_ERROR, command)

        error_str = str(error)
        assert 'System Error' in error_str
        assert 'moo get moose:/data' in error_str
        assert 'system outage' in error_str

    def test_mass_error_msg_attribute(self):
        """Test MassError stores message in msg attribute."""
        command = ['moo', 'test']
        error = MassError(MassFailure.CLIENT_ERROR, command)

        assert 'Client System Error' in error.msg
        assert 'moo test' in error.msg

    def test_mass_error_with_different_failures(self):
        """Test MassError works with different MassFailure enum values."""
        command = ['moo', 'ls']

        # Test with different failure types
        for failure in [
            MassFailure.NOT_EXIST_ERROR,
            MassFailure.USER_ERROR,
            MassFailure.SYSTEM_ERROR,
            MassFailure.CLIENT_ERROR,
            MassFailure.ACCESS_ERROR,
            MassFailure.DIR_ALREADY_EXIST_ERROR
        ]:
            error = MassError(failure, command)
            assert failure.label in str(error)
            assert failure.label in error.msg

    def test_mass_error_can_be_raised(self):
        """Test MassError can be raised and caught as exception."""
        command = ['moo', 'test']

        with pytest.raises(MassError) as exc_info:
            raise MassError(MassFailure.USER_ERROR, command)

        assert 'User Error' in str(exc_info.value)

    def test_mass_error_inherits_from_exception(self):
        """Test MassError can be caught as generic Exception."""
        command = ['moo', 'test']

        with pytest.raises(Exception):
            raise MassError(MassFailure.ACCESS_ERROR, command)


class TestFileNotExistMassError:
    """Test suite for FileNotExistMassError exception."""

    def test_file_not_exist_creation(self):
        """Test FileNotExistMassError can be created with command."""
        command = ['moo', 'ls', 'moose:/nonexistent']
        error = FileNotExistMassError(command)

        assert isinstance(error, FileNotExistMassError)
        assert isinstance(error, MassError)
        assert isinstance(error, Exception)

    def test_file_not_exist_message_content(self):
        """Test FileNotExistMassError contains NOT_EXIST_ERROR message."""
        command = ['moo', 'get', 'moose:/missing/file']
        error = FileNotExistMassError(command)

        error_str = str(error)
        assert 'Not Exist Error' in error_str
        assert 'moo get moose:/missing/file' in error_str
        assert 'not existent mooseURI' in error_str

    def test_file_not_exist_msg_attribute(self):
        """Test FileNotExistMassError has msg attribute."""
        command = ['moo', 'test', 'moose:/file']
        error = FileNotExistMassError(command)

        assert hasattr(error, 'msg')
        assert 'Not Exist Error' in error.msg

    def test_file_not_exist_can_be_raised(self):
        """Test FileNotExistMassError can be raised and caught."""
        command = ['moo', 'ls', 'moose:/missing']

        with pytest.raises(FileNotExistMassError) as exc_info:
            raise FileNotExistMassError(command)

        assert 'Not Exist Error' in str(exc_info.value)

    def test_file_not_exist_caught_as_mass_error(self):
        """Test FileNotExistMassError can be caught as MassError."""
        command = ['moo', 'test']

        with pytest.raises(MassError):
            raise FileNotExistMassError(command)

    def test_file_not_exist_caught_as_exception(self):
        """Test FileNotExistMassError can be caught as generic Exception."""
        command = ['moo', 'test']

        with pytest.raises(Exception):
            raise FileNotExistMassError(command)


class TestDirAlreadyExistMassError:
    """Test suite for DirAlreadyExistMassError exception."""

    def test_dir_already_exist_creation(self):
        """Test DirAlreadyExistMassError can be created with command."""
        command = ['moo', 'mkdir', 'moose:/existing/dir']
        error = DirAlreadyExistMassError(command)

        assert isinstance(error, DirAlreadyExistMassError)
        assert isinstance(error, MassError)
        assert isinstance(error, Exception)

    def test_dir_already_exist_message_content(self):
        """Test DirAlreadyExistMassError contains DIR_ALREADY_EXIST_ERROR message."""
        command = ['moo', 'mkdir', 'moose:/duplicate/directory']
        error = DirAlreadyExistMassError(command)

        error_str = str(error)
        assert 'Directory Already Exist Error' in error_str
        assert 'moo mkdir moose:/duplicate/directory' in error_str
        assert 'directory that already exists' in error_str

    def test_dir_already_exist_msg_attribute(self):
        """Test DirAlreadyExistMassError has msg attribute."""
        command = ['moo', 'mkdir', 'moose:/dir']
        error = DirAlreadyExistMassError(command)

        assert hasattr(error, 'msg')
        assert 'Directory Already Exist Error' in error.msg

    def test_dir_already_exist_can_be_raised(self):
        """Test DirAlreadyExistMassError can be raised and caught."""
        command = ['moo', 'mkdir', 'moose:/existing']

        with pytest.raises(DirAlreadyExistMassError) as exc_info:
            raise DirAlreadyExistMassError(command)

        assert 'Directory Already Exist Error' in str(exc_info.value)

    def test_dir_already_exist_caught_as_mass_error(self):
        """Test DirAlreadyExistMassError can be caught as MassError."""
        command = ['moo', 'mkdir', 'moose:/dir']

        with pytest.raises(MassError):
            raise DirAlreadyExistMassError(command)

    def test_dir_already_exist_caught_as_exception(self):
        """Test DirAlreadyExistMassError can be caught as generic Exception."""
        command = ['moo', 'mkdir', 'moose:/dir']

        with pytest.raises(Exception):
            raise DirAlreadyExistMassError(command)


class TestVariableArchivingError:
    """Test suite for VariableArchivingError exception."""

    def test_variable_archiving_error_creation(self):
        """Test VariableArchivingError can be created."""
        error = VariableArchivingError()

        assert isinstance(error, VariableArchivingError)
        assert isinstance(error, Exception)

    def test_variable_archiving_error_with_message(self):
        """Test VariableArchivingError can be created with a message."""
        error = VariableArchivingError("Failed to archive variable")

        assert str(error) == "Failed to archive variable"

    def test_variable_archiving_error_can_be_raised(self):
        """Test VariableArchivingError can be raised and caught."""
        with pytest.raises(VariableArchivingError) as exc_info:
            raise VariableArchivingError("Archiving failed")

        assert str(exc_info.value) == "Archiving failed"

    def test_variable_archiving_error_caught_as_exception(self):
        """Test VariableArchivingError can be caught as generic Exception."""
        with pytest.raises(Exception):
            raise VariableArchivingError("Test error")

    def test_variable_archiving_error_no_special_behavior(self):
        """Test VariableArchivingError is a simple exception with no special behavior."""
        # This exception is just a pass-through exception class with no custom behavior
        error = VariableArchivingError()

        # Should have standard exception attributes
        assert hasattr(error, 'args')
        assert error.args == ()
