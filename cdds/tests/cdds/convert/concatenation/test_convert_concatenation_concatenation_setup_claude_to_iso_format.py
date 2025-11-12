# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.to_iso_format
"""
import pytest

from cdds.convert.concatenation.concatenation_setup import to_iso_format


class TestToIsoFormat:
    """Tests for the to_iso_format function."""

    def test_to_iso_format_year_only_default_params(self):
        """Test converting year-only string with default parameters."""
        result = to_iso_format('2005')
        assert result == '20050101'

    def test_to_iso_format_year_only_custom_month(self):
        """Test converting year-only string with custom month."""
        result = to_iso_format('2005', default_month='06')
        assert result == '20050601'

    def test_to_iso_format_year_only_custom_day(self):
        """Test converting year-only string with custom day."""
        result = to_iso_format('2005', default_day_in_month='15')
        assert result == '20050115'

    def test_to_iso_format_year_only_custom_month_and_day(self):
        """Test converting year-only string with custom month and day."""
        result = to_iso_format('2005', default_month='12', default_day_in_month='31')
        assert result == '20051231'

    def test_to_iso_format_year_month_default_day(self):
        """Test converting year-month string with default day."""
        result = to_iso_format('200506')
        assert result == '20050601'

    def test_to_iso_format_year_month_custom_day(self):
        """Test converting year-month string with custom day."""
        result = to_iso_format('200506', default_day_in_month='15')
        assert result == '20050615'

    def test_to_iso_format_year_month_last_day(self):
        """Test converting year-month string with last day of month."""
        result = to_iso_format('200506', default_day_in_month='30')
        assert result == '20050630'

    def test_to_iso_format_full_date_unchanged(self):
        """Test that full date (YYYYMMDD) is returned unchanged."""
        result = to_iso_format('20050615')
        assert result == '20050615'

    def test_to_iso_format_full_date_ignores_defaults(self):
        """Test that full date ignores default parameters."""
        result = to_iso_format('20050615', default_month='12', default_day_in_month='31')
        assert result == '20050615'

    def test_to_iso_format_with_time_adds_t_separator(self):
        """Test that datetime string gets 'T' separator inserted."""
        result = to_iso_format('20050615120000')
        assert result == '20050615T120000'

    def test_to_iso_format_with_time_hours_only(self):
        """Test datetime with hours only (10 chars)."""
        result = to_iso_format('2005061512')
        assert result == '20050615T12'

    def test_to_iso_format_with_time_hours_minutes(self):
        """Test datetime with hours and minutes (12 chars)."""
        result = to_iso_format('200506151230')
        assert result == '20050615T1230'

    def test_to_iso_format_with_time_full_timestamp(self):
        """Test full timestamp with hours, minutes, seconds."""
        result = to_iso_format('20050615123045')
        assert result == '20050615T123045'

    def test_to_iso_format_midnight(self):
        """Test datetime at midnight."""
        result = to_iso_format('20050615000000')
        assert result == '20050615T000000'

    def test_to_iso_format_noon(self):
        """Test datetime at noon."""
        result = to_iso_format('20050615120000')
        assert result == '20050615T120000'

    def test_to_iso_format_end_of_day(self):
        """Test datetime at end of day."""
        result = to_iso_format('20050615235959')
        assert result == '20050615T235959'

    def test_to_iso_format_january_first(self):
        """Test January 1st with year only."""
        result = to_iso_format('2005', default_month='01', default_day_in_month='01')
        assert result == '20050101'

    def test_to_iso_format_december_last(self):
        """Test December 31st with year only."""
        result = to_iso_format('2005', default_month='12', default_day_in_month='31')
        assert result == '20051231'

    def test_to_iso_format_february_28(self):
        """Test February 28th."""
        result = to_iso_format('200502', default_day_in_month='28')
        assert result == '20050228'

    def test_to_iso_format_february_29_leap_year(self):
        """Test February 29th (leap year)."""
        result = to_iso_format('202002', default_day_in_month='29')
        assert result == '20200229'

    def test_to_iso_format_early_20th_century(self):
        """Test with early 20th century year."""
        result = to_iso_format('1905')
        assert result == '19050101'

    def test_to_iso_format_21st_century(self):
        """Test with 21st century year."""
        result = to_iso_format('2050')
        assert result == '20500101'

    def test_to_iso_format_19th_century(self):
        """Test with 19th century year."""
        result = to_iso_format('1850')
        assert result == '18500101'

    def test_to_iso_format_returns_string(self):
        """Test that function returns a string."""
        result = to_iso_format('2005')
        assert isinstance(result, str)

    def test_to_iso_format_preserves_leading_zeros_in_time(self):
        """Test that leading zeros are preserved in time component."""
        result = to_iso_format('20050615010203')
        assert result == '20050615T010203'

    def test_to_iso_format_single_digit_hour(self):
        """Test with single digit in hour position (treated as string)."""
        result = to_iso_format('200506150')
        assert result == '20050615T0'

    def test_to_iso_format_year_month_january(self):
        """Test year-month for January."""
        result = to_iso_format('200501')
        assert result == '20050101'

    def test_to_iso_format_year_month_december(self):
        """Test year-month for December."""
        result = to_iso_format('200512')
        assert result == '20051201'

    def test_to_iso_format_default_month_february(self):
        """Test default month as February."""
        result = to_iso_format('2005', default_month='02')
        assert result == '20050201'

    def test_to_iso_format_default_month_single_digit(self):
        """Test default month with single digit (should be '01' not '1')."""
        result = to_iso_format('2005', default_month='01')
        assert result == '20050101'

    def test_to_iso_format_default_day_single_digit(self):
        """Test default day with single digit."""
        result = to_iso_format('2005', default_day_in_month='01')
        assert result == '20050101'

    def test_to_iso_format_default_day_double_digit(self):
        """Test default day with double digit."""
        result = to_iso_format('2005', default_day_in_month='15')
        assert result == '20050115'

    def test_to_iso_format_year_2000(self):
        """Test year 2000."""
        result = to_iso_format('2000')
        assert result == '20000101'

    def test_to_iso_format_year_1900(self):
        """Test year 1900."""
        result = to_iso_format('1900')
        assert result == '19000101'

    def test_to_iso_format_year_2100(self):
        """Test year 2100."""
        result = to_iso_format('2100')
        assert result == '21000101'

    def test_to_iso_format_with_microseconds(self):
        """Test with microseconds (very long time string)."""
        result = to_iso_format('20050615123045123456')
        assert result == '20050615T123045123456'

    def test_to_iso_format_length_9_adds_t(self):
        """Test that length 9 string gets 'T' added."""
        result = to_iso_format('200506151')
        assert result == '20050615T1'

    def test_to_iso_format_length_10_adds_t(self):
        """Test that length 10 string gets 'T' added."""
        result = to_iso_format('2005061512')
        assert result == '20050615T12'

    def test_to_iso_format_exactly_8_chars_no_t(self):
        """Test that exactly 8 characters doesn't add 'T'."""
        result = to_iso_format('20050615')
        assert result == '20050615'

    def test_to_iso_format_year_month_day_combinations(self):
        """Test various year-month-day combinations."""
        test_cases = [
            ('2000', '01', '01', '20000101'),
            ('2000', '06', '15', '20000615'),
            ('2000', '12', '31', '20001231'),
            ('1999', '02', '28', '19990228'),
            ('2020', '02', '29', '20200229'),
        ]
        for year, month, day, expected in test_cases:
            result = to_iso_format(year, default_month=month, default_day_in_month=day)
            assert result == expected, f"Failed for year={year}, month={month}, day={day}"

    def test_to_iso_format_year_month_combinations(self):
        """Test various year-month combinations with default day."""
        test_cases = [
            ('200001', '20000101'),
            ('200006', '20000601'),
            ('200012', '20001201'),
            ('199902', '19990201'),
            ('202002', '20200201'),
        ]
        for ym, expected in test_cases:
            result = to_iso_format(ym)
            assert result == expected, f"Failed for {ym}"

    def test_to_iso_format_full_dates_unchanged(self):
        """Test that various full dates remain unchanged."""
        test_cases = [
            '20000101',
            '20000615',
            '20001231',
            '19990228',
            '20200229',
        ]
        for date_str in test_cases:
            result = to_iso_format(date_str)
            assert result == date_str, f"Failed for {date_str}"

    def test_to_iso_format_datetimes_with_t(self):
        """Test that various datetime strings get 'T' inserted correctly."""
        test_cases = [
            ('20000101000000', '20000101T000000'),
            ('20000615120000', '20000615T120000'),
            ('20001231235959', '20001231T235959'),
            ('200006151', '20000615T1'),
            ('2000061512', '20000615T12'),
        ]
        for input_str, expected in test_cases:
            result = to_iso_format(input_str)
            assert result == expected, f"Failed for {input_str}"

    def test_to_iso_format_output_length_year_only(self):
        """Test output length for year-only input."""
        result = to_iso_format('2005')
        assert len(result) == 8  # YYYYMMDD

    def test_to_iso_format_output_length_year_month(self):
        """Test output length for year-month input."""
        result = to_iso_format('200506')
        assert len(result) == 8  # YYYYMMDD

    def test_to_iso_format_output_length_full_date(self):
        """Test output length for full date input."""
        result = to_iso_format('20050615')
        assert len(result) == 8  # YYYYMMDD

    def test_to_iso_format_output_length_with_time(self):
        """Test output length for datetime input."""
        result = to_iso_format('20050615120000')
        # YYYYMMDD + T + HHMMSS = 15 characters
        assert len(result) == 15

    def test_to_iso_format_t_position(self):
        """Test that 'T' is inserted at position 8."""
        result = to_iso_format('20050615120000')
        assert result[8] == 'T'
        assert result[:8] == '20050615'
        assert result[9:] == '120000'
