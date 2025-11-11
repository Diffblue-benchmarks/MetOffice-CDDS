"""
Tests for cdds.common.request.request module.

This module tests the Request class and related functions including:
- read_request function
- read_request_config function
- read_request_from_rose_suite_info function
- load_cdds_plugins function
- Request.from_config staticmethod
- Request.from_rose_suite_info staticmethod
- Request.items property
- Request.items_global_attributes property
- Request.items_for_cmor property
- Request.flattened_items property
- Request.write method
"""

import os
import tempfile
import pytest
from configparser import ConfigParser
from unittest.mock import Mock, patch, MagicMock, call
from metomi.isodatetime.data import TimePoint

from cdds.common.request.request import (
    Request,
    read_request,
    read_request_config,
    read_request_from_rose_suite_info,
    load_cdds_plugins
)
from cdds.common.request.metadata_section import MetadataSection
from cdds.common.request.attributes_section import GlobalAttributesSection
from cdds.common.request.common_section import CommonSection
from cdds.common.request.data_section import DataSection
from cdds.common.request.misc_section import MiscSection
from cdds.common.request.inventory_section import InventorySection
from cdds.common.request.conversion_section import ConversionSection
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, RoseSuiteArguments
from cdds.common.plugins.plugins import PluginStore


def create_valid_request():
    """Helper to create a valid Request for testing without triggering validation."""
    with patch('cdds.common.request.metadata_section.validate_metadata_section'), \
         patch('cdds.common.request.common_section.validate_common_section'), \
         patch('cdds.common.request.data_section.validate_data_section'):
        return Request()


def create_minimal_config():
    """Helper to create a minimal valid config."""
    config = ConfigParser()
    config.add_section('metadata')
    config.set('metadata', 'mip_era', 'CMIP6')
    config.set('metadata', 'calendar', 'gregorian')
    config.set('metadata', 'model_id', 'test_model')
    config.set('metadata', 'experiment_id', 'test_exp')
    config.set('metadata', 'variant_label', 'r1i1p1f1')
    config.set('metadata', 'mip', 'CMIP')
    config.set('metadata', 'model_type', 'AOGCM')
    config.set('metadata', 'branch_method', 'no parent')
    return config


def create_config_file_content():
    """Helper to create minimal config file content."""
    return """[metadata]
mip_era = CMIP6
calendar = gregorian
model_id = test_model
experiment_id = test_exp
variant_label = r1i1p1f1
mip = CMIP
model_type = AOGCM
branch_method = no parent

[common]
mode = relaxed
"""


def create_config_with_inheritance():
    """Helper to create config content with inheritance."""
    return """[inheritance]
template = /path/to/template.cfg

[metadata]
experiment_id = override_exp
"""


def create_template_config():
    """Helper to create template config content."""
    return """[metadata]
mip_era = CMIP6
calendar = gregorian
model_id = template_model
experiment_id = template_exp
variant_label = r1i1p1f1
mip = CMIP
model_type = AOGCM
branch_method = no parent
"""


class TestReadRequestConfig:
    """Test suite for read_request_config function."""

    def test_read_request_config_file_not_found(self):
        """Test that read_request_config raises RuntimeError when file doesn't exist."""
        with pytest.raises(RuntimeError, match='Request config file .* not found'):
            read_request_config('/nonexistent/path/to/config.cfg')

    def test_read_request_config_reads_valid_file(self):
        """Test that read_request_config successfully reads a valid config file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write(create_config_file_content())
            config_path = f.name

        try:
            config = read_request_config(config_path)
            assert isinstance(config, ConfigParser)
            assert config.has_section('metadata')
            assert config.get('metadata', 'mip_era') == 'CMIP6'
            assert config.get('metadata', 'model_id') == 'test_model'
        finally:
            os.unlink(config_path)

    def test_read_request_config_preserves_case(self):
        """Test that read_request_config preserves case in option names."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("""[metadata]
MixedCaseOption = value
""")
            config_path = f.name

        try:
            config = read_request_config(config_path)
            # Verify case is preserved
            assert config.has_option('metadata', 'MixedCaseOption')
        finally:
            os.unlink(config_path)

    @patch('cdds.common.request.request.expand_path')
    def test_read_request_config_handles_inheritance(self, mock_expand_path):
        """Test that read_request_config handles inheritance section."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as template_f:
            template_f.write(create_template_config())
            template_path = template_f.name

        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as child_f:
            child_f.write(f"""[inheritance]
template = {template_path}

[metadata]
experiment_id = override_exp
""")
            child_path = child_f.name

        try:
            mock_expand_path.return_value = template_path
            config = read_request_config(child_path)

            # Should have values from template
            assert config.get('metadata', 'model_id') == 'template_model'
            # And overridden values from child
            assert config.get('metadata', 'experiment_id') == 'override_exp'
        finally:
            os.unlink(template_path)
            os.unlink(child_path)

    @patch('cdds.common.request.request.expand_path')
    def test_read_request_config_inheritance_template_not_found(self, mock_expand_path):
        """Test that read_request_config raises error when template doesn't exist."""
        mock_expand_path.return_value = '/nonexistent/template.cfg'

        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write(create_config_with_inheritance())
            config_path = f.name

        try:
            with pytest.raises(RuntimeError, match='Request config file .* specified in the template field'):
                read_request_config(config_path)
        finally:
            os.unlink(config_path)

    def test_read_request_config_empty_template_field(self):
        """Test that read_request_config handles empty template field."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("""[inheritance]
template =

[metadata]
mip_era = CMIP6
model_id = test_model
""")
            config_path = f.name

        try:
            config = read_request_config(config_path)
            # Should read successfully without template
            assert config.get('metadata', 'model_id') == 'test_model'
        finally:
            os.unlink(config_path)


class TestLoadCddsPlugins:
    """Test suite for load_cdds_plugins function."""

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_loads_from_mip_era(self, mock_load_plugin):
        """Test that load_cdds_plugins loads plugin based on mip_era."""
        config = create_minimal_config()

        load_cdds_plugins(config)

        mock_load_plugin.assert_called_once_with('CMIP6', None, None)

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_with_external_plugin(self, mock_load_plugin):
        """Test that load_cdds_plugins handles external plugin."""
        config = create_minimal_config()
        config.add_section('common')
        config.set('common', 'external_plugin', 'my_plugin')

        load_cdds_plugins(config)

        mock_load_plugin.assert_called_once_with('CMIP6', 'my_plugin', None)

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_with_external_plugin_location(self, mock_load_plugin):
        """Test that load_cdds_plugins handles external plugin location."""
        config = create_minimal_config()
        config.add_section('common')
        config.set('common', 'external_plugin', 'my_plugin')
        config.set('common', 'external_plugin_location', '/path/to/plugin')

        load_cdds_plugins(config)

        mock_load_plugin.assert_called_once_with('CMIP6', 'my_plugin', '/path/to/plugin')

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_with_force_plugin(self, mock_load_plugin):
        """Test that load_cdds_plugins respects force_plugin option."""
        config = create_minimal_config()
        config.add_section('common')
        config.set('common', 'force_plugin', 'CORDEX')

        load_cdds_plugins(config)

        # Should use force_plugin instead of mip_era
        mock_load_plugin.assert_called_once_with('CORDEX', None, None)

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_force_plugin_takes_precedence(self, mock_load_plugin):
        """Test that force_plugin takes precedence over mip_era."""
        config = create_minimal_config()
        config.set('metadata', 'mip_era', 'CMIP6')
        config.add_section('common')
        config.set('common', 'force_plugin', 'CMIP6Plus')

        load_cdds_plugins(config)

        mock_load_plugin.assert_called_once_with('CMIP6Plus', None, None)


class TestRequestFromConfig:
    """Test suite for Request.from_config static method."""

    @patch('cdds.common.request.conversion_section.ConversionSection.from_config')
    @patch('cdds.common.request.inventory_section.InventorySection.from_config')
    @patch('cdds.common.request.misc_section.MiscSection.from_config')
    @patch('cdds.common.request.data_section.DataSection.from_config')
    @patch('cdds.common.request.common_section.CommonSection.from_config')
    @patch('cdds.common.request.attributes_section.GlobalAttributesSection.from_config')
    @patch('cdds.common.request.metadata_section.MetadataSection.from_config')
    def test_from_config_creates_request(self, mock_meta, mock_attrs, mock_common,
                                         mock_data, mock_misc, mock_inventory, mock_conversion):
        """Test that from_config creates a Request with all sections."""
        config = create_minimal_config()

        # Create mock sections
        mock_meta.return_value = Mock(spec=MetadataSection)
        mock_attrs.return_value = Mock(spec=GlobalAttributesSection)
        mock_common.return_value = Mock(spec=CommonSection)
        mock_data.return_value = Mock(spec=DataSection)
        mock_misc.return_value = Mock(spec=MiscSection)
        mock_inventory.return_value = Mock(spec=InventorySection)
        mock_conversion.return_value = Mock(spec=ConversionSection)

        request = Request.from_config(config)

        assert isinstance(request, Request)
        assert request.metadata == mock_meta.return_value
        assert request.netcdf_global_attributes == mock_attrs.return_value
        assert request.common == mock_common.return_value
        assert request.data == mock_data.return_value
        assert request.misc == mock_misc.return_value
        assert request.inventory == mock_inventory.return_value
        assert request.conversion == mock_conversion.return_value

    @patch('cdds.common.request.conversion_section.ConversionSection.from_config')
    @patch('cdds.common.request.inventory_section.InventorySection.from_config')
    @patch('cdds.common.request.misc_section.MiscSection.from_config')
    @patch('cdds.common.request.data_section.DataSection.from_config')
    @patch('cdds.common.request.common_section.CommonSection.from_config')
    @patch('cdds.common.request.attributes_section.GlobalAttributesSection.from_config')
    @patch('cdds.common.request.metadata_section.MetadataSection.from_config')
    def test_from_config_calls_all_section_from_config_methods(
            self, mock_meta, mock_attrs, mock_common,
            mock_data, mock_misc, mock_inventory, mock_conversion):
        """Test that from_config calls from_config on all section classes."""
        config = create_minimal_config()

        Request.from_config(config)

        mock_meta.assert_called_once_with(config)
        mock_attrs.assert_called_once_with(config)
        mock_common.assert_called_once_with(config)
        mock_data.assert_called_once_with(config)
        mock_misc.assert_called_once_with(config)
        mock_inventory.assert_called_once_with(config)
        mock_conversion.assert_called_once_with(config)


class TestRequestFromRoseSuiteInfo:
    """Test suite for Request.from_rose_suite_info static method."""

    @patch('cdds.common.request.conversion_section.ConversionSection.from_rose_suite_info')
    @patch('cdds.common.request.inventory_section.InventorySection.from_rose_suite_info')
    @patch('cdds.common.request.misc_section.MiscSection.from_rose_suite_info')
    @patch('cdds.common.request.data_section.DataSection.from_rose_suite_info')
    @patch('cdds.common.request.common_section.CommonSection.from_rose_suite_info')
    @patch('cdds.common.request.attributes_section.GlobalAttributesSection.from_rose_suite_info')
    @patch('cdds.common.request.metadata_section.MetadataSection.from_rose_suite_info')
    def test_from_rose_suite_info_creates_request(
            self, mock_meta, mock_attrs, mock_common,
            mock_data, mock_misc, mock_inventory, mock_conversion):
        """Test that from_rose_suite_info creates a Request with all sections."""
        suite_info = Mock(spec=RoseSuiteInfo)
        arguments = Mock(spec=RoseSuiteArguments)

        # Create mock sections
        mock_meta.return_value = Mock(spec=MetadataSection)
        mock_attrs.return_value = Mock(spec=GlobalAttributesSection)
        mock_common.return_value = Mock(spec=CommonSection)
        mock_data.return_value = Mock(spec=DataSection)
        mock_misc.return_value = Mock(spec=MiscSection)
        mock_inventory.return_value = Mock(spec=InventorySection)
        mock_conversion.return_value = Mock(spec=ConversionSection)

        request = Request.from_rose_suite_info(suite_info, arguments)

        assert isinstance(request, Request)
        assert request.metadata == mock_meta.return_value
        assert request.netcdf_global_attributes == mock_attrs.return_value
        assert request.common == mock_common.return_value
        assert request.data == mock_data.return_value
        assert request.misc == mock_misc.return_value
        assert request.inventory == mock_inventory.return_value
        assert request.conversion == mock_conversion.return_value

    @patch('cdds.common.request.conversion_section.ConversionSection.from_rose_suite_info')
    @patch('cdds.common.request.inventory_section.InventorySection.from_rose_suite_info')
    @patch('cdds.common.request.misc_section.MiscSection.from_rose_suite_info')
    @patch('cdds.common.request.data_section.DataSection.from_rose_suite_info')
    @patch('cdds.common.request.common_section.CommonSection.from_rose_suite_info')
    @patch('cdds.common.request.attributes_section.GlobalAttributesSection.from_rose_suite_info')
    @patch('cdds.common.request.metadata_section.MetadataSection.from_rose_suite_info')
    def test_from_rose_suite_info_calls_all_section_methods(
            self, mock_meta, mock_attrs, mock_common,
            mock_data, mock_misc, mock_inventory, mock_conversion):
        """Test that from_rose_suite_info calls from_rose_suite_info on all sections."""
        suite_info = Mock(spec=RoseSuiteInfo)
        arguments = Mock(spec=RoseSuiteArguments)

        Request.from_rose_suite_info(suite_info, arguments)

        mock_meta.assert_called_once_with(suite_info, arguments)
        mock_attrs.assert_called_once_with(suite_info, arguments)
        mock_common.assert_called_once_with(suite_info, arguments)
        mock_data.assert_called_once_with(suite_info, arguments)
        mock_misc.assert_called_once_with(suite_info, arguments)
        mock_inventory.assert_called_once_with(suite_info, arguments)
        mock_conversion.assert_called_once_with(suite_info, arguments)


class TestRequestItems:
    """Test suite for Request.items property."""

    def test_items_returns_dict(self):
        """Test that items property returns a dictionary."""
        request = create_valid_request()
        assert isinstance(request.items, dict)

    def test_items_combines_all_sections(self):
        """Test that items property combines items from all sections."""
        request = create_valid_request()

        # Mock the sections with items
        request.metadata = Mock()
        request.metadata.items = {'meta_key': 'meta_value'}
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.items = {'attr_key': 'attr_value'}
        request.common = Mock()
        request.common.items = {'common_key': 'common_value'}
        request.data = Mock()
        request.data.items = {'data_key': 'data_value'}
        request.misc = Mock()
        request.misc.items = {'misc_key': 'misc_value'}
        request.inventory = Mock()
        request.inventory.items = {'inventory_key': 'inventory_value'}
        request.conversion = Mock()
        request.conversion.items = {'conversion_key': 'conversion_value'}

        items = request.items

        assert items['meta_key'] == 'meta_value'
        assert items['attr_key'] == 'attr_value'
        assert items['common_key'] == 'common_value'
        assert items['data_key'] == 'data_value'
        assert items['misc_key'] == 'misc_value'
        assert items['inventory_key'] == 'inventory_value'
        assert items['conversion_key'] == 'conversion_value'

    def test_items_later_sections_override_earlier_ones(self):
        """Test that items from later sections override earlier sections with same key."""
        request = create_valid_request()

        request.metadata = Mock()
        request.metadata.items = {'shared_key': 'from_metadata'}
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.items = {}
        request.common = Mock()
        request.common.items = {'shared_key': 'from_common'}
        request.data = Mock()
        request.data.items = {}
        request.misc = Mock()
        request.misc.items = {}
        request.inventory = Mock()
        request.inventory.items = {}
        request.conversion = Mock()
        request.conversion.items = {}

        items = request.items

        # common comes after metadata, so should override
        assert items['shared_key'] == 'from_common'


class TestRequestItemsGlobalAttributes:
    """Test suite for Request.items_global_attributes property."""

    def test_items_global_attributes_returns_dict(self):
        """Test that items_global_attributes returns a dictionary."""
        request = create_valid_request()
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.items = {'key': 'value'}

        result = request.items_global_attributes

        assert isinstance(result, dict)
        assert result == {'key': 'value'}

    def test_items_global_attributes_returns_empty_dict_when_none(self):
        """Test that items_global_attributes returns empty dict when section is None."""
        request = create_valid_request()
        request.netcdf_global_attributes = None

        result = request.items_global_attributes

        assert result == {}

    def test_items_global_attributes_returns_empty_dict_when_falsy(self):
        """Test that items_global_attributes returns empty dict when section is falsy."""
        request = create_valid_request()
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.__bool__ = Mock(return_value=False)
        request.netcdf_global_attributes.items = {'key': 'value'}

        result = request.items_global_attributes

        assert result == {}


class TestRequestItemsForCmor:
    """Test suite for Request.items_for_cmor property."""

    def test_items_for_cmor_returns_dict(self):
        """Test that items_for_cmor returns a dictionary."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.mip = 'CMIP'
        request.metadata.model_id = 'test_model'
        request.metadata.model_type = 'AOGCM'

        result = request.items_for_cmor

        assert isinstance(result, dict)

    def test_items_for_cmor_contains_expected_keys(self):
        """Test that items_for_cmor contains activity_id, source_id, source_type."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.mip = 'CMIP'
        request.metadata.model_id = 'test_model'
        request.metadata.model_type = 'AOGCM'

        result = request.items_for_cmor

        assert 'activity_id' in result
        assert 'source_id' in result
        assert 'source_type' in result

    def test_items_for_cmor_maps_metadata_correctly(self):
        """Test that items_for_cmor correctly maps metadata fields."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.mip = 'ScenarioMIP'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.model_type = 'AOGCM'

        result = request.items_for_cmor

        assert result['activity_id'] == 'ScenarioMIP'
        assert result['source_id'] == 'HadGEM3-GC31-LL'
        assert result['source_type'] == 'AOGCM'


class TestRequestFlattenedItems:
    """Test suite for Request.flattened_items property."""

    def test_flattened_items_returns_dict(self):
        """Test that flattened_items returns a dictionary."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.items = {}
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.items = {}
        request.common = Mock()
        request.common.items = {}
        request.data = Mock()
        request.data.items = {}
        request.misc = Mock()
        request.misc.items = {}
        request.inventory = Mock()
        request.inventory.items = {}
        request.conversion = Mock()
        request.conversion.items = {}

        result = request.flattened_items

        assert isinstance(result, dict)

    def test_flattened_items_flattens_nested_dicts(self):
        """Test that flattened_items flattens nested dictionaries."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.items = {
            'simple_key': 'simple_value',
            'nested': {
                'level1': {
                    'level2': 'deep_value'
                }
            }
        }
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.items = {}
        request.common = Mock()
        request.common.items = {}
        request.data = Mock()
        request.data.items = {}
        request.misc = Mock()
        request.misc.items = {}
        request.inventory = Mock()
        request.inventory.items = {}
        request.conversion = Mock()
        request.conversion.items = {}

        result = request.flattened_items

        # Nested dicts should be flattened to their leaf values only
        assert 'simple_key' in result
        assert result['simple_key'] == 'simple_value'
        assert 'level2' in result
        assert result['level2'] == 'deep_value'
        # Intermediate dict keys should not be in result
        assert 'nested' not in result
        assert 'level1' not in result

    def test_flattened_items_handles_empty_sections(self):
        """Test that flattened_items handles sections with empty items."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.items = {}
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.items = {}
        request.common = Mock()
        request.common.items = {}
        request.data = Mock()
        request.data.items = {}
        request.misc = Mock()
        request.misc.items = {}
        request.inventory = Mock()
        request.inventory.items = {}
        request.conversion = Mock()
        request.conversion.items = {}

        result = request.flattened_items

        assert result == {}


class TestRequestWrite:
    """Test suite for Request.write method."""

    def test_write_creates_config_file(self):
        """Test that write method creates a config file."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.model_id = 'test_model'
        request.metadata.experiment_id = 'test_exp'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.add_to_config = Mock()
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.add_to_config = Mock()
        request.common = Mock()
        request.common.add_to_config = Mock()
        request.data = Mock()
        request.data.add_to_config = Mock()
        request.misc = Mock()
        request.misc.add_to_config = Mock()
        request.inventory = Mock()
        request.inventory.add_to_config = Mock()
        request.conversion = Mock()
        request.conversion.add_to_config = Mock()

        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            config_path = f.name

        try:
            request.write(config_path)
            assert os.path.exists(config_path)
        finally:
            if os.path.exists(config_path):
                os.unlink(config_path)

    def test_write_calls_add_to_config_on_all_sections(self):
        """Test that write calls add_to_config on all sections."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.model_id = 'test_model'
        request.metadata.experiment_id = 'test_exp'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.add_to_config = Mock()
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.add_to_config = Mock()
        request.common = Mock()
        request.common.add_to_config = Mock()
        request.data = Mock()
        request.data.add_to_config = Mock()
        request.misc = Mock()
        request.misc.add_to_config = Mock()
        request.inventory = Mock()
        request.inventory.add_to_config = Mock()
        request.conversion = Mock()
        request.conversion.add_to_config = Mock()

        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            config_path = f.name

        try:
            request.write(config_path)

            request.metadata.add_to_config.assert_called_once()
            request.netcdf_global_attributes.add_to_config.assert_called_once()
            request.common.add_to_config.assert_called_once()
            request.data.add_to_config.assert_called_once()
            request.misc.add_to_config.assert_called_once()
            request.inventory.add_to_config.assert_called_once()
            request.conversion.add_to_config.assert_called_once()
        finally:
            if os.path.exists(config_path):
                os.unlink(config_path)

    def test_write_passes_metadata_fields_to_common(self):
        """Test that write passes model_id, experiment_id, variant_label to common.add_to_config."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.model_id = 'my_model'
        request.metadata.experiment_id = 'my_exp'
        request.metadata.variant_label = 'r2i3p4f5'
        request.metadata.add_to_config = Mock()
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.add_to_config = Mock()
        request.common = Mock()
        request.common.add_to_config = Mock()
        request.data = Mock()
        request.data.add_to_config = Mock()
        request.misc = Mock()
        request.misc.add_to_config = Mock()
        request.inventory = Mock()
        request.inventory.add_to_config = Mock()
        request.conversion = Mock()
        request.conversion.add_to_config = Mock()

        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            config_path = f.name

        try:
            request.write(config_path)

            # Check common.add_to_config was called with correct arguments
            call_args = request.common.add_to_config.call_args[0]
            # First arg is config, second through fourth are metadata fields
            assert call_args[1] == 'my_model'
            assert call_args[2] == 'my_exp'
            assert call_args[3] == 'r2i3p4f5'
        finally:
            if os.path.exists(config_path):
                os.unlink(config_path)

    def test_write_passes_model_id_to_misc(self):
        """Test that write passes model_id to misc.add_to_config."""
        request = create_valid_request()
        request.metadata = Mock()
        request.metadata.model_id = 'test_model'
        request.metadata.experiment_id = 'test_exp'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.add_to_config = Mock()
        request.netcdf_global_attributes = Mock()
        request.netcdf_global_attributes.add_to_config = Mock()
        request.common = Mock()
        request.common.add_to_config = Mock()
        request.data = Mock()
        request.data.add_to_config = Mock()
        request.misc = Mock()
        request.misc.add_to_config = Mock()
        request.inventory = Mock()
        request.inventory.add_to_config = Mock()
        request.conversion = Mock()
        request.conversion.add_to_config = Mock()

        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            config_path = f.name

        try:
            request.write(config_path)

            # Check misc.add_to_config was called with model_id
            call_args = request.misc.add_to_config.call_args[0]
            # First arg is config, second is model_id
            assert call_args[1] == 'test_model'
        finally:
            if os.path.exists(config_path):
                os.unlink(config_path)


class TestReadRequest:
    """Test suite for read_request function."""

    @patch('cdds.common.request.request.validate_request')
    @patch('cdds.common.request.request.Request.from_config')
    @patch('cdds.common.request.request.load_cdds_plugins')
    @patch('cdds.common.request.request.read_request_config')
    @patch('cdds.common.request.request.Calendar')
    def test_read_request_reads_and_returns_request(self, mock_calendar, mock_read_config,
                                                     mock_load_plugins, mock_from_config,
                                                     mock_validate):
        """Test that read_request successfully reads and returns a Request."""
        config = create_minimal_config()
        config.add_section('common')
        config.set('common', 'mode', 'strict')
        mock_read_config.return_value = config

        mock_request = Mock(spec=Request)
        mock_request.common = Mock()
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)
        mock_request.conversion = Mock()
        mock_request.conversion.model_params_dir = None
        mock_from_config.return_value = mock_request

        result = read_request('/path/to/config.cfg')

        assert result == mock_request
        mock_read_config.assert_called_once_with('/path/to/config.cfg')
        mock_load_plugins.assert_called_once_with(config)

    @patch('cdds.common.request.request.validate_request')
    @patch('cdds.common.request.request.Request.from_config')
    @patch('cdds.common.request.request.load_cdds_plugins')
    @patch('cdds.common.request.request.read_request_config')
    @patch('cdds.common.request.request.Calendar')
    def test_read_request_sets_calendar_mode(self, mock_calendar, mock_read_config,
                                              mock_load_plugins, mock_from_config,
                                              mock_validate):
        """Test that read_request sets the calendar mode."""
        config = create_minimal_config()
        config.set('metadata', 'calendar', 'proleptic_gregorian')
        config.add_section('common')
        config.set('common', 'mode', 'strict')
        mock_read_config.return_value = config

        mock_request = Mock(spec=Request)
        mock_request.common = Mock()
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)
        mock_request.conversion = Mock()
        mock_request.conversion.model_params_dir = None
        mock_from_config.return_value = mock_request

        mock_calendar_instance = Mock()
        mock_calendar.default.return_value = mock_calendar_instance

        read_request('/path/to/config.cfg')

        mock_calendar_instance.set_mode.assert_called_once_with('proleptic_gregorian')

    @patch('cdds.common.request.request.validate_request')
    @patch('cdds.common.request.request.Request.from_config')
    @patch('cdds.common.request.request.load_cdds_plugins')
    @patch('cdds.common.request.request.read_request_config')
    @patch('cdds.common.request.request.Calendar')
    def test_read_request_validates_request_in_strict_mode(self, mock_calendar, mock_read_config,
                                                            mock_load_plugins, mock_from_config,
                                                            mock_validate):
        """Test that read_request validates request when not in relaxed mode."""
        config = create_minimal_config()
        config.add_section('common')
        config.set('common', 'mode', 'strict')
        mock_read_config.return_value = config

        mock_request = Mock(spec=Request)
        mock_request.common = Mock()
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)
        mock_request.conversion = Mock()
        mock_request.conversion.model_params_dir = None
        mock_from_config.return_value = mock_request

        read_request('/path/to/config.cfg')

        mock_validate.assert_called_once_with(mock_request)

    @patch('cdds.common.request.request.validate_request')
    @patch('cdds.common.request.request.Request.from_config')
    @patch('cdds.common.request.request.load_cdds_plugins')
    @patch('cdds.common.request.request.read_request_config')
    @patch('cdds.common.request.request.Calendar')
    def test_read_request_skips_validation_in_relaxed_mode(self, mock_calendar, mock_read_config,
                                                            mock_load_plugins, mock_from_config,
                                                            mock_validate):
        """Test that read_request skips validation in relaxed cmor mode."""
        config = create_minimal_config()
        config.add_section('common')
        config.set('common', 'mode', 'relaxed')
        mock_read_config.return_value = config

        mock_request = Mock(spec=Request)
        mock_request.common = Mock()
        mock_request.common.is_relaxed_cmor = Mock(return_value=True)
        mock_request.conversion = Mock()
        mock_request.conversion.model_params_dir = None
        mock_from_config.return_value = mock_request

        read_request('/path/to/config.cfg')

        mock_validate.assert_not_called()

    @patch('cdds.common.request.request.PluginStore')
    @patch('cdds.common.request.request.validate_request')
    @patch('cdds.common.request.request.Request.from_config')
    @patch('cdds.common.request.request.load_cdds_plugins')
    @patch('cdds.common.request.request.read_request_config')
    @patch('cdds.common.request.request.Calendar')
    def test_read_request_overloads_model_params_when_specified(
            self, mock_calendar, mock_read_config, mock_load_plugins,
            mock_from_config, mock_validate, mock_plugin_store):
        """Test that read_request overloads model parameters when specified."""
        config = create_minimal_config()
        config.add_section('common')
        config.set('common', 'mode', 'strict')
        mock_read_config.return_value = config

        mock_request = Mock(spec=Request)
        mock_request.common = Mock()
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)
        mock_request.conversion = Mock()
        mock_request.conversion.model_params_dir = '/path/to/model_params'
        mock_from_config.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        read_request('/path/to/config.cfg')

        mock_plugin.overload_models_parameters.assert_called_once_with('/path/to/model_params')


class TestReadRequestFromRoseSuiteInfo:
    """Test suite for read_request_from_rose_suite_info function."""

    @patch('cdds.common.request.request.Request.from_rose_suite_info')
    @patch('cdds.common.request.request.validate_rose_suite')
    @patch('cdds.common.request.request.load_rose_suite_info')
    def test_read_request_from_rose_suite_info_success(self, mock_load_suite,
                                                        mock_validate, mock_from_suite):
        """Test that read_request_from_rose_suite_info successfully creates request."""
        mock_suite_info = Mock(spec=RoseSuiteInfo)
        mock_load_suite.return_value = mock_suite_info
        mock_validate.return_value = True

        mock_request = Mock(spec=Request)
        mock_from_suite.return_value = mock_request

        arguments = Mock(spec=RoseSuiteArguments)
        result = read_request_from_rose_suite_info('svn://example.com/suite', arguments)

        assert result == mock_request
        mock_load_suite.assert_called_once_with('svn://example.com/suite', arguments)
        mock_validate.assert_called_once_with(mock_suite_info)
        mock_from_suite.assert_called_once_with(mock_suite_info, arguments)

    @patch('cdds.common.request.request.Request.from_rose_suite_info')
    @patch('cdds.common.request.request.validate_rose_suite')
    @patch('cdds.common.request.request.load_rose_suite_info')
    def test_read_request_from_rose_suite_info_validation_failure(self, mock_load_suite,
                                                                   mock_validate, mock_from_suite):
        """Test that read_request_from_rose_suite_info raises error on validation failure."""
        mock_suite_info = Mock(spec=RoseSuiteInfo)
        mock_load_suite.return_value = mock_suite_info
        mock_validate.return_value = False

        arguments = Mock(spec=RoseSuiteArguments)

        with pytest.raises(RuntimeError, match='One or more CRITICAL errors'):
            read_request_from_rose_suite_info('svn://example.com/suite', arguments)

        mock_from_suite.assert_not_called()

    @patch('cdds.common.request.request.Request.from_rose_suite_info')
    @patch('cdds.common.request.request.validate_rose_suite')
    @patch('cdds.common.request.request.load_rose_suite_info')
    def test_read_request_from_rose_suite_info_passes_arguments(self, mock_load_suite,
                                                                 mock_validate, mock_from_suite):
        """Test that read_request_from_rose_suite_info passes arguments correctly."""
        mock_suite_info = Mock(spec=RoseSuiteInfo)
        mock_load_suite.return_value = mock_suite_info
        mock_validate.return_value = True
        mock_request = Mock(spec=Request)
        mock_from_suite.return_value = mock_request

        arguments = RoseSuiteArguments(
            suite='test_suite',
            package='test_package'
        )

        read_request_from_rose_suite_info('svn://example.com/suite', arguments)

        # Verify arguments were passed to load_rose_suite_info
        call_args = mock_load_suite.call_args[0]
        assert call_args[1] == arguments

        # Verify arguments were passed to from_rose_suite_info
        call_args = mock_from_suite.call_args[0]
        assert call_args[1] == arguments
