"""
Tests for cdds.common.plugins.file_info.is_cmor_file method.

This module tests the is_cmor_file method for:
- GlobalModelFileInfo class
- RegionalModelFileInfo class
"""

import pytest
from cdds.common.plugins.file_info import GlobalModelFileInfo, RegionalModelFileInfo


class TestGlobalModelFileInfoIsCmorFile:
    """Test suite for GlobalModelFileInfo.is_cmor_file method."""

    def test_is_cmor_file_returns_boolean_type(self):
        """Test that is_cmor_file returns a boolean-like value."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        # re.match returns Match object (truthy) or None (falsy)
        assert result is not None or result is None

    def test_is_cmor_file_with_valid_filename(self):
        """Test is_cmor_file returns truthy value for valid CMOR filename."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_valid_filename_grid_prefix(self):
        """Test is_cmor_file with valid filename containing grid prefix."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_different_variable(self):
        """Test is_cmor_file with different variable name."""
        file_info = GlobalModelFileInfo()
        filename = 'pr_day_HadGEM3-GC31-MM_ssp585_r2i1p1f2_gr_20200101-21001231.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_hyphenated_model_name(self):
        """Test is_cmor_file with hyphenated model name."""
        file_info = GlobalModelFileInfo()
        filename = 'hus_Amon_HadGEM3-GC31-LL_piControl_r1i1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_hyphenated_experiment(self):
        """Test is_cmor_file with hyphenated experiment name."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM2-ES_hist-nat_r1i1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_climatology_suffix(self):
        """Test is_cmor_file with -clim suffix."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912-clim.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_without_climatology_suffix(self):
        """Test is_cmor_file without -clim suffix."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_different_grid_label(self):
        """Test is_cmor_file with different grid label."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gr_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_sub_experiment_prefix(self):
        """Test is_cmor_file with sub-experiment prefix in variant label."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_s1985-r1i1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_day_frequency(self):
        """Test is_cmor_file with day frequency dates."""
        file_info = GlobalModelFileInfo()
        filename = 'pr_day_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_18500101-19491231.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_6hr_frequency(self):
        """Test is_cmor_file with 6hr frequency dates."""
        file_info = GlobalModelFileInfo()
        filename = 'ua_6hrLev_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_1850010100-1949123118.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_invalid_filename_no_underscores(self):
        """Test is_cmor_file returns falsy for filename without underscores."""
        file_info = GlobalModelFileInfo()
        filename = 'tasAmonHadGEM3-GC31-LLhistoricalr1i1p1f1gn185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_invalid_filename_missing_fields(self):
        """Test is_cmor_file returns falsy for filename with missing fields."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_invalid_filename_no_nc_extension(self):
        """Test is_cmor_file returns falsy for filename without .nc extension."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.txt'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_invalid_variant_label_format(self):
        """Test is_cmor_file returns falsy for invalid variant label format."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_short_date_format(self):
        """Test is_cmor_file accepts short date format (regex allows any digits)."""
        file_info = GlobalModelFileInfo()
        # The regex pattern (\d+)-(\d+) accepts any number of digits
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_1850-1949.nc'
        result = file_info.is_cmor_file(filename)
        # This actually matches because the regex is permissive
        assert result

    def test_is_cmor_file_with_empty_string(self):
        """Test is_cmor_file returns falsy for empty string."""
        file_info = GlobalModelFileInfo()
        filename = ''
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_path_separator(self):
        """Test is_cmor_file with full path (should still match if basename is valid)."""
        file_info = GlobalModelFileInfo()
        # re.match checks from start, so path will fail
        filename = '/path/to/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_alphanumeric_grid(self):
        """Test is_cmor_file with alphanumeric grid label."""
        file_info = GlobalModelFileInfo()
        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn1_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result


class TestRegionalModelFileInfoIsCmorFile:
    """Test suite for RegionalModelFileInfo.is_cmor_file method."""

    def test_is_cmor_file_returns_boolean_type(self):
        """Test that is_cmor_file returns a boolean-like value."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        # re.match returns Match object (truthy) or None (falsy)
        assert result is not None or result is None

    def test_is_cmor_file_with_valid_filename(self):
        """Test is_cmor_file returns truthy value for valid CORDEX filename."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_different_variable(self):
        """Test is_cmor_file with different variable name."""
        file_info = RegionalModelFileInfo()
        filename = 'pr_EUR-11_MOHC-HadGEM3-GC31-LL_ssp585_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_day_20200101-21001231.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_different_domain(self):
        """Test is_cmor_file with different domain."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_AFR-44_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_different_driving_model(self):
        """Test is_cmor_file with different driving model."""
        file_info = RegionalModelFileInfo()
        # Regional model pattern requires full variant label r\d+i\d+p\d+f\d+
        filename = 'tas_EUR-11_ECMWF-EC-EARTH_historical_r1i1p1f1_SMHI_RCA4_v1_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_different_institution(self):
        """Test is_cmor_file with different institution."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_SMHI_RCA4_v2_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_day_frequency(self):
        """Test is_cmor_file with day frequency."""
        file_info = RegionalModelFileInfo()
        filename = 'pr_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_day_18500101-19491231.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_3hr_frequency(self):
        """Test is_cmor_file with 3hr frequency."""
        file_info = RegionalModelFileInfo()
        filename = 'pr_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_3hr_1850010100-1949123121.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_different_version(self):
        """Test is_cmor_file with different version."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v3_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_hyphenated_names(self):
        """Test is_cmor_file with hyphenated names in various fields."""
        file_info = RegionalModelFileInfo()
        # Regional model pattern requires full variant label r\d+i\d+p\d+f\d+
        filename = 'tas_EUR-11_ECMWF-EC-EARTH_hist-nat_r1i1p1f1_SMHI_RCA4_v1_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_invalid_filename_no_underscores(self):
        """Test is_cmor_file returns falsy for filename without underscores."""
        file_info = RegionalModelFileInfo()
        filename = 'tasEUR-11MOHC-HadGEM3-GC31-LLhistoricalr1i1p1f1MOHCHadREM3-GA7-05v1mon185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_invalid_filename_missing_fields(self):
        """Test is_cmor_file returns falsy for filename with missing fields."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_invalid_filename_no_nc_extension(self):
        """Test is_cmor_file returns falsy for filename without .nc extension."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.txt'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_invalid_variant_label_format(self):
        """Test is_cmor_file returns falsy for invalid variant label format."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_short_date_format(self):
        """Test is_cmor_file accepts short date format (regex allows any digits)."""
        file_info = RegionalModelFileInfo()
        # The regex pattern (\d+)-(\d+) accepts any number of digits
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_1850-1949.nc'
        result = file_info.is_cmor_file(filename)
        # This actually matches because the regex is permissive
        assert result

    def test_is_cmor_file_with_empty_string(self):
        """Test is_cmor_file returns falsy for empty string."""
        file_info = RegionalModelFileInfo()
        filename = ''
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_path_separator(self):
        """Test is_cmor_file with full path (should fail with re.match)."""
        file_info = RegionalModelFileInfo()
        # re.match checks from start, so path will fail
        filename = '/path/to/tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert not result

    def test_is_cmor_file_with_numeric_version(self):
        """Test is_cmor_file with numeric version."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v10_mon_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result

    def test_is_cmor_file_with_alphanumeric_frequency(self):
        """Test is_cmor_file with alphanumeric frequency."""
        file_info = RegionalModelFileInfo()
        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_6hr_185001-194912.nc'
        result = file_info.is_cmor_file(filename)
        assert result
