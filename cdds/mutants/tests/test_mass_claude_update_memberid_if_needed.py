# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`update_memberid_if_needed` in :mod:`cdds.archive.mass`.
"""
import unittest
from unittest.mock import Mock, patch

import pytest

from cdds.archive.mass import update_memberid_if_needed
from cdds.common.request.request import Request
from cdds.common.request.metadata_section import MetadataSection


class TestUpdateMemberidIfNeeded(unittest.TestCase):
    """
    Tests for :func:`update_memberid_if_needed` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create a mock Request object with necessary metadata
        self.mock_request = Mock(spec=Request)
        self.mock_request.metadata = Mock(spec=MetadataSection)

    def test_update_memberid_if_needed_with_sub_experiment_none(self):
        """Test update_memberid_if_needed when sub_experiment_id is 'none'."""
        self.mock_request.metadata.sub_experiment_id = 'none'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'
        original_variant_label = self.mock_request.metadata.variant_label

        update_memberid_if_needed(self.mock_request)

        # Verify variant_label is NOT updated when sub_experiment_id is 'none'
        self.assertEqual(self.mock_request.metadata.variant_label, original_variant_label)
        self.assertEqual(self.mock_request.metadata.variant_label, 'r1i1p1f1')

    def test_update_memberid_if_needed_with_sub_experiment_present(self):
        """Test update_memberid_if_needed when sub_experiment_id is not 'none'."""
        self.mock_request.metadata.sub_experiment_id = 's1960'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # Verify variant_label is updated with combined member_id
        expected_member_id = 's1960-r1i1p1f1'
        self.assertEqual(self.mock_request.metadata.variant_label, expected_member_id)

    def test_update_memberid_if_needed_when_sub_experiment_already_in_variant_label(self):
        """Test update_memberid_if_needed when sub_experiment_id is already in variant_label."""
        self.mock_request.metadata.sub_experiment_id = 's1960'
        self.mock_request.metadata.variant_label = 's1960-r1i1p1f1'
        original_variant_label = self.mock_request.metadata.variant_label

        update_memberid_if_needed(self.mock_request)

        # Verify variant_label is NOT updated when sub_experiment_id is already present
        self.assertEqual(self.mock_request.metadata.variant_label, original_variant_label)
        self.assertEqual(self.mock_request.metadata.variant_label, 's1960-r1i1p1f1')

    def test_update_memberid_if_needed_with_different_sub_experiment_ids(self):
        """Test update_memberid_if_needed with different sub_experiment_id values."""
        test_cases = [
            ('s1960', 'r1i1p1f1', 's1960-r1i1p1f1'),
            ('s2000', 'r2i1p1f1', 's2000-r2i1p1f1'),
            ('ssp245', 'r1i1p1f2', 'ssp245-r1i1p1f2'),
        ]

        for sub_exp_id, variant_label, expected_result in test_cases:
            with self.subTest(sub_exp_id=sub_exp_id, variant_label=variant_label):
                self.mock_request.metadata.sub_experiment_id = sub_exp_id
                self.mock_request.metadata.variant_label = variant_label

                update_memberid_if_needed(self.mock_request)

                self.assertEqual(self.mock_request.metadata.variant_label, expected_result)

    def test_update_memberid_if_needed_with_different_variant_labels(self):
        """Test update_memberid_if_needed with different variant_label values."""
        test_cases = [
            ('r1i1p1f1', 's1960-r1i1p1f1'),
            ('r2i1p1f1', 's1960-r2i1p1f1'),
            ('r1i2p1f1', 's1960-r1i2p1f1'),
            ('r1i1p2f1', 's1960-r1i1p2f1'),
            ('r1i1p1f2', 's1960-r1i1p1f2'),
        ]

        for variant_label, expected_result in test_cases:
            with self.subTest(variant_label=variant_label):
                self.mock_request.metadata.sub_experiment_id = 's1960'
                self.mock_request.metadata.variant_label = variant_label

                update_memberid_if_needed(self.mock_request)

                self.assertEqual(self.mock_request.metadata.variant_label, expected_result)

    def test_update_memberid_if_needed_modifies_request_in_place(self):
        """Test that update_memberid_if_needed modifies the request object in place."""
        self.mock_request.metadata.sub_experiment_id = 's1960'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        # Store reference to the request object
        original_request = self.mock_request

        # Function doesn't return anything, modifies in place
        result = update_memberid_if_needed(self.mock_request)

        # Verify no return value
        self.assertIsNone(result)

        # Verify the original request object was modified
        self.assertIs(self.mock_request, original_request)
        self.assertEqual(self.mock_request.metadata.variant_label, 's1960-r1i1p1f1')

    def test_update_memberid_if_needed_format_string(self):
        """Test that update_memberid_if_needed uses correct format string."""
        self.mock_request.metadata.sub_experiment_id = 'sub_exp'
        self.mock_request.metadata.variant_label = 'variant'

        update_memberid_if_needed(self.mock_request)

        # Verify the format is: {sub_experiment_id}-{variant_label}
        self.assertEqual(self.mock_request.metadata.variant_label, 'sub_exp-variant')
        self.assertIn('-', self.mock_request.metadata.variant_label)

    def test_update_memberid_if_needed_case_sensitive(self):
        """Test that update_memberid_if_needed is case-sensitive."""
        # Test with 'None' (capitalized) - should be treated as not equal to 'none'
        self.mock_request.metadata.sub_experiment_id = 'None'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # Should update because 'None' != 'none'
        self.assertEqual(self.mock_request.metadata.variant_label, 'None-r1i1p1f1')

    def test_update_memberid_if_needed_with_sub_experiment_partial_match(self):
        """Test update_memberid_if_needed when sub_experiment_id is partially in variant_label."""
        # If 's1960' is a substring of variant_label but not the full sub_experiment_id
        self.mock_request.metadata.sub_experiment_id = 's196'
        self.mock_request.metadata.variant_label = 's1960-r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # 's196' is IN 's1960-r1i1p1f1' (as substring), so should NOT update
        self.assertEqual(self.mock_request.metadata.variant_label, 's1960-r1i1p1f1')

    def test_update_memberid_if_needed_with_empty_variant_label(self):
        """Test update_memberid_if_needed with empty variant_label."""
        self.mock_request.metadata.sub_experiment_id = 's1960'
        self.mock_request.metadata.variant_label = ''

        update_memberid_if_needed(self.mock_request)

        # Should create member_id with empty variant_label
        self.assertEqual(self.mock_request.metadata.variant_label, 's1960-')

    def test_update_memberid_if_needed_preserves_original_when_none_lowercase(self):
        """Test update_memberid_if_needed preserves original when sub_experiment_id is exactly 'none'."""
        # Test various capitalizations of 'none'
        test_cases = [
            ('none', 'r1i1p1f1', 'r1i1p1f1'),  # Should NOT update
            ('NONE', 'r1i1p1f1', 'NONE-r1i1p1f1'),  # Should update
            ('None', 'r1i1p1f1', 'None-r1i1p1f1'),  # Should update
        ]

        for sub_exp_id, variant_label, expected_result in test_cases:
            with self.subTest(sub_exp_id=sub_exp_id):
                self.mock_request.metadata.sub_experiment_id = sub_exp_id
                self.mock_request.metadata.variant_label = variant_label

                update_memberid_if_needed(self.mock_request)

                self.assertEqual(self.mock_request.metadata.variant_label, expected_result)

    @patch('cdds.archive.mass.logging.getLogger')
    def test_update_memberid_if_needed_logs_when_updated(self, mock_get_logger):
        """Test that update_memberid_if_needed logs a debug message when updating."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        self.mock_request.metadata.sub_experiment_id = 's1960'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # Verify logger was obtained
        mock_get_logger.assert_called_once_with('cdds.archive.mass')

        # Verify debug message was logged
        mock_logger.debug.assert_called_once()
        call_args = mock_logger.debug.call_args[0][0]
        self.assertIn('Updated variant_label', call_args)
        self.assertIn('s1960-r1i1p1f1', call_args)

    @patch('cdds.archive.mass.logging.getLogger')
    def test_update_memberid_if_needed_does_not_log_when_not_updated(self, mock_get_logger):
        """Test that update_memberid_if_needed does not log when variant_label is not updated."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Case 1: sub_experiment_id is 'none'
        self.mock_request.metadata.sub_experiment_id = 'none'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # Verify debug was not called
        mock_logger.debug.assert_not_called()

        # Reset mock
        mock_logger.reset_mock()

        # Case 2: sub_experiment_id already in variant_label
        self.mock_request.metadata.sub_experiment_id = 's1960'
        self.mock_request.metadata.variant_label = 's1960-r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # Verify debug was not called
        mock_logger.debug.assert_not_called()

    def test_update_memberid_if_needed_with_complex_sub_experiment_id(self):
        """Test update_memberid_if_needed with complex sub_experiment_id values."""
        test_cases = [
            ('s1960-historical', 'r1i1p1f1', 's1960-historical-r1i1p1f1'),
            ('sub_exp_123', 'r1i1p1f1', 'sub_exp_123-r1i1p1f1'),
            ('S-1960', 'r2i1p1f2', 'S-1960-r2i1p1f2'),
        ]

        for sub_exp_id, variant_label, expected_result in test_cases:
            with self.subTest(sub_exp_id=sub_exp_id):
                self.mock_request.metadata.sub_experiment_id = sub_exp_id
                self.mock_request.metadata.variant_label = variant_label

                update_memberid_if_needed(self.mock_request)

                self.assertEqual(self.mock_request.metadata.variant_label, expected_result)

    def test_update_memberid_if_needed_idempotent_when_already_updated(self):
        """Test that calling update_memberid_if_needed multiple times is safe."""
        self.mock_request.metadata.sub_experiment_id = 's1960'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        # First call - should update
        update_memberid_if_needed(self.mock_request)
        first_result = self.mock_request.metadata.variant_label
        self.assertEqual(first_result, 's1960-r1i1p1f1')

        # Second call - should not update again (sub_experiment_id is in variant_label)
        update_memberid_if_needed(self.mock_request)
        second_result = self.mock_request.metadata.variant_label
        self.assertEqual(second_result, first_result)
        self.assertEqual(second_result, 's1960-r1i1p1f1')

    def test_update_memberid_if_needed_with_numeric_sub_experiment_id(self):
        """Test update_memberid_if_needed with numeric-like sub_experiment_id."""
        self.mock_request.metadata.sub_experiment_id = '1960'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # Should work with numeric values as strings
        self.assertEqual(self.mock_request.metadata.variant_label, '1960-r1i1p1f1')

    def test_update_memberid_if_needed_substring_matching(self):
        """Test that update_memberid_if_needed uses substring matching for 'in' check."""
        # Test that the 'in' operator works as substring check
        self.mock_request.metadata.sub_experiment_id = 's19'
        self.mock_request.metadata.variant_label = 's1960-r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # 's19' is IN 's1960-r1i1p1f1', so should NOT update
        self.assertEqual(self.mock_request.metadata.variant_label, 's1960-r1i1p1f1')

        # Now test reverse - sub_experiment_id longer than what's in variant_label
        self.mock_request.metadata.sub_experiment_id = 's1960extra'
        self.mock_request.metadata.variant_label = 's1960'

        update_memberid_if_needed(self.mock_request)

        # 's1960extra' is not IN 's1960', so should update
        # But wait - after first update, variant_label is 's1960-r1i1p1f1'
        # Let me reset properly
        self.mock_request.metadata.sub_experiment_id = 's1960extra'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        update_memberid_if_needed(self.mock_request)

        # Should update because 's1960extra' not in 'r1i1p1f1'
        self.assertEqual(self.mock_request.metadata.variant_label, 's1960extra-r1i1p1f1')


if __name__ == '__main__':
    unittest.main()
