# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`check_state_extending_published` in :mod:`cdds.archive.stored_state_checks`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest
from metomi.isodatetime.data import TimePoint, Duration

from cdds.archive.stored_state_checks import check_state_extending_published


class TestCheckStateExtendingPublished(unittest.TestCase):
    """
    Tests for :func:`check_state_extending_published` in :mod:`cdds.archive.stored_state_checks`.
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
    def test_returns_none_when_no_stored_data(self, mock_plugin_store):
        """Test that None is returned when stored_data has no AVAILABLE key."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.end_date_2001]
        }

        result = check_state_extending_published(var_dict)

        self.assertIsNone(result)
        # PluginStore should not be called when there's no AVAILABLE data
        mock_plugin_store.instance.assert_not_called()

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_available_is_empty(self, mock_plugin_store):
        """Test that None is returned when AVAILABLE data is empty."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {}
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.end_date_2001]
        }

        result = check_state_extending_published(var_dict)

        self.assertIsNone(result)
        # PluginStore should not be called when AVAILABLE is empty
        mock_plugin_store.instance.assert_not_called()

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_appending_for_valid_append_operation(self, mock_plugin_store):
        """Test that APPENDING is returned for a valid append operation.

        Append logic: abs(new start - published end) <= tolerance AND new end > published end
        """
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Published data: 2000 to 2000
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            # New data: starts at end_date_2000, ends at end_date_2001 (which is > end_date_2000)
            'date_range': [self.end_date_2000, self.end_date_2001]
        }

        result = check_state_extending_published(var_dict)

        self.assertEqual(result, 'APPENDING')
        mock_model_file_info.get_date_range.assert_called_once()

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_prepending_for_valid_prepend_operation(self, mock_plugin_store):
        """Test that PREPENDING is returned for a valid prepend operation.

        Prepend logic: new end == published start AND new start < published start
        """
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Published data: 2001 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2001,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20210101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            # New data: starts at start_date_2000, ends at start_date_2001 (which == published start)
            'date_range': [self.start_date_2000, self.start_date_2001]
        }

        result = check_state_extending_published(var_dict)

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

        # Date range overlaps with published data
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2000]
        }

        result = check_state_extending_published(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_entirely_within_published(self, mock_plugin_store):
        """Test None when new data is entirely within published range."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data is within published range
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.end_date_2001]
        }

        result = check_state_extending_published(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_extracts_filenames_correctly_from_stored_data(self, mock_plugin_store):
        """Test that filenames are correctly extracted from stored_data structure."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['/path/to/file1.nc', '/path/to/file2.nc'],
                    '20200102': ['/another/path/file3.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.end_date_2000, self.end_date_2001]
        }

        result = check_state_extending_published(var_dict)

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
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': frequency,
            'date_range': [self.end_date_2000, self.end_date_2001]
        }

        result = check_state_extending_published(var_dict)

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

        # Start date is after published end (gap in data)
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2002, self.end_date_2002]
        }

        result = check_state_extending_published(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_prepend_conditions_not_met_end_gap(
            self, mock_plugin_store):
        """Test None when end date doesn't match start of published."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2002,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # End date is before published start (gap in data)
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20220101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2000]
        }

        result = check_state_extending_published(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_handles_multiple_datestamps_in_available_data(self, mock_plugin_store):
        """Test function handles multiple datestamps in AVAILABLE data."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc', 'file2.nc'],
                    '20200201': ['file3.nc'],
                    '20200301': ['file4.nc', 'file5.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.end_date_2001, self.end_date_2002]
        }

        result = check_state_extending_published(var_dict)

        # Should collect all files from all datestamps
        call_args = mock_model_file_info.get_date_range.call_args
        file_list = call_args[0][0]
        self.assertEqual(len(file_list), 5)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_ignores_other_stored_data_states(self, mock_plugin_store):
        """Test that function only looks at AVAILABLE state, not other states."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                },
                'EMBARGOED': {
                    '20210101': ['file2.nc', 'file3.nc']
                },
                'WITHDRAWN': {
                    '20190101': ['file4.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.end_date_2000, self.end_date_2001]
        }

        result = check_state_extending_published(var_dict)

        # Should only use files from AVAILABLE
        call_args = mock_model_file_info.get_date_range.call_args
        file_list = call_args[0][0]
        self.assertEqual(len(file_list), 1)
        self.assertIn('file1.nc', file_list)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_requires_new_end_greater_than_published_end(self, mock_plugin_store):
        """Test that append requires new end date to be greater than published end."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New start matches published end, but new end equals (not greater than) published end
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.end_date_2001, self.end_date_2001]  # Same end date
        }

        result = check_state_extending_published(var_dict)

        # Should return None since end is not greater
        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_prepend_requires_new_start_less_than_published_start(self, mock_plugin_store):
        """Test that prepend requires new start date to be less than published start."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2001,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New end matches published start, but new start equals (not less than) published start
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20210101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.start_date_2001]  # Same start date
        }

        result = check_state_extending_published(var_dict)

        # Should return None since start is not less
        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_with_6hrpt_frequency_allows_tolerance(self, mock_plugin_store):
        """Test that 6hrPt frequency allows 6-hour tolerance for appending."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        # Published ends at a specific time
        published_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        published_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            published_start,
            published_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 6 hours after published end (exactly at tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=6)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': '6hrPt',
            'date_range': [new_start, new_end]
        }

        result = check_state_extending_published(var_dict)

        # Should return APPENDING because gap is within 6-hour tolerance
        self.assertEqual(result, 'APPENDING')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_with_3hrpt_frequency_allows_tolerance(self, mock_plugin_store):
        """Test that 3hrPt frequency allows 3-hour tolerance for appending."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        # Published ends at a specific time
        published_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        published_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            published_start,
            published_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 3 hours after published end (exactly at tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=3)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': '3hrPt',
            'date_range': [new_start, new_end]
        }

        result = check_state_extending_published(var_dict)

        # Should return APPENDING because gap is within 3-hour tolerance
        self.assertEqual(result, 'APPENDING')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_with_1hrpt_frequency_allows_tolerance(self, mock_plugin_store):
        """Test that 1hrPt frequency allows 1-hour tolerance for appending."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        # Published ends at a specific time
        published_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        published_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            published_start,
            published_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 1 hour after published end (exactly at tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=1)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': '1hrPt',
            'date_range': [new_start, new_end]
        }

        result = check_state_extending_published(var_dict)

        # Should return APPENDING because gap is within 1-hour tolerance
        self.assertEqual(result, 'APPENDING')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_append_with_point_frequency_exceeds_tolerance_returns_none(self, mock_plugin_store):
        """Test that point frequency with gap exceeding tolerance returns None."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()

        # Published ends at a specific time
        published_end = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)
        published_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0)

        mock_model_file_info.get_date_range.return_value = (
            published_start,
            published_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data starts 7 hours after published end (exceeds 6-hour tolerance)
        new_start = TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=7)
        new_end = TimePoint(year=2000, month_of_year=1, day_of_month=2, hour_of_day=0)

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': '6hrPt',
            'date_range': [new_start, new_end]
        }

        result = check_state_extending_published(var_dict)

        # Should return None because gap exceeds tolerance
        self.assertIsNone(result)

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
            var_dict = {
                'stored_data': {
                    'AVAILABLE': {
                        '20200101': ['file1.nc']
                    }
                },
                'frequency': frequency,
                'date_range': [self.end_date_2000, self.end_date_2001]
            }

            result = check_state_extending_published(var_dict)

            # Should process without error and pass frequency correctly
            call_args = mock_model_file_info.get_date_range.call_args
            self.assertEqual(call_args[0][1], frequency)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_completely_after_published(self, mock_plugin_store):
        """Test that None is returned when new data is completely after published with a gap."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data has a gap and doesn't append properly
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2002, self.end_date_2002]
        }

        result = check_state_extending_published(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_completely_before_published(self, mock_plugin_store):
        """Test that None is returned when new data is completely before published with a gap."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2002,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # New data has a gap and doesn't prepend properly
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20220101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2000]
        }

        result = check_state_extending_published(var_dict)

        self.assertIsNone(result)


if __name__ == '__main__':
    unittest.main()
