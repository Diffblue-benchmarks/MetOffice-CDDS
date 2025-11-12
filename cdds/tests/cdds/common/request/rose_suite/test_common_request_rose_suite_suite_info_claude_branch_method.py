"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteInfo.branch_method method.

This module tests the branch_method method which:
- Returns 'standard' if the experiment has a parent
- Returns 'no parent' if the experiment does not have a parent
- Depends on the has_parent() method which checks parent-experiment-id
"""

import pytest

from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, STANDARD, NO_PARENT


class TestRoseSuiteInfoBranchMethod:
    """Tests for the RoseSuiteInfo.branch_method method."""

    def test_branch_method_returns_standard_with_valid_parent(self):
        """Test that branch_method returns 'standard' when parent experiment is defined."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.branch_method()

        assert result == STANDARD
        assert result == 'standard'

    def test_branch_method_returns_no_parent_when_no_parent_key(self):
        """Test that branch_method returns 'no parent' when parent-experiment-id key is missing."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'mip-era': 'CMIP6'
        })

        result = rose_suite_info.branch_method()

        assert result == NO_PARENT
        assert result == 'no parent'

    def test_branch_method_returns_no_parent_with_no_parent_value(self):
        """Test that branch_method returns 'no parent' when parent-experiment-id is 'no parent'."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'no parent'
        })

        result = rose_suite_info.branch_method()

        assert result == NO_PARENT
        assert result == 'no parent'

    def test_branch_method_returns_no_parent_with_empty_string(self):
        """Test that branch_method returns 'no parent' when parent-experiment-id is empty string."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': ''
        })

        result = rose_suite_info.branch_method()

        assert result == NO_PARENT

    def test_branch_method_returns_no_parent_with_none_string(self):
        """Test that branch_method returns 'no parent' when parent-experiment-id is 'None' string."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'None'
        })

        result = rose_suite_info.branch_method()

        assert result == NO_PARENT

    def test_branch_method_returns_no_parent_with_none_value(self):
        """Test that branch_method returns 'no parent' when parent-experiment-id is None."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': None
        })

        result = rose_suite_info.branch_method()

        assert result == NO_PARENT

    def test_branch_method_with_historical_experiment(self):
        """Test branch_method with historical experiment (has parent)."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.branch_method()

        assert result == STANDARD

    def test_branch_method_with_picontrol_experiment(self):
        """Test branch_method with piControl experiment (no parent)."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'parent-experiment-id': 'no parent'
        })

        result = rose_suite_info.branch_method()

        assert result == NO_PARENT

    def test_branch_method_returns_string(self):
        """Test that branch_method always returns a string."""
        # Test with parent
        rose_suite_info1 = RoseSuiteInfo(data={'parent-experiment-id': 'piControl'})
        result1 = rose_suite_info1.branch_method()
        assert isinstance(result1, str)

        # Test without parent
        rose_suite_info2 = RoseSuiteInfo(data={})
        result2 = rose_suite_info2.branch_method()
        assert isinstance(result2, str)

    def test_branch_method_with_empty_data(self):
        """Test branch_method with completely empty data dictionary."""
        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.branch_method()

        assert result == NO_PARENT

    def test_branch_method_with_different_parent_names(self):
        """Test branch_method with various valid parent experiment names."""
        parent_names = [
            'piControl',
            'historical',
            'abrupt-4xCO2',
            'ssp585',
            'experiment123',
            'my-parent-exp'
        ]

        for parent_name in parent_names:
            rose_suite_info = RoseSuiteInfo(data={
                'parent-experiment-id': parent_name
            })

            result = rose_suite_info.branch_method()

            assert result == STANDARD, f"Failed for parent: {parent_name}"

    def test_branch_method_consistency_multiple_calls(self):
        """Test that calling branch_method multiple times returns same result."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'piControl'
        })

        result1 = rose_suite_info.branch_method()
        result2 = rose_suite_info.branch_method()
        result3 = rose_suite_info.branch_method()

        assert result1 == result2 == result3 == STANDARD

    def test_branch_method_case_sensitive_key(self):
        """Test that parent-experiment-id key is case-sensitive."""
        rose_suite_info = RoseSuiteInfo(data={
            'Parent-Experiment-Id': 'piControl',  # Wrong case
            'PARENT-EXPERIMENT-ID': 'piControl'   # Wrong case
        })

        result = rose_suite_info.branch_method()

        # Should return NO_PARENT because exact key 'parent-experiment-id' is missing
        assert result == NO_PARENT

    def test_branch_method_case_sensitive_no_parent_value(self):
        """Test that 'no parent' value is case-sensitive."""
        # Values are case-sensitive - 'No Parent' should be treated as a valid parent
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'No Parent'  # Different case
        })

        result = rose_suite_info.branch_method()

        # 'No Parent' (capital letters) is not in the list ['no parent', '', 'None', None]
        # So it should be treated as a valid parent name
        assert result == STANDARD

    def test_branch_method_with_whitespace_parent(self):
        """Test branch_method with whitespace-only parent name."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': '   '  # Whitespace only
        })

        result = rose_suite_info.branch_method()

        # Whitespace is not in the exclusion list, so it's a valid parent
        assert result == STANDARD

    def test_branch_method_with_numeric_parent(self):
        """Test branch_method with numeric parent experiment id."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': '12345'
        })

        result = rose_suite_info.branch_method()

        assert result == STANDARD

    def test_branch_method_with_special_characters_in_parent(self):
        """Test branch_method with special characters in parent name."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'parent-exp_123.v2'
        })

        result = rose_suite_info.branch_method()

        assert result == STANDARD

    def test_branch_method_with_other_data_keys(self):
        """Test branch_method with various other keys but no parent-experiment-id."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'mip-era': 'CMIP6'
        })

        result = rose_suite_info.branch_method()

        assert result == NO_PARENT

    def test_branch_method_only_depends_on_parent_experiment_id(self):
        """Test that branch_method only depends on parent-experiment-id."""
        # Even with branch-date and other branch-related fields,
        # it should only check parent-experiment-id
        rose_suite_info = RoseSuiteInfo(data={
            'branch-date': '1850-01-01',
            'branch-method': 'some-method',  # This shouldn't affect the result
            'start-date': '1850-01-01'
        })

        result = rose_suite_info.branch_method()

        # No parent-experiment-id, so should return NO_PARENT
        assert result == NO_PARENT

    def test_branch_method_with_parent_and_other_fields(self):
        """Test branch_method with parent and other related fields."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'piControl',
            'branch-date': '1850-01-01',
            'start-date': '1850-01-01',
            'experiment-id': 'historical'
        })

        result = rose_suite_info.branch_method()

        assert result == STANDARD

    def test_branch_method_matches_constants(self):
        """Test that return values match the module constants."""
        # With parent
        rose_suite_info1 = RoseSuiteInfo(data={'parent-experiment-id': 'piControl'})
        result1 = rose_suite_info1.branch_method()
        assert result1 is STANDARD  # Using 'is' to check it's the exact constant

        # Without parent
        rose_suite_info2 = RoseSuiteInfo(data={})
        result2 = rose_suite_info2.branch_method()
        assert result2 is NO_PARENT  # Using 'is' to check it's the exact constant
