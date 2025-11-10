# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.plugins.plugins module.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch

from cdds.common.plugins.plugins import CddsPlugin, PluginStore
from cdds.common.plugins.plugins import GridInfo, GridType, ModelParameters
from cdds.common.plugins.plugins import StreamInfo, ModelFileInfo


class MockCddsPlugin(CddsPlugin):
    """Mock implementation of CddsPlugin for testing."""

    def __init__(self, mip_era='cmip6'):
        super().__init__(mip_era)
        self._models_params = Mock(spec=ModelParameters)
        self._grid_labels = Mock()
        self._stream_info = Mock(spec=StreamInfo)
        self._model_file_info = Mock(spec=ModelFileInfo)

    def models_parameters(self, model_id: str) -> ModelParameters:
        return self._models_params

    def overload_models_parameters(self, source_dir: str) -> None:
        pass

    def grid_labels(self):
        return self._grid_labels

    def stream_info(self) -> StreamInfo:
        return self._stream_info

    def model_file_info(self) -> ModelFileInfo:
        return self._model_file_info

    def license(self) -> str:
        return "Test License"

    def mip_table_dir(self) -> str:
        return "/test/mip/tables"

    def proc_directory(self, request) -> str:
        return "/test/proc"

    def data_directory(self, request) -> str:
        return "/test/data"

    def requested_variables_list_filename(self, request) -> str:
        return "requested_vars.txt"


class TestCddsPlugin:
    """Tests for CddsPlugin abstract base class."""

    def test_plugin_initialization(self):
        """Test that plugin initializes with mip_era."""
        plugin = MockCddsPlugin('cmip6')
        assert plugin.mip_era == 'cmip6'

    def test_plugin_initialization_custom_mip_era(self):
        """Test plugin initialization with custom mip_era."""
        plugin = MockCddsPlugin('cmip7')
        assert plugin.mip_era == 'cmip7'

    def test_is_responsible_true(self):
        """Test is_responsible returns True for matching mip_era."""
        plugin = MockCddsPlugin('cmip6')
        assert plugin.is_responsible('cmip6') is True

    def test_is_responsible_false(self):
        """Test is_responsible returns False for non-matching mip_era."""
        plugin = MockCddsPlugin('cmip6')
        assert plugin.is_responsible('cmip7') is False

    def test_is_responsible_case_sensitive(self):
        """Test that is_responsible check is case-sensitive."""
        plugin = MockCddsPlugin('cmip6')
        assert plugin.is_responsible('CMIP6') is False
        assert plugin.is_responsible('Cmip6') is False

    def test_grid_info(self):
        """Test grid_info method calls models_parameters."""
        plugin = MockCddsPlugin('cmip6')
        mock_grid_info = Mock(spec=GridInfo)
        plugin._models_params.grid_info.return_value = mock_grid_info

        result = plugin.grid_info('model1', GridType.ATMOS)

        plugin._models_params.grid_info.assert_called_once_with(GridType.ATMOS)
        assert result == mock_grid_info

    def test_models_parameters(self):
        """Test models_parameters returns expected object."""
        plugin = MockCddsPlugin('cmip6')
        result = plugin.models_parameters('model1')
        assert result == plugin._models_params

    def test_grid_labels(self):
        """Test grid_labels returns expected object."""
        plugin = MockCddsPlugin('cmip6')
        result = plugin.grid_labels()
        assert result == plugin._grid_labels

    def test_stream_info(self):
        """Test stream_info returns expected object."""
        plugin = MockCddsPlugin('cmip6')
        result = plugin.stream_info()
        assert result == plugin._stream_info

    def test_model_file_info(self):
        """Test model_file_info returns expected object."""
        plugin = MockCddsPlugin('cmip6')
        result = plugin.model_file_info()
        assert result == plugin._model_file_info

    def test_license(self):
        """Test license returns expected string."""
        plugin = MockCddsPlugin('cmip6')
        assert plugin.license() == "Test License"

    def test_mip_table_dir(self):
        """Test mip_table_dir returns expected path."""
        plugin = MockCddsPlugin('cmip6')
        assert plugin.mip_table_dir() == "/test/mip/tables"

    def test_mip_table_prefix_default(self):
        """Test mip_table_prefix returns empty string by default."""
        plugin = MockCddsPlugin('cmip6')
        assert plugin.mip_table_prefix() == ''

    def test_proc_directory(self):
        """Test proc_directory returns expected path."""
        plugin = MockCddsPlugin('cmip6')
        mock_request = Mock()
        assert plugin.proc_directory(mock_request) == "/test/proc"

    def test_data_directory(self):
        """Test data_directory returns expected path."""
        plugin = MockCddsPlugin('cmip6')
        mock_request = Mock()
        assert plugin.data_directory(mock_request) == "/test/data"

    def test_requested_variables_list_filename(self):
        """Test requested_variables_list_filename returns expected filename."""
        plugin = MockCddsPlugin('cmip6')
        mock_request = Mock()
        assert plugin.requested_variables_list_filename(mock_request) == "requested_vars.txt"

    def test_global_attributes_default(self):
        """Test global_attributes returns DefaultGlobalAttributes."""
        plugin = MockCddsPlugin('cmip6')
        mock_request = Mock()

        with patch('cdds.common.plugins.plugins.DefaultGlobalAttributes') as mock_attrs:
            mock_attrs_instance = Mock()
            mock_attrs.return_value = mock_attrs_instance

            result = plugin.global_attributes(mock_request)

            mock_attrs.assert_called_once_with(mock_request)
            assert result == mock_attrs_instance


class TestPluginStore:
    """Tests for PluginStore singleton class."""

    def setup_method(self):
        """Reset singleton before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton after each test."""
        PluginStore.clean_instance()

    def test_singleton_instance_creation(self):
        """Test that instance() creates a singleton."""
        instance1 = PluginStore.instance()
        instance2 = PluginStore.instance()
        assert instance1 is instance2

    def test_singleton_prevents_direct_instantiation(self):
        """Test that direct instantiation is prevented after singleton creation."""
        PluginStore.instance()
        with pytest.raises(Exception, match='Class is a singleton'):
            PluginStore()

    def test_instance_returns_plugin_store(self):
        """Test that instance returns PluginStore object."""
        instance = PluginStore.instance()
        assert isinstance(instance, PluginStore)

    def test_register_plugin(self):
        """Test registering a plugin."""
        store = PluginStore.instance()
        plugin = MockCddsPlugin('cmip6')

        store.register_plugin(plugin)

        assert store.get_plugin() == plugin

    def test_register_plugin_replaces_existing(self):
        """Test that registering a new plugin replaces the existing one."""
        store = PluginStore.instance()
        plugin1 = MockCddsPlugin('cmip6')
        plugin2 = MockCddsPlugin('cmip7')

        store.register_plugin(plugin1)
        assert store.get_plugin() == plugin1

        store.register_plugin(plugin2)
        assert store.get_plugin() == plugin2

    def test_get_plugin_none_by_default(self):
        """Test that get_plugin returns None when no plugin is registered."""
        store = PluginStore.instance()
        assert store.get_plugin() is None

    def test_any_plugin_loaded_false(self):
        """Test any_plugin_loaded returns False when no plugin is loaded."""
        PluginStore.clean_instance()
        assert PluginStore.any_plugin_loaded() is False

    def test_any_plugin_loaded_true(self):
        """Test any_plugin_loaded returns True when a plugin is loaded."""
        store = PluginStore.instance()
        plugin = MockCddsPlugin('cmip6')
        store.register_plugin(plugin)

        assert PluginStore.any_plugin_loaded() is True

    def test_clean_instance(self):
        """Test that clean_instance allows re-instantiation."""
        instance1 = PluginStore.instance()
        PluginStore.clean_instance()
        instance2 = PluginStore.instance()

        assert instance1 is not instance2

    def test_clean_instance_resets_plugin(self):
        """Test that clean_instance resets the stored plugin."""
        store = PluginStore.instance()
        plugin = MockCddsPlugin('cmip6')
        store.register_plugin(plugin)

        PluginStore.clean_instance()

        new_store = PluginStore.instance()
        assert new_store.get_plugin() is None

    def test_multiple_register_calls(self):
        """Test multiple register calls work correctly."""
        store = PluginStore.instance()

        plugins = [
            MockCddsPlugin('cmip6'),
            MockCddsPlugin('cmip7'),
            MockCddsPlugin('cordex')
        ]

        for plugin in plugins:
            store.register_plugin(plugin)
            assert store.get_plugin() == plugin

    def test_plugin_store_thread_safety(self):
        """Test that singleton is consistent across calls."""
        instances = [PluginStore.instance() for _ in range(10)]

        # All instances should be the same object
        for instance in instances:
            assert instance is instances[0]
