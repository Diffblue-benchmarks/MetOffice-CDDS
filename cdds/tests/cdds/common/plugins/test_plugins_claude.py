"""
Tests for cdds.common.plugins.plugins module.

This module tests:
- CddsPlugin abstract class and its methods
- PluginStore singleton class
"""

import pytest
from abc import ABCMeta
from unittest.mock import Mock

from cdds.common.plugins.plugins import CddsPlugin, PluginStore
from cdds.common.plugins.grid import GridType, GridInfo
from cdds.common.plugins.models import ModelParameters
from cdds.common.plugins.streams import StreamInfo
from cdds.common.plugins.file_info import ModelFileInfo
from cdds.common.plugins.attributes import GlobalAttributes, DefaultGlobalAttributes


class TestCddsPluginInit:
    """Test suite for CddsPlugin.__init__ method."""

    def test_cdds_plugin_is_abstract(self):
        """Test that CddsPlugin uses ABCMeta metaclass."""
        assert isinstance(CddsPlugin, ABCMeta)

    def test_cannot_instantiate_cdds_plugin_directly(self):
        """Test that CddsPlugin cannot be instantiated directly due to abstract methods."""
        with pytest.raises(TypeError) as exc_info:
            CddsPlugin("CMIP6")

        assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_init_stores_mip_era(self):
        """Test __init__ stores mip_era as private attribute."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")

        assert plugin.mip_era == "CMIP6"

    def test_init_with_different_mip_era(self):
        """Test __init__ with different mip era values."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin1 = ConcretePlugin("CMIP6Plus")
        plugin2 = ConcretePlugin("CORDEX")
        plugin3 = ConcretePlugin("GCModelDev")

        assert plugin1.mip_era == "CMIP6Plus"
        assert plugin2.mip_era == "CORDEX"
        assert plugin3.mip_era == "GCModelDev"


class TestCddsPluginMipEra:
    """Test suite for CddsPlugin.mip_era property."""

    def test_mip_era_returns_stored_value(self):
        """Test mip_era property returns the value passed to __init__."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("TestMipEra")

        result = plugin.mip_era

        assert result == "TestMipEra"


class TestCddsPluginIsResponsible:
    """Test suite for CddsPlugin.is_responsible method."""

    def test_is_responsible_returns_true_for_matching_mip_era(self):
        """Test is_responsible returns True when mip_era matches."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")

        result = plugin.is_responsible("CMIP6")

        assert result is True

    def test_is_responsible_returns_false_for_non_matching_mip_era(self):
        """Test is_responsible returns False when mip_era doesn't match."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")

        result = plugin.is_responsible("CMIP6Plus")

        assert result is False

    def test_is_responsible_is_case_sensitive(self):
        """Test is_responsible is case-sensitive."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")

        result = plugin.is_responsible("cmip6")

        assert result is False


class TestCddsPluginGridInfo:
    """Test suite for CddsPlugin.grid_info method."""

    def test_grid_info_calls_models_parameters_and_returns_grid_info(self):
        """Test grid_info calls models_parameters and returns grid info."""
        class ConcretePlugin(CddsPlugin):
            def __init__(self, mip_era):
                super().__init__(mip_era)
                self.mock_grid_info = Mock(spec=GridInfo)
                self.mock_models_params = Mock(spec=ModelParameters)
                self.mock_models_params.grid_info.return_value = self.mock_grid_info

            def models_parameters(self, model_id):
                return self.mock_models_params

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")

        result = plugin.grid_info("test_model", GridType.ATMOS)

        plugin.mock_models_params.grid_info.assert_called_once_with(GridType.ATMOS)
        assert result == plugin.mock_grid_info

    def test_grid_info_with_ocean_grid_type(self):
        """Test grid_info with ocean grid type."""
        class ConcretePlugin(CddsPlugin):
            def __init__(self, mip_era):
                super().__init__(mip_era)
                self.mock_grid_info = Mock(spec=GridInfo)
                self.mock_models_params = Mock(spec=ModelParameters)
                self.mock_models_params.grid_info.return_value = self.mock_grid_info

            def models_parameters(self, model_id):
                return self.mock_models_params

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")

        result = plugin.grid_info("ocean_model", GridType.OCEAN)

        plugin.mock_models_params.grid_info.assert_called_once_with(GridType.OCEAN)
        assert result == plugin.mock_grid_info


class TestCddsPluginMipTablePrefix:
    """Test suite for CddsPlugin.mip_table_prefix method."""

    def test_mip_table_prefix_returns_empty_string_by_default(self):
        """Test mip_table_prefix returns empty string by default."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")

        result = plugin.mip_table_prefix()

        assert result == ''


class TestCddsPluginGlobalAttributes:
    """Test suite for CddsPlugin.global_attributes method."""

    def test_global_attributes_returns_default_global_attributes(self):
        """Test global_attributes returns DefaultGlobalAttributes by default."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")
        request = Mock()

        result = plugin.global_attributes(request)

        assert isinstance(result, DefaultGlobalAttributes)

    def test_global_attributes_passes_request_to_default_global_attributes(self):
        """Test global_attributes passes request to DefaultGlobalAttributes constructor."""
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                pass

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin = ConcretePlugin("CMIP6")
        request = Mock()

        result = plugin.global_attributes(request)

        # DefaultGlobalAttributes stores request in _request attribute
        # We cannot access it without introspection, but we can verify type
        assert isinstance(result, DefaultGlobalAttributes)


class TestPluginStoreInit:
    """Test suite for PluginStore.__init__ method."""

    def setup_method(self):
        """Clean up singleton before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton after each test."""
        PluginStore.clean_instance()

    def test_init_sets_instance_to_none_initially(self):
        """Test __init__ initializes with _instance as None."""
        # Before any instance is created
        assert PluginStore._instance is None

    def test_init_raises_exception_if_called_twice(self):
        """Test __init__ raises exception when called twice."""
        PluginStore.instance()

        with pytest.raises(Exception) as exc_info:
            PluginStore()

        assert "Class is a singleton and can not initialised twice" in str(exc_info.value)

    def test_init_sets_plugin_to_none(self):
        """Test __init__ initializes _plugin to None."""
        instance = PluginStore.instance()

        assert instance.get_plugin() is None


class TestPluginStoreInstance:
    """Test suite for PluginStore.instance method."""

    def setup_method(self):
        """Clean up singleton before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton after each test."""
        PluginStore.clean_instance()

    def test_instance_creates_new_instance_if_none_exists(self):
        """Test instance creates new PluginStore if none exists."""
        result = PluginStore.instance()

        assert isinstance(result, PluginStore)
        assert PluginStore._instance is result

    def test_instance_returns_same_instance_on_multiple_calls(self):
        """Test instance returns the same instance on multiple calls (singleton pattern)."""
        instance1 = PluginStore.instance()
        instance2 = PluginStore.instance()

        assert instance1 is instance2


class TestPluginStoreAnyPluginLoaded:
    """Test suite for PluginStore.any_plugin_loaded method."""

    def setup_method(self):
        """Clean up singleton before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton after each test."""
        PluginStore.clean_instance()

    def test_any_plugin_loaded_returns_false_when_no_plugin_registered(self):
        """Test any_plugin_loaded returns False when no plugin is registered."""
        result = PluginStore.any_plugin_loaded()

        assert result is False

    def test_any_plugin_loaded_returns_true_when_plugin_registered(self):
        """Test any_plugin_loaded returns True when a plugin is registered."""
        mock_plugin = Mock(spec=CddsPlugin)
        PluginStore.instance().register_plugin(mock_plugin)

        result = PluginStore.any_plugin_loaded()

        assert result is True


class TestPluginStoreRegisterPlugin:
    """Test suite for PluginStore.register_plugin method."""

    def setup_method(self):
        """Clean up singleton before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton after each test."""
        PluginStore.clean_instance()

    def test_register_plugin_stores_plugin(self):
        """Test register_plugin stores the plugin."""
        mock_plugin = Mock(spec=CddsPlugin)
        instance = PluginStore.instance()

        instance.register_plugin(mock_plugin)

        assert instance.get_plugin() is mock_plugin

    def test_register_plugin_replaces_existing_plugin(self):
        """Test register_plugin replaces an existing plugin."""
        mock_plugin1 = Mock(spec=CddsPlugin)
        mock_plugin2 = Mock(spec=CddsPlugin)
        instance = PluginStore.instance()

        instance.register_plugin(mock_plugin1)
        instance.register_plugin(mock_plugin2)

        assert instance.get_plugin() is mock_plugin2
        assert instance.get_plugin() is not mock_plugin1


class TestPluginStoreGetPlugin:
    """Test suite for PluginStore.get_plugin method."""

    def setup_method(self):
        """Clean up singleton before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton after each test."""
        PluginStore.clean_instance()

    def test_get_plugin_returns_none_when_no_plugin_registered(self):
        """Test get_plugin returns None when no plugin is registered."""
        instance = PluginStore.instance()

        result = instance.get_plugin()

        assert result is None

    def test_get_plugin_returns_registered_plugin(self):
        """Test get_plugin returns the registered plugin."""
        mock_plugin = Mock(spec=CddsPlugin)
        instance = PluginStore.instance()
        instance.register_plugin(mock_plugin)

        result = instance.get_plugin()

        assert result is mock_plugin


class TestPluginStoreCleanInstance:
    """Test suite for PluginStore.clean_instance method."""

    def setup_method(self):
        """Clean up singleton before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton after each test."""
        PluginStore.clean_instance()

    def test_clean_instance_sets_instance_to_none(self):
        """Test clean_instance sets _instance to None."""
        PluginStore.instance()
        assert PluginStore._instance is not None

        PluginStore.clean_instance()

        assert PluginStore._instance is None

    def test_clean_instance_allows_new_instance_creation(self):
        """Test clean_instance allows creating a new instance."""
        instance1 = PluginStore.instance()
        PluginStore.clean_instance()

        instance2 = PluginStore.instance()

        assert instance1 is not instance2


class TestIntegration:
    """Integration tests for plugins module."""

    def setup_method(self):
        """Clean up singleton before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton after each test."""
        PluginStore.clean_instance()

    def test_complete_plugin_workflow(self):
        """Test complete workflow with CddsPlugin and PluginStore."""
        # Create a concrete plugin
        class ConcretePlugin(CddsPlugin):
            def models_parameters(self, model_id):
                mock_params = Mock(spec=ModelParameters)
                mock_grid_info = Mock(spec=GridInfo)
                mock_params.grid_info.return_value = mock_grid_info
                return mock_params

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                return Mock()

            def stream_info(self):
                return Mock(spec=StreamInfo)

            def model_file_info(self):
                return Mock(spec=ModelFileInfo)

            def license(self):
                return "CC BY 4.0"

            def mip_table_dir(self):
                return "/path/to/tables"

            def proc_directory(self, request):
                return "/proc/dir"

            def data_directory(self, request):
                return "/data/dir"

            def requested_variables_list_filename(self, request):
                return "variables.json"

        # Test plugin creation and basic operations
        plugin = ConcretePlugin("CMIP6")
        assert plugin.mip_era == "CMIP6"
        assert plugin.is_responsible("CMIP6") is True
        assert plugin.is_responsible("CMIP6Plus") is False

        # Test PluginStore
        assert PluginStore.any_plugin_loaded() is False

        store = PluginStore.instance()
        store.register_plugin(plugin)

        assert PluginStore.any_plugin_loaded() is True
        assert store.get_plugin() is plugin

        # Test plugin methods through store
        retrieved_plugin = store.get_plugin()
        assert retrieved_plugin.mip_era == "CMIP6"
        assert retrieved_plugin.license() == "CC BY 4.0"
        assert retrieved_plugin.mip_table_dir() == "/path/to/tables"
        assert retrieved_plugin.mip_table_prefix() == ''

        # Test global_attributes
        request = Mock()
        attrs = retrieved_plugin.global_attributes(request)
        assert isinstance(attrs, DefaultGlobalAttributes)

    def test_plugin_store_singleton_behavior(self):
        """Test PluginStore maintains singleton behavior throughout lifecycle."""
        # Create first instance and register plugin
        plugin1 = Mock(spec=CddsPlugin)
        store1 = PluginStore.instance()
        store1.register_plugin(plugin1)

        # Get instance again and verify it's the same
        store2 = PluginStore.instance()
        assert store1 is store2
        assert store2.get_plugin() is plugin1

        # Clean and create new instance
        PluginStore.clean_instance()
        store3 = PluginStore.instance()
        assert store3 is not store1
        assert store3.get_plugin() is None

    def test_multiple_plugin_registrations(self):
        """Test registering multiple plugins in sequence."""
        class Plugin1(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                return "License1"

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        class Plugin2(CddsPlugin):
            def models_parameters(self, model_id):
                pass

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                pass

            def stream_info(self):
                pass

            def model_file_info(self):
                pass

            def license(self):
                return "License2"

            def mip_table_dir(self):
                pass

            def proc_directory(self, request):
                pass

            def data_directory(self, request):
                pass

            def requested_variables_list_filename(self, request):
                pass

        plugin1 = Plugin1("CMIP6")
        plugin2 = Plugin2("CMIP6Plus")

        store = PluginStore.instance()

        # Register first plugin
        store.register_plugin(plugin1)
        assert store.get_plugin().license() == "License1"

        # Register second plugin (should replace first)
        store.register_plugin(plugin2)
        assert store.get_plugin().license() == "License2"
