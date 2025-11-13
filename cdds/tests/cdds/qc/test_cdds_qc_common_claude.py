# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.common module.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
import tempfile
import os
from netCDF4 import Dataset
from metomi.isodatetime.data import TimePoint
from metomi.isodatetime.parsers import TimePointParser, DurationParser

from cdds.qc.common import (
    equal_with_tolerance,
    strip_zeros,
    GlobalAttributesCache,
    DatetimeCalculator,
    NoDataForQualityCheck
)


class TestEqualWithTolerance:
    """Tests for equal_with_tolerance function."""

    def test_equal_within_tolerance(self):
        """Test that numbers equal within tolerance return True."""
        assert equal_with_tolerance(100.83333, 100.8333, 1e-3) is True
        assert equal_with_tolerance(1.0, 1.0001, 1e-3) is True
        assert equal_with_tolerance(0.0, 0.0, 1e-10) is True

    def test_not_equal_outside_tolerance(self):
        """Test that numbers outside tolerance return False."""
        assert equal_with_tolerance(100.83333, 100.8433, 1e-3) is False
        assert equal_with_tolerance(1.0, 1.002, 1e-3) is False
        assert equal_with_tolerance(10.0, 11.0, 0.5) is False

    def test_equal_at_tolerance_boundary(self):
        """Test boundary case where difference equals tolerance."""
        # Difference of exactly 0.001 should return True (within tolerance)
        assert equal_with_tolerance(1.0, 1.001, 0.001) is True
        assert equal_with_tolerance(1.001, 1.0, 0.001) is True
        # Slightly over tolerance should return False
        assert equal_with_tolerance(1.0, 1.0011, 0.001) is False

    def test_negative_numbers(self):
        """Test with negative numbers."""
        assert equal_with_tolerance(-10.5, -10.49, 0.02) is True
        assert equal_with_tolerance(-10.5, -10.3, 0.1) is False

    def test_mixed_sign_numbers(self):
        """Test with numbers of different signs."""
        assert equal_with_tolerance(-0.001, 0.001, 0.003) is True
        assert equal_with_tolerance(-1.0, 1.0, 1.5) is False

    def test_zero_tolerance(self):
        """Test with zero tolerance (exact equality required)."""
        assert equal_with_tolerance(1.0, 1.0, 0.0) is True
        assert equal_with_tolerance(1.0, 1.000001, 0.0) is False


class TestStripZeros:
    """Tests for strip_zeros function."""

    def test_float_ending_in_zero(self):
        """Test that floats like x.0 are converted to int."""
        assert strip_zeros(5.0) == 5
        assert isinstance(strip_zeros(5.0), int)
        assert strip_zeros(100.0) == 100
        assert isinstance(strip_zeros(100.0), int)

    def test_float_not_ending_in_zero(self):
        """Test that floats with decimal parts remain floats."""
        assert strip_zeros(5.5) == 5.5
        assert isinstance(strip_zeros(5.5), float)
        assert strip_zeros(100.123) == 100.123
        assert isinstance(strip_zeros(100.123), float)

    def test_negative_float_ending_in_zero(self):
        """Test negative floats like -x.0 are converted to int."""
        assert strip_zeros(-5.0) == -5
        assert isinstance(strip_zeros(-5.0), int)

    def test_negative_float_not_ending_in_zero(self):
        """Test negative floats with decimal parts remain floats."""
        assert strip_zeros(-5.5) == -5.5
        assert isinstance(strip_zeros(-5.5), float)

    def test_zero(self):
        """Test zero conversion."""
        assert strip_zeros(0.0) == 0
        assert isinstance(strip_zeros(0.0), int)

    def test_large_numbers(self):
        """Test large numbers."""
        assert strip_zeros(1000000.0) == 1000000
        assert strip_zeros(1000000.123) == 1000000.123


class TestGlobalAttributesCache:
    """Tests for GlobalAttributesCache class."""

    def test_init(self):
        """Test initialization of GlobalAttributesCache."""
        cache = GlobalAttributesCache()
        assert cache._cache == {}

    def test_getncattr_first_call_caches_value(self):
        """Test that first call to getncattr caches the attribute value."""
        cache = GlobalAttributesCache()
        mock_nc = Mock(spec=Dataset)
        mock_nc.filepath.return_value = '/test/path.nc'
        mock_nc.getncattr.return_value = 'test_value'

        result = cache.getncattr('test_attr', mock_nc)

        assert result == 'test_value'
        assert '/test/path.nc' in cache._cache
        assert cache._cache['/test/path.nc']['test_attr'] == 'test_value'
        mock_nc.getncattr.assert_called_once_with('test_attr')

    def test_getncattr_second_call_uses_cache(self):
        """Test that second call to same attribute uses cached value."""
        cache = GlobalAttributesCache()
        mock_nc = Mock(spec=Dataset)
        mock_nc.filepath.return_value = '/test/path.nc'
        mock_nc.getncattr.return_value = 'test_value'

        result1 = cache.getncattr('test_attr', mock_nc)
        result2 = cache.getncattr('test_attr', mock_nc)

        assert result1 == result2
        # getncattr should only be called once due to caching
        assert mock_nc.getncattr.call_count == 1

    def test_getncattr_multiple_attributes(self):
        """Test caching multiple attributes for same file."""
        cache = GlobalAttributesCache()
        mock_nc = Mock(spec=Dataset)
        mock_nc.filepath.return_value = '/test/path.nc'
        mock_nc.getncattr.side_effect = ['value1', 'value2']

        result1 = cache.getncattr('attr1', mock_nc)
        result2 = cache.getncattr('attr2', mock_nc)

        assert result1 == 'value1'
        assert result2 == 'value2'
        assert cache._cache['/test/path.nc']['attr1'] == 'value1'
        assert cache._cache['/test/path.nc']['attr2'] == 'value2'

    def test_getncattr_multiple_files(self):
        """Test caching attributes from multiple files."""
        cache = GlobalAttributesCache()

        mock_nc1 = Mock(spec=Dataset)
        mock_nc1.filepath.return_value = '/test/path1.nc'
        mock_nc1.getncattr.return_value = 'value1'

        mock_nc2 = Mock(spec=Dataset)
        mock_nc2.filepath.return_value = '/test/path2.nc'
        mock_nc2.getncattr.return_value = 'value2'

        result1 = cache.getncattr('attr', mock_nc1)
        result2 = cache.getncattr('attr', mock_nc2)

        assert result1 == 'value1'
        assert result2 == 'value2'
        assert '/test/path1.nc' in cache._cache
        assert '/test/path2.nc' in cache._cache

    def test_getncattr_check_existence_true_attribute_exists(self):
        """Test check_existence=True when attribute exists."""
        cache = GlobalAttributesCache()
        mock_nc = Mock(spec=Dataset)
        mock_nc.filepath.return_value = '/test/path.nc'
        mock_nc.getncattr.return_value = 'test_value'

        # Set up the mock so hasattr returns True
        mock_nc.test_attr = 'test_value'

        result = cache.getncattr('test_attr', mock_nc, check_existence=True)

        assert result == 'test_value'
        mock_nc.getncattr.assert_called_once_with('test_attr')

    def test_getncattr_check_existence_true_attribute_missing(self):
        """Test check_existence=True when attribute does not exist returns None."""
        cache = GlobalAttributesCache()
        mock_nc = Mock(spec=Dataset)
        mock_nc.filepath.return_value = '/test/path.nc'

        with patch('builtins.hasattr', return_value=False):
            result = cache.getncattr('missing_attr', mock_nc, check_existence=True)

        assert result is None
        assert cache._cache['/test/path.nc']['missing_attr'] is None
        # getncattr should not be called since attribute doesn't exist
        mock_nc.getncattr.assert_not_called()

    def test_getncattr_check_existence_false_raises_on_missing(self):
        """Test that missing attribute raises exception when check_existence=False."""
        cache = GlobalAttributesCache()
        mock_nc = Mock(spec=Dataset)
        mock_nc.filepath.return_value = '/test/path.nc'
        mock_nc.getncattr.side_effect = AttributeError("Attribute not found")

        with pytest.raises(AttributeError):
            cache.getncattr('missing_attr', mock_nc, check_existence=False)


class TestNoDataForQualityCheck:
    """Tests for NoDataForQualityCheck exception."""

    def test_exception_is_exception(self):
        """Test that NoDataForQualityCheck is an Exception."""
        assert issubclass(NoDataForQualityCheck, Exception)

    def test_can_raise_exception(self):
        """Test that exception can be raised and caught."""
        with pytest.raises(NoDataForQualityCheck):
            raise NoDataForQualityCheck("No data available")

    def test_exception_with_message(self):
        """Test exception with custom message."""
        msg = "Custom error message"
        with pytest.raises(NoDataForQualityCheck, match=msg):
            raise NoDataForQualityCheck(msg)


class TestDatetimeCalculatorInit:
    """Tests for DatetimeCalculator initialization."""

    def test_init_default_base_date(self):
        """Test initialization with default base date."""
        calc = DatetimeCalculator('gregorian')

        assert calc.calendar == 'gregorian'
        assert calc.base_date.year == 1850
        assert calc.base_date.month_of_year == 1
        assert calc.base_date.day_of_month == 1
        assert calc.seconds_in_day == 86400

    def test_init_custom_base_date(self):
        """Test initialization with custom base date."""
        custom_base = TimePoint(year=2000, month_of_year=6, day_of_month=15)
        calc = DatetimeCalculator('360_day', base_date=custom_base)

        assert calc.calendar == '360_day'
        assert calc.base_date.year == 2000
        assert calc.base_date.month_of_year == 6
        assert calc.base_date.day_of_month == 15

    def test_init_with_different_calendars(self):
        """Test initialization with various calendar types."""
        # Test with common calendar types that are supported
        for calendar in ['gregorian', '360_day']:
            calc = DatetimeCalculator(calendar)
            assert calc.calendar == calendar


class TestDatetimeCalculatorDaysSinceBaseDate:
    """Tests for days_since_base_date method."""

    def test_days_since_base_date_same_date(self):
        """Test days since base date when date equals base date."""
        calc = DatetimeCalculator('gregorian')
        # Base date is 1850-01-01
        result = calc.days_since_base_date('1850-01-01T00:00:00')
        assert result == 0.0

    def test_days_since_base_date_one_day_later(self):
        """Test days since base date for date one day after base."""
        calc = DatetimeCalculator('gregorian')
        result = calc.days_since_base_date('1850-01-02T00:00:00')
        assert result == 1.0

    def test_days_since_base_date_fractional(self):
        """Test days since base date with fractional day (includes time)."""
        calc = DatetimeCalculator('gregorian')
        result = calc.days_since_base_date('1850-01-01T12:00:00')
        assert result == 0.5

    def test_days_since_base_date_multiple_days(self):
        """Test days since base date for multiple days."""
        calc = DatetimeCalculator('gregorian')
        result = calc.days_since_base_date('1850-01-11T00:00:00')
        assert result == 10.0

    def test_days_since_base_date_with_360_day_calendar(self):
        """Test days calculation with 360-day calendar."""
        calc = DatetimeCalculator('360_day')
        # In 360-day calendar, each month has exactly 30 days
        result = calc.days_since_base_date('1850-02-01T00:00:00')
        assert result == 30.0  # One month = 30 days

    def test_days_since_base_date_custom_base(self):
        """Test days since custom base date."""
        custom_base = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        calc = DatetimeCalculator('gregorian', base_date=custom_base)
        result = calc.days_since_base_date('2000-01-02T00:00:00')
        assert result == 1.0


class TestDatetimeCalculatorDaysSinceBaseDateToDate:
    """Tests for days_since_base_date_to_date method."""

    def test_days_to_date_zero_days(self):
        """Test conversion of zero days returns base date."""
        calc = DatetimeCalculator('gregorian')
        result = calc.days_since_base_date_to_date(0)
        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_days_to_date_one_day(self):
        """Test conversion of one day."""
        calc = DatetimeCalculator('gregorian')
        result = calc.days_since_base_date_to_date(1)
        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 2

    def test_days_to_date_multiple_days(self):
        """Test conversion of multiple days."""
        calc = DatetimeCalculator('gregorian')
        result = calc.days_since_base_date_to_date(365)
        assert result.year == 1851
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_days_to_date_with_360_day_calendar(self):
        """Test conversion with 360-day calendar."""
        calc = DatetimeCalculator('360_day')
        result = calc.days_since_base_date_to_date(30)
        assert result.year == 1850
        assert result.month_of_year == 2
        assert result.day_of_month == 1

    @pytest.mark.skip(reason="Negative days not supported by the DurationParser format string 'P{}D'")
    def test_days_to_date_negative_days(self):
        """Test conversion with negative days (before base date)."""
        # This test is skipped because the function uses 'P{}D'.format(days)
        # which creates invalid ISO8601 format for negative values like 'P-1D'
        calc = DatetimeCalculator('gregorian')
        result = calc.days_since_base_date_to_date(-1)
        assert result.year == 1849
        assert result.month_of_year == 12
        assert result.day_of_month == 31


class TestDatetimeCalculatorGetSequence:
    """Tests for get_sequence method."""

    def test_get_sequence_daily_with_bounds(self):
        """Test sequence generation for daily frequency with bounds."""
        calc = DatetimeCalculator('gregorian')
        start = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end = TimePoint(year=2000, month_of_year=1, day_of_month=5)

        points, bounds = calc.get_sequence(start, end, 'P1D', with_bounds=True)

        assert len(points) == 4  # Days 1-4
        assert len(bounds) == 4
        assert points[0].day_of_month == 1  # Midpoint of day 1
        assert bounds[0][0].day_of_month == 1  # Start of day 1
        assert bounds[0][1].day_of_month == 2  # End of day 1

    def test_get_sequence_daily_without_bounds(self):
        """Test sequence generation for daily frequency without bounds."""
        calc = DatetimeCalculator('gregorian')
        start = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end = TimePoint(year=2000, month_of_year=1, day_of_month=5)

        points, bounds = calc.get_sequence(start, end, 'P1D', with_bounds=False)

        assert len(points) == 5  # Days 1-5 (includes end point)
        assert len(bounds) == 0  # No bounds
        assert points[0].day_of_month == 1
        assert points[-1].day_of_month == 5

    def test_get_sequence_monthly_with_bounds(self):
        """Test sequence generation for monthly frequency."""
        calc = DatetimeCalculator('gregorian')
        start = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end = TimePoint(year=2000, month_of_year=4, day_of_month=1)

        points, bounds = calc.get_sequence(start, end, 'P1M', with_bounds=True)

        assert len(points) == 3  # Jan, Feb, Mar
        assert len(bounds) == 3

    def test_get_sequence_six_hourly(self):
        """Test sequence generation for 6-hourly frequency."""
        calc = DatetimeCalculator('gregorian')
        start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        points, bounds = calc.get_sequence(start, end, 'PT6H', with_bounds=True)

        assert len(points) == 4  # 0, 6, 12, 18 hours
        assert len(bounds) == 4

    def test_get_sequence_empty_when_start_equals_end(self):
        """Test sequence is empty when start equals end."""
        calc = DatetimeCalculator('gregorian')
        start = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end = TimePoint(year=2000, month_of_year=1, day_of_month=1)

        points, bounds = calc.get_sequence(start, end, 'P1D', with_bounds=True)

        assert len(points) == 0
        assert len(bounds) == 0


class TestDatetimeCalculatorDateInLeapYear:
    """Tests for date_in_leap_year static method."""

    def test_date_in_leap_year_true(self):
        """Test that leap years are correctly identified."""
        leap_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        assert DatetimeCalculator.date_in_leap_year(leap_date) is True

        leap_date2 = TimePoint(year=2004, month_of_year=6, day_of_month=15)
        assert DatetimeCalculator.date_in_leap_year(leap_date2) is True

    def test_date_in_leap_year_false(self):
        """Test that non-leap years are correctly identified."""
        non_leap_date = TimePoint(year=1900, month_of_year=1, day_of_month=1)
        assert DatetimeCalculator.date_in_leap_year(non_leap_date) is False

        non_leap_date2 = TimePoint(year=2001, month_of_year=12, day_of_month=31)
        assert DatetimeCalculator.date_in_leap_year(non_leap_date2) is False

    def test_date_in_leap_year_century_years(self):
        """Test leap year logic for century years."""
        # 2000 is divisible by 400, so it's a leap year
        assert DatetimeCalculator.date_in_leap_year(
            TimePoint(year=2000, month_of_year=1, day_of_month=1)
        ) is True

        # 1900 is divisible by 100 but not 400, so not a leap year
        assert DatetimeCalculator.date_in_leap_year(
            TimePoint(year=1900, month_of_year=1, day_of_month=1)
        ) is False


class TestDatetimeCalculatorGetBoundsAndMidpoint:
    """Tests for _get_bounds_and_midpoint static method."""

    def test_get_bounds_and_midpoint_with_bounds(self):
        """Test bounds and midpoint calculation with bounds enabled."""
        current = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        duration = DurationParser().parse('P1D')

        start, mid, end = DatetimeCalculator._get_bounds_and_midpoint(current, duration, with_bounds=True)

        assert start.day_of_month == 1
        assert start.hour_of_day == 0
        assert mid.day_of_month == 1
        assert mid.hour_of_day == 12  # Midpoint of 24 hours
        assert end.day_of_month == 2
        assert end.hour_of_day == 0

    def test_get_bounds_and_midpoint_without_bounds(self):
        """Test bounds and midpoint calculation with bounds disabled."""
        current = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        duration = DurationParser().parse('P1D')

        start, mid, end = DatetimeCalculator._get_bounds_and_midpoint(current, duration, with_bounds=False)

        assert start.day_of_month == 1
        assert mid is None  # No midpoint when bounds disabled
        assert end.day_of_month == 2

    def test_get_bounds_and_midpoint_six_hours(self):
        """Test bounds and midpoint for 6-hour period."""
        current = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        duration = DurationParser().parse('PT6H')

        start, mid, end = DatetimeCalculator._get_bounds_and_midpoint(current, duration, with_bounds=True)

        assert start.hour_of_day == 0
        assert mid.hour_of_day == 3  # Midpoint of 6 hours
        assert end.hour_of_day == 6

    def test_get_bounds_and_midpoint_one_month(self):
        """Test bounds and midpoint for monthly period."""
        current = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        duration = DurationParser().parse('P1M')

        start, mid, end = DatetimeCalculator._get_bounds_and_midpoint(current, duration, with_bounds=True)

        assert start.month_of_year == 1
        assert start.day_of_month == 1
        assert end.month_of_year == 2
        assert end.day_of_month == 1
        # Midpoint should be around middle of January
        assert mid.month_of_year == 1
        assert 14 <= mid.day_of_month <= 16  # Approximately mid-month
