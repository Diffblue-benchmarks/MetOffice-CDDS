# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.plugins.plugin_loader module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
import importlib

from cdds.common.plugins.plugin_loader import (
    load_plugin,
    load_cmip_plugin,
    load_cmip_plus_plugin,
    load_gc_model_dev_plugin,
    load_cordex_plugin,
    load_external_plugin,
    find_external_plugin,
    is_plugin
)
from cdds.common.plugins.plugins import CddsPlugin, PluginStore
from cdds.common.plugins.exceptions import PluginLoadError


class MockPlugin(CddsPlugin):
    """Mock plugin for testing."""

    def __init__(self, mip_era='cmip6'):
        super().__init__(mip_era)

    def models_parameters(self, model_id: str):
        return Mock()

    def overload_models_parameters(self, source_dir: str) -> None:
        pass

    def grid_labels(self):
        return Mock()

    def stream_info(self):
        return Mock()

    def model_file_info(self):
        return Mock()

    def license(self) -> str:
        return "Test"

    def mip_table_dir(self) -> str:
        return "/test"

    def proc_directory(self, request) -> str:
        return "/proc"

    def data_directory(self, request) -> str:
        return "/data"

    def requested_variables_list_filename(self, request) -> str:
        return "vars.txt"


class NotAPlugin:
    """Class that is not a CddsPlugin."""
    pass


class TestIsPlugin:
    """Tests for is_plugin function."""

    def test_is_plugin_true_for_concrete_plugin(self):
        """Test is_plugin returns True for concrete CddsPlugin subclass."""
        assert is_plugin(MockPlugin) is True

    def test_is_plugin_false_for_non_plugin(self):
        """Test is_plugin returns False for non-plugin class."""
        assert is_plugin(NotAPlugin) is False

    def test_is_plugin_false_for_abstract_plugin(self):
        """Test is_plugin returns False for abstract CddsPlugin."""
        assert is_plugin(CddsPlugin) is False

    def test_is_plugin_false_for_instance(self):
        """Test is_plugin returns False for plugin instance."""
        plugin_instance = MockPlugin()
        assert is_plugin(plugin_instance) is False

    def test_is_plugin_false_for_non_class(self):
        """Test is_plugin returns False for non-class types."""
        assert is_plugin("string") is False
        assert is_plugin(123) is False
        assert is_plugin(None) is False
        assert is_plugin(lambda x: x) is False


class TestLoadCmipPlugin:
    """Tests for load_cmip_plugin function."""

    def setup_method(self):
        """Reset plugin store before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    @patch('cdds.common.plugins.plugin_loader.Cmip6Plugin')
    def test_load_cmip6_plugin_success(self, mock_cmip6_plugin_class):
        """Test successfully loading CMIP6 plugin."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = True
        mock_cmip6_plugin_class.return_value = mock_plugin

        load_cmip_plugin('cmip6')

        mock_cmip6_plugin_class.assert_called_once()
        mock_plugin.is_responsible.assert_called_once_with('cmip6')

        store = PluginStore.instance()
        assert store.get_plugin() == mock_plugin

    @patch('cdds.common.plugins.plugin_loader.Cmip6Plugin')
    def test_load_cmip_plugin_not_responsible(self, mock_cmip6_plugin_class):
        """Test loading CMIP plugin when not responsible."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = False
        mock_cmip6_plugin_class.return_value = mock_plugin

        with pytest.raises(PluginLoadError, match='Failed to find CMIP plugin'):
            load_cmip_plugin('cmip7')

    @patch('cdds.common.plugins.plugin_loader.Cmip6Plugin')
    def test_load_cmip_plugin_registers_in_store(self, mock_cmip6_plugin_class):
        """Test that plugin is registered in PluginStore."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = True
        mock_cmip6_plugin_class.return_value = mock_plugin

        load_cmip_plugin('cmip6')

        store = PluginStore.instance()
        assert store.get_plugin() is not None


class TestLoadCmipPlusPlugin:
    """Tests for load_cmip_plus_plugin function."""

    def setup_method(self):
        """Reset plugin store before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    @patch('cdds.common.plugins.plugin_loader.Cmip6PlusPlugin')
    def test_load_cmip6_plus_plugin_success(self, mock_plugin_class):
        """Test successfully loading CMIP6Plus plugin."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = True
        mock_plugin_class.return_value = mock_plugin

        load_cmip_plus_plugin('cmip6plus')

        store = PluginStore.instance()
        assert store.get_plugin() == mock_plugin

    @patch('cdds.common.plugins.plugin_loader.Cmip6PlusPlugin')
    def test_load_cmip_plus_plugin_not_responsible(self, mock_plugin_class):
        """Test loading CMIP6Plus plugin when not responsible."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = False
        mock_plugin_class.return_value = mock_plugin

        with pytest.raises(PluginLoadError, match='Failed to find CMIP6Plus plugin'):
            load_cmip_plus_plugin('wrong_era')


class TestLoadGcModelDevPlugin:
    """Tests for load_gc_model_dev_plugin function."""

    def setup_method(self):
        """Reset plugin store before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    @patch('cdds.common.plugins.plugin_loader.GCModelDevPlugin')
    def test_load_gc_model_dev_plugin_success(self, mock_plugin_class):
        """Test successfully loading GCModelDev plugin."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = True
        mock_plugin_class.return_value = mock_plugin

        load_gc_model_dev_plugin('gcmodeldev')

        store = PluginStore.instance()
        assert store.get_plugin() == mock_plugin

    @patch('cdds.common.plugins.plugin_loader.GCModelDevPlugin')
    def test_load_gc_model_dev_plugin_not_responsible(self, mock_plugin_class):
        """Test loading GCModelDev plugin when not responsible."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = False
        mock_plugin_class.return_value = mock_plugin

        with pytest.raises(PluginLoadError, match='Failed to find GCModelDev plugin'):
            load_gc_model_dev_plugin('wrong_era')


class TestLoadCordexPlugin:
    """Tests for load_cordex_plugin function."""

    def setup_method(self):
        """Reset plugin store before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    @patch('cdds.common.plugins.plugin_loader.CordexPlugin')
    def test_load_cordex_plugin_success(self, mock_plugin_class):
        """Test successfully loading CORDEX plugin."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = True
        mock_plugin_class.return_value = mock_plugin

        load_cordex_plugin('cordex')

        store = PluginStore.instance()
        assert store.get_plugin() == mock_plugin

    @patch('cdds.common.plugins.plugin_loader.CordexPlugin')
    def test_load_cordex_plugin_not_responsible(self, mock_plugin_class):
        """Test loading CORDEX plugin when not responsible."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_plugin.is_responsible.return_value = False
        mock_plugin_class.return_value = mock_plugin

        with pytest.raises(PluginLoadError, match='Failed to find CORDEX plugin'):
            load_cordex_plugin('wrong_era')


class TestFindExternalPlugin:
    """Tests for find_external_plugin function."""

    @patch('cdds.common.plugins.plugin_loader.importlib.import_module')
    @patch('cdds.common.plugins.plugin_loader.inspect.getmembers')
    def test_find_external_plugin_success(self, mock_getmembers, mock_import):
        """Test finding external plugin successfully."""
        # Create a mock plugin class that behaves like MockPlugin
        class TestPlugin(CddsPlugin):
            def __init__(self):
                super().__init__('test_era')
            def models_parameters(self, model_id): return Mock()
            def overload_models_parameters(self, source_dir): pass
            def grid_labels(self): return Mock()
            def stream_info(self): return Mock()
            def model_file_info(self): return Mock()
            def license(self): return "Test"
            def mip_table_dir(self): return "/test"
            def proc_directory(self, request): return "/proc"
            def data_directory(self, request): return "/data"
            def requested_variables_list_filename(self, request): return "vars.txt"

        mock_module = Mock()
        mock_import.return_value = mock_module
        mock_getmembers.return_value = [('TestPlugin', TestPlugin)]

        result = find_external_plugin('test_era', 'test.module')

        assert result.mip_era == 'test_era'

    @patch('cdds.common.plugins.plugin_loader.importlib.import_module')
    @patch('cdds.common.plugins.plugin_loader.inspect.getmembers')
    def test_find_external_plugin_no_plugins_found(self, mock_getmembers, mock_import):
        """Test when no plugins are found in module."""
        mock_module = Mock()
        mock_import.return_value = mock_module
        mock_getmembers.return_value = []

        with pytest.raises(PluginLoadError, match='Did not find any plugins'):
            find_external_plugin('test_era', 'test.module')

    @patch('cdds.common.plugins.plugin_loader.importlib.import_module')
    @patch('cdds.common.plugins.plugin_loader.inspect.getmembers')
    def test_find_external_plugin_not_responsible(self, mock_getmembers, mock_import):
        """Test when plugin is not responsible for mip_era."""
        mock_plugin_class = MockPlugin
        mock_plugin_instance = MockPlugin('different_era')

        mock_module = Mock()
        mock_import.return_value = mock_module
        mock_getmembers.return_value = [('MockPlugin', mock_plugin_class)]

        with patch.object(mock_plugin_class, '__call__', return_value=mock_plugin_instance):
            result = find_external_plugin('test_era', 'test.module')

        assert result is None

    @patch('cdds.common.plugins.plugin_loader.importlib.import_module')
    def test_find_external_plugin_import_error(self, mock_import):
        """Test handling of import errors."""
        mock_import.side_effect = ImportError("Module not found")

        with pytest.raises(ImportError):
            find_external_plugin('test_era', 'nonexistent.module')


class TestLoadExternalPlugin:
    """Tests for load_external_plugin function."""

    def setup_method(self):
        """Reset plugin store before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    @patch('cdds.common.plugins.plugin_loader.find_external_plugin')
    def test_load_external_plugin_success(self, mock_find):
        """Test successfully loading external plugin."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_find.return_value = mock_plugin

        load_external_plugin('test_era', 'test.module')

        mock_find.assert_called_once_with('test_era', 'test.module')
        store = PluginStore.instance()
        assert store.get_plugin() == mock_plugin

    @patch('cdds.common.plugins.plugin_loader.find_external_plugin')
    def test_load_external_plugin_not_found(self, mock_find):
        """Test loading external plugin when not found."""
        mock_find.return_value = None

        with pytest.raises(PluginLoadError, match='Found no plugin'):
            load_external_plugin('test_era', 'test.module')

    @patch('cdds.common.plugins.plugin_loader.find_external_plugin')
    def test_load_external_plugin_registers_in_store(self, mock_find):
        """Test that external plugin is registered in store."""
        mock_plugin = Mock(spec=CddsPlugin)
        mock_find.return_value = mock_plugin

        load_external_plugin('test_era', 'test.module')

        store = PluginStore.instance()
        assert store.get_plugin() is not None


class TestLoadPlugin:
    """Tests for main load_plugin function."""

    def setup_method(self):
        """Reset plugin store before each test."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    @patch('cdds.common.plugins.plugin_loader.load_cmip_plugin')
    @patch('cdds.common.plugins.plugin_loader.MipEra')
    def test_load_plugin_cmip(self, mock_mip_era, mock_load_cmip):
        """Test loading CMIP plugin."""
        mock_mip_era.is_cmip.return_value = True
        mock_mip_era.CMIP6.value = 'cmip6'

        load_plugin('cmip6')

        mock_load_cmip.assert_called_once_with('cmip6')

    @patch('cdds.common.plugins.plugin_loader.load_cmip_plus_plugin')
    @patch('cdds.common.plugins.plugin_loader.MipEra')
    def test_load_plugin_cmip_plus(self, mock_mip_era, mock_load_cmip_plus):
        """Test loading CMIP Plus plugin."""
        mock_mip_era.is_cmip.return_value = False
        mock_mip_era.is_cmip_plus.return_value = True

        load_plugin('cmip6plus')

        mock_load_cmip_plus.assert_called_once_with('cmip6plus')

    @patch('cdds.common.plugins.plugin_loader.load_gc_model_dev_plugin')
    @patch('cdds.common.plugins.plugin_loader.MipEra')
    def test_load_plugin_gcmodeldev(self, mock_mip_era, mock_load_gc):
        """Test loading GCModelDev plugin."""
        mock_mip_era.is_cmip.return_value = False
        mock_mip_era.is_cmip_plus.return_value = False
        mock_mip_era.is_gcmodeldev.return_value = True

        load_plugin('gcmodeldev')

        mock_load_gc.assert_called_once_with('gcmodeldev')

    @patch('cdds.common.plugins.plugin_loader.load_cordex_plugin')
    @patch('cdds.common.plugins.plugin_loader.MipEra')
    def test_load_plugin_cordex(self, mock_mip_era, mock_load_cordex):
        """Test loading CORDEX plugin."""
        mock_mip_era.is_cmip.return_value = False
        mock_mip_era.is_cmip_plus.return_value = False
        mock_mip_era.is_gcmodeldev.return_value = False
        mock_mip_era.is_cordex.return_value = True

        load_plugin('cordex')

        mock_load_cordex.assert_called_once_with('cordex')

    @patch('cdds.common.plugins.plugin_loader.load_external_plugin')
    def test_load_plugin_external(self, mock_load_external):
        """Test loading external plugin with module path."""
        load_plugin('custom', plugin_module_path='custom.plugin')

        mock_load_external.assert_called_once_with('custom', 'custom.plugin')

    @patch('cdds.common.plugins.plugin_loader.add_to_path')
    @patch('cdds.common.plugins.plugin_loader.load_external_plugin')
    def test_load_plugin_with_location(self, mock_load_external, mock_add_to_path):
        """Test loading plugin with custom location."""
        load_plugin('custom', plugin_module_path='custom.plugin', plugin_location='/custom/path')

        mock_add_to_path.assert_called_once_with('/custom/path')
        mock_load_external.assert_called_once_with('custom', 'custom.plugin')

    @patch('cdds.common.plugins.plugin_loader.MipEra')
    def test_load_plugin_unknown_mip_era(self, mock_mip_era):
        """Test loading plugin with unknown mip_era."""
        mock_mip_era.is_cmip.return_value = False
        mock_mip_era.is_cmip_plus.return_value = False
        mock_mip_era.is_gcmodeldev.return_value = False
        mock_mip_era.is_cordex.return_value = False

        with pytest.raises(PluginLoadError, match='Plugin for this project .* is not found'):
            load_plugin('unknown_era')

    @patch('cdds.common.plugins.plugin_loader.load_cmip_plugin')
    @patch('cdds.common.plugins.plugin_loader.MipEra')
    def test_load_plugin_default_mip_era(self, mock_mip_era, mock_load_cmip):
        """Test that default mip_era is CMIP6."""
        mock_mip_era.is_cmip.return_value = True
        mock_mip_era.CMIP6.value = 'cmip6'

        load_plugin()

        mock_load_cmip.assert_called_once()
