# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`check_state_withdrawn` in :mod:`cdds.archive.stored_state_checks`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.stored_state_checks import check_state_withdrawn


class TestCheckStateWithdrawn(unittest.TestCase):
    """
    Tests for :func:`check_state_withdrawn` in :mod:`cdds.archive.stored_state_checks`.
    """

    def test_returns_none_when_no_stored_data(self):
        """Test that None is returned when stored_data is empty."""
        var_dict = {
            'stored_data': {}
        }

        result = check_state_withdrawn(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_withdrawn_key_not_present(self):
        """Test that None is returned when stored_data has no WITHDRAWN key."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['file1.nc']
                },
                'EMBARGOED': {
                    '20210101': ['file2.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_withdrawn_is_empty(self):
        """Test that None is returned when WITHDRAWN data is empty."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {}
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertIsNone(result)

    def test_returns_none_when_withdrawn_has_datestamps_but_no_files(self):
        """Test that None is returned when WITHDRAWN has datestamps but no files."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': []
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertIsNone(result)

    def test_returns_previously_withdrawn_when_withdrawn_has_files(self):
        """Test that PREVIOUSLY_WITHDRAWN is returned when WITHDRAWN has files."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_returns_previously_withdrawn_with_multiple_files(self):
        """Test PREVIOUSLY_WITHDRAWN with multiple files in one datestamp."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc', 'file2.nc', 'file3.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_returns_previously_withdrawn_with_multiple_datestamps(self):
        """Test PREVIOUSLY_WITHDRAWN with multiple datestamps."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc'],
                    '20200201': ['file2.nc'],
                    '20200301': ['file3.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_returns_previously_withdrawn_with_full_file_paths(self):
        """Test PREVIOUSLY_WITHDRAWN works with full file paths."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['/path/to/file1.nc', '/another/path/file2.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_ignores_other_stored_data_states(self):
        """Test that function only looks at WITHDRAWN state, not other states."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc']
                },
                'AVAILABLE': {
                    '20210101': ['file2.nc', 'file3.nc']
                },
                'EMBARGOED': {
                    '20190101': ['file4.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        # Should return PREVIOUSLY_WITHDRAWN because WITHDRAWN has files
        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_returns_none_when_only_other_states_have_files(self):
        """Test None when only other states (not WITHDRAWN) have files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20210101': ['file2.nc', 'file3.nc']
                },
                'EMBARGOED': {
                    '20190101': ['file4.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        # Should return None because WITHDRAWN is not present
        self.assertIsNone(result)

    def test_returns_none_when_withdrawn_has_empty_file_lists(self):
        """Test None when WITHDRAWN has multiple datestamps but all with empty file lists."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': [],
                    '20200201': [],
                    '20200301': []
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertIsNone(result)

    def test_returns_previously_withdrawn_with_mixed_empty_and_non_empty_datestamps(self):
        """Test PREVIOUSLY_WITHDRAWN when some datestamps have files and others don't."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': [],
                    '20200201': ['file1.nc'],
                    '20200301': []
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        # Should return PREVIOUSLY_WITHDRAWN because at least one datestamp has files
        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_returns_previously_withdrawn_with_single_file(self):
        """Test PREVIOUSLY_WITHDRAWN with just a single file."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['single_file.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_function_does_not_use_date_range(self):
        """Test that function doesn't require date_range in var_dict."""
        # This function should work without date_range or frequency
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_function_does_not_use_frequency(self):
        """Test that function doesn't require frequency in var_dict."""
        # This function should work without frequency
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_builds_file_list_correctly(self):
        """Test that file list is built from all datestamps."""
        # This test verifies the internal logic by checking the behavior
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc', 'file2.nc'],
                    '20200201': ['file3.nc'],
                    '20200301': []  # Empty list should not affect result
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        # Should return PREVIOUSLY_WITHDRAWN because file_list is not empty
        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_handles_various_file_name_formats(self):
        """Test that function works with various file name formats."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': [
                        'simple.nc',
                        'file_with_underscores.nc',
                        'file-with-hyphens.nc',
                        '/full/path/to/file.nc',
                        'file.with.dots.nc'
                    ]
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_handles_nested_directory_paths(self):
        """Test that function works with deeply nested directory paths."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': [
                        '/very/deeply/nested/path/to/some/file.nc',
                        'relative/path/file.nc'
                    ]
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')

    def test_returns_correct_status_key_value(self):
        """Test that the exact string 'PREVIOUSLY_WITHDRAWN' is returned."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['file1.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)

        # Verify the exact string value
        self.assertEqual(result, 'PREVIOUSLY_WITHDRAWN')
        self.assertIsInstance(result, str)


if __name__ == '__main__':
    unittest.main()
