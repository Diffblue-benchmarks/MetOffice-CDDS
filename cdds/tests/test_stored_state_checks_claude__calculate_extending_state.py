# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`_calculate_extending_state` in :mod:`cdds.archive.stored_state_checks`.

Note: _calculate_extending_state is a private helper function (indicated by the leading underscore).
Its behavior is already thoroughly tested through the public functions check_state_extending_embargoed
and check_state_extending_published. These tests directly test the private function for completeness.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest
from metomi.isodatetime.data import TimePoint, Duration

from cdds.archive.stored_state_checks import _calculate_extending_state


class TestCalculateExtendingState(unittest.TestCase):
    """
    Tests for :func:`_calculate_extending_state` in :mod:`cdds.archive.stored_state_checks`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create mock TimePoint objects for dates
        self.start_date_2000 = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        self.end_date_2000 = TimePoint(year=2000, month_of_year=12, day_of_month=31)
        self.start_date_2001 = TimePoint(year=2001, month_of_year=1, day_of_month=1)
        self.end_date_2001 = TimePoint(year=2001, month_of_year=12, day_of_month=31)
        self.start_date_2002 = TimePoint(year=2002, month_of_year=1, day_of_month=1)
        self.end_date_2002 = TimePoint(year=2002, month_of_year=12, day_of_month=31)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_appending_for_valid_append_operation(self, mock_plugin_store):
        """Test that APPENDING is returned for a valid append operation.

        Append logic: abs(new start - archived end) <= tolerance AND new end > archived end
        """
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Archived data: 2000 to 2000
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20200101': ['file1.nc', 'file2.nc']
        }
        var_dict = {
            'frequency': 'mon',
            # New data: starts at end_date_2000, ends at end_date_2001 (which is > end_date_2000)
            'date_range': [self.end_date_2000, self.end_date_2001]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        self.assertEqual(result, 'APPENDING')
        mock_model_file_info.get_date_range.assert_called_once()

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_prepending_for_valid_prepend_operation(self, mock_plugin_store):
        """Test that PREPENDING is returned for a valid prepend operation.

        Prepend logic: new end == archived start AND new start < archived start
        """
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Archived data: 2001 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2001,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20210101': ['file1.nc', 'file2.nc']
        }
        var_dict = {
            'frequency': 'mon',
            # New data: starts at start_date_2000, ends at start_date_2001 (which == archived start)
            'date_range': [self.start_date_2000, self.start_date_2001]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        self.assertEqual(result, 'PREPENDING')
        mock_model_file_info.get_date_range.assert_called_once()

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_for_overlapping_dates(self, mock_plugin_store):
        """Test that None is returned when dates overlap (not a valid extend operation)."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20200101': ['file1.nc', 'file2.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2000]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_entirely_within_archived(self, mock_plugin_store):
        """Test None when new data is entirely within archived range."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20200101': ['file1.nc', 'file2.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.end_date_2001]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_extracts_filenames_correctly_from_archived_data(self, mock_plugin_store):
        """Test that filenames are correctly extracted from archived_data structure."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20200101': ['/path/to/file1.nc', '/path/to/file2.nc'],
            '20200102': ['/another/path/file3.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.end_date_2000, self.end_date_2001]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Verify get_date_range was called with just filenames (not full paths)
        call_args = mock_model_file_info.get_date_range.call_args
        file_list = call_args[0][0]

        # Should have 3 files total
        self.assertEqual(len(file_list), 3)
        # Should be just filenames, not full paths
        self.assertIn('file1.nc', file_list)
        self.assertIn('file2.nc', file_list)
        self.assertIn('file3.nc', file_list)
        self.assertNotIn('/path/to/file1.nc', file_list)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_passes_frequency_to_get_date_range(self, mock_plugin_store):
        """Test that frequency is correctly passed to get_date_range."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        frequency = '6hrPt'
        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': frequency,
            'date_range': [self.end_date_2000, self.end_date_2001]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Verify frequency was passed correctly
        call_args = mock_model_file_info.get_date_range.call_args
        self.assertEqual(call_args[0][1], frequency)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_append_conditions_not_met_start_gap_too_large(
            self, mock_plugin_store):
        """Test None when start date gap is too large for non-point frequency."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.start_date_2002, self.end_date_2002]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_prepend_conditions_not_met_end_gap(
            self, mock_plugin_store):
        """Test None when end date doesn't match start of archived."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2002,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20220101': ['file1.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2000]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_handles_multiple_datestamps_in_archived_data(self, mock_plugin_store):
        """Test function handles multiple datestamps in archived data."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20200101': ['file1.nc', 'file2.nc'],
            '20200201': ['file3.nc'],
            '20200301': ['file4.nc', 'file5.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.end_date_2001, self.end_date_2002]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should collect all files from all datestamps
        call_args = mock_model_file_info.get_date_range.call_args
        file_list = call_args[0][0]
        self.assertEqual(len(file_list), 5)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_requires_new_end_greater_than_archived_end(self, mock_plugin_store):
        """Test that append requires new end date to be greater than archived end."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.end_date_2001, self.end_date_2001]  # Same end date
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should return None since end is not greater
        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_prepend_requires_new_start_less_than_archived_start(self, mock_plugin_store):
        """Test that prepend requires new start date to be less than archived start."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2001,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20210101': ['file1.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.start_date_2001]  # Same start date
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should return None since start is not less
        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_with_6hrpt_frequency_allows_tolerance(self, mock_plugin_store):
        """Test that 6hrPt frequency allows 6-hour tolerance for appending."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        # Archived ends at a specific time
        archived_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        archived_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            archived_start,
            archived_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 6 hours after archived end (exactly at tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=6)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': '6hrPt',
            'date_range': [new_start, new_end]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should return APPENDING because gap is within 6-hour tolerance
        self.assertEqual(result, 'APPENDING')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_with_3hrpt_frequency_allows_tolerance(self, mock_plugin_store):
        """Test that 3hrPt frequency allows 3-hour tolerance for appending."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        # Archived ends at a specific time
        archived_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        archived_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            archived_start,
            archived_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 3 hours after archived end (exactly at tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=3)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': '3hrPt',
            'date_range': [new_start, new_end]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should return APPENDING because gap is within 3-hour tolerance
        self.assertEqual(result, 'APPENDING')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_with_1hrpt_frequency_allows_tolerance(self, mock_plugin_store):
        """Test that 1hrPt frequency allows 1-hour tolerance for appending."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        # Archived ends at a specific time
        archived_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        archived_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            archived_start,
            archived_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 1 hour after archived end (exactly at tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=1)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': '1hrPt',
            'date_range': [new_start, new_end]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should return APPENDING because gap is within 1-hour tolerance
        self.assertEqual(result, 'APPENDING')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_with_point_frequency_exceeds_tolerance_returns_none(self, mock_plugin_store):
        """Test that point frequency with gap exceeding tolerance returns None."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        # Archived ends at a specific time
        archived_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        archived_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            archived_start,
            archived_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 7 hours after archived end (exceeds 6-hour tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=7)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': '6hrPt',
            'date_range': [new_start, new_end]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should return None because gap exceeds tolerance
        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_non_point_frequency_has_zero_tolerance(self, mock_plugin_store):
        """Test that non-point frequencies (mon, day, etc.) have zero tolerance."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        archived_end = TimePoint(year=2000, month_of_year=12, day_of_month=31)
        archived_start = TimePoint(year=2000, month_of_year=1, day_of_month=1)

        mock_model_file_info.get_date_range.return_value = (
            archived_start,
            archived_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts exactly at archived end (zero gap)
        new_start = TimePoint(year=2000, month_of_year=12, day_of_month=31)
        new_end = TimePoint(year=2001, month_of_year=12, day_of_month=31)

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [new_start, new_end]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should return APPENDING because gap is exactly 0 (within zero tolerance)
        self.assertEqual(result, 'APPENDING')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_with_different_frequency_values(self, mock_plugin_store):
        """Test function works with different frequency values."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        frequencies = ['mon', 'day', '6hr', '3hr', '1hr', '6hrPt', '3hrPt', '1hrPt', 'yr']

        for frequency in frequencies:
            archived_data = {
                '20200101': ['file1.nc']
            }
            var_dict = {
                'frequency': frequency,
                'date_range': [self.end_date_2000, self.end_date_2001]
            }

            result = _calculate_extending_state(var_dict, archived_data)

            # Should process without error and pass frequency correctly
            call_args = mock_model_file_info.get_date_range.call_args
            self.assertEqual(call_args[0][1], frequency)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_completely_after_archived(self, mock_plugin_store):
        """Test that None is returned when new data is completely after archived with a gap."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.start_date_2002, self.end_date_2002]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_completely_before_archived(self, mock_plugin_store):
        """Test that None is returned when new data is completely before archived with a gap."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2002,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        archived_data = {
            '20220101': ['file1.nc']
        }
        var_dict = {
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2000]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_tolerance_applies_to_absolute_difference(self, mock_plugin_store):
        """Test that tolerance uses abs() so it works for gaps in either direction."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        archived_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=6)
        archived_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            archived_start,
            archived_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 6 hours BEFORE archived end (negative gap, but within tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        archived_data = {
            '20200101': ['file1.nc']
        }
        var_dict = {
            'frequency': '6hrPt',
            'date_range': [new_start, new_end]
        }

        result = _calculate_extending_state(var_dict, archived_data)

        # Should return APPENDING because abs() of gap is within tolerance
        self.assertEqual(result, 'APPENDING')


if __name__ == '__main__':
    unittest.main()
