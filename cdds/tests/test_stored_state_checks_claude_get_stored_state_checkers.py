# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`get_stored_state_checkers` in :mod:`cdds.archive.stored_state_checks`.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.stored_state_checks import (
    get_stored_state_checkers,
    check_state_previously_published_datestamp,
    check_state_already_published,
    check_state_multiple_embargoed,
    check_state_extending_published,
    check_state_extending_embargoed,
    check_state_recovery_continuation,
    check_state_withdrawn,
    check_state_first_publication
)


class TestGetStoredStateCheckers(unittest.TestCase):
    """
    Tests for :func:`get_stored_state_checkers` in :mod:`cdds.archive.stored_state_checks`.
    """

    def test_returns_list(self):
        """Test that function returns a list."""
        result = get_stored_state_checkers()

        self.assertIsInstance(result, list)

    def test_returns_non_empty_list(self):
        """Test that function returns a non-empty list."""
        result = get_stored_state_checkers()

        self.assertGreater(len(result), 0)

    def test_returns_list_of_functions(self):
        """Test that all items in the list are callable functions."""
        result = get_stored_state_checkers()

        for item in result:
            self.assertTrue(callable(item), f"Item {item} is not callable")

    def test_returns_expected_number_of_checkers(self):
        """Test that function returns exactly 8 checker functions."""
        result = get_stored_state_checkers()

        self.assertEqual(len(result), 8)

    def test_contains_all_expected_checker_functions(self):
        """Test that all expected checker functions are in the list."""
        result = get_stored_state_checkers()

        expected_checkers = [
            check_state_previously_published_datestamp,
            check_state_already_published,
            check_state_multiple_embargoed,
            check_state_extending_published,
            check_state_extending_embargoed,
            check_state_recovery_continuation,
            check_state_withdrawn,
            check_state_first_publication
        ]

        for checker in expected_checkers:
            self.assertIn(checker, result, f"{checker.__name__} not in result")

    def test_error_state_checks_come_first(self):
        """Test that error state checks come before valid state checks."""
        result = get_stored_state_checkers()

        # Error state checks
        error_checkers = [
            check_state_previously_published_datestamp,
            check_state_already_published,
            check_state_multiple_embargoed
        ]

        # Valid state checks
        valid_checkers = [
            check_state_extending_published,
            check_state_extending_embargoed,
            check_state_recovery_continuation,
            check_state_withdrawn,
            check_state_first_publication
        ]

        # Find positions
        error_positions = [result.index(checker) for checker in error_checkers]
        valid_positions = [result.index(checker) for checker in valid_checkers]

        # All error checks should come before all valid checks
        max_error_position = max(error_positions)
        min_valid_position = min(valid_positions)

        self.assertLess(max_error_position, min_valid_position,
                       "Error state checks should come before valid state checks")

    def test_specific_order_of_checkers(self):
        """Test that checkers are in the exact expected order."""
        result = get_stored_state_checkers()

        expected_order = [
            check_state_previously_published_datestamp,
            check_state_already_published,
            check_state_multiple_embargoed,
            check_state_extending_published,
            check_state_extending_embargoed,
            check_state_recovery_continuation,
            check_state_withdrawn,
            check_state_first_publication
        ]

        self.assertEqual(result, expected_order)

    def test_check_state_previously_published_datestamp_is_first(self):
        """Test that check_state_previously_published_datestamp is first."""
        result = get_stored_state_checkers()

        self.assertEqual(result[0], check_state_previously_published_datestamp)

    def test_check_state_already_published_is_second(self):
        """Test that check_state_already_published is second."""
        result = get_stored_state_checkers()

        self.assertEqual(result[1], check_state_already_published)

    def test_check_state_multiple_embargoed_is_third(self):
        """Test that check_state_multiple_embargoed is third."""
        result = get_stored_state_checkers()

        self.assertEqual(result[2], check_state_multiple_embargoed)

    def test_check_state_extending_published_is_fourth(self):
        """Test that check_state_extending_published is fourth."""
        result = get_stored_state_checkers()

        self.assertEqual(result[3], check_state_extending_published)

    def test_check_state_extending_embargoed_is_fifth(self):
        """Test that check_state_extending_embargoed is fifth."""
        result = get_stored_state_checkers()

        self.assertEqual(result[4], check_state_extending_embargoed)

    def test_check_state_recovery_continuation_is_sixth(self):
        """Test that check_state_recovery_continuation is sixth."""
        result = get_stored_state_checkers()

        self.assertEqual(result[5], check_state_recovery_continuation)

    def test_check_state_withdrawn_is_seventh(self):
        """Test that check_state_withdrawn is seventh."""
        result = get_stored_state_checkers()

        self.assertEqual(result[6], check_state_withdrawn)

    def test_check_state_first_publication_is_last(self):
        """Test that check_state_first_publication is last."""
        result = get_stored_state_checkers()

        self.assertEqual(result[7], check_state_first_publication)
        self.assertEqual(result[-1], check_state_first_publication)

    def test_function_is_deterministic(self):
        """Test that function returns the same list each time it's called."""
        result1 = get_stored_state_checkers()
        result2 = get_stored_state_checkers()
        result3 = get_stored_state_checkers()

        self.assertEqual(result1, result2)
        self.assertEqual(result2, result3)

    def test_function_takes_no_parameters(self):
        """Test that function can be called without parameters."""
        # Should not raise any exception
        result = get_stored_state_checkers()

        self.assertIsNotNone(result)

    def test_returned_list_is_not_empty_strings(self):
        """Test that returned list doesn't contain strings or other non-callables."""
        result = get_stored_state_checkers()

        for item in result:
            self.assertNotIsInstance(item, str)
            self.assertNotIsInstance(item, int)
            self.assertNotIsInstance(item, dict)

    def test_all_checker_functions_have_correct_signature(self):
        """Test that all checker functions accept var_dict parameter."""
        result = get_stored_state_checkers()

        # Simple test: try to call each with a minimal var_dict
        # (This tests that they have compatible signatures)
        minimal_var_dict = {'stored_data': {}}

        for checker in result:
            try:
                # Call the checker - it should return None or a string, not raise TypeError
                _ = checker(minimal_var_dict)
            except KeyError:
                # KeyError is OK (means function tried to access var_dict keys)
                pass
            except TypeError as e:
                # TypeError with signature issues is not OK
                if "missing" in str(e).lower() or "argument" in str(e).lower():
                    self.fail(f"{checker.__name__} has incompatible signature: {e}")

    def test_no_duplicate_checkers(self):
        """Test that no checker appears twice in the list."""
        result = get_stored_state_checkers()

        # Check for duplicates
        seen = set()
        for checker in result:
            self.assertNotIn(checker, seen,
                           f"{checker.__name__} appears more than once in the list")
            seen.add(checker)

    def test_function_returns_new_list_instance(self):
        """Test that function returns a new list instance each time."""
        result1 = get_stored_state_checkers()
        result2 = get_stored_state_checkers()

        # Lists should be equal but not the same object
        self.assertEqual(result1, result2)
        self.assertIsNot(result1, result2)

    def test_returned_list_contains_actual_function_objects(self):
        """Test that returned list contains actual function objects, not names."""
        result = get_stored_state_checkers()

        for checker in result:
            # Check it has function attributes
            self.assertTrue(hasattr(checker, '__name__'))
            self.assertTrue(hasattr(checker, '__call__'))

    def test_checker_order_reflects_priority(self):
        """Test that the order reflects checking priority (errors before valid states)."""
        result = get_stored_state_checkers()

        # First 3 should be error checks
        error_checker_names = [
            'check_state_previously_published_datestamp',
            'check_state_already_published',
            'check_state_multiple_embargoed'
        ]

        for i in range(3):
            self.assertEqual(result[i].__name__, error_checker_names[i])

        # Remaining should be valid state checks
        valid_checker_names = [
            'check_state_extending_published',
            'check_state_extending_embargoed',
            'check_state_recovery_continuation',
            'check_state_withdrawn',
            'check_state_first_publication'
        ]

        for i, name in enumerate(valid_checker_names, start=3):
            self.assertEqual(result[i].__name__, name)


if __name__ == '__main__':
    unittest.main()
