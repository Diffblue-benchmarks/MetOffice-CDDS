"""
Tests for cdds.common.plugins.cmip6.cmip6_plugin module.

This module tests the Cmip6Plugin class which provides the plugin implementation
for CMIP6 models. The plugin acts as a facade providing access to:
- Model parameters
- Grid labels
- Stream information
- Global attributes
- Model file information
- License information
- MIP table directory
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.cmip6.cmip6_plugin import (
    Cmip6Plugin,
    CMIP6_LICENSE,
)
from cdds.common.plugins.base.base_plugin import MipEra
from cdds.common.plugins.cmip6.cmip6_grid import Cmip6GridLabel
from cdds.common.plugins.cmip6.cmip6_models import (
    HadGEM3_GC31_LL_Params,
    UKESM1_0_LL_Params,
)
from cdds.common.plugins.cmip6.cmip6_attributes import Cmip6GlobalAttributes
from cdds.common.plugins.file_info import GlobalModelFileInfo
from cdds.common.plugins.streams import StreamInfo


class MockMetadata:
    """Mock metadata object for testing."""
    def __init__(self, institution_id='MOHC', model_id='HadGEM3-GC31-LL',
                 experiment_id='historical', sub_experiment_id='none',
                 variant_label='r1i1p1f3', mip_era='CMIP6', mip='CMIP'):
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


class MockRequest:
    """Mock request object for testing."""
    def __init__(self, metadata=None, common=None):
        self.metadata = metadata if metadata is not None else MockMetadata()
        self.common = common if common is not None else MockCommon()


class TestCmip6PluginInit:
    """Test suite for Cmip6Plugin initialization."""

    def test_init(self):
        """Test that Cmip6Plugin initializes correctly."""
        plugin = Cmip6Plugin()
        assert plugin is not None

    def test_mip_era_property(self):
        """Test that mip_era property returns CMIP6."""
        plugin = Cmip6Plugin()
        assert plugin.mip_era == MipEra.CMIP6.value
        assert plugin.mip_era == 'CMIP6'

    def test_is_responsible_for_cmip6(self):
        """Test that plugin is responsible for CMIP6."""
        plugin = Cmip6Plugin()
        assert plugin.is_responsible('CMIP6') is True

    def test_is_not_responsible_for_other_mip_eras(self):
        """Test that plugin is not responsible for other MIP eras."""
        plugin = Cmip6Plugin()
        assert plugin.is_responsible('CMIP5') is False
        assert plugin.is_responsible('CMIP7') is False
        assert plugin.is_responsible('CORDEX') is False

    def test_is_responsible_case_sensitive(self):
        """Test that is_responsible check is case-sensitive."""
        plugin = Cmip6Plugin()
        assert plugin.is_responsible('cmip6') is False
        assert plugin.is_responsible('Cmip6') is False


class TestCmip6PluginModelsParameters:
    """Test suite for models_parameters method."""

    def test_models_parameters_returns_hadgem3_gc31_ll(self):
        """Test retrieving model parameters for HadGEM3-GC31-LL."""
        plugin = Cmip6Plugin()
        params = plugin.models_parameters('HadGEM3-GC31-LL')

        assert params is not None
        assert isinstance(params, HadGEM3_GC31_LL_Params)
        assert params.is_model('HadGEM3-GC31-LL')

    def test_models_parameters_returns_ukesm1_0_ll(self):
        """Test retrieving model parameters for UKESM1-0-LL."""
        plugin = Cmip6Plugin()
        params = plugin.models_parameters('UKESM1-0-LL')

        assert params is not None
        assert isinstance(params, UKESM1_0_LL_Params)
        assert params.is_model('UKESM1-0-LL')

    def test_models_parameters_case_insensitive(self):
        """Test that model ID lookup is case-insensitive."""
        plugin = Cmip6Plugin()

        params_lower = plugin.models_parameters('hadgem3-gc31-ll')
        params_upper = plugin.models_parameters('HADGEM3-GC31-LL')

        assert isinstance(params_lower, HadGEM3_GC31_LL_Params)
        assert isinstance(params_upper, HadGEM3_GC31_LL_Params)

    def test_models_parameters_invalid_model_raises_error(self):
        """Test that requesting parameters for invalid model raises ValueError."""
        plugin = Cmip6Plugin()

        with pytest.raises(ValueError, match='Cannot find any model parameters'):
            plugin.models_parameters('NonExistentModel')


class TestCmip6PluginOverloadModelsParameters:
    """Test suite for overload_models_parameters method."""

    def test_overload_models_parameters_with_custom_data(self):
        """Test overloading model parameters from custom directory."""
        plugin = Cmip6Plugin()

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

            json_path = os.path.join(tmpdir, 'HadGEM3-GC31-LL.json')
            with open(json_path, 'w') as f:
                json.dump(custom_json, f)

            # Overload the parameters
            plugin.overload_models_parameters(tmpdir)

            # Verify the custom data was loaded
            params = plugin.models_parameters('HadGEM3-GC31-LL')
            streams = params.streams()
            assert 'custom_test_stream' in streams

    def test_overload_models_parameters_empty_directory(self):
        """Test overloading with empty directory doesn't cause errors."""
        plugin = Cmip6Plugin()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Should not raise any exception
            plugin.overload_models_parameters(tmpdir)


class TestCmip6PluginGridLabels:
    """Test suite for grid_labels method."""

    def test_grid_labels_returns_cmip6_grid_label(self):
        """Test that grid_labels returns Cmip6GridLabel class."""
        plugin = Cmip6Plugin()
        grid_labels = plugin.grid_labels()

        assert grid_labels is Cmip6GridLabel

    def test_grid_labels_has_expected_members(self):
        """Test that returned grid labels enum has expected values."""
        plugin = Cmip6Plugin()
        grid_labels = plugin.grid_labels()

        # Verify it's an enum-like class with expected grid labels
        # The enum has values like NATIVE, REGRIDDED, etc.
        assert hasattr(grid_labels, 'NATIVE')
        assert hasattr(grid_labels, 'REGRIDDED')
        # Check that they have the 'label' attribute (e.g., 'gn', 'gr')
        assert grid_labels.NATIVE.label == 'gn'
        assert grid_labels.REGRIDDED.label == 'gr'


class TestCmip6PluginStreamInfo:
    """Test suite for stream_info method."""

    def test_stream_info_returns_stream_info_instance(self):
        """Test that stream_info returns a StreamInfo instance."""
        plugin = Cmip6Plugin()
        stream_info = plugin.stream_info()

        assert stream_info is not None
        assert isinstance(stream_info, StreamInfo)

    def test_stream_info_has_data(self):
        """Test that stream info contains actual stream data."""
        plugin = Cmip6Plugin()
        stream_info = plugin.stream_info()

        # Stream info should have loaded data
        # Check that it has the required methods from StreamInfo abstract class
        assert hasattr(stream_info, 'retrieve_stream_id')
        assert callable(stream_info.retrieve_stream_id)


class TestCmip6PluginGlobalAttributes:
    """Test suite for global_attributes method."""

    def test_global_attributes_returns_cmip6_global_attributes(self):
        """Test that global_attributes returns Cmip6GlobalAttributes instance."""
        plugin = Cmip6Plugin()
        request = MockRequest()

        attributes = plugin.global_attributes(request)

        assert attributes is not None
        assert isinstance(attributes, Cmip6GlobalAttributes)

    def test_global_attributes_uses_request_data(self):
        """Test that global attributes are created with request data."""
        plugin = Cmip6Plugin()
        metadata = MockMetadata(
            institution_id='TEST_INST',
            model_id='HadGEM3-GC31-LL',
            experiment_id='piControl'
        )
        request = MockRequest(metadata=metadata)

        attributes = plugin.global_attributes(request)

        # The attributes object should be initialized with the request
        assert attributes is not None


class TestCmip6PluginModelFileInfo:
    """Test suite for model_file_info method."""

    def test_model_file_info_returns_global_model_file_info(self):
        """Test that model_file_info returns GlobalModelFileInfo instance."""
        plugin = Cmip6Plugin()
        file_info = plugin.model_file_info()

        assert file_info is not None
        assert isinstance(file_info, GlobalModelFileInfo)


class TestCmip6PluginLicense:
    """Test suite for license method."""

    def test_license_returns_string(self):
        """Test that license returns a non-empty string."""
        plugin = Cmip6Plugin()
        license_text = plugin.license()

        assert license_text is not None
        assert isinstance(license_text, str)
        assert len(license_text) > 0

    def test_license_returns_cmip6_license_constant(self):
        """Test that license returns the CMIP6_LICENSE constant."""
        plugin = Cmip6Plugin()
        license_text = plugin.license()

        assert license_text == CMIP6_LICENSE

    def test_license_contains_expected_content(self):
        """Test that license contains expected CMIP6 terms."""
        plugin = Cmip6Plugin()
        license_text = plugin.license()

        # Verify key terms are present
        assert 'CMIP6' in license_text
        assert 'MOHC' in license_text
        assert 'Creative Commons' in license_text
        assert 'https://creativecommons.org/licenses' in license_text


class TestCmip6PluginMipTableDir:
    """Test suite for mip_table_dir method."""

    def test_mip_table_dir_returns_path(self):
        """Test that mip_table_dir returns a path string."""
        plugin = Cmip6Plugin()

        # Set the required environment variable if not set
        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        assert mip_table_path is not None
        assert isinstance(mip_table_path, str)
        assert len(mip_table_path) > 0

    def test_mip_table_dir_includes_cmip6(self):
        """Test that mip_table_dir path includes CMIP6."""
        plugin = Cmip6Plugin()

        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        assert 'CMIP6' in mip_table_path

    def test_mip_table_dir_includes_version(self):
        """Test that mip_table_dir path includes version number."""
        plugin = Cmip6Plugin()

        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        # Should include version like '01.00.29'
        assert '01.00.29' in mip_table_path

    def test_mip_table_dir_uses_cdds_etc_env(self):
        """Test that mip_table_dir uses CDDS_ETC environment variable."""
        plugin = Cmip6Plugin()

        test_path = '/test/custom/path'
        os.environ['CDDS_ETC'] = test_path

        mip_table_path = plugin.mip_table_dir()

        assert mip_table_path.startswith(test_path)
        assert mip_table_path == os.path.join(test_path, 'mip_tables', 'CMIP6', '01.00.29')


class TestCmip6PluginInheritedMethods:
    """Test suite for methods inherited from BasePlugin."""

    def test_proc_directory(self):
        """Test that proc_directory returns correct path."""
        plugin = Cmip6Plugin()
        request = MockRequest()

        proc_dir = plugin.proc_directory(request)

        assert proc_dir is not None
        assert isinstance(proc_dir, str)
        # Should include components from request
        assert 'CMIP6' in proc_dir
        assert 'test_workflow' in proc_dir
        assert 'test_package' in proc_dir

    def test_proc_directory_structure(self):
        """Test proc_directory has correct structure."""
        plugin = Cmip6Plugin()
        metadata = MockMetadata(mip_era='CMIP6', mip='ScenarioMIP')
        common = MockCommon(
            root_proc_dir='/data/proc',
            workflow_basename='my_workflow',
            package='my_package'
        )
        request = MockRequest(metadata=metadata, common=common)

        proc_dir = plugin.proc_directory(request)

        expected = os.path.join(
            '/data/proc',
            'CMIP6',
            'ScenarioMIP',
            'my_workflow',
            'my_package'
        )
        assert proc_dir == expected

    def test_data_directory(self):
        """Test that data_directory returns correct path."""
        plugin = Cmip6Plugin()
        request = MockRequest()

        data_dir = plugin.data_directory(request)

        assert data_dir is not None
        assert isinstance(data_dir, str)
        # Should include components from request
        assert 'CMIP6' in data_dir
        assert 'HadGEM3-GC31-LL' in data_dir
        assert 'historical' in data_dir

    def test_data_directory_structure(self):
        """Test data_directory has correct structure."""
        plugin = Cmip6Plugin()
        metadata = MockMetadata(
            mip_era='CMIP6',
            mip='CMIP',
            model_id='UKESM1-0-LL',
            experiment_id='piControl',
            variant_label='r1i1p1f2'
        )
        common = MockCommon(
            root_data_dir='/data/output',
            package='Amon'
        )
        request = MockRequest(metadata=metadata, common=common)

        data_dir = plugin.data_directory(request)

        expected = os.path.join(
            '/data/output',
            'CMIP6',
            'CMIP',
            'UKESM1-0-LL',
            'piControl',
            'r1i1p1f2',
            'Amon'
        )
        assert data_dir == expected

    def test_requested_variables_list_filename(self):
        """Test that requested_variables_list_filename returns correct filename."""
        plugin = Cmip6Plugin()
        request = MockRequest()

        filename = plugin.requested_variables_list_filename(request)

        assert filename is not None
        assert isinstance(filename, str)
        assert filename.endswith('.json')
        # Should include components from request
        assert 'CMIP6' in filename
        assert 'HadGEM3-GC31-LL' in filename
        assert 'historical' in filename

    def test_requested_variables_list_filename_format(self):
        """Test requested_variables_list_filename has correct format."""
        plugin = Cmip6Plugin()
        metadata = MockMetadata(
            mip_era='CMIP6',
            mip='ScenarioMIP',
            experiment_id='ssp585',
            model_id='HadGEM3-GC31-MM'
        )
        request = MockRequest(metadata=metadata)

        filename = plugin.requested_variables_list_filename(request)

        expected = 'CMIP6_ScenarioMIP_ssp585_HadGEM3-GC31-MM.json'
        assert filename == expected

    def test_grid_info_method_works(self):
        """Test that grid_info method (from parent) works correctly."""
        plugin = Cmip6Plugin()

        # This method is inherited from CddsPlugin and delegates to models_parameters
        # Just verify it doesn't raise an error and returns something
        from cdds.common.plugins.grid import GridType

        # GridType uses ATMOS and OCEAN, not ATMOSPHERE or OCEAN_ONLY
        grid_info = plugin.grid_info('HadGEM3-GC31-LL', GridType.ATMOS)

        assert grid_info is not None

    def test_mip_table_prefix_default(self):
        """Test that mip_table_prefix returns empty string (default from CddsPlugin)."""
        plugin = Cmip6Plugin()

        prefix = plugin.mip_table_prefix()

        assert prefix == ''


class TestCmip6LicenseConstant:
    """Test suite for CMIP6_LICENSE constant."""

    def test_license_constant_is_string(self):
        """Test that CMIP6_LICENSE is a string."""
        assert isinstance(CMIP6_LICENSE, str)
        assert len(CMIP6_LICENSE) > 0

    def test_license_constant_has_required_content(self):
        """Test that CMIP6_LICENSE contains all required information."""
        required_phrases = [
            'CMIP6 model data',
            'MOHC',
            'Creative Commons',
            'https://creativecommons.org/licenses',
            'https://pcmdi.llnl.gov/CMIP6/TermsOfUse',
            'further_info_url',
            'warranty'
        ]

        for phrase in required_phrases:
            assert phrase in CMIP6_LICENSE, f"License missing required phrase: {phrase}"
