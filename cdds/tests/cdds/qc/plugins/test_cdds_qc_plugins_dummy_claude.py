# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.plugins.dummy module.
"""
import pytest
from unittest.mock import Mock, MagicMock
from netCDF4 import Dataset
import tempfile
import os

from cdds.qc.plugins.dummy import DummyCheck
from compliance_checker.base import Result, BaseCheck


class TestDummyCheckInit:
    """Tests for DummyCheck.__init__ method."""

    def test_init_with_config(self):
        """Test initialization with valid configuration."""
        mock_cache_value = "test_cache_value"
        config = {
            "dummy_cache": mock_cache_value
        }

        checker = DummyCheck(config=config)

        assert checker.name == "dummy"
        assert checker.register_checker is True
        # Verify cache was set - we need to access private attribute to verify initialization
        # This is necessary because the cache is private and not exposed via public interface
        assert checker._DummyCheck__cache['dummy_cache'] == mock_cache_value

    def test_init_sets_empty_messages(self):
        """Test that initialization sets empty messages list."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        # Test through public interface
        assert checker.error_messages == []
        assert checker.passed is True


class TestDummyCheckSetup:
    """Tests for DummyCheck.setup method."""

    def test_setup_does_nothing(self):
        """Test that setup method does nothing (is a no-op)."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        mock_netcdf = Mock(spec=Dataset)

        # Should not raise any exceptions and should return None
        result = checker.setup(mock_netcdf)

        assert result is None


class TestDummyCheckPassed:
    """Tests for DummyCheck.passed property."""

    def test_passed_when_no_messages(self):
        """Test passed property returns True when no error messages."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        assert checker.passed is True

    def test_passed_when_messages_exist(self):
        """Test passed property returns False when error messages exist."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        # Add an error message
        checker._add_error_message("Test error")

        assert checker.passed is False

    def test_passed_after_clearing_messages(self):
        """Test passed property after messages are cleared."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        # Add error messages
        checker._add_error_message("Error 1")
        checker._add_error_message("Error 2")
        assert checker.passed is False

        # Clear messages by setting to empty list through check_dummy_validator
        # which resets messages at the start
        mock_netcdf = Mock(spec=Dataset)
        mock_netcdf.getncattr.return_value = "foo_value"  # Won't raise exception

        checker.check_dummy_validator(mock_netcdf)

        assert checker.passed is True


class TestDummyCheckErrorMessages:
    """Tests for DummyCheck.error_messages property."""

    def test_error_messages_initially_empty(self):
        """Test error_messages property is initially empty."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        assert checker.error_messages == []

    def test_error_messages_after_adding(self):
        """Test error_messages property returns all added messages."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        checker._add_error_message("Error 1")
        checker._add_error_message("Error 2")
        checker._add_error_message("Error 3")

        messages = checker.error_messages
        assert len(messages) == 3
        assert messages[0] == "Error 1"
        assert messages[1] == "Error 2"
        assert messages[2] == "Error 3"


class TestDummyCheckMakeResult:
    """Tests for DummyCheck._make_result class method."""

    def test_make_result_creates_result_object(self):
        """Test _make_result creates a Result object with correct parameters."""
        level = BaseCheck.HIGH
        score = 1
        out_of = 1
        name = "Test Check"
        messages = ["message1", "message2"]

        result = DummyCheck._make_result(level, score, out_of, name, messages)

        assert isinstance(result, Result)
        assert result.name == name
        assert result.value == (score, out_of)
        assert result.msgs == messages

    def test_make_result_with_different_levels(self):
        """Test _make_result with different priority levels."""
        for level in [BaseCheck.HIGH, BaseCheck.MEDIUM, BaseCheck.LOW]:
            result = DummyCheck._make_result(level, 0, 1, "Test", [])
            assert isinstance(result, Result)

    def test_make_result_with_empty_messages(self):
        """Test _make_result with empty messages list."""
        result = DummyCheck._make_result(BaseCheck.HIGH, 1, 1, "Test", [])

        assert result.msgs == []


class TestDummyCheckAddErrorMessage:
    """Tests for DummyCheck._add_error_message method."""

    def test_add_single_error_message(self):
        """Test adding a single error message."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        checker._add_error_message("Test error")

        assert len(checker.error_messages) == 1
        assert checker.error_messages[0] == "Test error"

    def test_add_multiple_error_messages(self):
        """Test adding multiple error messages."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        checker._add_error_message("Error 1")
        checker._add_error_message("Error 2")
        checker._add_error_message("Error 3")

        assert len(checker.error_messages) == 3

    def test_add_error_message_affects_passed(self):
        """Test that adding error message affects passed property."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        assert checker.passed is True

        checker._add_error_message("Error")

        assert checker.passed is False


class TestDummyCheckCheckDummyValidator:
    """Tests for DummyCheck.check_dummy_validator method."""

    def test_check_dummy_validator_passes_when_attribute_exists(self):
        """Test check passes when 'foo' attribute exists."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        mock_netcdf = Mock(spec=Dataset)
        mock_netcdf.getncattr.return_value = "foo_value"

        result = checker.check_dummy_validator(mock_netcdf)

        assert isinstance(result, Result)
        assert result.name == "Dummy validator"
        assert result.value == (1, 1)  # score=1, out_of=1
        assert result.msgs == []
        assert checker.passed is True

    def test_check_dummy_validator_fails_when_attribute_missing(self):
        """Test check fails when 'foo' attribute is missing."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        mock_netcdf = Mock(spec=Dataset)
        error_message = "NetCDF: Attribute not found"
        mock_netcdf.getncattr.side_effect = AttributeError(error_message)

        result = checker.check_dummy_validator(mock_netcdf)

        assert isinstance(result, Result)
        assert result.name == "Dummy validator"
        assert result.value == (0, 1)  # score=0, out_of=1
        assert len(result.msgs) == 1
        assert result.msgs[0] == error_message
        assert checker.passed is False

    def test_check_dummy_validator_resets_messages(self):
        """Test that check_dummy_validator resets messages on each call."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        # Add some messages first
        checker._add_error_message("Old error")
        assert len(checker.error_messages) == 1

        # Run check with successful validation
        mock_netcdf = Mock(spec=Dataset)
        mock_netcdf.getncattr.return_value = "foo_value"

        result = checker.check_dummy_validator(mock_netcdf)

        # Messages should be reset
        assert len(result.msgs) == 0
        assert checker.error_messages == []
        assert checker.passed is True

    def test_check_dummy_validator_calls_getncattr(self):
        """Test that check_dummy_validator calls getncattr with 'foo'."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        mock_netcdf = Mock(spec=Dataset)
        mock_netcdf.getncattr.return_value = "foo_value"

        checker.check_dummy_validator(mock_netcdf)

        mock_netcdf.getncattr.assert_called_once_with('foo')

    def test_check_dummy_validator_with_different_attribute_errors(self):
        """Test check_dummy_validator with different AttributeError messages."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        error_messages = [
            "NetCDF: Attribute not found",
            "Attribute 'foo' does not exist",
            "Custom error message"
        ]

        for error_msg in error_messages:
            mock_netcdf = Mock(spec=Dataset)
            mock_netcdf.getncattr.side_effect = AttributeError(error_msg)

            result = checker.check_dummy_validator(mock_netcdf)

            assert result.value == (0, 1)
            assert result.msgs[0] == error_msg


class TestDummyCheckIntegration:
    """Integration tests for DummyCheck class."""

    def test_full_workflow_with_real_netcdf_file_success(self):
        """Test complete workflow with a real netCDF file that has 'foo' attribute."""
        with tempfile.NamedTemporaryFile(suffix='.nc', delete=False) as tmpfile:
            tmpfile_path = tmpfile.name

        try:
            # Create a netCDF file with 'foo' attribute
            with Dataset(tmpfile_path, 'w') as nc:
                nc.setncattr('foo', 'bar')

            # Open the file and run the check
            with Dataset(tmpfile_path, 'r') as nc:
                config = {"dummy_cache": "test_value"}
                checker = DummyCheck(config=config)
                checker.setup(nc)

                result = checker.check_dummy_validator(nc)

                assert result.value == (1, 1)
                assert result.msgs == []
                assert checker.passed is True
        finally:
            if os.path.exists(tmpfile_path):
                os.unlink(tmpfile_path)

    def test_full_workflow_with_real_netcdf_file_failure(self):
        """Test complete workflow with a real netCDF file missing 'foo' attribute."""
        with tempfile.NamedTemporaryFile(suffix='.nc', delete=False) as tmpfile:
            tmpfile_path = tmpfile.name

        try:
            # Create a netCDF file without 'foo' attribute
            with Dataset(tmpfile_path, 'w') as nc:
                nc.setncattr('other_attr', 'value')

            # Open the file and run the check
            with Dataset(tmpfile_path, 'r') as nc:
                config = {"dummy_cache": "test_value"}
                checker = DummyCheck(config=config)
                checker.setup(nc)

                result = checker.check_dummy_validator(nc)

                assert result.value == (0, 1)
                assert len(result.msgs) == 1
                assert checker.passed is False
        finally:
            if os.path.exists(tmpfile_path):
                os.unlink(tmpfile_path)

    def test_multiple_checks_on_same_instance(self):
        """Test running multiple checks on the same checker instance."""
        config = {"dummy_cache": "value"}
        checker = DummyCheck(config=config)

        # First check - fails
        mock_netcdf1 = Mock(spec=Dataset)
        mock_netcdf1.getncattr.side_effect = AttributeError("Not found")

        result1 = checker.check_dummy_validator(mock_netcdf1)
        assert result1.value == (0, 1)
        assert checker.passed is False

        # Second check - passes (should reset state)
        mock_netcdf2 = Mock(spec=Dataset)
        mock_netcdf2.getncattr.return_value = "foo_value"

        result2 = checker.check_dummy_validator(mock_netcdf2)
        assert result2.value == (1, 1)
        assert checker.passed is True


class TestDummyCheckClassAttributes:
    """Tests for DummyCheck class attributes."""

    def test_register_checker_is_true(self):
        """Test that register_checker class attribute is True."""
        assert DummyCheck.register_checker is True

    def test_name_is_dummy(self):
        """Test that name class attribute is 'dummy'."""
        assert DummyCheck.name == "dummy"

    def test_class_has_cache_attribute(self):
        """Test that class has __cache attribute."""
        # We can verify this exists by checking it's accessible via name mangling
        assert hasattr(DummyCheck, '_DummyCheck__cache')
