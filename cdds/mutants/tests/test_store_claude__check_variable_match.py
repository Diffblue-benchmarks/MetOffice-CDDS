# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`_check_variable_match` in :mod:`cdds.archive.store`.
"""
import re
import unittest
from unittest.mock import Mock, patch

import pytest

from cdds.archive.store import _check_variable_match


class TestCheckVariableMatch(unittest.TestCase):
    """
    Tests for :func:`_check_variable_match` in :mod:`cdds.archive.store`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Sample pattern and variable strings
        self.pattern = re.compile(r'(?P<table>[A-Za-z]+)/(?P<var>[a-z]+);(?P<path>.+)')
        self.valid_variable_str = "Amon/tas;/output/path/tas"
        self.invalid_variable_str = "InvalidFormat"

    def test_check_variable_match_does_not_raise_with_valid_match(self):
        """Test _check_variable_match does nothing when match is valid."""
        # Create a valid match
        match = self.pattern.search(self.valid_variable_str)

        # Call the function - should not raise
        try:
            _check_variable_match(match, self.valid_variable_str, self.pattern)
        except ValueError:
            self.fail("_check_variable_match raised ValueError unexpectedly")

    def test_check_variable_match_raises_valueerror_when_match_is_none(self):
        """Test _check_variable_match raises ValueError when match is None."""
        # Call with None match
        with self.assertRaises(ValueError):
            _check_variable_match(None, self.invalid_variable_str, self.pattern)

    def test_check_variable_match_error_message_includes_variable_str(self):
        """Test that error message includes the variable string."""
        # Call with None match
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, self.invalid_variable_str, self.pattern)

        # Verify variable_str is in error message
        self.assertIn(self.invalid_variable_str, str(context.exception))

    def test_check_variable_match_error_message_includes_pattern(self):
        """Test that error message includes the pattern."""
        # Call with None match
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, self.invalid_variable_str, self.pattern)

        # Verify pattern is in error message
        self.assertIn(str(self.pattern), str(context.exception))

    def test_check_variable_match_error_message_mentions_approved_variables_file(self):
        """Test that error message mentions approved variables file."""
        # Call with None match
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, self.invalid_variable_str, self.pattern)

        # Verify message mentions approved variables file
        self.assertIn('approved variables file', str(context.exception))

    def test_check_variable_match_error_message_mentions_pattern_mismatch(self):
        """Test that error message indicates pattern mismatch."""
        # Call with None match
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, self.invalid_variable_str, self.pattern)

        # Verify message mentions pattern mismatch
        self.assertIn('does not match expected pattern', str(context.exception))

    @patch('cdds.archive.store.logging.getLogger')
    def test_check_variable_match_logs_critical_when_match_is_none(
            self, mock_get_logger):
        """Test _check_variable_match logs critical error when match is None."""
        # Set up mock logger
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Call with None match
        with self.assertRaises(ValueError):
            _check_variable_match(None, self.invalid_variable_str, self.pattern)

        # Verify logger.critical was called
        self.assertTrue(mock_logger.critical.called)

    @patch('cdds.archive.store.logging.getLogger')
    def test_check_variable_match_logged_message_matches_exception_message(
            self, mock_get_logger):
        """Test that logged message matches exception message."""
        # Set up mock logger
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Call with None match
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, self.invalid_variable_str, self.pattern)

        # Verify logged message matches exception message
        logged_message = mock_logger.critical.call_args[0][0]
        exception_message = str(context.exception)
        self.assertEqual(logged_message, exception_message)

    @patch('cdds.archive.store.logging.getLogger')
    def test_check_variable_match_does_not_log_when_match_is_valid(
            self, mock_get_logger):
        """Test _check_variable_match does not log when match is valid."""
        # Set up mock logger
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Create a valid match
        match = self.pattern.search(self.valid_variable_str)

        # Call the function
        _check_variable_match(match, self.valid_variable_str, self.pattern)

        # Verify logger.critical was not called
        mock_logger.critical.assert_not_called()

    def test_check_variable_match_returns_none_implicitly(self):
        """Test _check_variable_match returns None (implicitly) when valid."""
        # Create a valid match
        match = self.pattern.search(self.valid_variable_str)

        # Call the function
        result = _check_variable_match(match, self.valid_variable_str, self.pattern)

        # Verify it returns None (no explicit return)
        self.assertIsNone(result)

    def test_check_variable_match_with_different_variable_strings(self):
        """Test _check_variable_match with various invalid variable strings."""
        invalid_strings = [
            "NoSemicolon/tas",
            "NoSlash",
            "Amon/tas",  # Missing semicolon and path
            "",
            "   ",
            ";;;",
        ]

        for invalid_str in invalid_strings:
            with self.subTest(invalid_str=invalid_str):
                with self.assertRaises(ValueError) as context:
                    _check_variable_match(None, invalid_str, self.pattern)

                # Verify the invalid string is in the error message
                self.assertIn(invalid_str, str(context.exception))

    def test_check_variable_match_with_different_patterns(self):
        """Test _check_variable_match with different regex patterns."""
        patterns = [
            re.compile(r'[A-Z]+/[a-z]+'),
            re.compile(r'\d+/\w+'),
            re.compile(r'.*'),
        ]

        for pattern in patterns:
            with self.subTest(pattern=pattern):
                with self.assertRaises(ValueError) as context:
                    _check_variable_match(None, "invalid", pattern)

                # Verify pattern is in error message
                self.assertIn(str(pattern), str(context.exception))

    def test_check_variable_match_with_valid_match_object(self):
        """Test _check_variable_match with a valid match object."""
        # Create valid matches with different patterns
        test_cases = [
            ("Amon/tas;/output/path", r'(?P<table>\w+)/(?P<var>\w+);(?P<path>.+)'),
            ("day/tasmax;/some/path", r'(?P<table>\w+)/(?P<var>\w+);(?P<path>.+)'),
            ("6hrLev/ta;/path", r'(?P<table>\w+)/(?P<var>\w+);(?P<path>.+)'),
        ]

        for var_str, pattern_str in test_cases:
            with self.subTest(var_str=var_str):
                pattern = re.compile(pattern_str)
                match = pattern.search(var_str)

                # Should not raise
                try:
                    _check_variable_match(match, var_str, pattern)
                except ValueError:
                    self.fail(f"_check_variable_match raised ValueError unexpectedly for {var_str}")

    def test_check_variable_match_with_empty_variable_string(self):
        """Test _check_variable_match with empty variable string."""
        # Call with None match and empty string
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, "", self.pattern)

        # Verify empty string handling
        self.assertIn('""', str(context.exception))

    def test_check_variable_match_with_whitespace_variable_string(self):
        """Test _check_variable_match with whitespace-only variable string."""
        whitespace_str = "   \t\n  "

        # Call with None match
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, whitespace_str, self.pattern)

        # Verify whitespace string is in error message
        self.assertIn(whitespace_str, str(context.exception))

    def test_check_variable_match_with_special_characters_in_variable_string(self):
        """Test _check_variable_match with special characters in variable string."""
        special_strings = [
            "Amon/tas\n",
            "Amon/tas\r\n",
            "Amon/tas\t",
            "Amon/tas;/path\n",
        ]

        for special_str in special_strings:
            with self.subTest(special_str=repr(special_str)):
                with self.assertRaises(ValueError) as context:
                    _check_variable_match(None, special_str, self.pattern)

                # Verify special string is in error message
                self.assertIn(special_str, str(context.exception))

    def test_check_variable_match_with_long_variable_string(self):
        """Test _check_variable_match with very long variable string."""
        long_str = "Amon/tas;" + "/".join(["subdir"] * 100)

        # Call with None match
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, long_str, self.pattern)

        # Verify long string is in error message
        self.assertIn(long_str, str(context.exception))

    def test_check_variable_match_preserves_match_object(self):
        """Test that _check_variable_match doesn't modify the match object."""
        # Create a valid match
        match = self.pattern.search(self.valid_variable_str)

        # Store original match properties
        original_groups = match.groups() if match else None

        # Call the function
        _check_variable_match(match, self.valid_variable_str, self.pattern)

        # Verify match object is unchanged
        if match:
            self.assertEqual(match.groups(), original_groups)

    def test_check_variable_match_with_unicode_characters(self):
        """Test _check_variable_match with unicode characters in variable string."""
        unicode_str = "Amon/tas;/path/with/unicode/🌍"

        # Call with None match
        with self.assertRaises(ValueError) as context:
            _check_variable_match(None, unicode_str, self.pattern)

        # Verify unicode string is in error message
        self.assertIn(unicode_str, str(context.exception))

    def test_check_variable_match_exception_type(self):
        """Test that _check_variable_match raises ValueError specifically."""
        # Call with None match
        with self.assertRaises(ValueError):
            _check_variable_match(None, self.invalid_variable_str, self.pattern)

        # Also verify it's not some other exception type
        try:
            _check_variable_match(None, self.invalid_variable_str, self.pattern)
            self.fail("Expected ValueError to be raised")
        except ValueError:
            pass  # Expected
        except Exception as e:
            self.fail(f"Expected ValueError but got {type(e).__name__}")


if __name__ == '__main__':
    unittest.main()
