"""
Tests for cdds.common.request.attributes_section.GlobalAttributesSection.add_to_config method.

This module tests the 'add_to_config' method which adds the global attributes
section to a ConfigParser instance.
"""

import pytest
from configparser import ConfigParser

from cdds.common.request.attributes_section import GlobalAttributesSection


class TestGlobalAttributesSectionAddToConfig:
    """Test suite for GlobalAttributesSection.add_to_config() method."""

    def test_add_to_config_creates_section(self):
        """Test that add_to_config creates the netcdf_global_attributes section."""
        section = GlobalAttributesSection()
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('netcdf_global_attributes')

    def test_add_to_config_with_empty_attributes(self):
        """Test add_to_config with empty attributes creates empty section."""
        section = GlobalAttributesSection()
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('netcdf_global_attributes')
        # Section exists but has no options
        assert len(config.options('netcdf_global_attributes')) == 0

    def test_add_to_config_with_single_attribute(self):
        """Test add_to_config with a single attribute."""
        section = GlobalAttributesSection(attributes={'title': 'Test Dataset'})
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('netcdf_global_attributes')
        assert config.get('netcdf_global_attributes', 'title') == 'Test Dataset'

    def test_add_to_config_with_multiple_attributes(self):
        """Test add_to_config with multiple attributes."""
        section = GlobalAttributesSection(attributes={
            'title': 'Test Dataset',
            'institution': 'Met Office',
            'contact': 'test@example.com'
        })
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('netcdf_global_attributes')
        assert config.get('netcdf_global_attributes', 'title') == 'Test Dataset'
        assert config.get('netcdf_global_attributes', 'institution') == 'Met Office'
        assert config.get('netcdf_global_attributes', 'contact') == 'test@example.com'

    def test_add_to_config_returns_none(self):
        """Test that add_to_config returns None."""
        section = GlobalAttributesSection()
        config = ConfigParser()

        result = section.add_to_config(config)

        assert result is None

    def test_add_to_config_uses_correct_section_name(self):
        """Test that add_to_config uses the section name from name() method."""
        section = GlobalAttributesSection(attributes={'key': 'value'})
        config = ConfigParser()

        section.add_to_config(config)

        expected_section = GlobalAttributesSection.name()
        assert config.has_section(expected_section)
        assert config.get(expected_section, 'key') == 'value'

    def test_add_to_config_with_string_values(self):
        """Test add_to_config handles string values correctly."""
        section = GlobalAttributesSection(attributes={
            'simple': 'value',
            'with_spaces': 'value with spaces',
            'with_special': 'value@example.com'
        })
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('netcdf_global_attributes', 'simple') == 'value'
        assert config.get('netcdf_global_attributes', 'with_spaces') == 'value with spaces'
        assert config.get('netcdf_global_attributes', 'with_special') == 'value@example.com'

    def test_add_to_config_with_empty_string_values(self):
        """Test add_to_config handles empty string values."""
        section = GlobalAttributesSection(attributes={
            'empty': '',
            'not_empty': 'value'
        })
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('netcdf_global_attributes', 'empty') == ''
        assert config.get('netcdf_global_attributes', 'not_empty') == 'value'

    def test_add_to_config_with_none_values(self):
        """Test add_to_config handles None values (converts to empty string)."""
        section = GlobalAttributesSection(attributes={
            'none_value': None,
            'string_value': 'test'
        })
        config = ConfigParser()

        section.add_to_config(config)

        # None values should be converted to empty string
        assert config.get('netcdf_global_attributes', 'none_value') == ''
        assert config.get('netcdf_global_attributes', 'string_value') == 'test'

    def test_add_to_config_with_numeric_values(self):
        """Test add_to_config converts numeric values to strings."""
        section = GlobalAttributesSection(attributes={
            'integer': 42,
            'float': 3.14,
            'string': 'value'
        })
        config = ConfigParser()

        section.add_to_config(config)

        # All values should be stored as strings in ConfigParser
        assert config.get('netcdf_global_attributes', 'integer') == '42'
        assert config.get('netcdf_global_attributes', 'float') == '3.14'
        assert config.get('netcdf_global_attributes', 'string') == 'value'

    def test_add_to_config_with_boolean_values(self):
        """Test add_to_config converts boolean values to strings.

        Note: False is a falsy value, so it's converted to empty string.
        """
        section = GlobalAttributesSection(attributes={
            'true_value': True,
            'false_value': False
        })
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('netcdf_global_attributes', 'true_value') == 'True'
        # False is falsy, so it gets converted to empty string
        assert config.get('netcdf_global_attributes', 'false_value') == ''

    def test_add_to_config_with_list_values(self):
        """Test add_to_config converts list values to space-separated strings."""
        section = GlobalAttributesSection(attributes={
            'keywords': ['climate', 'data', 'science'],
            'single_item': ['item'],
            'empty_list': []
        })
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('netcdf_global_attributes', 'keywords') == 'climate data science'
        assert config.get('netcdf_global_attributes', 'single_item') == 'item'
        assert config.get('netcdf_global_attributes', 'empty_list') == ''

    def test_add_to_config_modifies_config_in_place(self):
        """Test that add_to_config modifies the provided config in place."""
        section = GlobalAttributesSection(attributes={'key': 'value'})
        config = ConfigParser()

        # Config initially has no sections
        assert len(config.sections()) == 0

        section.add_to_config(config)

        # Config now has the section
        assert len(config.sections()) == 1
        assert 'netcdf_global_attributes' in config.sections()

    def test_add_to_config_with_existing_other_sections(self):
        """Test add_to_config when config already has other sections."""
        section = GlobalAttributesSection(attributes={'title': 'Test'})
        config = ConfigParser()
        config.add_section('other_section')
        config.set('other_section', 'key', 'value')

        section.add_to_config(config)

        # Both sections should exist
        assert config.has_section('other_section')
        assert config.has_section('netcdf_global_attributes')
        assert config.get('other_section', 'key') == 'value'
        assert config.get('netcdf_global_attributes', 'title') == 'Test'

    def test_add_to_config_raises_error_if_section_exists(self):
        """Test add_to_config raises error if section already exists."""
        section = GlobalAttributesSection(attributes={'key': 'value'})
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')

        # Should raise DuplicateSectionError
        with pytest.raises(Exception):  # ConfigParser raises DuplicateSectionError
            section.add_to_config(config)

    def test_add_to_config_with_special_characters_in_keys(self):
        """Test add_to_config handles keys with special characters."""
        section = GlobalAttributesSection(attributes={
            'normal_key': 'value1',
            'key-with-dash': 'value2',
            'key.with.dot': 'value3'
        })
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('netcdf_global_attributes', 'normal_key') == 'value1'
        assert config.get('netcdf_global_attributes', 'key-with-dash') == 'value2'
        assert config.get('netcdf_global_attributes', 'key.with.dot') == 'value3'

    def test_add_to_config_with_special_characters_in_values(self):
        """Test add_to_config handles values with special characters."""
        section = GlobalAttributesSection(attributes={
            'path': '/path/to/file',
            'email': 'user@example.com',
            'url': 'https://example.com/data'
        })
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('netcdf_global_attributes', 'path') == '/path/to/file'
        assert config.get('netcdf_global_attributes', 'email') == 'user@example.com'
        assert config.get('netcdf_global_attributes', 'url') == 'https://example.com/data'

    def test_add_to_config_roundtrip_with_from_config(self):
        """Test roundtrip: add_to_config then from_config returns same attributes."""
        original = GlobalAttributesSection(attributes={
            'title': 'Test Dataset',
            'institution': 'Met Office',
            'contact': 'test@example.com'
        })
        config = ConfigParser()

        # Add to config
        original.add_to_config(config)

        # Load from config
        loaded = GlobalAttributesSection.from_config(config)

        assert loaded.attributes == original.attributes

    def test_add_to_config_preserves_attribute_order(self):
        """Test that add_to_config preserves the order of attributes (Python 3.7+)."""
        section = GlobalAttributesSection(attributes={
            'first': 'value1',
            'second': 'value2',
            'third': 'value3'
        })
        config = ConfigParser()

        section.add_to_config(config)

        options = config.options('netcdf_global_attributes')
        assert options == ['first', 'second', 'third']

    def test_add_to_config_with_multiline_values(self):
        """Test add_to_config handles multiline values."""
        section = GlobalAttributesSection(attributes={
            'description': 'Line 1\nLine 2\nLine 3'
        })
        config = ConfigParser()

        section.add_to_config(config)

        value = config.get('netcdf_global_attributes', 'description')
        assert 'Line 1' in value
        assert 'Line 2' in value
        assert '\n' in value

    def test_add_to_config_can_be_called_on_instance_only(self):
        """Test that add_to_config is an instance method, not a class method."""
        config = ConfigParser()

        # Should not be callable on the class
        with pytest.raises(TypeError):
            GlobalAttributesSection.add_to_config(config)

    def test_add_to_config_with_zero_numeric_values(self):
        """Test add_to_config handles zero values correctly.

        Note: Zero values (0, 0.0) are falsy and converted to empty string.
        """
        section = GlobalAttributesSection(attributes={
            'zero_int': 0,
            'zero_float': 0.0,
            'non_zero': 42
        })
        config = ConfigParser()

        section.add_to_config(config)

        # Zero values are falsy, so they get converted to empty string
        assert config.get('netcdf_global_attributes', 'zero_int') == ''
        assert config.get('netcdf_global_attributes', 'zero_float') == ''
        assert config.get('netcdf_global_attributes', 'non_zero') == '42'

    def test_add_to_config_with_false_boolean(self):
        """Test add_to_config handles False boolean value correctly.

        Note: False is a falsy value, so it's converted to empty string.
        """
        section = GlobalAttributesSection(attributes={
            'is_valid': False,
            'is_active': True
        })
        config = ConfigParser()

        section.add_to_config(config)

        # False is falsy, so it gets converted to empty string
        assert config.get('netcdf_global_attributes', 'is_valid') == ''
        assert config.get('netcdf_global_attributes', 'is_active') == 'True'

    def test_add_to_config_with_whitespace_in_values(self):
        """Test add_to_config preserves leading/trailing whitespace."""
        section = GlobalAttributesSection(attributes={
            'padded': '  value with padding  ',
            'normal': 'normal'
        })
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('netcdf_global_attributes', 'padded') == '  value with padding  '
        assert config.get('netcdf_global_attributes', 'normal') == 'normal'

    def test_add_to_config_with_list_of_strings(self):
        """Test add_to_config converts list of strings to space-separated string.

        Note: Lists must contain strings; lists of numbers will cause TypeError.
        """
        section = GlobalAttributesSection(attributes={
            'keywords': ['climate', 'data', 'science']
        })
        config = ConfigParser()

        section.add_to_config(config)

        # Lists are joined with spaces
        assert config.get('netcdf_global_attributes', 'keywords') == 'climate data science'

    def test_add_to_config_does_not_modify_attributes(self):
        """Test that add_to_config doesn't modify the section's attributes."""
        original_attrs = {'title': 'Test', 'value': 42}
        section = GlobalAttributesSection(attributes=original_attrs.copy())
        config = ConfigParser()

        section.add_to_config(config)

        # Attributes should remain unchanged
        assert section.attributes['title'] == 'Test'
        assert section.attributes['value'] == 42
        assert len(section.attributes) == 2

    def test_add_to_config_with_config_parser_interpolation(self):
        """Test add_to_config works with ConfigParser that has interpolation enabled."""
        section = GlobalAttributesSection(attributes={
            'simple': 'value',
            'reference': 'test'
        })
        # Default ConfigParser has interpolation enabled
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('netcdf_global_attributes', 'simple') == 'value'
        assert config.get('netcdf_global_attributes', 'reference') == 'test'
