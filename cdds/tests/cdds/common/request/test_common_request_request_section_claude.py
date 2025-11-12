"""
Tests for cdds.common.request.request_section module.

This module tests the utility functions and Section abstract class:
- load_types: Type conversion function
- _is_float: Float validation function
- expand_paths: Batch path expansion function
- expand_path: Single path expansion function
- Section abstract class and its methods (tested via concrete implementation)
"""

import os
import pytest
import tempfile
from configparser import ConfigParser
from typing import Dict, Any
from unittest.mock import Mock, patch

from cdds.common.request.request_section import (
    load_types,
    _is_float,
    expand_paths,
    expand_path,
    Section
)
from cdds.common.request.misc_section import MiscSection


class TestLoadTypes:
    """Test suite for load_types function."""

    def test_load_types_returns_dict(self):
        """Test that load_types returns a dictionary."""
        input_dict = {'key': 'value'}
        result = load_types(input_dict)
        assert isinstance(result, dict)

    def test_load_types_with_empty_dict(self):
        """Test load_types with empty dictionary."""
        result = load_types({})
        assert result == {}

    def test_load_types_converts_integer_strings(self):
        """Test that numeric strings are converted to integers."""
        input_dict = {'age': '42', 'count': '100'}
        result = load_types(input_dict)
        assert result['age'] == 42
        assert result['count'] == 100
        assert isinstance(result['age'], int)
        assert isinstance(result['count'], int)

    def test_load_types_converts_float_strings(self):
        """Test that float strings are converted to floats."""
        input_dict = {'pi': '3.14', 'value': '2.5', 'scientific': '1.5e10'}
        result = load_types(input_dict)
        assert result['pi'] == 3.14
        assert result['value'] == 2.5
        assert result['scientific'] == 1.5e10
        assert isinstance(result['pi'], float)

    def test_load_types_converts_negative_numbers(self):
        """Test that negative numbers are converted correctly."""
        input_dict = {'neg_int': '-42', 'neg_float': '-3.14'}
        result = load_types(input_dict)
        assert result['neg_int'] == -42.0  # Due to _is_float, this becomes float
        assert result['neg_float'] == -3.14
        assert isinstance(result['neg_float'], float)

    def test_load_types_converts_boolean_true(self):
        """Test that 'true' strings are converted to boolean True."""
        input_dict = {'flag1': 'true', 'flag2': 'True', 'flag3': 'TRUE'}
        result = load_types(input_dict)
        assert result['flag1'] is True
        assert result['flag2'] is True
        assert result['flag3'] is True

    def test_load_types_converts_boolean_false(self):
        """Test that 'false' strings are converted to boolean False."""
        input_dict = {'flag1': 'false', 'flag2': 'False', 'flag3': 'FALSE'}
        result = load_types(input_dict)
        assert result['flag1'] is False
        assert result['flag2'] is False
        assert result['flag3'] is False

    def test_load_types_preserves_regular_strings(self):
        """Test that regular strings remain as strings."""
        input_dict = {'name': 'John', 'text': 'hello world'}
        result = load_types(input_dict)
        assert result['name'] == 'John'
        assert result['text'] == 'hello world'
        assert isinstance(result['name'], str)

    def test_load_types_handles_list_values_with_as_list(self):
        """Test that as_list parameter converts space-separated strings to lists."""
        input_dict = {'streams': 'ap4 ap5 ap6', 'items': 'a b c d'}
        result = load_types(input_dict, as_list=['streams', 'items'])
        assert result['streams'] == ['ap4', 'ap5', 'ap6']
        assert result['items'] == ['a', 'b', 'c', 'd']
        assert isinstance(result['streams'], list)

    def test_load_types_handles_empty_list_values(self):
        """Test that empty strings with as_list parameter become empty lists."""
        input_dict = {'streams': '', 'items': ''}
        result = load_types(input_dict, as_list=['streams', 'items'])
        assert result['streams'] == []
        assert result['items'] == []

    def test_load_types_handles_single_item_lists(self):
        """Test that single item strings become single-item lists."""
        input_dict = {'streams': 'ap4'}
        result = load_types(input_dict, as_list=['streams'])
        assert result['streams'] == ['ap4']

    def test_load_types_handles_date_keys_ending_with_date(self):
        """Test that keys ending with '_date' are parsed as TimePoints."""
        input_dict = {'start_date': '2020-01-01T00:00:00Z', 'end_date': '2020-12-31T23:59:59Z'}
        result = load_types(input_dict)
        # TimePointParser should parse these
        assert result['start_date'] is not None
        assert result['end_date'] is not None
        # Should not be strings anymore
        assert not isinstance(result['start_date'], str)

    def test_load_types_handles_date_keys_starting_with_branch_date(self):
        """Test that keys starting with 'branch_date_' are parsed as TimePoints."""
        input_dict = {'branch_date_model': '2020-01-01T00:00:00Z'}
        result = load_types(input_dict)
        assert result['branch_date_model'] is not None
        assert not isinstance(result['branch_date_model'], str)

    def test_load_types_handles_empty_date_values(self):
        """Test that empty date values remain as empty strings."""
        input_dict = {'start_date': '', 'end_date': ''}
        result = load_types(input_dict)
        assert result['start_date'] == ''
        assert result['end_date'] == ''

    def test_load_types_mixed_types(self):
        """Test load_types with mixed type values."""
        input_dict = {
            'name': 'test',
            'count': '42',
            'ratio': '3.14',
            'enabled': 'true',
            'streams': 'ap4 ap5',
            'start_date': '2020-01-01T00:00:00Z'
        }
        result = load_types(input_dict, as_list=['streams'])
        assert result['name'] == 'test'
        assert result['count'] == 42
        assert result['ratio'] == 3.14
        assert result['enabled'] is True
        assert result['streams'] == ['ap4', 'ap5']
        assert not isinstance(result['start_date'], str)

    def test_load_types_does_not_modify_original_dict(self):
        """Test that load_types does not modify the input dictionary."""
        input_dict = {'count': '42', 'name': 'test'}
        original_dict = input_dict.copy()
        load_types(input_dict)
        assert input_dict == original_dict

    def test_load_types_with_zero_string(self):
        """Test that '0' is converted to integer 0."""
        input_dict = {'zero': '0'}
        result = load_types(input_dict)
        assert result['zero'] == 0
        assert isinstance(result['zero'], int)

    def test_load_types_with_scientific_notation(self):
        """Test that scientific notation is converted to float."""
        input_dict = {'large': '1e10', 'small': '1e-5'}
        result = load_types(input_dict)
        assert result['large'] == 1e10
        assert result['small'] == 1e-5
        assert isinstance(result['large'], float)

    def test_load_types_with_special_strings(self):
        """Test that special strings remain as strings."""
        input_dict = {'uuid': 'u-ab123', 'path': '/path/to/file', 'url': 'https://example.com'}
        result = load_types(input_dict)
        assert result['uuid'] == 'u-ab123'
        assert result['path'] == '/path/to/file'
        assert result['url'] == 'https://example.com'

    def test_load_types_as_list_not_provided(self):
        """Test load_types when as_list parameter is not provided."""
        input_dict = {'streams': 'ap4 ap5'}
        result = load_types(input_dict)
        # Without as_list, it should remain as string
        assert result['streams'] == 'ap4 ap5'
        assert isinstance(result['streams'], str)

    def test_load_types_as_list_empty(self):
        """Test load_types with empty as_list parameter."""
        input_dict = {'streams': 'ap4 ap5'}
        result = load_types(input_dict, as_list=[])
        assert result['streams'] == 'ap4 ap5'
        assert isinstance(result['streams'], str)

    def test_load_types_handles_multi_space_separation(self):
        """Test that multiple spaces in lists are handled correctly."""
        input_dict = {'streams': 'ap4  ap5   ap6'}
        result = load_types(input_dict, as_list=['streams'])
        # split() handles multiple spaces by default
        assert 'ap4' in result['streams']
        assert 'ap5' in result['streams']
        assert 'ap6' in result['streams']


class TestIsFloat:
    """Test suite for _is_float function."""

    def test_is_float_with_valid_float_string(self):
        """Test _is_float returns True for valid float strings."""
        assert _is_float('3.14') is True
        assert _is_float('2.5') is True
        assert _is_float('0.001') is True

    def test_is_float_with_integer_string(self):
        """Test _is_float returns True for integer strings (they can be floats)."""
        assert _is_float('42') is True
        assert _is_float('0') is True
        assert _is_float('100') is True

    def test_is_float_with_negative_float(self):
        """Test _is_float returns True for negative float strings."""
        assert _is_float('-3.14') is True
        assert _is_float('-0.5') is True

    def test_is_float_with_negative_integer(self):
        """Test _is_float returns True for negative integer strings."""
        assert _is_float('-42') is True

    def test_is_float_with_scientific_notation(self):
        """Test _is_float returns True for scientific notation."""
        assert _is_float('1e10') is True
        assert _is_float('1.5e-5') is True
        assert _is_float('2E10') is True

    def test_is_float_with_invalid_string(self):
        """Test _is_float returns False for non-numeric strings."""
        assert _is_float('hello') is False
        assert _is_float('abc123') is False
        assert _is_float('not_a_number') is False

    def test_is_float_with_empty_string(self):
        """Test _is_float returns False for empty string."""
        assert _is_float('') is False

    def test_is_float_with_boolean_string(self):
        """Test _is_float returns False for boolean strings."""
        assert _is_float('true') is False
        assert _is_float('false') is False
        assert _is_float('True') is False

    def test_is_float_with_special_float_values(self):
        """Test _is_float with special float values."""
        assert _is_float('inf') is True
        assert _is_float('-inf') is True
        assert _is_float('nan') is True

    def test_is_float_with_whitespace(self):
        """Test _is_float with strings containing whitespace."""
        assert _is_float('  3.14  ') is True  # float() handles leading/trailing whitespace
        assert _is_float('3 .14') is False  # Space in the middle

    def test_is_float_with_zero(self):
        """Test _is_float with zero values."""
        assert _is_float('0') is True
        assert _is_float('0.0') is True
        assert _is_float('-0') is True

    def test_is_float_with_actual_float(self):
        """Test _is_float with actual float value (not string)."""
        assert _is_float(3.14) is True

    def test_is_float_with_actual_int(self):
        """Test _is_float with actual int value (not string)."""
        assert _is_float(42) is True

    def test_is_float_with_none(self):
        """Test _is_float with None value."""
        # float(None) raises TypeError, so _is_float should return False
        # However, the actual implementation may raise TypeError instead of catching it
        # Testing the actual behavior
        try:
            result = _is_float(None)
            assert result is False
        except TypeError:
            # If TypeError is raised, that's also valid behavior
            pass

    def test_is_float_with_leading_plus(self):
        """Test _is_float with leading plus sign."""
        assert _is_float('+3.14') is True
        assert _is_float('+42') is True


class TestExpandPaths:
    """Test suite for expand_paths function."""

    def test_expand_paths_expands_tilde(self):
        """Test that expand_paths expands tilde in paths."""
        test_dict = {'home_path': '~/test', 'other': 'value'}
        expand_paths(test_dict, ['home_path'])
        assert not test_dict['home_path'].startswith('~')
        assert os.path.isabs(test_dict['home_path'])

    def test_expand_paths_expands_environment_variables(self):
        """Test that expand_paths expands environment variables."""
        os.environ['TEST_VAR'] = '/test/path'
        test_dict = {'env_path': '$TEST_VAR/subdir', 'other': 'value'}
        expand_paths(test_dict, ['env_path'])
        assert '$TEST_VAR' not in test_dict['env_path']
        assert os.path.isabs(test_dict['env_path'])

    def test_expand_paths_makes_paths_absolute(self):
        """Test that expand_paths converts relative paths to absolute."""
        test_dict = {'rel_path': 'relative/path', 'other': 'value'}
        expand_paths(test_dict, ['rel_path'])
        assert os.path.isabs(test_dict['rel_path'])

    def test_expand_paths_modifies_dict_in_place(self):
        """Test that expand_paths modifies the dictionary in place."""
        test_dict = {'path': '~/test'}
        original_id = id(test_dict)
        expand_paths(test_dict, ['path'])
        assert id(test_dict) == original_id
        assert not test_dict['path'].startswith('~')

    def test_expand_paths_with_empty_path_keys(self):
        """Test expand_paths with empty path_keys list."""
        test_dict = {'path': '~/test'}
        original_path = test_dict['path']
        expand_paths(test_dict, [])
        assert test_dict['path'] == original_path

    def test_expand_paths_ignores_non_listed_keys(self):
        """Test that expand_paths only expands listed keys."""
        test_dict = {'path1': '~/test1', 'path2': '~/test2'}
        expand_paths(test_dict, ['path1'])
        assert not test_dict['path1'].startswith('~')
        assert test_dict['path2'] == '~/test2'  # Not expanded

    def test_expand_paths_handles_missing_keys(self):
        """Test that expand_paths handles keys not in dictionary."""
        test_dict = {'path1': '~/test1'}
        # Should not raise error for missing key
        expand_paths(test_dict, ['path1', 'nonexistent_key'])
        assert not test_dict['path1'].startswith('~')

    def test_expand_paths_handles_empty_dict(self):
        """Test expand_paths with empty dictionary."""
        test_dict = {}
        expand_paths(test_dict, ['some_key'])
        assert test_dict == {}

    def test_expand_paths_handles_none_values(self):
        """Test expand_paths with None values."""
        test_dict = {'path': None}
        expand_paths(test_dict, ['path'])
        # None is falsy, so should not be expanded
        assert test_dict['path'] is None

    def test_expand_paths_handles_empty_string_values(self):
        """Test expand_paths with empty string values."""
        test_dict = {'path': ''}
        expand_paths(test_dict, ['path'])
        # Empty string is falsy, so should not be expanded
        assert test_dict['path'] == ''

    def test_expand_paths_multiple_keys(self):
        """Test expand_paths with multiple path keys."""
        test_dict = {'path1': '~/test1', 'path2': '~/test2', 'path3': '~/test3'}
        expand_paths(test_dict, ['path1', 'path2', 'path3'])
        assert not test_dict['path1'].startswith('~')
        assert not test_dict['path2'].startswith('~')
        assert not test_dict['path3'].startswith('~')

    def test_expand_paths_preserves_absolute_paths(self):
        """Test that expand_paths preserves already absolute paths."""
        test_dict = {'path': '/absolute/path'}
        expand_paths(test_dict, ['path'])
        assert test_dict['path'] == os.path.abspath('/absolute/path')


class TestExpandPath:
    """Test suite for expand_path function."""

    def test_expand_path_expands_tilde(self):
        """Test that expand_path expands tilde to home directory."""
        result = expand_path('~/test')
        assert not result.startswith('~')
        assert os.path.isabs(result)

    def test_expand_path_expands_environment_variables(self):
        """Test that expand_path expands environment variables."""
        os.environ['TEST_VAR'] = '/test/path'
        result = expand_path('$TEST_VAR/subdir')
        assert '$TEST_VAR' not in result
        assert 'test/path' in result or 'test\\path' in result

    def test_expand_path_makes_relative_path_absolute(self):
        """Test that expand_path converts relative paths to absolute."""
        result = expand_path('relative/path')
        assert os.path.isabs(result)

    def test_expand_path_preserves_absolute_path(self):
        """Test that expand_path preserves already absolute paths."""
        result = expand_path('/absolute/path')
        assert result == os.path.abspath('/absolute/path')

    def test_expand_path_handles_current_directory(self):
        """Test that expand_path handles current directory notation."""
        result = expand_path('./test')
        assert os.path.isabs(result)

    def test_expand_path_handles_parent_directory(self):
        """Test that expand_path handles parent directory notation."""
        result = expand_path('../test')
        assert os.path.isabs(result)

    def test_expand_path_with_multiple_env_vars(self):
        """Test expand_path with multiple environment variables."""
        os.environ['VAR1'] = '/path1'
        os.environ['VAR2'] = 'path2'
        result = expand_path('$VAR1/$VAR2/file')
        assert '$VAR1' not in result
        assert '$VAR2' not in result

    def test_expand_path_returns_string(self):
        """Test that expand_path always returns a string."""
        result = expand_path('~/test')
        assert isinstance(result, str)

    def test_expand_path_with_empty_string(self):
        """Test expand_path with empty string."""
        result = expand_path('')
        assert isinstance(result, str)
        assert os.path.isabs(result)

    def test_expand_path_idempotent(self):
        """Test that expand_path is idempotent (running twice gives same result)."""
        path = '~/test/path'
        result1 = expand_path(path)
        result2 = expand_path(result1)
        assert result1 == result2


class TestSection:
    """Test suite for Section abstract class using MiscSection as concrete implementation."""

    def test_section_name_returns_string(self):
        """Test that Section.name() returns a string."""
        name = MiscSection.name()
        assert isinstance(name, str)
        assert name == 'misc'

    def test_section_name_is_classmethod(self):
        """Test that Section.name() is a class method."""
        # Should be callable on class, not requiring instance
        name = MiscSection.name()
        assert name == 'misc'

    def test_section_items_returns_dict(self):
        """Test that Section.items property returns a dictionary."""
        section = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True,
            no_overwrite=False
        )
        items = section.items
        assert isinstance(items, dict)

    def test_section_items_is_property(self):
        """Test that Section.items is a property, not a method."""
        section = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True,
            no_overwrite=False
        )
        # Should be accessible as property, not callable
        items = section.items
        assert isinstance(items, dict)

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_section_from_config_returns_section_instance(self, mock_plugin_store):
        """Test that Section.from_config() returns a Section instance."""
        # Mock the plugin store
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.atmos_timestep = 3600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.add_section('misc')
        config.set('misc', 'atmos_timestep', '3600')
        config.set('misc', 'use_proc_dir', 'true')

        section = MiscSection.from_config(config)
        assert isinstance(section, Section)
        assert isinstance(section, MiscSection)

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_section_from_config_is_staticmethod(self, mock_plugin_store):
        """Test that Section.from_config() is a static method."""
        # Mock the plugin store
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.atmos_timestep = 3600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.add_section('misc')
        config.set('misc', 'atmos_timestep', '3600')

        # Should be callable on class
        section = MiscSection.from_config(config)
        assert isinstance(section, MiscSection)

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_section_add_to_config_modifies_config(self, mock_plugin_store):
        """Test that Section.add_to_config() modifies ConfigParser in place."""
        # Mock the plugin store
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.atmos_timestep = 3600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        section = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True
        )
        config = ConfigParser()

        section.add_to_config(config, 'test_model')

        assert config.has_section('misc')
        assert config.get('misc', 'atmos_timestep') == '3600'

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_section_add_to_config_returns_none(self, mock_plugin_store):
        """Test that Section.add_to_config() returns None."""
        # Mock the plugin store
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.atmos_timestep = 3600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        section = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True
        )
        config = ConfigParser()

        result = section.add_to_config(config, 'test_model')

        assert result is None

    def test_section_add_to_config_section_uses_correct_name(self):
        """Test that _add_to_config_section uses provided section name."""
        section = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True
        )
        config = ConfigParser()

        # Use the protected method with a custom section name
        section._add_to_config_section(config, 'custom_section')

        assert config.has_section('custom_section')

    def test_section_add_to_config_section_with_defaults(self):
        """Test that _add_to_config_section applies defaults for empty values."""
        section = MiscSection(
            atmos_timestep=None,  # None, should use default if provided
            use_proc_dir=True
        )
        config = ConfigParser()
        defaults = {'atmos_timestep': 1800, 'use_proc_dir': False}

        section._add_to_config_section(config, 'test_section', defaults)

        # None is falsy, so default should be used
        assert config.get('test_section', 'atmos_timestep') == '1800'

    def test_section_add_to_config_section_with_list_values(self):
        """Test that _add_to_config_section converts lists to space-separated strings."""
        # Create a mock section with a list attribute
        section = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True
        )

        # Manually add a list to items for testing
        original_items = section.items
        test_items = original_items.copy()
        test_items['test_list'] = ['item1', 'item2', 'item3']

        # Mock the items property to return our test items
        with patch.object(MiscSection, 'items', new_callable=lambda: property(lambda self: test_items)):
            section_with_list = MiscSection(
                atmos_timestep=3600,
                use_proc_dir=True
            )
            config = ConfigParser()
            section_with_list._add_to_config_section(config, 'test_section')

            assert config.get('test_section', 'test_list') == 'item1 item2 item3'

    def test_section_add_to_config_section_with_empty_list(self):
        """Test that _add_to_config_section handles empty lists."""
        section = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True
        )

        # Add empty list to items
        original_items = section.items
        test_items = original_items.copy()
        test_items['test_list'] = []

        with patch.object(MiscSection, 'items', new_callable=lambda: property(lambda self: test_items)):
            section_with_empty_list = MiscSection(
                atmos_timestep=3600,
                use_proc_dir=True
            )
            config = ConfigParser()
            defaults = {'test_list': 'default1 default2'}
            section_with_empty_list._add_to_config_section(config, 'test_section', defaults)

            # Empty list is falsy, so default should be used
            assert config.get('test_section', 'test_list') == 'default1 default2'

    def test_section_add_to_config_section_converts_non_string_values(self):
        """Test that _add_to_config_section converts non-string values to strings."""
        section = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True  # Boolean value
        )
        config = ConfigParser()

        section._add_to_config_section(config, 'test_section')

        # Boolean should be converted to string
        assert config.get('test_section', 'use_proc_dir') == 'True'

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_section_roundtrip_from_config_to_config(self, mock_plugin_store):
        """Test roundtrip: create section, add_to_config, then from_config."""
        # Mock the plugin store
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.atmos_timestep = 3600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        original = MiscSection(
            atmos_timestep=3600,
            use_proc_dir=True,
            no_overwrite=False
        )
        config = ConfigParser()

        # Add metadata section required for from_config
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')

        # Add to config
        original.add_to_config(config, 'test_model')

        # Load from config
        loaded = MiscSection.from_config(config)

        assert loaded.atmos_timestep == original.atmos_timestep
        assert loaded.use_proc_dir == original.use_proc_dir
        assert loaded.no_overwrite == original.no_overwrite
