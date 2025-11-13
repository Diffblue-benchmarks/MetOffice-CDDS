# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.validators.ValidatorFactory.date_validator method.
"""

import pytest
from metomi.isodatetime.data import Calendar
from cdds.common.validation import ValidationError
from cdds.qc.plugins.base.validators import ValidatorFactory


def test_date_validator_with_valid_date_iso_format():
    """Test that validator accepts valid dates in ISO format."""
    validator = ValidatorFactory.date_validator("%Y-%m-%dT%H:%M:%SZ", "gregorian")

    # Should not raise any exception
    validator("2023-01-01T00:00:00Z")
    validator("2000-12-31T23:59:59Z")
    validator("1850-01-15T12:30:45Z")


def test_date_validator_with_invalid_date_format():
    """Test that validator rejects dates not matching the template."""
    validator = ValidatorFactory.date_validator("%Y-%m-%dT%H:%M:%SZ", "gregorian")

    with pytest.raises(ValidationError) as exc_info:
        validator("2023-01-01")

    error_msg = str(exc_info.value)
    assert "'2023-01-01' is not a valid date" in error_msg
    assert "%Y-%m-%dT%H:%M:%SZ" in error_msg


def test_date_validator_with_different_template():
    """Test that validator works with different date templates."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    validator("2023-01-01")
    validator("2000-12-31")
    validator("1850-06-15")

    with pytest.raises(ValidationError):
        validator("2023-01-01T00:00:00Z")


def test_date_validator_with_360_day_calendar():
    """Test that validator works with 360_day calendar (default)."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d")

    # 360_day calendar has 12 months of 30 days each
    validator("2023-01-30")
    validator("2023-12-30")


def test_date_validator_with_gregorian_calendar():
    """Test that validator works with gregorian calendar."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    validator("2023-01-31")
    validator("2023-12-31")
    validator("2020-02-29")  # Leap year


def test_date_validator_rejects_invalid_date_values():
    """Test that validator rejects invalid date values."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    # Invalid month
    with pytest.raises(ValidationError):
        validator("2023-13-01")

    # Invalid day for month
    with pytest.raises(ValidationError):
        validator("2023-02-30")


def test_date_validator_rejects_non_string():
    """Test that validator rejects non-string values.

    Note: TimePointParser raises TypeError for non-string types,
    which is not caught by the ValueError handler, so it propagates.
    """
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    # Should fail with TypeError (not caught by validator)
    with pytest.raises(TypeError):
        validator(20230101)


def test_date_validator_rejects_none():
    """Test that validator rejects None.

    Note: TimePointParser raises TypeError for None,
    which is not caught by the ValueError handler.
    """
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    with pytest.raises(TypeError):
        validator(None)


def test_date_validator_returns_callable():
    """Test that date_validator returns a callable function."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    assert callable(validator)


def test_date_validator_with_time_only_template():
    """Test that validator works with time-only templates."""
    validator = ValidatorFactory.date_validator("%H:%M:%S", "gregorian")

    validator("12:30:45")
    validator("00:00:00")
    validator("23:59:59")

    with pytest.raises(ValidationError):
        validator("25:00:00")


def test_date_validator_with_year_only_template():
    """Test that validator works with year-only templates."""
    validator = ValidatorFactory.date_validator("%Y", "gregorian")

    validator("2023")
    validator("1850")
    validator("2100")


def test_date_validator_calendar_mode_restored():
    """Test that validator restores the original calendar mode after validation."""
    # Get initial calendar mode
    initial_mode = Calendar.default().mode

    validator = ValidatorFactory.date_validator("%Y-%m-%d", "360_day")

    # Validate a date (which changes calendar mode temporarily)
    validator("2023-01-01")

    # Calendar mode should be restored
    assert Calendar.default().mode == initial_mode


def test_date_validator_calendar_mode_restored_on_error():
    """Test that validator restores calendar mode even when validation fails."""
    # Get initial calendar mode
    initial_mode = Calendar.default().mode

    validator = ValidatorFactory.date_validator("%Y-%m-%d", "360_day")

    # Try to validate an invalid date
    with pytest.raises(ValidationError):
        validator("invalid-date")

    # Calendar mode should still be restored
    assert Calendar.default().mode == initial_mode


def test_date_validator_multiple_instances_independent():
    """Test that multiple validator instances work independently."""
    validator_iso = ValidatorFactory.date_validator("%Y-%m-%dT%H:%M:%SZ", "gregorian")
    validator_simple = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    # Each should accept their own format
    validator_iso("2023-01-01T00:00:00Z")
    validator_simple("2023-01-01")

    # Each should reject the other's format
    with pytest.raises(ValidationError):
        validator_iso("2023-01-01")

    with pytest.raises(ValidationError):
        validator_simple("2023-01-01T00:00:00Z")


def test_date_validator_returns_none_on_success():
    """Test that validator returns None when validation succeeds."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    result = validator("2023-01-01")
    assert result is None


def test_date_validator_with_month_day_format():
    """Test that validator works with month-day format."""
    validator = ValidatorFactory.date_validator("%m-%d", "gregorian")

    validator("01-01")
    validator("12-31")
    validator("02-28")


def test_date_validator_with_month_number():
    """Test that validator works with month numbers.

    Note: metomi.isodatetime doesn't support %B and %b format codes,
    so we test with numeric month format instead.
    """
    validator = ValidatorFactory.date_validator("%Y %m %d", "gregorian")

    validator("2023 01 01")
    validator("2023 12 31")


def test_date_validator_with_day_of_year():
    """Test that validator works with day of year format."""
    validator = ValidatorFactory.date_validator("%Y-%j", "gregorian")

    validator("2023-001")
    validator("2023-365")


def test_date_validator_with_ordinal_date():
    """Test that validator works with ISO 8601 ordinal date format.

    Note: metomi.isodatetime doesn't support %W (week number),
    but supports %j (day of year) which is already tested elsewhere.
    """
    validator = ValidatorFactory.date_validator("%Y-%j", "gregorian")

    validator("2023-001")
    validator("2023-365")


def test_date_validator_error_message_format():
    """Test that error message includes value and template."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    with pytest.raises(ValidationError) as exc_info:
        validator("invalid")

    error_msg = str(exc_info.value)
    assert "'invalid' is not a valid date" in error_msg
    assert "%Y-%m-%d" in error_msg


def test_date_validator_with_seconds():
    """Test that validator works with seconds in the template.

    Note: metomi.isodatetime doesn't support %f (microseconds).
    """
    validator = ValidatorFactory.date_validator("%Y-%m-%dT%H:%M:%S", "gregorian")

    validator("2023-01-01T00:00:00")
    validator("2023-01-01T12:30:45")


def test_date_validator_leap_year_handling():
    """Test that validator handles leap years correctly with gregorian calendar."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    # Leap year - Feb 29 should be valid
    validator("2020-02-29")
    validator("2000-02-29")

    # Non-leap year - Feb 29 should be invalid
    with pytest.raises(ValidationError):
        validator("2021-02-29")

    with pytest.raises(ValidationError):
        validator("1900-02-29")


def test_date_validator_360_day_calendar_constraints():
    """Test that 360_day calendar enforces 30 days per month."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "360_day")

    # 30 days should be valid for all months
    validator("2023-01-30")
    validator("2023-02-30")
    validator("2023-12-30")

    # Day 31 should be invalid for 360_day calendar
    with pytest.raises(ValidationError):
        validator("2023-01-31")


def test_date_validator_with_different_separators():
    """Test that validator works with different date separators."""
    validator_slash = ValidatorFactory.date_validator("%Y/%m/%d", "gregorian")
    validator_dot = ValidatorFactory.date_validator("%Y.%m.%d", "gregorian")

    validator_slash("2023/01/01")
    validator_dot("2023.01.01")


def test_date_validator_with_no_separators():
    """Test that validator works with dates without separators."""
    validator = ValidatorFactory.date_validator("%Y%m%d", "gregorian")

    validator("20230101")
    validator("20231231")


def test_date_validator_with_24_hour_format():
    """Test that validator works with 24-hour time format.

    Note: metomi.isodatetime doesn't support %I and %p (12-hour format),
    so we test 24-hour format with %H instead.
    """
    validator = ValidatorFactory.date_validator("%Y-%m-%d %H:%M:%S", "gregorian")

    validator("2023-01-01 01:30:45")
    validator("2023-01-01 23:59:59")


def test_date_validator_format_code_sensitivity():
    """Test that validator handles different format codes correctly.

    Note: metomi.isodatetime doesn't support %y (2-digit year).
    We test that %Y (4-digit) and %m (month) work correctly.
    """
    validator_year = ValidatorFactory.date_validator("%Y", "gregorian")
    validator_month = ValidatorFactory.date_validator("%m", "gregorian")

    # %Y expects 4-digit year
    validator_year("2023")

    # %m expects 2-digit month
    validator_month("01")
    validator_month("12")


def test_date_validator_with_empty_string():
    """Test that validator rejects empty string."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    with pytest.raises(ValidationError):
        validator("")


def test_date_validator_with_partial_date():
    """Test that validator rejects partial dates that don't match template."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    with pytest.raises(ValidationError):
        validator("2023-01")


def test_date_validator_with_extra_text():
    """Test that validator rejects dates with extra text."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    with pytest.raises(ValidationError):
        validator("2023-01-01 extra text")


def test_date_validator_calendar_parameter_variations():
    """Test that validator works with different calendar types."""
    # Test gregorian
    validator_gregorian = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")
    validator_gregorian("2023-01-31")

    # Test 360_day (default)
    validator_360 = ValidatorFactory.date_validator("%Y-%m-%d", "360_day")
    validator_360("2023-01-30")

    # Both should work with valid dates in their respective calendars
    validator_gregorian("2023-02-28")
    validator_360("2023-02-30")


def test_date_validator_with_timezone():
    """Test that validator works with timezone information."""
    validator = ValidatorFactory.date_validator("%Y-%m-%dT%H:%M:%S%z", "gregorian")

    validator("2023-01-01T00:00:00+0000")
    validator("2023-01-01T12:00:00-0500")


def test_date_validator_historical_dates():
    """Test that validator accepts historical dates."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    validator("1850-01-01")
    validator("1900-06-15")
    validator("1000-01-01")


def test_date_validator_future_dates():
    """Test that validator accepts future dates."""
    validator = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")

    validator("2100-01-01")
    validator("2500-12-31")
    validator("3000-06-15")
