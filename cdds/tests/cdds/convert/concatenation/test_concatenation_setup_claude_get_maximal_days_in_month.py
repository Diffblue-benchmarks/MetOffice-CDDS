# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.get_maximal_days_in_month
"""
import pytest
from metomi.isodatetime.data import Calendar

from cdds.convert.concatenation.concatenation_setup import get_maximal_days_in_month


class TestGetMaximalDaysInMonth:
    """Tests for the get_maximal_days_in_month function."""

    def setup_method(self):
        """Set up test fixtures."""
        # Use standard calendar for tests
        Calendar.default().set_mode('gregorian')

    def test_get_maximal_days_in_month_january(self):
        """Test that January has 31 days."""
        result = get_maximal_days_in_month('200501')
        assert result == 31

    def test_get_maximal_days_in_month_february_non_leap_year(self):
        """Test that February in non-leap year has 28 days."""
        result = get_maximal_days_in_month('201902')
        assert result == 28

    def test_get_maximal_days_in_month_february_leap_year(self):
        """Test that February in leap year has 29 days."""
        result = get_maximal_days_in_month('202002')
        assert result == 29

    def test_get_maximal_days_in_month_march(self):
        """Test that March has 31 days."""
        result = get_maximal_days_in_month('200503')
        assert result == 31

    def test_get_maximal_days_in_month_april(self):
        """Test that April has 30 days."""
        result = get_maximal_days_in_month('200504')
        assert result == 30

    def test_get_maximal_days_in_month_may(self):
        """Test that May has 31 days."""
        result = get_maximal_days_in_month('200505')
        assert result == 31

    def test_get_maximal_days_in_month_june(self):
        """Test that June has 30 days."""
        result = get_maximal_days_in_month('200506')
        assert result == 30

    def test_get_maximal_days_in_month_july(self):
        """Test that July has 31 days."""
        result = get_maximal_days_in_month('200507')
        assert result == 31

    def test_get_maximal_days_in_month_august(self):
        """Test that August has 31 days."""
        result = get_maximal_days_in_month('200508')
        assert result == 31

    def test_get_maximal_days_in_month_september(self):
        """Test that September has 30 days."""
        result = get_maximal_days_in_month('200509')
        assert result == 30

    def test_get_maximal_days_in_month_october(self):
        """Test that October has 31 days."""
        result = get_maximal_days_in_month('200510')
        assert result == 31

    def test_get_maximal_days_in_month_november(self):
        """Test that November has 30 days."""
        result = get_maximal_days_in_month('200511')
        assert result == 30

    def test_get_maximal_days_in_month_december(self):
        """Test that December has 31 days."""
        result = get_maximal_days_in_month('200512')
        assert result == 31

    def test_get_maximal_days_in_month_year_only_uses_default(self):
        """Test that year-only string uses default month (December)."""
        result = get_maximal_days_in_month('2005')
        # Default month is 12 (December), which has 31 days
        assert result == 31

    def test_get_maximal_days_in_month_year_only_custom_default(self):
        """Test year-only string with custom default month."""
        # February in non-leap year with explicit default_month
        result = get_maximal_days_in_month('2019', default_month=2)
        assert result == 28

        # April with explicit default_month
        result = get_maximal_days_in_month('2005', default_month=4)
        assert result == 30

    def test_get_maximal_days_in_month_leap_year_2000(self):
        """Test leap year 2000 (century year divisible by 400)."""
        result = get_maximal_days_in_month('200002')
        assert result == 29

    def test_get_maximal_days_in_month_non_leap_year_1900(self):
        """Test non-leap year 1900 (century year not divisible by 400)."""
        result = get_maximal_days_in_month('190002')
        assert result == 28

    def test_get_maximal_days_in_month_leap_year_2016(self):
        """Test typical leap year 2016."""
        result = get_maximal_days_in_month('201602')
        assert result == 29

    def test_get_maximal_days_in_month_leap_year_2024(self):
        """Test leap year 2024."""
        result = get_maximal_days_in_month('202402')
        assert result == 29

    def test_get_maximal_days_in_month_non_leap_year_2100(self):
        """Test non-leap year 2100 (century year not divisible by 400)."""
        result = get_maximal_days_in_month('210002')
        assert result == 28

    def test_get_maximal_days_in_month_leap_year_2400(self):
        """Test leap year 2400 (century year divisible by 400)."""
        result = get_maximal_days_in_month('240002')
        assert result == 29

    def test_get_maximal_days_in_month_with_daily_format(self):
        """Test with full date string (YYYYMMDD format)."""
        # Should extract year and month, ignore day
        result = get_maximal_days_in_month('20050415')
        assert result == 30  # April has 30 days

    def test_get_maximal_days_in_month_with_time_component(self):
        """Test with date and time string (YYYYMMDDHHMMSS format)."""
        # Should extract year and month from first 6 characters
        result = get_maximal_days_in_month('20050415120000')
        assert result == 30  # April has 30 days

    def test_get_maximal_days_in_month_february_leap_year_with_day(self):
        """Test February leap year with day component."""
        result = get_maximal_days_in_month('20200215')
        assert result == 29

    def test_get_maximal_days_in_month_february_non_leap_year_with_day(self):
        """Test February non-leap year with day component."""
        result = get_maximal_days_in_month('20190215')
        assert result == 28

    def test_get_maximal_days_in_month_early_20th_century(self):
        """Test with early 20th century date."""
        result = get_maximal_days_in_month('190506')
        assert result == 30  # June has 30 days

    def test_get_maximal_days_in_month_21st_century(self):
        """Test with 21st century date."""
        result = get_maximal_days_in_month('205007')
        assert result == 31  # July has 31 days

    def test_get_maximal_days_in_month_19th_century(self):
        """Test with 19th century date."""
        result = get_maximal_days_in_month('185012')
        assert result == 31  # December has 31 days

    def test_get_maximal_days_in_month_all_31_day_months_non_leap(self):
        """Test all months with 31 days in a non-leap year."""
        months_31_days = [1, 3, 5, 7, 8, 10, 12]
        for month in months_31_days:
            result = get_maximal_days_in_month(f'2019{month:02d}')
            assert result == 31, f"Month {month} should have 31 days"

    def test_get_maximal_days_in_month_all_30_day_months(self):
        """Test all months with 30 days."""
        months_30_days = [4, 6, 9, 11]
        for month in months_30_days:
            result = get_maximal_days_in_month(f'2019{month:02d}')
            assert result == 30, f"Month {month} should have 30 days"

    def test_get_maximal_days_in_month_january_leap_year(self):
        """Test January in leap year still has 31 days."""
        result = get_maximal_days_in_month('202001')
        assert result == 31

    def test_get_maximal_days_in_month_march_leap_year(self):
        """Test March in leap year still has 31 days."""
        result = get_maximal_days_in_month('202003')
        assert result == 31

    def test_get_maximal_days_in_month_december_leap_year(self):
        """Test December in leap year still has 31 days."""
        result = get_maximal_days_in_month('202012')
        assert result == 31

    def test_get_maximal_days_in_month_january_with_default(self):
        """Test year-only with January as default month."""
        result = get_maximal_days_in_month('2019', default_month=1)
        assert result == 31

    def test_get_maximal_days_in_month_february_leap_with_default(self):
        """Test year-only leap year with February as default month."""
        result = get_maximal_days_in_month('2020', default_month=2)
        assert result == 29

    def test_get_maximal_days_in_month_february_non_leap_with_default(self):
        """Test year-only non-leap year with February as default month."""
        result = get_maximal_days_in_month('2019', default_month=2)
        assert result == 28

    def test_get_maximal_days_in_month_april_with_default(self):
        """Test year-only with April as default month."""
        result = get_maximal_days_in_month('2019', default_month=4)
        assert result == 30

    def test_get_maximal_days_in_month_consecutive_leap_years(self):
        """Test February in different leap years."""
        leap_years = [2000, 2004, 2008, 2012, 2016, 2020, 2024]
        for year in leap_years:
            result = get_maximal_days_in_month(f'{year}02')
            assert result == 29, f"February {year} should have 29 days (leap year)"

    def test_get_maximal_days_in_month_consecutive_non_leap_years(self):
        """Test February in different non-leap years."""
        non_leap_years = [2017, 2018, 2019, 2021, 2022, 2023]
        for year in non_leap_years:
            result = get_maximal_days_in_month(f'{year}02')
            assert result == 28, f"February {year} should have 28 days (non-leap year)"

    def test_get_maximal_days_in_month_returns_integer(self):
        """Test that function returns an integer."""
        result = get_maximal_days_in_month('200501')
        assert isinstance(result, int)

    def test_get_maximal_days_in_month_positive_value(self):
        """Test that function returns a positive value."""
        result = get_maximal_days_in_month('200501')
        assert result > 0

    def test_get_maximal_days_in_month_reasonable_range(self):
        """Test that returned value is in reasonable range (28-31)."""
        for month in range(1, 13):
            result = get_maximal_days_in_month(f'2019{month:02d}')
            assert 28 <= result <= 31, f"Month {month} should have 28-31 days"
