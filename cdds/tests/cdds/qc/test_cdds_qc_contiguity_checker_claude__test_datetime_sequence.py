# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.contiguity_checker.CollectionsCheck._test_datetime_sequence method.
"""
import pytest
from unittest.mock import Mock
from metomi.isodatetime.data import TimePoint

from cdds.qc.contiguity_checker import CollectionsCheck
from cdds.qc.common import DatetimeCalculator
from cdds.qc.constants import TIME_TOLERANCE


class TestTestDatetimeSequence:
    """Tests for CollectionsCheck._test_datetime_sequence method."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock request object."""
        request = Mock()
        request.metadata.calendar = 'gregorian'
        request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        request.data.start_date = '2000-01-01T00:00:00Z'
        request.data.end_date = '2000-12-31T23:59:59Z'
        request.misc.atmos_timestep = None
        return request

    @pytest.fixture
    def checker(self, mock_request):
        """Create a CollectionsCheck instance."""
        return CollectionsCheck(mock_request)

    @pytest.fixture
    def calc(self):
        """Create a DatetimeCalculator for computing expected values."""
        return DatetimeCalculator('gregorian', TimePoint(year=1850, month_of_year=1, day_of_month=1))

    def test_returns_none_when_values_match_exactly(self, checker, calc):
        """Test that method returns None when tested_value matches reference exactly."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        tested_value = calc.days_since_base_date('2000-01-01T00:00Z')
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is None

    def test_returns_none_when_within_tolerance(self, checker, calc):
        """Test that method returns None when values are within tolerance."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=12, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-01-01T12:00Z')

        # Add a tiny difference within TIME_TOLERANCE
        tested_value = reference_value + (TIME_TOLERANCE * 0.5)
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is None

    def test_returns_none_at_tolerance_boundary(self, checker, calc):
        """Test that method returns None when difference equals tolerance (boundary case)."""
        reference_datetime = TimePoint(year=2000, month_of_year=6, day_of_month=15, hour_of_day=18, minute_of_hour=30)
        reference_value = calc.days_since_base_date('2000-06-15T18:30Z')

        # Very close to tolerance boundary (using 0.999 to avoid floating-point issues)
        tested_value = reference_value + (TIME_TOLERANCE * 0.999)
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        # Should return None (within tolerance)
        assert result is None

    def test_returns_error_when_exceeds_tolerance(self, checker, calc):
        """Test that method returns error message when difference exceeds tolerance."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-01-01T00:00Z')

        # Exceed tolerance
        tested_value = reference_value + (TIME_TOLERANCE * 2)
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is not None
        assert 'Test: ' in result
        assert 'does not correspond to reference value' in result

    def test_error_message_includes_msg_prefix(self, checker, calc):
        """Test that error message includes the provided msg_prefix."""
        reference_datetime = TimePoint(year=2000, month_of_year=3, day_of_month=10, hour_of_day=6, minute_of_hour=0)
        tested_value = calc.days_since_base_date('2000-01-01T00:00Z')  # Wrong value
        msg_prefix = 'Time axis value '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is not None
        assert result.startswith('Time axis value ')

    def test_error_message_includes_tested_value(self, checker, calc):
        """Test that error message includes the tested_value."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=5, hour_of_day=0, minute_of_hour=0)
        tested_value = 12345.678
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is not None
        assert '12345.678' in result

    def test_error_message_includes_reference_datetime(self, checker, calc):
        """Test that error message includes the reference_datetime."""
        reference_datetime = TimePoint(year=2000, month_of_year=7, day_of_month=20, hour_of_day=14, minute_of_hour=30)
        tested_value = 12345.0
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is not None
        assert '2000' in result
        # Should contain some representation of the reference datetime

    def test_error_message_includes_difference(self, checker, calc):
        """Test that error message includes the difference in days."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-01-01T00:00Z')
        tested_value = reference_value + 5.0  # 5 days off
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is not None
        assert 'difference' in result
        assert '5' in result  # Should mention the 5-day difference

    def test_uses_custom_tolerance_when_provided(self, checker, calc):
        """Test that custom tolerance parameter is respected."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-01-01T00:00Z')

        # Set custom tolerance larger than default
        custom_tolerance = TIME_TOLERANCE * 10
        tested_value = reference_value + (TIME_TOLERANCE * 5)  # Would fail with default tolerance
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix, tolerance=custom_tolerance)

        # Should pass with custom tolerance
        assert result is None

    def test_custom_tolerance_boundary(self, checker, calc):
        """Test behavior at custom tolerance boundary."""
        reference_datetime = TimePoint(year=2000, month_of_year=2, day_of_month=14, hour_of_day=12, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-02-14T12:00Z')

        custom_tolerance = 0.1  # 0.1 days
        tested_value = reference_value + 0.1
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix, tolerance=custom_tolerance)

        # At boundary, should pass
        assert result is None

    def test_custom_tolerance_exceeded(self, checker, calc):
        """Test that exceeding custom tolerance returns error."""
        reference_datetime = TimePoint(year=2000, month_of_year=2, day_of_month=14, hour_of_day=12, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-02-14T12:00Z')

        custom_tolerance = 0.1  # 0.1 days
        tested_value = reference_value + 0.11  # Slightly over
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix, tolerance=custom_tolerance)

        # Should fail
        assert result is not None

    def test_handles_negative_difference(self, checker, calc):
        """Test that method handles tested_value less than reference."""
        reference_datetime = TimePoint(year=2000, month_of_year=5, day_of_month=10, hour_of_day=0, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-05-10T00:00Z')

        # tested_value is less than reference
        tested_value = reference_value - (TIME_TOLERANCE * 2)
        msg_prefix = 'Test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is not None
        # Difference should be negative in message
        assert 'difference' in result

    def test_handles_leap_year_dates(self, checker, calc):
        """Test with dates in leap year (2000 is a leap year)."""
        # February 29, 2000 (leap year)
        reference_datetime = TimePoint(year=2000, month_of_year=2, day_of_month=29, hour_of_day=12, minute_of_hour=0)
        tested_value = calc.days_since_base_date('2000-02-29T12:00Z')
        msg_prefix = 'Leap year test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is None

    def test_handles_end_of_year_dates(self, checker, calc):
        """Test with end of year dates."""
        reference_datetime = TimePoint(year=2000, month_of_year=12, day_of_month=31, hour_of_day=23, minute_of_hour=59)
        tested_value = calc.days_since_base_date('2000-12-31T23:59Z')
        msg_prefix = 'End of year: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is None

    def test_handles_beginning_of_year_dates(self, checker, calc):
        """Test with beginning of year dates."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        tested_value = calc.days_since_base_date('2000-01-01T00:00Z')
        msg_prefix = 'Start of year: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is None

    def test_handles_midday_times(self, checker, calc):
        """Test with midday (12:00) times."""
        reference_datetime = TimePoint(year=2000, month_of_year=6, day_of_month=15, hour_of_day=12, minute_of_hour=0)
        tested_value = calc.days_since_base_date('2000-06-15T12:00Z')
        msg_prefix = 'Midday: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is None

    def test_empty_msg_prefix(self, checker, calc):
        """Test with empty msg_prefix."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        tested_value = calc.days_since_base_date('2000-01-01T00:00Z') + 1.0  # Wrong
        msg_prefix = ''

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        # Should still work, just no prefix
        assert result is not None
        assert 'does not correspond to reference value' in result

    def test_different_calendar_360_day(self):
        """Test with 360-day calendar."""
        request = Mock()
        request.metadata.calendar = '360_day'
        request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        request.data.start_date = '2000-01-01T00:00:00Z'
        request.data.end_date = '2000-12-31T23:59:59Z'
        request.misc.atmos_timestep = None

        checker_360 = CollectionsCheck(request)
        calc_360 = DatetimeCalculator('360_day', TimePoint(year=1850, month_of_year=1, day_of_month=1))

        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=15, hour_of_day=0, minute_of_hour=0)
        tested_value = calc_360.days_since_base_date('2000-01-15T00:00Z')
        msg_prefix = '360-day: '

        result = checker_360._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is None

    def test_converts_reference_datetime_using_strftime(self, checker, calc):
        """Test that reference_datetime is converted using strftime with correct format."""
        # The method uses strftime('%Y-%m-%dT%H:%MZ') format
        reference_datetime = TimePoint(year=2000, month_of_year=3, day_of_month=7, hour_of_day=14, minute_of_hour=45)

        # Calculate what the converted value should be
        expected_value = calc.days_since_base_date('2000-03-07T14:45Z')
        tested_value = expected_value
        msg_prefix = 'Format test: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        # Should match
        assert result is None

    def test_very_small_tolerance(self, checker, calc):
        """Test with very small custom tolerance."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-01-01T00:00Z')

        very_small_tolerance = 1e-10
        tested_value = reference_value + (very_small_tolerance * 0.5)
        msg_prefix = 'Small tolerance: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix, tolerance=very_small_tolerance)

        assert result is None

    def test_large_difference(self, checker, calc):
        """Test with large difference between values."""
        reference_datetime = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        reference_value = calc.days_since_base_date('2000-01-01T00:00Z')

        # 100 days off
        tested_value = reference_value + 100.0
        msg_prefix = 'Large diff: '

        result = checker._test_datetime_sequence(reference_datetime, tested_value, msg_prefix)

        assert result is not None
        assert '100' in result  # Should mention the large difference
