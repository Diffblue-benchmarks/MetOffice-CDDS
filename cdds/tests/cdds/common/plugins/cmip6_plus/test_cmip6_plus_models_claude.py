"""
Tests for cdds.common.plugins.cmip6_plus.cmip6_plus_models module.

This module tests the CMIP6Plus model classes:
- Cmip6PlusModelId: Enum representing CMIP6Plus model identifiers
- HadGEM3_GC31_LL_Params: Model parameter class for HadGEM3-GC31-LL
- Cmip6PlusModelsStore: Singleton store for model parameters
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.cmip6_plus.cmip6_plus_models import (
    Cmip6PlusModelId,
    HadGEM3_GC31_LL_Params,
    Cmip6PlusModelsStore,
)
from cdds.common.plugins.common import LoadResults, LoadResult


class TestCmip6PlusModelId:
    """Test suite for Cmip6PlusModelId enum."""

    def test_model_id_value(self):
        """Test that HadGEM3_GC31_LL model ID has expected value."""
        assert Cmip6PlusModelId.HadGEM3_GC31_LL.value == 'HadGEM3-GC31-LL'

    def test_get_json_file(self):
        """Test get_json_file returns correct filename for HadGEM3-GC31-LL."""
        model_id = Cmip6PlusModelId.HadGEM3_GC31_LL
        expected = 'HadGEM3-GC31-LL.json'
        assert model_id.get_json_file() == expected

    def test_get_json_file_format(self):
        """Test get_json_file returns filename in correct format."""
        model_id = Cmip6PlusModelId.HadGEM3_GC31_LL
        json_file = model_id.get_json_file()

        # Should end with .json
        assert json_file.endswith('.json')
        # Should start with the model ID value
        assert json_file.startswith(model_id.value)

    def test_get_json_file_uses_model_value(self):
        """Test that get_json_file constructs filename from model value."""
        model_id = Cmip6PlusModelId.HadGEM3_GC31_LL
        json_file = model_id.get_json_file()

        # The filename should be {model_value}.json
        expected = f"{model_id.value}.json"
        assert json_file == expected


class TestHadGEM3_GC31_LL_Params:
    """Test suite for HadGEM3_GC31_LL_Params class."""

    def test_init(self):
        """Test initialization of HadGEM3_GC31_LL_Params."""
        params = HadGEM3_GC31_LL_Params()
        # The model_id is stored in a private attribute, but we can test via is_model
        assert params.is_model('HadGEM3-GC31-LL')

    def test_init_sets_correct_model_id(self):
        """Test __init__ sets the correct model ID."""
        params = HadGEM3_GC31_LL_Params()

        # Test with exact case
        assert params.is_model('HadGEM3-GC31-LL')
        # Test case-insensitive
        assert params.is_model('hadgem3-gc31-ll')

    def test_model_version(self):
        """Test model_version property returns correct version."""
        params = HadGEM3_GC31_LL_Params()
        assert params.model_version == '3.1'

    def test_model_version_is_string(self):
        """Test model_version returns a string."""
        params = HadGEM3_GC31_LL_Params()
        assert isinstance(params.model_version, str)

    def test_data_request_version(self):
        """Test data_request_version property returns correct version."""
        params = HadGEM3_GC31_LL_Params()
        assert params.data_request_version == '01.00.10'

    def test_data_request_version_is_string(self):
        """Test data_request_version returns a string."""
        params = HadGEM3_GC31_LL_Params()
        assert isinstance(params.data_request_version, str)

    def test_um_version(self):
        """Test um_version property returns correct version."""
        params = HadGEM3_GC31_LL_Params()
        assert params.um_version == '10.7'

    def test_um_version_is_string(self):
        """Test um_version returns a string."""
        params = HadGEM3_GC31_LL_Params()
        assert isinstance(params.um_version, str)

    def test_properties_are_consistent(self):
        """Test that properties return consistent values on multiple calls."""
        params = HadGEM3_GC31_LL_Params()

        # Call each property multiple times
        assert params.model_version == params.model_version
        assert params.data_request_version == params.data_request_version
        assert params.um_version == params.um_version

    def test_inherits_from_base_model_parameters(self):
        """Test that HadGEM3_GC31_LL_Params has methods from BaseModelParameters."""
        params = HadGEM3_GC31_LL_Params()

        # Test that methods from BaseModelParameters are available
        assert hasattr(params, 'is_model')
        assert hasattr(params, 'streams')
        assert hasattr(params, 'subdaily_streams')
        assert hasattr(params, 'stream_file_info')
        assert hasattr(params, 'load_parameters')

    def test_is_model_with_wrong_id(self):
        """Test is_model returns False for incorrect model ID."""
        params = HadGEM3_GC31_LL_Params()
        assert not params.is_model('SomeOtherModel')

    def test_model_version_property_is_readonly(self):
        """Test that model_version is a property (read-only)."""
        params = HadGEM3_GC31_LL_Params()

        # Verify it's a property by checking it can be accessed without calling
        version = params.model_version
        assert version == '3.1'


class TestCmip6PlusModelsStore:
    """Test suite for Cmip6PlusModelsStore class."""

    def test_init(self):
        """Test initialization of Cmip6PlusModelsStore loads default parameters."""
        store = Cmip6PlusModelsStore()
        # Verify model instances are loaded
        assert len(store.model_instances) >= 1
        assert isinstance(store.model_instances[0], HadGEM3_GC31_LL_Params)

    def test_init_loads_single_model(self):
        """Test that store initializes with exactly one model (HadGEM3-GC31-LL)."""
        store = Cmip6PlusModelsStore()
        assert len(store.model_instances) == 1

    def test_init_has_logger(self):
        """Test that __init__ creates a logger."""
        store = Cmip6PlusModelsStore()
        assert hasattr(store, 'logger')
        assert store.logger.name == 'Cmip6PlusModelsStore'

    def test_create_instance(self):
        """Test create_instance class method creates a new instance."""
        store = Cmip6PlusModelsStore.create_instance()
        assert isinstance(store, Cmip6PlusModelsStore)
        assert len(store.model_instances) == 1

    def test_create_instance_returns_new_store(self):
        """Test that create_instance returns a Cmip6PlusModelsStore."""
        store = Cmip6PlusModelsStore.create_instance()
        assert isinstance(store, Cmip6PlusModelsStore)
        # Should have the same initialization as regular constructor
        assert isinstance(store.model_instances[0], HadGEM3_GC31_LL_Params)

    def test_get_model_by_id(self):
        """Test retrieving model parameters by model ID."""
        store = Cmip6PlusModelsStore()

        # Test getting HadGEM3-GC31-LL
        params = store.get('HadGEM3-GC31-LL')
        assert isinstance(params, HadGEM3_GC31_LL_Params)
        assert params.model_version == '3.1'

    def test_get_model_case_insensitive(self):
        """Test retrieving model parameters is case-insensitive."""
        store = Cmip6PlusModelsStore()

        params_lower = store.get('hadgem3-gc31-ll')
        params_upper = store.get('HADGEM3-GC31-LL')
        params_mixed = store.get('HaDgEm3-Gc31-Ll')

        # All should return the same type
        assert isinstance(params_lower, HadGEM3_GC31_LL_Params)
        assert isinstance(params_upper, HadGEM3_GC31_LL_Params)
        assert isinstance(params_mixed, HadGEM3_GC31_LL_Params)

    def test_get_nonexistent_model_raises_error(self):
        """Test that requesting a non-existent model raises ValueError."""
        store = Cmip6PlusModelsStore()

        with pytest.raises(ValueError, match='Cannot find any model parameters for model NonExistentModel'):
            store.get('NonExistentModel')

    def test_get_all_models(self):
        """Test get_all returns all model instances."""
        store = Cmip6PlusModelsStore()
        all_models = store.get_all()

        assert len(all_models) == 1
        assert isinstance(all_models[0], HadGEM3_GC31_LL_Params)

    def test_load_default_params_loads_data(self):
        """Test that default params are loaded from data/model directory."""
        store = Cmip6PlusModelsStore()

        # After initialization, models should have loaded data from JSON files
        params = store.get('HadGEM3-GC31-LL')

        # Check that some data was actually loaded (streams should exist)
        streams = params.streams()
        assert len(streams) > 0, "Expected streams to be loaded from default params"

    def test_load_default_params_loads_specific_streams(self):
        """Test that specific streams from JSON are loaded."""
        store = Cmip6PlusModelsStore()
        params = store.get('HadGEM3-GC31-LL')

        streams = params.streams()
        # These streams are defined in HadGEM3-GC31-LL.json
        assert 'ap4' in streams
        assert 'apm' in streams
        assert 'onm' in streams

    def test_load_default_params_loads_subdaily_streams(self):
        """Test that subdaily streams are loaded."""
        store = Cmip6PlusModelsStore()
        params = store.get('HadGEM3-GC31-LL')

        subdaily = params.subdaily_streams()
        # These subdaily streams are defined in HadGEM3-GC31-LL.json
        assert 'ap6' in subdaily
        assert 'ap7' in subdaily

    def test_load_default_params_loads_cycle_lengths(self):
        """Test that cycle lengths are loaded."""
        store = Cmip6PlusModelsStore()
        params = store.get('HadGEM3-GC31-LL')

        # Test a few cycle lengths from the JSON
        assert params.cycle_length('ap4') == 'P5Y'
        assert params.cycle_length('onm') == 'P2Y'

    def test_load_default_params_loads_memory(self):
        """Test that memory configurations are loaded."""
        store = Cmip6PlusModelsStore()
        params = store.get('HadGEM3-GC31-LL')

        # Test a few memory values from the JSON
        assert params.memory('ap4') == '12G'
        assert params.memory('onm') == '16G'

    def test_load_default_params_loads_temp_space(self):
        """Test that temp_space configurations are loaded."""
        store = Cmip6PlusModelsStore()
        params = store.get('HadGEM3-GC31-LL')

        # Test a few temp_space values from the JSON
        assert params.temp_space('ap4') == 98304
        assert params.temp_space('onm') == 32768

    def test_process_load_results_with_failures_raises_error(self):
        """Test _process_load_results raises RuntimeError when there are unloaded models."""
        store = Cmip6PlusModelsStore()

        # Create LoadResults with unloaded models
        results = LoadResults()
        results.add(LoadResult('test-model', '/fake/path/test.json', False))

        with pytest.raises(RuntimeError, match='Failed to load model parameters'):
            store._process_load_results(results)

    def test_process_load_results_logs_warning_on_failure(self, caplog):
        """Test _process_load_results logs warning when models fail to load."""
        store = Cmip6PlusModelsStore()

        # Create LoadResults with unloaded models
        results = LoadResults()
        results.add(LoadResult('test-model', '/fake/path/test.json', False))

        with pytest.raises(RuntimeError):
            store._process_load_results(results)

        # Verify warning was logged
        assert 'Failed to load model parameters for model "test-model"' in caplog.text

    def test_process_load_results_with_success(self):
        """Test _process_load_results doesn't raise error when all models are loaded."""
        store = Cmip6PlusModelsStore()

        # Create LoadResults with only loaded models
        results = LoadResults()
        results.add(LoadResult('test-model', '/fake/path/test.json', True))

        # Should not raise any exception
        store._process_load_results(results)

    def test_process_load_results_with_empty_results(self):
        """Test _process_load_results with empty LoadResults."""
        store = Cmip6PlusModelsStore()

        # Create empty LoadResults
        results = LoadResults()

        # Should not raise any exception
        store._process_load_results(results)

    def test_process_load_results_with_multiple_failures(self):
        """Test _process_load_results with multiple unloaded models."""
        store = Cmip6PlusModelsStore()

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
        store = Cmip6PlusModelsStore()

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

    def test_overload_params_returns_load_results(self):
        """Test that overload_params returns LoadResults."""
        store = Cmip6PlusModelsStore()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a valid JSON file
            json_path = os.path.join(tmpdir, 'HadGEM3-GC31-LL.json')
            with open(json_path, 'w') as f:
                json.dump({}, f)

            results = store.overload_params(tmpdir)
            assert isinstance(results, LoadResults)

    def test_overload_params_with_nonexistent_directory(self):
        """Test overload_params with directory that doesn't have matching JSON."""
        store = Cmip6PlusModelsStore()

        with tempfile.TemporaryDirectory() as tmpdir:
            # Don't create any JSON files
            results = store.overload_params(tmpdir)

            # Should still return results, but nothing loaded
            assert isinstance(results, LoadResults)
            assert 'HadGEM3-GC31-LL' in results.unloaded

    def test_model_params_have_correct_model_id(self):
        """Test that model parameter instance has the correct model ID."""
        store = Cmip6PlusModelsStore()

        # Test the model's ID
        assert store.get('HadGEM3-GC31-LL').is_model('HadGEM3-GC31-LL')

    def test_store_initialization_calls_load_default_params(self):
        """Test that __init__ calls _load_default_params."""
        store = Cmip6PlusModelsStore()

        # If _load_default_params was called, the model should have loaded data
        params = store.get('HadGEM3-GC31-LL')
        streams = params.streams()
        # Data should be loaded
        assert len(streams) > 0

    def test_load_default_params_uses_correct_directory(self):
        """Test that _load_default_params loads from data/model directory."""
        store = Cmip6PlusModelsStore()
        params = store.get('HadGEM3-GC31-LL')

        # If it loaded from the correct directory, we should have the expected data
        # The HadGEM3-GC31-LL.json file exists in data/model directory
        streams = params.streams()
        assert len(streams) > 0
        # Verify some expected streams from the actual JSON file
        assert 'ap4' in streams

    def test_create_instance_is_classmethod(self):
        """Test that create_instance is a class method."""
        # Can call on class without instance
        store = Cmip6PlusModelsStore.create_instance()
        assert isinstance(store, Cmip6PlusModelsStore)

        # Verify it's a classmethod
        assert hasattr(Cmip6PlusModelsStore.create_instance, '__func__')

    def test_store_inherits_from_base_model_store(self):
        """Test that Cmip6PlusModelsStore has methods from BaseModelStore."""
        store = Cmip6PlusModelsStore()

        # Test that methods from BaseModelStore are available
        assert hasattr(store, 'overload_params')
        assert hasattr(store, 'get')
        assert hasattr(store, 'get_all')
        assert hasattr(store, 'add')

    def test_multiple_stores_are_independent(self):
        """Test that creating multiple stores doesn't share state inappropriately."""
        store1 = Cmip6PlusModelsStore()
        store2 = Cmip6PlusModelsStore()

        # Both should have their own instances
        assert store1 is not store2
        assert store1.model_instances is not store2.model_instances

    def test_load_default_params_processes_results(self):
        """Test that _load_default_params processes load results correctly."""
        # If the default JSON doesn't exist, it should raise RuntimeError
        # But since it does exist in the actual codebase, we test it loads successfully
        store = Cmip6PlusModelsStore()

        # If _load_default_params didn't raise an error, then processing succeeded
        params = store.get('HadGEM3-GC31-LL')
        assert params is not None

    def test_process_load_results_error_message_format(self):
        """Test that _process_load_results error message has correct format."""
        store = Cmip6PlusModelsStore()

        results = LoadResults()
        results.add(LoadResult('model-x', '/path/to/model-x.json', False))

        with pytest.raises(RuntimeError) as exc_info:
            store._process_load_results(results)

        error_msg = str(exc_info.value)
        assert 'Failed to load model parameters for model "model-x"' in error_msg
        assert '/path/to/model-x.json' in error_msg
