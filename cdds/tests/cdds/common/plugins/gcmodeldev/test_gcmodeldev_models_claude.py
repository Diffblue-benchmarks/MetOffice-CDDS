"""
Tests for cdds.common.plugins.gcmodeldev.gcmodeldev_models module.

This module tests the GCModelDev model classes:
- GCModelDevModelId: Enum representing GCModelDev model identifiers
- Model parameter classes (HadGEM3_GC5c_N96ORCA1_Params, HadGEM3_GC50_N96ORCA1_Params, etc.)
- GCModelDevStore: Singleton store for model parameters
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.gcmodeldev.gcmodeldev_models import (
    GCModelDevModelId,
    GCModelDevStore,
    HadGEM3_GC5c_N96ORCA1_Params,
    HadGEM3_GC50_N96ORCA1_Params,
    HadGEM3_GC50_N216ORCA025_Params,
    HadGEM3_GC5c_N216ORCA025_Params,
    HadGEM3_GC3p05_N96ORCA1_Params,
    HadREM_CP4A_4p5km_Params,
    HadGEM3_GC3p05_N216ORCA025_Params,
    HadGEM3_GC5p_N216ORCA025_Params,
    HadGEM3_GC5E_LL_Params,
    HadGEM3_GC5E_MM_Params,
    HadGEM3_GC5E_HH_Params,
    eUKESM1_1_ice_N96ORCA1_Params,
)
from cdds.common.plugins.common import LoadResults, LoadResult


class TestGCModelDevModelId:
    """Test suite for GCModelDevModelId enum."""

    def test_model_id_values(self):
        """Test that all model IDs have expected values."""
        assert GCModelDevModelId.HadREM3_GA7_05.value == 'HadREM3-GA7-05'
        assert GCModelDevModelId.HadGEM3_GC31_LL.value == 'HadGEM3-GC31-LL'
        assert GCModelDevModelId.HadGEM3_GC31_MM.value == 'HadGEM3-GC31-MM'
        assert GCModelDevModelId.HadGEM3_GC3p05_N96ORCA1.value == 'HadGEM3-GC3p05-N96ORCA1'
        assert GCModelDevModelId.HadGEM3_GC3p05_N216ORCA025.value == 'HadGEM3-GC3p05-N216ORCA025'
        assert GCModelDevModelId.HadGEM3_GC5p_N216ORCA025.value == 'HadGEM3-GC5p-N216ORCA025'
        assert GCModelDevModelId.HadGEM3_GC5c_N96ORCA1.value == 'HadGEM3-GC5c-N96ORCA1'
        assert GCModelDevModelId.HadGEM3_GC5c_N216ORCA025.value == 'HadGEM3-GC5c-N216ORCA025'
        assert GCModelDevModelId.HadGEM3_GC50_N96ORCA1.value == 'HadGEM3-GC50-N96ORCA1'
        assert GCModelDevModelId.HadGEM3_GC50_N216ORCA025.value == 'HadGEM3-GC50-N216ORCA025'
        assert GCModelDevModelId.HadGEM3_GC5E_LL.value == 'HadGEM3-GC5E-LL'
        assert GCModelDevModelId.HadGEM3_GC5E_MM.value == 'HadGEM3-GC5E-MM'
        assert GCModelDevModelId.HadGEM3_GC5E_HH.value == 'HadGEM3-GC5E-HH'
        assert GCModelDevModelId.HadREM_CP4A_4p5km.value == 'HadREM-CP4A-4p5km'
        assert GCModelDevModelId.UKESM1_0_LL.value == 'UKESM1-0-LL'
        assert GCModelDevModelId.UKESM1_1_LL.value == 'UKESM1-1-LL'
        assert GCModelDevModelId.EUKESM1_1_ice_N96ORCA1.value == 'eUKESM1-1-ice-N96ORCA1'

    def test_get_json_file(self):
        """Test get_json_file returns correct filename format."""
        model_id = GCModelDevModelId.HadGEM3_GC5c_N96ORCA1
        expected = 'HadGEM3-GC5c-N96ORCA1.json'
        assert model_id.get_json_file() == expected

    def test_get_json_file_various_models(self):
        """Test get_json_file for various model IDs."""
        assert GCModelDevModelId.HadGEM3_GC5E_LL.get_json_file() == 'HadGEM3-GC5E-LL.json'
        assert GCModelDevModelId.HadREM_CP4A_4p5km.get_json_file() == 'HadREM-CP4A-4p5km.json'
        assert GCModelDevModelId.EUKESM1_1_ice_N96ORCA1.get_json_file() == 'eUKESM1-1-ice-N96ORCA1.json'

    def test_all_model_ids_have_unique_values(self):
        """Test that all model IDs have unique values."""
        all_model_ids = [member for member in GCModelDevModelId]
        values = [model_id.value for model_id in all_model_ids]
        assert len(values) == len(set(values)), "Model ID values should be unique"


class TestHadGEM3_GC5c_N96ORCA1_Params:
    """Test suite for HadGEM3_GC5c_N96ORCA1_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC5c_N96ORCA1_Params."""
        params = HadGEM3_GC5c_N96ORCA1_Params()
        assert params.is_model('HadGEM3-GC5c-N96ORCA1')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC5c_N96ORCA1_Params()
        assert params.model_version == '5.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC5c_N96ORCA1_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC5c_N96ORCA1_Params()
        assert params.um_version == '12.2'


class TestHadGEM3_GC50_N96ORCA1_Params:
    """Test suite for HadGEM3_GC50_N96ORCA1_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC50_N96ORCA1_Params."""
        params = HadGEM3_GC50_N96ORCA1_Params()
        assert params.is_model('HadGEM3-GC50-N96ORCA1')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC50_N96ORCA1_Params()
        assert params.model_version == '5.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC50_N96ORCA1_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC50_N96ORCA1_Params()
        assert params.um_version == '12.2'


class TestHadGEM3_GC50_N216ORCA025_Params:
    """Test suite for HadGEM3_GC50_N216ORCA025_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC50_N216ORCA025_Params."""
        params = HadGEM3_GC50_N216ORCA025_Params()
        assert params.is_model('HadGEM3-GC50-N216ORCA025')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC50_N216ORCA025_Params()
        assert params.model_version == '5.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC50_N216ORCA025_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC50_N216ORCA025_Params()
        assert params.um_version == '12.2'


class TestHadGEM3_GC5c_N216ORCA025_Params:
    """Test suite for HadGEM3_GC5c_N216ORCA025_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC5c_N216ORCA025_Params."""
        params = HadGEM3_GC5c_N216ORCA025_Params()
        assert params.is_model('HadGEM3-GC5c-N216ORCA025')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC5c_N216ORCA025_Params()
        assert params.model_version == '5.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC5c_N216ORCA025_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC5c_N216ORCA025_Params()
        assert params.um_version == '12.2'


class TestHadGEM3_GC3p05_N96ORCA1_Params:
    """Test suite for HadGEM3_GC3p05_N96ORCA1_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC3p05_N96ORCA1_Params."""
        params = HadGEM3_GC3p05_N96ORCA1_Params()
        assert params.is_model('HadGEM3-GC3p05-N96ORCA1')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC3p05_N96ORCA1_Params()
        assert params.model_version == '3.05'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC3p05_N96ORCA1_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC3p05_N96ORCA1_Params()
        assert params.um_version == '10.7'


class TestHadREM_CP4A_4p5km_Params:
    """Test suite for HadREM_CP4A_4p5km_Params class."""

    def test_init(self):
        """Test initialization of HadREM_CP4A_4p5km_Params."""
        params = HadREM_CP4A_4p5km_Params()
        assert params.is_model('HadREM-CP4A-4p5km')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadREM_CP4A_4p5km_Params()
        assert params.model_version == '4.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadREM_CP4A_4p5km_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadREM_CP4A_4p5km_Params()
        assert params.um_version == '10.9'


class TestHadGEM3_GC3p05_N216ORCA025_Params:
    """Test suite for HadGEM3_GC3p05_N216ORCA025_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC3p05_N216ORCA025_Params."""
        params = HadGEM3_GC3p05_N216ORCA025_Params()
        assert params.is_model('HadGEM3-GC3p05-N216ORCA025')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC3p05_N216ORCA025_Params()
        assert params.model_version == '3.05'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC3p05_N216ORCA025_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC3p05_N216ORCA025_Params()
        assert params.um_version == '10.7'


class TestHadGEM3_GC5p_N216ORCA025_Params:
    """Test suite for HadGEM3_GC5p_N216ORCA025_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC5p_N216ORCA025_Params."""
        params = HadGEM3_GC5p_N216ORCA025_Params()
        assert params.is_model('HadGEM3-GC5p-N216ORCA025')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC5p_N216ORCA025_Params()
        assert params.model_version == '5.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC5p_N216ORCA025_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC5p_N216ORCA025_Params()
        assert params.um_version == '12.2'


class TestHadGEM3_GC5E_LL_Params:
    """Test suite for HadGEM3_GC5E_LL_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC5E_LL_Params."""
        params = HadGEM3_GC5E_LL_Params()
        assert params.is_model('HadGEM3-GC5E-LL')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC5E_LL_Params()
        assert params.model_version == '5.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC5E_LL_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC5E_LL_Params()
        assert params.um_version == '12.2'


class TestHadGEM3_GC5E_MM_Params:
    """Test suite for HadGEM3_GC5E_MM_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC5E_MM_Params."""
        params = HadGEM3_GC5E_MM_Params()
        assert params.is_model('HadGEM3-GC5E-MM')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC5E_MM_Params()
        assert params.model_version == '5.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC5E_MM_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC5E_MM_Params()
        assert params.um_version == '12.2'


class TestHadGEM3_GC5E_HH_Params:
    """Test suite for HadGEM3_GC5E_HH_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC5E_HH_Params."""
        params = HadGEM3_GC5E_HH_Params()
        assert params.is_model('HadGEM3-GC5E-HH')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC5E_HH_Params()
        assert params.model_version == '5.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadGEM3_GC5E_HH_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC5E_HH_Params()
        assert params.um_version == '12.2'


class TestEUKESM1_1_ice_N96ORCA1_Params:
    """Test suite for eUKESM1_1_ice_N96ORCA1_Params class."""

    def test_init(self):
        """Test initialization of eUKESM1_1_ice_N96ORCA1_Params."""
        params = eUKESM1_1_ice_N96ORCA1_Params()
        assert params.is_model('eUKESM1-1-ice-N96ORCA1')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = eUKESM1_1_ice_N96ORCA1_Params()
        assert params.model_version == '1.0'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = eUKESM1_1_ice_N96ORCA1_Params()
        assert params.data_request_version == '01.00.17'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = eUKESM1_1_ice_N96ORCA1_Params()
        assert params.um_version == '10.8'


class TestGCModelDevStore:
    """Test suite for GCModelDevStore class."""

    def test_init(self):
        """Test initialization of GCModelDevStore loads default parameters."""
        store = GCModelDevStore()
        # Verify model instances are loaded (16 total including imported CMIP6 models)
        assert len(store.model_instances) == 16

    def test_create_instance(self):
        """Test create_instance class method creates a new instance."""
        store = GCModelDevStore.create_instance()
        assert isinstance(store, GCModelDevStore)
        assert len(store.model_instances) == 16

    def test_get_model_by_id(self):
        """Test retrieving model parameters by model ID."""
        store = GCModelDevStore()

        # Test getting HadGEM3-GC5c-N96ORCA1
        params = store.get('HadGEM3-GC5c-N96ORCA1')
        assert isinstance(params, HadGEM3_GC5c_N96ORCA1_Params)
        assert params.model_version == '5.0'

        # Test getting HadGEM3-GC5E-LL
        params = store.get('HadGEM3-GC5E-LL')
        assert isinstance(params, HadGEM3_GC5E_LL_Params)
        assert params.model_version == '5.0'

        # Test getting eUKESM1-1-ice-N96ORCA1
        params = store.get('eUKESM1-1-ice-N96ORCA1')
        assert isinstance(params, eUKESM1_1_ice_N96ORCA1_Params)
        assert params.model_version == '1.0'

    def test_get_model_case_insensitive(self):
        """Test retrieving model parameters is case-insensitive."""
        store = GCModelDevStore()

        params_lower = store.get('hadgem3-gc5c-n96orca1')
        params_upper = store.get('HADGEM3-GC5C-N96ORCA1')
        params_mixed = store.get('HaDgEm3-Gc5c-N96OrCa1')

        # All should return the same type
        assert isinstance(params_lower, HadGEM3_GC5c_N96ORCA1_Params)
        assert isinstance(params_upper, HadGEM3_GC5c_N96ORCA1_Params)
        assert isinstance(params_mixed, HadGEM3_GC5c_N96ORCA1_Params)

    def test_get_nonexistent_model_raises_error(self):
        """Test that requesting a non-existent model raises ValueError."""
        store = GCModelDevStore()

        with pytest.raises(ValueError, match='Cannot find any model parameters for model NonExistentModel'):
            store.get('NonExistentModel')

    def test_get_all_models(self):
        """Test get_all returns all model instances."""
        store = GCModelDevStore()
        all_models = store.get_all()

        assert len(all_models) == 16

    def test_load_default_params_loads_data(self):
        """Test that default params are loaded from data/model directory."""
        store = GCModelDevStore()

        # After initialization, models should have loaded data from JSON files
        params = store.get('HadGEM3-GC5c-N96ORCA1')

        # Check that some data was actually loaded (streams should exist)
        streams = params.streams()
        assert len(streams) > 0, "Expected streams to be loaded from default params"

    def test_process_load_results_with_failures_raises_error(self):
        """Test _process_load_results raises RuntimeError when there are unloaded models."""
        store = GCModelDevStore()

        # Create LoadResults with unloaded models
        results = LoadResults()
        results.add(LoadResult('test-model', '/fake/path/test.json', False))

        with pytest.raises(RuntimeError, match='Failed to load model parameters'):
            store._process_load_results(results)

    def test_process_load_results_with_success(self):
        """Test _process_load_results doesn't raise error when all models are loaded."""
        store = GCModelDevStore()

        # Create LoadResults with only loaded models
        results = LoadResults()
        results.add(LoadResult('test-model', '/fake/path/test.json', True))

        # Should not raise any exception
        store._process_load_results(results)

    def test_overload_params_with_custom_directory(self):
        """Test overload_params loads custom parameters from a directory."""
        store = GCModelDevStore()

        # Create a temporary directory with a custom model JSON
        with tempfile.TemporaryDirectory() as tmpdir:
            custom_json = {
                "stream_file_frequency": {
                    "monthly": ["custom_stream"]
                },
                "cycle_length": {
                    "custom_stream": "P1Y"
                },
                "memory": {
                    "custom_stream": "16G"
                }
            }

            json_path = os.path.join(tmpdir, 'HadGEM3-GC5c-N96ORCA1.json')
            with open(json_path, 'w') as f:
                json.dump(custom_json, f)

            # Overload params
            results = store.overload_params(tmpdir)

            # Verify the custom data was loaded
            assert 'HadGEM3-GC5c-N96ORCA1' in results.loaded
            params = store.get('HadGEM3-GC5c-N96ORCA1')
            assert 'custom_stream' in params.streams()

    def test_store_has_all_models(self):
        """Test that store initializes with all expected model types."""
        store = GCModelDevStore()
        model_instances = store.get_all()

        # Verify count (16 models total)
        assert len(model_instances) == 16

        # Verify specific GCModelDev types are present
        model_types = [type(instance) for instance in model_instances]
        gcmodeldev_types = [
            HadGEM3_GC3p05_N96ORCA1_Params,
            HadGEM3_GC3p05_N216ORCA025_Params,
            HadGEM3_GC5p_N216ORCA025_Params,
            HadGEM3_GC5c_N96ORCA1_Params,
            HadGEM3_GC5c_N216ORCA025_Params,
            HadGEM3_GC50_N96ORCA1_Params,
            HadGEM3_GC50_N216ORCA025_Params,
            HadGEM3_GC5E_LL_Params,
            HadGEM3_GC5E_MM_Params,
            HadGEM3_GC5E_HH_Params,
            HadREM_CP4A_4p5km_Params,
            eUKESM1_1_ice_N96ORCA1_Params,
        ]

        for expected_type in gcmodeldev_types:
            assert expected_type in model_types, f"{expected_type} not found in store"

    def test_model_params_inherit_from_base(self):
        """Test that model parameter classes have methods from BaseModelParameters."""
        params = HadGEM3_GC5c_N96ORCA1_Params()

        # Test that methods from BaseModelParameters are available
        assert hasattr(params, 'is_model')
        assert hasattr(params, 'streams')
        assert hasattr(params, 'subdaily_streams')
        assert hasattr(params, 'stream_file_info')
        assert hasattr(params, 'load_parameters')

    def test_all_models_have_correct_model_ids(self):
        """Test that all model parameter instances have the correct model IDs."""
        store = GCModelDevStore()

        # Test each GCModelDev-specific model's ID
        assert store.get('HadGEM3-GC3p05-N96ORCA1').is_model('HadGEM3-GC3p05-N96ORCA1')
        assert store.get('HadGEM3-GC3p05-N216ORCA025').is_model('HadGEM3-GC3p05-N216ORCA025')
        assert store.get('HadGEM3-GC5p-N216ORCA025').is_model('HadGEM3-GC5p-N216ORCA025')
        assert store.get('HadGEM3-GC5c-N96ORCA1').is_model('HadGEM3-GC5c-N96ORCA1')
        assert store.get('HadGEM3-GC5c-N216ORCA025').is_model('HadGEM3-GC5c-N216ORCA025')
        assert store.get('HadGEM3-GC50-N96ORCA1').is_model('HadGEM3-GC50-N96ORCA1')
        assert store.get('HadGEM3-GC50-N216ORCA025').is_model('HadGEM3-GC50-N216ORCA025')
        assert store.get('HadGEM3-GC5E-LL').is_model('HadGEM3-GC5E-LL')
        assert store.get('HadGEM3-GC5E-MM').is_model('HadGEM3-GC5E-MM')
        assert store.get('HadGEM3-GC5E-HH').is_model('HadGEM3-GC5E-HH')
        assert store.get('HadREM-CP4A-4p5km').is_model('HadREM-CP4A-4p5km')
        assert store.get('eUKESM1-1-ice-N96ORCA1').is_model('eUKESM1-1-ice-N96ORCA1')
        # Also test CMIP6 models that are included
        assert store.get('HadGEM3-GC31-LL').is_model('HadGEM3-GC31-LL')
        assert store.get('UKESM1-0-LL').is_model('UKESM1-0-LL')

    def test_process_load_results_logs_multiple_failures(self):
        """Test _process_load_results logs all failed loads."""
        store = GCModelDevStore()

        # Create LoadResults with multiple unloaded models
        results = LoadResults()
        results.add(LoadResult('test-model-1', '/fake/path/test1.json', False))
        results.add(LoadResult('test-model-2', '/fake/path/test2.json', False))

        with pytest.raises(RuntimeError) as excinfo:
            store._process_load_results(results)

        # Verify both models are mentioned in error message
        error_message = str(excinfo.value)
        assert 'test-model-1' in error_message
        assert 'test-model-2' in error_message
        assert '/fake/path/test1.json' in error_message
        assert '/fake/path/test2.json' in error_message

    def test_model_version_properties(self):
        """Test that different models return different version values."""
        store = GCModelDevStore()

        # GC5 models should return version 5.0
        gc5_models = [
            'HadGEM3-GC5c-N96ORCA1',
            'HadGEM3-GC50-N96ORCA1',
            'HadGEM3-GC5E-LL',
            'HadGEM3-GC5p-N216ORCA025'
        ]
        for model_id in gc5_models:
            params = store.get(model_id)
            assert params.model_version == '5.0', f"{model_id} should have version 5.0"

        # GC3.05 models should return version 3.05
        gc3_models = ['HadGEM3-GC3p05-N96ORCA1', 'HadGEM3-GC3p05-N216ORCA025']
        for model_id in gc3_models:
            params = store.get(model_id)
            assert params.model_version == '3.05', f"{model_id} should have version 3.05"

        # HadREM should return version 4.0
        params = store.get('HadREM-CP4A-4p5km')
        assert params.model_version == '4.0'

    def test_um_version_properties(self):
        """Test that different models return different UM version values."""
        store = GCModelDevStore()

        # Models with UM 12.2
        um_12_2_models = [
            'HadGEM3-GC5c-N96ORCA1',
            'HadGEM3-GC50-N96ORCA1',
            'HadGEM3-GC5E-LL',
            'HadGEM3-GC5p-N216ORCA025'
        ]
        for model_id in um_12_2_models:
            params = store.get(model_id)
            assert params.um_version == '12.2', f"{model_id} should have UM version 12.2"

        # Models with UM 10.7
        um_10_7_models = ['HadGEM3-GC3p05-N96ORCA1', 'HadGEM3-GC3p05-N216ORCA025']
        for model_id in um_10_7_models:
            params = store.get(model_id)
            assert params.um_version == '10.7', f"{model_id} should have UM version 10.7"

        # HadREM should return UM 10.9
        params = store.get('HadREM-CP4A-4p5km')
        assert params.um_version == '10.9'

        # eUKESM should return UM 10.8
        params = store.get('eUKESM1-1-ice-N96ORCA1')
        assert params.um_version == '10.8'

    def test_data_request_version_properties(self):
        """Test that models return correct data request version values."""
        store = GCModelDevStore()

        # Most models should return empty string
        models_with_empty_drv = [
            'HadGEM3-GC5c-N96ORCA1',
            'HadGEM3-GC50-N96ORCA1',
            'HadGEM3-GC3p05-N96ORCA1',
            'HadREM-CP4A-4p5km'
        ]
        for model_id in models_with_empty_drv:
            params = store.get(model_id)
            assert params.data_request_version == '', f"{model_id} should have empty data request version"

        # eUKESM should return specific version
        params = store.get('eUKESM1-1-ice-N96ORCA1')
        assert params.data_request_version == '01.00.17'
