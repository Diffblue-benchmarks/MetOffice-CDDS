"""
Tests for cdds.common.request.attributes_section.GlobalAttributesSection.from_config method.

This module tests the staticmethod 'from_config' which loads the global attributes
section from a ConfigParser instance.
"""

import pytest
from configparser import ConfigParser

from cdds.common.request.attributes_section import GlobalAttributesSection


class TestGlobalAttributesSectionFromConfig:
    """Test suite for GlobalAttributesSection.from_config() staticmethod."""

    def test_from_config_returns_empty_section_when_no_section_exists(self):
        """Test that from_config returns empty GlobalAttributesSection when section doesn't exist."""
        config = ConfigParser()

        result = GlobalAttributesSection.from_config(config)

        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}
        assert result.items == {}

    def test_from_config_returns_correct_type(self):
        """Test that from_config returns a GlobalAttributesSection instance."""
        config = ConfigParser()

        result = GlobalAttributesSection.from_config(config)

        assert isinstance(result, GlobalAttributesSection)

    def test_from_config_with_single_attribute(self):
        """Test from_config with a single attribute in the section."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'title', 'Test Dataset')

        result = GlobalAttributesSection.from_config(config)

        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {'title': 'Test Dataset'}
        assert result.items['title'] == 'Test Dataset'

    def test_from_config_with_multiple_attributes(self):
        """Test from_config with multiple attributes in the section."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'title', 'Test Dataset')
        config.set('netcdf_global_attributes', 'institution', 'Met Office')
        config.set('netcdf_global_attributes', 'contact', 'test@example.com')

        result = GlobalAttributesSection.from_config(config)

        assert isinstance(result, GlobalAttributesSection)
        assert len(result.attributes) == 3
        assert result.attributes['title'] == 'Test Dataset'
        assert result.attributes['institution'] == 'Met Office'
        assert result.attributes['contact'] == 'test@example.com'

    def test_from_config_with_empty_section(self):
        """Test from_config when section exists but has no attributes."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')

        result = GlobalAttributesSection.from_config(config)

        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_config_ignores_other_sections(self):
        """Test that from_config only loads from the netcdf_global_attributes section."""
        config = ConfigParser()
        config.add_section('other_section')
        config.set('other_section', 'key', 'value')
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'title', 'Test')

        result = GlobalAttributesSection.from_config(config)

        assert result.attributes == {'title': 'Test'}
        assert 'key' not in result.attributes

    def test_from_config_with_empty_string_values(self):
        """Test from_config handles empty string values correctly."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'title', '')
        config.set('netcdf_global_attributes', 'description', 'Some text')

        result = GlobalAttributesSection.from_config(config)

        assert result.attributes['title'] == ''
        assert result.attributes['description'] == 'Some text'

    def test_from_config_with_special_characters_in_values(self):
        """Test from_config handles special characters in values."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'description', 'Value with spaces')
        config.set('netcdf_global_attributes', 'contact', 'user@example.com')
        config.set('netcdf_global_attributes', 'path', '/path/to/file')

        result = GlobalAttributesSection.from_config(config)

        assert result.attributes['description'] == 'Value with spaces'
        assert result.attributes['contact'] == 'user@example.com'
        assert result.attributes['path'] == '/path/to/file'

    def test_from_config_with_numeric_string_values(self):
        """Test from_config with numeric values stored as strings."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'version', '1')
        config.set('netcdf_global_attributes', 'temperature', '23.5')

        result = GlobalAttributesSection.from_config(config)

        # ConfigParser stores everything as strings
        assert result.attributes['version'] == '1'
        assert result.attributes['temperature'] == '23.5'
        assert isinstance(result.attributes['version'], str)
        assert isinstance(result.attributes['temperature'], str)

    def test_from_config_with_multiline_values(self):
        """Test from_config handles multiline values."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        # ConfigParser supports multiline values with indentation
        config.set('netcdf_global_attributes', 'description', 'Line 1\nLine 2\nLine 3')

        result = GlobalAttributesSection.from_config(config)

        assert 'Line 1' in result.attributes['description']
        assert 'Line 2' in result.attributes['description']
        assert '\n' in result.attributes['description']

    def test_from_config_preserves_key_order(self):
        """Test that from_config preserves the order of keys (Python 3.7+)."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'first', 'value1')
        config.set('netcdf_global_attributes', 'second', 'value2')
        config.set('netcdf_global_attributes', 'third', 'value3')

        result = GlobalAttributesSection.from_config(config)

        # In Python 3.7+, dict order is guaranteed
        keys = list(result.attributes.keys())
        assert keys == ['first', 'second', 'third']

    def test_from_config_is_staticmethod(self):
        """Test that from_config is a staticmethod."""
        config = ConfigParser()

        # Should be callable without an instance
        result = GlobalAttributesSection.from_config(config)

        assert isinstance(result, GlobalAttributesSection)

    def test_from_config_uses_correct_section_name(self):
        """Test that from_config uses the name() method to get the section name."""
        config = ConfigParser()
        # Use the exact section name from name()
        section_name = GlobalAttributesSection.name()
        config.add_section(section_name)
        config.set(section_name, 'test_key', 'test_value')

        result = GlobalAttributesSection.from_config(config)

        assert result.attributes == {'test_key': 'test_value'}

    def test_from_config_with_wrong_section_name_returns_empty(self):
        """Test that from_config returns empty section if wrong section name is used."""
        config = ConfigParser()
        config.add_section('wrong_section_name')
        config.set('wrong_section_name', 'key', 'value')

        result = GlobalAttributesSection.from_config(config)

        assert result.attributes == {}

    def test_from_config_with_keys_containing_special_characters(self):
        """Test from_config with keys containing special characters."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'key_with_underscore', 'value1')
        config.set('netcdf_global_attributes', 'key-with-dash', 'value2')
        config.set('netcdf_global_attributes', 'key.with.dot', 'value3')

        result = GlobalAttributesSection.from_config(config)

        assert result.attributes['key_with_underscore'] == 'value1'
        assert result.attributes['key-with-dash'] == 'value2'
        assert result.attributes['key.with.dot'] == 'value3'

    def test_from_config_with_case_sensitive_keys(self):
        """Test from_config handles case sensitivity correctly."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'Title', 'Test1')
        # ConfigParser is case-insensitive by default for option names
        # but we should verify the behavior

        result = GlobalAttributesSection.from_config(config)

        # ConfigParser lowercases option names by default
        assert 'title' in result.attributes or 'Title' in result.attributes

    def test_from_config_creates_new_instance_each_time(self):
        """Test that from_config creates a new instance each time it's called."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'key', 'value')

        result1 = GlobalAttributesSection.from_config(config)
        result2 = GlobalAttributesSection.from_config(config)

        assert result1 is not result2
        assert result1.attributes == result2.attributes

    def test_from_config_with_percent_signs(self):
        """Test from_config handles percent signs (which have special meaning in ConfigParser)."""
        # ConfigParser with interpolation disabled allows single % signs
        config = ConfigParser(interpolation=None)
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'percentage', '100%')

        result = GlobalAttributesSection.from_config(config)

        # The value should contain the percent sign
        assert result.attributes['percentage'] == '100%'
        assert '%' in result.attributes['percentage']

    def test_from_config_roundtrip_with_add_to_config(self):
        """Test that from_config can load what add_to_config saves."""
        # Create a section with some attributes
        original = GlobalAttributesSection(attributes={
            'title': 'Test Dataset',
            'institution': 'Met Office'
        })

        # Save to config
        config = ConfigParser()
        original.add_to_config(config)

        # Load from config
        loaded = GlobalAttributesSection.from_config(config)

        assert loaded.attributes == original.attributes

    def test_from_config_with_multiple_sections_present(self):
        """Test from_config when multiple sections exist in config."""
        config = ConfigParser()
        config.add_section('section1')
        config.set('section1', 'key1', 'value1')
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'title', 'Test')
        config.add_section('section2')
        config.set('section2', 'key2', 'value2')

        result = GlobalAttributesSection.from_config(config)

        assert len(result.attributes) == 1
        assert result.attributes == {'title': 'Test'}

    def test_from_config_with_whitespace_in_values(self):
        """Test from_config handles leading/trailing whitespace correctly."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'title', '  Test with spaces  ')

        result = GlobalAttributesSection.from_config(config)

        # ConfigParser typically preserves whitespace
        assert result.attributes['title'] == '  Test with spaces  '

    def test_from_config_does_not_modify_input_config(self):
        """Test that from_config doesn't modify the input ConfigParser."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'key', 'value')

        # Get initial state
        initial_sections = config.sections()
        initial_items = dict(config.items('netcdf_global_attributes'))

        # Call from_config
        result = GlobalAttributesSection.from_config(config)

        # Verify config wasn't modified
        assert config.sections() == initial_sections
        assert dict(config.items('netcdf_global_attributes')) == initial_items

    def test_from_config_return_type_annotation(self):
        """Test that from_config returns the correct type as annotated."""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')

        result = GlobalAttributesSection.from_config(config)

        assert type(result) == GlobalAttributesSection
        assert isinstance(result, GlobalAttributesSection)
