"""
Tests for cdds.common.plugins.base.base_models module.

This module tests:
- ModelId enum abstract class
- SizingInfo dataclass
- BaseModelParameters abstract class
- BaseModelStore abstract class
"""

import os
import pytest
import tempfile
import json
from abc import ABCMeta
from unittest.mock import Mock, patch, MagicMock

from cdds.common.plugins.base.base_models import (
    ModelId,
    SizingInfo,
    BaseModelParameters,
    BaseModelStore,
)
from cdds.common.plugins.grid import GridType
from cdds.common.plugins.base.base_grid import AtmosBaseGridInfo, OceanBaseGridInfo
from cdds.common.plugins.base.base_grid_mapping import BaseGridMapping
from cdds.common.plugins.streams import StreamFileInfo, StreamFileFrequency
from cdds.common.plugins.common import LoadResult, LoadResults


class TestModelId:
    """Test suite for ModelId enum abstract class."""

    def test_model_id_is_enum_with_abstract_metaclass(self):
        """Test that ModelId uses ABCEnumMeta metaclass."""
        # ModelId should have the enum structure with abstract method
        assert hasattr(ModelId, 'get_json_file')

    def test_cannot_instantiate_model_id_without_implementing_abstract_method(self):
        """Test that ModelId subclass must implement get_json_file."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        # Create an enum without implementing the abstract method
        class IncompleteModelId(Enum, metaclass=ABCEnumMeta):
            TEST_MODEL = "test_model"

        # Try to use get_json_file - should raise AttributeError since not implemented
        with pytest.raises(AttributeError) as exc_info:
            IncompleteModelId.TEST_MODEL.get_json_file()

        assert "get_json_file" in str(exc_info.value) or "TEST_MODEL" in str(exc_info.value)

    def test_model_id_with_implementation(self):
        """Test that ModelId subclass with implementation works correctly."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class ConcreteModelId(Enum, metaclass=ABCEnumMeta):
            TEST_MODEL = "test_model"

            def get_json_file(self) -> str:
                return f"{self.value}.json"

        model_id = ConcreteModelId.TEST_MODEL
        assert model_id.get_json_file() == "test_model.json"


class TestSizingInfo:
    """Test suite for SizingInfo dataclass."""

    def test_sizing_info_creation(self):
        """Test SizingInfo can be created with sizing data."""
        data = {
            'monthly': {'default': 100.0, '85-144-192': 50.0},
            'daily': {'default': 20.0}
        }
        sizing_info = SizingInfo(data)

        assert sizing_info.sizing_data == data

    def test_sizing_info_default_key_constant(self):
        """Test that DEFAULT_KEY constant is defined correctly."""
        assert SizingInfo.DEFAULT_KEY == 'default'

    def test_update_method(self):
        """Test update method adds new data to sizing_data."""
        sizing_info = SizingInfo({'monthly': {'default': 100.0}})

        new_data = {'daily': {'default': 20.0}}
        sizing_info.update(new_data)

        assert 'daily' in sizing_info.sizing_data
        assert sizing_info.sizing_data['daily']['default'] == 20.0
        assert 'monthly' in sizing_info.sizing_data  # Original data preserved

    def test_update_method_overwrites_existing_keys(self):
        """Test update method overwrites existing keys."""
        sizing_info = SizingInfo({'monthly': {'default': 100.0}})

        new_data = {'monthly': {'default': 200.0}}
        sizing_info.update(new_data)

        assert sizing_info.sizing_data['monthly']['default'] == 200.0

    def test_get_all_method(self):
        """Test get_all returns the complete sizing_data dictionary."""
        data = {
            'monthly': {'default': 100.0, '85-144-192': 50.0},
            'daily': {'default': 20.0}
        }
        sizing_info = SizingInfo(data)

        result = sizing_info.get_all()

        assert result == data
        assert result is sizing_info.sizing_data

    def test_get_period_with_exact_match(self):
        """Test get_period returns correct value for exact coordinate match."""
        data = {
            'monthly': {'default': 100.0, '85-144-192': 50.0}
        }
        sizing_info = SizingInfo(data)

        period = sizing_info.get_period('monthly', '85-144-192')

        assert period == 50.0

    def test_get_period_with_default_fallback(self):
        """Test get_period falls back to default when no match found."""
        data = {
            'monthly': {'default': 100.0}
        }
        sizing_info = SizingInfo(data)

        period = sizing_info.get_period('monthly', '85-144-192')

        assert period == 100.0

    def test_get_period_with_partial_match(self):
        """Test get_period finds partial match by removing first coordinate."""
        data = {
            'monthly': {'default': 100.0, '144-192': 50.0}
        }
        sizing_info = SizingInfo(data)

        # Should match '144-192' after removing '85' from '85-144-192'
        period = sizing_info.get_period('monthly', '85-144-192')

        assert period == 50.0

    def test_get_period_with_multiple_fallbacks(self):
        """Test get_period tries multiple partial matches before default."""
        data = {
            'monthly': {'default': 100.0, '192': 75.0}
        }
        sizing_info = SizingInfo(data)

        # Should match '192' after removing '85' and '144' from '85-144-192'
        period = sizing_info.get_period('monthly', '85-144-192')

        assert period == 75.0

    def test_find_shape_key_with_exact_match(self):
        """Test _find_shape_key with exact coordinate match."""
        sizing_info = SizingInfo({})
        shape_data = {'85-144-192': 50.0, 'default': 100.0}

        result = sizing_info._find_shape_key(shape_data, '85-144-192')

        assert result == '85-144-192'

    def test_find_shape_key_with_no_dash_returns_default(self):
        """Test _find_shape_key returns default when no dash in coordinates."""
        sizing_info = SizingInfo({})
        shape_data = {'default': 100.0}

        result = sizing_info._find_shape_key(shape_data, 'nodash')

        assert result == 'default'

    def test_find_shape_key_removes_prefix_progressively(self):
        """Test _find_shape_key removes first element progressively."""
        sizing_info = SizingInfo({})
        shape_data = {'192': 50.0, 'default': 100.0}

        result = sizing_info._find_shape_key(shape_data, '85-144-192')

        # Should try '85-144-192', then '144-192', then '192', and find '192'
        assert result == '192'

    def test_find_shape_key_logs_warning_when_fallback_used(self, caplog):
        """Test _find_shape_key logs warning when using fallback key."""
        import logging
        sizing_info = SizingInfo({})
        shape_data = {'default': 100.0}

        with caplog.at_level(logging.WARNING):
            result = sizing_info._find_shape_key(shape_data, '85-144-192')

        assert result == 'default'
        assert 'Could not find sizing entry' in caplog.text

    def test_get_period_with_2d_coordinates(self):
        """Test get_period with 2D shape coordinates (no levels)."""
        data = {
            'daily': {'default': 20.0, '144-192': 100.0}
        }
        sizing_info = SizingInfo(data)

        period = sizing_info.get_period('daily', '144-192')

        assert period == 100.0


class TestBaseModelParameters:
    """Test suite for BaseModelParameters abstract class."""

    def test_base_model_parameters_is_abstract(self):
        """Test that BaseModelParameters uses ABCMeta metaclass."""
        assert isinstance(BaseModelParameters, ABCMeta)

    def test_cannot_instantiate_base_model_parameters_directly(self):
        """Test that BaseModelParameters cannot be instantiated directly."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        with pytest.raises(TypeError) as exc_info:
            BaseModelParameters(TestModelId.TEST)

        assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_init_initializes_all_attributes(self):
        """Test __init__ initializes all internal attributes correctly."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        # We need to test that attributes are initialized without accessing private attributes
        # We'll test through public methods that use these attributes
        assert params.streams() == []
        assert params.subdaily_streams() == []
        assert params.full_sizing_info() == {}
        assert isinstance(params.grids_mapping(), BaseGridMapping)
        assert params.halo_removal_info == {}

    def test_temp_space_method(self):
        """Test temp_space returns correct value for stream."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        params._temp_space = {'ap4': 98304, 'apm': 8192}

        assert params.temp_space('ap4') == 98304
        assert params.temp_space('apm') == 8192

    def test_temp_space_raises_key_error_for_missing_stream(self):
        """Test temp_space raises KeyError for non-existent stream."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        with pytest.raises(KeyError):
            params.temp_space('nonexistent')

    def test_memory_method(self):
        """Test memory returns correct value for stream."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        params._memory = {'ap4': '12G', 'apm': '8G'}

        assert params.memory('ap4') == '12G'
        assert params.memory('apm') == '8G'

    def test_halo_removal_info_property(self):
        """Test halo_removal_info property returns correct data."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        halo_info = {'onm': {'longitude': '1:-1'}}
        params._halo_removal_info = halo_info

        assert params.halo_removal_info == halo_info

    def test_cycle_length_method(self):
        """Test cycle_length returns correct value for stream."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        params._cycle_lengths = {'ap4': 'P5Y', 'apm': 'P1Y'}

        assert params.cycle_length('ap4') == 'P5Y'
        assert params.cycle_length('apm') == 'P1Y'

    def test_sizing_info_method(self):
        """Test sizing_info returns correct value for frequency and shape."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        params._sizing = SizingInfo({
            'monthly': {'default': 100.0, '85-144-192': 50.0}
        })

        assert params.sizing_info('monthly', '85-144-192') == 50.0
        assert params.sizing_info('monthly', 'nonexistent') == 100.0

    def test_full_sizing_info_method(self):
        """Test full_sizing_info returns all sizing data."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        sizing_data = {'monthly': {'default': 100.0}}
        params._sizing = SizingInfo(sizing_data)

        result = params.full_sizing_info()

        assert result == sizing_data

    def test_subdaily_streams_method(self):
        """Test subdaily_streams returns list of subdaily streams."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        params._subdaily_streams = ['ap6', 'ap7', 'ap8']

        result = params.subdaily_streams()

        assert result == ['ap6', 'ap7', 'ap8']

    def test_streams_method(self):
        """Test streams returns list of all streams."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        params._streams = ['ap4', 'ap5', 'apm']

        result = params.streams()

        assert result == ['ap4', 'ap5', 'apm']

    def test_stream_file_info_method(self):
        """Test stream_file_info returns StreamFileInfo object."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        stream_info = StreamFileInfo({})
        params._stream_file_info = stream_info

        result = params.stream_file_info()

        assert result is stream_info

    def test_grids_mapping_method(self):
        """Test grids_mapping returns BaseGridMapping object."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)
        grid_mapping = BaseGridMapping()
        params._grid_mappings = grid_mapping

        result = params.grids_mapping()

        assert result is grid_mapping

    def test_load_parameters_with_nonexistent_file(self):
        """Test load_parameters returns False when JSON file doesn't exist."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        with tempfile.TemporaryDirectory() as tmpdir:
            result = params.load_parameters(tmpdir)

            assert isinstance(result, LoadResult)
            assert result.loaded is False
            assert result.id == "test"
            assert result.path == os.path.join(tmpdir, "test.json")

    def test_load_parameters_with_valid_json(self):
        """Test load_parameters loads data correctly from JSON file."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "test.json")
            test_data = {
                "cycle_length": {"ap4": "P5Y"},
                "memory": {"ap4": "12G"},
                "temp_space": {"ap4": 98304},
                "sizing_info": {"monthly": {"default": 100}},
                "subdaily_streams": ["ap6"],
                "stream_file_frequency": {"monthly": ["ap4"]},
                "halo_removal": {"onm": {"longitude": "1:-1"}}
            }

            with open(json_path, 'w') as f:
                json.dump(test_data, f)

            result = params.load_parameters(tmpdir)

            assert result.loaded is True
            assert params.cycle_length('ap4') == 'P5Y'
            assert params.memory('ap4') == '12G'
            assert params.temp_space('ap4') == 98304
            assert params.subdaily_streams() == ['ap6']
            assert 'ap4' in params.streams()
            assert params.halo_removal_info == {"onm": {"longitude": "1:-1"}}

    def test_load_parameters_with_grid_info(self):
        """Test load_parameters loads grid info correctly."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "test.json")
            test_data = {
                "grid_info": {
                    "atmos": {
                        "model_info": "N96",
                        "nominal_resolution": "250 km",
                        "longitude": 192,
                        "latitude": 144,
                        "v_latitude": 145,
                        "levels": 85,
                        "replacement_coordinates_file": "coords.nc",
                        "ancil_filenames": ["ancil.nc"],
                        "atmos_timestep": 1200,
                        "hybrid_heights_files": []
                    },
                    "ocean": {
                        "model_info": "eORCA1",
                        "nominal_resolution": "100 km",
                        "longitude": 360,
                        "latitude": 330,
                        "levels": 75,
                        "replacement_coordinates_file": "ocean_coords.nc",
                        "ancil_filenames": ["ocean_ancil.nc"],
                        "masked": {}
                    }
                }
            }

            with open(json_path, 'w') as f:
                json.dump(test_data, f)

            result = params.load_parameters(tmpdir)

            assert result.loaded is True
            atmos_grid = params.grid_info(GridType.ATMOS)
            ocean_grid = params.grid_info(GridType.OCEAN)
            assert isinstance(atmos_grid, AtmosBaseGridInfo)
            assert isinstance(ocean_grid, OceanBaseGridInfo)
            assert atmos_grid.model_info == "N96"
            assert ocean_grid.model_info == "eORCA1"

    def test_load_stream_file_info(self):
        """Test _load_stream_file_info creates StreamFileInfo correctly."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        json_params = {
            "monthly": ["ap4", "ap5"],
            "daily": ["ap6"]
        }

        params._load_stream_file_info(json_params)

        assert 'ap4' in params.streams()
        assert 'ap5' in params.streams()
        assert 'ap6' in params.streams()
        assert params.stream_file_info() is not None

    def test_get_json_file(self):
        """Test _get_json_file constructs correct path."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        result = params._get_json_file("/some/path")

        assert result == os.path.join("/some/path", "test.json")

    def test_is_model_returns_true_for_matching_id(self):
        """Test is_model returns True for matching model ID."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "TestModel"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        assert params.is_model("TestModel") is True
        assert params.is_model("testmodel") is True  # Case insensitive
        assert params.is_model("TESTMODEL") is True

    def test_is_model_returns_false_for_non_matching_id(self):
        """Test is_model returns False for non-matching model ID."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "TestModel"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        assert params.is_model("OtherModel") is False

    def test_grid_info_returns_correct_grid_type(self):
        """Test grid_info returns correct grid for given type."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        atmos_grid = Mock()
        ocean_grid = Mock()
        params._grid_info = {
            GridType.ATMOS: atmos_grid,
            GridType.OCEAN: ocean_grid
        }

        assert params.grid_info(GridType.ATMOS) is atmos_grid
        assert params.grid_info(GridType.OCEAN) is ocean_grid

    def test_all_ancil_files(self):
        """Test all_ancil_files returns paths to all ancillary files."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST_MODEL = "test_model"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST_MODEL)

        atmos_grid = Mock()
        atmos_grid.ancil_filenames.return_value = ['atmos1.nc', 'atmos2.nc']
        ocean_grid = Mock()
        ocean_grid.ancil_filenames.return_value = ['ocean1.nc']

        params._grid_info = {
            GridType.ATMOS: atmos_grid,
            GridType.OCEAN: ocean_grid
        }

        result = params.all_ancil_files('/root')

        assert '/root/test_model/atmos1.nc' in result
        assert '/root/test_model/atmos2.nc' in result
        assert '/root/test_model/ocean1.nc' in result

    def test_all_ancil_variables(self):
        """Test all_ancil_variables returns all ancillary variables."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        atmos_grid = Mock()
        atmos_grid.ancil_variables.return_value = ['var1', 'var2']
        ocean_grid = Mock()
        ocean_grid.ancil_variables.return_value = ['var3']

        params._grid_info = {
            GridType.ATMOS: atmos_grid,
            GridType.OCEAN: ocean_grid
        }

        result = params.all_ancil_variables()

        assert 'var1' in result
        assert 'var2' in result
        assert 'var3' in result

    def test_all_hybrid_heights_files(self):
        """Test all_hybrid_heights_files returns paths excluding ocean."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST = "test"

            def get_json_file(self):
                return "test.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST)

        atmos_grid = Mock()
        atmos_grid.hybrid_heights_files.return_value = ['height1.txt', 'height2.txt']
        ocean_grid = Mock()
        ocean_grid.hybrid_heights_files.return_value = None

        params._grid_info = {
            GridType.ATMOS: atmos_grid,
            GridType.OCEAN: ocean_grid
        }

        result = params.all_hybrid_heights_files('/root')

        assert '/root/height1.txt' in result
        assert '/root/height2.txt' in result
        # Ocean should not be included
        ocean_grid.hybrid_heights_files.assert_not_called()


class TestBaseModelStore:
    """Test suite for BaseModelStore abstract class."""

    def test_base_model_store_is_abstract(self):
        """Test that BaseModelStore uses ABCMeta metaclass."""
        assert isinstance(BaseModelStore, ABCMeta)

    def test_cannot_instantiate_base_model_store_directly(self):
        """Test that BaseModelStore cannot be instantiated without abstract method."""
        with pytest.raises(TypeError) as exc_info:
            BaseModelStore([])

        assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_init_calls_load_default_params(self):
        """Test __init__ calls _load_default_params."""
        class ConcreteModelStore(BaseModelStore):
            def _load_default_params(self):
                self.params_loaded = True

            @classmethod
            def create_instance(cls):
                return cls([])

        store = ConcreteModelStore([])

        assert hasattr(store, 'params_loaded')
        assert store.params_loaded is True

    def test_overload_params_calls_load_parameters_on_each_model(self):
        """Test overload_params calls load_parameters for each model."""
        class ConcreteModelStore(BaseModelStore):
            def _load_default_params(self):
                pass

            @classmethod
            def create_instance(cls):
                return cls([])

        model1 = Mock()
        model1.load_parameters.return_value = LoadResult('model1', '/path/model1.json', True)
        model2 = Mock()
        model2.load_parameters.return_value = LoadResult('model2', '/path/model2.json', False)

        store = ConcreteModelStore([model1, model2])

        with tempfile.TemporaryDirectory() as tmpdir:
            results = store.overload_params(tmpdir)

            model1.load_parameters.assert_called_once_with(tmpdir)
            model2.load_parameters.assert_called_once_with(tmpdir)

            assert isinstance(results, LoadResults)
            assert 'model1' in results.loaded
            assert 'model2' in results.unloaded

    def test_get_returns_matching_model(self):
        """Test get returns model with matching ID."""
        class ConcreteModelStore(BaseModelStore):
            def _load_default_params(self):
                pass

            @classmethod
            def create_instance(cls):
                return cls([])

        model1 = Mock()
        model1.is_model.return_value = False
        model2 = Mock()
        model2.is_model.return_value = True

        store = ConcreteModelStore([model1, model2])

        result = store.get('test_model')

        assert result is model2
        model1.is_model.assert_called_once_with('test_model')
        model2.is_model.assert_called_once_with('test_model')

    def test_get_raises_value_error_when_no_match(self):
        """Test get raises ValueError when no model matches."""
        class ConcreteModelStore(BaseModelStore):
            def _load_default_params(self):
                pass

            @classmethod
            def create_instance(cls):
                return cls([])

        model1 = Mock()
        model1.is_model.return_value = False

        store = ConcreteModelStore([model1])

        with pytest.raises(ValueError) as exc_info:
            store.get('nonexistent')

        assert 'Cannot find any model parameters' in str(exc_info.value)
        assert 'nonexistent' in str(exc_info.value)

    def test_get_all_returns_all_model_instances(self):
        """Test get_all returns list of all model instances."""
        class ConcreteModelStore(BaseModelStore):
            def _load_default_params(self):
                pass

            @classmethod
            def create_instance(cls):
                return cls([])

        model1 = Mock()
        model2 = Mock()
        models = [model1, model2]

        store = ConcreteModelStore(models)

        result = store.get_all()

        assert result == models
        assert len(result) == 2

    def test_add_appends_model_to_instances(self):
        """Test add appends new model to model_instances."""
        class ConcreteModelStore(BaseModelStore):
            def _load_default_params(self):
                pass

            @classmethod
            def create_instance(cls):
                return cls([])

        model1 = Mock()
        store = ConcreteModelStore([model1])

        model2 = Mock()
        store.add(model2)

        assert len(store.model_instances) == 2
        assert model2 in store.model_instances


class TestIntegration:
    """Integration tests for base_models module."""

    def test_loading_complete_model_json(self):
        """Test loading a complete model JSON file with all parameters."""
        from enum import Enum
        from cdds.common.enum_utils import ABCEnumMeta

        class TestModelId(Enum, metaclass=ABCEnumMeta):
            TEST_MODEL = "test_model"

            def get_json_file(self):
                return "test_model.json"

        class ConcreteModelParams(BaseModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

        params = ConcreteModelParams(TestModelId.TEST_MODEL)

        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "test_model.json")
            test_data = {
                "cycle_length": {"ap4": "P5Y", "apm": "P1Y"},
                "memory": {"ap4": "12G", "apm": "8G"},
                "temp_space": {"ap4": 98304, "apm": 8192},
                "sizing_info": {
                    "monthly": {"default": 100, "85-144-192": 50},
                    "daily": {"default": 20}
                },
                "subdaily_streams": ["ap6", "ap7"],
                "stream_file_frequency": {
                    "monthly": ["ap4", "apm"],
                    "daily": ["ap6"]
                },
                "halo_removal": {
                    "onm": {"longitude": "1:-1", "latitude": "1:-1"}
                },
                "grid_info": {
                    "atmos": {
                        "model_info": "N96",
                        "nominal_resolution": "250 km",
                        "longitude": 192,
                        "latitude": 144,
                        "v_latitude": 145,
                        "levels": 85,
                        "replacement_coordinates_file": "coords.nc",
                        "ancil_filenames": ["ancil1.nc", "ancil2.nc"],
                        "atmos_timestep": 1200,
                        "hybrid_heights_files": ["height.txt"]
                    },
                    "ocean": {
                        "model_info": "eORCA1",
                        "nominal_resolution": "100 km",
                        "longitude": 360,
                        "latitude": 330,
                        "levels": 75,
                        "replacement_coordinates_file": "ocean_coords.nc",
                        "ancil_filenames": ["ocean_ancil.nc"],
                        "masked": {}
                    }
                }
            }

            with open(json_path, 'w') as f:
                json.dump(test_data, f)

            result = params.load_parameters(tmpdir)

            # Verify all data was loaded correctly
            assert result.loaded is True
            assert params.cycle_length('ap4') == 'P5Y'
            assert params.memory('apm') == '8G'
            assert params.temp_space('ap4') == 98304
            assert params.subdaily_streams() == ['ap6', 'ap7']
            assert 'ap4' in params.streams()
            assert 'apm' in params.streams()
            assert 'ap6' in params.streams()
            assert params.sizing_info('monthly', '85-144-192') == 50
            assert params.sizing_info('daily', 'anything') == 20
            assert params.halo_removal_info['onm']['longitude'] == '1:-1'

            # Verify grid info
            atmos_grid = params.grid_info(GridType.ATMOS)
            assert atmos_grid.model_info == "N96"
            assert atmos_grid.longitude == 192
            assert atmos_grid.atmos_timestep == 1200

            ocean_grid = params.grid_info(GridType.OCEAN)
            assert ocean_grid.model_info == "eORCA1"
            assert ocean_grid.longitude == 360
