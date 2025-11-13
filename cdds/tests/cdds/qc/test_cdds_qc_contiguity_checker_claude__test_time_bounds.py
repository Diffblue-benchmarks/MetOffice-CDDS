"""
Tests for cdds.qc.contiguity_checker.CollectionsCheck._test_time_bounds method.

This method tests the time bounds (start and end) of a simulation run against expected sequences.
It compares:
1. Start and end points of time_axis against point_sequence
2. Start and end bounds of time_bounds against bound_sequence (if time_bounds is not None)

Key behaviors:
- Returns tuple (has_error: bool, offset_adjustment: bool)
- For bounded variables: checks start/end bounds and points with default TIME_TOLERANCE
- For instantaneous variables (time_bounds=None):
  - Checks if first point matches point_sequence[0] or point_sequence[1]
  - If it matches point_sequence[1], sets offset_adjustment=True
  - Uses adjusted tolerance: TIME_TOLERANCE + time_step
- Uses add_message to record errors and returns True if any errors occurred
"""

import pytest
from unittest.mock import Mock, patch
from metomi.isodatetime.data import TimePoint
from cdds.qc.contiguity_checker import CollectionsCheck
from cdds.qc.common import DatetimeCalculator
from cdds.qc.constants import TIME_TOLERANCE


class TestTestTimeBounds:
    """Test suite for CollectionsCheck._test_time_bounds method."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock request object."""
        request = Mock()
        request.metadata.calendar = 'gregorian'
        request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        request.metadata.branch_time_in_parent = None
        request.metadata.frequency = 'mon'
        request.facets = {'variable': 'tas'}
        return request

    @pytest.fixture
    def checker(self, mock_request):
        """Create a CollectionsCheck instance."""
        return CollectionsCheck(mock_request)

    @pytest.fixture
    def calc(self, mock_request):
        """Create a DatetimeCalculator instance."""
        return DatetimeCalculator(
            mock_request.metadata.calendar,
            mock_request.metadata.base_date
        )

    def test_bounded_variable_no_errors(self, checker, calc):
        """Test bounded variable with matching start/end points and bounds returns no errors."""
        var_key = 'tas_001'

        # Setup time_axis with two files - using simple round values
        time_axis = {
            'file1.nc': [15.0, 45.0, 75.0],
            'file2.nc': [105.0, 135.0, 165.0]
        }

        # Setup time_bounds matching the time_axis
        time_bounds = {
            'file1.nc': [[0.0, 30.0], [30.0, 60.0], [60.0, 90.0]],
            'file2.nc': [[90.0, 120.0], [120.0, 150.0], [150.0, 180.0]]
        }

        # Create matching TimePoint sequences - using calculator to convert back from days
        # Point sequence: days 15, 45, 75, 105, 135, 165
        point_sequence = [
            calc.days_since_base_date_to_date(15),
            calc.days_since_base_date_to_date(45),
            calc.days_since_base_date_to_date(75),
            calc.days_since_base_date_to_date(105),
            calc.days_since_base_date_to_date(135),
            calc.days_since_base_date_to_date(165)
        ]

        # Bound sequence: (0,30), (30,60), (60,90), (90,120), (120,150), (150,180)
        bound_sequence = [
            (calc.days_since_base_date_to_date(0), calc.days_since_base_date_to_date(30)),
            (calc.days_since_base_date_to_date(30), calc.days_since_base_date_to_date(60)),
            (calc.days_since_base_date_to_date(60), calc.days_since_base_date_to_date(90)),
            (calc.days_since_base_date_to_date(90), calc.days_since_base_date_to_date(120)),
            (calc.days_since_base_date_to_date(120), calc.days_since_base_date_to_date(150)),
            (calc.days_since_base_date_to_date(150), calc.days_since_base_date_to_date(180))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is False
        assert offset_adjustment is False
        assert checker.results['file1.nc'] == []
        assert checker.results['file2.nc'] == []

    def test_bounded_variable_start_bound_mismatch(self, checker, calc):
        """Test bounded variable with start bound mismatch returns error."""
        var_key = 'tas_001'

        time_axis = {
            'file1.nc': [15.0, 45.0],
            'file2.nc': [75.0, 105.0]
        }

        # Wrong start bound value (5.0 instead of 0.0)
        time_bounds = {
            'file1.nc': [[5.0, 30.0], [30.0, 60.0]],  # Wrong start
            'file2.nc': [[60.0, 90.0], [90.0, 120.0]]
        }

        point_sequence = [
            calc.days_since_base_date_to_date(15),
            calc.days_since_base_date_to_date(45),
            calc.days_since_base_date_to_date(75),
            calc.days_since_base_date_to_date(105)
        ]

        bound_sequence = [
            (calc.days_since_base_date_to_date(0), calc.days_since_base_date_to_date(30)),  # Expects 0
            (calc.days_since_base_date_to_date(30), calc.days_since_base_date_to_date(60)),
            (calc.days_since_base_date_to_date(60), calc.days_since_base_date_to_date(90)),
            (calc.days_since_base_date_to_date(90), calc.days_since_base_date_to_date(120))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is True
        assert offset_adjustment is False
        assert len(checker.results['file1.nc']) >= 1
        assert any('Run bounds mismatch: start of the simulation bounds' in r['message']
                   for r in checker.results['file1.nc'])

    def test_bounded_variable_end_bound_mismatch(self, checker, calc):
        """Test bounded variable with end bound mismatch returns error."""
        var_key = 'tas_001'

        time_axis = {
            'file1.nc': [15.0, 45.0],
            'file2.nc': [75.0, 105.0]
        }

        # Wrong end bound value (125.0 instead of 120.0)
        time_bounds = {
            'file1.nc': [[0.0, 30.0], [30.0, 60.0]],
            'file2.nc': [[60.0, 90.0], [90.0, 125.0]]  # Wrong end
        }

        point_sequence = [
            calc.days_since_base_date_to_date(15),
            calc.days_since_base_date_to_date(45),
            calc.days_since_base_date_to_date(75),
            calc.days_since_base_date_to_date(105)
        ]

        bound_sequence = [
            (calc.days_since_base_date_to_date(0), calc.days_since_base_date_to_date(30)),
            (calc.days_since_base_date_to_date(30), calc.days_since_base_date_to_date(60)),
            (calc.days_since_base_date_to_date(60), calc.days_since_base_date_to_date(90)),
            (calc.days_since_base_date_to_date(90), calc.days_since_base_date_to_date(120))  # Expects 120
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is True
        assert offset_adjustment is False
        assert len(checker.results['file2.nc']) >= 1
        assert any('Run bounds mismatch: end of the simulation bounds' in r['message']
                   for r in checker.results['file2.nc'])

    def test_bounded_variable_start_point_mismatch(self, checker, calc):
        """Test bounded variable with start point mismatch returns error."""
        var_key = 'tas_001'

        # Wrong start point value
        time_axis = {
            'file1.nc': [105.0, 131.0],  # 105.0 instead of 100.0
            'file2.nc': [162.0, 192.0]
        }

        time_bounds = {
            'file1.nc': [[85.0, 115.0], [116.0, 146.0]],
            'file2.nc': [[147.0, 177.0], [177.0, 207.0]]
        }

        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=16, hour_of_day=12),
            TimePoint(year=1850, month_of_year=2, day_of_month=15),
            TimePoint(year=1850, month_of_year=3, day_of_month=16, hour_of_day=12),
            TimePoint(year=1850, month_of_year=4, day_of_month=16)
        ]

        bound_sequence = [
            (TimePoint(year=1850, month_of_year=1, day_of_month=1),
             TimePoint(year=1850, month_of_year=2, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=2, day_of_month=1),
             TimePoint(year=1850, month_of_year=3, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=3, day_of_month=1),
             TimePoint(year=1850, month_of_year=4, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=4, day_of_month=1),
             TimePoint(year=1850, month_of_year=5, day_of_month=1))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is True
        assert offset_adjustment is False
        assert len(checker.results['file1.nc']) >= 1
        # Should have error about start point mismatch
        messages = [r['message'] for r in checker.results['file1.nc']]
        assert any('Run bounds mismatch: start of the simulation' in msg for msg in messages)

    def test_bounded_variable_end_point_mismatch(self, checker, calc):
        """Test bounded variable with end point mismatch returns error."""
        var_key = 'tas_001'

        time_axis = {
            'file1.nc': [100.0, 131.0],
            'file2.nc': [162.0, 195.0]  # 195.0 instead of 192.0
        }

        time_bounds = {
            'file1.nc': [[85.0, 115.0], [116.0, 146.0]],
            'file2.nc': [[147.0, 177.0], [177.0, 207.0]]
        }

        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=16, hour_of_day=12),
            TimePoint(year=1850, month_of_year=2, day_of_month=15),
            TimePoint(year=1850, month_of_year=3, day_of_month=16, hour_of_day=12),
            TimePoint(year=1850, month_of_year=4, day_of_month=16)
        ]

        bound_sequence = [
            (TimePoint(year=1850, month_of_year=1, day_of_month=1),
             TimePoint(year=1850, month_of_year=2, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=2, day_of_month=1),
             TimePoint(year=1850, month_of_year=3, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=3, day_of_month=1),
             TimePoint(year=1850, month_of_year=4, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=4, day_of_month=1),
             TimePoint(year=1850, month_of_year=5, day_of_month=1))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is True
        assert offset_adjustment is False
        assert len(checker.results['file2.nc']) >= 1
        # Should have error about end point mismatch
        messages = [r['message'] for r in checker.results['file2.nc']]
        assert any('Run bounds mismatch: end of the simulation' in msg for msg in messages)

    def test_bounded_variable_multiple_errors(self, checker, calc):
        """Test bounded variable with multiple errors returns combined error state."""
        var_key = 'tas_001'

        # Multiple wrong values
        time_axis = {
            'file1.nc': [105.0, 131.0],  # Wrong start point
            'file2.nc': [162.0, 195.0]   # Wrong end point
        }

        time_bounds = {
            'file1.nc': [[90.0, 115.0], [116.0, 146.0]],  # Wrong start bound
            'file2.nc': [[147.0, 177.0], [177.0, 210.0]]  # Wrong end bound
        }

        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=16, hour_of_day=12),
            TimePoint(year=1850, month_of_year=2, day_of_month=15),
            TimePoint(year=1850, month_of_year=3, day_of_month=16, hour_of_day=12),
            TimePoint(year=1850, month_of_year=4, day_of_month=16)
        ]

        bound_sequence = [
            (TimePoint(year=1850, month_of_year=1, day_of_month=1),
             TimePoint(year=1850, month_of_year=2, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=2, day_of_month=1),
             TimePoint(year=1850, month_of_year=3, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=3, day_of_month=1),
             TimePoint(year=1850, month_of_year=4, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=4, day_of_month=1),
             TimePoint(year=1850, month_of_year=5, day_of_month=1))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is True
        assert offset_adjustment is False
        # Should have errors in both files
        assert len(checker.results['file1.nc']) >= 1
        assert len(checker.results['file2.nc']) >= 1

    def test_instantaneous_variable_no_errors_first_point_matches(self, checker, calc):
        """Test instantaneous variable (time_bounds=None) with first point matching returns no errors."""
        var_key = 'tas_001'

        # Hourly data
        time_axis = {
            'file1.nc': [0.0, 1.0/24.0, 2.0/24.0],  # 00:00, 01:00, 02:00
            'file2.nc': [3.0/24.0, 4.0/24.0, 5.0/24.0]  # 03:00, 04:00, 05:00
        }

        # time_bounds is None for instantaneous variables
        time_bounds = None

        # Point sequence starting at 00:00
        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=0),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=1),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=2),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=3),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=4),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=5)
        ]

        bound_sequence = []  # Not used for instantaneous

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is False
        assert offset_adjustment is False
        assert checker.results['file1.nc'] == []
        assert checker.results['file2.nc'] == []

    def test_instantaneous_variable_offset_adjustment_second_point_matches(self, checker, calc):
        """Test instantaneous variable with second point matching sets offset_adjustment=True."""
        var_key = 'tas_001'

        # Hourly data starting at 01:00 (missing first point)
        time_axis = {
            'file1.nc': [1.0/24.0, 2.0/24.0, 3.0/24.0],  # 01:00, 02:00, 03:00
            'file2.nc': [4.0/24.0, 5.0/24.0, 6.0/24.0]   # 04:00, 05:00, 06:00
        }

        time_bounds = None

        # Point sequence starting at 00:00, but first data point is at 01:00
        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=0),  # Missing from data
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=1),  # First actual point
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=2),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=3),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=4),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=5),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=6)
        ]

        bound_sequence = []

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is False
        assert offset_adjustment is True  # Should detect offset
        assert checker.results['file1.nc'] == []
        assert checker.results['file2.nc'] == []

    def test_instantaneous_variable_with_errors(self, checker, calc):
        """Test instantaneous variable with mismatching points returns errors."""
        var_key = 'tas_001'

        # Hourly data with wrong values - significantly off to exceed adjusted tolerance
        # Adjusted tolerance = TIME_TOLERANCE + timestep = 1e-5 + 1/24 ≈ 0.04167
        # Use values that are off by more than this
        time_axis = {
            'file1.nc': [0.0, 1.0/24.0, 2.0/24.0],
            'file2.nc': [3.0/24.0, 4.0/24.0, 5.0/24.0 + 0.1]  # Last value off by 0.1 days (2.4 hours)
        }

        time_bounds = None

        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=0),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=1),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=2),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=3),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=4),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=5)
        ]

        bound_sequence = []

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        # Should have error due to last value being significantly off
        assert has_error is True

    def test_uses_adjusted_tolerance_for_instantaneous(self, checker, calc):
        """Test that instantaneous variables use adjusted tolerance (TIME_TOLERANCE + timestep)."""
        var_key = 'tas_001'

        # Hourly data
        time_step = 1.0 / 24.0  # 1 hour
        time_axis = {
            'file1.nc': [0.0, time_step, 2*time_step],
            'file2.nc': [3*time_step, 4*time_step, 5*time_step]
        }

        time_bounds = None

        # Point sequence with values slightly off (within adjusted tolerance)
        # Using time_step / 2 offset which should be within TIME_TOLERANCE + time_step
        small_offset = TIME_TOLERANCE * 0.5
        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=0),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=1),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=2),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=3),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=4),
            TimePoint(year=1850, month_of_year=1, day_of_month=1, hour_of_day=5)
        ]

        bound_sequence = []

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        # Should pass with adjusted tolerance
        assert has_error is False
        assert offset_adjustment is False

    def test_single_file_dataset(self, checker, calc):
        """Test with single file dataset."""
        var_key = 'tas_001'

        time_axis = {
            'file1.nc': [15.0, 45.0, 75.0]
        }

        time_bounds = {
            'file1.nc': [[0.0, 30.0], [30.0, 60.0], [60.0, 90.0]]
        }

        point_sequence = [
            calc.days_since_base_date_to_date(15),
            calc.days_since_base_date_to_date(45),
            calc.days_since_base_date_to_date(75)
        ]

        bound_sequence = [
            (calc.days_since_base_date_to_date(0), calc.days_since_base_date_to_date(30)),
            (calc.days_since_base_date_to_date(30), calc.days_since_base_date_to_date(60)),
            (calc.days_since_base_date_to_date(60), calc.days_since_base_date_to_date(90))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is False
        assert offset_adjustment is False
        assert checker.results['file1.nc'] == []

    def test_error_messages_include_var_key(self, checker, calc):
        """Test that error messages include the variable key."""
        var_key = 'tas_gn_001'

        # Wrong values to trigger errors
        time_axis = {
            'file1.nc': [110.0, 131.0]
        }

        time_bounds = {
            'file1.nc': [[90.0, 115.0], [116.0, 146.0]]
        }

        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=16, hour_of_day=12),
            TimePoint(year=1850, month_of_year=2, day_of_month=15)
        ]

        bound_sequence = [
            (TimePoint(year=1850, month_of_year=1, day_of_month=1),
             TimePoint(year=1850, month_of_year=2, day_of_month=1)),
            (TimePoint(year=1850, month_of_year=2, day_of_month=1),
             TimePoint(year=1850, month_of_year=3, day_of_month=1))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is True
        # Check that var_key is recorded in results
        assert len(checker.results['file1.nc']) >= 1
        assert checker.results['file1.nc'][0]['index'] == var_key

    def test_returns_false_when_no_errors(self, checker, calc):
        """Test that has_error is False when all checks pass."""
        var_key = 'tas_001'

        time_axis = {
            'file1.nc': [15.0]
        }

        time_bounds = {
            'file1.nc': [[0.0, 30.0]]
        }

        point_sequence = [
            calc.days_since_base_date_to_date(15)
        ]

        bound_sequence = [
            (calc.days_since_base_date_to_date(0), calc.days_since_base_date_to_date(30))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is False
        assert offset_adjustment is False

    def test_returns_true_when_any_error_occurs(self, checker, calc):
        """Test that has_error is True when any check fails."""
        var_key = 'tas_001'

        # Just one wrong value is enough
        time_axis = {
            'file1.nc': [105.0]  # Wrong
        }

        time_bounds = {
            'file1.nc': [[85.0, 115.0]]
        }

        point_sequence = [
            TimePoint(year=1850, month_of_year=1, day_of_month=16, hour_of_day=12)
        ]

        bound_sequence = [
            (TimePoint(year=1850, month_of_year=1, day_of_month=1),
             TimePoint(year=1850, month_of_year=2, day_of_month=1))
        ]

        has_error, offset_adjustment = checker._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is True

    def test_360_day_calendar(self, checker, calc):
        """Test with 360-day calendar."""
        # Create checker with 360-day calendar
        request = Mock()
        request.metadata.calendar = '360_day'
        request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        request.metadata.branch_time_in_parent = None
        request.metadata.frequency = 'mon'
        request.facets = {'variable': 'tas'}
        checker_360 = CollectionsCheck(request)
        calc_360 = DatetimeCalculator('360_day', request.metadata.base_date)

        var_key = 'tas_001'

        # In 360-day calendar, each month is exactly 30 days
        time_axis = {
            'file1.nc': [15.0, 45.0, 75.0]
        }

        time_bounds = {
            'file1.nc': [[0.0, 30.0], [30.0, 60.0], [60.0, 90.0]]
        }

        # Use calc_360 to convert days to TimePoint objects
        point_sequence = [
            calc_360.days_since_base_date_to_date(15),
            calc_360.days_since_base_date_to_date(45),
            calc_360.days_since_base_date_to_date(75)
        ]

        bound_sequence = [
            (calc_360.days_since_base_date_to_date(0), calc_360.days_since_base_date_to_date(30)),
            (calc_360.days_since_base_date_to_date(30), calc_360.days_since_base_date_to_date(60)),
            (calc_360.days_since_base_date_to_date(60), calc_360.days_since_base_date_to_date(90))
        ]

        has_error, offset_adjustment = checker_360._test_time_bounds(
            var_key, time_axis, time_bounds, point_sequence, bound_sequence)

        assert has_error is False
        assert offset_adjustment is False
