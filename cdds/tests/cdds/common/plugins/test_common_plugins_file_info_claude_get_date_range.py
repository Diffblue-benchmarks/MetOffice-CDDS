"""
Tests for cdds.common.plugins.file_info.get_date_range method.

This module tests the get_date_range method for:
- GlobalModelFileInfo class
- RegionalModelFileInfo class

The method is shared in the base class ModelFileInfo, so both implementations
use the same logic.
"""

import pytest
from metomi.isodatetime.data import TimePoint
from cdds.common.plugins.file_info import GlobalModelFileInfo, RegionalModelFileInfo


class TestGlobalModelFileInfoGetDateRange:
    """Test suite for GlobalModelFileInfo.get_date_range method."""

    def test_get_date_range_with_single_monthly_file(self):
        """Test get_date_range with a single monthly file."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = ['tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc']
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        # End date should be start of next month after 194912
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_multiple_monthly_files(self):
        """Test get_date_range with multiple monthly files."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = [
            'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-189912.nc',
            'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_190001-194912.nc'
        ]
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_single_daily_file(self):
        """Test get_date_range with a single daily file."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = ['pr_day_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_18500101-18991231.nc']
        frequency = 'day'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        # End date should be start of next day after 18991231
        assert end_date == TimePoint(year=1900, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_multiple_daily_files(self):
        """Test get_date_range with multiple daily files."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = [
            'pr_day_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_18500101-18741231.nc',
            'pr_day_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_18750101-18991231.nc'
        ]
        frequency = 'day'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1900, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_yearly_file(self):
        """Test get_date_range with a yearly file."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = ['tas_yr_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_1850-1949.nc']
        frequency = 'yr'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        # End date should be start of next year after 1949
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_6hr_file(self):
        """Test get_date_range with 6hr frequency file."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = ['ua_6hrLev_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001010000-185001311800.nc']
        frequency = '6hr'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        # End date should be 6 hours after 185001311800
        assert end_date == TimePoint(year=1850, month_of_year=2, day_of_month=1, hour_of_day=0, minute_of_hour=0)

    def test_get_date_range_with_3hr_file(self):
        """Test get_date_range with 3hr frequency file."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = ['ua_3hr_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001010000-185001312100.nc']
        frequency = '3hr'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        # End date should be 3 hours after 185001312100
        assert end_date == TimePoint(year=1850, month_of_year=2, day_of_month=1, hour_of_day=0, minute_of_hour=0)

    def test_get_date_range_with_1hr_file(self):
        """Test get_date_range with 1hr frequency file."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = ['ua_1hr_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001010000-185001312300.nc']
        frequency = '1hr'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        # End date should be 1 hour after 185001312300
        assert end_date == TimePoint(year=1850, month_of_year=2, day_of_month=1, hour_of_day=0, minute_of_hour=0)

    def test_get_date_range_with_files_out_of_order(self):
        """Test get_date_range with files not in chronological order."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = [
            'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_190001-194912.nc',
            'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-189912.nc'
        ]
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        # Should find the earliest start date and latest end date
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_non_contiguous_files(self):
        """Test get_date_range with non-contiguous files (method assumes contiguous)."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = [
            'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-189912.nc',
            'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_195001-199912.nc'
        ]
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        # Method assumes contiguous but still finds min/max
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=2000, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_climatology_file(self):
        """Test get_date_range with climatology file."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = ['tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912-clim.nc']
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_mixed_valid_and_invalid_filenames(self):
        """Test get_date_range with some invalid filenames in the list."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = [
            'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-189912.nc',
            'invalid_filename.nc',
            'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_190001-194912.nc'
        ]
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        # Should ignore invalid files and process valid ones
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_unknown_frequency_raises_error(self):
        """Test get_date_range raises KeyError for unknown frequency."""
        # Arrange
        file_info = GlobalModelFileInfo()
        nc_files = ['tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc']
        frequency = 'unknown'

        # Act & Assert
        # KeyError raised when looking up frequency in OUTPUT_FILE_DT_STR dict
        with pytest.raises(KeyError):
            file_info.get_date_range(nc_files, frequency)


class TestRegionalModelFileInfoGetDateRange:
    """Test suite for RegionalModelFileInfo.get_date_range method."""

    def test_get_date_range_with_single_monthly_file(self):
        """Test get_date_range with a single monthly file."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = ['tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc']
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_multiple_monthly_files(self):
        """Test get_date_range with multiple monthly files."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = [
            'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-189912.nc',
            'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_190001-194912.nc'
        ]
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_single_daily_file(self):
        """Test get_date_range with a single daily file."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = ['pr_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_day_18500101-18991231.nc']
        frequency = 'day'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1900, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_multiple_daily_files(self):
        """Test get_date_range with multiple daily files."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = [
            'pr_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_day_18500101-18741231.nc',
            'pr_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_day_18750101-18991231.nc'
        ]
        frequency = 'day'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1900, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_3hr_file(self):
        """Test get_date_range with 3hr frequency file."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = ['pr_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_3hr_185001010000-185001312100.nc']
        frequency = '3hr'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=0, minute_of_hour=0)
        assert end_date == TimePoint(year=1850, month_of_year=2, day_of_month=1, hour_of_day=0, minute_of_hour=0)

    def test_get_date_range_with_files_out_of_order(self):
        """Test get_date_range with files not in chronological order."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = [
            'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_190001-194912.nc',
            'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-189912.nc'
        ]
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_different_domains(self):
        """Test get_date_range with files from different domains."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = [
            'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-189912.nc',
            'tas_AFR-44_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_190001-194912.nc'
        ]
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        # Method processes all valid files regardless of domain
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_mixed_valid_and_invalid_filenames(self):
        """Test get_date_range with some invalid filenames in the list."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = [
            'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-189912.nc',
            'invalid_filename.nc',
            'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_190001-194912.nc'
        ]
        frequency = 'mon'

        # Act
        start_date, end_date = file_info.get_date_range(nc_files, frequency)

        # Assert
        # Should ignore invalid files and process valid ones
        assert start_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert end_date == TimePoint(year=1950, month_of_year=1, day_of_month=1)

    def test_get_date_range_with_unknown_frequency_raises_error(self):
        """Test get_date_range raises KeyError for unknown frequency."""
        # Arrange
        file_info = RegionalModelFileInfo()
        nc_files = ['tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc']
        frequency = 'unknown'

        # Act & Assert
        # KeyError raised when looking up frequency in OUTPUT_FILE_DT_STR dict
        with pytest.raises(KeyError):
            file_info.get_date_range(nc_files, frequency)
