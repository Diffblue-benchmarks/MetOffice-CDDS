"""
Tests for cdds.common.request.data_section.DataSection.name() classmethod.

This module tests the name() classmethod which returns the section name
used in the request configuration file.
"""

import pytest

from cdds.common.request.data_section import DataSection


class TestDataSectionName:
    """Test suite for DataSection.name() classmethod."""

    def test_name_returns_correct_string(self):
        """Test that name() returns the expected section name."""
        result = DataSection.name()

        assert result == 'data'

    def test_name_returns_string_type(self):
        """Test that name() returns a string type."""
        result = DataSection.name()

        assert isinstance(result, str)

    def test_name_is_callable_without_instance(self):
        """Test that name() can be called as a classmethod without an instance."""
        result = DataSection.name()

        assert result == 'data'

    def test_name_is_callable_with_instance(self):
        """Test that name() can also be called on an instance."""
        instance = DataSection(model_workflow_id='u-gs135')
        result = instance.name()

        assert result == 'data'

    def test_name_returns_non_empty_string(self):
        """Test that name() returns a non-empty string."""
        result = DataSection.name()

        assert result != ''
        assert len(result) > 0

    def test_name_is_consistent_across_calls(self):
        """Test that name() returns the same value on multiple calls."""
        first_call = DataSection.name()
        second_call = DataSection.name()
        third_call = DataSection.name()

        assert first_call == second_call == third_call

    def test_name_is_classmethod(self):
        """Test that name is defined as a classmethod."""
        assert isinstance(DataSection.__dict__['name'], classmethod)

    def test_name_returns_lowercase_string(self):
        """Test that name() returns a lowercase string."""
        result = DataSection.name()

        assert result.islower()

    def test_name_has_correct_length(self):
        """Test that name() returns a string of expected length."""
        result = DataSection.name()

        assert len(result) == 4

    def test_name_matches_expected_pattern(self):
        """Test that name() matches the expected pattern for section names."""
        result = DataSection.name()

        # Section names should be alphanumeric and lowercase
        assert result.isalpha()
        assert result.islower()

    def test_name_is_consistent_across_different_instances(self):
        """Test that name() returns same value regardless of instance state."""
        instance1 = DataSection(model_workflow_id='u-gs135', data_version='v20200101')
        instance2 = DataSection(model_workflow_id='uf-ab987', data_version='v20250101')

        assert instance1.name() == instance2.name()
        assert instance1.name() == 'data'

    def test_name_called_on_class_vs_instance(self):
        """Test that name() returns the same value when called on class vs instance."""
        instance = DataSection(model_workflow_id='u-gs135')

        class_result = DataSection.name()
        instance_result = instance.name()

        assert class_result == instance_result
