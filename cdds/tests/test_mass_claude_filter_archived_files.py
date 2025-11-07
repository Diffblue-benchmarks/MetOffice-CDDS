# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`filter_archived_files` in :mod:`cdds.archive.mass`.
"""
import os
import unittest

import pytest

from cdds.archive.mass import filter_archived_files


class TestFilterArchivedFiles(unittest.TestCase):
    """
    Tests for :func:`filter_archived_files` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.var_dict_base = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'new_datestamp': 'v20190526'
        }

    def test_filter_archived_files_no_stored_data(self):
        """Test filter_archived_files when stored_data key is missing."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc'
        ]
        # No 'stored_data' key

        result = filter_archived_files(var_dict)

        # Verify var_dict is returned unchanged
        self.assertEqual(result['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])
        self.assertIs(result, var_dict)

    def test_filter_archived_files_no_embargoed_in_stored_data(self):
        """Test filter_archived_files when EMBARGOED key is missing from stored_data."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'AVAILABLE': {}
        }
        # No 'EMBARGOED' key

        result = filter_archived_files(var_dict)

        # Verify var_dict is returned unchanged
        self.assertEqual(result['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])

    def test_filter_archived_files_no_datestamp_in_embargoed(self):
        """Test filter_archived_files when new_datestamp is missing from EMBARGOED."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20180101': ['/archive/old_file.nc']
            }
        }
        # new_datestamp v20190526 not in EMBARGOED

        result = filter_archived_files(var_dict)

        # Verify var_dict is returned unchanged
        self.assertEqual(result['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])

    def test_filter_archived_files_no_files_already_stored(self):
        """Test filter_archived_files when no files are already stored."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': []
            }
        }

        result = filter_archived_files(var_dict)

        # Verify all files remain (nothing to filter)
        self.assertEqual(result['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])

    def test_filter_archived_files_all_files_already_stored(self):
        """Test filter_archived_files when all files are already stored."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': [
                    '/archive/path/file1.nc',
                    '/archive/path/file2.nc'
                ]
            }
        }

        result = filter_archived_files(var_dict)

        # Verify all files are filtered out
        self.assertEqual(result['mip_output_files'], [])

    def test_filter_archived_files_some_files_already_stored(self):
        """Test filter_archived_files when some files are already stored."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc',
            '/path/to/file3.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': [
                    '/archive/path/file2.nc'
                ]
            }
        }

        result = filter_archived_files(var_dict)

        # Verify only file2 is filtered out
        self.assertEqual(len(result['mip_output_files']), 2)
        self.assertIn('/path/to/file1.nc', result['mip_output_files'])
        self.assertIn('/path/to/file3.nc', result['mip_output_files'])
        self.assertNotIn('/path/to/file2.nc', result['mip_output_files'])

    def test_filter_archived_files_compares_filenames_only(self):
        """Test that filter_archived_files compares only filenames, not full paths."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/local/path/to/file1.nc',
            '/local/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': [
                    '/completely/different/archive/path/file1.nc'
                ]
            }
        }

        result = filter_archived_files(var_dict)

        # Verify file1 is filtered even though paths are different
        self.assertEqual(len(result['mip_output_files']), 1)
        self.assertIn('/local/path/to/file2.nc', result['mip_output_files'])
        self.assertNotIn('/local/path/to/file1.nc', result['mip_output_files'])

    def test_filter_archived_files_modifies_var_dict(self):
        """Test that filter_archived_files modifies the original var_dict."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': [
                    '/archive/file1.nc'
                ]
            }
        }

        result = filter_archived_files(var_dict)

        # Verify the original var_dict was modified
        self.assertIs(result, var_dict)
        self.assertEqual(var_dict['mip_output_files'], ['/path/to/file2.nc'])

    def test_filter_archived_files_returns_var_dict(self):
        """Test that filter_archived_files returns the var_dict."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = ['/path/to/file1.nc']
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': []
            }
        }

        result = filter_archived_files(var_dict)

        # Verify return type
        self.assertIsInstance(result, dict)
        self.assertIs(result, var_dict)

    def test_filter_archived_files_preserves_other_fields(self):
        """Test that filter_archived_files preserves all other var_dict fields."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc']
            }
        }
        var_dict['extra_field'] = 'extra_value'

        result = filter_archived_files(var_dict)

        # Verify other fields are preserved
        self.assertEqual(result['variable_id'], 'tas')
        self.assertEqual(result['mip_table_id'], 'Amon')
        self.assertEqual(result['frequency'], 'mon')
        self.assertEqual(result['new_datestamp'], 'v20190526')
        self.assertEqual(result['extra_field'], 'extra_value')

    def test_filter_archived_files_empty_mip_output_files(self):
        """Test filter_archived_files when mip_output_files is empty."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = []
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc']
            }
        }

        result = filter_archived_files(var_dict)

        # Verify empty list remains empty
        self.assertEqual(result['mip_output_files'], [])

    def test_filter_archived_files_with_different_file_extensions(self):
        """Test filter_archived_files with different file extensions."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file1.nc4',
            '/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc']
            }
        }

        result = filter_archived_files(var_dict)

        # Verify only exact filename match is filtered
        self.assertEqual(len(result['mip_output_files']), 2)
        self.assertIn('/path/to/file1.nc4', result['mip_output_files'])
        self.assertIn('/path/to/file2.nc', result['mip_output_files'])
        self.assertNotIn('/path/to/file1.nc', result['mip_output_files'])

    def test_filter_archived_files_case_sensitive(self):
        """Test that filter_archived_files is case-sensitive."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/File1.nc',
            '/path/to/file1.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc']
            }
        }

        result = filter_archived_files(var_dict)

        # Verify case-sensitive matching
        self.assertEqual(len(result['mip_output_files']), 1)
        self.assertIn('/path/to/File1.nc', result['mip_output_files'])
        self.assertNotIn('/path/to/file1.nc', result['mip_output_files'])

    def test_filter_archived_files_maintains_order(self):
        """Test that filter_archived_files maintains the order of remaining files."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc',
            '/path/to/file3.nc',
            '/path/to/file4.nc',
            '/path/to/file5.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': [
                    '/archive/file2.nc',
                    '/archive/file4.nc'
                ]
            }
        }

        result = filter_archived_files(var_dict)

        # Verify order is maintained
        self.assertEqual(result['mip_output_files'], [
            '/path/to/file1.nc',
            '/path/to/file3.nc',
            '/path/to/file5.nc'
        ])

    def test_filter_archived_files_with_complex_paths(self):
        """Test filter_archived_files with complex nested paths."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/very/deep/nested/local/path/to/output/file1.nc',
            '/another/deep/path/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': [
                    '/mass/archive/deep/path/structure/file1.nc'
                ]
            }
        }

        result = filter_archived_files(var_dict)

        # Verify filename matching works with complex paths
        self.assertEqual(len(result['mip_output_files']), 1)
        self.assertIn('/another/deep/path/file2.nc', result['mip_output_files'])
        self.assertNotIn('/very/deep/nested/local/path/to/output/file1.nc', result['mip_output_files'])

    def test_filter_archived_files_with_duplicate_filenames_in_output(self):
        """Test filter_archived_files when mip_output_files has duplicate filenames."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path1/file1.nc',
            '/path2/file1.nc',  # Same filename, different path
            '/path3/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': [
                    '/archive/file1.nc'
                ]
            }
        }

        result = filter_archived_files(var_dict)

        # Verify both instances of file1.nc are filtered
        self.assertEqual(len(result['mip_output_files']), 1)
        self.assertIn('/path3/file2.nc', result['mip_output_files'])
        self.assertNotIn('/path1/file1.nc', result['mip_output_files'])
        self.assertNotIn('/path2/file1.nc', result['mip_output_files'])

    def test_filter_archived_files_with_special_characters_in_filename(self):
        """Test filter_archived_files with special characters in filenames."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/to/file_with-special.chars_01.nc',
            '/path/to/normal_file.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': [
                    '/archive/file_with-special.chars_01.nc'
                ]
            }
        }

        result = filter_archived_files(var_dict)

        # Verify special characters are handled correctly
        self.assertEqual(len(result['mip_output_files']), 1)
        self.assertIn('/path/to/normal_file.nc', result['mip_output_files'])
        self.assertNotIn('/path/to/file_with-special.chars_01.nc', result['mip_output_files'])

    def test_filter_archived_files_uses_new_datestamp_from_var_dict(self):
        """Test that filter_archived_files uses new_datestamp from var_dict."""
        var_dict = self.var_dict_base.copy()
        var_dict['new_datestamp'] = 'v20200101'  # Different datestamp
        var_dict['mip_output_files'] = [
            '/path/to/file1.nc',
            '/path/to/file2.nc'
        ]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': ['/archive/file1.nc'],  # Wrong datestamp
                'v20200101': ['/archive/file2.nc']   # Correct datestamp
            }
        }

        result = filter_archived_files(var_dict)

        # Verify only file2 is filtered (matching new_datestamp)
        self.assertEqual(len(result['mip_output_files']), 1)
        self.assertIn('/path/to/file1.nc', result['mip_output_files'])
        self.assertNotIn('/path/to/file2.nc', result['mip_output_files'])

    def test_filter_archived_files_with_many_already_stored_files(self):
        """Test filter_archived_files when many files are already stored."""
        var_dict = self.var_dict_base.copy()
        var_dict['mip_output_files'] = [
            '/path/file1.nc',
            '/path/file2.nc',
            '/path/file3.nc'
        ]
        # Many files already stored
        already_stored = [f'/archive/file{i}.nc' for i in range(1, 101)]
        var_dict['stored_data'] = {
            'EMBARGOED': {
                'v20190526': already_stored
            }
        }

        result = filter_archived_files(var_dict)

        # Verify file1, file2, file3 are filtered (among the 100 stored)
        self.assertEqual(result['mip_output_files'], [])


if __name__ == '__main__':
    unittest.main()
