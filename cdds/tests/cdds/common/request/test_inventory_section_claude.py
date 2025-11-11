"""
Tests for cdds.common.request.inventory_section module.

This module tests all functions and methods in the InventorySection class:
- inventory_defaults: function to get default inventory configuration
- __post_init__: validation method called on instance creation
- name: classmethod returning the section name
- items: property returning section items as dict
- from_config: staticmethod to load from ConfigParser
- from_rose_suite_info: staticmethod to load from RoseSuiteInfo
- add_to_config: method to add section to ConfigParser
"""

import pytest
import os
import tempfile
from configparser import ConfigParser
from unittest.mock import patch, MagicMock

from cdds.common.request.inventory_section import InventorySection, inventory_defaults
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, RoseSuiteArguments


class TestInventoryDefaults:
    """Test suite for inventory_defaults function."""

    def test_inventory_defaults_returns_dict(self):
        """Test that inventory_defaults returns a dictionary."""
        result = inventory_defaults()

        assert isinstance(result, dict)

    def test_inventory_defaults_contains_expected_keys(self):
        """Test that inventory_defaults returns all expected keys."""
        result = inventory_defaults()

        expected_keys = ['inventory_check']
        for key in expected_keys:
            assert key in result

    def test_inventory_defaults_has_correct_number_of_keys(self):
        """Test that inventory_defaults returns exactly the expected number of keys."""
        result = inventory_defaults()

        assert len(result) == 1

    def test_inventory_defaults_inventory_check_value(self):
        """Test that inventory_check has correct default value."""
        result = inventory_defaults()

        assert result['inventory_check'] is False

    def test_inventory_defaults_inventory_check_is_bool(self):
        """Test that inventory_check is a boolean type."""
        result = inventory_defaults()

        assert isinstance(result['inventory_check'], bool)

    def test_inventory_defaults_is_consistent(self):
        """Test that multiple calls return consistent defaults."""
        result1 = inventory_defaults()
        result2 = inventory_defaults()

        assert result1 == result2

    def test_inventory_defaults_returns_new_dict_each_time(self):
        """Test that inventory_defaults returns a new dict instance each time."""
        result1 = inventory_defaults()
        result2 = inventory_defaults()

        assert result1 is not result2

    def test_inventory_defaults_dict_is_mutable(self):
        """Test that the returned dict can be modified without affecting future calls."""
        result1 = inventory_defaults()
        result1['inventory_check'] = True
        result1['new_key'] = 'new_value'

        result2 = inventory_defaults()

        assert result2['inventory_check'] is False
        assert 'new_key' not in result2


class TestInventorySectionPostInit:
    """Test suite for InventorySection.__post_init__ method."""

    def test_post_init_succeeds_with_defaults(self):
        """Test that __post_init__ succeeds with default values."""
        section = InventorySection()

        assert section.inventory_check is False
        assert section.inventory_database_location == ''

    def test_post_init_succeeds_with_inventory_check_false(self):
        """Test that __post_init__ succeeds when inventory_check is False."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location=''
        )

        assert section.inventory_check is False

    def test_post_init_succeeds_with_inventory_check_false_and_empty_location(self):
        """Test that __post_init__ succeeds with inventory_check=False and empty location."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location=''
        )

        assert section.inventory_database_location == ''

    def test_post_init_succeeds_with_inventory_check_false_and_nonexistent_location(self):
        """Test that __post_init__ succeeds when inventory_check=False even with nonexistent location."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location='/nonexistent/path.db'
        )

        assert section.inventory_database_location == '/nonexistent/path.db'

    def test_post_init_succeeds_with_inventory_check_true_and_valid_file(self):
        """Test that __post_init__ succeeds when inventory_check=True and file exists."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write('test database content')
            temp_file = f.name

        try:
            section = InventorySection(
                inventory_check=True,
                inventory_database_location=temp_file
            )

            assert section.inventory_check is True
            assert section.inventory_database_location == temp_file
        finally:
            os.unlink(temp_file)

    def test_post_init_raises_when_inventory_check_true_and_file_missing(self):
        """Test that __post_init__ raises AttributeError when inventory_check=True but file doesn't exist."""
        with pytest.raises(AttributeError, match='inventory_database_location.*does not exist'):
            InventorySection(
                inventory_check=True,
                inventory_database_location='/nonexistent/database.db'
            )

    def test_post_init_succeeds_when_inventory_check_true_and_empty_location(self):
        """Test that __post_init__ succeeds when inventory_check=True but location is empty.

        Note: The file_validator returns True for empty paths, so this is valid behavior.
        """
        section = InventorySection(
            inventory_check=True,
            inventory_database_location=''
        )

        assert section.inventory_check is True
        assert section.inventory_database_location == ''

    def test_post_init_preserves_field_values(self):
        """Test that __post_init__ preserves all field values after validation."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location='/some/path.db'
        )

        assert section.inventory_check is False
        assert section.inventory_database_location == '/some/path.db'

    def test_post_init_with_boolean_true(self):
        """Test __post_init__ with explicit boolean True for inventory_check."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('content')
            temp_file = f.name

        try:
            section = InventorySection(
                inventory_check=True,
                inventory_database_location=temp_file
            )

            assert section.inventory_check is True
        finally:
            os.unlink(temp_file)

    def test_post_init_with_boolean_false(self):
        """Test __post_init__ with explicit boolean False for inventory_check."""
        section = InventorySection(inventory_check=False)

        assert section.inventory_check is False


class TestInventorySectionName:
    """Test suite for InventorySection.name() classmethod."""

    def test_name_returns_string(self):
        """Test that name() returns a string."""
        result = InventorySection.name()

        assert isinstance(result, str)

    def test_name_returns_inventory(self):
        """Test that name() returns 'inventory'."""
        result = InventorySection.name()

        assert result == 'inventory'

    def test_name_is_classmethod(self):
        """Test that name() can be called on the class."""
        result = InventorySection.name()

        assert result == 'inventory'

    def test_name_can_be_called_on_instance(self):
        """Test that name() can also be called on an instance."""
        section = InventorySection()
        result = section.name()

        assert result == 'inventory'

    def test_name_returns_consistent_value(self):
        """Test that name() returns the same value on multiple calls."""
        result1 = InventorySection.name()
        result2 = InventorySection.name()

        assert result1 == result2

    def test_name_is_lowercase(self):
        """Test that name() returns lowercase string."""
        result = InventorySection.name()

        assert result == result.lower()

    def test_name_has_no_spaces(self):
        """Test that name() returns string without spaces."""
        result = InventorySection.name()

        assert ' ' not in result


class TestInventorySectionItems:
    """Test suite for InventorySection.items property."""

    def test_items_returns_dict(self):
        """Test that items property returns a dictionary."""
        section = InventorySection()
        result = section.items

        assert isinstance(result, dict)

    def test_items_contains_inventory_check(self):
        """Test that items contains inventory_check field."""
        section = InventorySection()
        result = section.items

        assert 'inventory_check' in result

    def test_items_contains_inventory_database_location(self):
        """Test that items contains inventory_database_location field."""
        section = InventorySection()
        result = section.items

        assert 'inventory_database_location' in result

    def test_items_has_correct_number_of_fields(self):
        """Test that items returns all dataclass fields."""
        section = InventorySection()
        result = section.items

        # InventorySection has 2 fields: inventory_check, inventory_database_location
        assert len(result) == 2

    def test_items_reflects_current_values(self):
        """Test that items returns the current field values."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location='/path/to/db.db'
        )
        result = section.items

        assert result['inventory_check'] is False
        assert result['inventory_database_location'] == '/path/to/db.db'

    def test_items_with_default_values(self):
        """Test items property with default values."""
        section = InventorySection()
        result = section.items

        assert result['inventory_check'] is False
        assert result['inventory_database_location'] == ''

    def test_items_is_property(self):
        """Test that items is accessed as a property, not a method."""
        section = InventorySection()
        # Should be accessed without parentheses
        result = section.items

        assert isinstance(result, dict)

    def test_items_returns_new_dict_each_time(self):
        """Test that items returns a new dict instance each time (via asdict)."""
        section = InventorySection()
        result1 = section.items
        result2 = section.items

        # asdict creates new dicts each time
        assert result1 is not result2
        assert result1 == result2


class TestInventorySectionFromConfig:
    """Test suite for InventorySection.from_config() staticmethod."""

    def test_from_config_without_section_uses_defaults(self):
        """Test from_config returns defaults when section doesn't exist."""
        config = ConfigParser()

        result = InventorySection.from_config(config)

        assert isinstance(result, InventorySection)
        assert result.inventory_check is False
        assert result.inventory_database_location == ''

    def test_from_config_returns_correct_type(self):
        """Test that from_config returns an InventorySection instance."""
        config = ConfigParser()
        config.add_section('inventory')

        result = InventorySection.from_config(config)

        assert isinstance(result, InventorySection)
        assert type(result) == InventorySection

    def test_from_config_with_empty_section(self):
        """Test from_config when section exists but has no values."""
        config = ConfigParser()
        config.add_section('inventory')

        result = InventorySection.from_config(config)

        # Should use defaults
        assert result.inventory_check is False
        assert result.inventory_database_location == ''

    def test_from_config_with_inventory_check_false(self):
        """Test from_config with inventory_check set to false."""
        config = ConfigParser()
        config.add_section('inventory')
        config.set('inventory', 'inventory_check', 'false')

        result = InventorySection.from_config(config)

        assert result.inventory_check is False

    def test_from_config_with_inventory_check_true(self):
        """Test from_config with inventory_check set to true."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('test db')
            temp_file = f.name

        try:
            config = ConfigParser()
            config.add_section('inventory')
            config.set('inventory', 'inventory_check', 'true')
            config.set('inventory', 'inventory_database_location', temp_file)

            result = InventorySection.from_config(config)

            assert result.inventory_check is True
            assert result.inventory_database_location == temp_file
        finally:
            os.unlink(temp_file)

    def test_from_config_with_inventory_database_location(self):
        """Test from_config with inventory_database_location set."""
        config = ConfigParser()
        config.add_section('inventory')
        config.set('inventory', 'inventory_check', 'false')
        config.set('inventory', 'inventory_database_location', '/path/to/db.db')

        result = InventorySection.from_config(config)

        assert result.inventory_database_location == '/path/to/db.db'

    def test_from_config_with_case_insensitive_true(self):
        """Test from_config handles case-insensitive 'True'."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('test db')
            temp_file = f.name

        try:
            config = ConfigParser()
            config.add_section('inventory')
            config.set('inventory', 'inventory_check', 'True')
            config.set('inventory', 'inventory_database_location', temp_file)

            result = InventorySection.from_config(config)

            assert result.inventory_check is True
        finally:
            os.unlink(temp_file)

    def test_from_config_with_case_insensitive_false(self):
        """Test from_config handles case-insensitive 'False'."""
        config = ConfigParser()
        config.add_section('inventory')
        config.set('inventory', 'inventory_check', 'False')

        result = InventorySection.from_config(config)

        assert result.inventory_check is False

    @patch('cdds.common.request.inventory_section.do_pre_validations')
    def test_from_config_calls_pre_validations_when_section_exists(self, mock_validations):
        """Test from_config calls do_pre_validations when inventory section exists."""
        config = ConfigParser()
        config.add_section('inventory')

        result = InventorySection.from_config(config)

        mock_validations.assert_called_once_with(config, InventorySection)

    @patch('cdds.common.request.inventory_section.do_pre_validations')
    def test_from_config_does_not_call_pre_validations_when_no_section(self, mock_validations):
        """Test from_config doesn't call pre_validations when section doesn't exist."""
        config = ConfigParser()

        result = InventorySection.from_config(config)

        mock_validations.assert_not_called()

    def test_from_config_merges_config_with_defaults(self):
        """Test from_config merges config values with defaults."""
        config = ConfigParser()
        config.add_section('inventory')
        config.set('inventory', 'inventory_database_location', '/custom/path.db')
        # Don't set inventory_check, should come from defaults

        result = InventorySection.from_config(config)

        assert result.inventory_database_location == '/custom/path.db'
        assert result.inventory_check is False  # From defaults

    def test_from_config_uses_correct_section_name(self):
        """Test from_config uses the name() method to get the section name."""
        config = ConfigParser()
        section_name = InventorySection.name()
        config.add_section(section_name)
        config.set(section_name, 'inventory_check', 'false')

        result = InventorySection.from_config(config)

        assert result.inventory_check is False

    def test_from_config_with_wrong_section_name_returns_defaults(self):
        """Test that from_config returns defaults if wrong section name is used."""
        config = ConfigParser()
        config.add_section('wrong_section_name')
        config.set('wrong_section_name', 'inventory_check', 'true')

        result = InventorySection.from_config(config)

        # Without the 'inventory' section, defaults are used
        assert result.inventory_check is False

    def test_from_config_is_staticmethod(self):
        """Test that from_config is a staticmethod."""
        config = ConfigParser()
        config.add_section('inventory')

        # Should be callable without an instance
        result = InventorySection.from_config(config)

        assert isinstance(result, InventorySection)

    def test_from_config_creates_new_instance_each_time(self):
        """Test that from_config creates a new instance each time it's called."""
        config = ConfigParser()
        config.add_section('inventory')
        config.set('inventory', 'inventory_check', 'false')

        result1 = InventorySection.from_config(config)
        result2 = InventorySection.from_config(config)

        assert result1 is not result2
        assert result1.inventory_check == result2.inventory_check

    def test_from_config_does_not_modify_input_config(self):
        """Test that from_config doesn't modify the input ConfigParser."""
        config = ConfigParser()
        config.add_section('inventory')
        config.set('inventory', 'inventory_check', 'false')

        # Get initial state
        initial_sections = config.sections()
        initial_items = dict(config.items('inventory'))

        # Call from_config
        result = InventorySection.from_config(config)

        # Verify config wasn't modified
        assert config.sections() == initial_sections
        assert dict(config.items('inventory')) == initial_items

    def test_from_config_with_all_fields_set(self):
        """Test from_config with all possible fields set."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('test db')
            temp_file = f.name

        try:
            config = ConfigParser()
            config.add_section('inventory')
            config.set('inventory', 'inventory_check', 'true')
            config.set('inventory', 'inventory_database_location', temp_file)

            result = InventorySection.from_config(config)

            assert result.inventory_check is True
            assert result.inventory_database_location == temp_file
        finally:
            os.unlink(temp_file)

    def test_from_config_with_empty_string_values(self):
        """Test from_config handles empty string values correctly."""
        config = ConfigParser()
        config.add_section('inventory')
        config.set('inventory', 'inventory_database_location', '')

        result = InventorySection.from_config(config)

        assert result.inventory_database_location == ''

    def test_from_config_with_multiple_sections_present(self):
        """Test from_config when multiple sections exist in config."""
        config = ConfigParser()
        config.add_section('section1')
        config.set('section1', 'key1', 'value1')
        config.add_section('inventory')
        config.set('inventory', 'inventory_check', 'false')
        config.add_section('section2')
        config.set('section2', 'key2', 'value2')

        result = InventorySection.from_config(config)

        assert result.inventory_check is False

    def test_from_config_roundtrip_with_add_to_config(self):
        """Test that from_config can load what add_to_config saves."""
        original = InventorySection(
            inventory_check=False,
            inventory_database_location='/path/to/db.db'
        )

        # Save to config
        config = ConfigParser()
        original.add_to_config(config)

        # Load from config
        loaded = InventorySection.from_config(config)

        assert loaded.inventory_check == original.inventory_check
        assert loaded.inventory_database_location == original.inventory_database_location

    def test_from_config_ignores_other_sections(self):
        """Test that from_config only loads from the inventory section."""
        config = ConfigParser()
        config.add_section('other_section')
        config.set('other_section', 'inventory_check', 'true')
        config.add_section('inventory')
        config.set('inventory', 'inventory_check', 'false')

        result = InventorySection.from_config(config)

        assert result.inventory_check is False


class TestInventorySectionFromRoseSuiteInfo:
    """Test suite for InventorySection.from_rose_suite_info() staticmethod."""

    def test_from_rose_suite_info_returns_correct_type(self):
        """Test that from_rose_suite_info returns an InventorySection instance."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = InventorySection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, InventorySection)
        assert type(result) == InventorySection

    def test_from_rose_suite_info_uses_defaults(self):
        """Test that from_rose_suite_info uses default values."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = InventorySection.from_rose_suite_info(suite_info, arguments)

        # Should use defaults from inventory_defaults()
        assert result.inventory_check is False
        assert result.inventory_database_location == ''

    def test_from_rose_suite_info_ignores_suite_info_data(self):
        """Test that from_rose_suite_info ignores suite_info data."""
        suite_info = RoseSuiteInfo(data={'some_key': 'some_value'})
        arguments = RoseSuiteArguments()

        result = InventorySection.from_rose_suite_info(suite_info, arguments)

        # Should still use defaults
        assert result.inventory_check is False

    def test_from_rose_suite_info_ignores_arguments(self):
        """Test that from_rose_suite_info ignores arguments."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            branch='main',
            mass_data_class='crum'
        )

        result = InventorySection.from_rose_suite_info(suite_info, arguments)

        # Should still use defaults
        assert result.inventory_check is False

    def test_from_rose_suite_info_is_staticmethod(self):
        """Test that from_rose_suite_info is a staticmethod."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        # Should be callable without an instance
        result = InventorySection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, InventorySection)

    def test_from_rose_suite_info_creates_new_instance_each_time(self):
        """Test that from_rose_suite_info creates a new instance each time."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result1 = InventorySection.from_rose_suite_info(suite_info, arguments)
        result2 = InventorySection.from_rose_suite_info(suite_info, arguments)

        assert result1 is not result2
        assert result1.inventory_check == result2.inventory_check

    def test_from_rose_suite_info_with_empty_suite_info(self):
        """Test from_rose_suite_info with empty RoseSuiteInfo."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = InventorySection.from_rose_suite_info(suite_info, arguments)

        assert result.inventory_check is False
        assert result.inventory_database_location == ''

    def test_from_rose_suite_info_with_populated_suite_info(self):
        """Test from_rose_suite_info with populated RoseSuiteInfo (still uses defaults)."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31',
            'license': 'test_license'
        })
        arguments = RoseSuiteArguments()

        result = InventorySection.from_rose_suite_info(suite_info, arguments)

        # Inventory section doesn't use suite info, always uses defaults
        assert result.inventory_check is False

    def test_from_rose_suite_info_consistency(self):
        """Test that from_rose_suite_info produces consistent results."""
        suite_info1 = RoseSuiteInfo()
        arguments1 = RoseSuiteArguments()
        result1 = InventorySection.from_rose_suite_info(suite_info1, arguments1)

        suite_info2 = RoseSuiteInfo()
        arguments2 = RoseSuiteArguments()
        result2 = InventorySection.from_rose_suite_info(suite_info2, arguments2)

        assert result1.inventory_check == result2.inventory_check
        assert result1.inventory_database_location == result2.inventory_database_location


class TestInventorySectionAddToConfig:
    """Test suite for InventorySection.add_to_config() method."""

    def test_add_to_config_creates_section(self):
        """Test that add_to_config creates the inventory section."""
        section = InventorySection()
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('inventory')

    def test_add_to_config_returns_none(self):
        """Test that add_to_config returns None."""
        section = InventorySection()
        config = ConfigParser()

        result = section.add_to_config(config)

        assert result is None

    def test_add_to_config_uses_correct_section_name(self):
        """Test that add_to_config uses the section name from name() method."""
        section = InventorySection()
        config = ConfigParser()

        section.add_to_config(config)

        expected_section = InventorySection.name()
        assert config.has_section(expected_section)
        assert expected_section == 'inventory'

    def test_add_to_config_with_default_values(self):
        """Test add_to_config with default values."""
        section = InventorySection()
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('inventory')
        # False is falsy, so default should be used
        assert config.get('inventory', 'inventory_check') == 'False'
        # Empty string is falsy, so empty string should be stored
        assert config.get('inventory', 'inventory_database_location') == ''

    def test_add_to_config_with_inventory_check_true(self):
        """Test add_to_config with inventory_check set to True."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('test db')
            temp_file = f.name

        try:
            section = InventorySection(
                inventory_check=True,
                inventory_database_location=temp_file
            )
            config = ConfigParser()

            section.add_to_config(config)

            assert config.get('inventory', 'inventory_check') == 'True'
            assert config.get('inventory', 'inventory_database_location') == temp_file
        finally:
            os.unlink(temp_file)

    def test_add_to_config_with_inventory_check_false(self):
        """Test add_to_config with inventory_check set to False."""
        section = InventorySection(inventory_check=False)
        config = ConfigParser()

        section.add_to_config(config)

        # False is falsy, so default should be used
        assert config.get('inventory', 'inventory_check') == 'False'

    def test_add_to_config_with_database_location(self):
        """Test add_to_config with inventory_database_location set."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location='/path/to/database.db'
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('inventory', 'inventory_database_location') == '/path/to/database.db'

    def test_add_to_config_with_empty_database_location(self):
        """Test add_to_config with empty inventory_database_location."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location=''
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('inventory', 'inventory_database_location') == ''

    def test_add_to_config_modifies_config_in_place(self):
        """Test that add_to_config modifies the provided config in place."""
        section = InventorySection()
        config = ConfigParser()

        # Config initially has no sections
        assert len(config.sections()) == 0

        section.add_to_config(config)

        # Config now has the section
        assert len(config.sections()) == 1
        assert 'inventory' in config.sections()

    def test_add_to_config_with_existing_other_sections(self):
        """Test add_to_config when config already has other sections."""
        section = InventorySection()
        config = ConfigParser()
        config.add_section('other_section')
        config.set('other_section', 'key', 'value')

        section.add_to_config(config)

        # Both sections should exist
        assert config.has_section('other_section')
        assert config.has_section('inventory')
        assert config.get('other_section', 'key') == 'value'

    def test_add_to_config_raises_error_if_section_exists(self):
        """Test add_to_config raises error if inventory section already exists."""
        section = InventorySection()
        config = ConfigParser()
        config.add_section('inventory')

        # Should raise DuplicateSectionError
        with pytest.raises(Exception):
            section.add_to_config(config)

    def test_add_to_config_roundtrip_with_from_config(self):
        """Test roundtrip: add_to_config then from_config returns same values."""
        original = InventorySection(
            inventory_check=False,
            inventory_database_location='/path/to/db.db'
        )
        config = ConfigParser()

        # Add to config
        original.add_to_config(config)

        # Load from config
        loaded = InventorySection.from_config(config)

        assert loaded.inventory_check == original.inventory_check
        assert loaded.inventory_database_location == original.inventory_database_location

    def test_add_to_config_can_be_called_on_instance_only(self):
        """Test that add_to_config is an instance method, not a class method."""
        config = ConfigParser()

        # Should not be callable on the class
        with pytest.raises(TypeError):
            InventorySection.add_to_config(config)

    def test_add_to_config_does_not_modify_section(self):
        """Test that add_to_config doesn't modify the section's attributes."""
        original_check = False
        original_location = '/path/to/db.db'
        section = InventorySection(
            inventory_check=original_check,
            inventory_database_location=original_location
        )
        config = ConfigParser()

        section.add_to_config(config)

        # Attributes should remain unchanged
        assert section.inventory_check == original_check
        assert section.inventory_database_location == original_location

    def test_add_to_config_with_all_fields_set(self):
        """Test add_to_config with all InventorySection fields populated."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('test db')
            temp_file = f.name

        try:
            section = InventorySection(
                inventory_check=True,
                inventory_database_location=temp_file
            )
            config = ConfigParser()

            section.add_to_config(config)

            # Verify all fields are in config
            assert config.has_option('inventory', 'inventory_check')
            assert config.has_option('inventory', 'inventory_database_location')
        finally:
            os.unlink(temp_file)

    def test_add_to_config_with_special_characters_in_path(self):
        """Test add_to_config handles paths with special characters."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location='/path/with-dashes/and_underscores/db.db'
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('inventory', 'inventory_database_location') == '/path/with-dashes/and_underscores/db.db'

    def test_add_to_config_includes_all_dataclass_fields(self):
        """Test that add_to_config includes all dataclass fields."""
        section = InventorySection()
        config = ConfigParser()

        section.add_to_config(config)

        # Check that all expected fields are present
        expected_fields = ['inventory_check', 'inventory_database_location']

        for field in expected_fields:
            assert config.has_option('inventory', field), f"Field {field} is missing"

    def test_add_to_config_multiple_times_fails(self):
        """Test that calling add_to_config twice on same config fails."""
        section1 = InventorySection(inventory_check=False)
        section2 = InventorySection(inventory_check=True)
        config = ConfigParser()

        # First call succeeds
        section1.add_to_config(config)

        # Second call should fail because section already exists
        with pytest.raises(Exception):
            section2.add_to_config(config)

    def test_add_to_config_consistency_across_calls(self):
        """Test that add_to_config produces consistent output."""
        section = InventorySection(
            inventory_check=False,
            inventory_database_location='/path/to/db.db'
        )

        config1 = ConfigParser()
        section.add_to_config(config1)

        config2 = ConfigParser()
        section.add_to_config(config2)

        # Both configs should have identical content
        assert config1.get('inventory', 'inventory_check') == config2.get('inventory', 'inventory_check')
        assert config1.get('inventory', 'inventory_database_location') == config2.get('inventory', 'inventory_database_location')

    def test_add_to_config_uses_defaults_for_falsy_values(self):
        """Test that add_to_config uses defaults for falsy values."""
        section = InventorySection(
            inventory_check=False,  # Falsy, should use default
            inventory_database_location=''  # Empty string is falsy
        )
        config = ConfigParser()

        section.add_to_config(config)

        # False is in defaults, so default False should be used
        assert config.get('inventory', 'inventory_check') == 'False'
        # Empty database_location has no default, so empty string
        assert config.get('inventory', 'inventory_database_location') == ''
