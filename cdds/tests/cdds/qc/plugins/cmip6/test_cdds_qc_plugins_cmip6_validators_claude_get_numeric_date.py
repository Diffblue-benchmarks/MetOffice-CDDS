# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the get_numeric_date function in cdds.qc.plugins.cmip6.validators module.
"""
import pytest
import cf_units
import cftime as cft
import numpy as np

from cdds.qc.plugins.cmip6.validators import get_numeric_date
from cdds.common.validation import ValidationError


class TestGetNumericDate:
    """Tests for get_numeric_date function."""

    def test_get_numeric_date_full_date_standard_calendar(self):
        """Test get_numeric_date with full date (year, month, day) in standard calendar."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2000, 1, 1)
        result = get_numeric_date(calendar, dates)

        # Verify the result is a numeric type (int, float, or numpy numeric type)
        assert isinstance(result, (int, float, np.integer, np.floating))

        # Verify the calculation: 2000-01-01 is 150 years after 1850-01-01
        # Exact calculation: from 1850-01-01 to 2000-01-01
        expected = cft.date2num(cft.datetime(2000, 1, 1, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_year_only(self):
        """Test get_numeric_date with only year (padded with month=1, day=1)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2000,)
        result = get_numeric_date(calendar, dates)

        # Should be padded to (2000, 1, 1)
        expected = cft.date2num(cft.datetime(2000, 1, 1, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_year_month_only(self):
        """Test get_numeric_date with year and month (padded with day=1)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2000, 6)
        result = get_numeric_date(calendar, dates)

        # Should be padded to (2000, 6, 1)
        expected = cft.date2num(cft.datetime(2000, 6, 1, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_with_time_components(self):
        """Test get_numeric_date with date and time components (year, month, day, hour, minute, second)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2000, 6, 15, 12, 30, 45)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 6, 15, 12, 30, 45, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_360_day_calendar_valid(self):
        """Test get_numeric_date with 360_day calendar and day <= 30."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='360_day')
        dates = (2000, 6, 30)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 6, 30, calendar='360_day'),
                                'days since 1850-01-01', '360_day')
        assert result == expected

    def test_get_numeric_date_360_day_calendar_invalid_day_31(self):
        """Test get_numeric_date with 360_day calendar raises error when day > 30."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='360_day')
        dates = (2000, 6, 31)

        with pytest.raises(ValidationError) as exc_info:
            get_numeric_date(calendar, dates)
        assert "A month cannot have more than 30 days" in str(exc_info.value)

    def test_get_numeric_date_360_day_calendar_invalid_day_32(self):
        """Test get_numeric_date with 360_day calendar raises error when day = 32."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='360_day')
        dates = (2000, 1, 32)

        with pytest.raises(ValidationError) as exc_info:
            get_numeric_date(calendar, dates)
        assert "A month cannot have more than 30 days" in str(exc_info.value)

    def test_get_numeric_date_360_day_calendar_day_1_valid(self):
        """Test get_numeric_date with 360_day calendar and day = 1 (valid)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='360_day')
        dates = (2000, 12, 1)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 12, 1, calendar='360_day'),
                                'days since 1850-01-01', '360_day')
        assert result == expected

    def test_get_numeric_date_noleap_calendar(self):
        """Test get_numeric_date with noleap (365_day) calendar."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='noleap')
        dates = (2000, 2, 28)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 2, 28, calendar='noleap'),
                                'days since 1850-01-01', 'noleap')
        assert result == expected

    def test_get_numeric_date_all_leap_calendar(self):
        """Test get_numeric_date with all_leap (366_day) calendar."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='all_leap')
        dates = (2000, 2, 29)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 2, 29, calendar='all_leap'),
                                'days since 1850-01-01', 'all_leap')
        assert result == expected

    def test_get_numeric_date_gregorian_calendar(self):
        """Test get_numeric_date with gregorian calendar."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='gregorian')
        dates = (2000, 12, 31)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 12, 31, calendar='gregorian'),
                                'days since 1850-01-01', 'gregorian')
        assert result == expected

    def test_get_numeric_date_string_inputs(self):
        """Test get_numeric_date with string inputs (should be converted to int)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = ('2000', '6', '15')
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 6, 15, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_mixed_string_int_inputs(self):
        """Test get_numeric_date with mixed string and int inputs."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = ('2000', 6, '15')
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 6, 15, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_list_input(self):
        """Test get_numeric_date with list input instead of tuple."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = [2000, 6, 15]
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 6, 15, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_reference_date_1850(self):
        """Test get_numeric_date with date equal to reference date (1850-01-01)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (1850, 1, 1)
        result = get_numeric_date(calendar, dates)

        # Should be 0.0 (reference date)
        expected = cft.date2num(cft.datetime(1850, 1, 1, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected
        assert result == 0.0

    def test_get_numeric_date_before_reference_date(self):
        """Test get_numeric_date with date before reference date (negative result)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (1800, 1, 1)
        result = get_numeric_date(calendar, dates)

        # Should be negative
        assert result < 0
        expected = cft.date2num(cft.datetime(1800, 1, 1, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_leap_year_feb_29(self):
        """Test get_numeric_date with Feb 29 in leap year (standard calendar)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2000, 2, 29)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 2, 29, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_end_of_year(self):
        """Test get_numeric_date with end of year date."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (1999, 12, 31)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(1999, 12, 31, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_with_hour_minute(self):
        """Test get_numeric_date with hour and minute components."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2000, 6, 15, 12, 30)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 6, 15, 12, 30, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_midnight(self):
        """Test get_numeric_date with midnight time (00:00:00)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2000, 1, 1, 0, 0, 0)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 1, 1, 0, 0, 0, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_end_of_day(self):
        """Test get_numeric_date with end of day time (23:59:59)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2000, 12, 31, 23, 59, 59)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 12, 31, 23, 59, 59, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected

    def test_get_numeric_date_360_day_year_only_padded(self):
        """Test get_numeric_date with 360_day calendar and only year (padded to day=1, valid)."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='360_day')
        dates = (2000,)
        result = get_numeric_date(calendar, dates)

        # Should be padded to (2000, 1, 1) which is valid for 360_day
        expected = cft.date2num(cft.datetime(2000, 1, 1, calendar='360_day'),
                                'days since 1850-01-01', '360_day')
        assert result == expected

    def test_get_numeric_date_julian_calendar(self):
        """Test get_numeric_date with julian calendar."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='julian')
        dates = (2000, 6, 15)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2000, 6, 15, calendar='julian'),
                                'days since 1850-01-01', 'julian')
        assert result == expected

    def test_get_numeric_date_proleptic_gregorian_calendar(self):
        """Test get_numeric_date with proleptic_gregorian calendar."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='proleptic_gregorian')
        dates = (1500, 6, 15)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(1500, 6, 15, calendar='proleptic_gregorian'),
                                'days since 1850-01-01', 'proleptic_gregorian')
        assert result == expected

    def test_get_numeric_date_far_future(self):
        """Test get_numeric_date with far future date."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (2100, 12, 31)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(2100, 12, 31, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected
        # Should be a large positive number
        assert result > 90000  # Approximately 250+ years

    def test_get_numeric_date_early_19th_century(self):
        """Test get_numeric_date with early 19th century date."""
        calendar = cf_units.Unit('days since 1850-01-01', calendar='standard')
        dates = (1851, 1, 1)
        result = get_numeric_date(calendar, dates)

        expected = cft.date2num(cft.datetime(1851, 1, 1, calendar='standard'),
                                'days since 1850-01-01', 'standard')
        assert result == expected
        # Should be approximately 365 days (one year after reference)
        assert 364 < result < 366
