# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.validators.ValidatorFactory.integer_validator method.
"""

import pytest
import numpy as np
from cdds.common.validation import ValidationError
from cdds.qc.plugins.base.validators import ValidatorFactory


def test_integer_validator_default_accepts_positive_nonzero():
    """Test that validator with defaults accepts positive non-zero integers."""
    validator = ValidatorFactory.integer_validator()

    # Should not raise any exception for positive non-zero integers
    validator(1)
    validator(2)
    validator(100)
    validator(1000000)


def test_integer_validator_default_rejects_zero():
    """Test that validator with defaults rejects zero.

    Note: The error message has a bug - it uses '{}' placeholder without formatting.
    """
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(0)

    error_msg = str(exc_info.value)
    # Bug in implementation: uses '{}' but doesn't format the value
    assert "'{}' is a zero" in error_msg


def test_integer_validator_default_rejects_negative():
    """Test that validator with defaults rejects negative integers."""
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(-1)

    error_msg = str(exc_info.value)
    assert "is not a positive value" in error_msg


def test_integer_validator_with_numpy_int32():
    """Test that validator accepts numpy.int32 type."""
    validator = ValidatorFactory.integer_validator()

    validator(np.int32(1))
    validator(np.int32(5))
    validator(np.int32(100))


def test_integer_validator_positive_false_accepts_negative():
    """Test that validator with positive=False accepts negative integers."""
    validator = ValidatorFactory.integer_validator(positive=False)

    validator(-1)
    validator(-10)
    validator(-100)
    validator(1)
    validator(10)


def test_integer_validator_positive_false_still_rejects_zero_by_default():
    """Test that validator with positive=False still rejects zero when nonzero=True."""
    validator = ValidatorFactory.integer_validator(positive=False)

    with pytest.raises(ValidationError) as exc_info:
        validator(0)

    assert "is a zero" in str(exc_info.value)


def test_integer_validator_nonzero_false_accepts_zero():
    """Test that validator with nonzero=False accepts zero."""
    validator = ValidatorFactory.integer_validator(nonzero=False)

    validator(0)
    validator(1)
    validator(10)


def test_integer_validator_nonzero_false_still_rejects_negative_by_default():
    """Test that validator with nonzero=False still rejects negatives when positive=True."""
    validator = ValidatorFactory.integer_validator(nonzero=False)

    with pytest.raises(ValidationError):
        validator(-1)


def test_integer_validator_both_false_accepts_all_integers():
    """Test that validator with both positive=False and nonzero=False accepts any integer."""
    validator = ValidatorFactory.integer_validator(positive=False, nonzero=False)

    validator(0)
    validator(1)
    validator(-1)
    validator(100)
    validator(-100)


def test_integer_validator_rejects_float():
    """Test that validator rejects float values."""
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(1.0)

    error_msg = str(exc_info.value)
    assert "'1.0' is not an integer" in error_msg
    assert "float" in error_msg


def test_integer_validator_rejects_string():
    """Test that validator rejects string values."""
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator("42")

    error_msg = str(exc_info.value)
    assert "'42' is not an integer" in error_msg
    assert "str" in error_msg


def test_integer_validator_rejects_none():
    """Test that validator rejects None."""
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(None)

    error_msg = str(exc_info.value)
    assert "'None' is not an integer" in error_msg
    assert "NoneType" in error_msg


def test_integer_validator_accepts_boolean():
    """Test that validator accepts boolean values since bool is subclass of int in Python.

    In Python, isinstance(True, int) returns True, so booleans pass the type check.
    True has value 1 and False has value 0, which affects value validation.
    """
    validator = ValidatorFactory.integer_validator()

    # True == 1, which is positive and non-zero, so it passes
    validator(True)

    # False == 0, which should fail the nonzero check
    with pytest.raises(ValidationError):
        validator(False)


def test_integer_validator_rejects_list():
    """Test that validator rejects list values."""
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator([1, 2, 3])

    error_msg = str(exc_info.value)
    assert "is not an integer" in error_msg
    assert "list" in error_msg


def test_integer_validator_returns_callable():
    """Test that integer_validator returns a callable function."""
    validator = ValidatorFactory.integer_validator()

    assert callable(validator)


def test_integer_validator_with_large_integers():
    """Test that validator accepts large integer values."""
    validator = ValidatorFactory.integer_validator()

    validator(1000000)
    validator(999999999)
    validator(10**15)


def test_integer_validator_with_numpy_int64():
    """Test that validator behavior with numpy.int64."""
    validator = ValidatorFactory.integer_validator()

    # np.int64 is not in the isinstance check, so it should be rejected
    with pytest.raises(ValidationError) as exc_info:
        validator(np.int64(42))

    error_msg = str(exc_info.value)
    assert "is not an integer" in error_msg
    assert "int64" in error_msg


def test_integer_validator_multiple_instances_independent():
    """Test that multiple validator instances with different configs work independently."""
    validator_default = ValidatorFactory.integer_validator()
    validator_allow_zero = ValidatorFactory.integer_validator(nonzero=False)
    validator_allow_negative = ValidatorFactory.integer_validator(positive=False)

    # Default: accepts positive non-zero
    validator_default(1)
    with pytest.raises(ValidationError):
        validator_default(0)
    with pytest.raises(ValidationError):
        validator_default(-1)

    # Allow zero: accepts positive including zero
    validator_allow_zero(0)
    validator_allow_zero(1)
    with pytest.raises(ValidationError):
        validator_allow_zero(-1)

    # Allow negative: accepts negative but not zero
    validator_allow_negative(-1)
    validator_allow_negative(1)
    with pytest.raises(ValidationError):
        validator_allow_negative(0)


def test_integer_validator_returns_none_on_success():
    """Test that validator returns None when validation succeeds."""
    validator = ValidatorFactory.integer_validator()

    result = validator(1)
    assert result is None

    result = validator(100)
    assert result is None


def test_integer_validator_error_message_format():
    """Test that error messages are formatted correctly.

    Note: Positive and zero error messages have a bug - they use '{}' placeholder
    without formatting the actual value.
    """
    validator = ValidatorFactory.integer_validator()

    # Type error - correctly formatted
    with pytest.raises(ValidationError) as exc_info:
        validator(3.14)
    assert "'3.14' is not an integer, but" in str(exc_info.value)

    # Negative error - bug: uses '{}' but doesn't format value
    with pytest.raises(ValidationError) as exc_info:
        validator(-5)
    assert "'{}' is not a positive value" in str(exc_info.value)

    # Zero error - bug: uses '{}' but doesn't format value
    with pytest.raises(ValidationError) as exc_info:
        validator(0)
    assert "'{}' is a zero" in str(exc_info.value)


def test_integer_validator_positive_true_nonzero_true():
    """Test validator with explicit positive=True, nonzero=True."""
    validator = ValidatorFactory.integer_validator(positive=True, nonzero=True)

    # Should only accept positive non-zero
    validator(1)
    validator(10)

    with pytest.raises(ValidationError):
        validator(0)

    with pytest.raises(ValidationError):
        validator(-1)


def test_integer_validator_positive_true_nonzero_false():
    """Test validator with positive=True, nonzero=False."""
    validator = ValidatorFactory.integer_validator(positive=True, nonzero=False)

    # Should accept zero and positive
    validator(0)
    validator(1)
    validator(10)

    # Should reject negative
    with pytest.raises(ValidationError):
        validator(-1)


def test_integer_validator_positive_false_nonzero_true():
    """Test validator with positive=False, nonzero=True."""
    validator = ValidatorFactory.integer_validator(positive=False, nonzero=True)

    # Should accept positive and negative, but not zero
    validator(1)
    validator(-1)
    validator(10)
    validator(-10)

    # Should reject zero
    with pytest.raises(ValidationError):
        validator(0)


def test_integer_validator_positive_false_nonzero_false():
    """Test validator with positive=False, nonzero=False."""
    validator = ValidatorFactory.integer_validator(positive=False, nonzero=False)

    # Should accept any integer
    validator(0)
    validator(1)
    validator(-1)
    validator(100)
    validator(-100)


def test_integer_validator_with_decimal_raises():
    """Test that validator rejects Decimal type."""
    from decimal import Decimal
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(Decimal("42"))

    error_msg = str(exc_info.value)
    assert "is not an integer" in error_msg
    assert "Decimal" in error_msg


def test_integer_validator_with_complex_raises():
    """Test that validator rejects complex numbers."""
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(3 + 0j)

    error_msg = str(exc_info.value)
    assert "is not an integer" in error_msg
    assert "complex" in error_msg


def test_integer_validator_checks_type_before_value():
    """Test that validator checks type before checking positive/nonzero constraints."""
    validator = ValidatorFactory.integer_validator()

    # Float should fail type check before value checks
    with pytest.raises(ValidationError) as exc_info:
        validator(1.0)

    # Should be type error, not value error
    assert "is not an integer" in str(exc_info.value)


def test_integer_validator_edge_case_small_positive():
    """Test validator with smallest positive integer."""
    validator = ValidatorFactory.integer_validator()

    validator(1)


def test_integer_validator_edge_case_large_negative():
    """Test validator with large negative integers when positive=False."""
    validator = ValidatorFactory.integer_validator(positive=False)

    validator(-1000000)
    validator(-999999999)


def test_integer_validator_with_numpy_bool_raises():
    """Test that validator rejects numpy boolean types."""
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(np.bool_(True))

    error_msg = str(exc_info.value)
    assert "is not an integer" in error_msg


def test_integer_validator_with_numpy_float_raises():
    """Test that validator rejects numpy float types."""
    validator = ValidatorFactory.integer_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(np.float64(42.0))

    error_msg = str(exc_info.value)
    assert "is not an integer" in error_msg
    assert "float64" in error_msg


def test_integer_validator_only_accepts_int_and_int32():
    """Test that validator only accepts Python int and numpy.int32."""
    validator = ValidatorFactory.integer_validator(positive=False, nonzero=False)

    # Should accept
    validator(int(42))
    validator(np.int32(42))

    # Should reject other numpy integer types
    with pytest.raises(ValidationError):
        validator(np.int64(42))

    with pytest.raises(ValidationError):
        validator(np.int16(42))

    with pytest.raises(ValidationError):
        validator(np.int8(42))


def test_integer_validator_combination_all_configs():
    """Test all four combinations of positive and nonzero parameters."""
    # (True, True) - default
    v1 = ValidatorFactory.integer_validator(positive=True, nonzero=True)
    v1(1)
    with pytest.raises(ValidationError):
        v1(0)
    with pytest.raises(ValidationError):
        v1(-1)

    # (True, False)
    v2 = ValidatorFactory.integer_validator(positive=True, nonzero=False)
    v2(0)
    v2(1)
    with pytest.raises(ValidationError):
        v2(-1)

    # (False, True)
    v3 = ValidatorFactory.integer_validator(positive=False, nonzero=True)
    v3(1)
    v3(-1)
    with pytest.raises(ValidationError):
        v3(0)

    # (False, False)
    v4 = ValidatorFactory.integer_validator(positive=False, nonzero=False)
    v4(0)
    v4(1)
    v4(-1)
