# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`check_state_first_publication` in :mod:`cdds.archive.stored_state_checks`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.stored_state_checks import check_state_first_publication


class TestCheckStateFirstPublication(unittest.TestCase):
    """
    Tests for :func:`check_state_first_publication` in :mod:`cdds.archive.stored_state_checks`.
    """

    def test_returns_first_publication_when_stored_data_is_empty(self):
        """Test FIRST_PUBLICATION when stored_data is empty."""
        var_dict = {
            'stored_data': {}
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_returns_first_publication_when_stored_data_is_none(self):
        """Test FIRST_PUBLICATION when stored_data is None (falsy)."""
        var_dict = {
            'stored_data': None
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_returns_first_publication_when_all_states_have_empty_datestamps(self):
        """Test FIRST_PUBLICATION when states exist but have no datestamps."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {},
                'EMBARGOED': {},
                'SUPERSEDED': {},
                'WITHDRAWN': {}
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_returns_first_publication_when_datestamps_have_no_files(self):
        """Test FIRST_PUBLICATION when datestamps exist but have no files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': []
                },
                'EMBARGOED': {
                    '20210101': []
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_returns_none_when_available_has_files(self):
        """Test None when AVAILABLE state has files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_embargoed_has_files(self):
        """Test None when EMBARGOED state has files."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_superseded_has_files(self):
        """Test None when SUPERSEDED state has files."""
        var_dict = {
            'stored_data': {
                'SUPERSEDED': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_withdrawn_has_files(self):
        """Test None when WITHDRAWN state has files."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_any_state_has_files(self):
        """Test None when any state has at least one file."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': []
                },
                'EMBARGOED': {
                    '20210101': []
                },
                'SUPERSEDED': {
                    '20190101': ['file1.nc']  # Has file
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_multiple_states_have_files(self):
        """Test None when multiple states have files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                },
                'EMBARGOED': {
                    '20210101': ['file2.nc']
                },
                'SUPERSEDED': {
                    '20190101': ['file3.nc']
                },
                'WITHDRAWN': {
                    '20180101': ['file4.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_checks_all_states(self):
        """Test that function checks all states for files."""
        # Each state individually should trigger None
        for state in ['AVAILABLE', 'EMBARGOED', 'SUPERSEDED', 'WITHDRAWN']:
            var_dict = {
                'stored_data': {
                    state: {
                        '20200101': ['file1.nc']
                    }
                }
            }

            result = check_state_first_publication(var_dict)

            self.assertIsNone(result, f"Failed for state: {state}")

    def test_returns_first_publication_with_mixed_empty_datestamps(self):
        """Test FIRST_PUBLICATION when multiple datestamps exist but all empty."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': [],
                    '20200201': [],
                    '20200301': []
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_returns_none_with_single_file(self):
        """Test None when there's just a single file in any state."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['single_file.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_returns_none_with_multiple_files_in_single_datestamp(self):
        """Test None when multiple files in a single datestamp."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc', 'file2.nc', 'file3.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_returns_none_with_files_across_multiple_datestamps(self):
        """Test None when files are spread across multiple datestamps."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc'],
                    '20200201': ['file2.nc'],
                    '20200301': ['file3.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_builds_file_list_from_all_states_and_datestamps(self):
        """Test that function collects files from all states and datestamps."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc'],
                    '20200201': ['file2.nc']
                },
                'EMBARGOED': {
                    '20210101': ['file3.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        # Should return None because file_list has 3 files total
        self.assertIsNone(result)

    def test_handles_file_paths_correctly(self):
        """Test that function works with full file paths."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['/full/path/to/file1.nc', 'relative/path/file2.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)

    def test_function_does_not_require_date_range(self):
        """Test that function doesn't require date_range in var_dict."""
        var_dict = {
            'stored_data': {}
            # No date_range field
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_function_does_not_require_frequency(self):
        """Test that function doesn't require frequency in var_dict."""
        var_dict = {
            'stored_data': {}
            # No frequency field
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_function_does_not_require_new_datestamp(self):
        """Test that function doesn't require new_datestamp in var_dict."""
        var_dict = {
            'stored_data': {}
            # No new_datestamp field
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_returns_correct_status_key_value(self):
        """Test that the exact string 'FIRST_PUBLICATION' is returned."""
        var_dict = {
            'stored_data': {}
        }

        result = check_state_first_publication(var_dict)

        # Verify the exact string value
        self.assertEqual(result, 'FIRST_PUBLICATION')
        self.assertIsInstance(result, str)

    def test_returns_first_publication_when_only_empty_state(self):
        """Test FIRST_PUBLICATION when only one state exists but is empty."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {}
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_returns_first_publication_with_deeply_nested_empty_structure(self):
        """Test FIRST_PUBLICATION with complex but empty structure."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': [],
                    '20200201': []
                },
                'EMBARGOED': {
                    '20210101': []
                },
                'SUPERSEDED': {},
                'WITHDRAWN': {
                    '20190101': []
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_early_return_for_empty_stored_data(self):
        """Test that function returns early when stored_data is empty (before building file_list)."""
        var_dict = {
            'stored_data': {}
        }

        result = check_state_first_publication(var_dict)

        # Should return FIRST_PUBLICATION immediately without processing further
        self.assertEqual(result, 'FIRST_PUBLICATION')

    def test_handles_unknown_states(self):
        """Test that function works even with unexpected state names."""
        var_dict = {
            'stored_data': {
                'UNKNOWN_STATE': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_first_publication(var_dict)

        # Should still return None because there's a file
        self.assertIsNone(result)

    def test_returns_none_when_one_file_among_many_empty_datestamps(self):
        """Test None when there's one file among many empty datestamps."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': [],
                    '20200201': ['file1.nc'],  # One file
                    '20200301': [],
                    '20200401': []
                }
            }
        }

        result = check_state_first_publication(var_dict)

        self.assertIsNone(result)


if __name__ == '__main__':
    unittest.main()
