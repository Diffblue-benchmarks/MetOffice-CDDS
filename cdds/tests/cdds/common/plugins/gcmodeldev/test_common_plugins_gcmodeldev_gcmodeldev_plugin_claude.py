"""
Tests for cdds.common.plugins.gcmodeldev.gcmodeldev_plugin module.

This module tests the GCModelDevPlugin class which provides the plugin implementation
for GCModelDev models. The plugin acts as a facade providing access to:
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

from cdds.common.plugins.gcmodeldev.gcmodeldev_plugin import (
    GCModelDevPlugin,
    GCMODEL_DEV_LICENSE,
)
from cdds.common.plugins.base.base_plugin import MipEra
from cdds.common.plugins.cmip6.cmip6_grid import Cmip6GridLabel
from cdds.common.plugins.gcmodeldev.gcmodeldev_models import (
    HadGEM3_GC5c_N96ORCA1_Params,
    HadGEM3_GC5E_LL_Params,
    eUKESM1_1_ice_N96ORCA1_Params,
)
from cdds.common.plugins.attributes import DefaultGlobalAttributes
from cdds.common.plugins.file_info import GlobalModelFileInfo
from cdds.common.plugins.streams import StreamInfo


class MockMetadata:
    """Mock metadata object for testing."""
    def __init__(self, institution_id='MOHC', model_id='HadGEM3-GC5c-N96ORCA1',
                 experiment_id='historical', sub_experiment_id='none',
                 variant_label='r1i1p1f3', mip_era='GCModelDev', mip='GCModelDev'):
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


class TestGCModelDevPluginInit:
    """Test suite for GCModelDevPlugin initialization."""

    def test_init(self):
        """Test that GCModelDevPlugin initializes correctly."""
        plugin = GCModelDevPlugin()
        assert plugin is not None

    def test_mip_era_property(self):
        """Test that mip_era property returns GCModelDev."""
        plugin = GCModelDevPlugin()
        assert plugin.mip_era == MipEra.GC_MODEL_DEV.value
        assert plugin.mip_era == 'GCModelDev'

    def test_is_responsible_for_gcmodeldev(self):
        """Test that plugin is responsible for GCModelDev."""
        plugin = GCModelDevPlugin()
        assert plugin.is_responsible('GCModelDev') is True

    def test_is_not_responsible_for_other_mip_eras(self):
        """Test that plugin is not responsible for other MIP eras."""
        plugin = GCModelDevPlugin()
        assert plugin.is_responsible('CMIP6') is False
        assert plugin.is_responsible('CMIP5') is False
        assert plugin.is_responsible('CORDEX') is False

    def test_is_responsible_case_sensitive(self):
        """Test that is_responsible check is case-sensitive."""
        plugin = GCModelDevPlugin()
        assert plugin.is_responsible('gcmodeldev') is False
        assert plugin.is_responsible('Gcmodeldev') is False


class TestGCModelDevPluginModelsParameters:
    """Test suite for models_parameters method."""

    def test_models_parameters_returns_hadgem3_gc5c_n96orca1(self):
        """Test retrieving model parameters for HadGEM3-GC5c-N96ORCA1."""
        plugin = GCModelDevPlugin()
        params = plugin.models_parameters('HadGEM3-GC5c-N96ORCA1')

        assert params is not None
        assert isinstance(params, HadGEM3_GC5c_N96ORCA1_Params)
        assert params.is_model('HadGEM3-GC5c-N96ORCA1')

    def test_models_parameters_returns_hadgem3_gc5e_ll(self):
        """Test retrieving model parameters for HadGEM3-GC5E-LL."""
        plugin = GCModelDevPlugin()
        params = plugin.models_parameters('HadGEM3-GC5E-LL')

        assert params is not None
        assert isinstance(params, HadGEM3_GC5E_LL_Params)
        assert params.is_model('HadGEM3-GC5E-LL')

    def test_models_parameters_returns_eukesm1_1_ice_n96orca1(self):
        """Test retrieving model parameters for eUKESM1-1-ice-N96ORCA1."""
        plugin = GCModelDevPlugin()
        params = plugin.models_parameters('eUKESM1-1-ice-N96ORCA1')

        assert params is not None
        assert isinstance(params, eUKESM1_1_ice_N96ORCA1_Params)
        assert params.is_model('eUKESM1-1-ice-N96ORCA1')

    def test_models_parameters_case_insensitive(self):
        """Test that model ID lookup is case-insensitive."""
        plugin = GCModelDevPlugin()

        params_lower = plugin.models_parameters('hadgem3-gc5c-n96orca1')
        params_upper = plugin.models_parameters('HADGEM3-GC5C-N96ORCA1')

        assert isinstance(params_lower, HadGEM3_GC5c_N96ORCA1_Params)
        assert isinstance(params_upper, HadGEM3_GC5c_N96ORCA1_Params)

    def test_models_parameters_invalid_model_raises_error(self):
        """Test that requesting parameters for invalid model raises ValueError."""
        plugin = GCModelDevPlugin()

        with pytest.raises(ValueError, match='Cannot find any model parameters'):
            plugin.models_parameters('NonExistentModel')

    def test_models_parameters_returns_cmip6_models(self):
        """Test that GCModelDev plugin can also retrieve CMIP6 model parameters."""
        plugin = GCModelDevPlugin()

        # GCModelDevStore includes some CMIP6 models
        params = plugin.models_parameters('HadGEM3-GC31-LL')
        assert params is not None
        assert params.is_model('HadGEM3-GC31-LL')


class TestGCModelDevPluginOverloadModelsParameters:
    """Test suite for overload_models_parameters method."""

    def test_overload_models_parameters_with_custom_data(self):
        """Test overloading model parameters from custom directory."""
        plugin = GCModelDevPlugin()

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

            json_path = os.path.join(tmpdir, 'HadGEM3-GC5c-N96ORCA1.json')
            with open(json_path, 'w') as f:
                json.dump(custom_json, f)

            # Overload the parameters
            plugin.overload_models_parameters(tmpdir)

            # Verify the custom data was loaded
            params = plugin.models_parameters('HadGEM3-GC5c-N96ORCA1')
            streams = params.streams()
            assert 'custom_test_stream' in streams

    def test_overload_models_parameters_empty_directory(self):
        """Test overloading with empty directory doesn't cause errors."""
        plugin = GCModelDevPlugin()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Should not raise any exception
            plugin.overload_models_parameters(tmpdir)

    def test_overload_models_parameters_multiple_models(self):
        """Test overloading parameters for multiple models."""
        plugin = GCModelDevPlugin()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create custom JSONs for multiple models
            for model_id in ['HadGEM3-GC5c-N96ORCA1', 'HadGEM3-GC5E-LL']:
                custom_json = {
                    "stream_file_frequency": {
                        "monthly": [f"custom_{model_id}_stream"]
                    },
                    "cycle_length": {
                        f"custom_{model_id}_stream": "P1Y"
                    },
                    "memory": {
                        f"custom_{model_id}_stream": "16G"
                    }
                }

                json_path = os.path.join(tmpdir, f'{model_id}.json')
                with open(json_path, 'w') as f:
                    json.dump(custom_json, f)

            # Overload the parameters
            plugin.overload_models_parameters(tmpdir)

            # Verify both models were updated
            params1 = plugin.models_parameters('HadGEM3-GC5c-N96ORCA1')
            assert 'custom_HadGEM3-GC5c-N96ORCA1_stream' in params1.streams()

            params2 = plugin.models_parameters('HadGEM3-GC5E-LL')
            assert 'custom_HadGEM3-GC5E-LL_stream' in params2.streams()


class TestGCModelDevPluginGridLabels:
    """Test suite for grid_labels method."""

    def test_grid_labels_returns_cmip6_grid_label(self):
        """Test that grid_labels returns Cmip6GridLabel class."""
        plugin = GCModelDevPlugin()
        grid_labels = plugin.grid_labels()

        assert grid_labels is Cmip6GridLabel

    def test_grid_labels_has_expected_members(self):
        """Test that returned grid labels enum has expected values."""
        plugin = GCModelDevPlugin()
        grid_labels = plugin.grid_labels()

        # Verify it has the expected grid labels
        assert hasattr(grid_labels, 'NATIVE')
        assert hasattr(grid_labels, 'REGRIDDED')
        # Check that they have the 'label' attribute (e.g., 'gn', 'gr')
        assert grid_labels.NATIVE.label == 'gn'
        assert grid_labels.REGRIDDED.label == 'gr'


class TestGCModelDevPluginStreamInfo:
    """Test suite for stream_info method."""

    def test_stream_info_returns_stream_info_instance(self):
        """Test that stream_info returns a StreamInfo instance."""
        plugin = GCModelDevPlugin()
        stream_info = plugin.stream_info()

        assert stream_info is not None
        assert isinstance(stream_info, StreamInfo)

    def test_stream_info_has_data(self):
        """Test that stream info contains actual stream data."""
        plugin = GCModelDevPlugin()
        stream_info = plugin.stream_info()

        # Stream info should have loaded data
        assert hasattr(stream_info, 'retrieve_stream_id')
        assert callable(stream_info.retrieve_stream_id)


class TestGCModelDevPluginGlobalAttributes:
    """Test suite for global_attributes method."""

    def test_global_attributes_returns_default_global_attributes(self):
        """Test that global_attributes returns DefaultGlobalAttributes instance."""
        plugin = GCModelDevPlugin()
        request = MockRequest()

        attributes = plugin.global_attributes(request)

        assert attributes is not None
        assert isinstance(attributes, DefaultGlobalAttributes)

    def test_global_attributes_uses_request_data(self):
        """Test that global attributes are created with request data."""
        plugin = GCModelDevPlugin()
        metadata = MockMetadata(
            institution_id='TEST_INST',
            model_id='HadGEM3-GC5c-N96ORCA1',
            experiment_id='test_experiment'
        )
        request = MockRequest(metadata=metadata)

        attributes = plugin.global_attributes(request)

        # The attributes object should be initialized with the request
        assert attributes is not None

    def test_global_attributes_further_info_url(self):
        """Test that global attributes returns expected further_info_url."""
        plugin = GCModelDevPlugin()
        request = MockRequest()

        attributes = plugin.global_attributes(request)

        # DefaultGlobalAttributes returns 'none' for further_info_url
        assert attributes.further_info_url() == 'none'


class TestGCModelDevPluginModelFileInfo:
    """Test suite for model_file_info method."""

    def test_model_file_info_returns_global_model_file_info(self):
        """Test that model_file_info returns GlobalModelFileInfo instance."""
        plugin = GCModelDevPlugin()
        file_info = plugin.model_file_info()

        assert file_info is not None
        assert isinstance(file_info, GlobalModelFileInfo)


class TestGCModelDevPluginLicense:
    """Test suite for license method."""

    def test_license_returns_string(self):
        """Test that license returns a non-empty string."""
        plugin = GCModelDevPlugin()
        license_text = plugin.license()

        assert license_text is not None
        assert isinstance(license_text, str)
        assert len(license_text) > 0

    def test_license_returns_gcmodeldev_license_constant(self):
        """Test that license returns the GCMODEL_DEV_LICENSE constant."""
        plugin = GCModelDevPlugin()
        license_text = plugin.license()

        assert license_text == GCMODEL_DEV_LICENSE

    def test_license_contains_expected_content(self):
        """Test that license contains expected GCModelDev terms."""
        plugin = GCModelDevPlugin()
        license_text = plugin.license()

        # Verify key terms are present
        assert 'GCModelDev' in license_text
        assert 'Open Government License' in license_text
        assert 'https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3' in license_text


class TestGCModelDevPluginMipTableDir:
    """Test suite for mip_table_dir method."""

    def test_mip_table_dir_returns_path(self):
        """Test that mip_table_dir returns a path string."""
        plugin = GCModelDevPlugin()

        # Set the required environment variable if not set
        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        assert mip_table_path is not None
        assert isinstance(mip_table_path, str)
        assert len(mip_table_path) > 0

    def test_mip_table_dir_includes_gcmodeldev(self):
        """Test that mip_table_dir path includes GCModelDev."""
        plugin = GCModelDevPlugin()

        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        assert 'GCModelDev' in mip_table_path

    def test_mip_table_dir_includes_version(self):
        """Test that mip_table_dir path includes version number."""
        plugin = GCModelDevPlugin()

        if 'CDDS_ETC' not in os.environ:
            os.environ['CDDS_ETC'] = '/tmp/cdds_etc'

        mip_table_path = plugin.mip_table_dir()

        # Should include version '0.0.13'
        assert '0.0.13' in mip_table_path

    def test_mip_table_dir_uses_cdds_etc_env(self):
        """Test that mip_table_dir uses CDDS_ETC environment variable."""
        plugin = GCModelDevPlugin()

        test_path = '/test/custom/path'
        os.environ['CDDS_ETC'] = test_path

        mip_table_path = plugin.mip_table_dir()

        assert mip_table_path.startswith(test_path)
        assert mip_table_path == os.path.join(test_path, 'mip_tables', 'GCModelDev', '0.0.13')


class TestGCModelDevPluginInheritedMethods:
    """Test suite for methods inherited from BasePlugin."""

    def test_proc_directory(self):
        """Test that proc_directory returns correct path."""
        plugin = GCModelDevPlugin()
        request = MockRequest()

        proc_dir = plugin.proc_directory(request)

        assert proc_dir is not None
        assert isinstance(proc_dir, str)
        # Should include components from request
        assert 'GCModelDev' in proc_dir
        assert 'test_workflow' in proc_dir
        assert 'test_package' in proc_dir

    def test_proc_directory_structure(self):
        """Test proc_directory has correct structure."""
        plugin = GCModelDevPlugin()
        metadata = MockMetadata(mip_era='GCModelDev', mip='GCModelDev')
        common = MockCommon(
            root_proc_dir='/data/proc',
            workflow_basename='my_workflow',
            package='my_package'
        )
        request = MockRequest(metadata=metadata, common=common)

        proc_dir = plugin.proc_directory(request)

        expected = os.path.join(
            '/data/proc',
            'GCModelDev',
            'GCModelDev',
            'my_workflow',
            'my_package'
        )
        assert proc_dir == expected

    def test_data_directory(self):
        """Test that data_directory returns correct path."""
        plugin = GCModelDevPlugin()
        request = MockRequest()

        data_dir = plugin.data_directory(request)

        assert data_dir is not None
        assert isinstance(data_dir, str)
        # Should include components from request
        assert 'GCModelDev' in data_dir
        assert 'HadGEM3-GC5c-N96ORCA1' in data_dir
        assert 'historical' in data_dir

    def test_data_directory_structure(self):
        """Test data_directory has correct structure."""
        plugin = GCModelDevPlugin()
        metadata = MockMetadata(
            mip_era='GCModelDev',
            mip='GCModelDev',
            model_id='HadGEM3-GC5E-LL',
            experiment_id='test_exp',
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
            'GCModelDev',
            'GCModelDev',
            'HadGEM3-GC5E-LL',
            'test_exp',
            'r1i1p1f2',
            'Amon'
        )
        assert data_dir == expected

    def test_requested_variables_list_filename(self):
        """Test that requested_variables_list_filename returns correct filename."""
        plugin = GCModelDevPlugin()
        request = MockRequest()

        filename = plugin.requested_variables_list_filename(request)

        assert filename is not None
        assert isinstance(filename, str)
        assert filename.endswith('.json')
        # Should include components from request
        assert 'GCModelDev' in filename
        assert 'HadGEM3-GC5c-N96ORCA1' in filename
        assert 'historical' in filename

    def test_requested_variables_list_filename_format(self):
        """Test requested_variables_list_filename has correct format."""
        plugin = GCModelDevPlugin()
        metadata = MockMetadata(
            mip_era='GCModelDev',
            mip='GCModelDev',
            experiment_id='test_exp',
            model_id='HadGEM3-GC5E-MM'
        )
        request = MockRequest(metadata=metadata)

        filename = plugin.requested_variables_list_filename(request)

        expected = 'GCModelDev_GCModelDev_test_exp_HadGEM3-GC5E-MM.json'
        assert filename == expected

    def test_grid_info_method_works(self):
        """Test that grid_info method (from parent) works correctly."""
        plugin = GCModelDevPlugin()

        # This method is inherited from CddsPlugin and delegates to models_parameters
        from cdds.common.plugins.grid import GridType

        grid_info = plugin.grid_info('HadGEM3-GC5c-N96ORCA1', GridType.ATMOS)

        assert grid_info is not None

    def test_mip_table_prefix_default(self):
        """Test that mip_table_prefix returns empty string (default from CddsPlugin)."""
        plugin = GCModelDevPlugin()

        prefix = plugin.mip_table_prefix()

        assert prefix == ''


class TestGCModelDevLicenseConstant:
    """Test suite for GCMODEL_DEV_LICENSE constant."""

    def test_license_constant_is_string(self):
        """Test that GCMODEL_DEV_LICENSE is a string."""
        assert isinstance(GCMODEL_DEV_LICENSE, str)
        assert len(GCMODEL_DEV_LICENSE) > 0

    def test_license_constant_has_required_content(self):
        """Test that GCMODEL_DEV_LICENSE contains all required information."""
        required_phrases = [
            'GCModelDev',
            'Open Government License',
            'https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3'
        ]

        for phrase in required_phrases:
            assert phrase in GCMODEL_DEV_LICENSE, f"License missing required phrase: {phrase}"

    def test_license_constant_exact_value(self):
        """Test that GCMODEL_DEV_LICENSE has the exact expected value."""
        expected = ('GCModelDev model data is licensed under the Open Government License v3 '
                   '(https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/')
        assert GCMODEL_DEV_LICENSE == expected
