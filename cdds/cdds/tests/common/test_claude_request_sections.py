# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive test suite for cdds.common.request section modules
Tests all section classes: MetadataSection, CommonSection, DataSection, etc.
"""
import os
import tempfile
import pytest
from configparser import ConfigParser
from unittest.mock import Mock, patch, MagicMock
from metomi.isodatetime.data import TimePoint
from datetime import datetime

from cdds.common.request.request_section import (
    Section,
    load_types,
    expand_path,
    expand_paths
)
from cdds.common.request.metadata_section import MetadataSection, metadata_defaults
from cdds.common.request.common_section import CommonSection, common_defaults
from cdds.common.request.data_section import DataSection, data_defaults
from cdds.common.request.attributes_section import GlobalAttributesSection
from cdds.common.request.misc_section import MiscSection, misc_defaults
from cdds.common.request.inventory_section import InventorySection, inventory_defaults
from cdds.common.request.conversion_section import ConversionSection, conversion_defaults


class TestRequestSectionUtilities:
    """Tests for utility functions in request_section module"""

    def test_load_types_numeric_string(self):
        """Test load_types converts numeric strings to int"""
        data = {'count': '123', 'name': 'test'}
        result = load_types(data)

        assert result['count'] == 123
        assert isinstance(result['count'], int)
        assert result['name'] == 'test'

    def test_load_types_float_string(self):
        """Test load_types converts float strings to float"""
        data = {'value': '123.456', 'name': 'test'}
        result = load_types(data)

        assert result['value'] == 123.456
        assert isinstance(result['value'], float)

    def test_load_types_boolean_strings(self):
        """Test load_types converts boolean strings"""
        data = {
            'flag_true': 'true',
            'flag_false': 'false',
            'flag_True': 'True',
            'flag_FALSE': 'FALSE'
        }
        result = load_types(data)

        assert result['flag_true'] is True
        assert result['flag_false'] is False
        assert result['flag_True'] is True
        assert result['flag_FALSE'] is False

    def test_load_types_as_list_parameter(self):
        """Test load_types with as_list parameter splits strings into lists"""
        data = {
            'streams': 'ap4 ap5 ap6',
            'model_type': 'AOGCM AGCM',
            'other': 'value'
        }
        result = load_types(data, as_list=['streams', 'model_type'])

        assert result['streams'] == ['ap4', 'ap5', 'ap6']
        assert result['model_type'] == ['AOGCM', 'AGCM']
        assert result['other'] == 'value'

    def test_load_types_empty_list(self):
        """Test load_types handles empty string for list fields"""
        data = {'streams': '', 'value': 'test'}
        result = load_types(data, as_list=['streams'])

        assert result['streams'] == []

    def test_load_types_date_fields(self):
        """Test load_types converts date fields to TimePoint"""
        data = {
            'start_date': '2020-01-01T00:00:00',
            'end_date': '2020-12-31T23:59:59',
            'branch_date_in_child': '2015-06-15T12:00:00'
        }
        result = load_types(data)

        assert isinstance(result['start_date'], TimePoint)
        assert result['start_date'].year == 2020
        assert result['start_date'].month_of_year == 1

        assert isinstance(result['end_date'], TimePoint)
        assert result['end_date'].year == 2020
        assert result['end_date'].month_of_year == 12

        assert isinstance(result['branch_date_in_child'], TimePoint)

    def test_load_types_empty_date_field(self):
        """Test load_types handles empty date fields"""
        data = {'start_date': '', 'name': 'test'}
        result = load_types(data)

        assert result['start_date'] == ''

    def test_expand_path_with_tilde(self):
        """Test expand_path expands home directory"""
        path = '~/test/path'
        expanded = expand_path(path)

        assert '~' not in expanded
        assert os.path.isabs(expanded)

    def test_expand_path_with_env_var(self):
        """Test expand_path expands environment variables"""
        # Set a test environment variable
        os.environ['TEST_VAR'] = '/test/location'

        path = '$TEST_VAR/subdir'
        expanded = expand_path(path)

        assert '$TEST_VAR' not in expanded
        assert '/test/location/subdir' in expanded

    def test_expand_path_absolute(self):
        """Test expand_path returns absolute path"""
        path = 'relative/path'
        expanded = expand_path(path)

        assert os.path.isabs(expanded)

    def test_expand_paths_dict(self):
        """Test expand_paths expands multiple paths in dictionary"""
        data = {
            'root_proc_dir': '~/proc',
            'root_data_dir': '/tmp/data',
            'other_field': 'not_a_path'
        }
        expand_paths(data, ['root_proc_dir', 'root_data_dir'])

        assert '~' not in data['root_proc_dir']
        assert os.path.isabs(data['root_proc_dir'])
        assert os.path.isabs(data['root_data_dir'])
        assert data['other_field'] == 'not_a_path'

    def test_expand_paths_with_empty_values(self):
        """Test expand_paths handles empty path values"""
        data = {
            'root_proc_dir': '',
            'root_data_dir': None,
            'other': 'value'
        }
        # Should not raise an error
        expand_paths(data, ['root_proc_dir', 'root_data_dir'])

        assert data['root_proc_dir'] == ''
        assert data['root_data_dir'] is None


class TestMetadataSection:
    """Tests for MetadataSection"""

    @patch('cdds.common.request.metadata_section.validate_metadata_section')
    def test_metadata_section_initialization(self, mock_validate):
        """Test MetadataSection can be initialized"""
        section = MetadataSection(
            model_id='TestModel',
            mip_era='CMIP6',
            calendar='gregorian',
            branch_method='no parent'
        )

        assert section.model_id == 'TestModel'
        assert section.mip_era == 'CMIP6'
        assert section.calendar == 'gregorian'
        mock_validate.assert_called_once()

    def test_metadata_section_name(self):
        """Test MetadataSection.name() returns correct section name"""
        assert MetadataSection.name() == 'metadata'

    @patch('cdds.common.request.metadata_section.validate_metadata_section')
    def test_metadata_section_items(self, mock_validate):
        """Test MetadataSection.items returns dictionary"""
        section = MetadataSection(
            model_id='TestModel',
            mip_era='CMIP6',
            mip='CMIP',
            calendar='gregorian',
            branch_method='no parent'
        )

        items = section.items
        assert isinstance(items, dict)
        assert items['model_id'] == 'TestModel'
        assert items['mip_era'] == 'CMIP6'
        assert items['mip'] == 'CMIP'

    @patch('cdds.common.request.metadata_section.validate_metadata_section')
    @patch('cdds.common.plugins.plugins.PluginStore')
    def test_metadata_section_from_config(self, mock_plugin_store, mock_validate):
        """Test MetadataSection.from_config loads from ConfigParser"""
        # Mock plugin store
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'TestModel')
        config.set('metadata', 'mip_era', 'CMIP6')
        config.set('metadata', 'calendar', 'gregorian')
        config.set('metadata', 'branch_method', 'no parent')
        config.set('metadata', 'mip', 'CMIP')
        config.set('metadata', 'experiment_id', 'historical')
        config.set('metadata', 'institution_id', 'TEST')
        config.set('metadata', 'variant_label', 'r1i1p1f1')
        config.set('metadata', 'model_type', 'AOGCM')

        section = MetadataSection.from_config(config)

        assert section.model_id == 'TestModel'
        assert section.mip_era == 'CMIP6'
        assert section.experiment_id == 'historical'
        assert section.model_type == ['AOGCM']

    @patch('cdds.common.request.metadata_section.validate_metadata_section')
    @patch('cdds.common.plugins.plugins.PluginStore')
    def test_metadata_defaults_no_parent(self, mock_plugin_store, mock_validate):
        """Test metadata_defaults with 'no parent' branch method"""
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        defaults = metadata_defaults('TestModel', 'no parent')

        assert 'base_date' in defaults
        assert 'license' in defaults
        assert defaults['license'] == 'Test License'
        # 'no parent' should not have parent fields
        assert 'parent_model_id' not in defaults

    @patch('cdds.common.plugins.plugins.PluginStore')
    def test_metadata_defaults_with_parent(self, mock_plugin_store):
        """Test metadata_defaults with standard branch method"""
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        defaults = metadata_defaults('TestModel', 'standard')

        assert 'base_date' in defaults
        assert 'parent_base_date' in defaults
        assert 'parent_model_id' in defaults
        assert defaults['parent_model_id'] == 'TestModel'
        assert 'parent_time_units' in defaults


class TestCommonSection:
    """Tests for CommonSection"""

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_common_section_initialization(self, mock_validate):
        """Test CommonSection can be initialized"""
        section = CommonSection(
            mode='strict',
            workflow_basename='test_workflow'
        )

        assert section.mode == 'strict'
        assert section.workflow_basename == 'test_workflow'
        mock_validate.assert_called_once()

    def test_common_section_name(self):
        """Test CommonSection.name() returns correct section name"""
        assert CommonSection.name() == 'common'

    @patch('cdds.common.request.common_section.validate_common_section')
    def test_common_section_is_relaxed_cmor(self, mock_validate):
        """Test CommonSection.is_relaxed_cmor() method"""
        relaxed = CommonSection(mode='relaxed')
        strict = CommonSection(mode='strict')

        assert relaxed.is_relaxed_cmor() is True
        assert strict.is_relaxed_cmor() is False

    @patch('cdds.common.request.common_section.validate_common_section')
    @patch('cdds.common.plugins.plugins.PluginStore')
    def test_common_section_from_config(self, mock_plugin_store, mock_validate):
        """Test CommonSection.from_config loads from ConfigParser"""
        # Mock plugin store for defaults
        mock_plugin = MagicMock()
        mock_plugin.mip_table_dir.return_value = '/fake/mip/tables'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        # Mock environment for defaults
        os.environ['CDDS_ETC'] = '/fake/cdds/etc'

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'TestModel')
        config.set('metadata', 'experiment_id', 'historical')
        config.set('metadata', 'variant_label', 'r1i1p1f1')

        config.add_section('common')
        config.set('common', 'mode', 'relaxed')
        config.set('common', 'root_proc_dir', '/tmp/proc')
        config.set('common', 'root_data_dir', '/tmp/data')

        section = CommonSection.from_config(config)

        assert section.mode == 'relaxed'
        assert section.root_proc_dir  # Should be expanded absolute path
        assert section.root_data_dir  # Should be expanded absolute path

    @patch('cdds.common.plugins.plugins.PluginStore')
    def test_common_defaults(self, mock_plugin_store):
        """Test common_defaults function"""
        mock_plugin = MagicMock()
        mock_plugin.mip_table_dir.return_value = '/fake/mip/tables'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        os.environ['CDDS_ETC'] = '/fake/cdds/etc'

        defaults = common_defaults('TestModel', 'historical', 'r1i1p1f1')

        assert defaults['mode'] == 'strict'
        assert defaults['simulation'] is False
        assert defaults['log_level'] == 'INFO'
        assert defaults['workflow_basename'] == 'TestModel_historical_r1i1p1f1'


class TestDataSection:
    """Tests for DataSection"""

    @patch('cdds.common.request.data_section.validate_data_section')
    def test_data_section_initialization(self, mock_validate):
        """Test DataSection can be initialized"""
        section = DataSection(
            model_workflow_id='test-workflow-123',
            variable_list_file='/tmp/vars.txt'
        )

        assert section.model_workflow_id == 'test-workflow-123'
        assert section.variable_list_file == '/tmp/vars.txt'
        mock_validate.assert_called_once()

    def test_data_section_name(self):
        """Test DataSection.name() returns correct section name"""
        assert DataSection.name() == 'data'

    @patch('cdds.common.request.data_section.validate_data_section')
    def test_data_section_default_values(self, mock_validate):
        """Test DataSection has correct default values"""
        section = DataSection(model_workflow_id='test', variable_list_file='/tmp/test.txt')

        assert section.mass_data_class == 'crum'
        assert section.model_workflow_branch == 'cdds'
        assert section.model_workflow_revision == 'HEAD'
        assert section.max_file_size == 20e9

    @patch('cdds.common.request.data_section.validate_data_section')
    def test_data_section_from_config(self, mock_validate):
        """Test DataSection.from_config loads from ConfigParser"""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')
        config.set('data', 'variable_list_file', '/tmp/variables.txt')
        config.set('data', 'start_date', '2020-01-01T00:00:00')
        config.set('data', 'end_date', '2020-12-31T23:59:59')
        config.set('data', 'streams', 'ap4 ap5 ap6')

        section = DataSection.from_config(config)

        assert section.model_workflow_id == 'u-ab123'
        assert isinstance(section.start_date, TimePoint)
        assert section.start_date.year == 2020
        assert section.streams == ['ap4', 'ap5', 'ap6']

    def test_data_defaults(self):
        """Test data_defaults function"""
        defaults = data_defaults()

        assert 'data_version' in defaults
        assert defaults['mass_data_class'] == 'crum'
        assert defaults['model_workflow_branch'] == 'cdds'
        assert defaults['model_workflow_revision'] == 'HEAD'
        assert 'streams' in defaults


class TestGlobalAttributesSection:
    """Tests for GlobalAttributesSection"""

    def test_global_attributes_section_initialization(self):
        """Test GlobalAttributesSection can be initialized"""
        section = GlobalAttributesSection(
            attributes={'key1': 'value1', 'key2': 'value2'}
        )

        assert section.attributes == {'key1': 'value1', 'key2': 'value2'}

    def test_global_attributes_section_empty_initialization(self):
        """Test GlobalAttributesSection can be initialized with no attributes"""
        section = GlobalAttributesSection()

        assert section.attributes == {}

    def test_global_attributes_section_name(self):
        """Test GlobalAttributesSection.name() returns correct section name"""
        assert GlobalAttributesSection.name() == 'netcdf_global_attributes'

    def test_global_attributes_section_items(self):
        """Test GlobalAttributesSection.items returns attributes dict"""
        attrs = {'attr1': 'value1', 'attr2': 'value2'}
        section = GlobalAttributesSection(attributes=attrs)

        items = section.items
        assert items == attrs

    def test_global_attributes_section_from_config(self):
        """Test GlobalAttributesSection.from_config loads from ConfigParser"""
        config = ConfigParser()
        config.add_section('netcdf_global_attributes')
        config.set('netcdf_global_attributes', 'driving_experiment_id', 'historical')
        config.set('netcdf_global_attributes', 'driving_model_id', 'ParentModel')
        config.set('netcdf_global_attributes', 'custom_attribute', 'custom_value')

        section = GlobalAttributesSection.from_config(config)

        assert section.attributes['driving_experiment_id'] == 'historical'
        assert section.attributes['driving_model_id'] == 'ParentModel'
        assert section.attributes['custom_attribute'] == 'custom_value'

    def test_global_attributes_section_from_config_no_section(self):
        """Test GlobalAttributesSection.from_config with missing section"""
        config = ConfigParser()
        # No netcdf_global_attributes section

        section = GlobalAttributesSection.from_config(config)

        assert section.attributes == {}


class TestMiscSection:
    """Tests for MiscSection"""

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_misc_section_initialization(self, mock_validate):
        """Test MiscSection can be initialized"""
        section = MiscSection(
            atmos_timestep=1200,
            use_proc_dir=True
        )

        assert section.atmos_timestep == 1200
        assert section.use_proc_dir is True
        mock_validate.assert_called_once()

    def test_misc_section_name(self):
        """Test MiscSection.name() returns correct section name"""
        assert MiscSection.name() == 'misc'

    @patch('cdds.common.request.misc_section.validate_misc_section')
    def test_misc_section_default_values(self, mock_validate):
        """Test MiscSection has correct default values"""
        section = MiscSection()

        assert section.use_proc_dir is True
        assert section.no_overwrite is False
        assert section.force_coordinate_rotation is False

    @patch('cdds.common.request.misc_section.validate_misc_section')
    @patch('cdds.common.plugins.plugins.PluginStore')
    def test_misc_section_from_config(self, mock_plugin_store, mock_validate):
        """Test MiscSection.from_config loads from ConfigParser"""
        # Mock plugin store
        mock_plugin = MagicMock()
        mock_grid_info = MagicMock()
        mock_grid_info.atmos_timestep = 1800
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'model_id', 'TestModel')

        config.add_section('misc')
        config.set('misc', 'atmos_timestep', '1200')
        config.set('misc', 'use_proc_dir', 'false')
        config.set('misc', 'no_overwrite', 'true')

        section = MiscSection.from_config(config)

        assert section.atmos_timestep == 1200
        assert section.use_proc_dir is False
        assert section.no_overwrite is True

    @patch('cdds.common.plugins.plugins.PluginStore')
    def test_misc_defaults(self, mock_plugin_store):
        """Test misc_defaults function"""
        mock_plugin = MagicMock()
        # Mock AtmosBaseGridInfo with atmos_timestep
        from cdds.common.plugins.base.base_grid import AtmosBaseGridInfo
        mock_grid_info = MagicMock(spec=AtmosBaseGridInfo)
        mock_grid_info.atmos_timestep = 1800
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        defaults = misc_defaults('TestModel')

        assert defaults['atmos_timestep'] == 1800
        assert defaults['use_proc_dir'] is True
        assert defaults['no_overwrite'] is False


class TestInventorySection:
    """Tests for InventorySection"""

    @patch('cdds.common.request.inventory_section.validate_inventory_section')
    def test_inventory_section_initialization(self, mock_validate):
        """Test InventorySection can be initialized"""
        section = InventorySection(
            inventory_check=True,
            inventory_database_location='/tmp/inventory.db'
        )

        assert section.inventory_check is True
        assert section.inventory_database_location == '/tmp/inventory.db'
        mock_validate.assert_called_once()

    def test_inventory_section_name(self):
        """Test InventorySection.name() returns correct section name"""
        assert InventorySection.name() == 'inventory'

    @patch('cdds.common.request.inventory_section.validate_inventory_section')
    def test_inventory_section_default_values(self, mock_validate):
        """Test InventorySection has correct default values"""
        section = InventorySection()

        assert section.inventory_check is False
        assert section.inventory_database_location == ''

    @patch('cdds.common.request.inventory_section.validate_inventory_section')
    def test_inventory_section_from_config(self, mock_validate):
        """Test InventorySection.from_config loads from ConfigParser"""
        config = ConfigParser()
        config.add_section('inventory')
        config.set('inventory', 'inventory_check', 'true')
        config.set('inventory', 'inventory_database_location', '/path/to/db.sqlite')

        section = InventorySection.from_config(config)

        assert section.inventory_check is True
        assert section.inventory_database_location == '/path/to/db.sqlite'

    def test_inventory_defaults(self):
        """Test inventory_defaults function"""
        defaults = inventory_defaults()

        assert defaults['inventory_check'] is False


class TestConversionSection:
    """Tests for ConversionSection"""

    def test_conversion_section_initialization(self):
        """Test ConversionSection can be initialized"""
        section = ConversionSection(
            skip_extract=True,
            skip_qc=False
        )

        assert section.skip_extract is True
        assert section.skip_qc is False

    def test_conversion_section_name(self):
        """Test ConversionSection.name() returns correct section name"""
        assert ConversionSection.name() == 'conversion'

    def test_conversion_section_default_values(self):
        """Test ConversionSection has correct default values"""
        section = ConversionSection()

        assert section.no_email_notifications is True
        assert section.continue_if_mip_convert_failed is False
        assert section.delete_preexisting_proc_dir is False
        assert section.delete_preexisting_data_dir is False
        assert section.cylc_args == []

    def test_conversion_section_from_config(self):
        """Test ConversionSection.from_config loads from ConfigParser"""
        config = ConfigParser()
        config.add_section('conversion')
        config.set('conversion', 'skip_extract', 'true')
        config.set('conversion', 'skip_qc', 'false')
        config.set('conversion', 'skip_archive', 'true')
        config.set('conversion', 'no_email_notifications', 'false')
        config.set('conversion', 'cylc_args', '--verbose --no-detach')
        config.set('conversion', 'override_cycling_frequency', 'ap4=1month ap5=1day')

        section = ConversionSection.from_config(config)

        assert section.skip_extract is True
        assert section.skip_qc is False
        assert section.skip_archive is True
        assert section.no_email_notifications is False
        assert section.cylc_args == ['--verbose', '--no-detach']
        assert section.override_cycling_frequency == ['ap4=1month', 'ap5=1day']

    @patch('cdds.common.platforms.whereami')
    def test_conversion_defaults_jasmin(self, mock_whereami):
        """Test conversion_defaults on JASMIN facility"""
        from cdds.common.platforms import Facility
        mock_whereami.return_value = Facility.JASMIN

        defaults = conversion_defaults()

        # JASMIN should skip extract and archive by default
        assert defaults['skip_extract'] is True
        assert defaults['skip_archive'] is True
        assert defaults['no_email_notifications'] is True

    @patch('cdds.common.platforms.whereami')
    def test_conversion_defaults_non_jasmin(self, mock_whereami):
        """Test conversion_defaults on non-JASMIN facility"""
        from cdds.common.platforms import Facility
        mock_whereami.return_value = Facility.UNKNOWN

        defaults = conversion_defaults()

        # Non-JASMIN should not skip extract and archive by default
        assert defaults['skip_extract'] is False
        assert defaults['skip_archive'] is False


class TestSectionIntegration:
    """Integration tests for section functionality"""

    @patch('cdds.common.request.metadata_section.validate_metadata_section')
    @patch('cdds.common.request.common_section.validate_common_section')
    def test_section_add_to_config(self, mock_common_val, mock_meta_val):
        """Test adding sections to ConfigParser"""
        with patch('cdds.common.plugins.plugins.PluginStore'):
            metadata = MetadataSection(
                model_id='TestModel',
                mip_era='CMIP6',
                experiment_id='historical',
                variant_label='r1i1p1f1',
                calendar='gregorian',
                branch_method='no parent'
            )

            config = ConfigParser()
            metadata.add_to_config(config)

            assert config.has_section('metadata')
            assert config.get('metadata', 'model_id') == 'TestModel'
            assert config.get('metadata', 'mip_era') == 'CMIP6'

    def test_section_items_returns_dict(self):
        """Test that all section items properties return dictionaries"""
        # Create instances with minimal validation mocking
        with patch('cdds.common.request.metadata_section.validate_metadata_section'):
            metadata = MetadataSection(model_id='Test', mip_era='CMIP6',
                                       calendar='gregorian', branch_method='no parent')
            assert isinstance(metadata.items, dict)

        with patch('cdds.common.request.common_section.validate_common_section'):
            common = CommonSection(mode='strict')
            assert isinstance(common.items, dict)

        with patch('cdds.common.request.data_section.validate_data_section'):
            data = DataSection(model_workflow_id='test', variable_list_file='/tmp/test.txt')
            assert isinstance(data.items, dict)

        global_attrs = GlobalAttributesSection()
        assert isinstance(global_attrs.items, dict)

        with patch('cdds.common.request.misc_section.validate_misc_section'):
            misc = MiscSection()
            assert isinstance(misc.items, dict)

        with patch('cdds.common.request.inventory_section.validate_inventory_section'):
            inventory = InventorySection()
            assert isinstance(inventory.items, dict)

        conversion = ConversionSection()
        assert isinstance(conversion.items, dict)
