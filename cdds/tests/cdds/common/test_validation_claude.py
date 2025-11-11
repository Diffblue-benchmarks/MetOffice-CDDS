# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
from logging import CRITICAL, DEBUG

from cdds.common.validation import BaseCheckResult, ValidationError


class TestBaseCheckResult:
    """Test the BaseCheckResult class."""

    def test_init_with_passed_true(self):
        """Test initialization with passed=True."""
        result = BaseCheckResult(True, "Check passed successfully")
        assert result.passed is True
        assert result.message == "Check passed successfully"

    def test_init_with_passed_false(self):
        """Test initialization with passed=False."""
        result = BaseCheckResult(False, "Check failed")
        assert result.passed is False
        assert result.message == "Check failed"

    def test_passed_property(self):
        """Test that passed property returns the correct boolean value."""
        result_pass = BaseCheckResult(True, "Success")
        result_fail = BaseCheckResult(False, "Failure")

        assert result_pass.passed is True
        assert result_fail.passed is False

    def test_message_property(self):
        """Test that message property returns the correct message."""
        message1 = "This is a test message"
        message2 = "Another test message"

        result1 = BaseCheckResult(True, message1)
        result2 = BaseCheckResult(False, message2)

        assert result1.message == message1
        assert result2.message == message2

    def test_level_property_when_passed(self):
        """Test that level property returns DEBUG when check passed."""
        result = BaseCheckResult(True, "Success")
        assert result.level == DEBUG

    def test_level_property_when_failed(self):
        """Test that level property returns CRITICAL when check failed."""
        result = BaseCheckResult(False, "Failure")
        assert result.level == CRITICAL

    def test_message_can_be_empty_string(self):
        """Test that empty string messages are allowed."""
        result = BaseCheckResult(True, "")
        assert result.message == ""
        assert result.passed is True

    def test_message_can_be_multiline(self):
        """Test that multiline messages are handled correctly."""
        multiline_message = "Line 1\nLine 2\nLine 3"
        result = BaseCheckResult(False, multiline_message)
        assert result.message == multiline_message
        assert result.level == CRITICAL

    def test_passed_is_immutable_after_init(self):
        """Test that passed property cannot be modified after initialization."""
        result = BaseCheckResult(True, "Test")

        # Attempting to set the property should raise an AttributeError
        with pytest.raises(AttributeError):
            result.passed = False

    def test_message_is_immutable_after_init(self):
        """Test that message property cannot be modified after initialization."""
        result = BaseCheckResult(True, "Original message")

        # Attempting to set the property should raise an AttributeError
        with pytest.raises(AttributeError):
            result.message = "New message"

    def test_level_is_immutable_after_init(self):
        """Test that level property cannot be modified after initialization."""
        result = BaseCheckResult(True, "Test")

        # Attempting to set the property should raise an AttributeError
        with pytest.raises(AttributeError):
            result.level = CRITICAL

    def test_passed_with_none_value(self):
        """Test behavior when passed is None (falsy value)."""
        result = BaseCheckResult(None, "Test with None")
        assert result.passed is None
        # None is falsy, so level should be CRITICAL
        assert result.level == CRITICAL

    def test_passed_with_truthy_non_boolean(self):
        """Test behavior when passed is a truthy non-boolean value."""
        result = BaseCheckResult(1, "Test with truthy int")
        assert result.passed == 1
        assert result.level == DEBUG

    def test_passed_with_falsy_non_boolean(self):
        """Test behavior when passed is a falsy non-boolean value."""
        result = BaseCheckResult(0, "Test with falsy int")
        assert result.passed == 0
        assert result.level == CRITICAL

    def test_message_with_special_characters(self):
        """Test that messages with special characters are handled correctly."""
        special_message = "Test with special chars: !@#$%^&*(){}[]|\\:;\"'<>?,./"
        result = BaseCheckResult(True, special_message)
        assert result.message == special_message


class TestValidationError:
    """Test the ValidationError exception class."""

    def test_validation_error_is_exception(self):
        """Test that ValidationError is an Exception."""
        assert issubclass(ValidationError, Exception)

    def test_validation_error_can_be_raised(self):
        """Test that ValidationError can be raised and caught."""
        with pytest.raises(ValidationError):
            raise ValidationError("This is a validation error")

    def test_validation_error_with_message(self):
        """Test that ValidationError preserves the error message."""
        error_message = "Invalid input provided"
        with pytest.raises(ValidationError) as exc_info:
            raise ValidationError(error_message)

        assert str(exc_info.value) == error_message

    def test_validation_error_without_message(self):
        """Test that ValidationError can be raised without a message."""
        with pytest.raises(ValidationError):
            raise ValidationError()

    def test_validation_error_with_multiple_args(self):
        """Test that ValidationError can be raised with multiple arguments."""
        with pytest.raises(ValidationError) as exc_info:
            raise ValidationError("Error", "Multiple", "Args")

        # The args tuple should contain all arguments
        assert exc_info.value.args == ("Error", "Multiple", "Args")
