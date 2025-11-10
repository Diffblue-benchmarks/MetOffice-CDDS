# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.mass_exception module.
"""
import pytest

from cdds.common.mass_exception import (
    MassFailure,
    MassError,
    FileNotExistMassError,
    DirAlreadyExistMassError,
    VariableArchivingError
)


class TestMassFailure:
    """Tests for MassFailure enum."""

    def test_mass_failure_enum_values(self):
        """Test that all MassFailure enum values are defined."""
        assert MassFailure.NOT_EXIST_ERROR is not None
        assert MassFailure.USER_ERROR is not None
        assert MassFailure.SYSTEM_ERROR is not None
        assert MassFailure.CLIENT_ERROR is not None
        assert MassFailure.ACCESS_ERROR is not None
        assert MassFailure.DIR_ALREADY_EXIST_ERROR is not None

    def test_mass_failure_has_labels(self):
        """Test that MassFailure enum values have labels."""
        assert MassFailure.NOT_EXIST_ERROR.label == 'Not Exist Error'
        assert MassFailure.USER_ERROR.label == 'User Error'
        assert MassFailure.SYSTEM_ERROR.label == 'System Error'
        assert MassFailure.CLIENT_ERROR.label == 'Client System Error'
        assert MassFailure.ACCESS_ERROR.label == 'General Access Error'
        assert MassFailure.DIR_ALREADY_EXIST_ERROR.label == 'Directory Already Exist Error'

    def test_mass_failure_has_codes(self):
        """Test that MassFailure enum values have error codes."""
        assert MassFailure.NOT_EXIST_ERROR.code == 2
        assert MassFailure.USER_ERROR.code == 2
        assert MassFailure.SYSTEM_ERROR.code == 3
        assert MassFailure.CLIENT_ERROR.code == 4
        assert MassFailure.ACCESS_ERROR.code == 5
        assert MassFailure.DIR_ALREADY_EXIST_ERROR.code == 10

    def test_mass_failure_has_descriptions(self):
        """Test that MassFailure enum values have descriptions."""
        assert 'not existent mooseURI' in MassFailure.NOT_EXIST_ERROR.description
        assert 'wrong mooseURI' in MassFailure.USER_ERROR.description
        assert 'system outage' in MassFailure.SYSTEM_ERROR.description
        assert 'client system external to MOOSE' in MassFailure.CLIENT_ERROR.description
        assert 'temporarily disabled' in MassFailure.ACCESS_ERROR.description
        assert 'already exists' in MassFailure.DIR_ALREADY_EXIST_ERROR.description

    def test_mass_failure_get_message_basic(self):
        """Test get_message with just command."""
        command = ['moo', 'ls', '/path/to/dir']
        message = MassFailure.USER_ERROR.get_message(command)

        assert 'User Error' in message
        assert 'moo ls /path/to/dir' in message
        assert 'wrong mooseURI' in message

    def test_mass_failure_get_message_with_stdout(self):
        """Test get_message with command and stdout."""
        command = ['moo', 'test', '/path']
        stdout = 'Some output'
        message = MassFailure.SYSTEM_ERROR.get_message(command, stdout=stdout)

        assert 'System Error' in message
        assert 'moo test /path' in message
        assert 'Some output' in message

    def test_mass_failure_get_message_with_stderr(self):
        """Test get_message with command and stderr."""
        command = ['moo', 'mkdir', '/new/path']
        stderr = 'Error message'
        message = MassFailure.CLIENT_ERROR.get_message(command, stderr=stderr)

        assert 'Client System Error' in message
        assert 'moo mkdir /new/path' in message
        assert 'Error message' in message

    def test_mass_failure_get_message_with_stdout_and_stderr(self):
        """Test get_message with command, stdout, and stderr."""
        command = ['moo', 'put', 'file.nc', '/dest']
        stdout = 'Uploading...'
        stderr = 'Connection timeout'
        message = MassFailure.ACCESS_ERROR.get_message(command, stdout=stdout, stderr=stderr)

        assert 'General Access Error' in message
        assert 'moo put file.nc /dest' in message
        assert 'Uploading...' in message
        assert 'Connection timeout' in message


class TestMassError:
    """Tests for MassError exception."""

    def test_mass_error_creation(self):
        """Test creating a MassError."""
        command = ['moo', 'ls', '/path']
        error = MassError(MassFailure.USER_ERROR, command)

        assert isinstance(error, Exception)
        assert 'User Error' in str(error)
        assert 'moo ls /path' in str(error)

    def test_mass_error_has_msg_attribute(self):
        """Test that MassError has msg attribute."""
        command = ['moo', 'test', '/path']
        error = MassError(MassFailure.SYSTEM_ERROR, command)

        assert hasattr(error, 'msg')
        assert 'System Error' in error.msg
        assert 'moo test /path' in error.msg

    def test_mass_error_with_different_failures(self):
        """Test MassError with different failure types."""
        command = ['moo', 'si']

        error1 = MassError(MassFailure.CLIENT_ERROR, command)
        assert 'Client System Error' in str(error1)

        error2 = MassError(MassFailure.ACCESS_ERROR, command)
        assert 'General Access Error' in str(error2)

    def test_mass_error_can_be_raised(self):
        """Test that MassError can be raised and caught."""
        command = ['moo', 'ls', '/path']

        with pytest.raises(MassError) as exc_info:
            raise MassError(MassFailure.USER_ERROR, command)

        assert 'User Error' in str(exc_info.value)


class TestFileNotExistMassError:
    """Tests for FileNotExistMassError exception."""

    def test_file_not_exist_mass_error_creation(self):
        """Test creating a FileNotExistMassError."""
        command = ['moo', 'ls', '/nonexistent/path']
        error = FileNotExistMassError(command)

        assert isinstance(error, MassError)
        assert isinstance(error, Exception)

    def test_file_not_exist_mass_error_message(self):
        """Test FileNotExistMassError message content."""
        command = ['moo', 'test', '/missing/file']
        error = FileNotExistMassError(command)

        assert 'Not Exist Error' in str(error)
        assert 'moo test /missing/file' in str(error)
        assert 'not existent mooseURI' in str(error)

    def test_file_not_exist_mass_error_can_be_raised(self):
        """Test that FileNotExistMassError can be raised and caught."""
        command = ['moo', 'ls', '/path']

        with pytest.raises(FileNotExistMassError) as exc_info:
            raise FileNotExistMassError(command)

        assert 'Not Exist Error' in str(exc_info.value)

    def test_file_not_exist_mass_error_can_be_caught_as_mass_error(self):
        """Test that FileNotExistMassError can be caught as MassError."""
        command = ['moo', 'ls', '/path']

        with pytest.raises(MassError):
            raise FileNotExistMassError(command)

    def test_file_not_exist_mass_error_has_msg_attribute(self):
        """Test that FileNotExistMassError has msg attribute."""
        command = ['moo', 'get', '/nonexistent.nc']
        error = FileNotExistMassError(command)

        assert hasattr(error, 'msg')
        assert 'Not Exist Error' in error.msg


class TestDirAlreadyExistMassError:
    """Tests for DirAlreadyExistMassError exception."""

    def test_dir_already_exist_mass_error_creation(self):
        """Test creating a DirAlreadyExistMassError."""
        command = ['moo', 'mkdir', '/existing/dir']
        error = DirAlreadyExistMassError(command)

        assert isinstance(error, MassError)
        assert isinstance(error, Exception)

    def test_dir_already_exist_mass_error_message(self):
        """Test DirAlreadyExistMassError message content."""
        command = ['moo', 'mkdir', '-p', '/path/exists']
        error = DirAlreadyExistMassError(command)

        assert 'Directory Already Exist Error' in str(error)
        assert 'moo mkdir -p /path/exists' in str(error)
        assert 'already exists' in str(error)

    def test_dir_already_exist_mass_error_can_be_raised(self):
        """Test that DirAlreadyExistMassError can be raised and caught."""
        command = ['moo', 'mkdir', '/path']

        with pytest.raises(DirAlreadyExistMassError) as exc_info:
            raise DirAlreadyExistMassError(command)

        assert 'Directory Already Exist Error' in str(exc_info.value)

    def test_dir_already_exist_mass_error_can_be_caught_as_mass_error(self):
        """Test that DirAlreadyExistMassError can be caught as MassError."""
        command = ['moo', 'mkdir', '/path']

        with pytest.raises(MassError):
            raise DirAlreadyExistMassError(command)

    def test_dir_already_exist_mass_error_has_msg_attribute(self):
        """Test that DirAlreadyExistMassError has msg attribute."""
        command = ['moo', 'mkdir', '/duplicate/path']
        error = DirAlreadyExistMassError(command)

        assert hasattr(error, 'msg')
        assert 'Directory Already Exist Error' in error.msg


class TestVariableArchivingError:
    """Tests for VariableArchivingError exception."""

    def test_variable_archiving_error_creation(self):
        """Test creating a VariableArchivingError."""
        error = VariableArchivingError()

        assert isinstance(error, Exception)

    def test_variable_archiving_error_can_be_raised(self):
        """Test that VariableArchivingError can be raised and caught."""
        with pytest.raises(VariableArchivingError):
            raise VariableArchivingError()

    def test_variable_archiving_error_with_message(self):
        """Test that VariableArchivingError can accept a message."""
        message = "Custom archiving error message"
        error = VariableArchivingError(message)

        assert str(error) == message

    def test_variable_archiving_error_without_message(self):
        """Test that VariableArchivingError works without a message."""
        error = VariableArchivingError()

        # Should not raise an error when converted to string
        str(error)


class TestMassExceptionHierarchy:
    """Tests for exception hierarchy relationships."""

    def test_mass_error_inheritance(self):
        """Test that MassError inherits from Exception."""
        command = ['moo', 'ls']
        error = MassError(MassFailure.USER_ERROR, command)

        assert isinstance(error, Exception)

    def test_file_not_exist_mass_error_inheritance(self):
        """Test that FileNotExistMassError inherits from MassError."""
        command = ['moo', 'ls']
        error = FileNotExistMassError(command)

        assert isinstance(error, MassError)
        assert isinstance(error, Exception)

    def test_dir_already_exist_mass_error_inheritance(self):
        """Test that DirAlreadyExistMassError inherits from MassError."""
        command = ['moo', 'mkdir']
        error = DirAlreadyExistMassError(command)

        assert isinstance(error, MassError)
        assert isinstance(error, Exception)

    def test_variable_archiving_error_inheritance(self):
        """Test that VariableArchivingError inherits from Exception."""
        error = VariableArchivingError()

        assert isinstance(error, Exception)

    def test_catching_all_mass_errors(self):
        """Test that all MASS-specific errors can be caught as MassError."""
        command = ['moo', 'test']

        # FileNotExistMassError
        try:
            raise FileNotExistMassError(command)
        except MassError:
            pass  # Expected

        # DirAlreadyExistMassError
        try:
            raise DirAlreadyExistMassError(command)
        except MassError:
            pass  # Expected

        # Base MassError
        try:
            raise MassError(MassFailure.USER_ERROR, command)
        except MassError:
            pass  # Expected
