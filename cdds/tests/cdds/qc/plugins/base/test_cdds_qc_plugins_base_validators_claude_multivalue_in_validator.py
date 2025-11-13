# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.validators.ValidatorFactory.multivalue_in_validator method.
"""

import pytest
from cdds.common.validation import ValidationError
from cdds.qc.plugins.base.validators import ValidatorFactory


def test_multivalue_in_validator_with_single_valid_token():
    """Test that validator passes when input contains a single valid token."""
    allowed_values = ["token1", "token2", "token3"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Should not raise any exception
    validator("token1")
    validator("token2")
    validator("token3")


def test_multivalue_in_validator_with_multiple_valid_tokens():
    """Test that validator passes when input contains multiple valid tokens separated by spaces."""
    allowed_values = ["alpha", "beta", "gamma", "delta"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # All tokens are valid
    validator("alpha beta")
    validator("alpha gamma delta")
    validator("beta gamma")
    validator("alpha beta gamma delta")


def test_multivalue_in_validator_with_single_invalid_token():
    """Test that validator raises ValidationError when input contains a single invalid token."""
    allowed_values = ["token1", "token2", "token3"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    with pytest.raises(ValidationError) as exc_info:
        validator("invalid")

    error_msg = str(exc_info.value)
    assert "Value: invalid" in error_msg
    assert "Expected: token1, token2, token3" in error_msg
    assert "or token1 token2 token3" in error_msg


def test_multivalue_in_validator_with_one_invalid_among_valid():
    """Test that validator raises ValidationError when one token among many is invalid."""
    allowed_values = ["alpha", "beta", "gamma"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    with pytest.raises(ValidationError) as exc_info:
        validator("alpha invalid beta")

    error_msg = str(exc_info.value)
    assert "Value: alpha invalid beta" in error_msg
    assert "Expected: alpha, beta, gamma" in error_msg


def test_multivalue_in_validator_with_all_invalid_tokens():
    """Test that validator raises ValidationError when all tokens are invalid."""
    allowed_values = ["valid1", "valid2"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    with pytest.raises(ValidationError) as exc_info:
        validator("invalid1 invalid2")

    assert "Value: invalid1 invalid2" in str(exc_info.value)


def test_multivalue_in_validator_with_empty_string():
    """Test that validator passes with empty string (no tokens after split)."""
    allowed_values = ["token1", "token2"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Empty string splits to empty list, so loop doesn't execute
    validator("")


def test_multivalue_in_validator_with_whitespace_only():
    """Test that validator passes with whitespace-only string."""
    allowed_values = ["token1", "token2"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Whitespace-only string splits to empty list
    validator("   ")
    validator("\t")
    validator("\n")
    validator("  \t  \n  ")


def test_multivalue_in_validator_with_multiple_spaces():
    """Test that validator handles multiple spaces between tokens correctly."""
    allowed_values = ["alpha", "beta", "gamma"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Multiple spaces should be handled by split() which handles multiple whitespace
    validator("alpha  beta")
    validator("alpha   gamma")
    validator("alpha    beta    gamma")


def test_multivalue_in_validator_with_tabs_and_newlines():
    """Test that validator handles tabs and newlines as whitespace separators."""
    allowed_values = ["token1", "token2", "token3"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Tabs and newlines are valid whitespace
    validator("token1\ttoken2")
    validator("token1\ntoken2")
    validator("token1\t\ntoken2\ttoken3")


def test_multivalue_in_validator_with_duplicate_tokens():
    """Test that validator allows duplicate tokens in the input string."""
    allowed_values = ["alpha", "beta"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Duplicate tokens are fine as long as they're all valid
    validator("alpha alpha")
    validator("alpha beta alpha")
    validator("beta beta beta")


def test_multivalue_in_validator_returns_callable():
    """Test that multivalue_in_validator returns a callable function."""
    allowed_values = ["token1", "token2"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    assert callable(validator)


def test_multivalue_in_validator_with_single_allowed_value():
    """Test that validator works with a single allowed value."""
    allowed_values = ["only_token"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    validator("only_token")
    validator("only_token only_token")

    with pytest.raises(ValidationError):
        validator("other_token")


def test_multivalue_in_validator_case_sensitive():
    """Test that token comparison is case-sensitive."""
    allowed_values = ["Token", "VALUE"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    validator("Token")
    validator("VALUE")
    validator("Token VALUE")

    with pytest.raises(ValidationError):
        validator("token")

    with pytest.raises(ValidationError):
        validator("value")

    with pytest.raises(ValidationError):
        validator("TOKEN")


def test_multivalue_in_validator_error_message_format():
    """Test that error message includes both comma and space separated formats."""
    allowed_values = ["opt1", "opt2", "opt3"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    with pytest.raises(ValidationError) as exc_info:
        validator("invalid")

    error_msg = str(exc_info.value)
    # Should contain comma-separated version
    assert "opt1, opt2, opt3" in error_msg
    # Should contain space-separated version
    assert "opt1 opt2 opt3" in error_msg
    # Should contain the original input value
    assert "invalid" in error_msg


def test_multivalue_in_validator_fails_on_first_invalid():
    """Test that validator fails immediately on the first invalid token encountered."""
    allowed_values = ["valid1", "valid2"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # The error should be raised when checking "invalid1"
    with pytest.raises(ValidationError) as exc_info:
        validator("valid1 invalid1 invalid2")

    # The error should mention the full input string
    assert "valid1 invalid1 invalid2" in str(exc_info.value)


def test_multivalue_in_validator_with_leading_trailing_whitespace():
    """Test that validator handles leading and trailing whitespace correctly."""
    allowed_values = ["alpha", "beta"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Leading and trailing whitespace should be stripped by split()
    validator("  alpha")
    validator("alpha  ")
    validator("  alpha  ")
    validator("  alpha beta  ")
    validator("\talpha\t")
    validator("\nalpha\n")


def test_multivalue_in_validator_multiple_instances_independent():
    """Test that multiple validator instances are independent."""
    allowed_values_1 = ["a", "b"]
    allowed_values_2 = ["x", "y"]

    validator_1 = ValidatorFactory.multivalue_in_validator(allowed_values_1)
    validator_2 = ValidatorFactory.multivalue_in_validator(allowed_values_2)

    # validator_1 should accept "a b" but not "x y"
    validator_1("a b")
    with pytest.raises(ValidationError):
        validator_1("x y")

    # validator_2 should accept "x y" but not "a b"
    validator_2("x y")
    with pytest.raises(ValidationError):
        validator_2("a b")


def test_multivalue_in_validator_with_special_characters():
    """Test that validator works with tokens containing special characters."""
    allowed_values = ["var-name", "data_set", "value.1", "item@host"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    validator("var-name")
    validator("data_set value.1")
    validator("var-name data_set value.1 item@host")


def test_multivalue_in_validator_with_numeric_strings():
    """Test that validator works with numeric string tokens."""
    allowed_values = ["1", "2", "3", "10", "100"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    validator("1")
    validator("1 2 3")
    validator("10 100")

    with pytest.raises(ValidationError):
        validator("4")


def test_multivalue_in_validator_with_mixed_alphanumeric():
    """Test that validator works with mixed alphanumeric tokens."""
    allowed_values = ["var1", "var2", "item3a", "test"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    validator("var1 var2")
    validator("var1 item3a test")


def test_multivalue_in_validator_returns_none_on_success():
    """Test that validator returns None when validation succeeds."""
    allowed_values = ["valid1", "valid2"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    result = validator("valid1")
    assert result is None

    result = validator("valid1 valid2")
    assert result is None


def test_multivalue_in_validator_with_empty_allowed_values():
    """Test that validator with empty allowed values list raises error for any non-empty input."""
    allowed_values = []
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Empty string should pass (no tokens to validate)
    validator("")

    # Any non-empty token should fail
    with pytest.raises(ValidationError):
        validator("anything")


def test_multivalue_in_validator_preserves_order_in_error_message():
    """Test that error message shows allowed values in the order provided."""
    allowed_values = ["zebra", "apple", "banana"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    with pytest.raises(ValidationError) as exc_info:
        validator("invalid")

    error_msg = str(exc_info.value)
    # Should preserve order: zebra, apple, banana
    assert "zebra, apple, banana" in error_msg
    assert "zebra apple banana" in error_msg


def test_multivalue_in_validator_with_very_long_token_list():
    """Test that validator works with a large number of tokens."""
    allowed_values = ["token1", "token2", "token3", "token4", "token5"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    # Long list of valid tokens
    long_input = " ".join(["token1", "token2", "token3", "token4", "token5"] * 10)
    validator(long_input)


def test_multivalue_in_validator_partial_match_not_allowed():
    """Test that partial string matches are not considered valid."""
    allowed_values = ["variable", "var"]
    validator = ValidatorFactory.multivalue_in_validator(allowed_values)

    validator("variable")
    validator("var")
    validator("variable var")

    # "variab" is not in allowed_values even though "variable" is
    with pytest.raises(ValidationError):
        validator("variab")

    # "variables" (with s) is not the same as "variable"
    with pytest.raises(ValidationError):
        validator("variables")
