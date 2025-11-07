# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`get_stored_state` in :mod:`cdds.archive.stored_state_checks`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest
from metomi.isodatetime.data import TimePoint

from cdds.archive.stored_state_checks import get_stored_state


class TestGetStoredState(unittest.TestCase):
    """
    Tests for :func:`get_stored_state` in :mod:`cdds.archive.stored_state_checks`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create mock TimePoint objects for dates
        self.start_date_2000 = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        self.end_date_2000 = TimePoint(year=2000, month_of_year=12, day_of_month=31)
        self.start_date_2001 = TimePoint(year=2001, month_of_year=1, day_of_month=1)
        self.end_date_2001 = TimePoint(year=2001, month_of_year=12, day_of_month=31)

    def test_returns_first_publication_for_empty_stored_data(self):
        """Test that FIRST_PUBLICATION is returned for empty stored_data."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {}
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_returns_datestamp_reuse_when_datestamp_already_used(self):
        """Test DATESTAMP_REUSE is returned when new_datestamp is already in AVAILABLE."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_returns_previously_withdrawn_when_withdrawn_data_exists(self):
        """Test PREVIOUSLY_WITHDRAWN when WITHDRAWN data exists."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'WITHDRAWN': {
                    '20190101': ['file1.nc']
                }
            }
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_returns_multiple_embargoed_when_different_embargoed_datestamp(self):
        """Test MULTIPLE_EMBARGOED when embargoed has different datestamp."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['file1.nc']
                }
            }
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_already_published_for_overlapping_dates(self, mock_plugin_store):
        """Test ALREADY_PUBLISHED when dates overlap with available data."""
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
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20190101': ['file1.nc', 'file2.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2000]
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'ALREADY_PUBLISHED')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_appending_when_extending_published_data(self, mock_plugin_store):
        """Test APPENDING when new data extends published data."""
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
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20190101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.end_date_2000, self.end_date_2001]
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'APPENDING')

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_returns_processing_continuation_when_new_data_encompasses_embargoed(
            self, mock_plugin_store):
        """Test PROCESSING_CONTINUATION when new data encompasses embargoed."""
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
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2001]
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'PROCESSING_CONTINUATION')

    def test_returns_unknown_when_no_checker_matches(self):
        """Test that UNKNOWN is returned when no checker matches."""
        # This is a difficult case to construct, but we can use mocking
        with patch('cdds.archive.stored_state_checks.get_stored_state_checkers') as mock_get_checkers:
            # Create a mock checker that always returns None
            mock_checker = Mock(return_value=None)
            mock_get_checkers.return_value = [mock_checker]

            var_dict = {
                'stored_data': {'AVAILABLE': {'20200101': ['file1.nc']}}
            }

            result = get_stored_state(var_dict)

            self.assertEqual(result, 'UNKNOWN')

    def test_stops_at_first_matching_checker(self):
        """Test that function returns result from first matching checker."""
        # Use real checkers but construct data that matches first_publication
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {}
        }

        result = get_stored_state(var_dict)

        # Should return FIRST_PUBLICATION (from check_state_first_publication)
        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_error_state_checked_before_valid_state(self):
        """Test that error states are checked before valid states."""
        # Construct scenario where both error and valid state could match
        # datestamp_reuse (error) should be checked before withdrawn (valid)
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']  # Matches DATESTAMP_REUSE (error)
                },
                'WITHDRAWN': {
                    '20190101': ['file2.nc']  # Matches PREVIOUSLY_WITHDRAWN (valid)
                }
            }
        }

        result = get_stored_state(var_dict)

        # Should return DATESTAMP_REUSE (error state) not PREVIOUSLY_WITHDRAWN
        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_calls_checkers_in_correct_order(self):
        """Test that checkers are called in the correct order."""
        with patch('cdds.archive.stored_state_checks.get_stored_state_checkers') as mock_get_checkers:
            # Create mock checkers
            checker1 = Mock(return_value=None)
            checker2 = Mock(return_value='STATE_2')
            checker3 = Mock(return_value='STATE_3')

            mock_get_checkers.return_value = [checker1, checker2, checker3]

            var_dict = {'stored_data': {}}

            result = get_stored_state(var_dict)

            # Should call checker1 and checker2, but not checker3
            checker1.assert_called_once_with(var_dict)
            checker2.assert_called_once_with(var_dict)
            checker3.assert_not_called()

            # Should return result from checker2
            self.assertEqual(result, 'STATE_2')

    def test_handles_checker_that_returns_empty_string(self):
        """Test that empty string from checker is treated as falsy."""
        with patch('cdds.archive.stored_state_checks.get_stored_state_checkers') as mock_get_checkers:
            # Create checkers where first returns empty string
            checker1 = Mock(return_value='')
            checker2 = Mock(return_value='STATE_2')

            mock_get_checkers.return_value = [checker1, checker2]

            var_dict = {'stored_data': {}}

            result = get_stored_state(var_dict)

            # Empty string is falsy, so should continue to checker2
            self.assertEqual(result, 'STATE_2')

    def test_handles_checker_that_returns_zero(self):
        """Test that zero from checker is treated as falsy."""
        with patch('cdds.archive.stored_state_checks.get_stored_state_checkers') as mock_get_checkers:
            # Create checkers where first returns 0
            checker1 = Mock(return_value=0)
            checker2 = Mock(return_value='STATE_2')

            mock_get_checkers.return_value = [checker1, checker2]

            var_dict = {'stored_data': {}}

            result = get_stored_state(var_dict)

            # 0 is falsy, so should continue to checker2
            self.assertEqual(result, 'STATE_2')

    def test_returns_string_result(self):
        """Test that function returns a string."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {}
        }

        result = get_stored_state(var_dict)

        self.assertIsInstance(result, str)

    def test_never_returns_none(self):
        """Test that function never returns None (returns UNKNOWN instead)."""
        with patch('cdds.archive.stored_state_checks.get_stored_state_checkers') as mock_get_checkers:
            # All checkers return None
            checker1 = Mock(return_value=None)
            checker2 = Mock(return_value=None)

            mock_get_checkers.return_value = [checker1, checker2]

            var_dict = {'stored_data': {}}

            result = get_stored_state(var_dict)

            self.assertIsNotNone(result)
            self.assertEqual(result, 'UNKNOWN')

    def test_passes_var_dict_to_each_checker(self):
        """Test that var_dict is passed to each checker."""
        with patch('cdds.archive.stored_state_checks.get_stored_state_checkers') as mock_get_checkers:
            checker1 = Mock(return_value=None)
            checker2 = Mock(return_value='STATE_2')

            mock_get_checkers.return_value = [checker1, checker2]

            var_dict = {'stored_data': {}, 'test_key': 'test_value'}

            result = get_stored_state(var_dict)

            # Both checkers should receive the same var_dict
            checker1.assert_called_once_with(var_dict)
            checker2.assert_called_once_with(var_dict)

    def test_integration_with_first_publication(self):
        """Integration test: Empty stored_data leads to FIRST_PUBLICATION."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {}
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_integration_with_datestamp_reuse(self):
        """Integration test: Reused datestamp leads to DATESTAMP_REUSE."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_integration_with_multiple_embargoed(self):
        """Integration test: Multiple embargoed datestamps leads to MULTIPLE_EMBARGOED."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['file1.nc'],
                    '20220101': ['file2.nc']
                }
            }
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_integration_with_withdrawn(self):
        """Integration test: Withdrawn data leads to PREVIOUSLY_WITHDRAWN."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'WITHDRAWN': {
                    '20190101': ['file1.nc']
                }
            }
        }

        result = get_stored_state(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_priority_datestamp_reuse_over_already_published(self):
        """Test that DATESTAMP_REUSE is checked before ALREADY_PUBLISHED."""
        # This requires mocking because both conditions are hard to satisfy simultaneously
        # in a real scenario, but we want to verify the order
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']  # Triggers DATESTAMP_REUSE
                }
            },
            'frequency': 'mon',
            'date_range': [self.start_date_2000, self.end_date_2000]
        }

        result = get_stored_state(var_dict)

        # Should return DATESTAMP_REUSE (comes first in order)
        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_priority_already_published_over_appending(self):
        """Test that ALREADY_PUBLISHED is checked before APPENDING."""
        # Both might match but ALREADY_PUBLISHED should win due to order
        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_plugin_store:
            mock_plugin = MagicMock()
            mock_model_file_info = MagicMock()
            mock_model_file_info.get_date_range.return_value = (
                self.start_date_2000,
                self.end_date_2000
            )
            mock_plugin.model_file_info.return_value = mock_model_file_info
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            var_dict = {
                'new_datestamp': '20200101',
                'stored_data': {
                    'AVAILABLE': {
                        '20190101': ['file1.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [self.start_date_2000, self.end_date_2000]  # Overlaps
            }

            result = get_stored_state(var_dict)

            # Should return ALREADY_PUBLISHED (error state comes before APPENDING)
            self.assertEqual(result, 'ALREADY_PUBLISHED')


if __name__ == '__main__':
    unittest.main()
