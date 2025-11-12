# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.times_from_filename
"""
import pytest
from metomi.isodatetime.data import TimePoint, Calendar

from cdds.convert.concatenation.concatenation_setup import times_from_filename


class TestTimesFromFilename:
    """Tests for the times_from_filename function."""

    def setup_method(self):
        """Set up test fixtures."""
        # Use standard calendar for tests
        Calendar.default().set_mode('gregorian')

    def test_times_from_filename_daily_format(self):
        """Test extracting dates from filename with daily (YYYYMMDD) format."""
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_20000101-20091231.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2009, month_of_year=12, day_of_month=31)

    def test_times_from_filename_monthly_format(self):
        """Test extracting dates from filename with monthly (YYYYMM) format."""
        filename = 'tas_Amon_model_experiment_r1i1p1f1_gn_200001-200912.nc'

        start_date, end_date = times_from_filename(filename)

        # Start should be first day of January 2000
        assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
        # End should be last day of December 2009 (31st)
        assert end_date == TimePoint(year=2009, month_of_year=12, day_of_month=31)

    def test_times_from_filename_yearly_format(self):
        """Test extracting dates from filename with yearly (YYYY) format."""
        filename = 'tas_Amon_model_experiment_r1i1p1f1_gn_2000-2009.nc'

        start_date, end_date = times_from_filename(filename)

        # Start should be January 1st
        assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
        # End should be December 31st
        assert end_date == TimePoint(year=2009, month_of_year=12, day_of_month=31)

    def test_times_from_filename_single_year(self):
        """Test extracting dates from filename for single year."""
        filename = 'tas_day_model_experiment_r1_20050101-20051231.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2005, month_of_year=12, day_of_month=31)

    def test_times_from_filename_single_month(self):
        """Test extracting dates from filename for single month."""
        filename = 'tas_day_model_experiment_r1_20050601-20050630.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=6, day_of_month=1)
        assert end_date == TimePoint(year=2005, month_of_year=6, day_of_month=30)

    def test_times_from_filename_february_non_leap_year(self):
        """Test that February in non-leap year has 28 days."""
        filename = 'tas_day_model_experiment_r1_201902-201902.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2019, month_of_year=2, day_of_month=1)
        # February 2019 is not a leap year, so 28 days
        assert end_date == TimePoint(year=2019, month_of_year=2, day_of_month=28)

    def test_times_from_filename_february_leap_year(self):
        """Test that February in leap year has 29 days."""
        filename = 'tas_day_model_experiment_r1_202002-202002.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2020, month_of_year=2, day_of_month=1)
        # February 2020 is a leap year, so 29 days
        assert end_date == TimePoint(year=2020, month_of_year=2, day_of_month=29)

    def test_times_from_filename_april_has_30_days(self):
        """Test that April has 30 days (not 31)."""
        filename = 'tas_day_model_experiment_r1_200504-200504.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=4, day_of_month=1)
        # April has 30 days
        assert end_date == TimePoint(year=2005, month_of_year=4, day_of_month=30)

    def test_times_from_filename_january_has_31_days(self):
        """Test that January has 31 days."""
        filename = 'tas_day_model_experiment_r1_200501-200501.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=1, day_of_month=1)
        # January has 31 days
        assert end_date == TimePoint(year=2005, month_of_year=1, day_of_month=31)

    def test_times_from_filename_with_path(self):
        """Test that function works with full path, not just filename."""
        filename = '/path/to/data/tas_Amon_model_exp_r1_20000101-20091231.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2009, month_of_year=12, day_of_month=31)

    def test_times_from_filename_climatology_file(self):
        """Test extracting dates from climatology file with -clim.nc extension."""
        filename = 'tas_Amon_model_exp_r1_20000101-20091231-clim.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2009, month_of_year=12, day_of_month=31)

    def test_times_from_filename_cross_year_boundary(self):
        """Test extracting dates that cross year boundary."""
        filename = 'tas_day_model_experiment_r1_20051201-20060131.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=12, day_of_month=1)
        assert end_date == TimePoint(year=2006, month_of_year=1, day_of_month=31)

    def test_times_from_filename_different_variables(self):
        """Test that function works with different variable names."""
        filenames = [
            'tas_Amon_model_exp_r1_20000101-20091231.nc',
            'pr_day_model_exp_r1_20000101-20091231.nc',
            'tos_Omon_model_exp_r1_20000101-20091231.nc',
            'psl_6hrLev_model_exp_r1_20000101-20091231.nc'
        ]

        for filename in filenames:
            start_date, end_date = times_from_filename(filename)
            assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
            assert end_date == TimePoint(year=2009, month_of_year=12, day_of_month=31)

    def test_times_from_filename_long_time_range(self):
        """Test extracting dates for long time range."""
        filename = 'tas_Amon_model_exp_r1_18500101-21001231.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2100, month_of_year=12, day_of_month=31)

    def test_times_from_filename_monthly_cross_year(self):
        """Test monthly format crossing year boundary."""
        filename = 'tas_Amon_model_exp_r1_200512-200601.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=12, day_of_month=1)
        assert end_date == TimePoint(year=2006, month_of_year=1, day_of_month=31)

    def test_times_from_filename_returns_timepoint_objects(self):
        """Test that function returns TimePoint objects."""
        filename = 'tas_Amon_model_exp_r1_20000101-20091231.nc'

        start_date, end_date = times_from_filename(filename)

        assert isinstance(start_date, TimePoint)
        assert isinstance(end_date, TimePoint)

    def test_times_from_filename_start_before_end(self):
        """Test that start date is before end date."""
        filename = 'tas_Amon_model_exp_r1_20000101-20091231.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date < end_date

    def test_times_from_filename_mixed_date_formats(self):
        """Test with different date granularities in start and end."""
        # Start is daily, end is monthly - this tests the actual behavior
        filename = 'tas_Amon_model_exp_r1_20000101-200912.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2009, month_of_year=12, day_of_month=31)

    def test_times_from_filename_early_20th_century(self):
        """Test with early 20th century dates."""
        filename = 'tas_Amon_model_exp_r1_19000101-19091231.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=1900, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1909, month_of_year=12, day_of_month=31)

    def test_times_from_filename_21st_century(self):
        """Test with 21st century dates."""
        filename = 'tas_Amon_model_exp_r1_20500101-20591231.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2050, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2059, month_of_year=12, day_of_month=31)

    def test_times_from_filename_march_has_31_days(self):
        """Test that March has 31 days."""
        filename = 'tas_day_model_experiment_r1_200503-200503.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=3, day_of_month=1)
        assert end_date == TimePoint(year=2005, month_of_year=3, day_of_month=31)

    def test_times_from_filename_september_has_30_days(self):
        """Test that September has 30 days."""
        filename = 'tas_day_model_experiment_r1_200509-200509.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=9, day_of_month=1)
        assert end_date == TimePoint(year=2005, month_of_year=9, day_of_month=30)

    def test_times_from_filename_november_has_30_days(self):
        """Test that November has 30 days."""
        filename = 'tas_day_model_experiment_r1_200511-200511.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=11, day_of_month=1)
        assert end_date == TimePoint(year=2005, month_of_year=11, day_of_month=30)

    def test_times_from_filename_century_year_leap_year(self):
        """Test leap year handling for century year (2000 is leap year)."""
        filename = 'tas_day_model_experiment_r1_200002-200002.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2000, month_of_year=2, day_of_month=1)
        # 2000 is a leap year (divisible by 400)
        assert end_date == TimePoint(year=2000, month_of_year=2, day_of_month=29)

    def test_times_from_filename_century_year_non_leap_year(self):
        """Test leap year handling for century year (1900 is not leap year)."""
        filename = 'tas_day_model_experiment_r1_190002-190002.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=1900, month_of_year=2, day_of_month=1)
        # 1900 is not a leap year (divisible by 100 but not 400)
        assert end_date == TimePoint(year=1900, month_of_year=2, day_of_month=28)

    def test_times_from_filename_typical_leap_year(self):
        """Test typical leap year (divisible by 4 but not 100)."""
        filename = 'tas_day_model_experiment_r1_201602-201602.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2016, month_of_year=2, day_of_month=1)
        # 2016 is a leap year
        assert end_date == TimePoint(year=2016, month_of_year=2, day_of_month=29)

    def test_times_from_filename_august_has_31_days(self):
        """Test that August has 31 days."""
        filename = 'tas_day_model_experiment_r1_200508-200508.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=8, day_of_month=1)
        assert end_date == TimePoint(year=2005, month_of_year=8, day_of_month=31)

    def test_times_from_filename_october_has_31_days(self):
        """Test that October has 31 days."""
        filename = 'tas_day_model_experiment_r1_200510-200510.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2005, month_of_year=10, day_of_month=1)
        assert end_date == TimePoint(year=2005, month_of_year=10, day_of_month=31)

    def test_times_from_filename_yearly_format_single_year_difference(self):
        """Test yearly format with consecutive years."""
        filename = 'tas_Amon_model_exp_r1_2000-2001.nc'

        start_date, end_date = times_from_filename(filename)

        assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2001, month_of_year=12, day_of_month=31)

    def test_times_from_filename_complex_filename_structure(self):
        """Test with complex filename with many underscore-separated components."""
        filename = 'tas_Amon_HadGEM3-GC31-LL_hist-1950_r1i1p1f3_gn_extra_info_20000101-20091231.nc'

        start_date, end_date = times_from_filename(filename)

        # Should still extract from last facet
        assert start_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2009, month_of_year=12, day_of_month=31)
