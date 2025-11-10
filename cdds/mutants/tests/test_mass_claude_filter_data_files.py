# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`filter_data_files` in :mod:`cdds.archive.mass`.
"""
import unittest
from unittest.mock import Mock, patch

import pytest

from cdds.archive.mass import filter_data_files, DATA_FILES_FILTERS


class TestFilterDataFiles(unittest.TestCase):
    """
    Tests for :func:`filter_data_files` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.var_dict_base = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mip_output_files': ['/path/to/file1.nc', '/path/to/file2.nc']
        }

    def test_filter_data_files_no_mass_status(self):
        """Test filter_data_files when mass_status key is missing."""
        var_dict = self.var_dict_base.copy()
        # No 'mass_status' key

        result = filter_data_files(var_dict)

        # Verify var_dict is returned unchanged
        self.assertEqual(result['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])
        self.assertIs(result, var_dict)

    def test_filter_data_files_unknown_mass_status(self):
        """Test filter_data_files when mass_status is not in DATA_FILES_FILTERS."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'UNKNOWN_STATUS'

        result = filter_data_files(var_dict)

        # Verify var_dict is returned unchanged (KeyError caught, pass executed)
        self.assertEqual(result['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])
        self.assertIs(result, var_dict)

    def test_filter_data_files_with_processing_continuation(self):
        """Test filter_data_files with PROCESSING_CONTINUATION mass_status."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'PROCESSING_CONTINUATION'
        var_dict['new_datestamp'] = 'v20190526'
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc']
            }
        }

        result = filter_data_files(var_dict)

        # Verify filter_archived_files was called and filtered file1
        self.assertEqual(len(result['mip_output_files']), 1)
        self.assertIn('/path/to/file2.nc', result['mip_output_files'])
        self.assertNotIn('/path/to/file1.nc', result['mip_output_files'])

    def test_filter_data_files_returns_var_dict(self):
        """Test that filter_data_files returns the var_dict."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'FIRST_PUBLICATION'

        result = filter_data_files(var_dict)

        # Verify return type
        self.assertIsInstance(result, dict)
        self.assertIs(result, var_dict)

    def test_filter_data_files_preserves_other_fields(self):
        """Test that filter_data_files preserves all var_dict fields."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'UNKNOWN_STATUS'
        var_dict['extra_field'] = 'extra_value'

        result = filter_data_files(var_dict)

        # Verify all fields are preserved
        self.assertEqual(result['variable_id'], 'tas')
        self.assertEqual(result['mip_table_id'], 'Amon')
        self.assertEqual(result['frequency'], 'mon')
        self.assertEqual(result['extra_field'], 'extra_value')

    @patch('cdds.archive.mass.DATA_FILES_FILTERS')
    def test_filter_data_files_calls_correct_filter(self, mock_filters):
        """Test that filter_data_files calls the correct filter function."""
        # Create a mock filter function
        mock_filter = Mock()
        mock_filters.__getitem__ = Mock(return_value=mock_filter)

        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'TEST_STATUS'

        result = filter_data_files(var_dict)

        # Verify the filter was looked up and called
        mock_filters.__getitem__.assert_called_once_with('TEST_STATUS')
        mock_filter.assert_called_once_with(var_dict)

    def test_filter_data_files_with_valid_status_not_in_filters(self):
        """Test filter_data_files with a valid MASS status not in DATA_FILES_FILTERS."""
        # Valid statuses that are not in DATA_FILES_FILTERS
        valid_statuses = ['FIRST_PUBLICATION', 'APPENDING', 'PREPENDING', 'PREVIOUSLY_WITHDRAWN']

        for status in valid_statuses:
            with self.subTest(status=status):
                var_dict = self.var_dict_base.copy()
                var_dict['mass_status'] = status

                result = filter_data_files(var_dict)

                # Verify no filtering occurred
                self.assertEqual(result['mip_output_files'],
                               ['/path/to/file1.nc', '/path/to/file2.nc'])

    def test_filter_data_files_processing_continuation_without_stored_data(self):
        """Test filter_data_files with PROCESSING_CONTINUATION but no stored_data."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'PROCESSING_CONTINUATION'
        # No stored_data key

        result = filter_data_files(var_dict)

        # Verify filter_archived_files handles missing data gracefully
        # and returns unchanged
        self.assertEqual(result['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])

    def test_filter_data_files_modifies_var_dict_in_place(self):
        """Test that filter_data_files modifies var_dict in place when filter is applied."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'PROCESSING_CONTINUATION'
        var_dict['new_datestamp'] = 'v20190526'
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc']
            }
        }

        original_id = id(var_dict)
        result = filter_data_files(var_dict)

        # Verify the same object is returned
        self.assertEqual(id(result), original_id)
        # Verify it was modified
        self.assertEqual(len(var_dict['mip_output_files']), 1)

    def test_filter_data_files_data_files_filters_content(self):
        """Test that DATA_FILES_FILTERS has expected content."""
        # Verify DATA_FILES_FILTERS structure
        self.assertIn('PROCESSING_CONTINUATION', DATA_FILES_FILTERS)
        self.assertIsNotNone(DATA_FILES_FILTERS['PROCESSING_CONTINUATION'])

        # Verify it's callable
        self.assertTrue(callable(DATA_FILES_FILTERS['PROCESSING_CONTINUATION']))

    def test_filter_data_files_empty_mip_output_files(self):
        """Test filter_data_files with empty mip_output_files."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = []
        var_dict['mass_status'] = 'PROCESSING_CONTINUATION'
        var_dict['new_datestamp'] = 'v20190526'
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc']
            }
        }

        result = filter_data_files(var_dict)

        # Verify empty list remains empty
        self.assertEqual(result['mip_output_files'], [])

    def test_filter_data_files_with_multiple_filter_scenarios(self):
        """Test filter_data_files with various filtering scenarios."""
        test_cases = [
            # (mass_status, expected_file_count, description)
            ('PROCESSING_CONTINUATION', 1, 'Should filter'),
            ('FIRST_PUBLICATION', 2, 'Should not filter'),
            ('APPENDING', 2, 'Should not filter'),
            ('UNKNOWN', 2, 'Should not filter'),
        ]

        for mass_status, expected_count, description in test_cases:
            with self.subTest(status=mass_status, description=description):
                var_dict = self.var_dict_base.copy()
                var_dict['mip_output_files'] = ['/path/to/file1.nc', '/path/to/file2.nc']
                var_dict['mass_status'] = mass_status
                var_dict['new_datestamp'] = 'v20190526'
                var_dict['stored_data'] = {
                    'EMBARGOED': {
                        'v20190526': ['/archive/file1.nc']
                    }
                }

                result = filter_data_files(var_dict)

                self.assertEqual(len(result['mip_output_files']), expected_count)

    def test_filter_data_files_catches_keyerror(self):
        """Test that filter_data_files catches KeyError and passes."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'NON_EXISTENT_STATUS'

        # Should not raise KeyError
        try:
            result = filter_data_files(var_dict)
            # Verify it returned var_dict unchanged
            self.assertIs(result, var_dict)
            self.assertEqual(result['mip_output_files'],
                           ['/path/to/file1.nc', '/path/to/file2.nc'])
        except KeyError:
            self.fail("filter_data_files raised KeyError unexpectedly")

    def test_filter_data_files_mass_status_case_sensitive(self):
        """Test that filter_data_files is case-sensitive for mass_status."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'processing_continuation'  # lowercase
        var_dict['new_datestamp'] = 'v20190526'
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc']
            }
        }

        result = filter_data_files(var_dict)

        # Verify no filtering occurred (case mismatch)
        self.assertEqual(result['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])

    @patch('cdds.archive.mass.DATA_FILES_FILTERS', {'TEST_STATUS': lambda d: d.update({'filtered': True})})
    def test_filter_data_files_with_custom_filter(self):
        """Test filter_data_files with a custom filter function."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'TEST_STATUS'

        result = filter_data_files(var_dict)

        # Verify custom filter was applied
        self.assertIn('filtered', result)
        self.assertTrue(result['filtered'])

    def test_filter_data_files_filter_function_receives_var_dict(self):
        """Test that the filter function receives the var_dict parameter."""
        var_dict = self.var_dict_base.copy()
        var_dict['mass_status'] = 'PROCESSING_CONTINUATION'
        var_dict['new_datestamp'] = 'v20190526'
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': []  # No files already stored
            }
        }

        # Store original var_dict id
        original_id = id(var_dict)

        result = filter_data_files(var_dict)

        # Verify the same var_dict object is used
        self.assertEqual(id(result), original_id)


if __name__ == '__main__':
    unittest.main()
