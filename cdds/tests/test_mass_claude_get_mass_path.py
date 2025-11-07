"""Tests for cdds.archive.mass.get_mass_path function."""
import os
import unittest

from cdds.archive.mass import get_mass_path


class TestGetMassPath(unittest.TestCase):
    """Test suite for get_mass_path function."""

    def test_get_mass_path_basic_functionality(self):
        """Test get_mass_path returns correct joined path."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/root/path/Amon/tas', 'embargoed/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_available_status(self):
        """Test get_mass_path with AVAILABLE status."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'available/v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/root/path/Amon/tas', 'available/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_superseded_status(self):
        """Test get_mass_path with SUPERSEDED status."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'superseded/v20190101',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/root/path/Amon/tas', 'superseded/v20190101')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_withdrawn_status(self):
        """Test get_mass_path with WITHDRAWN status."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'withdrawn/v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/root/path/Amon/tas', 'withdrawn/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_different_variables(self):
        """Test get_mass_path with different variable paths."""
        test_cases = [
            {
                'mass_path': '/mass/root/Amon/tas',
                'mass_status_suffix': 'embargoed/v20190526',
            },
            {
                'mass_path': '/mass/root/Omon/tos',
                'mass_status_suffix': 'available/v20200101',
            },
            {
                'mass_path': '/mass/root/day/pr',
                'mass_status_suffix': 'superseded/v20180515',
            },
        ]

        for var_dict in test_cases:
            with self.subTest(var_dict=var_dict):
                result = get_mass_path(var_dict)
                expected = os.path.join(var_dict['mass_path'], var_dict['mass_status_suffix'])
                self.assertEqual(result, expected)

    def test_get_mass_path_with_trailing_slash_in_mass_path(self):
        """Test get_mass_path handles trailing slash in mass_path correctly."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas/',
            'mass_status_suffix': 'embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/root/path/Amon/tas/', 'embargoed/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_leading_slash_in_suffix(self):
        """Test get_mass_path handles leading slash in mass_status_suffix."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': '/embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        # os.path.join with absolute path as second arg returns just the second arg
        expected = os.path.join('/mass/root/path/Amon/tas', '/embargoed/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_simple_suffix(self):
        """Test get_mass_path with simple suffix without subdirectories."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/root/path/Amon/tas', 'v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_nested_suffix(self):
        """Test get_mass_path with deeply nested suffix."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'status/subdir/v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/root/path/Amon/tas', 'status/subdir/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_short_mass_path(self):
        """Test get_mass_path with short mass_path."""
        var_dict = {
            'mass_path': '/mass',
            'mass_status_suffix': 'embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass', 'embargoed/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_long_mass_path(self):
        """Test get_mass_path with long mass_path."""
        var_dict = {
            'mass_path': '/mass/very/long/nested/directory/structure/Amon/tas',
            'mass_status_suffix': 'embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/very/long/nested/directory/structure/Amon/tas',
                                'embargoed/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_different_datestamps(self):
        """Test get_mass_path with different datestamp formats."""
        test_cases = [
            'embargoed/v20190526',
            'embargoed/v20200101',
            'embargoed/v20180315',
            'available/v20211231',
        ]

        for suffix in test_cases:
            with self.subTest(suffix=suffix):
                var_dict = {
                    'mass_path': '/mass/root/path/Amon/tas',
                    'mass_status_suffix': suffix,
                }
                result = get_mass_path(var_dict)
                expected = os.path.join('/mass/root/path/Amon/tas', suffix)
                self.assertEqual(result, expected)

    def test_get_mass_path_returns_string(self):
        """Test get_mass_path returns a string."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        self.assertIsInstance(result, str)

    def test_get_mass_path_does_not_modify_var_dict(self):
        """Test get_mass_path does not modify the input var_dict."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'embargoed/v20190526',
            'variable_id': 'tas',
        }
        original_dict = var_dict.copy()

        get_mass_path(var_dict)

        self.assertEqual(var_dict, original_dict)

    def test_get_mass_path_with_additional_dict_keys(self):
        """Test get_mass_path works when var_dict has additional keys."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'embargoed/v20190526',
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'extra_key': 'extra_value',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass/root/path/Amon/tas', 'embargoed/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_result_contains_both_parts(self):
        """Test get_mass_path result contains both mass_path and mass_status_suffix."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        # Result should contain parts of both
        self.assertIn('Amon/tas', result)
        self.assertIn('embargoed', result)
        self.assertIn('v20190526', result)

    def test_get_mass_path_with_empty_suffix(self):
        """Test get_mass_path with empty mass_status_suffix."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': '',
        }

        result = get_mass_path(var_dict)

        # os.path.join with empty string returns the first path
        expected = os.path.join('/mass/root/path/Amon/tas', '')
        self.assertEqual(result, expected)

    def test_get_mass_path_uses_os_path_join(self):
        """Test get_mass_path uses os.path.join (platform-specific separators)."""
        var_dict = {
            'mass_path': '/mass/root/path/Amon/tas',
            'mass_status_suffix': 'embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        # Should be equivalent to os.path.join
        expected = os.path.join(var_dict['mass_path'], var_dict['mass_status_suffix'])
        self.assertEqual(result, expected)

    def test_get_mass_path_with_relative_mass_path(self):
        """Test get_mass_path with relative mass_path (edge case)."""
        var_dict = {
            'mass_path': 'relative/path/Amon/tas',
            'mass_status_suffix': 'embargoed/v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('relative/path/Amon/tas', 'embargoed/v20190526')
        self.assertEqual(result, expected)

    def test_get_mass_path_with_multiple_consecutive_slashes(self):
        """Test get_mass_path handles multiple consecutive slashes."""
        var_dict = {
            'mass_path': '/mass//root//path/Amon/tas',
            'mass_status_suffix': 'embargoed//v20190526',
        }

        result = get_mass_path(var_dict)

        expected = os.path.join('/mass//root//path/Amon/tas', 'embargoed//v20190526')
        self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()
