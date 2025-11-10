# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive test suite for cdds.common.request.request module
Tests the Request class and read_request functions
"""
import os
import tempfile
import pytest
from configparser import ConfigParser
from unittest.mock import Mock, patch, MagicMock
from metomi.isodatetime.data import TimePoint

from cdds.common.request.request import (
    Request,
    read_request,
    read_request_config,
    load_cdds_plugins
)
from cdds.common.request.metadata_section import MetadataSection
from cdds.common.request.common_section import CommonSection
from cdds.common.request.data_section import DataSection
from cdds.common.request.attributes_section import GlobalAttributesSection
from cdds.common.request.misc_section import MiscSection
from cdds.common.request.inventory_section import InventorySection
from cdds.common.request.conversion_section import ConversionSection


class TestRequest:
    """Tests for the Request dataclass"""

    def test_request_default_initialization(self):
        """Test Request can be initialized with default values"""
        request = Request()

        assert isinstance(request.metadata, MetadataSection)
        assert isinstance(request.netcdf_global_attributes, GlobalAttributesSection)
        assert isinstance(request.common, CommonSection)
        assert isinstance(request.data, DataSection)
        assert isinstance(request.misc, MiscSection)
        assert isinstance(request.inventory, InventorySection)
        assert isinstance(request.conversion, ConversionSection)

    def test_request_with_custom_sections(self):
        """Test Request initialization with custom section objects"""
        # Create custom sections with minimal required fields
        # Note: These would normally fail validation, but we're testing structure
        with patch('cdds.common.request.metadata_section.validate_metadata_section'):
            with patch('cdds.common.request.common_section.validate_common_section'):
                with patch('cdds.common.request.data_section.validate_data_section'):
                    with patch('cdds.common.request.misc_section.validate_misc_section'):
                        with patch('cdds.common.request.inventory_section.validate_inventory_section'):
                            metadata = MetadataSection(
                                model_id='TestModel',
                                mip_era='CMIP6',
                                calendar='gregorian',
                                branch_method='no parent'
                            )
                            common = CommonSection(mode='relaxed')
                            data = DataSection(model_workflow_id='test-workflow')

                            request = Request(
                                metadata=metadata,
                                common=common,
                                data=data
                            )

                            assert request.metadata.model_id == 'TestModel'
                            assert request.common.mode == 'relaxed'
                            assert request.data.model_workflow_id == 'test-workflow'

    def test_request_items_property(self):
        """Test that items property returns merged dictionary from all sections"""
        request = Request()
        items = request.items

        assert isinstance(items, dict)
        # Items should contain keys from all sections
        # The exact keys depend on section implementations, but we can verify it's not empty
        assert len(items) > 0

    def test_request_items_global_attributes(self):
        """Test items_global_attributes property"""
        # Test with empty attributes
        request = Request()
        attrs = request.items_global_attributes
        assert isinstance(attrs, dict)

        # Test with some attributes
        global_attrs = GlobalAttributesSection(attributes={'test_attr': 'test_value'})
        request = Request(netcdf_global_attributes=global_attrs)
        attrs = request.items_global_attributes
        assert attrs == {'test_attr': 'test_value'}

    def test_request_items_for_cmor(self):
        """Test items_for_cmor property returns correct CMOR items"""
        with patch('cdds.common.request.metadata_section.validate_metadata_section'):
            metadata = MetadataSection(
                mip='CMIP',
                model_id='TestModel',
                model_type=['AOGCM'],
                calendar='gregorian',
                branch_method='no parent',
                mip_era='CMIP6'
            )
            request = Request(metadata=metadata)

            cmor_items = request.items_for_cmor
            assert cmor_items['activity_id'] == 'CMIP'
            assert cmor_items['source_id'] == 'TestModel'
            assert cmor_items['source_type'] == ['AOGCM']

    def test_request_flattened_items(self):
        """Test flattened_items property flattens nested dictionaries"""
        with patch('cdds.common.request.metadata_section.validate_metadata_section'):
            metadata = MetadataSection(
                model_id='TestModel',
                mip_era='CMIP6',
                calendar='gregorian',
                branch_method='no parent'
            )
            request = Request(metadata=metadata)

            flattened = request.flattened_items
            assert isinstance(flattened, dict)
            # Verify no nested dicts
            for value in flattened.values():
                assert not isinstance(value, dict)

    @patch('cdds.common.request.metadata_section.validate_metadata_section')
    @patch('cdds.common.request.common_section.validate_common_section')
    @patch('cdds.common.request.data_section.validate_data_section')
    @patch('cdds.common.request.misc_section.validate_misc_section')
    @patch('cdds.common.request.inventory_section.validate_inventory_section')
    def test_request_from_config(self, mock_inv_val, mock_misc_val, mock_data_val,
                                  mock_common_val, mock_meta_val):
        """Test Request.from_config creates Request from ConfigParser"""
        config = ConfigParser()

        # Add minimal required sections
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

        config.add_section('common')
        config.set('common', 'mode', 'relaxed')
        config.set('common', 'root_proc_dir', '/tmp/proc')
        config.set('common', 'root_data_dir', '/tmp/data')
        config.set('common', 'workflow_basename', 'test_workflow')

        config.add_section('data')
        config.set('data', 'model_workflow_id', 'test-workflow-123')
        config.set('data', 'variable_list_file', '/tmp/vars.txt')

        with patch('cdds.common.plugins.plugins.PluginStore'):
            request = Request.from_config(config)

            assert isinstance(request, Request)
            assert request.metadata.model_id == 'TestModel'
            assert request.common.mode == 'relaxed'
            assert request.data.model_workflow_id == 'test-workflow-123'

    def test_request_write(self):
        """Test Request.write writes configuration to file"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, 'test_request.cfg')

            # Create a simple request
            with patch('cdds.common.request.metadata_section.validate_metadata_section'):
                with patch('cdds.common.request.common_section.validate_common_section'):
                    with patch('cdds.common.request.data_section.validate_data_section'):
                        with patch('cdds.common.request.misc_section.validate_misc_section'):
                            with patch('cdds.common.request.inventory_section.validate_inventory_section'):
                                with patch('cdds.common.plugins.plugins.PluginStore'):
                                    metadata = MetadataSection(
                                        model_id='TestModel',
                                        mip_era='CMIP6',
                                        experiment_id='historical',
                                        variant_label='r1i1p1f1',
                                        calendar='gregorian',
                                        branch_method='no parent'
                                    )
                                    common = CommonSection(mode='relaxed')
                                    data = DataSection(model_workflow_id='test-workflow')

                                    request = Request(metadata=metadata, common=common, data=data)
                                    request.write(config_file)

            # Verify file was created and contains expected sections
            assert os.path.exists(config_file)

            written_config = ConfigParser()
            written_config.read(config_file)

            assert written_config.has_section('metadata')
            assert written_config.has_section('common')
            assert written_config.has_section('data')


class TestReadRequestConfig:
    """Tests for read_request_config function"""

    def test_read_request_config_basic(self):
        """Test reading a basic request configuration file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write('[metadata]\n')
            f.write('model_id = TestModel\n')
            f.write('mip_era = CMIP6\n')
            f.write('\n[common]\n')
            f.write('mode = strict\n')
            config_path = f.name

        try:
            config = read_request_config(config_path)

            assert isinstance(config, ConfigParser)
            assert config.get('metadata', 'model_id') == 'TestModel'
            assert config.get('metadata', 'mip_era') == 'CMIP6'
            assert config.get('common', 'mode') == 'strict'
        finally:
            os.unlink(config_path)

    def test_read_request_config_nonexistent_file(self):
        """Test reading a non-existent file raises RuntimeError"""
        with pytest.raises(RuntimeError) as exc_info:
            read_request_config('/nonexistent/path/to/file.cfg')

        assert 'not found' in str(exc_info.value)

    def test_read_request_config_with_inheritance(self):
        """Test reading config with inheritance from template"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create template file
            template_path = os.path.join(tmpdir, 'template.cfg')
            with open(template_path, 'w') as f:
                f.write('[metadata]\n')
                f.write('model_id = TemplateModel\n')
                f.write('mip_era = CMIP6\n')
                f.write('\n[common]\n')
                f.write('mode = strict\n')

            # Create request file with inheritance
            request_path = os.path.join(tmpdir, 'request.cfg')
            with open(request_path, 'w') as f:
                f.write('[inheritance]\n')
                f.write(f'template = {template_path}\n')
                f.write('\n[metadata]\n')
                f.write('experiment_id = historical\n')

            config = read_request_config(request_path)

            # Should have values from both template and request
            assert config.get('metadata', 'model_id') == 'TemplateModel'
            assert config.get('metadata', 'mip_era') == 'CMIP6'
            assert config.get('metadata', 'experiment_id') == 'historical'
            assert config.get('common', 'mode') == 'strict'

    def test_read_request_config_with_missing_template(self):
        """Test that missing template file raises RuntimeError"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write('[inheritance]\n')
            f.write('template = /nonexistent/template.cfg\n')
            f.write('\n[metadata]\n')
            f.write('model_id = TestModel\n')
            config_path = f.name

        try:
            with pytest.raises(RuntimeError) as exc_info:
                read_request_config(config_path)

            assert 'template field' in str(exc_info.value)
            assert 'was not found' in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_read_request_config_preserves_case(self):
        """Test that option names preserve case (not converted to lowercase)"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write('[metadata]\n')
            f.write('ModelID = TestModel\n')
            f.write('MIP_Era = CMIP6\n')
            config_path = f.name

        try:
            config = read_request_config(config_path)

            # Check case is preserved
            assert config.has_option('metadata', 'ModelID')
            assert config.has_option('metadata', 'MIP_Era')
            assert config.get('metadata', 'ModelID') == 'TestModel'
        finally:
            os.unlink(config_path)

    def test_read_request_config_with_comments(self):
        """Test that inline comments are handled correctly"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write('[metadata]\n')
            f.write('model_id = TestModel  # This is a comment\n')
            f.write('mip_era = CMIP6\n')
            config_path = f.name

        try:
            config = read_request_config(config_path)

            # Value should not include comment
            value = config.get('metadata', 'model_id')
            assert value.strip() == 'TestModel'
            assert '#' not in value
        finally:
            os.unlink(config_path)


class TestLoadCddsPlugins:
    """Tests for load_cdds_plugins function"""

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_basic(self, mock_load_plugin):
        """Test loading plugins with basic configuration"""
        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'mip_era', 'CMIP6')
        config.add_section('common')

        load_cdds_plugins(config)

        # Should load plugin with mip_era as plugin_id
        mock_load_plugin.assert_called_once_with('CMIP6', None, None)

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_with_external_plugin(self, mock_load_plugin):
        """Test loading plugins with external plugin specified"""
        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'mip_era', 'CMIP6')
        config.add_section('common')
        config.set('common', 'external_plugin', 'my_custom_plugin')
        config.set('common', 'external_plugin_location', '/path/to/plugin')

        load_cdds_plugins(config)

        mock_load_plugin.assert_called_once_with('CMIP6', 'my_custom_plugin', '/path/to/plugin')

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_with_force_plugin(self, mock_load_plugin):
        """Test loading plugins with force_plugin overriding mip_era"""
        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'mip_era', 'CMIP6')
        config.add_section('common')
        config.set('common', 'force_plugin', 'CMIP5')

        load_cdds_plugins(config)

        # force_plugin should override mip_era
        mock_load_plugin.assert_called_once_with('CMIP5', None, None)

    @patch('cdds.common.request.request.load_plugin')
    def test_load_cdds_plugins_with_all_options(self, mock_load_plugin):
        """Test loading plugins with all plugin options specified"""
        config = ConfigParser()
        config.add_section('metadata')
        config.set('metadata', 'mip_era', 'CMIP6')
        config.add_section('common')
        config.set('common', 'external_plugin', 'custom_plugin')
        config.set('common', 'external_plugin_location', '/custom/path')
        config.set('common', 'force_plugin', 'CORDEX')

        load_cdds_plugins(config)

        # force_plugin should be used as plugin_id
        mock_load_plugin.assert_called_once_with('CORDEX', 'custom_plugin', '/custom/path')


class TestReadRequest:
    """Tests for read_request function (integration tests)"""

    @pytest.mark.skip(reason="Requires full environment setup with plugins")
    def test_read_request_full_integration(self):
        """Full integration test for reading a request

        Skipped: This test requires a complete CDDS environment with:
        - CDDS_ETC environment variable set
        - Plugin infrastructure available
        - Valid request configuration file
        """
        pass

    @patch('cdds.common.request.request.read_request_config')
    @patch('cdds.common.request.request.load_cdds_plugins')
    @patch('cdds.common.request.request.Request.from_config')
    @patch('cdds.common.request.request.validate_request')
    @patch('cdds.common.request.request.Calendar')
    @patch('cdds.common.request.request.PluginStore')
    def test_read_request_calls_validation_in_strict_mode(
        self, mock_plugin_store, mock_calendar, mock_validate,
        mock_from_config, mock_load_plugins, mock_read_config
    ):
        """Test that validate_request is called when not in relaxed mode"""
        # Setup mocks
        mock_config = MagicMock()
        mock_config.get.return_value = 'gregorian'
        mock_read_config.return_value = mock_config

        mock_request = MagicMock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_request.conversion.model_params_dir = None
        mock_from_config.return_value = mock_request

        # Call function
        read_request('/fake/path/request.cfg')

        # Verify validation was called
        mock_validate.assert_called_once_with(mock_request)

    @patch('cdds.common.request.request.read_request_config')
    @patch('cdds.common.request.request.load_cdds_plugins')
    @patch('cdds.common.request.request.Request.from_config')
    @patch('cdds.common.request.request.validate_request')
    @patch('cdds.common.request.request.Calendar')
    @patch('cdds.common.request.request.PluginStore')
    def test_read_request_skips_validation_in_relaxed_mode(
        self, mock_plugin_store, mock_calendar, mock_validate,
        mock_from_config, mock_load_plugins, mock_read_config
    ):
        """Test that validate_request is skipped in relaxed CMOR mode"""
        # Setup mocks
        mock_config = MagicMock()
        mock_config.get.return_value = 'gregorian'
        mock_read_config.return_value = mock_config

        mock_request = MagicMock()
        mock_request.common.is_relaxed_cmor.return_value = True
        mock_request.conversion.model_params_dir = None
        mock_from_config.return_value = mock_request

        # Call function
        read_request('/fake/path/request.cfg')

        # Verify validation was NOT called
        mock_validate.assert_not_called()

    @patch('cdds.common.request.request.read_request_config')
    @patch('cdds.common.request.request.load_cdds_plugins')
    @patch('cdds.common.request.request.Request.from_config')
    @patch('cdds.common.request.request.Calendar')
    @patch('cdds.common.request.request.PluginStore')
    def test_read_request_sets_calendar(
        self, mock_plugin_store, mock_calendar_class,
        mock_from_config, mock_load_plugins, mock_read_config
    ):
        """Test that calendar is set from config"""
        # Setup mocks
        mock_config = MagicMock()
        mock_config.get.return_value = 'gregorian'
        mock_read_config.return_value = mock_config

        mock_request = MagicMock()
        mock_request.common.is_relaxed_cmor.return_value = True
        mock_request.conversion.model_params_dir = None
        mock_from_config.return_value = mock_request

        mock_calendar = MagicMock()
        mock_calendar_class.default.return_value = mock_calendar

        # Call function
        read_request('/fake/path/request.cfg')

        # Verify calendar was set
        mock_config.get.assert_any_call('metadata', 'calendar')
        mock_calendar.set_mode.assert_called_once_with('gregorian')
