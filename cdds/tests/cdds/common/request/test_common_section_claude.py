"""
Tests for cdds.common.request.common_section module.

This module tests the CommonSection class and related functions including:
- common_defaults function
- __post_init__ method
- name classmethod
- items property
- from_config staticmethod
- from_rose_suite_info staticmethod
- add_to_config method
- is_relaxed_cmor method
"""

import os
import pytest
from configparser import ConfigParser
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any

from cdds.common.request.common_section import CommonSection, common_defaults
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, RoseSuiteArguments


class TestCommonDefaults:
    """Test suite for common_defaults function."""

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    def test_common_defaults_returns_dict(self, mock_plugin_store):
        """Test that common_defaults returns a dictionary."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = common_defaults('test_model', 'test_exp', 'r1i1p1f1')

        assert isinstance(result, dict)

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    def test_common_defaults_contains_expected_keys(self, mock_plugin_store):
        """Test that common_defaults returns all expected keys."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = common_defaults('test_model', 'test_exp', 'r1i1p1f1')

        expected_keys = [
            'force_plugin', 'external_plugin', 'external_plugin_location',
            'log_level', 'mip_table_dir', 'mode', 'root_ancil_dir',
            'root_hybrid_heights_dir', 'root_replacement_coordinates_dir',
            'sites_file', 'standard_names_dir', 'standard_names_version',
            'simulation', 'workflow_basename'
        ]
        for key in expected_keys:
            assert key in result

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    def test_common_defaults_workflow_basename_format(self, mock_plugin_store):
        """Test that workflow_basename is formatted correctly."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = common_defaults('model1', 'exp2', 'r3i4p5f6')

        assert result['workflow_basename'] == 'model1_exp2_r3i4p5f6'

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    def test_common_defaults_uses_cdds_etc_env_var(self, mock_plugin_store):
        """Test that common_defaults uses CDDS_ETC environment variable."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = common_defaults('test_model', 'test_exp', 'r1i1p1f1')

        assert result['root_ancil_dir'].startswith('/test/cdds/etc')
        assert result['root_hybrid_heights_dir'].startswith('/test/cdds/etc')
        assert result['root_replacement_coordinates_dir'].startswith('/test/cdds/etc')
        assert result['sites_file'].startswith('/test/cdds/etc')
        assert result['standard_names_dir'].startswith('/test/cdds/etc')

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    def test_common_defaults_uses_plugin_mip_table_dir(self, mock_plugin_store):
        """Test that common_defaults gets mip_table_dir from plugin."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/custom/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = common_defaults('test_model', 'test_exp', 'r1i1p1f1')

        assert result['mip_table_dir'] == '/custom/mip/tables'

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    def test_common_defaults_has_correct_default_values(self, mock_plugin_store):
        """Test that common_defaults sets correct default values."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = common_defaults('test_model', 'test_exp', 'r1i1p1f1')

        assert result['force_plugin'] == ''
        assert result['external_plugin'] == ''
        assert result['external_plugin_location'] == ''
        assert result['log_level'] == 'INFO'
        assert result['mode'] == 'strict'
        assert result['standard_names_version'] == 'latest'
        assert result['simulation'] is False

    @patch.dict(os.environ, {'CDDS_ETC': '/my/custom/path'})
    @patch('cdds.common.request.common_section.PluginStore')
    def test_common_defaults_with_different_env_var(self, mock_plugin_store):
        """Test that common_defaults adapts to different CDDS_ETC values."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = common_defaults('test_model', 'test_exp', 'r1i1p1f1')

        assert '/my/custom/path' in result['root_ancil_dir']
        assert '/my/custom/path' in result['sites_file']


class TestCommonSectionInit:
    """Test suite for CommonSection __post_init__ method."""

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_post_init_calls_validation(self, mock_validate):
        """Test that __post_init__ calls validate_common_section."""
        mock_validate.return_value = None

        section = CommonSection(
            mode='strict',
            workflow_basename='test_workflow'
        )

        mock_validate.assert_called_once()
        # Check that the section itself was passed to validate
        call_args = mock_validate.call_args[0]
        assert call_args[0] is section

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_post_init_validation_raises_on_invalid_section(self, mock_validate):
        """Test that __post_init__ raises when validation fails."""
        mock_validate.side_effect = AttributeError('Invalid section')

        with pytest.raises(AttributeError, match='Invalid section'):
            CommonSection(
                mode='invalid_mode',
                workflow_basename='test_workflow'
            )

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_post_init_allows_valid_section(self, mock_validate):
        """Test that __post_init__ allows creation of valid section."""
        mock_validate.return_value = None

        section = CommonSection(
            mode='strict',
            workflow_basename='test_workflow',
            log_level='DEBUG'
        )

        assert section.mode == 'strict'
        assert section.workflow_basename == 'test_workflow'
        assert section.log_level == 'DEBUG'


class TestCommonSectionName:
    """Test suite for CommonSection.name() classmethod."""

    def test_name_returns_correct_string(self):
        """Test that name() returns the expected section name."""
        result = CommonSection.name()

        assert result == 'common'

    def test_name_returns_string_type(self):
        """Test that name() returns a string type."""
        result = CommonSection.name()

        assert isinstance(result, str)

    def test_name_is_callable_without_instance(self):
        """Test that name() can be called as a classmethod without an instance."""
        result = CommonSection.name()

        assert result == 'common'

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_name_is_callable_with_instance(self, mock_validate):
        """Test that name() can also be called on an instance."""
        mock_validate.return_value = None
        instance = CommonSection(mode='strict')
        result = instance.name()

        assert result == 'common'

    def test_name_returns_non_empty_string(self):
        """Test that name() returns a non-empty string."""
        result = CommonSection.name()

        assert result != ''
        assert len(result) > 0

    def test_name_is_consistent_across_calls(self):
        """Test that name() returns the same value on multiple calls."""
        first_call = CommonSection.name()
        second_call = CommonSection.name()
        third_call = CommonSection.name()

        assert first_call == second_call == third_call

    def test_name_is_classmethod(self):
        """Test that name is defined as a classmethod."""
        assert isinstance(CommonSection.__dict__['name'], classmethod)


class TestCommonSectionItems:
    """Test suite for CommonSection.items property."""

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_items_returns_dict(self, mock_validate):
        """Test that items returns a dictionary."""
        mock_validate.return_value = None
        section = CommonSection(mode='strict', workflow_basename='test')

        result = section.items

        assert isinstance(result, dict)

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_items_contains_all_dataclass_fields(self, mock_validate):
        """Test that items returns all dataclass fields."""
        mock_validate.return_value = None
        section = CommonSection(
            mode='strict',
            workflow_basename='test',
            log_level='DEBUG'
        )

        result = section.items

        expected_keys = [
            'force_plugin', 'external_plugin', 'external_plugin_location',
            'mip_table_dir', 'mode', 'package', 'workflow_basename',
            'root_proc_dir', 'root_data_dir', 'root_ancil_dir',
            'root_hybrid_heights_dir', 'root_replacement_coordinates_dir',
            'sites_file', 'standard_names_version', 'standard_names_dir',
            'simulation', 'log_level'
        ]
        for key in expected_keys:
            assert key in result

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_items_preserves_field_values(self, mock_validate):
        """Test that items preserves the values of fields."""
        mock_validate.return_value = None
        section = CommonSection(
            mode='relaxed',
            workflow_basename='my_workflow',
            log_level='WARNING',
            simulation=True
        )

        result = section.items

        assert result['mode'] == 'relaxed'
        assert result['workflow_basename'] == 'my_workflow'
        assert result['log_level'] == 'WARNING'
        assert result['simulation'] is True

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_items_is_property_not_method(self, mock_validate):
        """Test that items is accessed as a property, not called as a method."""
        mock_validate.return_value = None
        section = CommonSection(mode='strict')

        result = section.items

        assert isinstance(result, dict)
        assert isinstance(type(section).items, property)

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_items_returns_dict_with_string_keys(self, mock_validate):
        """Test that items returns a dict with string keys."""
        mock_validate.return_value = None
        section = CommonSection(mode='strict')

        result = section.items

        assert all(isinstance(k, str) for k in result.keys())


class TestCommonSectionFromConfig:
    """Test suite for CommonSection.from_config() staticmethod."""

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.do_pre_validations')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_from_config_returns_common_section(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config returns a CommonSection instance."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.set('metadata', 'variant_label', 'r1i1p1f1')
        config.set('metadata', 'experiment_id', 'test_exp')
        config.add_section('common')

        result = CommonSection.from_config(config)

        assert isinstance(result, CommonSection)

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.do_pre_validations')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_from_config_uses_metadata_experiment_id(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config uses experiment_id from metadata section."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.set('metadata', 'variant_label', 'r1i1p1f1')
        config.set('metadata', 'experiment_id', 'historical')
        config.add_section('common')

        result = CommonSection.from_config(config)

        assert 'historical' in result.workflow_basename

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.do_pre_validations')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_from_config_uses_driving_experiment_id_fallback(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config uses driving_experiment_id when experiment_id not available."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.set('metadata', 'variant_label', 'r1i1p1f1')
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'driving_experiment_id', 'ssp585')
        config.add_section('common')

        result = CommonSection.from_config(config)

        assert 'ssp585' in result.workflow_basename

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.do_pre_validations')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_from_config_defaults_to_none_experiment_id(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config defaults to 'none' when no experiment_id is available."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.set('metadata', 'variant_label', 'r1i1p1f1')
        config.add_section('common')

        result = CommonSection.from_config(config)

        assert 'none' in result.workflow_basename

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.do_pre_validations')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_from_config_overrides_defaults_with_config_values(self, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config overrides defaults with values from config."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.set('metadata', 'variant_label', 'r1i1p1f1')
        config.set('metadata', 'experiment_id', 'test_exp')
        config.add_section('common')
        config.set('common', 'mode', 'relaxed')
        config.set('common', 'log_level', 'DEBUG')
        config.set('common', 'simulation', 'True')

        result = CommonSection.from_config(config)

        assert result.mode == 'relaxed'
        assert result.log_level == 'DEBUG'
        assert result.simulation is True

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.do_pre_validations')
    @patch('cdds.common.request.common_section.validate_common_section')
    @patch('cdds.common.request.common_section.expand_paths')
    def test_from_config_expands_path_fields(self, mock_expand_paths, mock_validate, mock_pre_validate, mock_plugin_store):
        """Test that from_config expands path fields."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_pre_validate.return_value = None
        mock_expand_paths.return_value = None

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'test_model')
        config.set('metadata', 'variant_label', 'r1i1p1f1')
        config.set('metadata', 'experiment_id', 'test_exp')
        config.add_section('common')
        config.set('common', 'root_proc_dir', '~/proc')
        config.set('common', 'root_data_dir', '~/data')

        result = CommonSection.from_config(config)

        # expand_paths should have been called once
        mock_expand_paths.assert_called_once()


class TestCommonSectionFromRoseSuiteInfo:
    """Test suite for CommonSection.from_rose_suite_info() staticmethod."""

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    @patch('cdds.common.request.common_section.expand_path')
    def test_from_rose_suite_info_returns_common_section(self, mock_expand_path, mock_validate, mock_plugin_store):
        """Test that from_rose_suite_info returns a CommonSection instance."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_expand_path.side_effect = lambda x: x

        suite_info = Mock(spec=RoseSuiteInfo)
        suite_info.data = {
            'model-id': 'test_model',
            'experiment-id': 'test_exp',
            'variant-id': 'r1i1p1f1'
        }
        suite_info.mip_table_dir.return_value = '/suite/mip/tables'

        arguments = Mock(spec=RoseSuiteArguments)
        arguments.external_plugin = 'my_plugin'
        arguments.external_plugin_location = '/path/to/plugin'
        arguments.package = 'my_package'
        arguments.root_proc_dir = '/proc/dir'
        arguments.root_data_dir = '/data/dir'

        result = CommonSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, CommonSection)

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    @patch('cdds.common.request.common_section.expand_path')
    def test_from_rose_suite_info_uses_suite_info_data(self, mock_expand_path, mock_validate, mock_plugin_store):
        """Test that from_rose_suite_info uses data from suite_info."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_expand_path.side_effect = lambda x: x

        suite_info = Mock(spec=RoseSuiteInfo)
        suite_info.data = {
            'model-id': 'my_model',
            'experiment-id': 'my_experiment',
            'variant-id': 'r2i3p4f5'
        }
        suite_info.mip_table_dir.return_value = '/suite/mip/tables'

        arguments = Mock(spec=RoseSuiteArguments)
        arguments.external_plugin = ''
        arguments.external_plugin_location = ''
        arguments.package = ''
        arguments.root_proc_dir = '/proc'
        arguments.root_data_dir = '/data'

        result = CommonSection.from_rose_suite_info(suite_info, arguments)

        assert 'my_model_my_experiment_r2i3p4f5' in result.workflow_basename

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    @patch('cdds.common.request.common_section.expand_path')
    def test_from_rose_suite_info_sets_fields_from_arguments(self, mock_expand_path, mock_validate, mock_plugin_store):
        """Test that from_rose_suite_info sets fields from arguments."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_expand_path.side_effect = lambda x: f'/expanded{x}'

        suite_info = Mock(spec=RoseSuiteInfo)
        suite_info.data = {
            'model-id': 'test_model',
            'experiment-id': 'test_exp',
            'variant-id': 'r1i1p1f1'
        }
        suite_info.mip_table_dir.return_value = '/custom/mip/tables'

        arguments = Mock(spec=RoseSuiteArguments)
        arguments.external_plugin = 'custom_plugin'
        arguments.external_plugin_location = '/custom/plugin/path'
        arguments.package = 'custom_package'
        arguments.root_proc_dir = '/custom/proc'
        arguments.root_data_dir = '/custom/data'

        result = CommonSection.from_rose_suite_info(suite_info, arguments)

        assert result.external_plugin == 'custom_plugin'
        # external_plugin_location is NOT expanded - only root_proc_dir and root_data_dir are
        assert result.external_plugin_location == '/custom/plugin/path'
        assert result.package == 'custom_package'
        assert result.root_proc_dir == '/expanded/custom/proc'
        assert result.root_data_dir == '/expanded/custom/data'
        assert result.mip_table_dir == '/custom/mip/tables'

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    @patch('cdds.common.request.common_section.expand_path')
    def test_from_rose_suite_info_expands_paths(self, mock_expand_path, mock_validate, mock_plugin_store):
        """Test that from_rose_suite_info expands root_proc_dir and root_data_dir."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None
        mock_expand_path.side_effect = lambda x: f'/abs{x}'

        suite_info = Mock(spec=RoseSuiteInfo)
        suite_info.data = {
            'model-id': 'test_model',
            'experiment-id': 'test_exp',
            'variant-id': 'r1i1p1f1'
        }
        suite_info.mip_table_dir.return_value = '/suite/mip/tables'

        arguments = Mock(spec=RoseSuiteArguments)
        arguments.external_plugin = ''
        arguments.external_plugin_location = ''
        arguments.package = ''
        arguments.root_proc_dir = '~/proc'
        arguments.root_data_dir = '~/data'

        result = CommonSection.from_rose_suite_info(suite_info, arguments)

        # expand_path should be called at least twice (for root_proc_dir and root_data_dir)
        assert mock_expand_path.call_count >= 2
        assert result.root_proc_dir == '/abs~/proc'
        assert result.root_data_dir == '/abs~/data'


class TestCommonSectionAddToConfig:
    """Test suite for CommonSection.add_to_config() method."""

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_add_to_config_adds_common_section(self, mock_validate, mock_plugin_store):
        """Test that add_to_config adds a 'common' section to config."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = CommonSection(mode='strict', workflow_basename='test')
        config = ConfigParser()

        section.add_to_config(config, 'model1', 'exp1', 'r1i1p1f1')

        assert config.has_section('common')

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_add_to_config_includes_all_fields(self, mock_validate, mock_plugin_store):
        """Test that add_to_config includes all fields in the config."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = CommonSection(
            mode='relaxed',
            workflow_basename='test_workflow',
            log_level='DEBUG',
            simulation=True
        )
        config = ConfigParser()

        section.add_to_config(config, 'model1', 'exp1', 'r1i1p1f1')

        assert config.has_option('common', 'mode')
        assert config.has_option('common', 'workflow_basename')
        assert config.has_option('common', 'log_level')
        assert config.has_option('common', 'simulation')

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_add_to_config_preserves_field_values(self, mock_validate, mock_plugin_store):
        """Test that add_to_config preserves field values in config."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = CommonSection(
            mode='relaxed',
            workflow_basename='my_workflow',
            log_level='WARNING'
        )
        config = ConfigParser()

        section.add_to_config(config, 'model1', 'exp1', 'r1i1p1f1')

        assert config.get('common', 'mode') == 'relaxed'
        assert config.get('common', 'workflow_basename') == 'my_workflow'
        assert config.get('common', 'log_level') == 'WARNING'

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_add_to_config_uses_defaults_for_empty_fields(self, mock_validate, mock_plugin_store):
        """Test that add_to_config uses defaults for empty fields."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/default/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = CommonSection(
            mode='',  # Empty, should use default
            workflow_basename='test'
        )
        config = ConfigParser()

        section.add_to_config(config, 'model1', 'exp1', 'r1i1p1f1')

        # Empty mode should be replaced with default 'strict'
        assert config.get('common', 'mode') == 'strict'

    @patch.dict(os.environ, {'CDDS_ETC': '/test/cdds/etc'})
    @patch('cdds.common.request.common_section.PluginStore')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_add_to_config_converts_bool_to_string(self, mock_validate, mock_plugin_store):
        """Test that add_to_config converts boolean values to strings."""
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/test/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin
        mock_validate.return_value = None

        section = CommonSection(
            mode='strict',
            simulation=True
        )
        config = ConfigParser()

        section.add_to_config(config, 'model1', 'exp1', 'r1i1p1f1')

        # Boolean should be converted to string
        simulation_value = config.get('common', 'simulation')
        assert isinstance(simulation_value, str)
        assert simulation_value == 'True'


class TestCommonSectionIsRelaxedCmor:
    """Test suite for CommonSection.is_relaxed_cmor() method."""

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_is_relaxed_cmor_returns_true_for_relaxed_mode(self, mock_validate):
        """Test that is_relaxed_cmor returns True when mode is 'relaxed'."""
        mock_validate.return_value = None

        section = CommonSection(mode='relaxed')

        assert section.is_relaxed_cmor() is True

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_is_relaxed_cmor_returns_false_for_strict_mode(self, mock_validate):
        """Test that is_relaxed_cmor returns False when mode is 'strict'."""
        mock_validate.return_value = None

        section = CommonSection(mode='strict')

        assert section.is_relaxed_cmor() is False

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_is_relaxed_cmor_returns_false_for_other_modes(self, mock_validate):
        """Test that is_relaxed_cmor returns False for modes other than 'relaxed'."""
        mock_validate.return_value = None

        section = CommonSection(mode='custom')

        assert section.is_relaxed_cmor() is False

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_is_relaxed_cmor_returns_false_for_empty_mode(self, mock_validate):
        """Test that is_relaxed_cmor returns False when mode is empty."""
        mock_validate.return_value = None

        section = CommonSection(mode='')

        assert section.is_relaxed_cmor() is False

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_is_relaxed_cmor_returns_bool(self, mock_validate):
        """Test that is_relaxed_cmor returns a boolean value."""
        mock_validate.return_value = None

        section_relaxed = CommonSection(mode='relaxed')
        section_strict = CommonSection(mode='strict')

        assert isinstance(section_relaxed.is_relaxed_cmor(), bool)
        assert isinstance(section_strict.is_relaxed_cmor(), bool)

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_is_relaxed_cmor_case_sensitive(self, mock_validate):
        """Test that is_relaxed_cmor is case-sensitive."""
        mock_validate.return_value = None

        section_upper = CommonSection(mode='RELAXED')
        section_mixed = CommonSection(mode='Relaxed')

        # Should be case-sensitive, only lowercase 'relaxed' returns True
        assert section_upper.is_relaxed_cmor() is False
        assert section_mixed.is_relaxed_cmor() is False
