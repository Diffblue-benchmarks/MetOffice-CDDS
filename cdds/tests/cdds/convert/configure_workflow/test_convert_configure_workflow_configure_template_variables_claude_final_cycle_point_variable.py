# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.configure_template_variables.final_cycle_point_variable method.
"""
import pytest
from unittest.mock import Mock

from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestFinalCyclePointVariable:
    """Tests for ConfigureTemplateVariables.final_cycle_point_variable method."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = '/path/to/request.cfg'
        return mock_args

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        return Mock(spec=Request)

    def test_final_cycle_point_variable_returns_dict(self, mock_arguments, mock_request):
        """Test that final_cycle_point_variable returns a dictionary."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert isinstance(result, dict)

    def test_final_cycle_point_variable_has_expected_key(self, mock_arguments, mock_request):
        """Test that final_cycle_point_variable returns dict with FINAL_CYCLE_POINT key."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert 'FINAL_CYCLE_POINT' in result
        assert len(result) == 1

    def test_final_cycle_point_variable_single_stream(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with a single stream."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2020-12-31T00:00:00Z'

    def test_final_cycle_point_variable_multiple_streams_returns_max(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable returns the maximum time point from multiple streams."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2021-06-30T00:00:00Z',
                'stream3': '2020-06-30T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        # Should return the latest date (2021-06-30)
        assert result['FINAL_CYCLE_POINT'] == '2021-06-30T00:00:00Z'

    def test_final_cycle_point_variable_two_streams_first_is_max(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable when first stream has the max date."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2021-12-31T00:00:00Z',
                'stream2': '2020-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2021-12-31T00:00:00Z'

    def test_final_cycle_point_variable_two_streams_second_is_max(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable when second stream has the max date."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2021-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2021-12-31T00:00:00Z'

    def test_final_cycle_point_variable_all_streams_same_date(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable when all streams have the same date."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2020-12-31T00:00:00Z',
                'stream3': '2020-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2020-12-31T00:00:00Z'

    def test_final_cycle_point_variable_with_different_times_same_date(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with different times on the same date."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T12:00:00Z',
                'stream2': '2020-12-31T18:00:00Z',
                'stream3': '2020-12-31T06:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        # Should return the latest time (18:00:00)
        assert result['FINAL_CYCLE_POINT'] == '2020-12-31T18:00:00Z'

    def test_final_cycle_point_variable_returns_string(self, mock_arguments, mock_request):
        """Test that final_cycle_point_variable returns a string value."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert isinstance(result['FINAL_CYCLE_POINT'], str)

    def test_final_cycle_point_variable_with_various_date_formats(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with various ISO date formats."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-01-01T00:00:00Z',
                'stream2': '20210101T000000Z',  # Different format
                'stream3': '2019-12-31T23:59:59Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        # Should parse both formats and return the max (2021-01-01)
        assert result['FINAL_CYCLE_POINT'] == '2021-01-01T00:00:00Z'

    def test_final_cycle_point_variable_with_monthly_dates(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with dates spread across months."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-01-31T00:00:00Z',
                'stream2': '2020-02-29T00:00:00Z',  # Leap year
                'stream3': '2020-03-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2020-03-31T00:00:00Z'

    def test_final_cycle_point_variable_with_yearly_span(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with dates spanning multiple years."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2018-12-31T00:00:00Z',
                'stream2': '2019-12-31T00:00:00Z',
                'stream3': '2020-12-31T00:00:00Z',
                'stream4': '2021-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2021-12-31T00:00:00Z'

    def test_final_cycle_point_variable_multiple_calls_return_same_value(self, mock_arguments, mock_request):
        """Test that multiple calls to final_cycle_point_variable return consistent values."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2021-06-30T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result1 = instance.final_cycle_point_variable()
        result2 = instance.final_cycle_point_variable()
        result3 = instance.final_cycle_point_variable()

        assert result1 == result2 == result3

    def test_final_cycle_point_variable_creates_new_dict_each_call(self, mock_arguments, mock_request):
        """Test that final_cycle_point_variable creates a new dictionary on each call."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result1 = instance.final_cycle_point_variable()
        result2 = instance.final_cycle_point_variable()

        # Should be different objects
        assert result1 is not result2
        # But with the same content
        assert result1 == result2

    def test_final_cycle_point_variable_does_not_modify_stream_config(self, mock_arguments, mock_request):
        """Test that calling final_cycle_point_variable doesn't modify stream_config."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2021-06-30T00:00:00Z'
            }
        }
        original_config = stream_config.copy()

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        _ = instance.final_cycle_point_variable()

        # stream_config should remain unchanged
        assert stream_config == original_config

    def test_final_cycle_point_variable_with_hourly_resolution(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with hourly time resolution."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2020-12-31T01:00:00Z',
                'stream3': '2020-12-31T23:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2020-12-31T23:00:00Z'

    def test_final_cycle_point_variable_with_minute_resolution(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with minute time resolution."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T23:30:00Z',
                'stream2': '2020-12-31T23:45:00Z',
                'stream3': '2020-12-31T23:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2020-12-31T23:45:00Z'

    def test_final_cycle_point_variable_with_many_streams(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with many streams."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                f'stream{i}': f'2020-{i+1:02d}-15T00:00:00Z' for i in range(12)
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        # Should return December 15th (the last month)
        assert result['FINAL_CYCLE_POINT'] == '2020-12-15T00:00:00Z'

    def test_final_cycle_point_variable_preserves_timezone(self, mock_arguments, mock_request):
        """Test that final_cycle_point_variable preserves timezone information."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2021-01-01T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        # Should include the Z timezone indicator
        assert result['FINAL_CYCLE_POINT'].endswith('Z')

    def test_final_cycle_point_variable_with_early_century_dates(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with dates from early in the century."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2001-01-01T00:00:00Z',
                'stream2': '2002-01-01T00:00:00Z',
                'stream3': '2000-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '2002-01-01T00:00:00Z'

    def test_final_cycle_point_variable_with_historical_dates(self, mock_arguments, mock_request):
        """Test final_cycle_point_variable with historical dates."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '1850-01-01T00:00:00Z',
                'stream2': '1900-12-31T00:00:00Z',
                'stream3': '1950-06-15T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.final_cycle_point_variable()

        assert result['FINAL_CYCLE_POINT'] == '1950-06-15T00:00:00Z'
