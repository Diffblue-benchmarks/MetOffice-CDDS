"""
Tests for cdds.common.request.rose_suite.checks module.

This module tests the following classes and their methods:
- RoseSuiteChecks: __init__, check_source_types, check, _run_check, _get_checks
- ChecksFactory: year_check, exactly_one_year_after_check, parent_check,
                 all_values_allowed_check, value_allowed_check, mip_allowed_check,
                 source_types_check, _make_result
- Messages: All message generation methods
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from logging import DEBUG, CRITICAL

from cdds.common.request.rose_suite.checks import (
    RoseSuiteChecks,
    ChecksFactory,
    Messages,
    ROSE_SUITE_EXPERIMENT_ID,
    ROSE_SUITE_SOURCE_TYPE
)
from cdds.common.validation import BaseCheckResult


# ============================================================================
# Tests for Messages class
# ============================================================================

class TestMessages:
    """Tests for the Messages class."""

    def test_source_types_failed(self):
        """Test source_types_failed message generation."""
        allowed_types = ['AOGCM', 'AGCM']
        result = Messages.source_types_failed(allowed_types)
        assert result == 'Not all source types are allowed. Only allow: AOGCM, AGCM'

    def test_source_types_failed_single_type(self):
        """Test source_types_failed with single type."""
        allowed_types = ['AOGCM']
        result = Messages.source_types_failed(allowed_types)
        assert result == 'Not all source types are allowed. Only allow: AOGCM'

    def test_source_types_passed(self):
        """Test source_types_passed message generation."""
        result = Messages.source_types_passed()
        assert result == 'All source types are allowed and supported'

    def test_value_allowed_failed(self):
        """Test value_allowed_failed message generation."""
        result = Messages.value_allowed_failed('invalid_value', ['val1', 'val2'])
        assert result == 'Value "invalid_value" must be in "[val1, val2]"'

    def test_value_allowed_passed(self):
        """Test value_allowed_passed message generation."""
        result = Messages.value_allowed_passed()
        assert result == 'Value is valid'

    def test_mip_allowed_failed(self):
        """Test mip_allowed_failed message generation."""
        result = Messages.mip_allowed_failed('CMIP5', 'CMIP6')
        assert result == 'Value CMIP5 does not match activity-id from CV. Expected CMIP6'

    def test_mip_allowed_passed(self):
        """Test mip_allowed_passed message generation."""
        result = Messages.mip_allowed_passed()
        assert result == 'MIP is valid'

    def test_all_values_in_failed(self):
        """Test all_values_in_failed message generation."""
        result = Messages.all_values_in_failed('val1,val2,val3', ['val1', 'val2'])
        assert result == 'All values in "[val1, val2]" must also be in "val1,val2,val3"'

    def test_all_values_in_passed(self):
        """Test all_values_in_passed message generation."""
        result = Messages.all_values_in_passed()
        assert result == 'Values are all valid'

    def test_parent_failed(self):
        """Test parent_failed message generation."""
        result = Messages.parent_failed('parent1', 'parent2')
        assert result == 'Parent parent1 is not valid for this experiment. Expect: parent2'

    def test_parent_passed(self):
        """Test parent_passed message generation."""
        result = Messages.parent_passed()
        assert result == 'Parent is set correctly.'

    def test_one_year_after_failed(self):
        """Test one_year_after_failed message generation."""
        result = Messages.one_year_after_failed('2020-01-01', '2019-01-01')
        assert result == 'Year of 2020-01-01 must be exactly one year after 2019-01-01'

    def test_one_year_after_passed(self):
        """Test one_year_after_passed message generation."""
        result = Messages.one_year_after_passed('2020-01-01')
        assert result == 'Year of date 2020-01-01 is valid.'

    def test_year_failed(self):
        """Test year_failed message generation."""
        result = Messages.year_failed('2020-01-01', '2019')
        assert result == 'Year of date 2020-01-01 must be equal to 2019.'

    def test_year_passed(self):
        """Test year_passed message generation."""
        result = Messages.year_passed('2020-01-01')
        assert result == 'Year of date 2020-01-01 is valid.'


# ============================================================================
# Tests for ChecksFactory class
# ============================================================================

class TestChecksFactoryMakeResult:
    """Tests for the _make_result static method."""

    def test_make_result_passed(self):
        """Test _make_result when check passes."""
        result = ChecksFactory._make_result(True, 'success', 'failure')
        assert isinstance(result, BaseCheckResult)
        assert result.passed is True
        assert result.message == 'success'
        assert result.level == DEBUG

    def test_make_result_failed(self):
        """Test _make_result when check fails."""
        result = ChecksFactory._make_result(False, 'success', 'failure')
        assert isinstance(result, BaseCheckResult)
        assert result.passed is False
        assert result.message == 'failure'
        assert result.level == CRITICAL


class TestChecksFactoryYearCheck:
    """Tests for the year_check factory method."""

    def test_year_check_matching_year(self):
        """Test year_check when year matches."""
        check = ChecksFactory.year_check()
        result = check('2020-01-01', '2020')
        assert result.passed is True
        assert '2020-01-01' in result.message
        assert 'valid' in result.message

    def test_year_check_non_matching_year(self):
        """Test year_check when year does not match."""
        check = ChecksFactory.year_check()
        result = check('2020-01-01', '2019')
        assert result.passed is False
        assert '2020-01-01' in result.message
        assert '2019' in result.message

    def test_year_check_empty_date(self):
        """Test year_check with empty date string."""
        check = ChecksFactory.year_check()
        result = check('', '2020')
        assert result.passed is True

    def test_year_check_empty_year(self):
        """Test year_check with empty year string."""
        check = ChecksFactory.year_check()
        result = check('2020-01-01', '')
        assert result.passed is True

    def test_year_check_both_empty(self):
        """Test year_check with both strings empty."""
        check = ChecksFactory.year_check()
        result = check('', '')
        assert result.passed is True

    def test_year_check_different_month(self):
        """Test year_check with different months but same year."""
        check = ChecksFactory.year_check()
        result = check('2020-06-15', '2020')
        assert result.passed is True

    def test_year_check_different_day(self):
        """Test year_check with different days but same year."""
        check = ChecksFactory.year_check()
        result = check('2020-12-31', '2020')
        assert result.passed is True


class TestChecksFactoryExactlyOneYearAfterCheck:
    """Tests for the exactly_one_year_after_check factory method."""

    def test_one_year_after_valid(self):
        """Test when year is exactly one year after reference."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('2021-01-01', '2020')
        assert result.passed is True
        assert '2021-01-01' in result.message
        assert 'valid' in result.message

    def test_one_year_after_invalid(self):
        """Test when year is not one year after reference."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('2022-01-01', '2020')
        assert result.passed is False

    def test_one_year_after_empty_year_to_check(self):
        """Test with empty year_to_check."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('', '2020')
        assert result.passed is True

    def test_one_year_after_empty_reference_year(self):
        """Test with empty reference_year."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('2021-01-01', '')
        assert result.passed is True

    def test_one_year_after_present_in_reference(self):
        """Test with 'present' in reference year."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('2021-01-01', 'present')
        assert result.passed is True

    def test_one_year_after_present_prefix_in_reference(self):
        """Test with 'present' as part of reference year string."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('2021-01-01', 'present-day')
        assert result.passed is True

    def test_one_year_after_same_year(self):
        """Test when years are the same (should fail)."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('2020-01-01', '2020')
        assert result.passed is False

    def test_one_year_after_two_years_difference(self):
        """Test when difference is two years (should fail)."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('2022-06-01', '2020')
        assert result.passed is False

    def test_one_year_after_with_different_months(self):
        """Test with different months but correct year difference."""
        check = ChecksFactory.exactly_one_year_after_check()
        result = check('2021-12-31', '2020')
        assert result.passed is True


class TestChecksFactoryParentCheck:
    """Tests for the parent_check factory method."""

    def test_parent_check_matching(self):
        """Test parent_check when parents match."""
        check = ChecksFactory.parent_check()
        result = check('parent1', ['parent1'])
        assert result.passed is True
        assert 'correctly' in result.message

    def test_parent_check_not_matching(self):
        """Test parent_check when parents don't match."""
        check = ChecksFactory.parent_check()
        result = check('parent1', ['parent2'])
        assert result.passed is False
        assert 'parent1' in result.message
        assert 'parent2' in result.message

    def test_parent_check_none_normalized_to_no_parent(self):
        """Test parent_check with 'None' string normalized to 'no parent'."""
        check = ChecksFactory.parent_check()
        result = check('None', ['no parent'])
        assert result.passed is True

    def test_parent_check_none_string_mismatch(self):
        """Test parent_check with 'None' string not matching."""
        check = ChecksFactory.parent_check()
        result = check('None', ['some_parent'])
        assert result.passed is False

    def test_parent_check_regular_parent_match(self):
        """Test parent_check with regular parent name match."""
        check = ChecksFactory.parent_check()
        result = check('piControl', ['piControl'])
        assert result.passed is True

    def test_parent_check_no_parent_match(self):
        """Test parent_check with 'no parent' string match."""
        check = ChecksFactory.parent_check()
        result = check('no parent', ['no parent'])
        assert result.passed is True


class TestChecksFactoryAllValuesAllowedCheck:
    """Tests for the all_values_allowed_check factory method."""

    def test_all_values_allowed_all_present(self):
        """Test when all allowed values are present in the string."""
        check = ChecksFactory.all_values_allowed_check()
        result = check('val1,val2,val3', ['val1', 'val2'])
        assert result.passed is True
        assert 'valid' in result.message

    def test_all_values_allowed_missing_value(self):
        """Test when not all allowed values are present."""
        check = ChecksFactory.all_values_allowed_check()
        result = check('val1,val3', ['val1', 'val2'])
        assert result.passed is False

    def test_all_values_allowed_exact_match(self):
        """Test when values match exactly."""
        check = ChecksFactory.all_values_allowed_check()
        result = check('val1,val2', ['val1', 'val2'])
        assert result.passed is True

    def test_all_values_allowed_single_value(self):
        """Test with single value."""
        check = ChecksFactory.all_values_allowed_check()
        result = check('val1', ['val1'])
        assert result.passed is True

    def test_all_values_allowed_empty_allowed_list(self):
        """Test with empty allowed values list."""
        check = ChecksFactory.all_values_allowed_check()
        result = check('val1,val2', [])
        assert result.passed is True  # All elements in empty list are in the string

    def test_all_values_allowed_extra_values_in_string(self):
        """Test with extra values in string beyond allowed values."""
        check = ChecksFactory.all_values_allowed_check()
        result = check('val1,val2,val3,val4', ['val1', 'val2'])
        assert result.passed is True  # Only checks that allowed values are present


class TestChecksFactoryValueAllowedCheck:
    """Tests for the value_allowed_check factory method."""

    def test_value_allowed_in_list(self):
        """Test when value is in allowed list."""
        check = ChecksFactory.value_allowed_check()
        result = check('val1', ['val1', 'val2', 'val3'])
        assert result.passed is True
        assert 'valid' in result.message

    def test_value_allowed_not_in_list(self):
        """Test when value is not in allowed list."""
        check = ChecksFactory.value_allowed_check()
        result = check('val4', ['val1', 'val2', 'val3'])
        assert result.passed is False
        assert 'val4' in result.message

    def test_value_allowed_single_item_list(self):
        """Test with single item in allowed list."""
        check = ChecksFactory.value_allowed_check()
        result = check('val1', ['val1'])
        assert result.passed is True

    def test_value_allowed_empty_list(self):
        """Test with empty allowed list."""
        check = ChecksFactory.value_allowed_check()
        result = check('val1', [])
        assert result.passed is False

    def test_value_allowed_case_sensitive(self):
        """Test that check is case-sensitive."""
        check = ChecksFactory.value_allowed_check()
        result = check('Val1', ['val1', 'val2'])
        assert result.passed is False


class TestChecksFactoryMipAllowedCheck:
    """Tests for the mip_allowed_check factory method."""

    def test_mip_allowed_value_in_allowed_value(self):
        """Test when MIP value is in allowed value string."""
        check = ChecksFactory.mip_allowed_check()
        result = check('CMIP', 'CMIP')
        assert result.passed is True
        assert 'valid' in result.message

    def test_mip_allowed_substring_match(self):
        """Test MIP check with substring match."""
        check = ChecksFactory.mip_allowed_check()
        result = check('CMIP', 'CMIP6')
        assert result.passed is True  # Uses 'in' operator

    def test_mip_allowed_not_in_allowed_value(self):
        """Test when MIP value is not in allowed value."""
        check = ChecksFactory.mip_allowed_check()
        result = check('ScenarioMIP', 'CMIP')
        assert result.passed is False
        assert 'ScenarioMIP' in result.message
        assert 'CMIP' in result.message

    def test_mip_allowed_empty_value(self):
        """Test with empty value (empty string is in any string)."""
        check = ChecksFactory.mip_allowed_check()
        result = check('', 'CMIP')
        # Note: '' in 'CMIP' evaluates to True in Python
        assert result.passed is True

    def test_mip_allowed_empty_allowed_value(self):
        """Test with empty allowed value."""
        check = ChecksFactory.mip_allowed_check()
        result = check('CMIP', '')
        assert result.passed is False


class TestChecksFactorySourceTypesCheck:
    """Tests for the source_types_check factory method."""

    def test_source_types_all_allowed(self):
        """Test when all source types are allowed."""
        check = ChecksFactory.source_types_check()
        result = check(['AOGCM', 'AGCM'], ['AOGCM', 'AGCM', 'OGCM'])
        assert result.passed is True
        assert 'allowed and supported' in result.message

    def test_source_types_some_not_allowed(self):
        """Test when some source types are not allowed."""
        check = ChecksFactory.source_types_check()
        result = check(['AOGCM', 'INVALID'], ['AOGCM', 'AGCM'])
        assert result.passed is False
        assert 'Not all source types are allowed' in result.message

    def test_source_types_single_type_allowed(self):
        """Test with single allowed source type."""
        check = ChecksFactory.source_types_check()
        result = check(['AOGCM'], ['AOGCM', 'AGCM'])
        assert result.passed is True

    def test_source_types_single_type_not_allowed(self):
        """Test with single not allowed source type."""
        check = ChecksFactory.source_types_check()
        result = check(['INVALID'], ['AOGCM', 'AGCM'])
        assert result.passed is False

    def test_source_types_empty_source_types(self):
        """Test with empty source types list."""
        check = ChecksFactory.source_types_check()
        result = check([], ['AOGCM', 'AGCM'])
        assert result.passed is True  # All items in empty list are allowed

    def test_source_types_empty_allowed_types(self):
        """Test with empty allowed types list."""
        check = ChecksFactory.source_types_check()
        result = check(['AOGCM'], [])
        assert result.passed is False


# ============================================================================
# Tests for RoseSuiteChecks class
# ============================================================================

class TestRoseSuiteChecksInit:
    """Tests for RoseSuiteChecks __init__ method."""

    def test_init_basic(self):
        """Test basic initialization of RoseSuiteChecks."""
        rose_suite = Mock()
        rose_suite.data = {'experiment-id': 'piControl'}

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {'start_year': '2000'}

        checks = RoseSuiteChecks(rose_suite, cv_config)

        assert checks._rose_suite == rose_suite
        assert checks._cv_config == cv_config
        assert checks._experiment_id == 'piControl'
        assert checks._cv_experiment == {'start_year': '2000'}
        cv_config.experiment_cv.assert_called_once_with('piControl')

    def test_init_stores_correct_attributes(self):
        """Test that __init__ stores all attributes correctly."""
        rose_suite = Mock()
        rose_suite.data = {'experiment-id': 'historical'}

        cv_config = Mock()
        experiment_data = {
            'start_year': '1850',
            'end_year': '2014',
            'parent_experiment_id': ['piControl']
        }
        cv_config.experiment_cv.return_value = experiment_data

        checks = RoseSuiteChecks(rose_suite, cv_config)

        assert checks._experiment_id == 'historical'
        assert checks._cv_experiment == experiment_data


class TestRoseSuiteChecksGetChecks:
    """Tests for RoseSuiteChecks _get_checks static method."""

    def test_get_checks_returns_dict(self):
        """Test that _get_checks returns a dictionary."""
        checks_dict = RoseSuiteChecks._get_checks()
        assert isinstance(checks_dict, dict)

    def test_get_checks_contains_expected_keys(self):
        """Test that _get_checks contains all expected keys."""
        checks_dict = RoseSuiteChecks._get_checks()
        expected_keys = [
            'MIP',
            'start-date',
            'end-date',
            'parent-experiment-mip',
            'parent-experiment-id',
            'source-type',
            'sub-experiment-id'
        ]
        for key in expected_keys:
            assert key in checks_dict

    def test_get_checks_all_values_are_callable(self):
        """Test that all values in checks dict are callable."""
        checks_dict = RoseSuiteChecks._get_checks()
        for check_func in checks_dict.values():
            assert callable(check_func)


class TestRoseSuiteChecksCheckSourceTypes:
    """Tests for RoseSuiteChecks check_source_types method."""

    def test_check_source_types_all_allowed(self):
        """Test check_source_types when all types are allowed."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'source-type': 'AOGCM,AGCM'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {}
        cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM', 'OGCM']

        checks = RoseSuiteChecks(rose_suite, cv_config)
        result = checks.check_source_types()

        assert isinstance(result, BaseCheckResult)
        assert result.passed is True
        cv_config.allowed_source_types.assert_called_once_with('piControl')

    def test_check_source_types_some_not_allowed(self):
        """Test check_source_types when some types are not allowed."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'source-type': 'AOGCM,INVALID'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {}
        cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM']

        checks = RoseSuiteChecks(rose_suite, cv_config)
        result = checks.check_source_types()

        assert isinstance(result, BaseCheckResult)
        assert result.passed is False

    def test_check_source_types_single_type(self):
        """Test check_source_types with single source type."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {}
        cv_config.allowed_source_types.return_value = ['AOGCM']

        checks = RoseSuiteChecks(rose_suite, cv_config)
        result = checks.check_source_types()

        assert result.passed is True


class TestRoseSuiteChecksRunCheck:
    """Tests for RoseSuiteChecks _run_check method."""

    def test_run_check_calls_check_function(self):
        """Test that _run_check calls the check function with correct arguments."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'MIP': 'CMIP',
            'start-date': '2000-01-01'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {'activity_id': 'CMIP', 'start_year': '2000'}

        checks = RoseSuiteChecks(rose_suite, cv_config)

        # Create a mock check function
        mock_check = Mock(return_value=BaseCheckResult(True, 'success'))

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger') as mock_logger:
            logger = Mock()
            mock_logger.return_value = logger

            result = checks._run_check('start-date', 'start_year', mock_check)

            mock_check.assert_called_once_with('2000-01-01', '2000')
            assert result.passed is True
            assert result.message == 'success'
            logger.log.assert_called_once()

    def test_run_check_logs_message(self):
        """Test that _run_check logs the result message."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'test-key': 'test-value'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {'cv-key': 'cv-value'}

        checks = RoseSuiteChecks(rose_suite, cv_config)

        mock_check = Mock(return_value=BaseCheckResult(False, 'failed check'))

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger') as mock_logger:
            logger = Mock()
            mock_logger.return_value = logger

            result = checks._run_check('test-key', 'cv-key', mock_check)

            # Check that log was called with correct level and formatted message
            logger.log.assert_called_once()
            log_call_args = logger.log.call_args[0]
            assert log_call_args[0] == CRITICAL  # Failed check should log at CRITICAL
            assert 'test-key' in log_call_args[1]
            assert 'failed check' in log_call_args[1]

    def test_run_check_with_passed_result_logs_debug(self):
        """Test that _run_check logs at DEBUG level for passed checks."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'test-key': 'test-value'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {'cv-key': 'cv-value'}

        checks = RoseSuiteChecks(rose_suite, cv_config)

        mock_check = Mock(return_value=BaseCheckResult(True, 'passed check'))

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger') as mock_logger:
            logger = Mock()
            mock_logger.return_value = logger

            result = checks._run_check('test-key', 'cv-key', mock_check)

            logger.log.assert_called_once()
            log_call_args = logger.log.call_args[0]
            assert log_call_args[0] == DEBUG  # Passed check should log at DEBUG


class TestRoseSuiteChecksCheck:
    """Tests for RoseSuiteChecks check method."""

    def test_check_single_key(self):
        """Test check method with single key."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'MIP': 'CMIP'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {'activity_id': 'CMIP'}

        checks = RoseSuiteChecks(rose_suite, cv_config)

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger'):
            results = checks.check({'MIP': 'activity_id'})

        assert len(results) == 1
        assert isinstance(results[0], BaseCheckResult)
        assert results[0].passed is True

    def test_check_multiple_keys(self):
        """Test check method with multiple keys."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'MIP': 'CMIP',
            'start-date': '2000-01-01',
            'source-type': 'AOGCM,AGCM'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {
            'activity_id': 'CMIP',
            'start_year': '2000',
            'required_model_components': ['AOGCM', 'AGCM']
        }

        checks = RoseSuiteChecks(rose_suite, cv_config)

        keys_to_check = {
            'MIP': 'activity_id',
            'start-date': 'start_year',
            'source-type': 'required_model_components'
        }

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger'):
            results = checks.check(keys_to_check)

        assert len(results) == 3
        assert all(isinstance(r, BaseCheckResult) for r in results)

    def test_check_empty_keys(self):
        """Test check method with empty keys dictionary."""
        rose_suite = Mock()
        rose_suite.data = {'experiment-id': 'piControl'}

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {}

        checks = RoseSuiteChecks(rose_suite, cv_config)

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger'):
            results = checks.check({})

        assert len(results) == 0

    def test_check_with_parent_checks(self):
        """Test check method with parent checks."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'historical',
            'parent-experiment-id': 'piControl',
            'parent-experiment-mip': 'CMIP'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {
            'parent_experiment_id': ['piControl'],
            'parent_mip_era': ['CMIP']
        }

        checks = RoseSuiteChecks(rose_suite, cv_config)

        keys_to_check = {
            'parent-experiment-id': 'parent_experiment_id',
            'parent-experiment-mip': 'parent_mip_era'
        }

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger'):
            results = checks.check(keys_to_check)

        assert len(results) == 2
        assert all(r.passed for r in results)

    def test_check_with_year_checks(self):
        """Test check method with year-related checks."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '1851-01-01'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {
            'start_year': '1850',
            'end_year': '1850'
        }

        checks = RoseSuiteChecks(rose_suite, cv_config)

        keys_to_check = {
            'start-date': 'start_year',
            'end-date': 'end_year'
        }

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger'):
            results = checks.check(keys_to_check)

        assert len(results) == 2
        # start-date should pass (year 1850 matches)
        # end-date check uses exactly_one_year_after_check, expects year to be one after reference


# ============================================================================
# Integration tests
# ============================================================================

class TestChecksIntegration:
    """Integration tests checking the interaction between classes."""

    def test_complete_check_workflow(self):
        """Test a complete check workflow from RoseSuiteChecks to result."""
        rose_suite = Mock()
        rose_suite.data = {
            'experiment-id': 'piControl',
            'MIP': 'CMIP',
            'start-date': '2000-01-01',
            'end-date': '2001-01-01',
            'source-type': 'AOGCM',
            'parent-experiment-id': 'None',
            'parent-experiment-mip': 'CMIP',
            'sub-experiment-id': 'none'
        }

        cv_config = Mock()
        cv_config.experiment_cv.return_value = {
            'activity_id': 'CMIP',
            'start_year': '2000',
            'end_year': '2000',
            'parent_experiment_id': ['no parent'],
            'parent_mip_era': ['CMIP'],
            'required_model_components': ['AOGCM'],
            'sub_experiment_id': ['none']
        }
        cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM']

        checks = RoseSuiteChecks(rose_suite, cv_config)

        # Test source types check
        source_result = checks.check_source_types()
        assert source_result.passed is True

        # Test multiple checks
        keys_to_check = {
            'MIP': 'activity_id',
            'start-date': 'start_year',
            'end-date': 'end_year',
            'parent-experiment-id': 'parent_experiment_id',
            'parent-experiment-mip': 'parent_mip_era'
        }

        with patch('cdds.common.request.rose_suite.checks.logging.getLogger'):
            results = checks.check(keys_to_check)

        assert len(results) == 5
        # Most should pass except end-date (needs to be one year after start_year)
        assert results[0].passed is True  # MIP
        assert results[1].passed is True  # start-date
        assert results[3].passed is True  # parent-experiment-id
        assert results[4].passed is True  # parent-experiment-mip

    def test_all_check_types_available(self):
        """Test that all check types can be retrieved and are callable."""
        checks_dict = RoseSuiteChecks._get_checks()

        # Verify we can call each check type
        year_check = ChecksFactory.year_check()
        assert callable(year_check)
        result = year_check('2020-01-01', '2020')
        assert result.passed is True

        one_year_check = ChecksFactory.exactly_one_year_after_check()
        assert callable(one_year_check)
        result = one_year_check('2021-01-01', '2020')
        assert result.passed is True

        parent_check = ChecksFactory.parent_check()
        assert callable(parent_check)
        result = parent_check('parent1', ['parent1'])
        assert result.passed is True

        all_values_check = ChecksFactory.all_values_allowed_check()
        assert callable(all_values_check)
        result = all_values_check('val1,val2', ['val1'])
        assert result.passed is True

        value_check = ChecksFactory.value_allowed_check()
        assert callable(value_check)
        result = value_check('val1', ['val1', 'val2'])
        assert result.passed is True

        mip_check = ChecksFactory.mip_allowed_check()
        assert callable(mip_check)
        result = mip_check('CMIP', 'CMIP6')
        assert result.passed is True

        source_types_check = ChecksFactory.source_types_check()
        assert callable(source_types_check)
        result = source_types_check(['AOGCM'], ['AOGCM', 'AGCM'])
        assert result.passed is True
