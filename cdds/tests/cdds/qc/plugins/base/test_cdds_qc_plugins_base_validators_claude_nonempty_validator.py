# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.validators.ValidatorFactory.nonempty_validator method.
"""

import pytest
from cdds.common.validation import ValidationError
from cdds.qc.plugins.base.validators import ValidatorFactory


def test_nonempty_validator_accepts_non_empty_string():
    """Test that validator accepts non-empty strings."""
    validator = ValidatorFactory.nonempty_validator()

    # Should not raise any exception
    validator("test")
    validator("hello world")
    validator("a")
    validator("   ")  # Whitespace is not empty


def test_nonempty_validator_rejects_empty_string():
    """Test that validator rejects empty string."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator("")

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_accepts_non_empty_list():
    """Test that validator accepts non-empty lists."""
    validator = ValidatorFactory.nonempty_validator()

    validator([1])
    validator([1, 2, 3])
    validator(["a", "b"])


def test_nonempty_validator_rejects_empty_list():
    """Test that validator rejects empty list."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator([])

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_accepts_non_empty_dict():
    """Test that validator accepts non-empty dictionaries."""
    validator = ValidatorFactory.nonempty_validator()

    validator({"key": "value"})
    validator({"a": 1, "b": 2})


def test_nonempty_validator_rejects_empty_dict():
    """Test that validator rejects empty dictionary."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator({})

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_accepts_non_empty_tuple():
    """Test that validator accepts non-empty tuples."""
    validator = ValidatorFactory.nonempty_validator()

    validator((1,))
    validator((1, 2, 3))
    validator(("a", "b"))


def test_nonempty_validator_rejects_empty_tuple():
    """Test that validator rejects empty tuple."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(())

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_accepts_non_zero_integers():
    """Test that validator accepts non-zero integers."""
    validator = ValidatorFactory.nonempty_validator()

    validator(1)
    validator(-1)
    validator(100)


def test_nonempty_validator_rejects_zero():
    """Test that validator rejects zero (falsy value)."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(0)

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_rejects_none():
    """Test that validator rejects None."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(None)

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_rejects_false():
    """Test that validator rejects False (falsy value)."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(False)

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_accepts_true():
    """Test that validator accepts True."""
    validator = ValidatorFactory.nonempty_validator()

    validator(True)


def test_nonempty_validator_accepts_non_zero_float():
    """Test that validator accepts non-zero floats."""
    validator = ValidatorFactory.nonempty_validator()

    validator(1.0)
    validator(-1.5)
    validator(0.1)


def test_nonempty_validator_rejects_zero_float():
    """Test that validator rejects 0.0 (falsy value)."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(0.0)

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_returns_callable():
    """Test that nonempty_validator returns a callable function."""
    validator = ValidatorFactory.nonempty_validator()

    assert callable(validator)


def test_nonempty_validator_returns_none_on_success():
    """Test that validator returns None when validation succeeds."""
    validator = ValidatorFactory.nonempty_validator()

    result = validator("test")
    assert result is None

    result = validator([1, 2])
    assert result is None


def test_nonempty_validator_accepts_whitespace_string():
    """Test that validator accepts strings with only whitespace."""
    validator = ValidatorFactory.nonempty_validator()

    # Whitespace strings are truthy in Python
    validator(" ")
    validator("  ")
    validator("\t")
    validator("\n")


def test_nonempty_validator_accepts_non_empty_set():
    """Test that validator accepts non-empty sets."""
    validator = ValidatorFactory.nonempty_validator()

    validator({1})
    validator({1, 2, 3})
    validator({"a", "b"})


def test_nonempty_validator_rejects_empty_set():
    """Test that validator rejects empty set."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(set())

    assert "Empty value" in str(exc_info.value)


def test_nonempty_validator_multiple_instances_independent():
    """Test that multiple validator instances work independently."""
    validator_1 = ValidatorFactory.nonempty_validator()
    validator_2 = ValidatorFactory.nonempty_validator()

    # Both should work the same way
    validator_1("test")
    validator_2([1, 2])

    with pytest.raises(ValidationError):
        validator_1("")

    with pytest.raises(ValidationError):
        validator_2([])


def test_nonempty_validator_error_message():
    """Test that error message is consistent."""
    validator = ValidatorFactory.nonempty_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator("")
    assert str(exc_info.value) == "Empty value"

    with pytest.raises(ValidationError) as exc_info:
        validator([])
    assert str(exc_info.value) == "Empty value"

    with pytest.raises(ValidationError) as exc_info:
        validator(None)
    assert str(exc_info.value) == "Empty value"


def test_nonempty_validator_with_object_with_len():
    """Test that validator works with custom objects that have __len__."""
    validator = ValidatorFactory.nonempty_validator()

    class CustomContainer:
        def __init__(self, items):
            self.items = items

        def __bool__(self):
            return len(self.items) > 0

        def __len__(self):
            return len(self.items)

    # Non-empty custom container
    validator(CustomContainer([1, 2, 3]))

    # Empty custom container
    with pytest.raises(ValidationError):
        validator(CustomContainer([]))


def test_nonempty_validator_with_object_without_len():
    """Test that validator works with custom objects that define __bool__."""
    validator = ValidatorFactory.nonempty_validator()

    class AlwaysTruthy:
        def __bool__(self):
            return True

    class AlwaysFalsy:
        def __bool__(self):
            return False

    # Truthy object
    validator(AlwaysTruthy())

    # Falsy object
    with pytest.raises(ValidationError):
        validator(AlwaysFalsy())


def test_nonempty_validator_with_numeric_types():
    """Test that validator treats numeric types correctly (0 is falsy)."""
    validator = ValidatorFactory.nonempty_validator()

    # Non-zero numbers are truthy
    validator(1)
    validator(-1)
    validator(1.5)
    validator(-0.5)
    validator(complex(1, 0))

    # Zero values are falsy
    with pytest.raises(ValidationError):
        validator(0)

    with pytest.raises(ValidationError):
        validator(0.0)

    with pytest.raises(ValidationError):
        validator(complex(0, 0))


def test_nonempty_validator_with_range():
    """Test that validator works with range objects."""
    validator = ValidatorFactory.nonempty_validator()

    # Non-empty range
    validator(range(5))
    validator(range(1, 10))

    # Empty range
    with pytest.raises(ValidationError):
        validator(range(0))

    with pytest.raises(ValidationError):
        validator(range(5, 5))
