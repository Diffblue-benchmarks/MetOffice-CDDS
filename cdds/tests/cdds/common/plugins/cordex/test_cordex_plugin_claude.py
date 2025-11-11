"""
Tests for cdds.common.plugins.cordex.cordex_plugin module.

This module tests the CordexPlugin class which provides the plugin implementation
for CORDEX models. The plugin acts as a facade providing access to:
- Model parameters
- Grid labels
- Stream information
- Global attributes
- Model file information
- License information
- MIP table directory
- MIP table prefix
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.cordex.cordex_plugin import (
    CordexPlugin,
    CORDEX_LICENSE,
)
from cdds.common.plugins.base.base_plugin import MipEra
from cdds.common.plugins.cordex.cordex_grid import CordexGridLabel
from cdds.common.plugins.cordex.cordex_models import HadREM3_GA7_05_Params
from cdds.common.plugins.cordex.cordex_attributes import CordexGlobalAttributes
from cdds.common.plugins.file_info import RegionalModelFileInfo
from cdds.common.plugins.streams import StreamInfo


class MockMetadata:
    """Mock metadata object for testing."""
    def __init__(self, institution_id='MOHC', model_id='HadREM3-GA7-05',
                 experiment_id='historical', sub_experiment_id='none',
                 variant_label='r1i1p1f1', mip_era='CORDEX', mip='CORDEX'):
        self.institution_id = institution_id
        self.model_id = model_id
        self.experiment_id = experiment_id
        self.sub_experiment_id = sub_experiment_id
        self.variant_label = variant_label
        self.mip_era = mip_era
        self.mip = mip


class MockCommon:
    """Mock common object for testing."""
    def __init__(self, root_proc_dir='/tmp/proc', root_data_dir='/tmp/data',
                 workflow_basename='test_workflow', package='test_package'):
        self.root_proc_dir = root_proc_dir
        self.root_data_dir = root_data_dir
        self.workflow_basename = workflow_basename
        self.package = package


class MockNetcdfGlobalAttributes:
    """Mock netcdf global attributes object for testing."""
    def __init__(self):
        self.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'MOHC-HadGEM2-ES',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1',
            'version_realization': 'v1'
        }


class MockRequest:
    """Mock request object for testing."""
    def __init__(self, metadata=None, common=None, netcdf_global_attributes=None):
        self.metadata = metadata if metadata is not None else MockMetadata()
        self.common = common if common is not None else MockCommon()
        self.netcdf_global_attributes = netcdf_global_attributes if netcdf_global_attributes is not None else MockNetcdfGlobalAttributes()
        # items_global_attributes is used by RegionalModelFileInfo
        self.items_global_attributes = self.netcdf_global_attributes.attributes


class TestCordexPluginInit:
    """Test suite for CordexPlugin initialization."""

    def test_init(self):
        """Test that CordexPlugin initializes correctly."""
        plugin = CordexPlugin()
        assert plugin is not None

    def test_mip_era_property(self):
        """Test that mip_era property returns CORDEX."""
        plugin = CordexPlugin()
        assert plugin.mip_era == MipEra.CORDEX.value
        assert plugin.mip_era == 'CORDEX'

    def test_is_responsible_for_cordex(self):
        """Test that plugin is responsible for CORDEX."""
        plugin = CordexPlugin()
        assert plugin.is_responsible('CORDEX') is True

    def test_is_not_responsible_for_other_mip_eras(self):
        """Test that plugin is not responsible for other MIP eras."""
        plugin = CordexPlugin()
        assert plugin.is_responsible('CMIP6') is False
        assert plugin.is_responsible('CMIP7') is False
        assert plugin.is_responsible('CMIP6Plus') is False

    def test_is_responsible_case_sensitive(self):
        """Test that is_responsible check is case-sensitive."""
        plugin = CordexPlugin()
        assert plugin.is_responsible('cordex') is False
        assert plugin.is_responsible('Cordex') is False


class TestCordexPluginModelsParameters:
    """Test suite for models_parameters method."""

    def test_models_parameters_returns_hadrem3_ga7_05(self):
        """Test retrieving model parameters for HadREM3-GA7-05."""
        plugin = CordexPlugin()
        params = plugin.models_parameters('HadREM3-GA7-05')

        assert params is not None
        assert isinstance(params, HadREM3_GA7_05_Params)
        assert params.is_model('HadREM3-GA7-05')

    def test_models_parameters_case_insensitive(self):
        """Test that model ID lookup is case-insensitive."""
        plugin = CordexPlugin()

        params_lower = plugin.models_parameters('hadrem3-ga7-05')
        params_upper = plugin.models_parameters('HADREM3-GA7-05')

        assert isinstance(params_lower, HadREM3_GA7_05_Params)
        assert isinstance(params_upper, HadREM3_GA7_05_Params)

    def test_models_parameters_invalid_model_raises_error(self):
        """Test that requesting parameters for invalid model raises ValueError."""
        plugin = CordexPlugin()

        with pytest.raises(ValueError, match='Cannot find any model parameters'):
            plugin.models_parameters('NonExistentModel')

    def test_models_parameters_returns_model_with_data(self):
        """Test that returned model parameters have loaded data."""
        plugin = CordexPlugin()
        params = plugin.models_parameters('HadREM3-GA7-05')

        # Verify the model has loaded configuration data
        streams = params.streams()
        assert len(streams) > 0


class TestCordexPluginOverloadModelsParameters:
    """Test suite for overload_models_parameters method."""

    def test_overload_models_parameters_with_custom_data(self):
        """Test overloading model parameters from custom directory."""
        plugin = CordexPlugin()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a custom model JSON with override data
            custom_json = {
                "stream_file_frequency": {
                    "monthly": ["custom_test_stream"]
                },
                "cycle_length": {
                    "custom_test_stream": "P1Y"
                },
                "memory": {
                    "custom_test_stream": "16G"
                }
            }

            json_path = os.path.join(tmpdir, 'HadREM3-GA7-05.json')
            with open(json_path, 'w') as f:
                json.dump(custom_json, f)

            # Overload the parameters
            plugin.overload_models_parameters(tmpdir)

            # Verify the custom data was loaded
            params = plugin.models_parameters('HadREM3-GA7-05')
            streams = params.streams()
            assert 'custom_test_stream' in streams

    def test_overload_models_parameters_empty_directory(self):
        """Test overloading with empty directory doesn't cause errors."""
        plugin = CordexPlugin()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Should not raise any exception
            plugin.overload_models_parameters(tmpdir)

    def test_overload_models_parameters_returns_none(self):
        """Test that overload_models_parameters returns None (no return value)."""
        plugin = CordexPlugin()

        with tempfile.TemporaryDirectory() as tmpdir:
            result = plugin.overload_models_parameters(tmpdir)
            assert result is None


class TestCordexPluginGridLabels:
    """Test suite for grid_labels method."""

    def test_grid_labels_returns_cordex_grid_label(self):
        """Test that grid_labels returns CordexGridLabel class."""
        plugin = CordexPlugin()
        grid_labels = plugin.grid_labels()

        assert grid_labels is CordexGridLabel

    def test_grid_labels_returns_type_not_instance(self):
        """Test that grid_labels returns a class type, not an instance."""
        plugin = CordexPlugin()
        grid_labels = plugin.grid_labels()

        # Should be the class itself
        assert isinstance(grid_labels, type)

    def test_grid_labels_consistent_on_multiple_calls(self):
        """Test that grid_labels returns same class on multiple calls."""
        plugin = CordexPlugin()

        labels1 = plugin.grid_labels()
        labels2 = plugin.grid_labels()

        assert labels1 is labels2
        assert labels1 is CordexGridLabel


class TestCordexPluginStreamInfo:
    """Test suite for stream_info method."""

    def test_stream_info_returns_stream_info_instance(self):
        """Test that stream_info returns a StreamInfo instance."""
        plugin = CordexPlugin()
        stream_info = plugin.stream_info()

        assert stream_info is not None
        assert isinstance(stream_info, StreamInfo)

    def test_stream_info_has_required_methods(self):
        """Test that stream info has required methods from StreamInfo."""
        plugin = CordexPlugin()
        stream_info = plugin.stream_info()

        # Check that it has the required methods from StreamInfo abstract class
        assert hasattr(stream_info, 'retrieve_stream_id')
        assert callable(stream_info.retrieve_stream_id)

    def test_stream_info_singleton_behavior(self):
        """Test that stream_info returns same instance on multiple calls."""
        plugin = CordexPlugin()

        stream_info1 = plugin.stream_info()
        stream_info2 = plugin.stream_info()

        # Should return the same singleton instance
        assert stream_info1 is stream_info2


class TestCordexPluginGlobalAttributes:
    """Test suite for global_attributes method."""

    def test_global_attributes_returns_cordex_global_attributes(self):
        """Test that global_attributes returns CordexGlobalAttributes instance."""
        plugin = CordexPlugin()
        request = MockRequest()

        attributes = plugin.global_attributes(request)

        assert attributes is not None
        assert isinstance(attributes, CordexGlobalAttributes)

    def test_global_attributes_uses_request_data(self):
        """Test that global attributes are created with request data."""
        plugin = CordexPlugin()
        metadata = MockMetadata(
            institution_id='TEST_INST',
            model_id='HadREM3-GA7-05',
            experiment_id='evaluation'
        )
        request = MockRequest(metadata=metadata)

        attributes = plugin.global_attributes(request)

        # The attributes object should be initialized with the request
        assert attributes is not None

    def test_global_attributes_creates_new_instance_each_time(self):
        """Test that global_attributes creates new instance for each call."""
        plugin = CordexPlugin()
        request = MockRequest()

        attributes1 = plugin.global_attributes(request)
        attributes2 = plugin.global_attributes(request)

        # Should create new instances, not reuse
        assert attributes1 is not attributes2


class TestCordexPluginModelFileInfo:
    """Test suite for model_file_info method."""

    def test_model_file_info_returns_regional_model_file_info(self):
        """Test that model_file_info returns RegionalModelFileInfo instance."""
        plugin = CordexPlugin()
        file_info = plugin.model_file_info()

        assert file_info is not None
        assert isinstance(file_info, RegionalModelFileInfo)

    def test_model_file_info_creates_new_instance(self):
        """Test that model_file_info creates new instance on each call."""
        plugin = CordexPlugin()

        file_info1 = plugin.model_file_info()
        file_info2 = plugin.model_file_info()

        # Should create new instances
        assert file_info1 is not file_info2

    def test_model_file_info_has_required_methods(self):
        """Test that returned file info has required methods."""
        plugin = CordexPlugin()
        file_info = plugin.model_file_info()

        # Check for key methods from ModelFileInfo
        assert hasattr(file_info, 'mass_location_suffix')
        assert hasattr(file_info, 'mass_root_location_suffix')
        assert hasattr(file_info, 'is_cmor_file')
        assert hasattr(file_info, 'is_relevant_for_archiving')


class TestCordexPluginLicense:
    """Test suite for license method."""

    def test_license_returns_string(self):
        """Test that license returns a non-empty string."""
        plugin = CordexPlugin()
        license_text = plugin.license()

        assert license_text is not None
        assert isinstance(license_text, str)
        assert len(license_text) > 0

    def test_license_returns_cordex_license_constant(self):
        """Test that license returns the CORDEX_LICENSE constant."""
        plugin = CordexPlugin()
        license_text = plugin.license()

        assert license_text == CORDEX_LICENSE

    def test_license_is_url(self):
        """Test that license is a URL."""
        plugin = CordexPlugin()
        license_text = plugin.license()

        assert license_text.startswith('https://')
        assert 'cordex.org' in license_text

    def test_license_consistent_on_multiple_calls(self):
        """Test that license returns same value on multiple calls."""
        plugin = CordexPlugin()

        license1 = plugin.license()
        license2 = plugin.license()

        assert license1 == license2


class TestCordexPluginMipTableDir:
    """Test suite for mip_table_dir method."""

    def test_mip_table_dir_returns_path(self):
        """Test that mip_table_dir returns a path string."""
        plugin = CordexPlugin()

        # Set the required environment variable if not set
        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        assert mip_table_path is not None
        assert isinstance(mip_table_path, str)
        assert len(mip_table_path) > 0

    def test_mip_table_dir_includes_cordex(self):
        """Test that mip_table_dir path includes CORDEX."""
        plugin = CordexPlugin()

        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        assert 'CORDEX' in mip_table_path

    def test_mip_table_dir_includes_tables_directory(self):
        """Test that mip_table_dir path includes Tables directory."""
        plugin = CordexPlugin()

        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        assert 'Tables' in mip_table_path

    def test_mip_table_dir_uses_cdds_etc_env(self):
        """Test that mip_table_dir uses CDDS_ETC environment variable."""
        plugin = CordexPlugin()

        test_path = '/test/custom/path'
        os.environ['CDDS_ETC'] = test_path

        mip_table_path = plugin.mip_table_dir()

        assert mip_table_path.startswith(test_path)

    def test_mip_table_dir_structure(self):
        """Test that mip_table_dir has expected structure."""
        plugin = CordexPlugin()

        test_path = '/test/path'
        os.environ['CDDS_ETC'] = test_path

        mip_table_path = plugin.mip_table_dir()

        expected = os.path.join(
            test_path, 'mip_tables', 'CORDEX', 'cordex-cmip6-cmor-tables', 'Tables'
        )
        assert mip_table_path == expected


class TestCordexPluginMipTablePrefix:
    """Test suite for mip_table_prefix method."""

    def test_mip_table_prefix_returns_string(self):
        """Test that mip_table_prefix returns a string."""
        plugin = CordexPlugin()
        prefix = plugin.mip_table_prefix()

        assert isinstance(prefix, str)

    def test_mip_table_prefix_returns_cordex_prefix(self):
        """Test that mip_table_prefix returns 'CORDEX-'."""
        plugin = CordexPlugin()
        prefix = plugin.mip_table_prefix()

        assert prefix == 'CORDEX-'

    def test_mip_table_prefix_consistent_on_multiple_calls(self):
        """Test that mip_table_prefix returns same value on multiple calls."""
        plugin = CordexPlugin()

        prefix1 = plugin.mip_table_prefix()
        prefix2 = plugin.mip_table_prefix()

        assert prefix1 == prefix2
        assert prefix1 == 'CORDEX-'


class TestCordexPluginInheritedMethods:
    """Test suite for methods inherited from BasePlugin."""

    def test_proc_directory(self):
        """Test that proc_directory returns correct path."""
        plugin = CordexPlugin()
        request = MockRequest()

        proc_dir = plugin.proc_directory(request)

        assert proc_dir is not None
        assert isinstance(proc_dir, str)
        # Should include components from request
        assert 'CORDEX' in proc_dir
        assert 'test_workflow' in proc_dir
        assert 'test_package' in proc_dir

    def test_proc_directory_structure(self):
        """Test proc_directory has correct structure."""
        plugin = CordexPlugin()
        metadata = MockMetadata(mip_era='CORDEX', mip='CORDEX')
        common = MockCommon(
            root_proc_dir='/data/proc',
            workflow_basename='my_workflow',
            package='my_package'
        )
        request = MockRequest(metadata=metadata, common=common)

        proc_dir = plugin.proc_directory(request)

        expected = os.path.join(
            '/data/proc',
            'CORDEX',
            'CORDEX',
            'my_workflow',
            'my_package'
        )
        assert proc_dir == expected

    def test_data_directory(self):
        """Test that data_directory returns correct path."""
        plugin = CordexPlugin()
        request = MockRequest()

        data_dir = plugin.data_directory(request)

        assert data_dir is not None
        assert isinstance(data_dir, str)
        # Should include components from request
        assert 'CORDEX' in data_dir
        assert 'HadREM3-GA7-05' in data_dir
        assert 'historical' in data_dir

    def test_data_directory_structure(self):
        """Test data_directory has correct structure."""
        plugin = CordexPlugin()
        metadata = MockMetadata(
            mip_era='CORDEX',
            mip='CORDEX',
            model_id='HadREM3-GA7-05',
            experiment_id='evaluation',
            variant_label='r1i1p1f1'
        )
        common = MockCommon(
            root_data_dir='/data/output',
            package='day'
        )
        request = MockRequest(metadata=metadata, common=common)

        data_dir = plugin.data_directory(request)

        expected = os.path.join(
            '/data/output',
            'CORDEX',
            'CORDEX',
            'HadREM3-GA7-05',
            'evaluation',
            'r1i1p1f1',
            'day'
        )
        assert data_dir == expected

    def test_requested_variables_list_filename(self):
        """Test that requested_variables_list_filename returns correct filename."""
        plugin = CordexPlugin()
        request = MockRequest()

        filename = plugin.requested_variables_list_filename(request)

        assert filename is not None
        assert isinstance(filename, str)
        assert filename.endswith('.json')
        # Should include components from request
        assert 'CORDEX' in filename
        assert 'HadREM3-GA7-05' in filename
        assert 'historical' in filename

    def test_requested_variables_list_filename_format(self):
        """Test requested_variables_list_filename has correct format."""
        plugin = CordexPlugin()
        metadata = MockMetadata(
            mip_era='CORDEX',
            mip='CORDEX',
            experiment_id='evaluation',
            model_id='HadREM3-GA7-05'
        )
        request = MockRequest(metadata=metadata)

        filename = plugin.requested_variables_list_filename(request)

        expected = 'CORDEX_CORDEX_evaluation_HadREM3-GA7-05.json'
        assert filename == expected

    def test_grid_info_method_works(self):
        """Test that grid_info method (from parent) works correctly."""
        plugin = CordexPlugin()

        # This method is inherited from CddsPlugin and delegates to models_parameters
        from cdds.common.plugins.grid import GridType

        grid_info = plugin.grid_info('HadREM3-GA7-05', GridType.ATMOS)

        assert grid_info is not None


class TestCordexLicenseConstant:
    """Test suite for CORDEX_LICENSE constant."""

    def test_license_constant_is_string(self):
        """Test that CORDEX_LICENSE is a string."""
        assert isinstance(CORDEX_LICENSE, str)
        assert len(CORDEX_LICENSE) > 0

    def test_license_constant_is_url(self):
        """Test that CORDEX_LICENSE is a valid URL."""
        assert CORDEX_LICENSE.startswith('https://')

    def test_license_constant_points_to_cordex(self):
        """Test that CORDEX_LICENSE points to cordex.org."""
        assert 'cordex.org' in CORDEX_LICENSE

    def test_license_constant_has_terms_of_use(self):
        """Test that CORDEX_LICENSE URL contains terms of use reference."""
        assert 'terms-of-use' in CORDEX_LICENSE.lower() or 'data-access' in CORDEX_LICENSE


class TestCordexPluginIntegration:
    """Integration tests for CordexPlugin."""

    def test_plugin_full_workflow(self):
        """Test a full workflow using the plugin."""
        plugin = CordexPlugin()

        # Get model parameters
        params = plugin.models_parameters('HadREM3-GA7-05')
        assert params is not None

        # Get grid labels
        grid_labels = plugin.grid_labels()
        assert grid_labels is CordexGridLabel

        # Get stream info
        stream_info = plugin.stream_info()
        assert stream_info is not None

        # Get model file info
        file_info = plugin.model_file_info()
        assert isinstance(file_info, RegionalModelFileInfo)

        # Get license
        license_text = plugin.license()
        assert license_text == CORDEX_LICENSE

        # Get MIP table info (requires env var)
        if 'CDDS_ETC' in os.environ:
            mip_table_dir = plugin.mip_table_dir()
            assert 'CORDEX' in mip_table_dir

        # Get MIP table prefix
        prefix = plugin.mip_table_prefix()
        assert prefix == 'CORDEX-'

    def test_plugin_with_mock_request(self):
        """Test plugin methods that require a request object."""
        plugin = CordexPlugin()
        request = MockRequest()

        # Test proc_directory
        proc_dir = plugin.proc_directory(request)
        assert 'CORDEX' in proc_dir

        # Test data_directory
        data_dir = plugin.data_directory(request)
        assert 'CORDEX' in data_dir

        # Test requested_variables_list_filename
        filename = plugin.requested_variables_list_filename(request)
        assert filename.endswith('.json')

        # Test global_attributes
        attributes = plugin.global_attributes(request)
        assert isinstance(attributes, CordexGlobalAttributes)

    def test_multiple_plugin_instances_independent(self):
        """Test that multiple plugin instances work independently."""
        plugin1 = CordexPlugin()
        plugin2 = CordexPlugin()

        # Both should work correctly
        assert plugin1.mip_era == 'CORDEX'
        assert plugin2.mip_era == 'CORDEX'

        # Both should return same types but be different instances
        assert plugin1 is not plugin2
