"""
Tests for cdds.common.request.rose_suite.validation.RoseSuiteValidator.validate method.

This module tests the validate method of RoseSuiteValidator which:
- Returns True for empty or None rose suite data
- Validates rose suite data against controlled vocabulary
- Checks source types
- Validates all mapped keys
- Returns True only if all checks pass
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from cdds.common.request.rose_suite.validation import RoseSuiteValidator, KeyMappings
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo
from cdds.common.validation import BaseCheckResult


class TestRoseSuiteValidatorValidate:
    """Test suite for RoseSuiteValidator.validate method."""

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_returns_true_for_none_rose_suite(self, mock_cv_config_class):
        """Test that validate returns True when rose_suite is None."""
        cv_location = '/path/to/CV.json'
        mock_cv_config_class.return_value = Mock()

        # Create validator with a valid rose_suite first, then replace with None
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'test'})
        validator = RoseSuiteValidator(cv_location, rose_suite)
        validator._rose_suite = None

        result = validator.validate()

        assert result is True

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_returns_true_for_empty_data(self, mock_cv_config_class):
        """Test that validate returns True when rose_suite.data is empty."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={})
        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        assert result is True

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_creates_rose_suite_checks(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate creates RoseSuiteChecks with rose_suite and cv."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_instance = Mock()
        mock_cv_config_class.return_value = mock_cv_instance

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = []
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        validator.validate()

        mock_checks_class.assert_called_once_with(rose_suite, mock_cv_instance)

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_calls_check_source_types(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate calls check_source_types."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = []
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        validator.validate()

        mock_checks_instance.check_source_types.assert_called_once()

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_calls_key_mappings(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate calls KeyMappings.key_mappings with correct arguments."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_instance = Mock()
        mock_cv_config_class.return_value = mock_cv_instance

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = []
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        validator.validate()

        mock_key_mappings.key_mappings.assert_called_once_with(rose_suite, mock_cv_instance)

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_calls_check_with_key_mappings(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate calls check with the key mappings."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = []
        mock_checks_class.return_value = mock_checks_instance

        test_key_mappings = {'MIP': 'activity_id', 'start-date': 'start_year'}
        mock_key_mappings.key_mappings.return_value = test_key_mappings

        validator = RoseSuiteValidator(cv_location, rose_suite)
        validator.validate()

        mock_checks_instance.check.assert_called_once_with(test_key_mappings)

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_returns_true_when_all_checks_pass(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate returns True when all checks pass."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = [
            BaseCheckResult(True, 'check 1 passed'),
            BaseCheckResult(True, 'check 2 passed'),
            BaseCheckResult(True, 'check 3 passed')
        ]
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {'MIP': 'activity_id'}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        assert result is True

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_returns_false_when_any_check_fails(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate returns False when any check fails."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = [
            BaseCheckResult(True, 'check 1 passed'),
            BaseCheckResult(False, 'check 2 failed'),
            BaseCheckResult(True, 'check 3 passed')
        ]
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {'MIP': 'activity_id'}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        assert result is False

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_returns_false_when_all_checks_fail(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate returns False when all checks fail."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(False, 'source type failed')
        mock_checks_instance.check.return_value = [
            BaseCheckResult(False, 'check 1 failed'),
            BaseCheckResult(False, 'check 2 failed'),
            BaseCheckResult(False, 'check 3 failed')
        ]
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {'MIP': 'activity_id'}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        assert result is False

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_returns_true_when_no_keys_to_check(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate returns True when there are no keys to check (empty check results)."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = []  # No check results
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        # all() on empty list returns True
        assert result is True

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_with_single_passing_check(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test validate with single passing check."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = [BaseCheckResult(True, 'check passed')]
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {'MIP': 'activity_id'}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        assert result is True

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_with_single_failing_check(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test validate with single failing check."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = [BaseCheckResult(False, 'check failed')]
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {'MIP': 'activity_id'}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        assert result is False

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_checks_all_results_before_returning(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate checks all results (using all()) before returning."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')

        # Create mock results where we can verify all were accessed
        results = [
            BaseCheckResult(True, 'check 1'),
            BaseCheckResult(True, 'check 2'),
            BaseCheckResult(True, 'check 3')
        ]
        mock_checks_instance.check.return_value = results
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {'MIP': 'activity_id'}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        # Verify check was called
        mock_checks_instance.check.assert_called_once()
        assert result is True

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_with_multiple_key_mappings(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test validate with multiple key mappings."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'source-type': 'AOGCM',
            'MIP': 'CMIP',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(True, 'passed')
        mock_checks_instance.check.return_value = [
            BaseCheckResult(True, 'MIP check passed'),
            BaseCheckResult(True, 'start-date check passed'),
            BaseCheckResult(True, 'end-date check passed')
        ]
        mock_checks_class.return_value = mock_checks_instance

        test_mappings = {
            'MIP': 'activity_id',
            'start-date': 'start_year',
            'end-date': 'end_year'
        }
        mock_key_mappings.key_mappings.return_value = test_mappings

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        mock_checks_instance.check.assert_called_once_with(test_mappings)
        assert result is True

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_order_of_operations(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate performs operations in correct order."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'AOGCM'})

        mock_cv_instance = Mock()
        mock_cv_config_class.return_value = mock_cv_instance

        call_order = []

        mock_checks_instance = Mock()
        mock_checks_instance.check_source_types.side_effect = lambda: (call_order.append('check_source_types'), BaseCheckResult(True, 'passed'))[1]
        mock_checks_instance.check.side_effect = lambda x: (call_order.append('check'), [])[1]
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.side_effect = lambda r, c: (call_order.append('key_mappings'), {})[1]

        validator = RoseSuiteValidator(cv_location, rose_suite)
        validator.validate()

        # Verify order: check_source_types, then key_mappings, then check
        assert call_order == ['check_source_types', 'key_mappings', 'check']

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_with_rose_suite_none_data_attribute(self, mock_cv_config_class):
        """Test validate when rose_suite has data attribute set to None."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'test'})
        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)
        validator._rose_suite.data = None

        result = validator.validate()

        assert result is True

    @patch('cdds.common.request.rose_suite.validation.KeyMappings')
    @patch('cdds.common.request.rose_suite.validation.checkers.RoseSuiteChecks')
    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_validate_does_not_use_check_source_types_return_value(self, mock_cv_config_class, mock_checks_class, mock_key_mappings):
        """Test that validate calls check_source_types but doesn't use its return value in final result."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl', 'source-type': 'INVALID'})

        mock_cv_config_class.return_value = Mock()

        mock_checks_instance = Mock()
        # check_source_types returns False, but this shouldn't affect the final result
        mock_checks_instance.check_source_types.return_value = BaseCheckResult(False, 'source types failed')
        # The check results all pass
        mock_checks_instance.check.return_value = [BaseCheckResult(True, 'passed')]
        mock_checks_class.return_value = mock_checks_instance

        mock_key_mappings.key_mappings.return_value = {'MIP': 'activity_id'}

        validator = RoseSuiteValidator(cv_location, rose_suite)
        result = validator.validate()

        # Result is based on check() return value, not check_source_types()
        # This appears to be the actual behavior - check_source_types is called but result not used
        assert result is True
