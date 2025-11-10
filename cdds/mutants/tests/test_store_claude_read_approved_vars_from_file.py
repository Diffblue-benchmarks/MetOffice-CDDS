# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`read_approved_vars_from_file` in :mod:`cdds.archive.store`.
"""
import os
import tempfile
import unittest
from unittest.mock import patch

import pytest

from cdds.archive.store import read_approved_vars_from_file


class TestReadApprovedVarsFromFile(unittest.TestCase):
    """
    Tests for :func:`read_approved_vars_from_file` in :mod:`cdds.archive.store`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary directory for test files
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test files."""
        # Remove all files in test directory
        for filename in os.listdir(self.test_dir):
            filepath = os.path.join(self.test_dir, filename)
            if os.path.isfile(filepath):
                os.remove(filepath)
        os.rmdir(self.test_dir)

    def _create_test_file(self, filename, content):
        """Helper method to create a test file with given content."""
        filepath = os.path.join(self.test_dir, filename)
        with open(filepath, 'w') as f:
            f.write(content)
        return filepath

    def test_read_approved_vars_from_file_with_single_variable(self):
        """Test read_approved_vars_from_file with a single variable."""
        # Create test file
        content = "Amon/tas;/output/cmip6/CMIP/Institution/ModelID/experiment/variant/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify result
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['mip_table_id'], 'Amon')
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[0]['output_dir'], '/output/cmip6/CMIP/Institution/ModelID/experiment/variant/Amon/tas')
        self.assertEqual(result[0]['out_var_name'], 'tas')

    def test_read_approved_vars_from_file_with_multiple_variables(self):
        """Test read_approved_vars_from_file with multiple variables."""
        # Create test file
        content = """Amon/tas;/output/path/Amon/tas
Amon/pr;/output/path/Amon/pr
day/tasmax;/output/path/day/tasmax
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify result
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[1]['variable_id'], 'pr')
        self.assertEqual(result[2]['variable_id'], 'tasmax')

    def test_read_approved_vars_from_file_extracts_mip_table_id(self):
        """Test that read_approved_vars_from_file correctly extracts mip_table_id."""
        # Create test file with different mip tables
        content = """Amon/tas;/output/path/Amon/tas
day/tasmax;/output/path/day/tasmax
6hrLev/ta;/output/path/6hrLev/ta
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify mip_table_id extraction
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['mip_table_id'], 'Amon')
        self.assertEqual(result[1]['mip_table_id'], 'day')
        self.assertEqual(result[2]['mip_table_id'], '6hrLev')

    def test_read_approved_vars_from_file_extracts_variable_id(self):
        """Test that read_approved_vars_from_file correctly extracts variable_id."""
        # Create test file
        content = """Amon/tas;/output/path/Amon/tas
Amon/pr;/output/path/Amon/pr
Omon/tos;/output/path/Omon/tos
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify variable_id extraction
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[1]['variable_id'], 'pr')
        self.assertEqual(result[2]['variable_id'], 'tos')

    def test_read_approved_vars_from_file_extracts_output_dir(self):
        """Test that read_approved_vars_from_file correctly extracts output_dir."""
        # Create test file
        content = "Amon/tas;/output/cmip6/CMIP/Institution/ModelID/experiment/variant/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify output_dir extraction
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['output_dir'], '/output/cmip6/CMIP/Institution/ModelID/experiment/variant/Amon/tas')

    def test_read_approved_vars_from_file_extracts_out_var_name_from_path(self):
        """Test that read_approved_vars_from_file extracts out_var_name from last path segment."""
        # Create test file
        content = """Amon/tas;/output/path/to/Amon/tas
Amon/pr;/output/different/path/Amon/pr
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify out_var_name extraction
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['out_var_name'], 'tas')
        self.assertEqual(result[1]['out_var_name'], 'pr')

    def test_read_approved_vars_from_file_with_empty_file(self):
        """Test read_approved_vars_from_file with an empty file."""
        # Create empty test file
        filepath = self._create_test_file('approved_vars.txt', '')

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify result is empty list
        self.assertEqual(result, [])
        self.assertEqual(len(result), 0)

    def test_read_approved_vars_from_file_raises_error_for_invalid_format(self):
        """Test that read_approved_vars_from_file raises ValueError for invalid format."""
        # Create test file with invalid format
        content = "InvalidFormat\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function and expect ValueError
        with self.assertRaises(ValueError) as context:
            read_approved_vars_from_file(filepath)

        # Verify error message
        self.assertIn('does not match expected pattern', str(context.exception))

    def test_read_approved_vars_from_file_raises_error_for_missing_semicolon(self):
        """Test that read_approved_vars_from_file raises ValueError when semicolon is missing."""
        # Create test file with missing semicolon
        content = "Amon/tas /output/path/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function and expect ValueError
        with self.assertRaises(ValueError) as context:
            read_approved_vars_from_file(filepath)

        # Verify error message
        self.assertIn('does not match expected pattern', str(context.exception))

    def test_read_approved_vars_from_file_raises_error_for_missing_slash(self):
        """Test that read_approved_vars_from_file raises ValueError when slash is missing."""
        # Create test file with missing slash
        content = "Amontas;/output/path/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function and expect ValueError
        with self.assertRaises(ValueError) as context:
            read_approved_vars_from_file(filepath)

        # Verify error message
        self.assertIn('does not match expected pattern', str(context.exception))

    def test_read_approved_vars_from_file_preserves_order(self):
        """Test that read_approved_vars_from_file preserves the order of variables."""
        # Create test file with specific order
        content = """day/tasmax;/output/path/day/tasmax
Amon/tas;/output/path/Amon/tas
Amon/pr;/output/path/Amon/pr
Omon/tos;/output/path/Omon/tos
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify order is preserved
        self.assertEqual(len(result), 4)
        self.assertEqual(result[0]['variable_id'], 'tasmax')
        self.assertEqual(result[1]['variable_id'], 'tas')
        self.assertEqual(result[2]['variable_id'], 'pr')
        self.assertEqual(result[3]['variable_id'], 'tos')

    def test_read_approved_vars_from_file_returns_list(self):
        """Test that read_approved_vars_from_file returns a list."""
        # Create test file
        content = "Amon/tas;/output/path/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify return type
        self.assertIsInstance(result, list)

    def test_read_approved_vars_from_file_returns_dict_for_each_variable(self):
        """Test that read_approved_vars_from_file returns a dict for each variable."""
        # Create test file
        content = """Amon/tas;/output/path/Amon/tas
Amon/pr;/output/path/Amon/pr
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify each item is a dict
        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], dict)
        self.assertIsInstance(result[1], dict)

    def test_read_approved_vars_from_file_includes_all_required_fields(self):
        """Test that each variable dict includes all required fields."""
        # Create test file
        content = "Amon/tas;/output/path/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify all required fields are present
        self.assertEqual(len(result), 1)
        var = result[0]
        self.assertIn('mip_table_id', var)
        self.assertIn('variable_id', var)
        self.assertIn('output_dir', var)
        self.assertIn('out_var_name', var)

    def test_read_approved_vars_from_file_with_numeric_characters_in_ids(self):
        """Test read_approved_vars_from_file with numeric characters in IDs."""
        # Create test file
        content = """6hrLev/ta850;/output/path/6hrLev/ta850
Amon/tas2m;/output/path/Amon/tas2m
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify numeric characters are handled
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['mip_table_id'], '6hrLev')
        self.assertEqual(result[0]['variable_id'], 'ta850')
        self.assertEqual(result[1]['variable_id'], 'tas2m')

    def test_read_approved_vars_from_file_with_hyphens_in_path(self):
        """Test read_approved_vars_from_file with hyphens in output path."""
        # Create test file
        content = "Amon/tas;/output/cmip6-data/model-id/experiment-id/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify hyphens in path are handled
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['output_dir'], '/output/cmip6-data/model-id/experiment-id/Amon/tas')

    def test_read_approved_vars_from_file_with_underscores_in_path(self):
        """Test read_approved_vars_from_file with underscores in output path."""
        # Create test file
        content = "Amon/tas;/output/cmip6_data/model_id/experiment_id/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify underscores in path are handled
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['output_dir'], '/output/cmip6_data/model_id/experiment_id/Amon/tas')

    def test_read_approved_vars_from_file_with_dots_in_path(self):
        """Test read_approved_vars_from_file with dots in output path."""
        # Create test file
        content = "Amon/tas;/output/path.v1.0/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify dots in path are handled
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['output_dir'], '/output/path.v1.0/Amon/tas')

    def test_read_approved_vars_from_file_with_trailing_newline(self):
        """Test read_approved_vars_from_file with trailing newline."""
        # Create test file with trailing newline
        content = "Amon/tas;/output/path/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify it handles trailing newline correctly
        self.assertEqual(len(result), 1)

    def test_read_approved_vars_from_file_with_multiple_trailing_newlines(self):
        """Test read_approved_vars_from_file with multiple trailing newlines."""
        # Create test file with multiple trailing newlines
        content = "Amon/tas;/output/path/Amon/tas\n\n\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function - empty lines will cause ValueError
        with self.assertRaises(ValueError):
            read_approved_vars_from_file(filepath)

    def test_read_approved_vars_from_file_with_long_path(self):
        """Test read_approved_vars_from_file with a very long output path."""
        # Create test file with long path
        long_path = '/output/' + '/'.join(['subdir'] * 20) + '/Amon/tas'
        content = f"Amon/tas;{long_path}\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify long path is handled
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['output_dir'], long_path)
        self.assertEqual(result[0]['out_var_name'], 'tas')

    def test_read_approved_vars_from_file_out_var_name_is_last_segment(self):
        """Test that out_var_name is always the last non-empty path segment."""
        # Create test file
        content = """Amon/tas;/output/path/to/variable/tas
Amon/pr;/some/other/path/pr
day/tasmax;/different/tasmax
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify out_var_name is last segment
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['out_var_name'], 'tas')
        self.assertEqual(result[1]['out_var_name'], 'pr')
        self.assertEqual(result[2]['out_var_name'], 'tasmax')

    def test_read_approved_vars_from_file_with_same_variable_different_tables(self):
        """Test read_approved_vars_from_file with same variable in different tables."""
        # Create test file
        content = """Amon/tas;/output/path/Amon/tas
day/tas;/output/path/day/tas
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify both are included
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['mip_table_id'], 'Amon')
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[1]['mip_table_id'], 'day')
        self.assertEqual(result[1]['variable_id'], 'tas')

    @patch('cdds.archive.store.logging.getLogger')
    def test_read_approved_vars_from_file_logs_critical_on_invalid_format(
            self, mock_get_logger):
        """Test that read_approved_vars_from_file logs critical error for invalid format."""
        # Set up mock logger
        mock_logger = unittest.mock.Mock()
        mock_get_logger.return_value = mock_logger

        # Create test file with invalid format
        content = "InvalidFormat\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function and expect ValueError
        with self.assertRaises(ValueError):
            read_approved_vars_from_file(filepath)

        # Verify logger.critical was called
        self.assertTrue(mock_logger.critical.called)

    def test_read_approved_vars_from_file_raises_filenotfounderror_for_missing_file(self):
        """Test that read_approved_vars_from_file raises FileNotFoundError for missing file."""
        # Use a path that doesn't exist
        nonexistent_path = os.path.join(self.test_dir, 'nonexistent.txt')

        # Call the function and expect FileNotFoundError
        with self.assertRaises(FileNotFoundError):
            read_approved_vars_from_file(nonexistent_path)

    def test_read_approved_vars_from_file_with_mixed_valid_and_invalid_lines(self):
        """Test read_approved_vars_from_file with mixed valid and invalid lines."""
        # Create test file with first line valid, second invalid
        content = """Amon/tas;/output/path/Amon/tas
InvalidFormat
"""
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function and expect ValueError (should fail on invalid line)
        with self.assertRaises(ValueError):
            read_approved_vars_from_file(filepath)

    def test_read_approved_vars_from_file_dict_has_exactly_four_keys(self):
        """Test that each variable dict has exactly four keys."""
        # Create test file
        content = "Amon/tas;/output/path/Amon/tas\n"
        filepath = self._create_test_file('approved_vars.txt', content)

        # Call the function
        result = read_approved_vars_from_file(filepath)

        # Verify exactly four keys
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]), 4)
        self.assertEqual(set(result[0].keys()), {'mip_table_id', 'variable_id', 'output_dir', 'out_var_name'})


if __name__ == '__main__':
    unittest.main()
