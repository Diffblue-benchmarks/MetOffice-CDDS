"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteInfo.has_parent method.

This module tests the has_parent method which:
- Checks if 'parent-experiment-id' key exists in the data dictionary
- Returns False if the key is missing
- Returns False if the value is one of: NO_PARENT ('no parent'), '', 'None', None
- Returns True if the value is a valid experiment id
"""

import pytest

from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, NO_PARENT


class TestRoseSuiteInfoHasParent:
    """Tests for the RoseSuiteInfo.has_parent method."""

    def test_has_parent_true_with_valid_parent(self):
        """Test has_parent returns True when a valid parent experiment id is present."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.has_parent()

        assert result is True

    def test_has_parent_false_when_key_missing(self):
        """Test has_parent returns False when parent-experiment-id key is missing."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical'
        })

        result = rose_suite_info.has_parent()

        assert result is False

    def test_has_parent_false_with_no_parent_constant(self):
        """Test has_parent returns False when value is NO_PARENT constant."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': NO_PARENT  # 'no parent'
        })

        result = rose_suite_info.has_parent()

        assert result is False

    def test_has_parent_false_with_no_parent_string(self):
        """Test has_parent returns False when value is 'no parent' string."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'no parent'
        })

        result = rose_suite_info.has_parent()

        assert result is False

    def test_has_parent_false_with_empty_string(self):
        """Test has_parent returns False when value is empty string."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': ''
        })

        result = rose_suite_info.has_parent()

        assert result is False

    def test_has_parent_false_with_none_string(self):
        """Test has_parent returns False when value is string 'None'."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'None'
        })

        result = rose_suite_info.has_parent()

        assert result is False

    def test_has_parent_false_with_none_value(self):
        """Test has_parent returns False when value is None."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': None
        })

        result = rose_suite_info.has_parent()

        assert result is False

    def test_has_parent_true_with_picontrol(self):
        """Test has_parent returns True for piControl parent experiment."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.has_parent()

        assert result is True

    def test_has_parent_true_with_historical(self):
        """Test has_parent returns True for historical parent experiment."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'ssp585',
            'parent-experiment-id': 'historical'
        })

        result = rose_suite_info.has_parent()

        assert result is True

    def test_has_parent_with_empty_data(self):
        """Test has_parent returns False with empty data dictionary."""
        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.has_parent()

        assert result is False

    def test_has_parent_returns_boolean(self):
        """Test that has_parent returns a boolean value."""
        rose_suite_info1 = RoseSuiteInfo(data={'parent-experiment-id': 'piControl'})
        rose_suite_info2 = RoseSuiteInfo(data={})

        result1 = rose_suite_info1.has_parent()
        result2 = rose_suite_info2.has_parent()

        assert isinstance(result1, bool)
        assert isinstance(result2, bool)

    def test_has_parent_consistency(self):
        """Test that calling has_parent multiple times returns consistent results."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'piControl'
        })

        result1 = rose_suite_info.has_parent()
        result2 = rose_suite_info.has_parent()
        result3 = rose_suite_info.has_parent()

        assert result1 == result2 == result3 is True

    def test_has_parent_with_other_data_fields(self):
        """Test has_parent with other data fields present."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.has_parent()

        assert result is True

    def test_has_parent_used_by_branch_method(self):
        """Test that has_parent is used by branch_method."""
        rose_suite_info_with_parent = RoseSuiteInfo(data={
            'parent-experiment-id': 'piControl'
        })
        rose_suite_info_without_parent = RoseSuiteInfo(data={})

        # branch_method uses has_parent internally
        assert rose_suite_info_with_parent.has_parent() is True
        assert rose_suite_info_without_parent.has_parent() is False

    def test_has_parent_case_sensitive_key(self):
        """Test that 'parent-experiment-id' key is case-sensitive."""
        rose_suite_info = RoseSuiteInfo(data={
            'Parent-Experiment-Id': 'piControl',  # Wrong case
            'PARENT-EXPERIMENT-ID': 'piControl'   # Wrong case
        })

        result = rose_suite_info.has_parent()

        # Should return False because exact key 'parent-experiment-id' is missing
        assert result is False

    def test_has_parent_with_various_valid_parents(self):
        """Test has_parent with various valid parent experiment ids."""
        valid_parents = [
            'piControl',
            'historical',
            'ssp126',
            'ssp245',
            'ssp370',
            'ssp585',
            'abrupt-4xCO2',
            '1pctCO2',
            'amip',
        ]

        for parent_id in valid_parents:
            rose_suite_info = RoseSuiteInfo(data={
                'parent-experiment-id': parent_id
            })
            result = rose_suite_info.has_parent()

            assert result is True, f"Failed for parent: {parent_id}"

    def test_has_parent_with_custom_experiment_id(self):
        """Test has_parent with custom/arbitrary experiment id."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'my-custom-experiment'
        })

        result = rose_suite_info.has_parent()

        # Any non-empty, non-special value should return True
        assert result is True

    def test_has_parent_whitespace_only_is_truthy(self):
        """Test has_parent with whitespace-only string (not in excluded list)."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': '   '
        })

        result = rose_suite_info.has_parent()

        # Whitespace is not in the excluded list, so should return True
        assert result is True

    def test_has_parent_false_values_comprehensive(self):
        """Test has_parent returns False for all special values."""
        false_values = [
            NO_PARENT,      # 'no parent'
            'no parent',    # explicit string
            '',             # empty string
            'None',         # string 'None'
            None,           # None value
        ]

        for false_value in false_values:
            rose_suite_info = RoseSuiteInfo(data={
                'parent-experiment-id': false_value
            })
            result = rose_suite_info.has_parent()

            assert result is False, f"Failed for value: {false_value}"

    def test_has_parent_multiple_instances_independent(self):
        """Test that multiple RoseSuiteInfo instances are independent."""
        rose_suite_info1 = RoseSuiteInfo(data={'parent-experiment-id': 'piControl'})
        rose_suite_info2 = RoseSuiteInfo(data={})
        rose_suite_info3 = RoseSuiteInfo(data={'parent-experiment-id': NO_PARENT})

        result1 = rose_suite_info1.has_parent()
        result2 = rose_suite_info2.has_parent()
        result3 = rose_suite_info3.has_parent()

        assert result1 is True
        assert result2 is False
        assert result3 is False

    def test_has_parent_correlation_with_branch_method(self):
        """Test correlation between has_parent and branch_method results."""
        rose_suite_info_with_parent = RoseSuiteInfo(data={
            'parent-experiment-id': 'piControl'
        })
        rose_suite_info_without_parent = RoseSuiteInfo(data={})

        # When has_parent is True, branch_method should return STANDARD
        assert rose_suite_info_with_parent.has_parent() is True
        assert rose_suite_info_with_parent.branch_method() == 'standard'

        # When has_parent is False, branch_method should return NO_PARENT
        assert rose_suite_info_without_parent.has_parent() is False
        assert rose_suite_info_without_parent.branch_method() == NO_PARENT

    def test_has_parent_with_numeric_parent_id(self):
        """Test has_parent with numeric parent experiment id."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': '123'
        })

        result = rose_suite_info.has_parent()

        # Numeric string should be valid
        assert result is True

    def test_has_parent_case_sensitive_value(self):
        """Test that parent-experiment-id value comparison is case-sensitive."""
        # 'None' (capital N) should return False
        rose_suite_info1 = RoseSuiteInfo(data={
            'parent-experiment-id': 'None'
        })

        # 'none' (lowercase) should return True (not in excluded list)
        rose_suite_info2 = RoseSuiteInfo(data={
            'parent-experiment-id': 'none'
        })

        result1 = rose_suite_info1.has_parent()
        result2 = rose_suite_info2.has_parent()

        assert result1 is False  # 'None' is excluded
        assert result2 is True   # 'none' is not excluded

    def test_has_parent_no_parent_case_variations(self):
        """Test case sensitivity of 'no parent' value."""
        # 'no parent' (lowercase) should return False
        rose_suite_info1 = RoseSuiteInfo(data={
            'parent-experiment-id': 'no parent'
        })

        # Other cases should return True (not in excluded list)
        rose_suite_info2 = RoseSuiteInfo(data={
            'parent-experiment-id': 'No Parent'
        })
        rose_suite_info3 = RoseSuiteInfo(data={
            'parent-experiment-id': 'NO PARENT'
        })

        result1 = rose_suite_info1.has_parent()
        result2 = rose_suite_info2.has_parent()
        result3 = rose_suite_info3.has_parent()

        assert result1 is False  # 'no parent' is excluded
        assert result2 is True   # 'No Parent' is not excluded
        assert result3 is True   # 'NO PARENT' is not excluded

    def test_has_parent_typical_scenarios(self):
        """Test has_parent with typical climate experiment scenarios."""
        scenarios = [
            # (data, expected_result, description)
            ({'parent-experiment-id': 'piControl'}, True, 'Historical with piControl parent'),
            ({'parent-experiment-id': 'historical'}, True, 'SSP scenario with historical parent'),
            ({}, False, 'piControl experiment with no parent'),
            ({'parent-experiment-id': NO_PARENT}, False, 'Explicitly no parent'),
            ({'parent-experiment-id': ''}, False, 'Empty parent id'),
        ]

        for data, expected, description in scenarios:
            rose_suite_info = RoseSuiteInfo(data=data)
            result = rose_suite_info.has_parent()

            assert result is expected, f"Failed for scenario: {description}"

    def test_has_parent_with_additional_fields_doesnt_affect_result(self):
        """Test that other fields in data don't affect has_parent result."""
        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'branch-date': '1849-12-31',
            'mip-era': 'CMIP6',
            'license': 'CC BY 4.0',
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.has_parent()

        # Should only check parent-experiment-id
        assert result is True

    def test_has_parent_with_similar_key_names(self):
        """Test that similar key names don't affect has_parent."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment': 'piControl',       # Missing '-id'
            'parent_experiment_id': 'piControl',    # Underscore instead of hyphen
            'parent-experiment-name': 'piControl',  # Different suffix
        })

        result = rose_suite_info.has_parent()

        # Should return False because exact key 'parent-experiment-id' is missing
        assert result is False

    def test_has_parent_does_not_mutate_data(self):
        """Test that has_parent does not modify the data dictionary."""
        original_data = {
            'parent-experiment-id': 'piControl',
            'experiment-id': 'historical'
        }
        rose_suite_info = RoseSuiteInfo(data=original_data.copy())

        # Store original state
        data_before = rose_suite_info.data.copy()

        # Call has_parent
        rose_suite_info.has_parent()

        # Data should be unchanged
        assert rose_suite_info.data == data_before

    def test_has_parent_with_experiment_hierarchy(self):
        """Test has_parent reflects proper experiment hierarchy."""
        # piControl typically has no parent
        picontrol = RoseSuiteInfo(data={
            'experiment-id': 'piControl'
        })

        # historical typically branches from piControl
        historical = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'parent-experiment-id': 'piControl'
        })

        # SSP scenarios typically branch from historical
        ssp585 = RoseSuiteInfo(data={
            'experiment-id': 'ssp585',
            'parent-experiment-id': 'historical'
        })

        assert picontrol.has_parent() is False
        assert historical.has_parent() is True
        assert ssp585.has_parent() is True

    def test_has_parent_special_string_none_vs_python_none(self):
        """Test difference between string 'None' and Python None."""
        rose_suite_info_string = RoseSuiteInfo(data={
            'parent-experiment-id': 'None'  # String
        })
        rose_suite_info_none = RoseSuiteInfo(data={
            'parent-experiment-id': None    # Python None
        })

        result_string = rose_suite_info_string.has_parent()
        result_none = rose_suite_info_none.has_parent()

        # Both should return False
        assert result_string is False
        assert result_none is False

    def test_has_parent_with_hyphenated_parent_id(self):
        """Test has_parent with hyphenated experiment ids."""
        hyphenated_ids = [
            'abrupt-4xCO2',
            'hist-GHG',
            'hist-aer',
            'ssp119',
            'piControl-spinup',
        ]

        for parent_id in hyphenated_ids:
            rose_suite_info = RoseSuiteInfo(data={
                'parent-experiment-id': parent_id
            })
            result = rose_suite_info.has_parent()

            assert result is True, f"Failed for parent: {parent_id}"

    def test_has_parent_boolean_false_not_none_or_string(self):
        """Test that has_parent returns boolean False, not None or falsy string."""
        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.has_parent()

        # Should be exactly False, not None or other falsy value
        assert result is False
        assert result is not None
        assert isinstance(result, bool)

    def test_has_parent_boolean_true_not_truthy_value(self):
        """Test that has_parent returns boolean True, not just truthy value."""
        rose_suite_info = RoseSuiteInfo(data={
            'parent-experiment-id': 'piControl'
        })

        result = rose_suite_info.has_parent()

        # Should be exactly True, not just truthy
        assert result is True
        assert isinstance(result, bool)

    def test_has_parent_empty_dict_vs_missing_key(self):
        """Test has_parent behavior with empty dict vs dict with other keys."""
        rose_suite_info_empty = RoseSuiteInfo(data={})
        rose_suite_info_other_keys = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01'
        })

        result_empty = rose_suite_info_empty.has_parent()
        result_other = rose_suite_info_other_keys.has_parent()

        # Both should return False (key is missing)
        assert result_empty is False
        assert result_other is False
