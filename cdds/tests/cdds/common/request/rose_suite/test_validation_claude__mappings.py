"""
Tests for cdds.common.request.rose_suite.validation.KeyMappings._mappings method.

This module tests the _mappings static method which returns a dictionary
mapping rose suite keys to controlled vocabulary keys.
"""

import pytest

from cdds.common.request.rose_suite.validation import KeyMappings


class TestKeyMappingsMappings:
    """Test suite for KeyMappings._mappings static method."""

    def test_mappings_returns_dict(self):
        """Test that _mappings returns a dictionary."""
        result = KeyMappings._mappings()
        assert isinstance(result, dict)

    def test_mappings_contains_mip_key(self):
        """Test that _mappings contains MIP key mapping to activity_id."""
        result = KeyMappings._mappings()
        assert 'MIP' in result
        assert result['MIP'] == 'activity_id'

    def test_mappings_contains_start_date_key(self):
        """Test that _mappings contains start-date key mapping to start_year."""
        result = KeyMappings._mappings()
        assert 'start-date' in result
        assert result['start-date'] == 'start_year'

    def test_mappings_contains_end_date_key(self):
        """Test that _mappings contains end-date key mapping to end_year."""
        result = KeyMappings._mappings()
        assert 'end-date' in result
        assert result['end-date'] == 'end_year'

    def test_mappings_contains_parent_experiment_mip_key(self):
        """Test that _mappings contains parent-experiment-mip key mapping to parent_activity_id."""
        result = KeyMappings._mappings()
        assert 'parent-experiment-mip' in result
        assert result['parent-experiment-mip'] == 'parent_activity_id'

    def test_mappings_contains_parent_experiment_id_key(self):
        """Test that _mappings contains parent-experiment-id key mapping to parent_experiment_id."""
        result = KeyMappings._mappings()
        assert 'parent-experiment-id' in result
        assert result['parent-experiment-id'] == 'parent_experiment_id'

    def test_mappings_contains_source_type_key(self):
        """Test that _mappings contains source-type key mapping to required_model_components."""
        result = KeyMappings._mappings()
        assert 'source-type' in result
        assert result['source-type'] == 'required_model_components'

    def test_mappings_contains_sub_experiment_id_key(self):
        """Test that _mappings contains sub-experiment-id key mapping to sub_experiment_id."""
        result = KeyMappings._mappings()
        assert 'sub-experiment-id' in result
        assert result['sub-experiment-id'] == 'sub_experiment_id'

    def test_mappings_contains_experiment_id_key(self):
        """Test that _mappings contains experiment-id key mapping to empty string."""
        result = KeyMappings._mappings()
        assert 'experiment-id' in result
        assert result['experiment-id'] == ''

    def test_mappings_has_exactly_eight_entries(self):
        """Test that _mappings returns exactly 8 key-value pairs."""
        result = KeyMappings._mappings()
        assert len(result) == 8

    def test_mappings_contains_all_expected_keys(self):
        """Test that _mappings contains all expected keys."""
        result = KeyMappings._mappings()
        expected_keys = [
            'MIP',
            'start-date',
            'end-date',
            'parent-experiment-mip',
            'parent-experiment-id',
            'source-type',
            'sub-experiment-id',
            'experiment-id'
        ]
        for key in expected_keys:
            assert key in result

    def test_mappings_all_values_are_strings(self):
        """Test that all values in _mappings are strings."""
        result = KeyMappings._mappings()
        for value in result.values():
            assert isinstance(value, str)

    def test_mappings_all_keys_are_strings(self):
        """Test that all keys in _mappings are strings."""
        result = KeyMappings._mappings()
        for key in result.keys():
            assert isinstance(key, str)

    def test_mappings_returns_same_dict_on_multiple_calls(self):
        """Test that _mappings returns the same structure on multiple calls."""
        result1 = KeyMappings._mappings()
        result2 = KeyMappings._mappings()
        assert result1 == result2

    def test_mappings_is_staticmethod(self):
        """Test that _mappings can be called as a static method."""
        # Should work without instantiating KeyMappings
        result = KeyMappings._mappings()
        assert isinstance(result, dict)

    def test_mappings_returns_new_dict_each_call(self):
        """Test that _mappings returns a new dict instance each call (not cached)."""
        result1 = KeyMappings._mappings()
        result2 = KeyMappings._mappings()
        # Should be equal but not the same object
        assert result1 == result2
        # Modify one to check they're different objects
        result1['new-key'] = 'new-value'
        assert 'new-key' not in result2

    def test_mappings_complete_structure(self):
        """Test that _mappings returns the complete expected structure."""
        result = KeyMappings._mappings()
        expected = {
            'MIP': 'activity_id',
            'start-date': 'start_year',
            'end-date': 'end_year',
            'parent-experiment-mip': 'parent_activity_id',
            'parent-experiment-id': 'parent_experiment_id',
            'source-type': 'required_model_components',
            'sub-experiment-id': 'sub_experiment_id',
            'experiment-id': ''
        }
        assert result == expected

    def test_mappings_experiment_id_maps_to_empty_string(self):
        """Test that experiment-id specifically maps to empty string."""
        result = KeyMappings._mappings()
        assert result['experiment-id'] == ''
        assert result['experiment-id'] is not None
        assert len(result['experiment-id']) == 0

    def test_mappings_no_none_values(self):
        """Test that _mappings does not contain None values."""
        result = KeyMappings._mappings()
        for value in result.values():
            assert value is not None

    def test_mappings_rose_suite_keys_use_hyphens(self):
        """Test that rose suite keys (dict keys) use hyphens as separators."""
        result = KeyMappings._mappings()
        # All keys except 'MIP' should contain hyphens
        for key in result.keys():
            if key != 'MIP':
                assert '-' in key

    def test_mappings_cv_keys_use_underscores(self):
        """Test that CV keys (dict values) use underscores as separators (except empty string)."""
        result = KeyMappings._mappings()
        for key, value in result.items():
            if value != '':  # Exclude empty string
                assert '_' in value

    def test_mappings_has_date_mappings(self):
        """Test that _mappings includes both start and end date mappings."""
        result = KeyMappings._mappings()
        assert 'start-date' in result
        assert 'end-date' in result
        assert result['start-date'] == 'start_year'
        assert result['end-date'] == 'end_year'

    def test_mappings_has_parent_mappings(self):
        """Test that _mappings includes both parent experiment mappings."""
        result = KeyMappings._mappings()
        assert 'parent-experiment-id' in result
        assert 'parent-experiment-mip' in result
        assert result['parent-experiment-id'] == 'parent_experiment_id'
        assert result['parent-experiment-mip'] == 'parent_activity_id'

    def test_mappings_no_duplicate_rose_suite_keys(self):
        """Test that there are no duplicate rose suite keys."""
        result = KeyMappings._mappings()
        keys = list(result.keys())
        assert len(keys) == len(set(keys))

    def test_mappings_allows_duplicate_cv_values(self):
        """Test that CV values (except empty string) are not accidentally duplicated."""
        result = KeyMappings._mappings()
        # Get all non-empty values
        values = [v for v in result.values() if v != '']
        # Currently all CV values should be unique
        assert len(values) == len(set(values))
