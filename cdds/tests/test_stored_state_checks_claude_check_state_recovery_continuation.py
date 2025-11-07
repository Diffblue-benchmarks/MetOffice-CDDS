# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`check_state_recovery_continuation` in :mod:`cdds.archive.stored_state_checks`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest
from metomi.isodatetime.data import TimePoint

from cdds.archive.stored_state_checks import check_state_recovery_continuation


class TestCheckStateRecoveryContinuation(unittest.TestCase):
    """
    Tests for :func:`check_state_recovery_continuation` in :mod:`cdds.archive.stored_state_checks`.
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
        self.start_date_1999 = TimePoint(year=1999, month_of_year=1, day_of_month=1)
        self.end_date_1999 = TimePoint(year=1999, month_of_year=12, day_of_month=31)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_no_stored_data(self, mock_plugin_store):
        """Test that None is returned when stored_data has no EMBARGOED key."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)
        # PluginStore should not be called when there's no EMBARGOED data
        mock_plugin_store.instance.assert_not_called()

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_embargoed_is_empty(self, mock_plugin_store):
        """Test that None is returned when EMBARGOED data is empty."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {}
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)
        # PluginStore should not be called when EMBARGOED is empty
        mock_plugin_store.instance.assert_not_called()

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_file_list_is_empty(self, mock_plugin_store):
        """Test that None is returned when EMBARGOED has datestamps but no files."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': []
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2001, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)
        # Note: PluginStore IS called, but get_date_range is NOT called because file_list is empty

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_processing_continuation_when_new_data_encompasses_embargoed(
            self, mock_plugin_store):
        """Test PROCESSING_CONTINUATION when new data completely encompasses embargoed data.

        Recovery logic: new_data_start <= embargoed_start AND new_data_end >= embargoed_end
        """
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 2000 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            # New data: 1999 to 2002, encompasses embargoed 2000 to 2001
            'date_range': [self.start_date_1999, self.end_date_2002]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertEqual(result, 'PROCESSING_CONTINUATION')
        mock_model_file_info.get_date_range.assert_called_once()

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_processing_continuation_when_new_data_exactly_matches_embargoed(
            self, mock_plugin_store):
        """Test PROCESSING_CONTINUATION when new data exactly matches embargoed data."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 2000 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            # New data: exactly matches embargoed 2000 to 2001
            'date_range': [self.start_date_2000, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertEqual(result, 'PROCESSING_CONTINUATION')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_start_after_embargoed_start(self, mock_plugin_store):
        """Test None when new data starts after embargoed start (not a superset)."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 2000 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            # New data: starts at 2001 (after embargoed start 2000)
            'date_range': [self.start_date_2001, self.end_date_2002]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_end_before_embargoed_end(self, mock_plugin_store):
        """Test None when new data ends before embargoed end (not a superset)."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 2000 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            # New data: ends at 2000 (before embargoed end 2001)
            'date_range': [self.start_date_1999, self.end_date_2000]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_entirely_before_embargoed(self, mock_plugin_store):
        """Test None when new data is entirely before embargoed data."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 2001 to 2002
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2001,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            # New data: 1999 to 2000 (entirely before embargoed)
            'date_range': [self.start_date_1999, self.end_date_2000]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_entirely_after_embargoed(self, mock_plugin_store):
        """Test None when new data is entirely after embargoed data."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 1999 to 2000
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_1999,
            self.end_date_2000
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '19990101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            # New data: 2001 to 2002 (entirely after embargoed)
            'date_range': [self.start_date_2001, self.end_date_2002]
        }

        result = check_state_recovery_continuation(var_dict)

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
                'EMBARGOED': {
                    '20200101': ['/path/to/file1.nc', '/path/to/file2.nc'],
                    '20200102': ['/another/path/file3.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_1999, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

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
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': frequency,
            'date_range': [self.start_date_1999, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        # Verify frequency was passed correctly
        call_args = mock_model_file_info.get_date_range.call_args
        self.assertEqual(call_args[0][1], frequency)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_handles_multiple_datestamps_in_embargoed_data(self, mock_plugin_store):
        """Test function handles multiple datestamps in EMBARGOED data."""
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
                'EMBARGOED': {
                    '20200101': ['file1.nc', 'file2.nc'],
                    '20200201': ['file3.nc'],
                    '20200301': ['file4.nc', 'file5.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_1999, self.end_date_2002]
        }

        result = check_state_recovery_continuation(var_dict)

        # Should collect all files from all datestamps
        call_args = mock_model_file_info.get_date_range.call_args
        file_list = call_args[0][0]
        self.assertEqual(len(file_list), 5)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_ignores_other_stored_data_states(self, mock_plugin_store):
        """Test that function only looks at EMBARGOED state, not other states."""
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
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                },
                'AVAILABLE': {
                    '20210101': ['file2.nc', 'file3.nc']
                },
                'WITHDRAWN': {
                    '20190101': ['file4.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_1999, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        # Should only use files from EMBARGOED
        call_args = mock_model_file_info.get_date_range.call_args
        file_list = call_args[0][0]
        self.assertEqual(len(file_list), 1)
        self.assertIn('file1.nc', file_list)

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
                    'EMBARGOED': {
                        '20200101': ['file1.nc']
                    }
                },
                'frequency': frequency,
                'date_range': [self.start_date_1999, self.end_date_2001]
            }

            result = check_state_recovery_continuation(var_dict)

            # Should process without error and pass frequency correctly
            call_args = mock_model_file_info.get_date_range.call_args
            self.assertEqual(call_args[0][1], frequency)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_processing_continuation_when_new_start_equals_embargoed_start(
            self, mock_plugin_store):
        """Test PROCESSING_CONTINUATION when new start equals embargoed start (boundary)."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 2000 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            # New data: starts at same time as embargoed, extends beyond
            'date_range': [self.start_date_2000, self.end_date_2002]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertEqual(result, 'PROCESSING_CONTINUATION')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_processing_continuation_when_new_end_equals_embargoed_end(
            self, mock_plugin_store):
        """Test PROCESSING_CONTINUATION when new end equals embargoed end (boundary)."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 2000 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            # New data: starts before embargoed, ends at same time
            'date_range': [self.start_date_1999, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertEqual(result, 'PROCESSING_CONTINUATION')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_partially_overlaps_before(self, mock_plugin_store):
        """Test None when new data partially overlaps (extends before but not after)."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 2000 to 2002
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_2000,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            # New data: 1999 to 2001 (starts before, but ends before embargoed end)
            'date_range': [self.start_date_1999, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_partially_overlaps_after(self, mock_plugin_store):
        """Test None when new data partially overlaps (extends after but not before)."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 1999 to 2001
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_1999,
            self.end_date_2001
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '19990101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            # New data: 2000 to 2002 (ends after, but starts after embargoed start)
            'date_range': [self.start_date_2000, self.end_date_2002]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_none_when_new_data_is_subset_of_embargoed(self, mock_plugin_store):
        """Test None when new data is a subset of embargoed (opposite of recovery)."""
        # Mock the plugin and model_file_info
        mock_plugin = MagicMock()
        mock_model_file_info = MagicMock()
        # Embargoed data: 1999 to 2002
        mock_model_file_info.get_date_range.return_value = (
            self.start_date_1999,
            self.end_date_2002
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '19990101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            # New data: 2000 to 2001 (subset of embargoed 1999 to 2002)
            'date_range': [self.start_date_2000, self.end_date_2001]
        }

        result = check_state_recovery_continuation(var_dict)

        self.assertIsNone(result)


if __name__ == '__main__':
    unittest.main()
