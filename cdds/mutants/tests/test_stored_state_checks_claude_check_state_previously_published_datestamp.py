# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`check_state_previously_published_datestamp` in :mod:`cdds.archive.stored_state_checks`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.stored_state_checks import check_state_previously_published_datestamp


class TestCheckStatePreviouslyPublishedDatestamp(unittest.TestCase):
    """
    Tests for :func:`check_state_previously_published_datestamp` in :mod:`cdds.archive.stored_state_checks`.
    """

    def test_returns_none_when_stored_data_is_empty(self):
        """Test that None is returned when stored_data is empty."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {}
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_datestamp_not_in_any_state(self):
        """Test None when new_datestamp is not in any stored state."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20190101': ['file1.nc']
                },
                'SUPERSEDED': {
                    '20180101': ['file2.nc']
                },
                'WITHDRAWN': {
                    '20170101': ['file3.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertIsNone(result)

    def test_returns_datestamp_reuse_when_datestamp_in_available(self):
        """Test DATESTAMP_REUSE when new_datestamp is in AVAILABLE state."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_returns_datestamp_reuse_when_datestamp_in_superseded(self):
        """Test DATESTAMP_REUSE when new_datestamp is in SUPERSEDED state."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'SUPERSEDED': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_returns_datestamp_reuse_when_datestamp_in_withdrawn(self):
        """Test DATESTAMP_REUSE when new_datestamp is in WITHDRAWN state."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_returns_none_when_datestamp_only_in_embargoed(self):
        """Test None when new_datestamp is only in EMBARGOED state.

        EMBARGOED is excluded from the check, so datestamp in EMBARGOED should not trigger reuse.
        """
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertIsNone(result)

    def test_returns_datestamp_reuse_when_datestamp_in_multiple_states(self):
        """Test DATESTAMP_REUSE when new_datestamp is in multiple states."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                },
                'SUPERSEDED': {
                    '20200101': ['file2.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_returns_datestamp_reuse_when_datestamp_in_available_and_embargoed(self):
        """Test DATESTAMP_REUSE when new_datestamp is in both AVAILABLE and EMBARGOED.

        Should return DATESTAMP_REUSE because it's in AVAILABLE (even though also in EMBARGOED).
        """
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                },
                'EMBARGOED': {
                    '20200101': ['file2.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_handles_datestamp_with_no_files(self):
        """Test that function works even if datestamp has no files."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': []
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        # Should still return DATESTAMP_REUSE because the datestamp key exists
        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_checks_datestamp_as_key_not_file_content(self):
        """Test that function checks datestamp as dictionary key, not in file list."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20190101': ['20200101_file.nc']  # Datestamp in filename, not as key
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        # Should return None because '20200101' is not a key, only in filename
        self.assertIsNone(result)

    def test_handles_various_datestamp_formats(self):
        """Test function with various datestamp formats."""
        datestamps = [
            '20200101',
            '2020-01-01',
            '20200101T000000',
            'v20200101',
            '2020_01_01'
        ]

        for datestamp in datestamps:
            var_dict = {
                'new_datestamp': datestamp,
                'stored_data': {
                    'AVAILABLE': {
                        datestamp: ['file1.nc']
                    }
                }
            }

            result = check_state_previously_published_datestamp(var_dict)

            # Should return DATESTAMP_REUSE for any format
            self.assertEqual(result, 'DATESTAMP_REUSE',
                           f"Failed for datestamp format: {datestamp}")

    def test_returns_none_for_similar_but_different_datestamp(self):
        """Test None when datestamps are similar but not identical."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200102': ['file1.nc'],  # Different day
                    '20200201': ['file2.nc'],  # Different month
                    '20210101': ['file3.nc']   # Different year
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertIsNone(result)

    def test_handles_missing_states_gracefully(self):
        """Test that function handles missing states without error."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20190101': ['file1.nc']
                }
                # SUPERSEDED and WITHDRAWN states missing
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        # Should not raise error, just return None
        self.assertIsNone(result)

    def test_checks_all_published_states_except_embargoed(self):
        """Test that function checks AVAILABLE, SUPERSEDED, WITHDRAWN but not EMBARGOED."""
        # Test that it finds datestamp in AVAILABLE
        var_dict_available = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {'20200101': ['file1.nc']},
                'EMBARGOED': {}
            }
        }
        self.assertEqual(check_state_previously_published_datestamp(var_dict_available), 'DATESTAMP_REUSE')

        # Test that it finds datestamp in SUPERSEDED
        var_dict_superseded = {
            'new_datestamp': '20200101',
            'stored_data': {
                'SUPERSEDED': {'20200101': ['file1.nc']},
                'EMBARGOED': {}
            }
        }
        self.assertEqual(check_state_previously_published_datestamp(var_dict_superseded), 'DATESTAMP_REUSE')

        # Test that it finds datestamp in WITHDRAWN
        var_dict_withdrawn = {
            'new_datestamp': '20200101',
            'stored_data': {
                'WITHDRAWN': {'20200101': ['file1.nc']},
                'EMBARGOED': {}
            }
        }
        self.assertEqual(check_state_previously_published_datestamp(var_dict_withdrawn), 'DATESTAMP_REUSE')

        # Test that it doesn't find datestamp only in EMBARGOED
        var_dict_embargoed_only = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {'20200101': ['file1.nc']}
            }
        }
        self.assertIsNone(check_state_previously_published_datestamp(var_dict_embargoed_only))

    def test_returns_datestamp_reuse_on_first_match(self):
        """Test that function returns immediately upon finding first match."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                },
                'SUPERSEDED': {
                    '20200101': ['file2.nc']
                },
                'WITHDRAWN': {
                    '20200101': ['file3.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        # Should return DATESTAMP_REUSE (from first state that has it)
        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_with_multiple_datestamps_in_single_state(self):
        """Test when state has multiple datestamps including the new one."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20190101': ['file1.nc'],
                    '20200101': ['file2.nc'],
                    '20210101': ['file3.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_case_sensitive_datestamp_comparison(self):
        """Test that datestamp comparison is case-sensitive."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']  # Exact match
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)
        self.assertEqual(result, 'DATESTAMP_REUSE')

        # Test with different case (if applicable)
        var_dict_upper = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    'V20200101': ['file1.nc']  # Different (uppercase V)
                }
            }
        }

        result_upper = check_state_previously_published_datestamp(var_dict_upper)
        self.assertIsNone(result_upper)

    def test_returns_correct_status_key_value(self):
        """Test that the exact string 'DATESTAMP_REUSE' is returned."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_previously_published_datestamp(var_dict)

        # Verify the exact string value
        self.assertEqual(result, 'DATESTAMP_REUSE')
        self.assertIsInstance(result, str)

    def test_function_does_not_require_date_range(self):
        """Test that function doesn't require date_range in var_dict."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            }
            # No date_range field
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')

    def test_function_does_not_require_frequency(self):
        """Test that function doesn't require frequency in var_dict."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            }
            # No frequency field
        }

        result = check_state_previously_published_datestamp(var_dict)

        self.assertEqual(result, 'DATESTAMP_REUSE')


if __name__ == '__main__':
    unittest.main()
