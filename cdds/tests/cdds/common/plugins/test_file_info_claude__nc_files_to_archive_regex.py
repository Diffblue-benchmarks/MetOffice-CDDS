"""
Tests for cdds.common.plugins.file_info._nc_files_to_archive_regex property.

This module tests the _nc_files_to_archive_regex property for:
- GlobalModelFileInfo class
- RegionalModelFileInfo class

Note: This property is prefixed with underscore indicating it's internal/protected,
but it's tested directly here as it's a property accessor that returns a regex pattern
used in public methods like get_date_range. Testing the regex pattern directly ensures
the pattern correctly matches expected filename formats and extracts the right groups.
"""

import re
import pytest
from cdds.common.plugins.file_info import GlobalModelFileInfo, RegionalModelFileInfo


class TestGlobalModelFileInfoNcFilesToArchiveRegex:
    """Test suite for GlobalModelFileInfo._nc_files_to_archive_regex property."""

    def test_nc_files_to_archive_regex_returns_string(self):
        """Test that _nc_files_to_archive_regex returns a string."""
        file_info = GlobalModelFileInfo()
        result = file_info._nc_files_to_archive_regex
        assert isinstance(result, str)

    def test_nc_files_to_archive_regex_is_valid_regex(self):
        """Test that _nc_files_to_archive_regex returns a valid regex pattern."""
        file_info = GlobalModelFileInfo()
        regex_pattern = file_info._nc_files_to_archive_regex
        # Should not raise an exception
        compiled = re.compile(regex_pattern)
        assert compiled is not None

    def test_nc_files_to_archive_regex_matches_basic_filename(self):
        """Test regex matches a basic CMIP6 filename."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None

    def test_nc_files_to_archive_regex_extracts_out_var_name(self):
        """Test regex extracts out_var_name group correctly."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('out_var_name') == 'tas'

    def test_nc_files_to_archive_regex_extracts_mip_table_id(self):
        """Test regex extracts mip_table_id group correctly."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('mip_table_id') == 'Amon'

    def test_nc_files_to_archive_regex_extracts_model_id(self):
        """Test regex extracts model_id group correctly."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('model_id') == 'HadGEM3-GC31-LL'

    def test_nc_files_to_archive_regex_extracts_experiment_id(self):
        """Test regex extracts experiment_id group correctly."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('experiment_id') == 'historical'

    def test_nc_files_to_archive_regex_extracts_variant_label(self):
        """Test regex extracts variant_label group correctly."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('variant_label') == 'r1i1p1f1'

    def test_nc_files_to_archive_regex_extracts_grid(self):
        """Test regex extracts grid group correctly."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('grid') == 'gn'

    def test_nc_files_to_archive_regex_extracts_start_date(self):
        """Test regex extracts start_date group correctly."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('start_date') == '185001'

    def test_nc_files_to_archive_regex_extracts_end_date(self):
        """Test regex extracts end_date group correctly."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('end_date') == '194912'

    def test_nc_files_to_archive_regex_with_climatology_suffix(self):
        """Test regex matches filename with -clim suffix."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912-clim.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('climatology') == '-clim'

    def test_nc_files_to_archive_regex_without_climatology_suffix(self):
        """Test regex matches filename without -clim suffix."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('climatology') is None

    def test_nc_files_to_archive_regex_with_hyphenated_variable(self):
        """Test regex matches variable names with hyphens."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'rsus-mean_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('out_var_name') == 'rsus-mean'

    def test_nc_files_to_archive_regex_with_different_grid_label(self):
        """Test regex matches different grid labels."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gr_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('grid') == 'gr'

    def test_nc_files_to_archive_regex_with_day_table(self):
        """Test regex matches day table filenames."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'pr_day_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_18500101-19491231.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('mip_table_id') == 'day'
        assert match.group('start_date') == '18500101'
        assert match.group('end_date') == '19491231'

    def test_nc_files_to_archive_regex_does_not_match_invalid_filename(self):
        """Test regex does not match filenames with incorrect format."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        # Missing underscores between fields
        invalid_filename = 'tasAmonHadGEM3-GC31-LLhistoricalr1i1p1f1gn185001-194912.nc'
        match = pattern.search(invalid_filename)

        assert match is None

    def test_nc_files_to_archive_regex_does_not_match_without_nc_extension(self):
        """Test regex does not match filenames without .nc extension."""
        file_info = GlobalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename_without_extension = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912'
        match = pattern.search(filename_without_extension)

        assert match is None


class TestRegionalModelFileInfoNcFilesToArchiveRegex:
    """Test suite for RegionalModelFileInfo._nc_files_to_archive_regex property."""

    def test_nc_files_to_archive_regex_returns_string(self):
        """Test that _nc_files_to_archive_regex returns a string."""
        file_info = RegionalModelFileInfo()
        result = file_info._nc_files_to_archive_regex
        assert isinstance(result, str)

    def test_nc_files_to_archive_regex_is_valid_regex(self):
        """Test that _nc_files_to_archive_regex returns a valid regex pattern."""
        file_info = RegionalModelFileInfo()
        regex_pattern = file_info._nc_files_to_archive_regex
        # Should not raise an exception
        compiled = re.compile(regex_pattern)
        assert compiled is not None

    def test_nc_files_to_archive_regex_matches_basic_filename(self):
        """Test regex matches a basic CORDEX filename."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None

    def test_nc_files_to_archive_regex_extracts_out_var_name(self):
        """Test regex extracts out_var_name group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('out_var_name') == 'tas'

    def test_nc_files_to_archive_regex_extracts_domain_id(self):
        """Test regex extracts domain_id group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('domain_id') == 'EUR-11'

    def test_nc_files_to_archive_regex_extracts_driving_model_id(self):
        """Test regex extracts driving_model_id group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('driving_model_id') == 'MOHC-HadGEM3-GC31-LL'

    def test_nc_files_to_archive_regex_extracts_driving_experiment(self):
        """Test regex extracts driving_experiment group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('driving_experiment') == 'historical'

    def test_nc_files_to_archive_regex_extracts_driving_variant_label(self):
        """Test regex extracts driving_variant_label group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('driving_variant_label') == 'r1i1p1f1'

    def test_nc_files_to_archive_regex_extracts_institution_id(self):
        """Test regex extracts institution_id group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('institution_id') == 'MOHC'

    def test_nc_files_to_archive_regex_extracts_model_id(self):
        """Test regex extracts model_id group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('model_id') == 'HadREM3-GA7-05'

    def test_nc_files_to_archive_regex_extracts_version(self):
        """Test regex extracts version group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('version') == 'v1'

    def test_nc_files_to_archive_regex_extracts_frequency(self):
        """Test regex extracts frequency group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('frequency') == 'mon'

    def test_nc_files_to_archive_regex_extracts_start_date(self):
        """Test regex extracts start_date group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('start_date') == '185001'

    def test_nc_files_to_archive_regex_extracts_end_date(self):
        """Test regex extracts end_date group correctly."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match.group('end_date') == '194912'

    def test_nc_files_to_archive_regex_with_day_frequency(self):
        """Test regex matches filename with day frequency."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'pr_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_day_18500101-19491231.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('frequency') == 'day'
        assert match.group('start_date') == '18500101'
        assert match.group('end_date') == '19491231'

    def test_nc_files_to_archive_regex_with_different_domain(self):
        """Test regex matches filename with different domain."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_AFR-44_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('domain_id') == 'AFR-44'

    def test_nc_files_to_archive_regex_with_hyphenated_variable(self):
        """Test regex matches variable names with hyphens."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'rsus-mean_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('out_var_name') == 'rsus-mean'

    def test_nc_files_to_archive_regex_with_different_version(self):
        """Test regex matches filename with different version."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v2_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('version') == 'v2'

    def test_nc_files_to_archive_regex_does_not_match_invalid_filename(self):
        """Test regex does not match filenames with incorrect format."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        # Missing underscores between fields
        invalid_filename = 'tasEUR-11MOHC-HadGEM3-GC31-LLhistoricalr1i1p1f1MOHCHadREM3-GA7-05v1mon185001-194912.nc'
        match = pattern.search(invalid_filename)

        assert match is None

    def test_nc_files_to_archive_regex_does_not_match_without_nc_extension(self):
        """Test regex does not match filenames without .nc extension."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename_without_extension = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912'
        match = pattern.search(filename_without_extension)

        assert match is None

    def test_nc_files_to_archive_regex_with_different_institution(self):
        """Test regex matches filename with different institution."""
        file_info = RegionalModelFileInfo()
        pattern = re.compile(file_info._nc_files_to_archive_regex)

        filename = 'tas_EUR-11_ECMWF-EC-EARTH_historical_r1i1p1_SMHI_RCA4_v1_mon_185001-194912.nc'
        match = pattern.search(filename)

        assert match is not None
        assert match.group('institution_id') == 'SMHI'
        assert match.group('model_id') == 'RCA4'
