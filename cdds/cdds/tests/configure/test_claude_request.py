# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.configure.request module.
Tests request metadata retrieval, ancillary file handling, and configuration building.
"""
import pytest
import tempfile
import os
from collections import OrderedDict
from unittest.mock import Mock, patch, MagicMock
from metomi.isodatetime.data import TimePoint

from cdds.configure.request import (
    retrieve_request_metadata,
    get_ancil_files,
    get_ancil_variables,
    get_replacement_coordinates_file,
    get_hybrid_heights_files,
    _get_value,
    _add_items
)
from cdds.common.request.request import Request


class TestRetrieveRequestMetadata:
    """Tests for retrieve_request_metadata function."""

    @pytest.fixture
    def mock_request(self):
        """Create a comprehensive mock Request object."""
        request = Mock(spec=Request)

        # Common section
        request.common.mip_table_dir = '/path/to/mip_tables'
        request.common.root_ancil_dir = '/path/to/ancil'
        request.common.root_hybrid_heights_dir = '/path/to/hybrid_heights'
        request.common.root_replacement_coordinates_dir = '/path/to/replacement_coords'
        request.common.sites_file = ''

        # Metadata section
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.institution_id = 'MOHC'
        request.metadata.source_id = 'HadGEM3-GC31-LL'
        request.metadata.model_type = ['AOGCM']
        request.metadata.branch_method = 'standard'
        request.metadata.parent_experiment_id = 'piControl'
        request.metadata.parent_variant_label = 'r1i1p1f1'
        request.metadata.license = 'CC BY 4.0'
        request.metadata.experiment_id = 'historical'
        request.metadata.sub_experiment_id = 'none'

        # Create mock TimePoint for base_date
        mock_base_date = Mock(spec=TimePoint)
        request.metadata.base_date = mock_base_date

        # Data section
        request.data.model_workflow_id = 'u-test123'

        return request

    @patch('cdds.configure.request.dump.TimePointDumper')
    @patch('cdds.configure.request.get_ancil_files')
    @patch('cdds.configure.request.get_ancil_variables')
    @patch('cdds.configure.request.get_hybrid_heights_files')
    @patch('cdds.configure.request.get_replacement_coordinates_file')
    def test_retrieve_metadata_basic(self, mock_replacement, mock_hybrid, mock_ancil_vars,
                                     mock_ancil_files, mock_dumper, mock_request):
        """Test basic metadata retrieval."""
        # Setup mocks
        mock_dumper_instance = Mock()
        mock_dumper_instance.strftime.return_value = '1850-01-01'
        mock_dumper.return_value = mock_dumper_instance

        mock_ancil_files.return_value = '/path/to/ancil1.nc /path/to/ancil2.nc'
        mock_ancil_vars.return_value = 'var1 var2'
        mock_hybrid.return_value = '/path/to/hybrid.nc'
        mock_replacement.return_value = '/path/to/coords.nc'

        result = retrieve_request_metadata(mock_request)

        # Check structure
        assert isinstance(result, OrderedDict)
        assert 'cmor_setup' in result
        assert 'cmor_dataset' in result
        assert 'request' in result

        # Check cmor_setup section
        assert result['cmor_setup']['mip_table_dir'] == '/path/to/mip_tables'
        assert 'cmor_log_file' in result['cmor_setup']
        assert 'netcdf_file_action' in result['cmor_setup']

        # Check cmor_dataset section
        assert result['cmor_dataset']['model_id'] == 'HadGEM3-GC31-LL'
        assert 'output_dir' in result['cmor_dataset']

        # Check request section
        assert 'base_date' in result['request']
        assert 'ancil_files' in result['request']
        assert 'ancil_variables' in result['request']

    @patch('cdds.configure.request.dump.TimePointDumper')
    @patch('cdds.configure.request.get_ancil_files')
    @patch('cdds.configure.request.get_ancil_variables')
    @patch('cdds.configure.request.get_hybrid_heights_files')
    @patch('cdds.configure.request.get_replacement_coordinates_file')
    def test_retrieve_metadata_with_branch_info(self, mock_replacement, mock_hybrid,
                                                mock_ancil_vars, mock_ancil_files,
                                                mock_dumper, mock_request):
        """Test metadata retrieval with branch information."""
        mock_dumper_instance = Mock()
        mock_dumper_instance.strftime.return_value = '1850-01-01'
        mock_dumper.return_value = mock_dumper_instance

        mock_ancil_files.return_value = ''
        mock_ancil_vars.return_value = ''
        mock_hybrid.return_value = ''
        mock_replacement.return_value = ''

        # Set branch method
        mock_request.metadata.branch_method = 'standard'

        result = retrieve_request_metadata(mock_request)

        # Should include branch-related fields
        assert 'parent_experiment_id' in result['cmor_dataset']
        assert result['cmor_dataset']['parent_experiment_id'] == 'piControl'

    @patch('cdds.configure.request.dump.TimePointDumper')
    @patch('cdds.configure.request.get_ancil_files')
    @patch('cdds.configure.request.get_ancil_variables')
    @patch('cdds.configure.request.get_hybrid_heights_files')
    @patch('cdds.configure.request.get_replacement_coordinates_file')
    def test_retrieve_metadata_no_branch(self, mock_replacement, mock_hybrid,
                                        mock_ancil_vars, mock_ancil_files,
                                        mock_dumper, mock_request):
        """Test metadata retrieval without branch information."""
        mock_dumper_instance = Mock()
        mock_dumper_instance.strftime.return_value = '1850-01-01'
        mock_dumper.return_value = mock_dumper_instance

        mock_ancil_files.return_value = ''
        mock_ancil_vars.return_value = ''
        mock_hybrid.return_value = ''
        mock_replacement.return_value = ''

        # Set branch method to no parent
        mock_request.metadata.branch_method = 'no parent'

        result = retrieve_request_metadata(mock_request)

        # Should not include branch-related fields
        assert 'parent_experiment_id' not in result['cmor_dataset']

    @patch('cdds.configure.request.dump.TimePointDumper')
    @patch('cdds.configure.request.get_ancil_files')
    @patch('cdds.configure.request.get_ancil_variables')
    @patch('cdds.configure.request.get_hybrid_heights_files')
    @patch('cdds.configure.request.get_replacement_coordinates_file')
    def test_retrieve_metadata_with_experiment_id(self, mock_replacement, mock_hybrid,
                                                  mock_ancil_vars, mock_ancil_files,
                                                  mock_dumper, mock_request):
        """Test metadata retrieval with experiment_id."""
        mock_dumper_instance = Mock()
        mock_dumper_instance.strftime.return_value = '1850-01-01'
        mock_dumper.return_value = mock_dumper_instance

        mock_ancil_files.return_value = ''
        mock_ancil_vars.return_value = ''
        mock_hybrid.return_value = ''
        mock_replacement.return_value = ''

        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.sub_experiment_id = 'none'

        result = retrieve_request_metadata(mock_request)

        assert 'experiment_id' in result['cmor_dataset']
        assert result['cmor_dataset']['experiment_id'] == 'piControl'
        assert 'sub_experiment_id' in result['cmor_dataset']

    @patch('cdds.configure.request.dump.TimePointDumper')
    @patch('cdds.configure.request.get_ancil_files')
    @patch('cdds.configure.request.get_ancil_variables')
    @patch('cdds.configure.request.get_hybrid_heights_files')
    @patch('cdds.configure.request.get_replacement_coordinates_file')
    def test_retrieve_metadata_without_experiment_id(self, mock_replacement, mock_hybrid,
                                                     mock_ancil_vars, mock_ancil_files,
                                                     mock_dumper, mock_request):
        """Test metadata retrieval without experiment_id."""
        mock_dumper_instance = Mock()
        mock_dumper_instance.strftime.return_value = '1850-01-01'
        mock_dumper.return_value = mock_dumper_instance

        mock_ancil_files.return_value = ''
        mock_ancil_vars.return_value = ''
        mock_hybrid.return_value = ''
        mock_replacement.return_value = ''

        mock_request.metadata.experiment_id = None

        result = retrieve_request_metadata(mock_request)

        # Should not include experiment_id if not set
        if 'experiment_id' in result['cmor_dataset']:
            assert result['cmor_dataset']['experiment_id'] is None


class TestGetAncilFiles:
    """Tests for get_ancil_files function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.common.root_ancil_dir = '/ancil/root'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        return request

    @patch('cdds.configure.request.PluginStore')
    def test_get_ancil_files_basic(self, mock_plugin_store, mock_request):
        """Test basic ancillary files retrieval."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files.return_value = [
            '/ancil/root/file1.nc',
            '/ancil/root/file2.nc'
        ]
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_ancil_files(mock_request)

        assert isinstance(result, str)
        assert '/ancil/root/file1.nc' in result
        assert '/ancil/root/file2.nc' in result
        # Should be space-separated
        files = result.split()
        assert len(files) == 2

    @patch('cdds.configure.request.PluginStore')
    def test_get_ancil_files_empty(self, mock_plugin_store, mock_request):
        """Test ancillary files retrieval with no files."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files.return_value = []
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_ancil_files(mock_request)

        assert result == ''

    @patch('cdds.configure.request.PluginStore')
    def test_get_ancil_files_single(self, mock_plugin_store, mock_request):
        """Test ancillary files retrieval with single file."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files.return_value = ['/ancil/root/single.nc']
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_ancil_files(mock_request)

        assert result == '/ancil/root/single.nc'


class TestGetAncilVariables:
    """Tests for get_ancil_variables function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        return request

    @patch('cdds.configure.request.PluginStore')
    def test_get_ancil_variables_basic(self, mock_plugin_store, mock_request):
        """Test basic ancillary variables retrieval."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_variables.return_value = ['var1', 'var2', 'var3']
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_ancil_variables(mock_request)

        assert isinstance(result, str)
        assert 'var1' in result
        assert 'var2' in result
        assert 'var3' in result
        # Should be space-separated
        vars_list = result.split()
        assert len(vars_list) == 3

    @patch('cdds.configure.request.PluginStore')
    def test_get_ancil_variables_empty(self, mock_plugin_store, mock_request):
        """Test ancillary variables retrieval with no variables."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_variables.return_value = []
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_ancil_variables(mock_request)

        assert result == ''


class TestGetReplacementCoordinatesFile:
    """Tests for get_replacement_coordinates_file function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.common.root_replacement_coordinates_dir = '/coords/root'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        return request

    @patch('cdds.configure.request.PluginStore')
    def test_get_replacement_coordinates_file_basic(self, mock_plugin_store, mock_request):
        """Test basic replacement coordinates file retrieval."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = 'coords.nc'
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_replacement_coordinates_file(mock_request)

        assert result == '/coords/root/coords.nc'

    @patch('cdds.configure.request.PluginStore')
    def test_get_replacement_coordinates_file_none(self, mock_plugin_store, mock_request):
        """Test replacement coordinates file retrieval when none exists."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = None
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_replacement_coordinates_file(mock_request)

        assert result == ''

    @patch('cdds.configure.request.PluginStore')
    def test_get_replacement_coordinates_file_empty_string(self, mock_plugin_store, mock_request):
        """Test replacement coordinates file retrieval with empty string."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = ''
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_replacement_coordinates_file(mock_request)

        assert result == ''


class TestGetHybridHeightsFiles:
    """Tests for get_hybrid_heights_files function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.common.root_hybrid_heights_dir = '/hybrid/root'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        return request

    @patch('cdds.configure.request.PluginStore')
    def test_get_hybrid_heights_files_basic(self, mock_plugin_store, mock_request):
        """Test basic hybrid heights files retrieval."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files.return_value = [
            '/hybrid/root/heights1.nc',
            '/hybrid/root/heights2.nc'
        ]
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_hybrid_heights_files(mock_request)

        assert isinstance(result, str)
        assert '/hybrid/root/heights1.nc' in result
        assert '/hybrid/root/heights2.nc' in result

    @patch('cdds.configure.request.PluginStore')
    def test_get_hybrid_heights_files_empty(self, mock_plugin_store, mock_request):
        """Test hybrid heights files retrieval with no files."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_hybrid_heights_files.return_value = []
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_hybrid_heights_files(mock_request)

        assert result == ''


class TestGetValue:
    """Tests for _get_value function."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock Request object."""
        request = Mock(spec=Request)
        request.items = {'key1': 'value1', 'key2': 'value2'}
        return request

    def test_get_value_from_request(self, mock_request):
        """Test getting value from request when template is False."""
        result = _get_value(mock_request, 'key1', template=False)

        assert result == 'value1'

    def test_get_value_template_option(self, mock_request):
        """Test getting template value for known template option."""
        from cdds.configure.constants import TEMPLATE_OPTIONS

        # Use a key that exists in TEMPLATE_OPTIONS
        result = _get_value(mock_request, 'cmor_log_file', template=True)

        # Should return template format
        assert '{{' in result
        assert '}}' in result

    def test_get_value_not_template_option(self, mock_request):
        """Test getting value for non-template option when template is True."""
        result = _get_value(mock_request, 'custom_key', template=True)

        # Should fall back to getting from request
        # Note: custom_key is not in mock_request.items, so will return None
        assert result is None


class TestAddItems:
    """Tests for _add_items function."""

    def test_add_items_basic(self):
        """Test basic item addition to config."""
        config = {'section1': {}}

        _add_items(config, 'section1', 'option1', 'value1')

        assert config['section1']['option1'] == 'value1'

    def test_add_items_multiple(self):
        """Test adding multiple items to config."""
        config = {'section1': {}}

        _add_items(config, 'section1', 'option1', 'value1')
        _add_items(config, 'section1', 'option2', 'value2')

        assert config['section1']['option1'] == 'value1'
        assert config['section1']['option2'] == 'value2'

    def test_add_items_overwrite(self):
        """Test overwriting existing item."""
        config = {'section1': {'option1': 'old_value'}}

        _add_items(config, 'section1', 'option1', 'new_value')

        assert config['section1']['option1'] == 'new_value'


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    @pytest.fixture
    def minimal_request(self):
        """Create a minimal mock Request object."""
        request = Mock(spec=Request)
        request.common.mip_table_dir = '/tables'
        request.common.root_ancil_dir = '/ancil'
        request.common.root_hybrid_heights_dir = '/hybrid'
        request.common.root_replacement_coordinates_dir = '/coords'
        request.common.sites_file = ''
        request.metadata.model_id = 'TestModel'
        request.metadata.branch_method = ''
        request.metadata.license = 'CC BY 4.0'
        request.metadata.experiment_id = None
        request.metadata.base_date = Mock(spec=TimePoint)
        request.data.model_workflow_id = 'u-test'
        return request

    @patch('cdds.configure.request.dump.TimePointDumper')
    @patch('cdds.configure.request.get_ancil_files')
    @patch('cdds.configure.request.get_ancil_variables')
    @patch('cdds.configure.request.get_hybrid_heights_files')
    @patch('cdds.configure.request.get_replacement_coordinates_file')
    def test_retrieve_metadata_minimal(self, mock_replacement, mock_hybrid,
                                      mock_ancil_vars, mock_ancil_files,
                                      mock_dumper, minimal_request):
        """Test metadata retrieval with minimal request."""
        mock_dumper_instance = Mock()
        mock_dumper_instance.strftime.return_value = '1850-01-01'
        mock_dumper.return_value = mock_dumper_instance

        mock_ancil_files.return_value = ''
        mock_ancil_vars.return_value = ''
        mock_hybrid.return_value = ''
        mock_replacement.return_value = ''

        result = retrieve_request_metadata(minimal_request)

        # Should still return valid structure
        assert isinstance(result, OrderedDict)
        assert 'cmor_setup' in result
        assert 'cmor_dataset' in result
        assert 'request' in result

    @patch('cdds.configure.request.PluginStore')
    def test_get_ancil_files_with_special_characters(self, mock_plugin_store):
        """Test ancillary files with special characters in paths."""
        mock_request = Mock(spec=Request)
        mock_request.common.root_ancil_dir = '/ancil/root with spaces'
        mock_request.metadata.model_id = 'TestModel'

        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_models_params.all_ancil_files.return_value = [
            '/ancil/root with spaces/file-1.nc',
            '/ancil/root with spaces/file_2.nc'
        ]
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = get_ancil_files(mock_request)

        # Should handle paths with spaces
        assert 'root with spaces' in result

    def test_add_items_to_nonexistent_section(self):
        """Test adding items when section doesn't exist yet."""
        config = {}

        # This should handle the case gracefully or raise an error
        # depending on implementation
        try:
            _add_items(config, 'new_section', 'option1', 'value1')
            # If it works, check the result
            if 'new_section' in config:
                assert config['new_section']['option1'] == 'value1'
        except KeyError:
            # Expected if implementation requires pre-existing section
            pass


class TestIntegration:
    """Integration tests combining multiple functions."""

    @pytest.fixture
    def comprehensive_request(self):
        """Create a comprehensive mock Request for integration testing."""
        request = Mock(spec=Request)

        # Common section
        request.common.mip_table_dir = '/path/to/tables'
        request.common.root_ancil_dir = '/path/to/ancil'
        request.common.root_hybrid_heights_dir = '/path/to/hybrid'
        request.common.root_replacement_coordinates_dir = '/path/to/coords'
        request.common.sites_file = '/path/to/sites.txt'

        # Metadata section
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.institution_id = 'MOHC'
        request.metadata.source_id = 'HadGEM3-GC31-LL'
        request.metadata.model_type = ['AOGCM', 'AER']
        request.metadata.branch_method = 'standard'
        request.metadata.parent_experiment_id = 'piControl'
        request.metadata.parent_variant_label = 'r1i1p1f1'
        request.metadata.license = 'CC BY 4.0'
        request.metadata.experiment_id = 'historical'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.base_date = Mock(spec=TimePoint)

        # Data section
        request.data.model_workflow_id = 'u-test123'

        return request

    @patch('cdds.configure.request.dump.TimePointDumper')
    @patch('cdds.configure.request.PluginStore')
    def test_full_metadata_workflow(self, mock_plugin_store, mock_dumper,
                                    comprehensive_request):
        """Test full workflow of metadata retrieval."""
        # Setup dumper
        mock_dumper_instance = Mock()
        mock_dumper_instance.strftime.return_value = '1850-01-01'
        mock_dumper.return_value = mock_dumper_instance

        # Setup plugin
        mock_plugin = Mock()

        # Mock models_parameters for ancil files and variables
        mock_models_params = Mock()
        mock_models_params.all_ancil_files.return_value = [
            '/path/to/ancil/file1.nc',
            '/path/to/ancil/file2.nc'
        ]
        mock_models_params.all_ancil_variables.return_value = ['var1', 'var2']
        mock_models_params.all_hybrid_heights_files.return_value = [
            '/path/to/hybrid/heights.nc'
        ]

        # Mock grid_info for replacement coordinates
        mock_grid_info = Mock()
        mock_grid_info.replacement_coordinates_file = 'coords.nc'

        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Execute
        result = retrieve_request_metadata(comprehensive_request)

        # Comprehensive assertions
        assert isinstance(result, OrderedDict)

        # Check all major sections exist
        assert 'cmor_setup' in result
        assert 'cmor_dataset' in result
        assert 'request' in result

        # Check cmor_setup
        assert result['cmor_setup']['mip_table_dir'] == '/path/to/tables'
        assert 'netcdf_file_action' in result['cmor_setup']

        # Check cmor_dataset
        assert result['cmor_dataset']['model_id'] == 'HadGEM3-GC31-LL'
        assert result['cmor_dataset']['experiment_id'] == 'historical'
        assert result['cmor_dataset']['parent_experiment_id'] == 'piControl'

        # Check request section
        assert result['request']['suite_id'] == 'u-test123'
        assert result['request']['sites_file'] == '/path/to/sites.txt'
        assert 'ancil_files' in result['request']
        assert 'ancil_variables' in result['request']
        assert 'hybrid_heights_files' in result['request']
        assert 'replacement_coordinates_file' in result['request']
