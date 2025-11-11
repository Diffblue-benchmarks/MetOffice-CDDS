"""
Tests for cdds.common.request.data_section.data_defaults function.

This module tests the data_defaults function which calculates the default values
for the data section of the request configuration.
"""

import pytest
from datetime import datetime
from unittest.mock import patch

from cdds.common.constants import DATESTAMP_PARSER_STR
from cdds.common.request.data_section import data_defaults


class TestDataDefaults:
    """Test suite for data_defaults function."""

    def test_data_defaults_returns_dict(self):
        """Test that data_defaults returns a dictionary."""
        result = data_defaults()

        assert isinstance(result, dict)

    def test_data_defaults_contains_expected_keys(self):
        """Test that data_defaults returns all expected keys."""
        result = data_defaults()

        expected_keys = [
            'data_version',
            'mass_data_class',
            'streams',
            'model_workflow_branch',
            'model_workflow_revision',
            'max_file_size'
        ]
        for key in expected_keys:
            assert key in result

    def test_data_defaults_has_correct_number_of_keys(self):
        """Test that data_defaults returns exactly the expected number of keys."""
        result = data_defaults()

        assert len(result) == 6

    def test_data_defaults_mass_data_class_value(self):
        """Test that mass_data_class has correct default value."""
        result = data_defaults()

        assert result['mass_data_class'] == 'crum'

    def test_data_defaults_streams_value(self):
        """Test that streams has correct default value."""
        result = data_defaults()

        assert result['streams'] == 'ap4 ap5 ap6 inm onm'

    def test_data_defaults_model_workflow_branch_value(self):
        """Test that model_workflow_branch has correct default value."""
        result = data_defaults()

        assert result['model_workflow_branch'] == 'cdds'

    def test_data_defaults_model_workflow_revision_value(self):
        """Test that model_workflow_revision has correct default value."""
        result = data_defaults()

        assert result['model_workflow_revision'] == 'HEAD'

    def test_data_defaults_max_file_size_value(self):
        """Test that max_file_size has correct default value."""
        result = data_defaults()

        assert result['max_file_size'] == 20e9

    def test_data_defaults_max_file_size_is_float(self):
        """Test that max_file_size is a float type."""
        result = data_defaults()

        assert isinstance(result['max_file_size'], float)

    def test_data_defaults_data_version_format(self):
        """Test that data_version is formatted according to DATESTAMP_PARSER_STR."""
        result = data_defaults()

        # Check that data_version starts with 'v' followed by 8 digits (vYYYYMMDD)
        assert result['data_version'].startswith('v')
        assert len(result['data_version']) == 9
        # Check that it can be parsed back
        datetime.strptime(result['data_version'], DATESTAMP_PARSER_STR)

    @patch('cdds.common.request.data_section.datetime')
    def test_data_defaults_data_version_uses_utcnow(self, mock_datetime):
        """Test that data_version uses datetime.utcnow()."""
        # Create a mock datetime
        mock_now = datetime(2023, 7, 15, 10, 30, 45)
        mock_datetime.utcnow.return_value = mock_now
        mock_datetime.strftime = datetime.strftime

        result = data_defaults()

        mock_datetime.utcnow.assert_called_once()
        assert result['data_version'] == 'v20230715'

    @patch('cdds.common.request.data_section.datetime')
    def test_data_defaults_data_version_different_dates(self, mock_datetime):
        """Test that data_version changes with different dates."""
        # Test with first date
        mock_now1 = datetime(2020, 1, 1, 0, 0, 0)
        mock_datetime.utcnow.return_value = mock_now1
        mock_datetime.strftime = datetime.strftime

        result1 = data_defaults()

        # Test with second date
        mock_now2 = datetime(2025, 12, 31, 23, 59, 59)
        mock_datetime.utcnow.return_value = mock_now2

        result2 = data_defaults()

        assert result1['data_version'] == 'v20200101'
        assert result2['data_version'] == 'v20251231'
        assert result1['data_version'] != result2['data_version']

    def test_data_defaults_returns_string_values_for_text_fields(self):
        """Test that text fields return string values."""
        result = data_defaults()

        assert isinstance(result['data_version'], str)
        assert isinstance(result['mass_data_class'], str)
        assert isinstance(result['streams'], str)
        assert isinstance(result['model_workflow_branch'], str)
        assert isinstance(result['model_workflow_revision'], str)

    def test_data_defaults_streams_contains_expected_stream_ids(self):
        """Test that streams contains the expected stream identifiers."""
        result = data_defaults()

        streams = result['streams'].split()
        assert 'ap4' in streams
        assert 'ap5' in streams
        assert 'ap6' in streams
        assert 'inm' in streams
        assert 'onm' in streams

    def test_data_defaults_streams_has_correct_stream_count(self):
        """Test that streams contains exactly 5 stream identifiers."""
        result = data_defaults()

        streams = result['streams'].split()
        assert len(streams) == 5

    def test_data_defaults_is_consistent_within_same_second(self):
        """Test that multiple calls within the same second return consistent defaults."""
        result1 = data_defaults()
        result2 = data_defaults()

        # All fields except potentially data_version should be identical
        assert result1['mass_data_class'] == result2['mass_data_class']
        assert result1['streams'] == result2['streams']
        assert result1['model_workflow_branch'] == result2['model_workflow_branch']
        assert result1['model_workflow_revision'] == result2['model_workflow_revision']
        assert result1['max_file_size'] == result2['max_file_size']

    def test_data_defaults_max_file_size_equals_20_billion_bytes(self):
        """Test that max_file_size equals 20 billion bytes (20 GB)."""
        result = data_defaults()

        assert result['max_file_size'] == 20000000000.0
