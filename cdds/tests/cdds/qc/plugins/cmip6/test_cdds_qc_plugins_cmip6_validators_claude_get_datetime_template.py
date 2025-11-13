# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the get_datetime_template function in cdds.qc.plugins.cmip6.validators module.
"""
import pytest

from cdds.qc.plugins.cmip6.validators import get_datetime_template
from cdds.common.validation import ValidationError


class TestGetDatetimeTemplate:
    """Tests for get_datetime_template function."""

    def test_get_datetime_template_yr(self):
        """Test get_datetime_template with 'yr' frequency."""
        result = get_datetime_template("yr")
        assert result == r"^(\d{4})$"

    def test_get_datetime_template_yrpt(self):
        """Test get_datetime_template with 'yrPt' frequency."""
        result = get_datetime_template("yrPt")
        assert result == r"^(\d{4})$"

    def test_get_datetime_template_dec(self):
        """Test get_datetime_template with 'dec' frequency."""
        result = get_datetime_template("dec")
        assert result == r"^(\d{4})$"

    def test_get_datetime_template_mon(self):
        """Test get_datetime_template with 'mon' frequency."""
        result = get_datetime_template("mon")
        assert result == r"^(\d{4})(\d{2})$"

    def test_get_datetime_template_monc(self):
        """Test get_datetime_template with 'monC' frequency."""
        result = get_datetime_template("monC")
        assert result == r"^(\d{4})(\d{2})$"

    def test_get_datetime_template_monpt(self):
        """Test get_datetime_template with 'monPt' frequency."""
        result = get_datetime_template("monPt")
        assert result == r"^(\d{4})(\d{2})$"

    def test_get_datetime_template_day(self):
        """Test get_datetime_template with 'day' frequency."""
        result = get_datetime_template("day")
        assert result == r"^(\d{4})(\d{2})(\d{2})$"

    def test_get_datetime_template_6hr(self):
        """Test get_datetime_template with '6hr' frequency."""
        result = get_datetime_template("6hr")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_6hrpt(self):
        """Test get_datetime_template with '6hrPt' frequency."""
        result = get_datetime_template("6hrPt")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_3hr(self):
        """Test get_datetime_template with '3hr' frequency."""
        result = get_datetime_template("3hr")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_3hrpt(self):
        """Test get_datetime_template with '3hrPt' frequency."""
        result = get_datetime_template("3hrPt")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_1hr(self):
        """Test get_datetime_template with '1hr' frequency."""
        result = get_datetime_template("1hr")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_1hrcm(self):
        """Test get_datetime_template with '1hrCM' frequency."""
        result = get_datetime_template("1hrCM")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_1hrpt(self):
        """Test get_datetime_template with '1hrPt' frequency."""
        result = get_datetime_template("1hrPt")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_subhr(self):
        """Test get_datetime_template with 'subhr' frequency."""
        result = get_datetime_template("subhr")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_subhrpt(self):
        """Test get_datetime_template with 'subhrPt' frequency."""
        result = get_datetime_template("subhrPt")
        assert result == r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})$"

    def test_get_datetime_template_fx(self):
        """Test get_datetime_template with 'fx' frequency (fixed/time-invariant)."""
        result = get_datetime_template("fx")
        assert result == ""

    def test_get_datetime_template_invalid_frequency(self):
        """Test get_datetime_template with invalid frequency raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            get_datetime_template("invalid_freq")
        assert "Wrong variable frequency invalid_freq" in str(exc_info.value)

    def test_get_datetime_template_empty_string(self):
        """Test get_datetime_template with empty string raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            get_datetime_template("")
        assert "Wrong variable frequency" in str(exc_info.value)

    def test_get_datetime_template_case_sensitive(self):
        """Test get_datetime_template is case-sensitive (lowercase 'yr' vs 'YR')."""
        # 'yr' should work
        result = get_datetime_template("yr")
        assert result == r"^(\d{4})$"

        # 'YR' should fail (case-sensitive)
        with pytest.raises(ValidationError) as exc_info:
            get_datetime_template("YR")
        assert "Wrong variable frequency YR" in str(exc_info.value)

    def test_get_datetime_template_with_whitespace(self):
        """Test get_datetime_template with whitespace in frequency raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            get_datetime_template(" mon ")
        assert "Wrong variable frequency  mon " in str(exc_info.value)

    def test_get_datetime_template_near_match(self):
        """Test get_datetime_template with near-match frequency (e.g., 'month' instead of 'mon')."""
        with pytest.raises(ValidationError) as exc_info:
            get_datetime_template("month")
        assert "Wrong variable frequency month" in str(exc_info.value)
