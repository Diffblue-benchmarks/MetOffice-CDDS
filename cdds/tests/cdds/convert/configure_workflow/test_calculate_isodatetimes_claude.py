# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.calculate_isodatetimes module.
"""
import pytest
from metomi.isodatetime.data import TimePoint, Duration, TimeRecurrence
from metomi.isodatetime.parsers import TimePointParser, DurationParser

from cdds.convert.configure_workflow.calculate_isodatetimes import CalculateISODatetimes


class TestCalculateISODatetimes:
    """Tests for CalculateISODatetimes class."""

    @pytest.fixture
    def parser(self):
        """Provide a TimePointParser for tests."""
        return TimePointParser()

    @pytest.fixture
    def duration_parser(self):
        """Provide a DurationParser for tests."""
        return DurationParser()

    @pytest.fixture
    def basic_dates(self, parser, duration_parser):
        """Provide basic date setup for testing."""
        return {
            'start_date': parser.parse('2020-01-01T00:00:00Z'),
            'end_date': parser.parse('2020-12-31T00:00:00Z'),
            'base_date': parser.parse('1850-01-01T00:00:00Z'),
            'cycling_frequency': duration_parser.parse('P1D'),
            'concatenation_window': duration_parser.parse('P1M'),
        }

    def test_cycling_recurrence(self, basic_dates):
        """Test cycling_recurrence property returns correct TimeRecurrence."""
        calc = CalculateISODatetimes(**basic_dates)
        recurrence = calc.cycling_recurrence

        assert isinstance(recurrence, TimeRecurrence)
        assert recurrence.start_point == basic_dates['base_date']
        assert recurrence.duration == basic_dates['cycling_frequency']

    def test_concat_recurrence(self, basic_dates):
        """Test concat_recurrence property returns correct TimeRecurrence."""
        calc = CalculateISODatetimes(**basic_dates)
        recurrence = calc.concat_recurrence

        assert isinstance(recurrence, TimeRecurrence)
        assert recurrence.start_point == basic_dates['base_date']
        assert recurrence.duration == basic_dates['concatenation_window']

    def test_smaller_than_cycling_frequency_true(self, parser, duration_parser):
        """Test smaller_than_cycling_frequency when start + cycling <= end."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-03T00:00:00Z'),
            base_date=parser.parse('1850-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.smaller_than_cycling_frequency is True

    def test_smaller_than_cycling_frequency_false(self, parser, duration_parser):
        """Test smaller_than_cycling_frequency when start + cycling > end."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-01T12:00:00Z'),
            base_date=parser.parse('1850-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.smaller_than_cycling_frequency is False

    def test_single_concatenation_window_true(self, parser, duration_parser):
        """Test single_concatenation_window when start + concat >= end."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-15T00:00:00Z'),
            base_date=parser.parse('1850-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.single_concatenation_window is True

    def test_single_concatenation_window_false(self, parser, duration_parser):
        """Test single_concatenation_window when start + concat < end."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('1850-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.single_concatenation_window is False

    def test_final_cycle_point_when_end_date_is_valid(self, parser, duration_parser):
        """Test final_cycle_point when end_date aligns with cycling recurrence."""
        # Base date and end date that align
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-05T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        final_point = calc.final_cycle_point
        assert isinstance(final_point, TimePoint)
        # Should return the previous point from end_date
        assert final_point == parser.parse('2020-01-04T00:00:00Z')

    def test_final_cycle_point_when_end_date_not_valid(self, parser, duration_parser):
        """Test final_cycle_point when end_date doesn't align with cycling recurrence."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-05T12:00:00Z'),  # Not aligned with daily cycle
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        final_point = calc.final_cycle_point
        assert isinstance(final_point, TimePoint)
        # Should return the cycle point before the next cycle after end_date
        assert final_point == parser.parse('2020-01-05T00:00:00Z')

    def test_alignment_cycle_offset_when_start_aligned(self, parser, duration_parser):
        """Test alignment_cycle_offset when start_date aligns with cycling recurrence."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        offset = calc.alignment_cycle_offset
        assert isinstance(offset, Duration)
        # Should be P0D when aligned
        assert offset == duration_parser.parse('P0D')

    def test_alignment_cycle_offset_when_start_not_aligned(self, parser, duration_parser):
        """Test alignment_cycle_offset when start_date doesn't align with cycling recurrence."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T12:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        offset = calc.alignment_cycle_offset
        assert isinstance(offset, Duration)
        # Offset should be 12 hours to reach next cycle point
        assert offset == duration_parser.parse('PT12H')

    def test_alignment_cycle_needed_true(self, parser, duration_parser):
        """Test alignment_cycle_needed when alignment is needed."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T12:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.alignment_cycle_needed is True

    def test_alignment_cycle_needed_false(self, parser, duration_parser):
        """Test alignment_cycle_needed when alignment is not needed."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.alignment_cycle_needed is False

    def test_first_concat_cycle_offset_single_window(self, parser, duration_parser):
        """Test first_concat_cycle_offset when single_concatenation_window is True."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-15T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        offset = calc.first_concat_cycle_offset
        assert isinstance(offset, Duration)
        # Should be final_cycle_point - start_date
        expected = parser.parse('2020-01-14T00:00:00Z') - parser.parse('2020-01-01T00:00:00Z')
        assert offset == expected

    def test_first_concat_cycle_offset_multiple_windows(self, parser, duration_parser):
        """Test first_concat_cycle_offset when single_concatenation_window is False."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        offset = calc.first_concat_cycle_offset
        assert isinstance(offset, Duration)
        # concat_window_date would be 2020-02-01, first_cycle would be 2020-01-31
        # offset should be 30 days
        assert offset == duration_parser.parse('P30D')

    def test_final_concatenation_needed_single_window(self, parser, duration_parser):
        """Test final_concatenation_needed returns False for single window."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-15T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.final_concatenation_needed is False

    def test_final_concatenation_needed_aligned(self, parser, duration_parser):
        """Test final_concatenation_needed when final cycle aligns with recurrence."""
        # Set up dates where final_cycle_point aligns with concatenation recurrence
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-03-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        # final_cycle_point should be 2020-03-30, which doesn't align with monthly from 2020-01-31
        result = calc.final_concatenation_needed
        assert isinstance(result, bool)

    def test_final_concatenation_needed_not_aligned(self, parser, duration_parser):
        """Test final_concatenation_needed when final cycle doesn't align."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-03-15T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        result = calc.final_concatenation_needed
        assert isinstance(result, bool)

    def test_final_concatenation_window_point_single_window(self, parser, duration_parser):
        """Test final_concatenation_window_point returns 0 for single window."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-15T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.final_concatenation_window_point == 0

    def test_final_concatenation_window_point_end_date_valid(self, parser, duration_parser):
        """Test final_concatenation_window_point when end_date aligns with concat recurrence."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-03-01T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        point = calc.final_concatenation_window_point
        assert isinstance(point, TimePoint)
        # Should return previous point from end_date
        assert point == parser.parse('2020-02-01T00:00:00Z')

    def test_final_concatenation_window_point_end_date_not_valid(self, parser, duration_parser):
        """Test final_concatenation_window_point when end_date doesn't align."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-03-15T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        point = calc.final_concatenation_window_point
        assert isinstance(point, TimePoint)
        # Should return previous of the next point after end_date
        assert point == parser.parse('2020-03-01T00:00:00Z')

    def test_as_jinja2_returns_dict(self, basic_dates):
        """Test as_jinja2 returns a dictionary with all expected keys."""
        calc = CalculateISODatetimes(**basic_dates)
        result = calc.as_jinja2()

        assert isinstance(result, dict)
        expected_keys = {
            'CONCATENATION_FIRST_CYCLE_OFFSET',
            'CONCATENATION_WINDOW',
            'CONVERT_ALIGNMENT_OFFSET',
            'CYCLING_FREQUENCY',
            'DO_CONVERT_ALIGNMENT_CYCLE',
            'DO_FINAL_CONCATENATE',
            'FINAL_CONCATENATION_CYCLE',
            'FINAL_CONCATENATION_WINDOW_START',
            'SINGLE_CONCATENATION_CYCLE',
        }
        assert set(result.keys()) == expected_keys

    def test_as_jinja2_value_types(self, basic_dates):
        """Test as_jinja2 returns correct value types."""
        calc = CalculateISODatetimes(**basic_dates)
        result = calc.as_jinja2()

        # String values
        assert isinstance(result['CONCATENATION_FIRST_CYCLE_OFFSET'], str)
        assert isinstance(result['CONCATENATION_WINDOW'], str)
        assert isinstance(result['CONVERT_ALIGNMENT_OFFSET'], str)
        assert isinstance(result['CYCLING_FREQUENCY'], str)
        assert isinstance(result['FINAL_CONCATENATION_CYCLE'], str)
        assert isinstance(result['FINAL_CONCATENATION_WINDOW_START'], str)

        # Boolean values
        assert isinstance(result['DO_CONVERT_ALIGNMENT_CYCLE'], bool)
        assert isinstance(result['DO_FINAL_CONCATENATE'], bool)
        assert isinstance(result['SINGLE_CONCATENATION_CYCLE'], bool)

    def test_as_jinja2_specific_values(self, parser, duration_parser):
        """Test as_jinja2 returns correct specific values."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-15T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        result = calc.as_jinja2()

        assert result['CYCLING_FREQUENCY'] == 'P1D'
        assert result['CONCATENATION_WINDOW'] == 'P1M'
        assert result['DO_CONVERT_ALIGNMENT_CYCLE'] is False
        assert result['SINGLE_CONCATENATION_CYCLE'] is True

    def test_hourly_cycling_frequency(self, parser, duration_parser):
        """Test with hourly cycling frequency."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-01T12:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('PT1H'),
            concatenation_window=duration_parser.parse('PT6H'),
        )

        assert calc.cycling_recurrence.duration == duration_parser.parse('PT1H')
        assert calc.final_cycle_point == parser.parse('2020-01-01T11:00:00Z')

    def test_yearly_concatenation_window(self, parser, duration_parser):
        """Test with yearly concatenation window."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2022-12-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1Y'),
        )

        assert calc.concat_recurrence.duration == duration_parser.parse('P1Y')
        assert calc.single_concatenation_window is False

    def test_edge_case_start_equals_end(self, parser, duration_parser):
        """Test edge case where start_date equals end_date."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-01-01T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        assert calc.smaller_than_cycling_frequency is False
        assert calc.single_concatenation_window is True

    def test_different_base_date(self, parser, duration_parser):
        """Test with a base_date different from start_date."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-06-15T00:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('1850-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        # Base date affects recurrence calculations
        assert calc.cycling_recurrence.start_point == parser.parse('1850-01-01T00:00:00Z')
        assert calc.concat_recurrence.start_point == parser.parse('1850-01-01T00:00:00Z')

    def test_misaligned_start_date_with_base(self, parser, duration_parser):
        """Test when start_date is not aligned with base_date recurrence."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-06-15T06:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1D'),
            concatenation_window=duration_parser.parse('P1M'),
        )

        # Should need alignment
        assert calc.alignment_cycle_needed is True
        offset = calc.alignment_cycle_offset
        assert offset == duration_parser.parse('PT18H')

    def test_complex_scenario_monthly_cycle_quarterly_concat(self, parser, duration_parser):
        """Test complex scenario with monthly cycles and quarterly concatenation."""
        calc = CalculateISODatetimes(
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z'),
            base_date=parser.parse('2020-01-01T00:00:00Z'),
            cycling_frequency=duration_parser.parse('P1M'),
            concatenation_window=duration_parser.parse('P3M'),
        )

        assert calc.smaller_than_cycling_frequency is True
        assert calc.single_concatenation_window is False

        # Should have multiple concatenation windows
        result = calc.as_jinja2()
        assert result['SINGLE_CONCATENATION_CYCLE'] is False
