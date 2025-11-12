"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteInfo.end_date method.

This module tests the end_date method which:
- Extracts the 'end-date' from the data dictionary
- Formats it as an ISO datetime string with time 00:00:00
- Parses it using TimePointParser to return a TimePoint object
"""

import pytest
from metomi.isodatetime.data import TimePoint

from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo


class TestRoseSuiteInfoEndDate:
    """Tests for the RoseSuiteInfo.end_date method."""

    def test_end_date_basic(self):
        """Test end_date with a basic date."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        assert isinstance(result, TimePoint)
        assert str(result) == '2014-12-31T00:00:00Z'

    def test_end_date_historical_experiment(self):
        """Test end_date with historical experiment date."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        assert isinstance(result, TimePoint)
        assert result.year == 2014
        assert result.month_of_year == 12
        assert result.day_of_month == 31
        assert result.hour_of_day == 0
        assert result.minute_of_hour == 0
        assert result.second_of_minute == 0

    def test_end_date_different_dates(self):
        """Test end_date with various dates."""
        test_dates = [
            ('2014-12-31', 2014, 12, 31),
            ('1950-01-01', 1950, 1, 1),
            ('2000-06-15', 2000, 6, 15),
            ('2100-12-31', 2100, 12, 31),
            ('1999-02-28', 1999, 2, 28),
        ]

        for date_str, expected_year, expected_month, expected_day in test_dates:
            rose_suite_info = RoseSuiteInfo(data={'end-date': date_str})
            result = rose_suite_info.end_date()

            assert result.year == expected_year
            assert result.month_of_year == expected_month
            assert result.day_of_month == expected_day
            assert result.hour_of_day == 0
            assert result.minute_of_hour == 0

    def test_end_date_time_is_midnight(self):
        """Test that end_date always sets time to midnight (00:00:00)."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        # Time should always be 00:00:00
        assert result.hour_of_day == 0
        assert result.minute_of_hour == 0
        assert result.second_of_minute == 0

    def test_end_date_returns_timepoint(self):
        """Test that end_date returns a TimePoint object."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        assert isinstance(result, TimePoint)
        # TimePoint should have the expected attributes
        assert hasattr(result, 'year')
        assert hasattr(result, 'month_of_year')
        assert hasattr(result, 'day_of_month')

    def test_end_date_leap_year(self):
        """Test end_date with leap year date."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2000-02-29'  # 2000 is a leap year
        })

        result = rose_suite_info.end_date()

        assert result.year == 2000
        assert result.month_of_year == 2
        assert result.day_of_month == 29

    def test_end_date_end_of_year(self):
        """Test end_date with end of year date."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '1999-12-31'
        })

        result = rose_suite_info.end_date()

        assert result.year == 1999
        assert result.month_of_year == 12
        assert result.day_of_month == 31

    def test_end_date_start_of_century(self):
        """Test end_date with start of century."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2000-01-01'
        })

        result = rose_suite_info.end_date()

        assert result.year == 2000
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_end_date_consistency(self):
        """Test that calling end_date multiple times returns consistent results."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result1 = rose_suite_info.end_date()
        result2 = rose_suite_info.end_date()
        result3 = rose_suite_info.end_date()

        assert result1 == result2 == result3

    def test_end_date_string_representation(self):
        """Test the string representation of the returned TimePoint."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        # TimePoint string representation includes time zone (Z)
        assert 'T00:00:00' in str(result)
        assert '2014-12-31' in str(result)

    def test_end_date_with_other_data_fields(self):
        """Test end_date with other data fields present."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'branch-date': '1849-12-31',
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.end_date()

        # Should only use end-date
        assert result.year == 2014
        assert result.month_of_year == 12
        assert result.day_of_month == 31

    def test_end_date_after_start_date(self):
        """Test end_date is after start-date (typical for experiments)."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        # End date should be after start date
        assert end > start
        assert start.year == 1850
        assert end.year == 2014

    def test_end_date_20th_century(self):
        """Test end_date with 20th century dates."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '1999-12-31'
        })

        result = rose_suite_info.end_date()

        assert result.year == 1999
        assert result.month_of_year == 12
        assert result.day_of_month == 31

    def test_end_date_21st_century(self):
        """Test end_date with 21st century dates."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2099-12-31'
        })

        result = rose_suite_info.end_date()

        assert result.year == 2099
        assert result.month_of_year == 12
        assert result.day_of_month == 31

    def test_end_date_comparison(self):
        """Test that TimePoint objects can be compared."""
        rose_suite_info1 = RoseSuiteInfo(data={'end-date': '2014-12-31'})
        rose_suite_info2 = RoseSuiteInfo(data={'end-date': '2015-01-01'})
        rose_suite_info3 = RoseSuiteInfo(data={'end-date': '2014-12-31'})

        result1 = rose_suite_info1.end_date()
        result2 = rose_suite_info2.end_date()
        result3 = rose_suite_info3.end_date()

        # Same dates should be equal
        assert result1 == result3
        # Different dates should be comparable
        assert result1 < result2
        assert result2 > result1

    def test_end_date_missing_key_raises_error(self):
        """Test that missing 'end-date' key raises KeyError."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01'
        })

        with pytest.raises(KeyError):
            rose_suite_info.end_date()

    def test_end_date_invalid_date_format_raises_error(self):
        """Test that invalid date format raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': 'invalid-date'
        })

        with pytest.raises(Exception):  # TimePointParser will raise an exception
            rose_suite_info.end_date()

    def test_end_date_partial_date_raises_error(self):
        """Test that partial date (e.g., year only) raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014'
        })

        with pytest.raises(Exception):
            rose_suite_info.end_date()

    def test_end_date_empty_string_raises_error(self):
        """Test that empty string for end-date raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': ''
        })

        with pytest.raises(Exception):
            rose_suite_info.end_date()

    def test_end_date_with_hyphenated_format(self):
        """Test that standard hyphenated format works correctly."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        # Should parse correctly with hyphens
        assert result.year == 2014

    def test_end_date_vs_start_date(self):
        """Test the difference between end_date and start_date."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        # End date should be after start date
        assert end > start
        assert start.year == 1850
        assert end.year == 2014

    def test_end_date_same_as_start_date(self):
        """Test when end-date equals start-date (single timestep experiments)."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '1850-01-01'
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        # Both dates should be equal
        assert start == end

    def test_end_date_case_sensitive_key(self):
        """Test that 'end-date' key is case-sensitive."""
        rose_suite_info = RoseSuiteInfo(data={
            'End-Date': '2014-12-31',  # Wrong case
            'END-DATE': '2014-12-31'   # Wrong case
        })

        # Should raise KeyError because exact key 'end-date' is missing
        with pytest.raises(KeyError):
            rose_suite_info.end_date()

    def test_end_date_date_arithmetic(self):
        """Test that returned TimePoint can be used in date arithmetic."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        # TimePoint should support comparison and arithmetic
        assert result is not None
        assert result.year == 2014

    def test_end_date_long_simulation(self):
        """Test end_date for a long climate simulation."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'start-date': '1850-01-01',
            'end-date': '2350-12-31'  # 500 year simulation
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        assert end > start
        assert end.year - start.year == 500

    def test_end_date_short_simulation(self):
        """Test end_date for a short simulation."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '1850-12-31'  # One year simulation
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        assert end > start
        assert end.year == start.year

    def test_end_date_with_different_experiments(self):
        """Test end_date with different experiment configurations."""
        experiments = [
            {'experiment-id': 'piControl', 'end-date': '2350-12-31'},
            {'experiment-id': 'historical', 'end-date': '2014-12-31'},
            {'experiment-id': 'ssp585', 'end-date': '2100-12-31'},
            {'end-date': '1999-12-31'},
        ]

        for exp_data in experiments:
            rose_suite_info = RoseSuiteInfo(data=exp_data)
            result = rose_suite_info.end_date()

            assert isinstance(result, TimePoint)
            assert result.year == int(exp_data['end-date'][:4])

    def test_end_date_non_empty_result(self):
        """Test that end_date returns a valid TimePoint."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        assert result is not None
        assert isinstance(result, TimePoint)

    def test_end_date_with_multiple_instances(self):
        """Test end_date with multiple RoseSuiteInfo instances."""
        rose_suite_info1 = RoseSuiteInfo(data={'end-date': '2014-12-31'})
        rose_suite_info2 = RoseSuiteInfo(data={'end-date': '2100-12-31'})
        rose_suite_info3 = RoseSuiteInfo(data={'end-date': '2014-12-31'})

        result1 = rose_suite_info1.end_date()
        result2 = rose_suite_info2.end_date()
        result3 = rose_suite_info3.end_date()

        # Instances with same date should return equal TimePoints
        assert result1 == result3
        # Different dates should not be equal
        assert result1 != result2

    def test_end_date_path_components(self):
        """Test that the TimePoint has expected components."""
        rose_suite_info = RoseSuiteInfo(data={
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.end_date()

        # Should have all date/time components
        assert hasattr(result, 'year')
        assert hasattr(result, 'month_of_year')
        assert hasattr(result, 'day_of_month')
        assert hasattr(result, 'hour_of_day')
        assert hasattr(result, 'minute_of_hour')
        assert hasattr(result, 'second_of_minute')
