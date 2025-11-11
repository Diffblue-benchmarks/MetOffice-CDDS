"""
Tests for cdds.common.request.rose_suite.validation.KeyMappings.key_mappings method.

This module tests the key_mappings class method which:
- Extracts experiment_id from rose_suite
- Gets CV experiment data
- Filters mappings based on presence in both rose_suite and CV
- Returns dict of suite_key -> cv_key mappings
"""

import pytest
from unittest.mock import Mock, patch

from cdds.common.request.rose_suite.validation import KeyMappings
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo


class TestKeyMappingsKeyMappings:
    """Test suite for KeyMappings.key_mappings class method."""

    def test_key_mappings_returns_empty_dict_when_no_keys_match(self):
        """Test that key_mappings returns empty dict when no keys match both rose_suite and cv."""
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {}  # No matching keys in CV

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert result == {}
        mock_cv.experiment_cv.assert_called_once_with('piControl')

    def test_key_mappings_includes_key_present_in_both_rose_suite_and_cv(self):
        """Test that key_mappings includes keys present in both rose_suite and cv."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'MIP': 'CMIP'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {'activity_id': 'CMIP'}

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert 'MIP' in result
        assert result['MIP'] == 'activity_id'

    def test_key_mappings_excludes_key_in_rose_suite_but_not_in_cv(self):
        """Test that key_mappings excludes keys in rose_suite but not in cv."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'MIP': 'CMIP'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {}  # No activity_id in CV

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert 'MIP' not in result

    def test_key_mappings_excludes_key_in_cv_but_not_in_rose_suite(self):
        """Test that key_mappings excludes keys in cv but not in rose_suite."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl'
            # No 'MIP' key
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {'activity_id': 'CMIP'}

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert 'MIP' not in result

    def test_key_mappings_with_multiple_matching_keys(self):
        """Test key_mappings with multiple keys matching in both rose_suite and cv."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'MIP': 'CMIP',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'activity_id': 'CMIP',
            'start_year': '1850',
            'end_year': '2014'
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert len(result) == 3
        assert result['MIP'] == 'activity_id'
        assert result['start-date'] == 'start_year'
        assert result['end-date'] == 'end_year'

    def test_key_mappings_with_partial_matches(self):
        """Test key_mappings when only some keys match."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'MIP': 'CMIP',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'parent-experiment-id': 'piControl'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'activity_id': 'CMIP',
            'start_year': '1850'
            # end_year and parent_experiment_id not in CV
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert len(result) == 2
        assert result['MIP'] == 'activity_id'
        assert result['start-date'] == 'start_year'
        assert 'end-date' not in result
        assert 'parent-experiment-id' not in result

    def test_key_mappings_calls_experiment_cv_with_experiment_id(self):
        """Test that key_mappings calls cv.experiment_cv with correct experiment_id."""
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'custom-experiment'})

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {}

        KeyMappings.key_mappings(rose_suite, mock_cv)

        mock_cv.experiment_cv.assert_called_once_with('custom-experiment')

    def test_key_mappings_with_all_possible_keys_in_mappings(self):
        """Test key_mappings with all keys from _mappings present."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'MIP': 'CMIP',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'parent-experiment-mip': 'CMIP',
            'parent-experiment-id': 'piControl',
            'source-type': 'AOGCM',
            'sub-experiment-id': 'none'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'activity_id': 'CMIP',
            'start_year': '1850',
            'end_year': '2014',
            'parent_activity_id': 'CMIP',
            'parent_experiment_id': ['piControl'],
            'required_model_components': ['AOGCM'],
            'sub_experiment_id': ['none']
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        expected_keys = [
            'MIP', 'start-date', 'end-date', 'parent-experiment-mip',
            'parent-experiment-id', 'source-type', 'sub-experiment-id'
        ]

        for key in expected_keys:
            assert key in result

    def test_key_mappings_with_experiment_id_key(self):
        """Test key_mappings behavior with experiment-id key (which maps to empty string)."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'MIP': 'CMIP'
        })

        mock_cv = Mock()
        # experiment-id maps to '', which will always be in cv_experiment dict
        mock_cv.experiment_cv.return_value = {
            'activity_id': 'CMIP'
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        # experiment-id should NOT be in result because '' is not in cv_experiment
        assert 'experiment-id' not in result
        assert result['MIP'] == 'activity_id'

    def test_key_mappings_with_empty_string_in_cv_experiment(self):
        """Test key_mappings when CV experiment contains empty string key."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {'': 'some_value'}

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        # experiment-id maps to '' and '' is in cv_experiment, so it should be included
        assert 'experiment-id' in result
        assert result['experiment-id'] == ''

    def test_key_mappings_extracts_experiment_id_from_rose_suite_data(self):
        """Test that key_mappings correctly extracts experiment_id from rose_suite.data."""
        test_cases = [
            'piControl',
            'historical',
            'ssp585',
            'custom-experiment-123'
        ]

        for exp_id in test_cases:
            rose_suite = RoseSuiteInfo(data={'experiment-id': exp_id})

            mock_cv = Mock()
            mock_cv.experiment_cv.return_value = {}

            KeyMappings.key_mappings(rose_suite, mock_cv)

            mock_cv.experiment_cv.assert_called_with(exp_id)
            mock_cv.reset_mock()

    def test_key_mappings_returns_dict(self):
        """Test that key_mappings returns a dictionary."""
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {}

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert isinstance(result, dict)

    def test_key_mappings_with_source_type_key(self):
        """Test key_mappings with source-type key."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'required_model_components': ['AOGCM']
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert 'source-type' in result
        assert result['source-type'] == 'required_model_components'

    def test_key_mappings_with_parent_keys(self):
        """Test key_mappings with parent experiment keys."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'parent-experiment-id': 'piControl',
            'parent-experiment-mip': 'CMIP'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'parent_experiment_id': ['piControl'],
            'parent_activity_id': ['CMIP']
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert 'parent-experiment-id' in result
        assert result['parent-experiment-id'] == 'parent_experiment_id'
        assert 'parent-experiment-mip' in result
        assert result['parent-experiment-mip'] == 'parent_activity_id'

    def test_key_mappings_with_sub_experiment_id(self):
        """Test key_mappings with sub-experiment-id key."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'sub-experiment-id': 's1950'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'sub_experiment_id': ['s1950']
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert 'sub-experiment-id' in result
        assert result['sub-experiment-id'] == 'sub_experiment_id'

    def test_key_mappings_with_date_keys(self):
        """Test key_mappings with start-date and end-date keys."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'start_year': '1850',
            'end_year': '2014'
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert 'start-date' in result
        assert result['start-date'] == 'start_year'
        assert 'end-date' in result
        assert result['end-date'] == 'end_year'

    def test_key_mappings_preserves_mapping_structure(self):
        """Test that key_mappings preserves the rose_suite_key -> cv_key structure."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'MIP': 'CMIP'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {'activity_id': 'some_value'}

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        # The result should map rose suite key to cv key
        assert result == {'MIP': 'activity_id'}

    def test_key_mappings_with_extra_keys_in_rose_suite(self):
        """Test key_mappings ignores keys in rose_suite not in _mappings()."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'MIP': 'CMIP',
            'custom-key': 'custom-value',
            'another-key': 'another-value'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {'activity_id': 'CMIP'}

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        # Only MIP should be in result (custom-key and another-key not in _mappings)
        assert len(result) == 1
        assert result == {'MIP': 'activity_id'}

    def test_key_mappings_with_extra_keys_in_cv(self):
        """Test key_mappings ignores keys in cv not mapped from rose_suite."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'MIP': 'CMIP'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'activity_id': 'CMIP',
            'extra_cv_key': 'value',
            'another_cv_key': 'value'
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        # Only MIP->activity_id mapping should be present
        assert len(result) == 1
        assert result == {'MIP': 'activity_id'}

    def test_key_mappings_is_classmethod(self):
        """Test that key_mappings can be called as a class method."""
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})
        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {}

        # Should work without instantiating KeyMappings
        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        assert isinstance(result, dict)

    def test_key_mappings_with_none_values_in_rose_suite(self):
        """Test key_mappings when rose_suite has None values."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'MIP': None,
            'start-date': '1850-01-01'
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'activity_id': 'CMIP',
            'start_year': '1850'
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        # Keys with None values are still present in rose_suite.data.keys()
        assert 'MIP' in result
        assert 'start-date' in result

    def test_key_mappings_filters_based_on_both_conditions(self):
        """Test that key_mappings requires BOTH conditions to be true."""
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'MIP': 'CMIP',              # In rose_suite, cv has activity_id
            'start-date': '1850-01-01',  # In rose_suite, cv missing start_year
            'end-date': '2014-12-31'     # In rose_suite, cv has end_year
            # parent-experiment-id not in rose_suite, but cv has parent_experiment_id
        })

        mock_cv = Mock()
        mock_cv.experiment_cv.return_value = {
            'activity_id': 'CMIP',
            # 'start_year' missing
            'end_year': '2014',
            'parent_experiment_id': ['piControl']
        }

        result = KeyMappings.key_mappings(rose_suite, mock_cv)

        # Only MIP and end-date should be included
        assert 'MIP' in result
        assert 'end-date' in result
        assert 'start-date' not in result  # Missing in CV
        assert 'parent-experiment-id' not in result  # Missing in rose_suite
        assert len(result) == 2
