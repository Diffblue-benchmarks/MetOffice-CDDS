"""
Tests for cdds.common.request.attributes_section.GlobalAttributesSection.name method.

This module tests the classmethod 'name' which returns the section name
used in configuration files.
"""

import pytest

from cdds.common.request.attributes_section import GlobalAttributesSection


class TestGlobalAttributesSectionName:
    """Test suite for GlobalAttributesSection.name() classmethod."""

    def test_name_returns_correct_string(self):
        """Test that name() returns the expected section name."""
        result = GlobalAttributesSection.name()

        assert result == 'netcdf_global_attributes'

    def test_name_returns_string_type(self):
        """Test that name() returns a string type."""
        result = GlobalAttributesSection.name()

        assert isinstance(result, str)

    def test_name_is_callable_without_instance(self):
        """Test that name() can be called as a classmethod without an instance."""
        # Since it's a classmethod, it should be callable on the class directly
        result = GlobalAttributesSection.name()

        assert result == 'netcdf_global_attributes'

    def test_name_is_callable_with_instance(self):
        """Test that name() can also be called on an instance."""
        instance = GlobalAttributesSection()
        result = instance.name()

        assert result == 'netcdf_global_attributes'

    def test_name_returns_non_empty_string(self):
        """Test that name() returns a non-empty string."""
        result = GlobalAttributesSection.name()

        assert result != ''
        assert len(result) > 0

    def test_name_is_consistent_across_calls(self):
        """Test that name() returns the same value on multiple calls."""
        first_call = GlobalAttributesSection.name()
        second_call = GlobalAttributesSection.name()
        third_call = GlobalAttributesSection.name()

        assert first_call == second_call == third_call

    def test_name_is_consistent_between_class_and_instance(self):
        """Test that name() returns same value when called on class vs instance."""
        class_call = GlobalAttributesSection.name()
        instance = GlobalAttributesSection()
        instance_call = instance.name()

        assert class_call == instance_call

    def test_name_return_value_format(self):
        """Test that name() returns a value in snake_case format."""
        result = GlobalAttributesSection.name()

        # Check it's lowercase with underscores (snake_case)
        assert result.islower() or '_' in result
        assert ' ' not in result  # No spaces
        assert result == result.strip()  # No leading/trailing whitespace

    def test_name_has_correct_method_signature(self):
        """Test that name is a classmethod with expected signature."""
        # Verify it's a classmethod
        assert isinstance(GlobalAttributesSection.__dict__['name'], classmethod)

    def test_name_return_matches_usage_in_from_config(self):
        """Test that name() return value is used consistently in from_config method."""
        # The from_config method uses GlobalAttributesSection.name() internally
        # We can verify this by checking the method behavior with a config
        from configparser import ConfigParser

        config = ConfigParser()
        section_name = GlobalAttributesSection.name()
        config.add_section(section_name)
        config.set(section_name, 'test_attr', 'test_value')

        # from_config should successfully find the section with this name
        result = GlobalAttributesSection.from_config(config)

        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {'test_attr': 'test_value'}

    def test_name_return_matches_usage_in_add_to_config(self):
        """Test that name() return value is used consistently in add_to_config method."""
        from configparser import ConfigParser

        section = GlobalAttributesSection(attributes={'key': 'value'})
        config = ConfigParser()

        section.add_to_config(config)

        # The section should be added with the name returned by name()
        section_name = GlobalAttributesSection.name()
        assert config.has_section(section_name)
        assert config.get(section_name, 'key') == 'value'
