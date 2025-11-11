"""
Tests for cdds.common.request.misc_section module.

This module tests the MiscSection class and misc_defaults function,
which handle miscellaneous configuration for the CDDS request system.
"""

import pytest
from configparser import ConfigParser
from unittest.mock import patch, Mock, MagicMock
from typing import Dict, Any

from cdds.common.request.misc_section import MiscSection, misc_defaults
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, RoseSuiteArguments
from cdds.common.plugins.grid import GridType
from cdds.common.plugins.base.base_grid import AtmosBaseGridInfo


class TestMiscDefaults:
    """Test suite for misc_defaults() function."""

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_misc_defaults_returns_dict(self, mock_plugin_store):
        """Test that misc_defaults returns a dictionary."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = misc_defaults('test_model')

        assert isinstance(result, dict)

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_misc_defaults_contains_expected_keys(self, mock_plugin_store):
        """Test that misc_defaults returns all expected keys."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = misc_defaults('test_model')

        expected_keys = ['atmos_timestep', 'use_proc_dir', 'no_overwrite', 'force_coordinate_rotation']
        for key in expected_keys:
            assert key in result

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_misc_defaults_has_correct_default_values(self, mock_plugin_store):
        """Test that misc_defaults sets correct default values."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 900
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = misc_defaults('test_model')

        assert result['atmos_timestep'] == 900
        assert result['use_proc_dir'] is True
        assert result['no_overwrite'] is False
        assert result['force_coordinate_rotation'] is False

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_misc_defaults_with_non_atmos_grid_info(self, mock_plugin_store):
        """Test that misc_defaults handles non-AtmosBaseGridInfo grid_info."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        # Not an instance of AtmosBaseGridInfo, so no atmos_timestep
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = misc_defaults('test_model')

        assert result['atmos_timestep'] is None
        assert result['use_proc_dir'] is True
        assert result['no_overwrite'] is False
        assert result['force_coordinate_rotation'] is False

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_misc_defaults_uses_plugin_atmos_grid_type(self, mock_plugin_store):
        """Test that misc_defaults requests ATMOS GridType from plugin."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 300
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = misc_defaults('specific_model')

        mock_plugin.grid_info.assert_called_once_with('specific_model', GridType.ATMOS)
        assert result['atmos_timestep'] == 300

    @patch('cdds.common.request.misc_section.PluginStore')
    def test_misc_defaults_with_different_model_id(self, mock_plugin_store):
        """Test that misc_defaults works with different model IDs."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 1200
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = misc_defaults('another_model')

        mock_plugin.grid_info.assert_called_once_with('another_model', GridType.ATMOS)
        assert result['atmos_timestep'] == 1200


class TestMiscSectionInit:
    """Test suite for MiscSection __post_init__ method."""

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_post_init_calls_validation(self, mock_validate):
        """Test that __post_init__ calls validate_misc_section."""
        mock_validate.return_value = None

        section = MiscSection()

        mock_validate.assert_called_once()
        # Check that the section itself was passed to validate
        call_args = mock_validate.call_args[0]
        assert call_args[0] is section

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_post_init_validation_raises_on_invalid_section(self, mock_validate):
        """Test that __post_init__ raises when validation fails."""
        mock_validate.side_effect = AttributeError('Invalid atmos_timestep')

        with pytest.raises(AttributeError, match='Invalid atmos_timestep'):
            MiscSection(atmos_timestep=-100)

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_post_init_allows_valid_section(self, mock_validate):
        """Test that __post_init__ allows creation of valid section."""
        mock_validate.return_value = None

        section = MiscSection(
            atmos_timestep=600,
            use_proc_dir=False,
            no_overwrite=True
        )

        assert section.atmos_timestep == 600
        assert section.use_proc_dir is False
        assert section.no_overwrite is True

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_post_init_with_defaults(self, mock_validate):
        """Test that __post_init__ works with default values."""
        mock_validate.return_value = None

        section = MiscSection()

        assert section.atmos_timestep is None
        assert section.use_proc_dir is True
        assert section.no_overwrite is False
        assert section.force_coordinate_rotation is False


class TestMiscSectionName:
    """Test suite for MiscSection.name() classmethod."""

    def test_name_returns_correct_string(self):
        """Test that name() returns the expected section name."""
        result = MiscSection.name()

        assert result == 'misc'

    def test_name_returns_string_type(self):
        """Test that name() returns a string type."""
        result = MiscSection.name()

        assert isinstance(result, str)

    def test_name_is_callable_without_instance(self):
        """Test that name() can be called as a classmethod without an instance."""
        result = MiscSection.name()

        assert result == 'misc'

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_name_is_callable_with_instance(self, mock_validate):
        """Test that name() can also be called on an instance."""
        mock_validate.return_value = None
        instance = MiscSection()
        result = instance.name()

        assert result == 'misc'

    def test_name_returns_non_empty_string(self):
        """Test that name() returns a non-empty string."""
        result = MiscSection.name()

        assert result != ''
        assert len(result) > 0

    def test_name_is_consistent_across_calls(self):
        """Test that name() returns the same value on multiple calls."""
        first_call = MiscSection.name()
        second_call = MiscSection.name()
        third_call = MiscSection.name()

        assert first_call == second_call == third_call

    def test_name_is_classmethod(self):
        """Test that name is defined as a classmethod."""
        assert isinstance(MiscSection.__dict__['name'], classmethod)


class TestMiscSectionItems:
    """Test suite for MiscSection.items property."""

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_items_returns_dict(self, mock_validate):
        """Test that items returns a dictionary."""
        mock_validate.return_value = None
        section = MiscSection()

        result = section.items

        assert isinstance(result, dict)

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_items_contains_all_dataclass_fields(self, mock_validate):
        """Test that items returns all dataclass fields."""
        mock_validate.return_value = None
        section = MiscSection()

        result = section.items

        expected_keys = ['atmos_timestep', 'use_proc_dir', 'no_overwrite', 'force_coordinate_rotation']
        for key in expected_keys:
            assert key in result

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_items_preserves_field_values(self, mock_validate):
        """Test that items preserves the values of fields."""
        mock_validate.return_value = None
        section = MiscSection(
            atmos_timestep=1200,
            use_proc_dir=False,
            no_overwrite=True,
            force_coordinate_rotation=True
        )

        result = section.items

        assert result['atmos_timestep'] == 1200
        assert result['use_proc_dir'] is False
        assert result['no_overwrite'] is True
        assert result['force_coordinate_rotation'] is True

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_items_is_property_not_method(self, mock_validate):
        """Test that items is accessed as a property, not called as a method."""
        mock_validate.return_value = None
        section = MiscSection()

        result = section.items

        assert isinstance(result, dict)
        assert isinstance(type(section).items, property)

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_items_returns_dict_with_string_keys(self, mock_validate):
        """Test that items returns a dict with string keys."""
        mock_validate.return_value = None
        section = MiscSection()

        result = section.items

        assert all(isinstance(k, str) for k in result.keys())

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_items_with_none_atmos_timestep(self, mock_validate):
        """Test that items handles None atmos_timestep correctly."""
        mock_validate.return_value = None
        section = MiscSection(atmos_timestep=None)

        result = section.items

        assert result['atmos_timestep'] is None


class TestMiscSectionFromConfig:
    """Test suite for MiscSection.from_config() staticmethod."""

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.do_pre_validations')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_config_returns_misc_section(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config returns a MiscSection instance."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.add_section('misc')

        result = MiscSection.from_config(config)

        assert isinstance(result, MiscSection)

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.do_pre_validations')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_config_uses_defaults_from_model_id(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config uses defaults based on model_id."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 900
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'specific_model')
        config.add_section('misc')

        result = MiscSection.from_config(config)

        assert result.atmos_timestep == 900
        assert result.use_proc_dir is True
        assert result.no_overwrite is False

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.do_pre_validations')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_config_without_misc_section_uses_defaults(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config uses defaults when misc section doesn't exist."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 300
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')

        result = MiscSection.from_config(config)

        assert isinstance(result, MiscSection)
        assert result.atmos_timestep == 300
        assert result.use_proc_dir is True

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.do_pre_validations')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_config_overrides_defaults_with_config_values(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config overrides defaults with values from config."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.add_section('misc')
        config.set('misc', 'atmos_timestep', '1200')
        config.set('misc', 'use_proc_dir', 'False')
        config.set('misc', 'no_overwrite', 'True')
        config.set('misc', 'force_coordinate_rotation', 'True')

        result = MiscSection.from_config(config)

        assert result.atmos_timestep == 1200
        assert result.use_proc_dir is False
        assert result.no_overwrite is True
        assert result.force_coordinate_rotation is True

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.do_pre_validations')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_config_calls_pre_validations_when_section_exists(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config calls pre-validations when misc section exists."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.add_section('misc')

        result = MiscSection.from_config(config)

        mock_pre_validate.assert_called_once_with(config, MiscSection)

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.do_pre_validations')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_config_does_not_call_pre_validations_when_section_missing(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config doesn't call pre-validations when misc section missing."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')

        result = MiscSection.from_config(config)

        mock_pre_validate.assert_not_called()

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.do_pre_validations')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_config_loads_types_correctly(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config correctly loads and converts config types."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.add_section('misc')
        config.set('misc', 'atmos_timestep', '1800')

        result = MiscSection.from_config(config)

        # Verify integer conversion
        assert isinstance(result.atmos_timestep, int)
        assert result.atmos_timestep == 1800


class TestMiscSectionFromRoseSuiteInfo:
    """Test suite for MiscSection.from_rose_suite_info() staticmethod."""

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_rose_suite_info_returns_misc_section(self, mock_validate, mock_plugin_store):
        """Test that from_rose_suite_info returns a MiscSection instance."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        suite_info = Mock(spec=RoseSuiteInfo)
        suite_info.data = {'model-id': 'test_model'}

        arguments = Mock(spec=RoseSuiteArguments)

        result = MiscSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, MiscSection)

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_rose_suite_info_uses_defaults_from_model_id(self, mock_validate, mock_plugin_store):
        """Test that from_rose_suite_info uses defaults based on model-id."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 1200
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        suite_info = Mock(spec=RoseSuiteInfo)
        suite_info.data = {'model-id': 'specific_model'}

        arguments = Mock(spec=RoseSuiteArguments)

        result = MiscSection.from_rose_suite_info(suite_info, arguments)

        assert result.atmos_timestep == 1200
        assert result.use_proc_dir is True
        assert result.no_overwrite is False
        assert result.force_coordinate_rotation is False

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_rose_suite_info_with_different_model_ids(self, mock_validate, mock_plugin_store):
        """Test that from_rose_suite_info works with different model IDs."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 900
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        suite_info = Mock(spec=RoseSuiteInfo)
        suite_info.data = {'model-id': 'another_model'}

        arguments = Mock(spec=RoseSuiteArguments)

        result = MiscSection.from_rose_suite_info(suite_info, arguments)

        mock_plugin.grid_info.assert_called_once_with('another_model', GridType.ATMOS)
        assert result.atmos_timestep == 900

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_from_rose_suite_info_with_non_atmos_grid(self, mock_validate, mock_plugin_store):
        """Test that from_rose_suite_info handles non-AtmosBaseGridInfo."""
        mock_plugin = Mock()
        mock_grid_info = Mock()  # Not AtmosBaseGridInfo
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        suite_info = Mock(spec=RoseSuiteInfo)
        suite_info.data = {'model-id': 'test_model'}

        arguments = Mock(spec=RoseSuiteArguments)

        result = MiscSection.from_rose_suite_info(suite_info, arguments)

        assert result.atmos_timestep is None
        assert result.use_proc_dir is True


class TestMiscSectionAddToConfig:
    """Test suite for MiscSection.add_to_config() method."""

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_add_to_config_adds_misc_section(self, mock_validate, mock_plugin_store):
        """Test that add_to_config adds a 'misc' section to config."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = MiscSection()
        config = ConfigParser()

        section.add_to_config(config, 'test_model')

        assert config.has_section('misc')

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_add_to_config_includes_all_fields(self, mock_validate, mock_plugin_store):
        """Test that add_to_config includes all fields in the config."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = MiscSection(
            atmos_timestep=1200,
            use_proc_dir=False,
            no_overwrite=True,
            force_coordinate_rotation=True
        )
        config = ConfigParser()

        section.add_to_config(config, 'test_model')

        assert config.has_option('misc', 'atmos_timestep')
        assert config.has_option('misc', 'use_proc_dir')
        assert config.has_option('misc', 'no_overwrite')
        assert config.has_option('misc', 'force_coordinate_rotation')

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_add_to_config_preserves_field_values(self, mock_validate, mock_plugin_store):
        """Test that add_to_config preserves field values in config."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = MiscSection(
            atmos_timestep=1800,
            use_proc_dir=True,
            no_overwrite=True,
            force_coordinate_rotation=True
        )
        config = ConfigParser()

        section.add_to_config(config, 'test_model')

        assert config.get('misc', 'atmos_timestep') == '1800'
        assert config.get('misc', 'use_proc_dir') == 'True'
        assert config.get('misc', 'no_overwrite') == 'True'
        assert config.get('misc', 'force_coordinate_rotation') == 'True'

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_add_to_config_uses_defaults_for_empty_fields(self, mock_validate, mock_plugin_store):
        """Test that add_to_config uses defaults for empty/None fields."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 900
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = MiscSection(atmos_timestep=None)
        config = ConfigParser()

        section.add_to_config(config, 'test_model')

        # None atmos_timestep should be replaced with default 900
        assert config.get('misc', 'atmos_timestep') == '900'

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_add_to_config_converts_bool_to_string(self, mock_validate, mock_plugin_store):
        """Test that add_to_config converts boolean values to strings."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = MiscSection(
            use_proc_dir=True,
            no_overwrite=False,
            force_coordinate_rotation=True
        )
        config = ConfigParser()

        section.add_to_config(config, 'test_model')

        # Boolean should be converted to string
        use_proc_dir_value = config.get('misc', 'use_proc_dir')
        no_overwrite_value = config.get('misc', 'no_overwrite')
        force_coord_value = config.get('misc', 'force_coordinate_rotation')

        assert isinstance(use_proc_dir_value, str)
        assert isinstance(no_overwrite_value, str)
        assert isinstance(force_coord_value, str)
        assert use_proc_dir_value == 'True'
        assert no_overwrite_value == 'False'
        assert force_coord_value == 'True'

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_add_to_config_with_different_model_ids(self, mock_validate, mock_plugin_store):
        """Test that add_to_config uses correct defaults for different model IDs."""
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 1500
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = MiscSection(atmos_timestep=None)
        config = ConfigParser()

        section.add_to_config(config, 'different_model')

        mock_plugin.grid_info.assert_called_once_with('different_model', GridType.ATMOS)
        assert config.get('misc', 'atmos_timestep') == '1500'

    @patch('cdds.common.request.misc_section.PluginStore')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_add_to_config_with_false_boolean_uses_default(self, mock_validate, mock_plugin_store):
        """Test that add_to_config replaces False boolean with defaults.

        Note: The _add_to_config_section method treats False as falsy (via 'not value'),
        so False values are replaced with defaults if available.
        """
        mock_plugin = Mock()
        mock_grid_info = Mock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 600
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        # Set use_proc_dir to False explicitly (default is True)
        section = MiscSection(use_proc_dir=False)
        config = ConfigParser()

        section.add_to_config(config, 'test_model')

        # False is treated as falsy and replaced with default True
        assert config.get('misc', 'use_proc_dir') == 'True'
