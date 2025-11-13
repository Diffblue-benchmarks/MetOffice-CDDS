# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the parse_date_range function in cdds.qc.plugins.cmip6.validators module.
"""
import pytest

from cdds.qc.plugins.cmip6.validators import parse_date_range
from cdds.common.validation import ValidationError


class TestParseDateRange:
    """Tests for parse_date_range function."""

    def test_parse_date_range_fx_frequency_returns_none(self):
        """Test parse_date_range with 'fx' frequency returns None."""
        result = parse_date_range("20000101-20001231", "fx")
        assert result is None

    def test_parse_date_range_fx_frequency_ignores_invalid_daterange(self):
        """Test parse_date_range with 'fx' frequency returns None even with invalid daterange."""
        result = parse_date_range("invalid", "fx")
        assert result is None

    def test_parse_date_range_yearly_frequency(self):
        """Test parse_date_range with yearly frequency."""
        result = parse_date_range("2000-2001", "yr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        # d1 should be less than d2
        assert d1 < d2

    def test_parse_date_range_monthly_frequency(self):
        """Test parse_date_range with monthly frequency."""
        result = parse_date_range("200001-200012", "mon")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_daily_frequency(self):
        """Test parse_date_range with daily frequency (using standard calendar for day 31)."""
        result = parse_date_range("20000101-20001231", "day", calendar="standard")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_hourly_frequency(self):
        """Test parse_date_range with hourly frequency."""
        result = parse_date_range("200001010000-200001010100", "1hr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_3hourly_frequency(self):
        """Test parse_date_range with 3-hourly frequency."""
        result = parse_date_range("200001010000-200001010300", "3hr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_6hourly_frequency(self):
        """Test parse_date_range with 6-hourly frequency."""
        result = parse_date_range("200001010000-200001010600", "6hr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_subhourly_frequency(self):
        """Test parse_date_range with sub-hourly frequency."""
        result = parse_date_range("20000101000000-20000101000030", "subhr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_missing_hyphen(self):
        """Test parse_date_range raises error when daterange has no hyphen."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("20000101", "day")
        assert "'20000101' is not a date range" in str(exc_info.value)

    def test_parse_date_range_empty_string(self):
        """Test parse_date_range raises error with empty string."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("", "day")
        assert "'' is not a date range" in str(exc_info.value)

    def test_parse_date_range_only_hyphen(self):
        """Test parse_date_range raises error with only hyphen."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("-", "day")
        assert "Daterange '-' does not match frequency 'day'" in str(exc_info.value)

    def test_parse_date_range_start_equals_end(self):
        """Test parse_date_range raises error when start date equals end date."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("20000101-20000101", "day")
        assert "is not earlier than" in str(exc_info.value)

    def test_parse_date_range_end_before_start(self):
        """Test parse_date_range raises error when end date is before start date."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("20001231-20000101", "day", calendar="standard")
        assert "is not earlier than" in str(exc_info.value)

    def test_parse_date_range_mismatched_format_start(self):
        """Test parse_date_range raises error when start date doesn't match frequency format."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("2000-20000101", "day")
        assert "does not match frequency" in str(exc_info.value)

    def test_parse_date_range_mismatched_format_end(self):
        """Test parse_date_range raises error when end date doesn't match frequency format."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("20000101-2000", "day")
        assert "does not match frequency" in str(exc_info.value)

    def test_parse_date_range_mismatched_format_both(self):
        """Test parse_date_range raises error when both dates don't match frequency format."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("2000-2001", "day")
        assert "does not match frequency" in str(exc_info.value)

    def test_parse_date_range_invalid_frequency(self):
        """Test parse_date_range raises error with invalid frequency."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("20000101-20001231", "invalid_freq")
        assert "Wrong variable frequency" in str(exc_info.value)

    def test_parse_date_range_standard_calendar(self):
        """Test parse_date_range with standard calendar."""
        result = parse_date_range("20000101-20001231", "day", calendar="standard")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_360_day_calendar_default(self):
        """Test parse_date_range with default 360_day calendar."""
        result = parse_date_range("20000101-20000130", "day")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_360_day_calendar_invalid_day_31(self):
        """Test parse_date_range with 360_day calendar raises error for day 31."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("20000131-20001231", "day")
        assert "A month cannot have more than 30 days" in str(exc_info.value)

    def test_parse_date_range_noleap_calendar(self):
        """Test parse_date_range with noleap calendar."""
        result = parse_date_range("20000101-20001231", "day", calendar="noleap")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_gregorian_calendar(self):
        """Test parse_date_range with gregorian calendar."""
        result = parse_date_range("20000101-20001231", "day", calendar="gregorian")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_multiple_years(self):
        """Test parse_date_range spanning multiple years."""
        result = parse_date_range("2000-2010", "yr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_single_year_span(self):
        """Test parse_date_range spanning within single year."""
        result = parse_date_range("200001-200012", "mon")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_cross_year_boundary(self):
        """Test parse_date_range crossing year boundary."""
        result = parse_date_range("199912-200001", "mon")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_yrpt_frequency(self):
        """Test parse_date_range with yrPt (yearly point) frequency."""
        result = parse_date_range("2000-2001", "yrPt")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_monc_frequency(self):
        """Test parse_date_range with monC (monthly climatology) frequency."""
        result = parse_date_range("200001-200012", "monC")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_monpt_frequency(self):
        """Test parse_date_range with monPt (monthly point) frequency."""
        result = parse_date_range("200001-200012", "monPt")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_dec_frequency(self):
        """Test parse_date_range with dec (decadal) frequency."""
        result = parse_date_range("2000-2010", "dec")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_1hrcm_frequency(self):
        """Test parse_date_range with 1hrCM frequency."""
        result = parse_date_range("200001010000-200001010100", "1hrCM")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_1hrpt_frequency(self):
        """Test parse_date_range with 1hrPt frequency."""
        result = parse_date_range("200001010000-200001010100", "1hrPt")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_3hrpt_frequency(self):
        """Test parse_date_range with 3hrPt frequency."""
        result = parse_date_range("200001010000-200001010300", "3hrPt")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_6hrpt_frequency(self):
        """Test parse_date_range with 6hrPt frequency."""
        result = parse_date_range("200001010000-200001010600", "6hrPt")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_subhrpt_frequency(self):
        """Test parse_date_range with subhrPt frequency."""
        result = parse_date_range("20000101000000-20000101000030", "subhrPt")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_extra_hyphens_uses_first_two(self):
        """Test parse_date_range with extra hyphens uses only first two parts."""
        # The function splits by hyphen, giving ["2000", "2001", "2002"]
        # but only uses dateparts[0] and dateparts[1], so this should work
        result = parse_date_range("2000-2001-2002", "yr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_leap_year_in_standard_calendar(self):
        """Test parse_date_range with leap year date in standard calendar."""
        result = parse_date_range("20000229-20001231", "day", calendar="standard")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_19th_century_dates(self):
        """Test parse_date_range with 19th century dates."""
        result = parse_date_range("1850-1860", "yr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_future_dates(self):
        """Test parse_date_range with future dates."""
        result = parse_date_range("2100-2110", "yr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_very_close_dates(self):
        """Test parse_date_range with dates very close together."""
        result = parse_date_range("20000101-20000102", "day")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2
        # Should be 1 day apart

    def test_parse_date_range_hourly_same_day(self):
        """Test parse_date_range with hourly frequency on same day."""
        result = parse_date_range("200001010000-200001012300", "1hr")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_year_boundary_hourly(self):
        """Test parse_date_range with hourly frequency crossing year boundary."""
        result = parse_date_range("199912312300-200001010000", "1hr", calendar="standard")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_invalid_month_format_yearly(self):
        """Test parse_date_range rejects monthly format when yearly expected."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("200001-200012", "yr")
        assert "does not match frequency" in str(exc_info.value)

    def test_parse_date_range_invalid_daily_format_monthly(self):
        """Test parse_date_range rejects daily format when monthly expected."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("20000101-20001231", "mon")
        assert "does not match frequency" in str(exc_info.value)

    def test_parse_date_range_characters_in_date(self):
        """Test parse_date_range rejects dates with non-numeric characters."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("2000-01-01-2001-01-01", "day")
        assert "does not match frequency" in str(exc_info.value)

    def test_parse_date_range_all_leap_calendar(self):
        """Test parse_date_range with all_leap calendar."""
        result = parse_date_range("20000101-20001231", "day", calendar="all_leap")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_julian_calendar(self):
        """Test parse_date_range with julian calendar."""
        result = parse_date_range("20000101-20001231", "day", calendar="julian")
        assert result is not None
        assert len(result) == 2
        d1, d2 = result
        assert d1 < d2

    def test_parse_date_range_whitespace_in_daterange(self):
        """Test parse_date_range with whitespace in daterange."""
        with pytest.raises(ValidationError) as exc_info:
            parse_date_range("2000 -2001", "yr")
        assert "does not match frequency" in str(exc_info.value)
