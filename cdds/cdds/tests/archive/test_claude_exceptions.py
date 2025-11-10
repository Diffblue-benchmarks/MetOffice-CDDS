# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.exception module.
"""
import pytest

from cdds.archive.exception import NoDataToArchiveError


class TestNoDataToArchiveError:
    """Tests for NoDataToArchiveError exception."""

    def test_exception_creation(self):
        """Test NoDataToArchiveError can be created."""
        error = NoDataToArchiveError("No data found")
        assert str(error) == "No data found"

    def test_exception_raise(self):
        """Test NoDataToArchiveError can be raised and caught."""
        with pytest.raises(NoDataToArchiveError, match="No data found"):
            raise NoDataToArchiveError("No data found")

    def test_exception_inheritance(self):
        """Test NoDataToArchiveError inherits from Exception."""
        error = NoDataToArchiveError("Test")
        assert isinstance(error, Exception)

    def test_exception_with_empty_message(self):
        """Test NoDataToArchiveError with empty message."""
        error = NoDataToArchiveError("")
        assert str(error) == ""

    def test_exception_with_multiline_message(self):
        """Test NoDataToArchiveError with multiline message."""
        message = "No data found\nfor variables:\nAmon/tas\nAmon/pr"
        error = NoDataToArchiveError(message)
        assert str(error) == message

    def test_exception_in_try_except_block(self):
        """Test NoDataToArchiveError can be caught in try-except."""
        try:
            raise NoDataToArchiveError("Test error")
        except NoDataToArchiveError as e:
            assert str(e) == "Test error"
        else:
            pytest.fail("Exception was not raised")

    def test_exception_can_be_caught_as_generic_exception(self):
        """Test NoDataToArchiveError can be caught as Exception."""
        try:
            raise NoDataToArchiveError("Test error")
        except Exception as e:
            assert isinstance(e, NoDataToArchiveError)
            assert str(e) == "Test error"
        else:
            pytest.fail("Exception was not raised")

    def test_exception_with_none_message(self):
        """Test NoDataToArchiveError with None message."""
        error = NoDataToArchiveError(None)
        assert str(error) == "None"

    def test_exception_repr(self):
        """Test NoDataToArchiveError representation."""
        error = NoDataToArchiveError("Test message")
        # Check that repr contains the class name and message
        assert "NoDataToArchiveError" in repr(error)

    def test_exception_args_attribute(self):
        """Test NoDataToArchiveError args attribute."""
        message = "Test error message"
        error = NoDataToArchiveError(message)
        assert error.args == (message,)
