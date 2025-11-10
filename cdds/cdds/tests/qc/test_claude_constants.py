# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.qc.constants module.
"""
import pytest

from cdds.qc.constants import (
    COMPONENT,
    DIURNAL_CLIMATOLOGY,
    DS_TYPE_SINGLE_FILE,
    DS_TYPE_DATASET,
    EPOCH,
    EXCLUDE_DIRECTORIES_REGEXP,
    FREQ_DICT,
    HOURLY_OFFSET,
    DIURNAL_OFFSETS,
    QC_DB_FILENAME,
    QC_REPORT_FILENAME,
    QC_REPORT_STREAM_FILENAME,
    RADIATION_TIMESTEP,
    SECONDS_IN_DAY,
    STATUS_WARNING,
    STATUS_ERROR,
    STATUS_IGNORED,
    SUMMARY_STARTED,
    SUMMARY_FAILED,
    SUMMARY_PASSED,
    TIME_TOLERANCE,
)


class TestComponentConstants:
    """Tests for component-level constants."""

    def test_component_value(self):
        """Test COMPONENT constant has expected value."""
        assert COMPONENT == 'qualitycheck'

    def test_epoch_value(self):
        """Test EPOCH constant has expected value."""
        assert EPOCH == 'cmip6'


class TestDatasetTypeConstants:
    """Tests for dataset type constants."""

    def test_ds_type_single_file(self):
        """Test DS_TYPE_SINGLE_FILE has correct value."""
        assert DS_TYPE_SINGLE_FILE == 1

    def test_ds_type_dataset(self):
        """Test DS_TYPE_DATASET has correct value."""
        assert DS_TYPE_DATASET == 2

    def test_ds_types_are_different(self):
        """Test that dataset types are distinct."""
        assert DS_TYPE_SINGLE_FILE != DS_TYPE_DATASET


class TestStatusConstants:
    """Tests for status constants."""

    def test_status_warning_value(self):
        """Test STATUS_WARNING has correct value."""
        assert STATUS_WARNING == 1

    def test_status_error_value(self):
        """Test STATUS_ERROR has correct value."""
        assert STATUS_ERROR == 2

    def test_status_ignored_value(self):
        """Test STATUS_IGNORED has correct value."""
        assert STATUS_IGNORED == 3

    def test_status_values_are_distinct(self):
        """Test that all status values are unique."""
        statuses = {STATUS_WARNING, STATUS_ERROR, STATUS_IGNORED}
        assert len(statuses) == 3


class TestSummaryConstants:
    """Tests for summary status constants."""

    def test_summary_started_value(self):
        """Test SUMMARY_STARTED has correct value."""
        assert SUMMARY_STARTED == 0

    def test_summary_passed_value(self):
        """Test SUMMARY_PASSED has correct value."""
        assert SUMMARY_PASSED == 1

    def test_summary_failed_value(self):
        """Test SUMMARY_FAILED has correct value."""
        assert SUMMARY_FAILED == 2

    def test_summary_values_are_distinct(self):
        """Test that all summary values are unique."""
        summaries = {SUMMARY_STARTED, SUMMARY_PASSED, SUMMARY_FAILED}
        assert len(summaries) == 3


class TestFrequencyDictionary:
    """Tests for FREQ_DICT constant."""

    def test_freq_dict_contains_decadal(self):
        """Test FREQ_DICT contains decadal frequency."""
        assert 'dec' in FREQ_DICT
        assert FREQ_DICT['dec'] == 'P10Y'

    def test_freq_dict_contains_yearly(self):
        """Test FREQ_DICT contains yearly frequencies."""
        assert 'yr' in FREQ_DICT
        assert FREQ_DICT['yr'] == 'P1Y'
        assert 'yrPt' in FREQ_DICT
        assert FREQ_DICT['yrPt'] == 'P1Y'

    def test_freq_dict_contains_monthly(self):
        """Test FREQ_DICT contains monthly frequencies."""
        assert 'mon' in FREQ_DICT
        assert FREQ_DICT['mon'] == 'P1M'
        assert 'monC' in FREQ_DICT
        assert FREQ_DICT['monC'] == 'P1M'
        assert 'monPt' in FREQ_DICT
        assert FREQ_DICT['monPt'] == 'P1M'

    def test_freq_dict_contains_daily(self):
        """Test FREQ_DICT contains daily frequency."""
        assert 'day' in FREQ_DICT
        assert FREQ_DICT['day'] == 'P1D'

    def test_freq_dict_contains_six_hourly(self):
        """Test FREQ_DICT contains 6-hourly frequencies."""
        assert '6hr' in FREQ_DICT
        assert FREQ_DICT['6hr'] == 'PT6H'
        assert '6hrPt' in FREQ_DICT
        assert FREQ_DICT['6hrPt'] == 'PT6H'

    def test_freq_dict_contains_three_hourly(self):
        """Test FREQ_DICT contains 3-hourly frequencies."""
        assert '3hr' in FREQ_DICT
        assert FREQ_DICT['3hr'] == 'PT3H'
        assert '3hrPt' in FREQ_DICT
        assert FREQ_DICT['3hrPt'] == 'PT3H'

    def test_freq_dict_contains_hourly(self):
        """Test FREQ_DICT contains hourly frequencies."""
        assert '1hr' in FREQ_DICT
        assert FREQ_DICT['1hr'] == 'PT1H'
        assert '1hrPt' in FREQ_DICT
        assert FREQ_DICT['1hrPt'] == 'PT1H'

    def test_freq_dict_is_dict(self):
        """Test FREQ_DICT is a dictionary."""
        assert isinstance(FREQ_DICT, dict)

    def test_freq_dict_expected_size(self):
        """Test FREQ_DICT contains expected number of entries."""
        assert len(FREQ_DICT) == 13


class TestTimeConstants:
    """Tests for time-related constants."""

    def test_seconds_in_day(self):
        """Test SECONDS_IN_DAY has correct value."""
        assert SECONDS_IN_DAY == 86400

    def test_time_tolerance(self):
        """Test TIME_TOLERANCE has reasonable value."""
        assert TIME_TOLERANCE == 1e-5
        # Tolerance should be approximately 1 second in days
        assert TIME_TOLERANCE * SECONDS_IN_DAY < 1.0

    def test_hourly_offset(self):
        """Test HOURLY_OFFSET represents 1 hour."""
        assert HOURLY_OFFSET == 1.0 / 24.0

    def test_radiation_timestep(self):
        """Test RADIATION_TIMESTEP represents 1 hour."""
        assert RADIATION_TIMESTEP == 1.0 / 24.0

    def test_radiation_and_hourly_offset_equal(self):
        """Test RADIATION_TIMESTEP equals HOURLY_OFFSET."""
        assert RADIATION_TIMESTEP == HOURLY_OFFSET


class TestDiurnalConstants:
    """Tests for diurnal climatology constants."""

    def test_diurnal_climatology_value(self):
        """Test DIURNAL_CLIMATOLOGY has correct value."""
        assert DIURNAL_CLIMATOLOGY == '1hrCM'

    def test_diurnal_offsets_is_list(self):
        """Test DIURNAL_OFFSETS is a list."""
        assert isinstance(DIURNAL_OFFSETS, list)

    def test_diurnal_offsets_length(self):
        """Test DIURNAL_OFFSETS has 12 entries for months."""
        assert len(DIURNAL_OFFSETS) == 12

    def test_diurnal_offsets_values(self):
        """Test DIURNAL_OFFSETS contains expected values."""
        expected = [30, 29, 28, 30, 29, 30, 29, 30, 30, 29, 30, 29]
        assert DIURNAL_OFFSETS == expected

    def test_diurnal_offsets_all_integers(self):
        """Test all DIURNAL_OFFSETS values are integers."""
        assert all(isinstance(x, int) for x in DIURNAL_OFFSETS)

    def test_diurnal_offsets_range(self):
        """Test DIURNAL_OFFSETS values are in reasonable range."""
        for offset in DIURNAL_OFFSETS:
            assert 28 <= offset <= 31


class TestFilenameConstants:
    """Tests for filename template constants."""

    def test_qc_db_filename(self):
        """Test QC_DB_FILENAME template."""
        assert QC_DB_FILENAME == 'qc_{stream_id}.db'
        # Test formatting
        formatted = QC_DB_FILENAME.format(stream_id='abc123')
        assert formatted == 'qc_abc123.db'

    def test_qc_report_filename(self):
        """Test QC_REPORT_FILENAME template."""
        assert QC_REPORT_FILENAME == 'report_{dt}.json'
        # Test formatting
        formatted = QC_REPORT_FILENAME.format(dt='20240101T120000')
        assert formatted == 'report_20240101T120000.json'

    def test_qc_report_stream_filename(self):
        """Test QC_REPORT_STREAM_FILENAME template."""
        assert QC_REPORT_STREAM_FILENAME == 'report_{stream_id}_{dt}.json'
        # Test formatting
        formatted = QC_REPORT_STREAM_FILENAME.format(
            stream_id='xyz', dt='20240101T120000')
        assert formatted == 'report_xyz_20240101T120000.json'


class TestExcludeDirectoriesRegexp:
    """Tests for EXCLUDE_DIRECTORIES_REGEXP constant."""

    def test_exclude_regexp_is_string(self):
        """Test EXCLUDE_DIRECTORIES_REGEXP is a string."""
        assert isinstance(EXCLUDE_DIRECTORIES_REGEXP, str)

    def test_exclude_regexp_value(self):
        """Test EXCLUDE_DIRECTORIES_REGEXP has expected value."""
        assert EXCLUDE_DIRECTORIES_REGEXP == r"(output\/[a-z0-9]{3})_(concat|mip_convert)"

    def test_exclude_regexp_pattern_validity(self):
        """Test EXCLUDE_DIRECTORIES_REGEXP is a valid regex."""
        import re
        try:
            re.compile(EXCLUDE_DIRECTORIES_REGEXP)
        except re.error:
            pytest.fail("EXCLUDE_DIRECTORIES_REGEXP is not a valid regex")

    def test_exclude_regexp_matches_concat(self):
        """Test EXCLUDE_DIRECTORIES_REGEXP matches concat directories."""
        import re
        pattern = re.compile(EXCLUDE_DIRECTORIES_REGEXP)
        assert pattern.search("output/abc_concat")

    def test_exclude_regexp_matches_mip_convert(self):
        """Test EXCLUDE_DIRECTORIES_REGEXP matches mip_convert directories."""
        import re
        pattern = re.compile(EXCLUDE_DIRECTORIES_REGEXP)
        assert pattern.search("output/xyz_mip_convert")

    def test_exclude_regexp_does_not_match_normal(self):
        """Test EXCLUDE_DIRECTORIES_REGEXP doesn't match normal directories."""
        import re
        pattern = re.compile(EXCLUDE_DIRECTORIES_REGEXP)
        assert not pattern.search("output/abc")
        assert not pattern.search("output/xyz/data")
