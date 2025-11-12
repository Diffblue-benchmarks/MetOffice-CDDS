# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.file_processors module.
"""
import calendar
import re
import pytest

from metomi.isodatetime.data import Calendar, TimePoint

from cdds.convert.exceptions import IncompatibleCalendarMode
from cdds.convert.mip_convert_wrapper.file_processors import (
    construct_month_lookup,
    parse_atmos_monthly_filename,
    parse_atmos_submonthly_filename,
    parse_atmos_daily_filename,
    parse_atmos_hourly_filename,
    parse_ocean_seaice_filename,
)


class TestConstructMonthLookup:
    """Tests for construct_month_lookup function."""

    def test_returns_dict(self):
        """Test that construct_month_lookup returns a dictionary."""
        result = construct_month_lookup()
        assert isinstance(result, dict)

    def test_contains_all_months(self):
        """Test that the lookup contains all 12 months."""
        result = construct_month_lookup()
        # Month index 0 is empty string in calendar.month_abbr
        assert len(result) == 13

    def test_lowercase_keys(self):
        """Test that all keys are lowercase."""
        result = construct_month_lookup()
        for key in result.keys():
            assert key == key.lower()

    def test_month_values_are_integers(self):
        """Test that all month values are integers."""
        result = construct_month_lookup()
        for value in result.values():
            assert isinstance(value, int)

    def test_january_is_one(self):
        """Test that january maps to 1."""
        result = construct_month_lookup()
        assert result['jan'] == 1

    def test_december_is_twelve(self):
        """Test that december maps to 12."""
        result = construct_month_lookup()
        assert result['dec'] == 12

    def test_all_standard_months(self):
        """Test that all standard 3-letter month abbreviations are present."""
        result = construct_month_lookup()
        expected_months = ['jan', 'feb', 'mar', 'apr', 'may', 'jun',
                          'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
        for i, month in enumerate(expected_months, start=1):
            assert month in result
            assert result[month] == i

    def test_empty_string_key_exists(self):
        """Test that empty string key exists (from calendar.month_abbr[0])."""
        result = construct_month_lookup()
        assert '' in result
        assert result[''] == 0


class TestParseAtmosMonthlyFilename:
    """Tests for parse_atmos_monthly_filename function."""

    @pytest.fixture
    def pattern(self):
        """Provide the regex pattern for monthly atmosphere files."""
        regex = (r'(?P<suite_id>[a-z]{2}[0-9]{3})(\-[ripf0-9]+)?a\.p(?P<stream_num>[0-9a-z])'
                r'(?P<year>\d{4})(?P<month>[a-z]{3}).pp')
        return re.compile(regex)

    def test_parse_basic_monthly_file(self, pattern):
        """Test parsing a basic monthly atmosphere filename."""
        filename = 'ab123a.p52020jan.pp'
        result = parse_atmos_monthly_filename(filename, pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'
        assert result['stream_num'] == '5'
        assert result['year'] == '2020'
        assert result['month'] == 'jan'
        assert isinstance(result['start'], TimePoint)
        assert isinstance(result['end'], TimePoint)

    def test_start_date_january(self, pattern):
        """Test that start date is correctly set for January."""
        filename = 'ab123a.p52020jan.pp'
        result = parse_atmos_monthly_filename(filename, pattern)

        assert result['start'].year == 2020
        assert result['start'].month_of_year == 1
        assert result['start'].day_of_month == 1

    def test_start_date_december(self, pattern):
        """Test that start date is correctly set for December."""
        filename = 'cd456a.p32019dec.pp'
        result = parse_atmos_monthly_filename(filename, pattern)

        assert result['start'].year == 2019
        assert result['start'].month_of_year == 12
        assert result['start'].day_of_month == 1

    def test_end_date_is_next_month(self, pattern):
        """Test that end date is one month after start date."""
        filename = 'ab123a.p52020jan.pp'
        result = parse_atmos_monthly_filename(filename, pattern)

        # End should be 2020-02-01
        assert result['end'].year == 2020
        assert result['end'].month_of_year == 2
        assert result['end'].day_of_month == 1

    def test_end_date_year_rollover(self, pattern):
        """Test that end date rolls over year for December."""
        filename = 'ab123a.p52020dec.pp'
        result = parse_atmos_monthly_filename(filename, pattern)

        # End should be 2021-01-01
        assert result['end'].year == 2021
        assert result['end'].month_of_year == 1
        assert result['end'].day_of_month == 1

    def test_with_variant_label(self, pattern):
        """Test parsing filename with variant label."""
        filename = 'ab123-r1i1p1f1a.p52020mar.pp'
        result = parse_atmos_monthly_filename(filename, pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'
        assert result['start'].month_of_year == 3

    def test_different_stream_numbers(self, pattern):
        """Test parsing with different stream numbers."""
        filenames = [
            'ab123a.p02020jan.pp',
            'ab123a.p92020jan.pp',
            'ab123a.pa2020jan.pp',
        ]
        for fname in filenames:
            result = parse_atmos_monthly_filename(fname, pattern)
            assert result['filename'] == fname

    def test_all_months(self, pattern):
        """Test parsing files for all months of the year."""
        months = ['jan', 'feb', 'mar', 'apr', 'may', 'jun',
                 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
        for i, month in enumerate(months, start=1):
            filename = f'ab123a.p52020{month}.pp'
            result = parse_atmos_monthly_filename(filename, pattern)
            assert result['start'].month_of_year == i


class TestParseAtmosSubmonthlyFilename:
    """Tests for parse_atmos_submonthly_filename function."""

    @pytest.fixture
    def pattern(self):
        """Provide the regex pattern for submonthly atmosphere files."""
        regex = (r'(?P<suite_id>[a-z]{2}[0-9]{3})(\-[ripf0-9]+)?a\.p(?P<stream_num>[0-9a-z])'
                r'(?P<start_str>\d{8}).pp')
        return re.compile(regex)

    @pytest.fixture
    def setup_360_calendar(self):
        """Set up a 360-day calendar for testing."""
        original_mode = Calendar.default().mode
        Calendar.default().set_mode('360_day')
        yield
        # Restore original calendar mode
        Calendar.default().set_mode(original_mode)

    def test_raises_exception_with_gregorian_calendar(self, pattern):
        """Test that function raises exception with non-360 day calendar."""
        # Ensure we're using gregorian calendar
        Calendar.default().set_mode('gregorian')

        filename = 'ab123a.p520200101.pp'
        with pytest.raises(IncompatibleCalendarMode):
            parse_atmos_submonthly_filename(filename, pattern)

    def test_parse_basic_submonthly_file(self, pattern, setup_360_calendar):
        """Test parsing a basic submonthly atmosphere filename."""
        filename = 'ab123a.p520200101.pp'
        result = parse_atmos_submonthly_filename(filename, pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'
        assert result['stream_num'] == '5'
        assert result['start_str'] == '20200101'
        assert isinstance(result['start'], TimePoint)
        assert isinstance(result['end'], TimePoint)

    def test_start_date_parsed_correctly(self, pattern, setup_360_calendar):
        """Test that start date is parsed correctly from filename."""
        filename = 'ab123a.p520200115.pp'
        result = parse_atmos_submonthly_filename(filename, pattern)

        assert result['start'].year == 2020
        assert result['start'].month_of_year == 1
        assert result['start'].day_of_month == 15

    def test_end_date_is_ten_days_later(self, pattern, setup_360_calendar):
        """Test that end date is 10 days after start date."""
        filename = 'ab123a.p520200101.pp'
        result = parse_atmos_submonthly_filename(filename, pattern)

        # End should be 10 days later
        assert result['end'].year == 2020
        assert result['end'].month_of_year == 1
        assert result['end'].day_of_month == 11

    def test_with_variant_label(self, pattern, setup_360_calendar):
        """Test parsing filename with variant label."""
        filename = 'ab123-r1i1p1f1a.p520200101.pp'
        result = parse_atmos_submonthly_filename(filename, pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'

    def test_different_dates(self, pattern, setup_360_calendar):
        """Test parsing with different dates."""
        # In 360-day calendar, each month has exactly 30 days
        dates = ['20200101', '20201230', '20190515', '20211010']
        for date in dates:
            filename = f'ab123a.p5{date}.pp'
            result = parse_atmos_submonthly_filename(filename, pattern)
            assert result['start_str'] == date

    def test_360day_calendar_mode_accepted(self, pattern):
        """Test that '360day' (without underscore) calendar mode is accepted."""
        Calendar.default().set_mode('360day')

        filename = 'ab123a.p520200101.pp'
        result = parse_atmos_submonthly_filename(filename, pattern)

        assert result['filename'] == filename
        # Restore gregorian calendar
        Calendar.default().set_mode('gregorian')


class TestParseAtmosDailyFilename:
    """Tests for parse_atmos_daily_filename function."""

    @pytest.fixture
    def pattern(self):
        """Provide the regex pattern for daily atmosphere files."""
        regex = (r'(?P<suite_id>[a-z]{2}[0-9]{3})(\-[ripf0-9]+)?a\.p(?P<stream_num>[0-9a-z])'
                r'(?P<start_str>\d{8}).pp')
        return re.compile(regex)

    def test_parse_basic_daily_file(self, pattern):
        """Test parsing a basic daily atmosphere filename."""
        filename = 'ab123a.p520200101.pp'
        result = parse_atmos_daily_filename(filename, pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'
        assert result['stream_num'] == '5'
        assert result['start_str'] == '20200101'
        assert isinstance(result['start'], TimePoint)
        assert isinstance(result['end'], TimePoint)

    def test_start_date_parsed_correctly(self, pattern):
        """Test that start date is parsed correctly from filename."""
        filename = 'ab123a.p520200315.pp'
        result = parse_atmos_daily_filename(filename, pattern)

        assert result['start'].year == 2020
        assert result['start'].month_of_year == 3
        assert result['start'].day_of_month == 15

    def test_end_date_is_one_day_later(self, pattern):
        """Test that end date is 1 day after start date."""
        filename = 'ab123a.p520200101.pp'
        result = parse_atmos_daily_filename(filename, pattern)

        # End should be next day
        assert result['end'].year == 2020
        assert result['end'].month_of_year == 1
        assert result['end'].day_of_month == 2

    def test_end_date_month_rollover(self, pattern):
        """Test that end date rolls over month correctly."""
        filename = 'ab123a.p520200131.pp'
        result = parse_atmos_daily_filename(filename, pattern)

        # End should be 2020-02-01
        assert result['end'].year == 2020
        assert result['end'].month_of_year == 2
        assert result['end'].day_of_month == 1

    def test_end_date_year_rollover(self, pattern):
        """Test that end date rolls over year correctly."""
        filename = 'ab123a.p520201231.pp'
        result = parse_atmos_daily_filename(filename, pattern)

        # End should be 2021-01-01
        assert result['end'].year == 2021
        assert result['end'].month_of_year == 1
        assert result['end'].day_of_month == 1

    def test_with_variant_label(self, pattern):
        """Test parsing filename with variant label."""
        filename = 'ab123-r1i1p1f1a.p520200101.pp'
        result = parse_atmos_daily_filename(filename, pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'

    def test_leap_year_date(self, pattern):
        """Test parsing a leap year date."""
        filename = 'ab123a.p520200229.pp'
        result = parse_atmos_daily_filename(filename, pattern)

        assert result['start'].year == 2020
        assert result['start'].month_of_year == 2
        assert result['start'].day_of_month == 29

    def test_different_stream_numbers(self, pattern):
        """Test parsing with different stream numbers."""
        filenames = [
            'ab123a.p020200101.pp',
            'ab123a.p920200101.pp',
            'ab123a.pa20200101.pp',
        ]
        for fname in filenames:
            result = parse_atmos_daily_filename(fname, pattern)
            assert result['filename'] == fname


class TestParseAtmosHourlyFilename:
    """Tests for parse_atmos_hourly_filename function."""

    @pytest.fixture
    def pattern(self):
        """Provide the regex pattern for hourly atmosphere files."""
        regex = (r'(?P<suite_id>[a-z]{2}[0-9]{3})(\-[ripf0-9]+)?a\.p(?P<stream_num>[0-9a-z])'
                r'(?P<start_str>\d{8}_\d{2}).pp')
        return re.compile(regex)

    def test_parse_basic_hourly_file(self, pattern):
        """Test parsing a basic hourly atmosphere filename."""
        filename = 'ab123a.p520200101_00.pp'
        result = parse_atmos_hourly_filename(filename, pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'
        assert result['stream_num'] == '5'
        assert result['start_str'] == '20200101_00'
        assert isinstance(result['start'], TimePoint)
        assert isinstance(result['end'], TimePoint)

    def test_start_datetime_parsed_correctly(self, pattern):
        """Test that start datetime is parsed correctly from filename."""
        filename = 'ab123a.p520200315_14.pp'
        result = parse_atmos_hourly_filename(filename, pattern)

        assert result['start'].year == 2020
        assert result['start'].month_of_year == 3
        assert result['start'].day_of_month == 15
        assert result['start'].hour_of_day == 14

    def test_end_datetime_is_one_hour_later(self, pattern):
        """Test that end datetime is 1 hour after start datetime."""
        filename = 'ab123a.p520200101_10.pp'
        result = parse_atmos_hourly_filename(filename, pattern)

        # End should be one hour later
        assert result['end'].year == 2020
        assert result['end'].month_of_year == 1
        assert result['end'].day_of_month == 1
        assert result['end'].hour_of_day == 11

    def test_end_datetime_day_rollover(self, pattern):
        """Test that end datetime rolls over day correctly."""
        filename = 'ab123a.p520200101_23.pp'
        result = parse_atmos_hourly_filename(filename, pattern)

        # End should be 2020-01-02 00:00
        assert result['end'].year == 2020
        assert result['end'].month_of_year == 1
        assert result['end'].day_of_month == 2
        assert result['end'].hour_of_day == 0

    def test_midnight_hour(self, pattern):
        """Test parsing midnight hour (00)."""
        filename = 'ab123a.p520200101_00.pp'
        result = parse_atmos_hourly_filename(filename, pattern)

        assert result['start'].hour_of_day == 0
        assert result['end'].hour_of_day == 1

    def test_various_hours(self, pattern):
        """Test parsing files with various hours of the day."""
        for hour in range(0, 24):
            filename = f'ab123a.p520200101_{hour:02d}.pp'
            result = parse_atmos_hourly_filename(filename, pattern)
            assert result['start'].hour_of_day == hour
            assert result['end'].hour_of_day == (hour + 1) % 24

    def test_with_variant_label(self, pattern):
        """Test parsing filename with variant label."""
        filename = 'ab123-r1i1p1f1a.p520200101_12.pp'
        result = parse_atmos_hourly_filename(filename, pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'
        assert result['start'].hour_of_day == 12

    def test_underscore_replacement(self, pattern):
        """Test that underscore in time string is replaced with 'T' for parsing."""
        # This tests the internal behavior that start_str gets underscore replaced with T
        filename = 'ab123a.p520200101_15.pp'
        result = parse_atmos_hourly_filename(filename, pattern)

        # Verify the parsing worked correctly (underscore was replaced internally)
        assert result['start'].year == 2020
        assert result['start'].month_of_year == 1
        assert result['start'].day_of_month == 1
        assert result['start'].hour_of_day == 15


class TestParseOceanSeaiceFilename:
    """Tests for parse_ocean_seaice_filename function."""

    @pytest.fixture
    def ocean_pattern(self):
        """Provide the regex pattern for ocean files."""
        regex = (r'(?P<model>[a-zA-Z]+)_(?P<suite_id>[a-z]{2}[0-9]{3})(\-[ripf0-9]+)?o_'
                r'(?P<period>\d[md])_(?P<start_str>\d{8})-(?P<end_str>\d{8})_'
                r'(?P<grid>[a-zA-Z-]+).nc')
        return re.compile(regex)

    @pytest.fixture
    def seaice_pattern(self):
        """Provide the regex pattern for sea ice files."""
        regex = (r'(?P<model>cice|si3)_(?P<suite_id>[a-z]{2}[0-9]{3})(\-[ripf0-9]+)?i_'
                r'(?P<period>\d[md])_(?P<start_str>\d{8})-(?P<end_str>\d{8})(?P<grid>[a-zA-Z-_]+)?.nc')
        return re.compile(regex)

    def test_parse_basic_ocean_file(self, ocean_pattern):
        """Test parsing a basic ocean filename."""
        filename = 'nemo_ab123o_1m_20200101-20200131_grid-T.nc'
        result = parse_ocean_seaice_filename(filename, ocean_pattern)

        assert result['filename'] == filename
        assert result['model'] == 'nemo'
        assert result['suite_id'] == 'ab123'
        assert result['period'] == '1m'
        assert result['start_str'] == '20200101'
        assert result['end_str'] == '20200131'
        assert result['grid'] == 'grid-T'
        assert isinstance(result['start'], TimePoint)
        assert isinstance(result['end'], TimePoint)

    def test_parse_basic_seaice_file(self, seaice_pattern):
        """Test parsing a basic sea ice filename."""
        filename = 'cice_ab123i_1m_20200101-20200131.nc'
        result = parse_ocean_seaice_filename(filename, seaice_pattern)

        assert result['filename'] == filename
        assert result['model'] == 'cice'
        assert result['suite_id'] == 'ab123'
        assert result['period'] == '1m'
        assert result['start_str'] == '20200101'
        assert result['end_str'] == '20200131'

    def test_ocean_start_date_parsed_correctly(self, ocean_pattern):
        """Test that start date is parsed correctly for ocean files."""
        filename = 'nemo_ab123o_1m_20200315-20200415_grid-T.nc'
        result = parse_ocean_seaice_filename(filename, ocean_pattern)

        assert result['start'].year == 2020
        assert result['start'].month_of_year == 3
        assert result['start'].day_of_month == 15

    def test_ocean_end_date_parsed_correctly(self, ocean_pattern):
        """Test that end date is parsed correctly for ocean files."""
        filename = 'nemo_ab123o_1m_20200315-20200415_grid-T.nc'
        result = parse_ocean_seaice_filename(filename, ocean_pattern)

        assert result['end'].year == 2020
        assert result['end'].month_of_year == 4
        assert result['end'].day_of_month == 15

    def test_ocean_year_span(self, ocean_pattern):
        """Test parsing ocean file spanning multiple years."""
        filename = 'nemo_ab123o_1m_20201215-20210115_grid-T.nc'
        result = parse_ocean_seaice_filename(filename, ocean_pattern)

        assert result['start'].year == 2020
        assert result['start'].month_of_year == 12
        assert result['end'].year == 2021
        assert result['end'].month_of_year == 1

    def test_ocean_with_variant_label(self, ocean_pattern):
        """Test parsing ocean filename with variant label."""
        filename = 'nemo_ab123-r1i1p1f1o_1m_20200101-20200131_grid-T.nc'
        result = parse_ocean_seaice_filename(filename, ocean_pattern)

        assert result['filename'] == filename
        assert result['suite_id'] == 'ab123'

    def test_medusa_model(self, ocean_pattern):
        """Test parsing filename with medusa model."""
        filename = 'medusa_ab123o_1m_20200101-20200131_grid-T.nc'
        result = parse_ocean_seaice_filename(filename, ocean_pattern)

        assert result['model'] == 'medusa'

    def test_seaice_with_grid(self, seaice_pattern):
        """Test parsing sea ice filename with grid specification."""
        filename = 'cice_ab123i_1m_20200101-20200131_grid-T.nc'
        result = parse_ocean_seaice_filename(filename, seaice_pattern)

        assert result['filename'] == filename
        assert result['grid'] == '_grid-T'

    def test_seaice_si3_model(self, seaice_pattern):
        """Test parsing filename with si3 sea ice model."""
        filename = 'si3_ab123i_1m_20200101-20200131.nc'
        result = parse_ocean_seaice_filename(filename, seaice_pattern)

        assert result['model'] == 'si3'

    def test_daily_period(self, ocean_pattern):
        """Test parsing ocean file with daily period."""
        filename = 'nemo_ab123o_1d_20200101-20200102_grid-T.nc'
        result = parse_ocean_seaice_filename(filename, ocean_pattern)

        assert result['period'] == '1d'

    def test_different_grid_types(self, ocean_pattern):
        """Test parsing ocean files with different grid types."""
        grids = ['grid-T', 'grid-U', 'grid-V', 'grid-W']
        for grid in grids:
            filename = f'nemo_ab123o_1m_20200101-20200131_{grid}.nc'
            result = parse_ocean_seaice_filename(filename, ocean_pattern)
            assert result['grid'] == grid
