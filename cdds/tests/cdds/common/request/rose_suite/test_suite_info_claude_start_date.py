"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteInfo.start_date method.

This module tests the start_date method which:
- Extracts the 'start-date' from the data dictionary
- Formats it as an ISO datetime string with time 00:00:00
- Parses it using TimePointParser to return a TimePoint object
"""

import pytest
from metomi.isodatetime.data import TimePoint

from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo


class TestRoseSuiteInfoStartDate:
    """Tests for the RoseSuiteInfo.start_date method."""

    def test_start_date_basic(self):
        """Test start_date with a basic date."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        assert isinstance(result, TimePoint)
        assert str(result) == '1850-01-01T00:00:00Z'

    def test_start_date_historical_experiment(self):
        """Test start_date with historical experiment date."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.start_date()

        assert isinstance(result, TimePoint)
        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 1
        assert result.hour_of_day == 0
        assert result.minute_of_hour == 0
        assert result.second_of_minute == 0

    def test_start_date_different_dates(self):
        """Test start_date with various dates."""
        test_dates = [
            ('1850-01-01', 1850, 1, 1),
            ('1950-01-01', 1950, 1, 1),
            ('2000-06-15', 2000, 6, 15),
            ('2015-01-01', 2015, 1, 1),
            ('1999-02-28', 1999, 2, 28),
        ]

        for date_str, expected_year, expected_month, expected_day in test_dates:
            rose_suite_info = RoseSuiteInfo(data={'start-date': date_str})
            result = rose_suite_info.start_date()

            assert result.year == expected_year
            assert result.month_of_year == expected_month
            assert result.day_of_month == expected_day
            assert result.hour_of_day == 0
            assert result.minute_of_hour == 0

    def test_start_date_time_is_midnight(self):
        """Test that start_date always sets time to midnight (00:00:00)."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        # Time should always be 00:00:00
        assert result.hour_of_day == 0
        assert result.minute_of_hour == 0
        assert result.second_of_minute == 0

    def test_start_date_returns_timepoint(self):
        """Test that start_date returns a TimePoint object."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        assert isinstance(result, TimePoint)
        # TimePoint should have the expected attributes
        assert hasattr(result, 'year')
        assert hasattr(result, 'month_of_year')
        assert hasattr(result, 'day_of_month')

    def test_start_date_leap_year(self):
        """Test start_date with leap year date."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '2000-02-29'  # 2000 is a leap year
        })

        result = rose_suite_info.start_date()

        assert result.year == 2000
        assert result.month_of_year == 2
        assert result.day_of_month == 29

    def test_start_date_start_of_year(self):
        """Test start_date with start of year date."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_start_of_century(self):
        """Test start_date with start of century."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1900-01-01'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1900
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_consistency(self):
        """Test that calling start_date multiple times returns consistent results."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result1 = rose_suite_info.start_date()
        result2 = rose_suite_info.start_date()
        result3 = rose_suite_info.start_date()

        assert result1 == result2 == result3

    def test_start_date_string_representation(self):
        """Test the string representation of the returned TimePoint."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        # TimePoint string representation includes time zone (Z)
        assert 'T00:00:00' in str(result)
        assert '1850-01-01' in str(result)

    def test_start_date_with_other_data_fields(self):
        """Test start_date with other data fields present."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'branch-date': '1849-12-31',
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.start_date()

        # Should only use start-date
        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_before_end_date(self):
        """Test start_date is before end-date (typical for experiments)."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        # Start date should be before end date
        assert start < end
        assert start.year == 1850
        assert end.year == 2014

    def test_start_date_19th_century(self):
        """Test start_date with 19th century dates."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_20th_century(self):
        """Test start_date with 20th century dates."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1950-01-01'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1950
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_21st_century(self):
        """Test start_date with 21st century dates."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '2015-01-01'
        })

        result = rose_suite_info.start_date()

        assert result.year == 2015
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_comparison(self):
        """Test that TimePoint objects can be compared."""
        rose_suite_info1 = RoseSuiteInfo(data={'start-date': '1850-01-01'})
        rose_suite_info2 = RoseSuiteInfo(data={'start-date': '1950-01-01'})
        rose_suite_info3 = RoseSuiteInfo(data={'start-date': '1850-01-01'})

        result1 = rose_suite_info1.start_date()
        result2 = rose_suite_info2.start_date()
        result3 = rose_suite_info3.start_date()

        # Same dates should be equal
        assert result1 == result3
        # Different dates should be comparable
        assert result1 < result2
        assert result2 > result1

    def test_start_date_missing_key_raises_error(self):
        """Test that missing 'start-date' key raises KeyError."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'end-date': '2014-12-31'
        })

        with pytest.raises(KeyError):
            rose_suite_info.start_date()

    def test_start_date_invalid_date_format_raises_error(self):
        """Test that invalid date format raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': 'invalid-date'
        })

        with pytest.raises(Exception):  # TimePointParser will raise an exception
            rose_suite_info.start_date()

    def test_start_date_partial_date_raises_error(self):
        """Test that partial date (e.g., year only) raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850'
        })

        with pytest.raises(Exception):
            rose_suite_info.start_date()

    def test_start_date_empty_string_raises_error(self):
        """Test that empty string for start-date raises an error."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': ''
        })

        with pytest.raises(Exception):
            rose_suite_info.start_date()

    def test_start_date_with_hyphenated_format(self):
        """Test that standard hyphenated format works correctly."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        # Should parse correctly with hyphens
        assert result.year == 1850

    def test_start_date_vs_end_date(self):
        """Test the difference between start_date and end_date."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        # Start date should be before end date
        assert start < end
        assert start.year == 1850
        assert end.year == 2014

    def test_start_date_same_as_end_date(self):
        """Test when start-date equals end-date (single timestep experiments)."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '1850-01-01'
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        # Both dates should be equal
        assert start == end

    def test_start_date_case_sensitive_key(self):
        """Test that 'start-date' key is case-sensitive."""
        rose_suite_info = RoseSuiteInfo(data={
            'Start-Date': '1850-01-01',  # Wrong case
            'START-DATE': '1850-01-01'   # Wrong case
        })

        # Should raise KeyError because exact key 'start-date' is missing
        with pytest.raises(KeyError):
            rose_suite_info.start_date()

    def test_start_date_date_arithmetic(self):
        """Test that returned TimePoint can be used in date arithmetic."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        # TimePoint should support comparison and arithmetic
        assert result is not None
        assert result.year == 1850

    def test_start_date_long_simulation(self):
        """Test start_date for a long climate simulation."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'start-date': '1850-01-01',
            'end-date': '2350-12-31'  # 500 year simulation
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        assert start < end
        assert end.year - start.year == 500

    def test_start_date_short_simulation(self):
        """Test start_date for a short simulation."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '1850-12-31'  # One year simulation
        })

        start = rose_suite_info.start_date()
        end = rose_suite_info.end_date()

        assert start < end
        assert end.year == start.year

    def test_start_date_with_different_experiments(self):
        """Test start_date with different experiment configurations."""
        experiments = [
            {'experiment-id': 'piControl', 'start-date': '1850-01-01'},
            {'experiment-id': 'historical', 'start-date': '1850-01-01'},
            {'experiment-id': 'ssp585', 'start-date': '2015-01-01'},
            {'start-date': '1950-01-01'},
        ]

        for exp_data in experiments:
            rose_suite_info = RoseSuiteInfo(data=exp_data)
            result = rose_suite_info.start_date()

            assert isinstance(result, TimePoint)
            assert result.year == int(exp_data['start-date'][:4])

    def test_start_date_non_empty_result(self):
        """Test that start_date returns a valid TimePoint."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        assert result is not None
        assert isinstance(result, TimePoint)

    def test_start_date_with_multiple_instances(self):
        """Test start_date with multiple RoseSuiteInfo instances."""
        rose_suite_info1 = RoseSuiteInfo(data={'start-date': '1850-01-01'})
        rose_suite_info2 = RoseSuiteInfo(data={'start-date': '2015-01-01'})
        rose_suite_info3 = RoseSuiteInfo(data={'start-date': '1850-01-01'})

        result1 = rose_suite_info1.start_date()
        result2 = rose_suite_info2.start_date()
        result3 = rose_suite_info3.start_date()

        # Instances with same date should return equal TimePoints
        assert result1 == result3
        # Different dates should not be equal
        assert result1 != result2

    def test_start_date_path_components(self):
        """Test that the TimePoint has expected components."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.start_date()

        # Should have all date/time components
        assert hasattr(result, 'year')
        assert hasattr(result, 'month_of_year')
        assert hasattr(result, 'day_of_month')
        assert hasattr(result, 'hour_of_day')
        assert hasattr(result, 'minute_of_hour')
        assert hasattr(result, 'second_of_minute')

    def test_start_date_typical_historical_run(self):
        """Test start_date with typical historical experiment."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_typical_ssp_run(self):
        """Test start_date with typical SSP experiment."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'ssp585',
            'start-date': '2015-01-01',
            'end-date': '2100-12-31'
        })

        result = rose_suite_info.start_date()

        assert result.year == 2015
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_typical_picontrol_run(self):
        """Test start_date with typical piControl experiment."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'start-date': '1850-01-01',
            'end-date': '2350-12-31'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 1

    def test_start_date_mid_year_start(self):
        """Test start_date with mid-year start date."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-07-01'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1850
        assert result.month_of_year == 7
        assert result.day_of_month == 1

    def test_start_date_end_of_month(self):
        """Test start_date with end of month date."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-31'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 31

    def test_start_date_february_non_leap_year(self):
        """Test start_date with February in non-leap year."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-02-28'
        })

        result = rose_suite_info.start_date()

        assert result.year == 1850
        assert result.month_of_year == 2
        assert result.day_of_month == 28

    def test_start_date_vs_branch_date_in_child(self):
        """Test that start_date and branch_date_in_child use the same field."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'branch-date': '1849-12-31'
        })

        start = rose_suite_info.start_date()
        branch_child = rose_suite_info.branch_date_in_child()

        # Both should use 'start-date' field
        assert start == branch_child

    def test_start_date_independence_from_branch_date(self):
        """Test that start_date is independent of branch-date field."""
        rose_suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'branch-date': '1849-12-31'
        })

        result = rose_suite_info.start_date()

        # Should use 'start-date', not 'branch-date'
        assert result.year == 1850
        assert result.month_of_year == 1
        assert result.day_of_month == 1
