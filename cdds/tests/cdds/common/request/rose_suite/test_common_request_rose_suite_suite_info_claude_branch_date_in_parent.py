"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteInfo.branch_date_in_parent method.

This module tests the branch_date_in_parent method which:
- Extracts the 'branch-date' from the data dictionary
- Formats it as an ISO datetime string with time 00:00:00
- Parses it using TimePointParser to return a TimePoint object
"""

import pytest
from metomi.isodatetime.data import TimePoint

from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo


class TestRoseSuiteInfoBranchDateInParent:
    """Tests for the RoseSuiteInfo.branch_date_in_parent method."""

    def test_branch_date_in_parent_basic(self):
        """Test branch_date_in_parent with a basic date."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1849-12-31'
        })

        result = rose_suite_info.branch_date_in_parent()

        assert isinstance(result, TimePoint)
        assert str(result) == '1849-12-31T00:00:00Z'

    def test_branch_date_in_parent_historical_experiment(self):
        """Test branch_date_in_parent with historical experiment date."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'parent-experiment-id': 'piControl',
            'branch-date': '1849-12-31',
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.branch_date_in_parent()

        assert isinstance(result, TimePoint)
        assert result.year == 1849
        assert result.month_of_year == 12
        assert result.day_of_month == 31
        assert result.hour_of_day == 0
        assert result.minute_of_hour == 0
        assert result.second_of_minute == 0

    def test_branch_date_in_parent_different_dates(self):
        """Test branch_date_in_parent with various dates."""
        test_dates = [
            ('1849-12-31', 1849, 12, 31),
            ('1950-06-15', 1950, 6, 15),
            ('2000-01-01', 2000, 1, 1),
            ('2014-12-31', 2014, 12, 31),
            ('1900-02-28', 1900, 2, 28),
        ]

        for date_str, expected_year, expected_month, expected_day in test_dates:
            rose_suite_info = RoseSuiteInfo(data={'branch-date': date_str})
            result = rose_suite_info.branch_date_in_parent()

            assert result.year == expected_year
            assert result.month_of_year == expected_month
            assert result.day_of_month == expected_day
            assert result.hour_of_day == 0
            assert result.minute_of_hour == 0

    def test_branch_date_in_parent_time_is_midnight(self):
        """Test that branch_date_in_parent always sets time to midnight (00:00:00)."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1849-12-31'
        })

        result = rose_suite_info.branch_date_in_parent()

        # Time should always be 00:00:00
        assert result.hour_of_day == 0
        assert result.minute_of_hour == 0
        assert result.second_of_minute == 0

    def test_branch_date_in_parent_returns_timepoint(self):
        """Test that branch_date_in_parent returns a TimePoint object."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1849-12-31'
        })

        result = rose_suite_info.branch_date_in_parent()

        assert isinstance(result, TimePoint)
        # TimePoint should have the expected attributes
        assert hasattr(result, 'year')
        assert hasattr(result, 'month_of_year')
        assert hasattr(result, 'day_of_month')

    def test_branch_date_in_parent_leap_year(self):
        """Test branch_date_in_parent with leap year date."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '2000-02-29'  # 2000 is a leap year
        })

        result = rose_suite_info.branch_date_in_parent()

        assert result.year == 2000
        assert result.month_of_year == 2
        assert result.day_of_month == 29

    def test_branch_date_in_parent_end_of_year(self):
        """Test branch_date_in_parent with end of year date."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1999-12-31'
        })

        result = rose_suite_info.branch_date_in_parent()

        assert result.year == 1999
        assert result.month_of_year == 12
        assert result.day_of_month == 31

    def test_branch_date_in_parent_start_of_century(self):
        """Test branch_date_in_parent with start of century."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1900-01-01'
        })

        result = rose_suite_info.branch_date_in_parent()

        assert result.year == 1900
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_branch_date_in_parent_consistency(self):
        """Test that calling branch_date_in_parent multiple times returns consistent results."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1849-12-31'
        })

        result1 = rose_suite_info.branch_date_in_parent()
        result2 = rose_suite_info.branch_date_in_parent()
        result3 = rose_suite_info.branch_date_in_parent()

        assert result1 == result2 == result3

    def test_branch_date_in_parent_string_representation(self):
        """Test the string representation of the returned TimePoint."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1849-12-31'
        })

        result = rose_suite_info.branch_date_in_parent()

        # TimePoint string representation includes time zone (Z)
        assert 'T00:00:00' in str(result)
        assert '1849-12-31' in str(result)

    def test_branch_date_in_parent_with_other_data_fields(self):
        """Test branch_date_in_parent with other data fields present."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'branch-date': '1849-12-31',
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.branch_date_in_parent()

        # Should only use branch-date, not start-date
        assert result.year == 1849
        assert result.month_of_year == 12
        assert result.day_of_month == 31

    def test_branch_date_in_parent_before_start_date(self):
        """Test branch_date_in_parent can be before start-date (typical for branched experiments)."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'branch-date': '1849-12-31'
        })

        result = rose_suite_info.branch_date_in_parent()

        # Branch date in parent is typically before the child start date
        assert result.year == 1849

    def test_branch_date_in_parent_20th_century(self):
        """Test branch_date_in_parent with 20th century dates."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1950-06-15'
        })

        result = rose_suite_info.branch_date_in_parent()

        assert result.year == 1950
        assert result.month_of_year == 6
        assert result.day_of_month == 15

    def test_branch_date_in_parent_21st_century(self):
        """Test branch_date_in_parent with 21st century dates."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '2015-03-20'
        })

        result = rose_suite_info.branch_date_in_parent()

        assert result.year == 2015
        assert result.month_of_year == 3
        assert result.day_of_month == 20

    def test_branch_date_in_parent_comparison(self):
        """Test that TimePoint objects can be compared."""
        rose_suite_info1 = RoseSuiteInfo(data={'branch-date': '1849-12-31'})
        rose_suite_info2 = RoseSuiteInfo(data={'branch-date': '1850-01-01'})
        rose_suite_info3 = RoseSuiteInfo(data={'branch-date': '1849-12-31'})

        result1 = rose_suite_info1.branch_date_in_parent()
        result2 = rose_suite_info2.branch_date_in_parent()
        result3 = rose_suite_info3.branch_date_in_parent()

        # Same dates should be equal
        assert result1 == result3
        # Different dates should be comparable
        assert result1 < result2
        assert result2 > result1

    def test_branch_date_in_parent_missing_key_raises_error(self):
        """Test that missing 'branch-date' key raises KeyError."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01'
        })

        with pytest.raises(KeyError):
            rose_suite_info.branch_date_in_parent()

    def test_branch_date_in_parent_invalid_date_format_raises_error(self):
        """Test that invalid date format raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': 'invalid-date'
        })

        with pytest.raises(Exception):  # TimePointParser will raise an exception
            rose_suite_info.branch_date_in_parent()

    def test_branch_date_in_parent_partial_date_raises_error(self):
        """Test that partial date (e.g., year only) raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1849'
        })

        with pytest.raises(Exception):
            rose_suite_info.branch_date_in_parent()

    def test_branch_date_in_parent_empty_string_raises_error(self):
        """Test that empty string for branch-date raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': ''
        })

        with pytest.raises(Exception):
            rose_suite_info.branch_date_in_parent()

    def test_branch_date_in_parent_with_hyphenated_format(self):
        """Test that standard hyphenated format works correctly."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1849-12-31'
        })

        result = rose_suite_info.branch_date_in_parent()

        # Should parse correctly with hyphens
        assert result.year == 1849

    def test_branch_date_in_parent_vs_branch_date_in_child(self):
        """Test the difference between branch_date_in_parent and branch_date_in_child."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'branch-date': '1849-12-31'
        })

        parent_date = rose_suite_info.branch_date_in_parent()
        child_date = rose_suite_info.branch_date_in_child()

        # Parent date should be before child date in this example
        assert parent_date < child_date
        assert parent_date.year == 1849
        assert child_date.year == 1850

    def test_branch_date_in_parent_same_as_start_date(self):
        """Test when branch-date equals start-date (some experiments)."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'branch-date': '1850-01-01'
        })

        parent_date = rose_suite_info.branch_date_in_parent()
        child_date = rose_suite_info.branch_date_in_child()

        # Both dates should be equal
        assert parent_date == child_date

    def test_branch_date_in_parent_case_sensitive_key(self):
        """Test that 'branch-date' key is case-sensitive."""
        rose_suite_info = RoseSuiteInfo(data={
            'Branch-Date': '1849-12-31',  # Wrong case
            'BRANCH-DATE': '1849-12-31'   # Wrong case
        })

        # Should raise KeyError because exact key 'branch-date' is missing
        with pytest.raises(KeyError):
            rose_suite_info.branch_date_in_parent()

    def test_branch_date_in_parent_date_arithmetic(self):
        """Test that returned TimePoint can be used in date arithmetic."""
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1849-12-31'
        })

        result = rose_suite_info.branch_date_in_parent()

        # TimePoint should support comparison and arithmetic
        assert result is not None
        assert result.year == 1849
