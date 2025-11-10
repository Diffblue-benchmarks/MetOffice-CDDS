# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`check_state_multiple_embargoed` in :mod:`cdds.archive.stored_state_checks`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.stored_state_checks import check_state_multiple_embargoed


class TestCheckStateMultipleEmbargoed(unittest.TestCase):
    """
    Tests for :func:`check_state_multiple_embargoed` in :mod:`cdds.archive.stored_state_checks`.
    """

    def test_returns_none_when_stored_data_is_empty(self):
        """Test that None is returned when stored_data is empty."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {}
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_embargoed_key_not_present(self):
        """Test that None is returned when stored_data has no EMBARGOED key."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_embargoed_is_empty(self):
        """Test that None is returned when EMBARGOED data is empty (no datestamps)."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {}
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_embargoed_has_same_single_datestamp(self):
        """Test None when EMBARGOED has one datestamp that matches new_datestamp."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertIsNone(result)

    def test_returns_multiple_embargoed_when_embargoed_has_different_single_datestamp(self):
        """Test MULTIPLE_EMBARGOED when EMBARGOED has one datestamp different from new_datestamp."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['file1.nc']  # Different datestamp
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_returns_multiple_embargoed_when_embargoed_has_two_datestamps(self):
        """Test MULTIPLE_EMBARGOED when EMBARGOED has two datestamps."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc'],
                    '20210101': ['file2.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_returns_multiple_embargoed_when_embargoed_has_many_datestamps(self):
        """Test MULTIPLE_EMBARGOED when EMBARGOED has many datestamps."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc'],
                    '20210101': ['file2.nc'],
                    '20220101': ['file3.nc'],
                    '20230101': ['file4.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_returns_multiple_embargoed_when_new_datestamp_not_in_multiple_datestamps(self):
        """Test MULTIPLE_EMBARGOED when new_datestamp is not among multiple embargoed datestamps."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['file1.nc'],
                    '20220101': ['file2.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_returns_none_when_single_datestamp_matches_with_empty_files(self):
        """Test None when single datestamp matches even if it has no files."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': []  # Empty file list but datestamp matches
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertIsNone(result)

    def test_returns_multiple_embargoed_when_single_datestamp_differs_with_empty_files(self):
        """Test MULTIPLE_EMBARGOED when single datestamp differs even if it has no files."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': []  # Empty file list and datestamp differs
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_checks_datestamp_as_key_not_in_files(self):
        """Test that function checks datestamp as dictionary key, not in file list."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['20200101_file.nc']  # new_datestamp in filename, not as key
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        # Should return MULTIPLE_EMBARGOED because key is different
        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_case_sensitive_datestamp_comparison(self):
        """Test that datestamp comparison is case-sensitive."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']  # Exact match
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)
        self.assertIsNone(result)

        # Test with different case
        var_dict_different = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    'V20200101': ['file1.nc']  # Different (has 'V' prefix)
                }
            }
        }

        result_different = check_state_multiple_embargoed(var_dict_different)
        self.assertEqual(result_different, 'MULTIPLE_EMBARGOED')

    def test_handles_various_datestamp_formats(self):
        """Test function with various datestamp formats."""
        datestamps = [
            ('20200101', '20200101'),  # Match
            ('2020-01-01', '2020-01-01'),  # Match
            ('v20200101', 'v20200101'),  # Match
        ]

        for new_stamp, embargoed_stamp in datestamps:
            var_dict = {
                'new_datestamp': new_stamp,
                'stored_data': {
                    'EMBARGOED': {
                        embargoed_stamp: ['file1.nc']
                    }
                }
            }

            result = check_state_multiple_embargoed(var_dict)

            # Should return None because they match
            self.assertIsNone(result, f"Failed for datestamp: {new_stamp}")

    def test_returns_multiple_embargoed_for_different_datestamp_formats(self):
        """Test MULTIPLE_EMBARGOED when datestamps differ in format."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '2020-01-01': ['file1.nc']  # Different format (has dashes)
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        # Should return MULTIPLE_EMBARGOED because strings don't match
        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_ignores_other_stored_data_states(self):
        """Test that function only looks at EMBARGOED state, not other states."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                },
                'AVAILABLE': {
                    '20210101': ['file2.nc'],
                    '20220101': ['file3.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        # Should return None because only EMBARGOED matters and it has matching datestamp
        self.assertIsNone(result)

    def test_returns_multiple_embargoed_regardless_of_file_count(self):
        """Test that file count doesn't matter, only datestamp count."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['file1.nc', 'file2.nc', 'file3.nc', 'file4.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        # Should return MULTIPLE_EMBARGOED because datestamp differs
        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_returns_correct_status_key_value(self):
        """Test that the exact string 'MULTIPLE_EMBARGOED' is returned."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['file1.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        # Verify the exact string value
        self.assertEqual(result, 'MULTIPLE_EMBARGOED')
        self.assertIsInstance(result, str)

    def test_function_does_not_require_date_range(self):
        """Test that function doesn't require date_range in var_dict."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            }
            # No date_range field
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertIsNone(result)

    def test_function_does_not_require_frequency(self):
        """Test that function doesn't require frequency in var_dict."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            }
            # No frequency field
        }

        result = check_state_multiple_embargoed(var_dict)

        self.assertIsNone(result)

    def test_handles_zero_datestamps_gracefully(self):
        """Test that function handles zero datestamps (empty dict) gracefully."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {}
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        # len(embargoed_data) == 0, so should return None
        self.assertIsNone(result)

    def test_multiple_embargoed_with_two_datestamps_neither_matching(self):
        """Test MULTIPLE_EMBARGOED with two datestamps, neither matching new_datestamp."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20210101': ['file1.nc'],
                    '20220101': ['file2.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        # Should return MULTIPLE_EMBARGOED because len > 1
        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_multiple_embargoed_with_two_datestamps_one_matching(self):
        """Test MULTIPLE_EMBARGOED with two datestamps, one matching new_datestamp."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc'],
                    '20210101': ['file2.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict)

        # Should return MULTIPLE_EMBARGOED because len > 1 (checked first)
        self.assertEqual(result, 'MULTIPLE_EMBARGOED')

    def test_logic_checks_length_before_datestamp_match(self):
        """Test that function checks length > 1 before checking datestamp match."""
        # If len > 1, should return MULTIPLE_EMBARGOED regardless of match
        var_dict_with_match = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc'],
                    '20210101': ['file2.nc'],
                    '20220101': ['file3.nc']
                }
            }
        }

        result = check_state_multiple_embargoed(var_dict_with_match)

        # Should return MULTIPLE_EMBARGOED even though one matches
        self.assertEqual(result, 'MULTIPLE_EMBARGOED')


if __name__ == '__main__':
    unittest.main()
