# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.validators.ValidatorFactory.float_validator method.
"""

import pytest
import numpy as np
from cdds.common.validation import ValidationError
from cdds.qc.plugins.base.validators import ValidatorFactory


def test_float_validator_with_python_float():
    """Test that validator passes with Python float type."""
    validator = ValidatorFactory.float_validator()

    # Should not raise any exception
    validator(1.0)
    validator(2.5)
    validator(3.14159)
    validator(-1.5)
    validator(0.0)


def test_float_validator_with_numpy_float64():
    """Test that validator passes with numpy.float64 type."""
    validator = ValidatorFactory.float_validator()

    # Should not raise any exception
    validator(np.float64(1.0))
    validator(np.float64(2.5))
    validator(np.float64(-3.7))
    validator(np.float64(0.0))


def test_float_validator_with_integer_raises():
    """Test that validator raises ValidationError for integer values."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(42)

    error_msg = str(exc_info.value)
    assert "'42' is not a float" in error_msg
    assert "int" in error_msg


def test_float_validator_with_string_raises():
    """Test that validator raises ValidationError for string values."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator("3.14")

    error_msg = str(exc_info.value)
    assert "'3.14' is not a float" in error_msg
    assert "str" in error_msg


def test_float_validator_with_none_raises():
    """Test that validator raises ValidationError for None."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(None)

    error_msg = str(exc_info.value)
    assert "'None' is not a float" in error_msg
    assert "NoneType" in error_msg


def test_float_validator_with_boolean_raises():
    """Test that validator raises ValidationError for boolean values."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(True)

    assert "is not a float" in str(exc_info.value)

    with pytest.raises(ValidationError) as exc_info:
        validator(False)

    assert "is not a float" in str(exc_info.value)


def test_float_validator_with_list_raises():
    """Test that validator raises ValidationError for list values."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator([1.0, 2.0])

    error_msg = str(exc_info.value)
    assert "is not a float" in error_msg
    assert "list" in error_msg


def test_float_validator_with_dict_raises():
    """Test that validator raises ValidationError for dict values."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator({"value": 1.0})

    error_msg = str(exc_info.value)
    assert "is not a float" in error_msg
    assert "dict" in error_msg


def test_float_validator_returns_callable():
    """Test that float_validator returns a callable function."""
    validator = ValidatorFactory.float_validator()

    assert callable(validator)


def test_float_validator_with_numpy_int_raises():
    """Test that validator raises ValidationError for numpy integer types."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError):
        validator(np.int32(42))

    with pytest.raises(ValidationError):
        validator(np.int64(42))


def test_float_validator_with_numpy_float32_raises():
    """Test that validator raises ValidationError for numpy.float32 (only float64 allowed)."""
    validator = ValidatorFactory.float_validator()

    # The validator only accepts np.float64, not np.float32
    with pytest.raises(ValidationError) as exc_info:
        validator(np.float32(3.14))

    error_msg = str(exc_info.value)
    assert "is not a float" in error_msg
    assert "float32" in error_msg


def test_float_validator_with_large_float():
    """Test that validator accepts very large float values."""
    validator = ValidatorFactory.float_validator()

    validator(1e100)
    validator(1e308)  # Near max float
    validator(-1e100)


def test_float_validator_with_small_float():
    """Test that validator accepts very small float values."""
    validator = ValidatorFactory.float_validator()

    validator(1e-100)
    validator(1e-308)  # Near min positive float
    validator(-1e-100)


def test_float_validator_with_special_float_values():
    """Test that validator accepts special float values like inf and nan."""
    validator = ValidatorFactory.float_validator()

    # Python float type includes inf and nan
    validator(float('inf'))
    validator(float('-inf'))
    validator(float('nan'))

    # numpy.float64 also supports these
    validator(np.float64('inf'))
    validator(np.float64('-inf'))
    validator(np.float64('nan'))


def test_float_validator_with_zero():
    """Test that validator accepts zero values."""
    validator = ValidatorFactory.float_validator()

    validator(0.0)
    validator(-0.0)
    validator(np.float64(0.0))


def test_float_validator_with_scientific_notation():
    """Test that validator accepts floats in scientific notation."""
    validator = ValidatorFactory.float_validator()

    validator(1.5e10)
    validator(2.3e-5)
    validator(-4.7e12)


def test_float_validator_multiple_calls_independent():
    """Test that multiple validator instances work independently."""
    validator_1 = ValidatorFactory.float_validator()
    validator_2 = ValidatorFactory.float_validator()

    # Both should work the same way
    validator_1(1.0)
    validator_2(2.5)

    with pytest.raises(ValidationError):
        validator_1(42)

    with pytest.raises(ValidationError):
        validator_2("string")


def test_float_validator_returns_none_on_success():
    """Test that validator returns None when validation succeeds."""
    validator = ValidatorFactory.float_validator()

    result = validator(1.0)
    assert result is None

    result = validator(np.float64(2.5))
    assert result is None


def test_float_validator_error_message_includes_actual_type():
    """Test that error message includes the actual type of the value."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(42)
    assert "<class 'int'>" in str(exc_info.value)

    with pytest.raises(ValidationError) as exc_info:
        validator("string")
    assert "<class 'str'>" in str(exc_info.value)

    with pytest.raises(ValidationError) as exc_info:
        validator(np.int32(5))
    assert "int32" in str(exc_info.value)


def test_float_validator_with_decimal_type_raises():
    """Test that validator raises ValidationError for Decimal type."""
    from decimal import Decimal
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(Decimal("3.14"))

    error_msg = str(exc_info.value)
    assert "is not a float" in error_msg
    assert "Decimal" in error_msg


def test_float_validator_with_complex_raises():
    """Test that validator raises ValidationError for complex numbers."""
    validator = ValidatorFactory.float_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(3.14 + 2j)

    error_msg = str(exc_info.value)
    assert "is not a float" in error_msg
    assert "complex" in error_msg


def test_float_validator_strict_type_checking():
    """Test that validator uses strict type checking (not isinstance)."""
    validator = ValidatorFactory.float_validator()

    # In Python, bool is a subclass of int, but this validator uses
    # strict type checking with type() !=, so it should reject booleans
    with pytest.raises(ValidationError):
        validator(True)

    # Similarly, numpy bool should be rejected
    with pytest.raises(ValidationError):
        validator(np.bool_(True))


def test_float_validator_with_integer_zero_raises():
    """Test that validator rejects integer zero (not float zero)."""
    validator = ValidatorFactory.float_validator()

    # Integer 0 should be rejected
    with pytest.raises(ValidationError):
        validator(0)

    # But float 0.0 should pass
    validator(0.0)


def test_float_validator_with_negative_values():
    """Test that validator accepts negative float values."""
    validator = ValidatorFactory.float_validator()

    validator(-1.0)
    validator(-2.5)
    validator(-100.75)
    validator(np.float64(-42.3))


def test_float_validator_with_positive_values():
    """Test that validator accepts positive float values."""
    validator = ValidatorFactory.float_validator()

    validator(1.0)
    validator(2.5)
    validator(100.75)
    validator(np.float64(42.3))


def test_float_validator_with_fractional_values():
    """Test that validator accepts various fractional values."""
    validator = ValidatorFactory.float_validator()

    validator(0.1)
    validator(0.001)
    validator(0.9999)
    validator(1.5)
    validator(99.99)
