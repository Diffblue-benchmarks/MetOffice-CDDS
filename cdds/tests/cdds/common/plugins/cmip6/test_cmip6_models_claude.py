"""
Tests for cdds.common.plugins.cmip6.cmip6_models module.

This module tests the CMIP6 model classes:
- Cmip6ModelId: Enum representing CMIP6 model identifiers
- Model parameter classes (HadREM3_GA7_05_Params, HadGEM3_GC31_LL_Params, etc.)
- Cmip6ModelsStore: Singleton store for model parameters
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.cmip6.cmip6_models import (
    Cmip6ModelId,
    HadREM3_GA7_05_Params,
    HadGEM3_GC31_LL_Params,
    HadGEM3_GC31_MM_Params,
    HadGEM3_GC31_HM_Params,
    HadGEM3_GC31_MH_Params,
    HadGEM3_GC31_HH_Params,
    UKESM1_0_LL_Params,
    UKESM1_1_LL_Params,
    UKESM1_ice_LL_Params,
    Cmip6ModelsStore,
)
from cdds.common.plugins.common import LoadResults


class TestCmip6ModelId:
    """Test suite for Cmip6ModelId enum."""

    def test_model_id_values(self):
        """Test that all model IDs have expected values."""
        assert Cmip6ModelId.HadREM3_GA7_05.value == 'HadREM3-GA7-05'
        assert Cmip6ModelId.HadGEM3_GC31_LL.value == 'HadGEM3-GC31-LL'
        assert Cmip6ModelId.HadGEM3_GC31_MM.value == 'HadGEM3-GC31-MM'
        assert Cmip6ModelId.HadGEM3_GC31_HM.value == 'HadGEM3-GC31-HM'
        assert Cmip6ModelId.HadGEM3_GC31_MH.value == 'HadGEM3-GC31-MH'
        assert Cmip6ModelId.HadGEM3_GC31_HH.value == 'HadGEM3-GC31-HH'
        assert Cmip6ModelId.UKESM1_0_LL.value == 'UKESM1-0-LL'
        assert Cmip6ModelId.UKESM1_1_LL.value == 'UKESM1-1-LL'
        assert Cmip6ModelId.UKESM1_ICE_LL.value == 'UKESM1-ice-LL'

    def test_get_json_file_hadrem3(self):
        """Test get_json_file returns correct filename for HadREM3."""
        model_id = Cmip6ModelId.HadREM3_GA7_05
        expected = 'HadREM3-GA7-05.json'
        assert model_id.get_json_file() == expected

    def test_get_json_file_hadgem3_ll(self):
        """Test get_json_file returns correct filename for HadGEM3-GC31-LL."""
        model_id = Cmip6ModelId.HadGEM3_GC31_LL
        expected = 'HadGEM3-GC31-LL.json'
        assert model_id.get_json_file() == expected

    def test_get_json_file_ukesm1(self):
        """Test get_json_file returns correct filename for UKESM1."""
        model_id = Cmip6ModelId.UKESM1_0_LL
        expected = 'UKESM1-0-LL.json'
        assert model_id.get_json_file() == expected

    def test_all_model_ids_have_unique_values(self):
        """Test that all model IDs have unique values."""
        model_ids = [
            Cmip6ModelId.HadREM3_GA7_05,
            Cmip6ModelId.HadGEM3_GC31_LL,
            Cmip6ModelId.HadGEM3_GC31_MM,
            Cmip6ModelId.HadGEM3_GC31_HM,
            Cmip6ModelId.HadGEM3_GC31_MH,
            Cmip6ModelId.HadGEM3_GC31_HH,
            Cmip6ModelId.UKESM1_0_LL,
            Cmip6ModelId.UKESM1_1_LL,
            Cmip6ModelId.UKESM1_ICE_LL,
        ]
        values = [model_id.value for model_id in model_ids]
        assert len(values) == len(set(values)), "Model ID values should be unique"


class TestHadREM3_GA7_05_Params:
    """Test suite for HadREM3_GA7_05_Params class."""

    def test_init(self):
        """Test initialization of HadREM3_GA7_05_Params."""
        params = HadREM3_GA7_05_Params()
        # The model_id is stored in a private attribute, but we can test via is_model
        assert params.is_model('HadREM3-GA7-05')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadREM3_GA7_05_Params()
        assert params.model_version == '4.0'

    def test_data_request_version(self):
        """Test data_request_version property returns empty string."""
        params = HadREM3_GA7_05_Params()
        assert params.data_request_version == ''

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadREM3_GA7_05_Params()
        assert params.um_version == '10.9'


class TestHadGEM3_GC31_LL_Params:
    """Test suite for HadGEM3_GC31_LL_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC31_LL_Params."""
        params = HadGEM3_GC31_LL_Params()
        assert params.is_model('HadGEM3-GC31-LL')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC31_LL_Params()
        assert params.model_version == '3.1'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = HadGEM3_GC31_LL_Params()
        assert params.data_request_version == '01.00.10'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC31_LL_Params()
        assert params.um_version == '10.7'


class TestHadGEM3_GC31_MM_Params:
    """Test suite for HadGEM3_GC31_MM_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC31_MM_Params."""
        params = HadGEM3_GC31_MM_Params()
        assert params.is_model('HadGEM3-GC31-MM')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC31_MM_Params()
        assert params.model_version == '3.1'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = HadGEM3_GC31_MM_Params()
        assert params.data_request_version == '01.00.10'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC31_MM_Params()
        assert params.um_version == '10.7'


class TestHadGEM3_GC31_HM_Params:
    """Test suite for HadGEM3_GC31_HM_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC31_HM_Params."""
        params = HadGEM3_GC31_HM_Params()
        assert params.is_model('HadGEM3-GC31-HM')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC31_HM_Params()
        assert params.model_version == '3.1'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = HadGEM3_GC31_HM_Params()
        assert params.data_request_version == '01.00.10'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC31_HM_Params()
        assert params.um_version == '10.7'


class TestHadGEM3_GC31_MH_Params:
    """Test suite for HadGEM3_GC31_MH_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC31_MH_Params."""
        params = HadGEM3_GC31_MH_Params()
        assert params.is_model('HadGEM3-GC31-MH')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC31_MH_Params()
        assert params.model_version == '3.1'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = HadGEM3_GC31_MH_Params()
        assert params.data_request_version == '01.00.10'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC31_MH_Params()
        assert params.um_version == '10.7'


class TestHadGEM3_GC31_HH_Params:
    """Test suite for HadGEM3_GC31_HH_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC31_HH_Params."""
        params = HadGEM3_GC31_HH_Params()
        assert params.is_model('HadGEM3-GC31-HH')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC31_HH_Params()
        assert params.model_version == '3.1'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = HadGEM3_GC31_HH_Params()
        assert params.data_request_version == '01.00.10'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC31_HH_Params()
        assert params.um_version == '10.7'


class TestUKESM1_0_LL_Params:
    """Test suite for UKESM1_0_LL_Params class."""

    def test_init(self):
        """Test initialization of UKESM1_0_LL_Params."""
        params = UKESM1_0_LL_Params()
        assert params.is_model('UKESM1-0-LL')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = UKESM1_0_LL_Params()
        assert params.model_version == '1.0'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = UKESM1_0_LL_Params()
        assert params.data_request_version == '01.00.17'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = UKESM1_0_LL_Params()
        assert params.um_version == '10.8'


class TestUKESM1_1_LL_Params:
    """Test suite for UKESM1_1_LL_Params class."""

    def test_init(self):
        """Test initialization of UKESM1_1_LL_Params."""
        params = UKESM1_1_LL_Params()
        assert params.is_model('UKESM1-1-LL')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = UKESM1_1_LL_Params()
        assert params.model_version == '1.0'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = UKESM1_1_LL_Params()
        assert params.data_request_version == '01.00.17'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = UKESM1_1_LL_Params()
        assert params.um_version == '10.8'


class TestUKESM1_ice_LL_Params:
    """Test suite for UKESM1_ice_LL_Params class."""

    def test_init(self):
        """Test initialization of UKESM1_ice_LL_Params."""
        params = UKESM1_ice_LL_Params()
        assert params.is_model('UKESM1-ice-LL')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = UKESM1_ice_LL_Params()
        assert params.model_version == '1.0'

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = UKESM1_ice_LL_Params()
        assert params.data_request_version == '01.00.17'

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = UKESM1_ice_LL_Params()
        assert params.um_version == '10.8'


class TestCmip6ModelsStore:
    """Test suite for Cmip6ModelsStore class."""

    def test_init(self):
        """Test initialization of Cmip6ModelsStore loads default parameters."""
        store = Cmip6ModelsStore()
        # Verify all model instances are loaded
        assert len(store.model_instances) == 9

    def test_create_instance(self):
        """Test create_instance class method creates a new instance."""
        store = Cmip6ModelsStore.create_instance()
        assert isinstance(store, Cmip6ModelsStore)
        assert len(store.model_instances) == 9

    def test_get_model_by_id(self):
        """Test retrieving model parameters by model ID."""
        store = Cmip6ModelsStore()

        # Test getting HadGEM3-GC31-LL
        params = store.get('HadGEM3-GC31-LL')
        assert isinstance(params, HadGEM3_GC31_LL_Params)
        assert params.model_version == '3.1'

        # Test getting UKESM1-0-LL
        params = store.get('UKESM1-0-LL')
        assert isinstance(params, UKESM1_0_LL_Params)
        assert params.model_version == '1.0'

    def test_get_model_case_insensitive(self):
        """Test retrieving model parameters is case-insensitive."""
        store = Cmip6ModelsStore()

        params_lower = store.get('hadgem3-gc31-ll')
        params_upper = store.get('HADGEM3-GC31-LL')
        params_mixed = store.get('HaDgEm3-Gc31-Ll')

        # All should return the same type
        assert isinstance(params_lower, HadGEM3_GC31_LL_Params)
        assert isinstance(params_upper, HadGEM3_GC31_LL_Params)
        assert isinstance(params_mixed, HadGEM3_GC31_LL_Params)

    def test_get_nonexistent_model_raises_error(self):
        """Test that requesting a non-existent model raises ValueError."""
        store = Cmip6ModelsStore()

        with pytest.raises(ValueError, match='Cannot find any model parameters for model NonExistentModel'):
            store.get('NonExistentModel')

    def test_get_all_models(self):
        """Test get_all returns all model instances."""
        store = Cmip6ModelsStore()
        all_models = store.get_all()

        assert len(all_models) == 9
        assert isinstance(all_models[0], HadREM3_GA7_05_Params)
        assert isinstance(all_models[1], HadGEM3_GC31_LL_Params)
        assert isinstance(all_models[2], HadGEM3_GC31_MM_Params)
        assert isinstance(all_models[3], HadGEM3_GC31_HM_Params)
        assert isinstance(all_models[4], HadGEM3_GC31_MH_Params)
        assert isinstance(all_models[5], HadGEM3_GC31_HH_Params)
        assert isinstance(all_models[6], UKESM1_0_LL_Params)
        assert isinstance(all_models[7], UKESM1_1_LL_Params)
        assert isinstance(all_models[8], UKESM1_ice_LL_Params)

    def test_load_default_params_loads_data(self):
        """Test that default params are loaded from data/model directory."""
        store = Cmip6ModelsStore()

        # After initialization, models should have loaded data from JSON files
        params = store.get('HadGEM3-GC31-LL')

        # Check that some data was actually loaded (streams should exist)
        streams = params.streams()
        assert len(streams) > 0, "Expected streams to be loaded from default params"

    def test_process_load_results_with_failures_raises_error(self):
        """Test _process_load_results raises RuntimeError when there are unloaded models."""
        store = Cmip6ModelsStore()

        # Create LoadResults with unloaded models
        results = LoadResults()
        from cdds.common.plugins.common import LoadResult
        results.add(LoadResult('test-model', '/fake/path/test.json', False))

        with pytest.raises(RuntimeError, match='Failed to load model parameters'):
            store._process_load_results(results)

    def test_process_load_results_with_success(self):
        """Test _process_load_results doesn't raise error when all models are loaded."""
        store = Cmip6ModelsStore()

        # Create LoadResults with only loaded models
        results = LoadResults()
        from cdds.common.plugins.common import LoadResult
        results.add(LoadResult('test-model', '/fake/path/test.json', True))

        # Should not raise any exception
        store._process_load_results(results)

    def test_overload_params_with_custom_directory(self):
        """Test overload_params loads custom parameters from a directory."""
        store = Cmip6ModelsStore()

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

            json_path = os.path.join(tmpdir, 'HadGEM3-GC31-LL.json')
            with open(json_path, 'w') as f:
                json.dump(custom_json, f)

            # Overload params
            results = store.overload_params(tmpdir)

            # Verify the custom data was loaded
            assert 'HadGEM3-GC31-LL' in results.loaded
            params = store.get('HadGEM3-GC31-LL')
            assert 'custom_stream' in params.streams()

    def test_store_has_all_nine_models(self):
        """Test that store initializes with exactly 9 model types."""
        store = Cmip6ModelsStore()
        model_instances = store.get_all()

        # Verify count
        assert len(model_instances) == 9

        # Verify each type is present
        model_types = [type(instance) for instance in model_instances]
        expected_types = [
            HadREM3_GA7_05_Params,
            HadGEM3_GC31_LL_Params,
            HadGEM3_GC31_MM_Params,
            HadGEM3_GC31_HM_Params,
            HadGEM3_GC31_MH_Params,
            HadGEM3_GC31_HH_Params,
            UKESM1_0_LL_Params,
            UKESM1_1_LL_Params,
            UKESM1_ice_LL_Params,
        ]

        for expected_type in expected_types:
            assert expected_type in model_types, f"{expected_type} not found in store"

    def test_model_params_inherit_from_base(self):
        """Test that model parameter classes have methods from BaseModelParameters."""
        params = HadGEM3_GC31_LL_Params()

        # Test that methods from BaseModelParameters are available
        assert hasattr(params, 'is_model')
        assert hasattr(params, 'streams')
        assert hasattr(params, 'subdaily_streams')
        assert hasattr(params, 'stream_file_info')
        assert hasattr(params, 'load_parameters')

    def test_all_models_have_correct_model_ids(self):
        """Test that all model parameter instances have the correct model IDs."""
        store = Cmip6ModelsStore()

        # Test each model's ID
        assert store.get('HadREM3-GA7-05').is_model('HadREM3-GA7-05')
        assert store.get('HadGEM3-GC31-LL').is_model('HadGEM3-GC31-LL')
        assert store.get('HadGEM3-GC31-MM').is_model('HadGEM3-GC31-MM')
        assert store.get('HadGEM3-GC31-HM').is_model('HadGEM3-GC31-HM')
        assert store.get('HadGEM3-GC31-MH').is_model('HadGEM3-GC31-MH')
        assert store.get('HadGEM3-GC31-HH').is_model('HadGEM3-GC31-HH')
        assert store.get('UKESM1-0-LL').is_model('UKESM1-0-LL')
        assert store.get('UKESM1-1-LL').is_model('UKESM1-1-LL')
        assert store.get('UKESM1-ice-LL').is_model('UKESM1-ice-LL')
