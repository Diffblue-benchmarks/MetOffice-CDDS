"""
Tests for cdds.common.plugins.models module.

This module tests the abstract base classes:
- ModelParameters: Abstract class for model parameters (all abstract methods)
- ModelsStore: Singleton store for model parameters (concrete singleton logic)
"""

import pytest
from abc import ABCMeta
from unittest.mock import Mock

from cdds.common.plugins.models import ModelParameters, ModelsStore
from cdds.common.plugins.grid import GridType


class TestModelParameters:
    """Test suite for ModelParameters abstract class."""

    def test_model_parameters_is_abstract(self):
        """Test that ModelParameters uses ABCMeta metaclass."""
        assert isinstance(ModelParameters, ABCMeta)

    def test_cannot_instantiate_model_parameters_directly(self):
        """Test that ModelParameters cannot be instantiated without implementing abstract methods."""
        with pytest.raises(TypeError) as exc_info:
            ModelParameters()

        assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_model_parameters_has_required_abstract_properties(self):
        """Test that ModelParameters defines all required abstract properties."""
        abstract_properties = ['model_version', 'data_request_version', 'um_version', 'halo_removal_info']

        for prop_name in abstract_properties:
            assert hasattr(ModelParameters, prop_name)

    def test_model_parameters_has_required_abstract_methods(self):
        """Test that ModelParameters defines all required abstract methods."""
        abstract_methods = [
            'grid_info', 'streams', 'temp_space', 'memory', 'cycle_length',
            'sizing_info', 'full_sizing_info', 'is_model', 'subdaily_streams',
            'all_ancil_files', 'all_ancil_variables', 'all_hybrid_heights_files',
            'stream_file_info', 'grids_mapping'
        ]

        for method_name in abstract_methods:
            assert hasattr(ModelParameters, method_name)

    def test_concrete_implementation_can_be_instantiated(self):
        """Test that a concrete implementation of ModelParameters can be instantiated."""
        class ConcreteModelParameters(ModelParameters):
            @property
            def model_version(self):
                return "1.0"

            @property
            def data_request_version(self):
                return "1.0"

            @property
            def um_version(self):
                return "11.0"

            @property
            def halo_removal_info(self):
                return {}

            def grid_info(self, grid_type: GridType):
                return Mock()

            def streams(self):
                return []

            def temp_space(self, stream_id: str):
                return 0

            def memory(self, stream_id: str):
                return "0G"

            def cycle_length(self, stream_id: str):
                return "P1Y"

            def sizing_info(self, frequency: str, shape: str):
                return 0.0

            def full_sizing_info(self):
                return {}

            def is_model(self, model_id: str):
                return False

            def subdaily_streams(self):
                return []

            def all_ancil_files(self, root_directory: str):
                return []

            def all_ancil_variables(self):
                return []

            def all_hybrid_heights_files(self, root_directory: str):
                return []

            def stream_file_info(self):
                return Mock()

            def grids_mapping(self):
                return Mock()

        # Should not raise any exception
        instance = ConcreteModelParameters()
        assert instance is not None
        assert instance.model_version == "1.0"


class TestModelsStore:
    """Test suite for ModelsStore abstract class and singleton pattern."""

    def setup_method(self):
        """Reset singleton before each test."""
        ModelsStore.clean_instance()

    def teardown_method(self):
        """Reset singleton after each test."""
        ModelsStore.clean_instance()

    def test_models_store_is_abstract(self):
        """Test that ModelsStore uses ABCMeta metaclass."""
        assert isinstance(ModelsStore, ABCMeta)

    def test_cannot_instantiate_models_store_directly(self):
        """Test that ModelsStore cannot be instantiated without implementing abstract methods."""
        with pytest.raises(TypeError) as exc_info:
            ModelsStore()

        assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_models_store_has_required_abstract_methods(self):
        """Test that ModelsStore defines all required abstract methods."""
        abstract_methods = ['create_instance', 'overload_params', 'get']

        for method_name in abstract_methods:
            assert hasattr(ModelsStore, method_name)

    def test_singleton_prevents_double_initialization(self):
        """Test that ModelsStore enforces singleton pattern in __init__."""
        class ConcreteModelsStore(ModelsStore):
            @classmethod
            def create_instance(cls):
                return cls()

            def overload_params(self, dir_path: str):
                return Mock()

            def get(self, model_id: str):
                return Mock()

        # First instantiation should succeed
        first_instance = ConcreteModelsStore()
        ModelsStore._instance = first_instance

        # Second instantiation should raise exception
        with pytest.raises(Exception) as exc_info:
            ConcreteModelsStore()

        assert "singleton" in str(exc_info.value).lower()
        assert "can not initialised twice" in str(exc_info.value)

    def test_instance_creates_new_instance_when_none_exists(self):
        """Test that instance() creates a new instance when _instance is None."""
        class ConcreteModelsStore(ModelsStore):
            @classmethod
            def create_instance(cls):
                return object.__new__(cls)

            def __init__(self):
                # Skip the singleton check for this test
                self._logger = Mock()

            def overload_params(self, dir_path: str):
                return Mock()

            def get(self, model_id: str):
                return Mock()

        # Ensure no instance exists
        ModelsStore._instance = None

        instance = ConcreteModelsStore.instance()

        assert instance is not None
        assert isinstance(instance, ConcreteModelsStore)
        # Check that the class instance was set (could be on base or subclass)
        assert ConcreteModelsStore._instance is instance or ModelsStore._instance is instance

    def test_instance_returns_existing_instance_when_one_exists(self):
        """Test that instance() returns existing instance without creating a new one."""
        class ConcreteModelsStore(ModelsStore):
            @classmethod
            def create_instance(cls):
                return object.__new__(cls)

            def __init__(self):
                self._logger = Mock()

            def overload_params(self, dir_path: str):
                return Mock()

            def get(self, model_id: str):
                return Mock()

        # Create and set an existing instance
        existing_instance = object.__new__(ConcreteModelsStore)
        existing_instance._logger = Mock()
        ModelsStore._instance = existing_instance

        returned_instance = ConcreteModelsStore.instance()

        assert returned_instance is existing_instance
        # Should be the same object
        assert id(returned_instance) == id(existing_instance)

    def test_clean_instance_resets_singleton(self):
        """Test that clean_instance() sets _instance to None."""
        class ConcreteModelsStore(ModelsStore):
            @classmethod
            def create_instance(cls):
                return object.__new__(cls)

            def __init__(self):
                self._logger = Mock()

            def overload_params(self, dir_path: str):
                return Mock()

            def get(self, model_id: str):
                return Mock()

        # Set an instance
        instance = object.__new__(ConcreteModelsStore)
        instance._logger = Mock()
        ModelsStore._instance = instance

        assert ModelsStore._instance is not None

        # Clean instance
        ModelsStore.clean_instance()

        assert ModelsStore._instance is None

    def test_clean_instance_allows_new_instance_creation(self):
        """Test that after clean_instance(), a new instance can be created."""
        class ConcreteModelsStore(ModelsStore):
            @classmethod
            def create_instance(cls):
                return object.__new__(cls)

            def __init__(self):
                self._logger = Mock()

            def overload_params(self, dir_path: str):
                return Mock()

            def get(self, model_id: str):
                return Mock()

        # Create first instance
        first = object.__new__(ConcreteModelsStore)
        first._logger = Mock()
        ModelsStore._instance = first

        # Clean and create second instance
        ModelsStore.clean_instance()
        second = object.__new__(ConcreteModelsStore)
        second._logger = Mock()
        ModelsStore._instance = second

        # Should not raise exception and should be different objects
        assert first is not second
        assert ModelsStore._instance is second

    def test_init_creates_logger(self):
        """Test that __init__ creates a logger with the class name."""
        class ConcreteModelsStore(ModelsStore):
            @classmethod
            def create_instance(cls):
                return object.__new__(cls)

            def __init__(self):
                # Temporarily allow re-initialization for test
                original_instance = ModelsStore._instance
                ModelsStore._instance = None
                try:
                    super().__init__()
                finally:
                    ModelsStore._instance = original_instance

            def overload_params(self, dir_path: str):
                return Mock()

            def get(self, model_id: str):
                return Mock()

        instance = ConcreteModelsStore()

        assert hasattr(instance, '_logger')
        assert instance._logger.name == 'ConcreteModelsStore'

    def test_concrete_implementation_can_be_instantiated_via_create_instance(self):
        """Test that a concrete implementation works with the singleton pattern."""
        class ConcreteModelsStore(ModelsStore):
            instance_count = 0

            @classmethod
            def create_instance(cls):
                obj = object.__new__(cls)
                obj._logger = Mock()
                cls.instance_count += 1
                return obj

            def overload_params(self, dir_path: str):
                return Mock()

            def get(self, model_id: str):
                return Mock()

        # Get instance twice
        instance1 = ConcreteModelsStore.instance()
        instance2 = ConcreteModelsStore.instance()

        # Should be the same object
        assert instance1 is instance2
        # Should only create one instance
        assert ConcreteModelsStore.instance_count == 1
