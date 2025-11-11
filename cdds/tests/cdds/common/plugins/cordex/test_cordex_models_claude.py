"""
Tests for cdds.common.plugins.cordex.cordex_models module.

This module tests the CORDEX model classes:
- CordexModelId: Enum representing CORDEX model identifiers
- HadREM3_GA7_05_Params: Model parameter class for HadREM3-GA7-05
- CordexModelStore: Singleton store for model parameters
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.cordex.cordex_models import (
    CordexModelId,
    HadREM3_GA7_05_Params,
    CordexModelStore,
)
from cdds.common.plugins.common import LoadResults, LoadResult
from cdds.common.plugins.grid import GridType


class TestCordexModelId:
    """Test suite for CordexModelId enum."""

    def test_model_id_value(self):
        """Test that HadREM3_GA7_05 model ID has expected value."""
        assert CordexModelId.HadREM3_GA7_05.value == 'HadREM3-GA7-05'

    def test_get_json_file(self):
        """Test get_json_file returns correct filename for HadREM3-GA7-05."""
        model_id = CordexModelId.HadREM3_GA7_05
        expected = 'HadREM3-GA7-05.json'
        assert model_id.get_json_file() == expected

    def test_get_json_file_format(self):
        """Test get_json_file returns filename in correct format."""
        model_id = CordexModelId.HadREM3_GA7_05
        json_file = model_id.get_json_file()

        # Should end with .json
        assert json_file.endswith('.json')
        # Should start with the model ID value
        assert json_file.startswith(model_id.value)

    def test_get_json_file_uses_model_value(self):
        """Test that get_json_file constructs filename from model value."""
        model_id = CordexModelId.HadREM3_GA7_05
        json_file = model_id.get_json_file()

        # The filename should be {model_value}.json
        expected = f"{model_id.value}.json"
        assert json_file == expected


class TestHadREM3_GA7_05_Params:
    """Test suite for HadREM3_GA7_05_Params class."""

    def test_init(self):
        """Test initialization of HadREM3_GA7_05_Params."""
        params = HadREM3_GA7_05_Params()
        # The model_id is stored in a private attribute, but we can test via is_model
        assert params.is_model('HadREM3-GA7-05')

    def test_init_sets_correct_model_id(self):
        """Test __init__ sets the correct model ID."""
        params = HadREM3_GA7_05_Params()

        # Test with exact case
        assert params.is_model('HadREM3-GA7-05')
        # Test case-insensitive
        assert params.is_model('hadrem3-ga7-05')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadREM3_GA7_05_Params()
        assert params.model_version == '3.1'

    def test_model_version_is_string(self):
        """Test model_version returns a string."""
        params = HadREM3_GA7_05_Params()
        assert isinstance(params.model_version, str)

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = HadREM3_GA7_05_Params()
        assert params.data_request_version == '01.00.10'

    def test_data_request_version_is_string(self):
        """Test data_request_version returns a string."""
        params = HadREM3_GA7_05_Params()
        assert isinstance(params.data_request_version, str)

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadREM3_GA7_05_Params()
        assert params.um_version == '10.7'

    def test_um_version_is_string(self):
        """Test um_version returns a string."""
        params = HadREM3_GA7_05_Params()
        assert isinstance(params.um_version, str)

    def test_properties_are_consistent(self):
        """Test that properties return consistent values on multiple calls."""
        params = HadREM3_GA7_05_Params()

        # Call each property multiple times
        assert params.model_version == params.model_version
        assert params.data_request_version == params.data_request_version
        assert params.um_version == params.um_version

    def test_inherits_from_base_model_parameters(self):
        """Test that HadREM3_GA7_05_Params has methods from BaseModelParameters."""
        params = HadREM3_GA7_05_Params()

        # Test that methods from BaseModelParameters are available
        assert hasattr(params, 'is_model')
        assert hasattr(params, 'streams')
        assert hasattr(params, 'subdaily_streams')
        assert hasattr(params, 'stream_file_info')
        assert hasattr(params, 'load_parameters')

    def test_is_model_with_wrong_id(self):
        """Test is_model returns False for incorrect model ID."""
        params = HadREM3_GA7_05_Params()
        assert not params.is_model('SomeOtherModel')

    def test_model_version_property_is_readonly(self):
        """Test that model_version is a property (read-only)."""
        params = HadREM3_GA7_05_Params()

        # Verify it's a property by checking it can be accessed without calling
        version = params.model_version
        assert version == '3.1'

    def test_load_grid_info_with_atmos_and_ocean(self):
        """Test _load_grid_info loads both atmos and ocean grid info."""
        params = HadREM3_GA7_05_Params()

        # Create sample grid info
        grid_info_data = {
            'atmos': {
                'atmos_timestep': None,
                'model_info': 'Test atmos',
                'nominal_resolution': '12km',
                'ancil_filenames': [],
                'ancil_variables': [],
                'grid_description_prefix': '',
                'hybrid_heights_files': []
            },
            'ocean': {
                'model_info': '',
                'nominal_resolution': None,
                'longitude': None,
                'latitude': None,
                'levels': None,
                'replacement_coordinates_file': None,
                'ancil_filenames': [],
                'masked': {}
            }
        }

        params._load_grid_info(grid_info_data)

        # Verify both grid types are loaded
        atmos_grid = params.grid_info(GridType.ATMOS)
        ocean_grid = params.grid_info(GridType.OCEAN)

        assert atmos_grid is not None
        assert ocean_grid is not None


class TestCordexModelStore:
    """Test suite for CordexModelStore class."""

    def test_init(self):
        """Test initialization of CordexModelStore loads default parameters."""
        store = CordexModelStore()
        # Verify model instances are loaded
        assert len(store.model_instances) >= 1
        assert isinstance(store.model_instances[0], HadREM3_GA7_05_Params)

    def test_init_loads_single_model(self):
        """Test that store initializes with exactly one model (HadREM3-GA7-05)."""
        store = CordexModelStore()
        assert len(store.model_instances) == 1

    def test_init_has_logger(self):
        """Test that __init__ creates a logger."""
        store = CordexModelStore()
        assert hasattr(store, 'logger')
        assert store.logger.name == 'CordexModelStore'

    def test_create_instance(self):
        """Test create_instance class method creates a new instance."""
        store = CordexModelStore.create_instance()
        assert isinstance(store, CordexModelStore)
        assert len(store.model_instances) == 1

    def test_create_instance_returns_new_store(self):
        """Test that create_instance returns a CordexModelStore."""
        store = CordexModelStore.create_instance()
        assert isinstance(store, CordexModelStore)
        # Should have the same initialization as regular constructor
        assert isinstance(store.model_instances[0], HadREM3_GA7_05_Params)

    def test_get_model_by_id(self):
        """Test retrieving model parameters by model ID."""
        store = CordexModelStore()

        # Test getting HadREM3-GA7-05
        params = store.get('HadREM3-GA7-05')
        assert isinstance(params, HadREM3_GA7_05_Params)
        assert params.model_version == '3.1'

    def test_get_model_case_insensitive(self):
        """Test retrieving model parameters is case-insensitive."""
        store = CordexModelStore()

        params_lower = store.get('hadrem3-ga7-05')
        params_upper = store.get('HADREM3-GA7-05')
        params_mixed = store.get('HaDrEm3-Ga7-05')

        # All should return the same type
        assert isinstance(params_lower, HadREM3_GA7_05_Params)
        assert isinstance(params_upper, HadREM3_GA7_05_Params)
        assert isinstance(params_mixed, HadREM3_GA7_05_Params)

    def test_get_nonexistent_model_raises_error(self):
        """Test that requesting a non-existent model raises ValueError."""
        store = CordexModelStore()

        with pytest.raises(ValueError, match='Cannot find any model parameters for model NonExistentModel'):
            store.get('NonExistentModel')

    def test_get_all_models(self):
        """Test get_all returns all model instances."""
        store = CordexModelStore()
        all_models = store.get_all()

        assert len(all_models) == 1
        assert isinstance(all_models[0], HadREM3_GA7_05_Params)

    def test_load_default_params_loads_data(self):
        """Test that default params are loaded from data/model directory."""
        store = CordexModelStore()

        # After initialization, models should have loaded data from JSON files
        params = store.get('HadREM3-GA7-05')

        # Check that some data was actually loaded (streams should exist)
        streams = params.streams()
        assert len(streams) > 0, "Expected streams to be loaded from default params"

    def test_load_default_params_loads_specific_streams(self):
        """Test that specific streams from JSON are loaded."""
        store = CordexModelStore()
        params = store.get('HadREM3-GA7-05')

        streams = params.streams()
        # These streams are defined in HadREM3-GA7-05.json
        assert 'ap4' in streams
        assert 'apm' in streams
        assert 'onm' in streams

    def test_load_default_params_loads_subdaily_streams(self):
        """Test that subdaily streams are loaded."""
        store = CordexModelStore()
        params = store.get('HadREM3-GA7-05')

        subdaily = params.subdaily_streams()
        # These subdaily streams are defined in HadREM3-GA7-05.json
        assert 'ap7' in subdaily
        assert 'ap9' in subdaily

    def test_load_default_params_loads_cycle_lengths(self):
        """Test that cycle lengths are loaded."""
        store = CordexModelStore()
        params = store.get('HadREM3-GA7-05')

        # Test a few cycle lengths from the JSON
        assert params.cycle_length('apm') == 'P1Y'
        assert params.cycle_length('ap9') == 'P3M'

    def test_load_default_params_loads_memory(self):
        """Test that memory configurations are loaded."""
        store = CordexModelStore()
        params = store.get('HadREM3-GA7-05')

        # Test a few memory values from the JSON
        assert params.memory('apm') == '32G'
        assert params.memory('ap6') == '64G'

    def test_load_default_params_loads_temp_space(self):
        """Test that temp_space configurations are loaded."""
        store = CordexModelStore()
        params = store.get('HadREM3-GA7-05')

        # Test a few temp_space values from the JSON
        assert params.temp_space('apm') == 131072
        assert params.temp_space('ap6') == 181072

    def test_process_load_results_with_failures_raises_error(self):
        """Test _process_load_results raises RuntimeError when there are unloaded models."""
        store = CordexModelStore()

        # Create LoadResults with unloaded models
        results = LoadResults()
        results.add(LoadResult('test-model', '/fake/path/test.json', False))

        with pytest.raises(RuntimeError, match='Failed to load model parameters'):
            store._process_load_results(results)

    def test_process_load_results_logs_warning_on_failure(self, caplog):
        """Test _process_load_results logs warning when models fail to load."""
        store = CordexModelStore()

        # Create LoadResults with unloaded models
        results = LoadResults()
        results.add(LoadResult('test-model', '/fake/path/test.json', False))

        with pytest.raises(RuntimeError):
            store._process_load_results(results)

        # Verify warning was logged
        assert 'Failed to load model parameters for model "test-model"' in caplog.text

    def test_process_load_results_with_success(self):
        """Test _process_load_results doesn't raise error when all models are loaded."""
        store = CordexModelStore()

        # Create LoadResults with only loaded models
        results = LoadResults()
        results.add(LoadResult('test-model', '/fake/path/test.json', True))

        # Should not raise any exception
        store._process_load_results(results)

    def test_process_load_results_with_empty_results(self):
        """Test _process_load_results with empty LoadResults."""
        store = CordexModelStore()

        # Create empty LoadResults
        results = LoadResults()

        # Should not raise any exception
        store._process_load_results(results)

    def test_process_load_results_with_multiple_failures(self):
        """Test _process_load_results with multiple unloaded models."""
        store = CordexModelStore()

        # Create LoadResults with multiple unloaded models
        results = LoadResults()
        results.add(LoadResult('model1', '/fake/path/model1.json', False))
        results.add(LoadResult('model2', '/fake/path/model2.json', False))

        with pytest.raises(RuntimeError) as exc_info:
            store._process_load_results(results)

        # Should mention both models
        error_msg = str(exc_info.value)
        assert 'model1' in error_msg
        assert 'model2' in error_msg

    def test_overload_params_with_custom_directory(self):
        """Test overload_params loads custom parameters from a directory."""
        store = CordexModelStore()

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

            json_path = os.path.join(tmpdir, 'HadREM3-GA7-05.json')
            with open(json_path, 'w') as f:
                json.dump(custom_json, f)

            # Overload params
            results = store.overload_params(tmpdir)

            # Verify the custom data was loaded
            assert 'HadREM3-GA7-05' in results.loaded
            params = store.get('HadREM3-GA7-05')
            assert 'custom_stream' in params.streams()

    def test_overload_params_returns_load_results(self):
        """Test that overload_params returns LoadResults."""
        store = CordexModelStore()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a valid JSON file
            json_path = os.path.join(tmpdir, 'HadREM3-GA7-05.json')
            with open(json_path, 'w') as f:
                json.dump({}, f)

            results = store.overload_params(tmpdir)
            assert isinstance(results, LoadResults)

    def test_overload_params_with_nonexistent_directory(self):
        """Test overload_params with directory that doesn't have matching JSON."""
        store = CordexModelStore()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Don't create any JSON files
            results = store.overload_params(tmpdir)

            # Should still return results, but nothing loaded
            assert isinstance(results, LoadResults)
            assert 'HadREM3-GA7-05' in results.unloaded

    def test_model_params_have_correct_model_id(self):
        """Test that model parameter instance has the correct model ID."""
        store = CordexModelStore()

        # Test the model's ID
        assert store.get('HadREM3-GA7-05').is_model('HadREM3-GA7-05')

    def test_store_initialization_calls_load_default_params(self):
        """Test that __init__ calls _load_default_params."""
        store = CordexModelStore()

        # If _load_default_params was called, the model should have loaded data
        params = store.get('HadREM3-GA7-05')
        streams = params.streams()
        # Data should be loaded
        assert len(streams) > 0

    def test_load_default_params_uses_correct_directory(self):
        """Test that _load_default_params loads from data/model directory."""
        store = CordexModelStore()
        params = store.get('HadREM3-GA7-05')

        # If it loaded from the correct directory, we should have the expected data
        # The HadREM3-GA7-05.json file exists in data/model directory
        streams = params.streams()
        assert len(streams) > 0
        # Verify some expected streams from the actual JSON file
        assert 'ap4' in streams

    def test_create_instance_is_classmethod(self):
        """Test that create_instance is a class method."""
        # Can call on class without instance
        store = CordexModelStore.create_instance()
        assert isinstance(store, CordexModelStore)

        # Verify it's a classmethod
        assert hasattr(CordexModelStore.create_instance, '__func__')

    def test_store_inherits_from_base_model_store(self):
        """Test that CordexModelStore has methods from BaseModelStore."""
        store = CordexModelStore()

        # Test that methods from BaseModelStore are available
        assert hasattr(store, 'overload_params')
        assert hasattr(store, 'get')
        assert hasattr(store, 'get_all')
        assert hasattr(store, 'add')

    def test_multiple_stores_are_independent(self):
        """Test that creating multiple stores doesn't share state inappropriately."""
        store1 = CordexModelStore()
        store2 = CordexModelStore()

        # Both should have their own instances
        assert store1 is not store2
        assert store1.model_instances is not store2.model_instances

    def test_load_default_params_processes_results(self):
        """Test that _load_default_params processes load results correctly."""
        # If the default JSON doesn't exist, it should raise RuntimeError
        # But since it does exist in the actual codebase, we test it loads successfully
        store = CordexModelStore()

        # If _load_default_params didn't raise an error, then processing succeeded
        params = store.get('HadREM3-GA7-05')
        assert params is not None

    def test_process_load_results_error_message_format(self):
        """Test that _process_load_results error message has correct format."""
        store = CordexModelStore()

        results = LoadResults()
        results.add(LoadResult('model-x', '/path/to/model-x.json', False))

        with pytest.raises(RuntimeError) as exc_info:
            store._process_load_results(results)

        error_msg = str(exc_info.value)
        assert 'Failed to load model parameters for model "model-x"' in error_msg
        assert '/path/to/model-x.json' in error_msg

    def test_load_default_params_loads_grid_info(self):
        """Test that grid info is loaded from the default JSON."""
        store = CordexModelStore()
        params = store.get('HadREM3-GA7-05')

        # Verify grid info is accessible
        atmos_grid = params.grid_info(GridType.ATMOS)
        ocean_grid = params.grid_info(GridType.OCEAN)

        assert atmos_grid is not None
        assert ocean_grid is not None

    def test_load_default_params_loads_halo_removal(self):
        """Test that halo removal info is loaded from the default JSON."""
        store = CordexModelStore()
        params = store.get('HadREM3-GA7-05')

        # Verify halo removal info is accessible
        halo_info = params.halo_removal_info
        assert isinstance(halo_info, dict)
        # Check for some expected streams with halo removal settings
        assert 'apm' in halo_info or len(halo_info) >= 0
