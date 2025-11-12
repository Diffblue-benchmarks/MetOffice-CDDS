"""
Tests for cdds.common.request.attributes_section.GlobalAttributesSection.items property.

This module tests the 'items' property which returns all items of the global
attributes section as a dictionary.
"""

import pytest
from typing import Dict, Any

from cdds.common.request.attributes_section import GlobalAttributesSection


class TestGlobalAttributesSectionItems:
    """Test suite for GlobalAttributesSection.items property."""

    def test_items_returns_empty_dict_by_default(self):
        """Test that items returns an empty dict when no attributes are provided."""
        section = GlobalAttributesSection()

        result = section.items

        assert result == {}
        assert isinstance(result, dict)

    def test_items_returns_dict_type(self):
        """Test that items property returns a dictionary type."""
        section = GlobalAttributesSection(attributes={'key': 'value'})

        result = section.items

        assert isinstance(result, dict)

    def test_items_returns_attributes_with_single_entry(self):
        """Test that items returns the attributes dict with a single entry."""
        test_attributes = {'title': 'Test Dataset'}
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        assert result == test_attributes
        assert 'title' in result
        assert result['title'] == 'Test Dataset'

    def test_items_returns_attributes_with_multiple_entries(self):
        """Test that items returns all attributes when multiple entries exist."""
        test_attributes = {
            'title': 'Test Dataset',
            'institution': 'Met Office',
            'contact': 'test@example.com'
        }
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        assert result == test_attributes
        assert len(result) == 3
        assert result['title'] == 'Test Dataset'
        assert result['institution'] == 'Met Office'
        assert result['contact'] == 'test@example.com'

    def test_items_returns_attributes_with_various_value_types(self):
        """Test that items handles different value types (str, int, float, bool, list)."""
        test_attributes = {
            'title': 'Test',
            'version': 1,
            'temperature': 23.5,
            'is_valid': True,
            'keywords': ['climate', 'data']
        }
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        assert result == test_attributes
        assert isinstance(result['title'], str)
        assert isinstance(result['version'], int)
        assert isinstance(result['temperature'], float)
        assert isinstance(result['is_valid'], bool)
        assert isinstance(result['keywords'], list)

    def test_items_is_property_not_method(self):
        """Test that items is accessed as a property, not called as a method."""
        section = GlobalAttributesSection(attributes={'key': 'value'})

        # Should be accessed without parentheses
        result = section.items

        assert result == {'key': 'value'}
        # Verify it's a property
        assert isinstance(type(section).items, property)

    def test_items_returns_same_reference_as_attributes(self):
        """Test that items returns the same dictionary reference as the attributes field."""
        test_attributes = {'key': 'value'}
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        # Should be the same object reference
        assert result is section.attributes

    def test_items_reflects_modifications_to_attributes(self):
        """Test that items reflects changes made to the underlying attributes dict."""
        section = GlobalAttributesSection(attributes={'original': 'value'})

        # Modify the attributes directly
        section.attributes['new_key'] = 'new_value'

        result = section.items

        # items should reflect the change
        assert 'new_key' in result
        assert result['new_key'] == 'new_value'
        assert result == {'original': 'value', 'new_key': 'new_value'}

    def test_items_can_be_modified_through_property(self):
        """Test that modifying the returned dict affects the underlying attributes."""
        section = GlobalAttributesSection(attributes={'key': 'value'})

        items_dict = section.items
        items_dict['new_entry'] = 'new_value'

        # The change should be reflected in attributes
        assert section.attributes['new_entry'] == 'new_value'
        assert section.items['new_entry'] == 'new_value'

    def test_items_with_empty_string_values(self):
        """Test that items correctly handles empty string values."""
        test_attributes = {'key1': '', 'key2': 'value', 'key3': ''}
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        assert result == test_attributes
        assert result['key1'] == ''
        assert result['key2'] == 'value'
        assert result['key3'] == ''

    def test_items_with_none_values(self):
        """Test that items correctly handles None values."""
        test_attributes = {'key1': None, 'key2': 'value', 'key3': None}
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        assert result == test_attributes
        assert result['key1'] is None
        assert result['key2'] == 'value'
        assert result['key3'] is None

    def test_items_consistency_across_multiple_accesses(self):
        """Test that accessing items multiple times returns consistent results."""
        test_attributes = {'key': 'value'}
        section = GlobalAttributesSection(attributes=test_attributes)

        first_access = section.items
        second_access = section.items
        third_access = section.items

        assert first_access == second_access == third_access
        # They should all be the same reference
        assert first_access is second_access is third_access

    def test_items_with_special_characters_in_keys(self):
        """Test that items handles keys with special characters."""
        test_attributes = {
            'normal_key': 'value1',
            'key-with-dashes': 'value2',
            'key.with.dots': 'value3',
            'key:with:colons': 'value4'
        }
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        assert result == test_attributes
        assert len(result) == 4

    def test_items_with_special_characters_in_values(self):
        """Test that items handles values with special characters."""
        test_attributes = {
            'key1': 'value with spaces',
            'key2': 'value\nwith\nnewlines',
            'key3': 'value\twith\ttabs',
            'key4': 'value"with"quotes'
        }
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        assert result == test_attributes
        assert result['key1'] == 'value with spaces'
        assert '\n' in result['key2']
        assert '\t' in result['key3']
        assert '"' in result['key4']

    def test_items_integration_with_from_config(self):
        """Test that items correctly reflects attributes loaded from config."""
        from configparser import ConfigParser

        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'title', 'Test Dataset')
        config.set('netcdf_global_attributes', 'institution', 'Met Office')

        section = GlobalAttributesSection.from_config(config)
        result = section.items

        assert 'title' in result
        assert 'institution' in result
        assert result['title'] == 'Test Dataset'
        assert result['institution'] == 'Met Office'

    def test_items_returns_dict_compatible_with_dict_operations(self):
        """Test that items returns a dict that supports standard dict operations."""
        test_attributes = {'key1': 'value1', 'key2': 'value2'}
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        # Test various dict operations
        assert 'key1' in result
        assert 'key3' not in result
        assert list(result.keys()) == ['key1', 'key2']
        assert list(result.values()) == ['value1', 'value2']
        assert len(result) == 2
        assert result.get('key1') == 'value1'
        assert result.get('nonexistent', 'default') == 'default'

    def test_items_with_nested_dict_value(self):
        """Test that items can handle nested dictionary values."""
        test_attributes = {
            'simple': 'value',
            'nested': {'inner_key': 'inner_value'}
        }
        section = GlobalAttributesSection(attributes=test_attributes)

        result = section.items

        assert result == test_attributes
        assert isinstance(result['nested'], dict)
        assert result['nested']['inner_key'] == 'inner_value'

    def test_items_annotation_matches_implementation(self):
        """Test that items returns Dict[str, Any] as annotated."""
        section = GlobalAttributesSection(attributes={'key': 'value'})

        result = section.items

        # Should be a dict
        assert isinstance(result, dict)
        # Keys should be strings (checking a few examples)
        assert all(isinstance(k, str) for k in result.keys())
