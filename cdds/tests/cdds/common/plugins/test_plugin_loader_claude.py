"""
Tests for cdds.common.plugins.plugin_loader module.

This module tests:
- load_plugin
- load_cmip_plugin
- load_cmip_plus_plugin
- load_gc_model_dev_plugin
- load_cordex_plugin
- load_external_plugin
- find_external_plugin
- is_plugin
"""

import pytest
import sys
from unittest.mock import patch, MagicMock
from types import ModuleType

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
from cdds.common.plugins.plugins import PluginStore, CddsPlugin
from cdds.common.plugins.exceptions import PluginLoadError
from cdds.common.plugins.base.base_plugin import MipEra
from cdds.common.plugins.cmip6.cmip6_plugin import Cmip6Plugin
from cdds.common.plugins.cmip6_plus.cmip6_plus_plugin import Cmip6PlusPlugin
from cdds.common.plugins.gcmodeldev.gcmodeldev_plugin import GCModelDevPlugin
from cdds.common.plugins.cordex.cordex_plugin import CordexPlugin


@pytest.fixture(autouse=True)
def clean_plugin_store():
    """Clean the PluginStore singleton before and after each test."""
    PluginStore.clean_instance()
    yield
    PluginStore.clean_instance()


class TestIsPlugin:
    """Test suite for is_plugin function."""

    def test_is_plugin_with_concrete_plugin_class(self):
        """Test is_plugin returns True for a concrete plugin class."""
        # Cmip6Plugin is a concrete class that extends CddsPlugin
        assert is_plugin(Cmip6Plugin) is True

    def test_is_plugin_with_abstract_class(self):
        """Test is_plugin returns False for abstract CddsPlugin class."""
        # CddsPlugin is abstract, so should return False
        assert is_plugin(CddsPlugin) is False

    def test_is_plugin_with_non_plugin_class(self):
        """Test is_plugin returns False for non-plugin class."""
        class SomeOtherClass:
            pass
        assert is_plugin(SomeOtherClass) is False

    def test_is_plugin_with_non_class(self):
        """Test is_plugin returns False for non-class object."""
        assert is_plugin("string") is False
        assert is_plugin(42) is False
        assert is_plugin(None) is False
        assert is_plugin([]) is False

    def test_is_plugin_with_plugin_instance(self):
        """Test is_plugin returns False for plugin instance (not a class)."""
        plugin_instance = Cmip6Plugin()
        assert is_plugin(plugin_instance) is False

    def test_is_plugin_with_multiple_plugin_types(self):
        """Test is_plugin returns True for all concrete plugin types."""
        assert is_plugin(Cmip6Plugin) is True
        assert is_plugin(Cmip6PlusPlugin) is True
        assert is_plugin(GCModelDevPlugin) is True
        assert is_plugin(CordexPlugin) is True


class TestLoadCmipPlugin:
    """Test suite for load_cmip_plugin function."""

    def test_load_cmip_plugin_with_valid_mip_era(self):
        """Test load_cmip_plugin successfully loads CMIP6 plugin."""
        load_cmip_plugin(MipEra.CMIP6.value)

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, Cmip6Plugin)
        assert plugin.mip_era == MipEra.CMIP6.value

    def test_load_cmip_plugin_with_invalid_mip_era(self):
        """Test load_cmip_plugin raises PluginLoadError for invalid MIP era."""
        with pytest.raises(PluginLoadError) as exc_info:
            load_cmip_plugin("InvalidMipEra")

        assert 'Failed to find CMIP plugin for project "InvalidMipEra"' in str(exc_info.value)

    def test_load_cmip_plugin_registers_in_plugin_store(self):
        """Test load_cmip_plugin registers plugin in PluginStore."""
        assert PluginStore.any_plugin_loaded() is False

        load_cmip_plugin(MipEra.CMIP6.value)

        assert PluginStore.any_plugin_loaded() is True


class TestLoadCmipPlusPlugin:
    """Test suite for load_cmip_plus_plugin function."""

    def test_load_cmip_plus_plugin_with_valid_mip_era(self):
        """Test load_cmip_plus_plugin successfully loads CMIP6Plus plugin."""
        load_cmip_plus_plugin(MipEra.CMIP6_Plus.value)

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, Cmip6PlusPlugin)
        assert plugin.mip_era == MipEra.CMIP6_Plus.value

    def test_load_cmip_plus_plugin_with_invalid_mip_era(self):
        """Test load_cmip_plus_plugin raises PluginLoadError for invalid MIP era."""
        with pytest.raises(PluginLoadError) as exc_info:
            load_cmip_plus_plugin("InvalidMipEra")

        assert 'Failed to find CMIP6Plus plugin for project "InvalidMipEra"' in str(exc_info.value)

    def test_load_cmip_plus_plugin_registers_in_plugin_store(self):
        """Test load_cmip_plus_plugin registers plugin in PluginStore."""
        assert PluginStore.any_plugin_loaded() is False

        load_cmip_plus_plugin(MipEra.CMIP6_Plus.value)

        assert PluginStore.any_plugin_loaded() is True


class TestLoadGcModelDevPlugin:
    """Test suite for load_gc_model_dev_plugin function."""

    def test_load_gc_model_dev_plugin_with_valid_mip_era(self):
        """Test load_gc_model_dev_plugin successfully loads GCModelDev plugin."""
        load_gc_model_dev_plugin(MipEra.GC_MODEL_DEV.value)

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, GCModelDevPlugin)
        assert plugin.mip_era == MipEra.GC_MODEL_DEV.value

    def test_load_gc_model_dev_plugin_with_invalid_mip_era(self):
        """Test load_gc_model_dev_plugin raises PluginLoadError for invalid MIP era."""
        with pytest.raises(PluginLoadError) as exc_info:
            load_gc_model_dev_plugin("InvalidMipEra")

        assert 'Failed to find GCModelDev plugin for project "InvalidMipEra"' in str(exc_info.value)

    def test_load_gc_model_dev_plugin_registers_in_plugin_store(self):
        """Test load_gc_model_dev_plugin registers plugin in PluginStore."""
        assert PluginStore.any_plugin_loaded() is False

        load_gc_model_dev_plugin(MipEra.GC_MODEL_DEV.value)

        assert PluginStore.any_plugin_loaded() is True


class TestLoadCordexPlugin:
    """Test suite for load_cordex_plugin function."""

    def test_load_cordex_plugin_with_valid_mip_era(self):
        """Test load_cordex_plugin successfully loads CORDEX plugin."""
        load_cordex_plugin(MipEra.CORDEX.value)

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, CordexPlugin)
        assert plugin.mip_era == MipEra.CORDEX.value

    def test_load_cordex_plugin_with_invalid_mip_era(self):
        """Test load_cordex_plugin raises PluginLoadError for invalid MIP era."""
        with pytest.raises(PluginLoadError) as exc_info:
            load_cordex_plugin("InvalidMipEra")

        assert 'Failed to find CORDEX plugin for project "InvalidMipEra"' in str(exc_info.value)

    def test_load_cordex_plugin_registers_in_plugin_store(self):
        """Test load_cordex_plugin registers plugin in PluginStore."""
        assert PluginStore.any_plugin_loaded() is False

        load_cordex_plugin(MipEra.CORDEX.value)

        assert PluginStore.any_plugin_loaded() is True


class TestFindExternalPlugin:
    """Test suite for find_external_plugin function."""

    def test_find_external_plugin_with_valid_plugin(self):
        """Test find_external_plugin finds a valid plugin in a module."""
        # Create a mock module with a plugin class
        mock_module = ModuleType('mock_plugin_module')

        class MockPlugin(CddsPlugin):
            def __init__(self):
                super().__init__("MockMipEra")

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
                return "Mock License"

            def mip_table_dir(self):
                return "/mock/path"

            def proc_directory(self, request):
                return "/mock/proc"

            def data_directory(self, request):
                return "/mock/data"

            def requested_variables_list_filename(self, request):
                return "mock.json"

        # Add the plugin class to the mock module
        mock_module.MockPlugin = MockPlugin

        with patch('importlib.import_module', return_value=mock_module):
            plugin = find_external_plugin("MockMipEra", "mock.plugin.module")

        assert plugin is not None
        assert isinstance(plugin, CddsPlugin)
        assert plugin.mip_era == "MockMipEra"

    def test_find_external_plugin_no_plugin_classes_in_module(self):
        """Test find_external_plugin raises PluginLoadError when no plugin classes found."""
        # Create a mock module without plugin classes
        mock_module = ModuleType('mock_empty_module')
        mock_module.some_function = lambda: None
        mock_module.SomeClass = type('SomeClass', (), {})

        with patch('importlib.import_module', return_value=mock_module):
            with pytest.raises(PluginLoadError) as exc_info:
                find_external_plugin("SomeMipEra", "mock.empty.module")

        assert 'Did not find any plugins to load in module "mock.empty.module"' in str(exc_info.value)

    def test_find_external_plugin_plugin_not_responsible(self):
        """Test find_external_plugin returns None when plugin is not responsible for MIP era."""
        # Create a mock module with a plugin that's responsible for different MIP era
        mock_module = ModuleType('mock_plugin_module')

        class DifferentPlugin(CddsPlugin):
            def __init__(self):
                super().__init__("DifferentMipEra")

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
                return "Mock License"

            def mip_table_dir(self):
                return "/mock/path"

            def proc_directory(self, request):
                return "/mock/proc"

            def data_directory(self, request):
                return "/mock/data"

            def requested_variables_list_filename(self, request):
                return "mock.json"

        mock_module.DifferentPlugin = DifferentPlugin

        with patch('importlib.import_module', return_value=mock_module):
            plugin = find_external_plugin("RequestedMipEra", "mock.plugin.module")

        assert plugin is None

    def test_find_external_plugin_multiple_plugins_first_responsible(self):
        """Test find_external_plugin returns first responsible plugin when multiple exist."""
        mock_module = ModuleType('mock_plugin_module')

        class Plugin1(CddsPlugin):
            def __init__(self):
                super().__init__("TargetMipEra")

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
                return "Plugin1 License"

            def mip_table_dir(self):
                return "/plugin1/path"

            def proc_directory(self, request):
                return "/plugin1/proc"

            def data_directory(self, request):
                return "/plugin1/data"

            def requested_variables_list_filename(self, request):
                return "plugin1.json"

        class Plugin2(CddsPlugin):
            def __init__(self):
                super().__init__("TargetMipEra")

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
                return "Plugin2 License"

            def mip_table_dir(self):
                return "/plugin2/path"

            def proc_directory(self, request):
                return "/plugin2/proc"

            def data_directory(self, request):
                return "/plugin2/data"

            def requested_variables_list_filename(self, request):
                return "plugin2.json"

        mock_module.Plugin1 = Plugin1
        mock_module.Plugin2 = Plugin2

        with patch('importlib.import_module', return_value=mock_module):
            plugin = find_external_plugin("TargetMipEra", "mock.plugin.module")

        assert plugin is not None
        # Should return one of the plugins (implementation uses break after first match)
        assert plugin.license() in ["Plugin1 License", "Plugin2 License"]


class TestLoadExternalPlugin:
    """Test suite for load_external_plugin function."""

    def test_load_external_plugin_with_valid_plugin(self):
        """Test load_external_plugin successfully loads and registers external plugin."""
        mock_module = ModuleType('mock_plugin_module')

        class ExternalPlugin(CddsPlugin):
            def __init__(self):
                super().__init__("ExternalMipEra")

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
                return "External License"

            def mip_table_dir(self):
                return "/external/path"

            def proc_directory(self, request):
                return "/external/proc"

            def data_directory(self, request):
                return "/external/data"

            def requested_variables_list_filename(self, request):
                return "external.json"

        mock_module.ExternalPlugin = ExternalPlugin

        with patch('importlib.import_module', return_value=mock_module):
            load_external_plugin("ExternalMipEra", "mock.external.plugin")

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert plugin.mip_era == "ExternalMipEra"

    def test_load_external_plugin_with_no_matching_plugin(self):
        """Test load_external_plugin raises PluginLoadError when no matching plugin found."""
        mock_module = ModuleType('mock_plugin_module')

        class WrongPlugin(CddsPlugin):
            def __init__(self):
                super().__init__("WrongMipEra")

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
                return "Wrong License"

            def mip_table_dir(self):
                return "/wrong/path"

            def proc_directory(self, request):
                return "/wrong/proc"

            def data_directory(self, request):
                return "/wrong/data"

            def requested_variables_list_filename(self, request):
                return "wrong.json"

        mock_module.WrongPlugin = WrongPlugin

        with patch('importlib.import_module', return_value=mock_module):
            with pytest.raises(PluginLoadError) as exc_info:
                load_external_plugin("DesiredMipEra", "mock.wrong.plugin")

        assert 'Found no plugin for project "DesiredMipEra" in module "mock.wrong.plugin"' in str(exc_info.value)

    def test_load_external_plugin_with_empty_module(self):
        """Test load_external_plugin raises PluginLoadError with empty module."""
        mock_module = ModuleType('mock_empty_module')

        with patch('importlib.import_module', return_value=mock_module):
            with pytest.raises(PluginLoadError) as exc_info:
                load_external_plugin("SomeMipEra", "mock.empty.module")

        assert 'Did not find any plugins to load in module "mock.empty.module"' in str(exc_info.value)


class TestLoadPlugin:
    """Test suite for load_plugin function."""

    def test_load_plugin_default_loads_cmip6(self):
        """Test load_plugin with default parameters loads CMIP6 plugin."""
        load_plugin()

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, Cmip6Plugin)
        assert plugin.mip_era == MipEra.CMIP6.value

    def test_load_plugin_with_cmip6_mip_era(self):
        """Test load_plugin with CMIP6 MIP era."""
        load_plugin(mip_era=MipEra.CMIP6.value)

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, Cmip6Plugin)

    def test_load_plugin_with_cmip6_plus_mip_era(self):
        """Test load_plugin with CMIP6Plus MIP era."""
        load_plugin(mip_era=MipEra.CMIP6_Plus.value)

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, Cmip6PlusPlugin)

    def test_load_plugin_with_gc_model_dev_mip_era(self):
        """Test load_plugin with GCModelDev MIP era."""
        load_plugin(mip_era=MipEra.GC_MODEL_DEV.value)

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, GCModelDevPlugin)

    def test_load_plugin_with_cordex_mip_era(self):
        """Test load_plugin with CORDEX MIP era."""
        load_plugin(mip_era=MipEra.CORDEX.value)

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert isinstance(plugin, CordexPlugin)

    def test_load_plugin_with_unsupported_mip_era(self):
        """Test load_plugin raises PluginLoadError for unsupported MIP era."""
        with pytest.raises(PluginLoadError) as exc_info:
            load_plugin(mip_era="UnsupportedMipEra")

        assert 'Plugin for this project "UnsupportedMipEra" is not found.' in str(exc_info.value)

    def test_load_plugin_with_external_plugin_module_path(self):
        """Test load_plugin with external plugin module path."""
        mock_module = ModuleType('external_plugin')

        class ExternalPluginClass(CddsPlugin):
            def __init__(self):
                super().__init__("CustomMipEra")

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
                return "Custom License"

            def mip_table_dir(self):
                return "/custom/path"

            def proc_directory(self, request):
                return "/custom/proc"

            def data_directory(self, request):
                return "/custom/data"

            def requested_variables_list_filename(self, request):
                return "custom.json"

        mock_module.ExternalPluginClass = ExternalPluginClass

        with patch('importlib.import_module', return_value=mock_module):
            load_plugin(
                mip_era="CustomMipEra",
                plugin_module_path="external.plugin.module"
            )

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        assert plugin is not None
        assert plugin.mip_era == "CustomMipEra"

    def test_load_plugin_with_plugin_location(self):
        """Test load_plugin with plugin_location adds to path."""
        with patch('cdds.common.plugins.plugin_loader.add_to_path') as mock_add_to_path:
            load_plugin(mip_era=MipEra.CMIP6.value, plugin_location="/custom/plugin/path")

            mock_add_to_path.assert_called_once_with("/custom/plugin/path")

        # Verify plugin was still loaded
        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()
        assert plugin is not None

    def test_load_plugin_with_plugin_location_and_external_module(self):
        """Test load_plugin with both plugin_location and plugin_module_path."""
        mock_module = ModuleType('custom_plugin')

        class CustomPluginClass(CddsPlugin):
            def __init__(self):
                super().__init__("CustomEra")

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
                return "Custom"

            def mip_table_dir(self):
                return "/custom"

            def proc_directory(self, request):
                return "/proc"

            def data_directory(self, request):
                return "/data"

            def requested_variables_list_filename(self, request):
                return "file.json"

        mock_module.CustomPluginClass = CustomPluginClass

        with patch('cdds.common.plugins.plugin_loader.add_to_path') as mock_add_to_path, \
             patch('importlib.import_module', return_value=mock_module):
            load_plugin(
                mip_era="CustomEra",
                plugin_module_path="custom.plugin",
                plugin_location="/path/to/plugins"
            )

            mock_add_to_path.assert_called_once_with("/path/to/plugins")

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()
        assert plugin is not None
        assert plugin.mip_era == "CustomEra"

    def test_load_plugin_external_takes_precedence_over_mip_era_check(self):
        """Test load_plugin uses external plugin even when MIP era matches built-in."""
        mock_module = ModuleType('override_plugin')

        class OverridePlugin(CddsPlugin):
            def __init__(self):
                super().__init__("CMIP6")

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
                return "Override License"

            def mip_table_dir(self):
                return "/override/path"

            def proc_directory(self, request):
                return "/override/proc"

            def data_directory(self, request):
                return "/override/data"

            def requested_variables_list_filename(self, request):
                return "override.json"

        mock_module.OverridePlugin = OverridePlugin

        with patch('importlib.import_module', return_value=mock_module):
            load_plugin(
                mip_era=MipEra.CMIP6.value,
                plugin_module_path="override.plugin"
            )

        plugin_store = PluginStore.instance()
        plugin = plugin_store.get_plugin()

        # Should use external plugin, not built-in Cmip6Plugin
        assert plugin is not None
        assert plugin.license() == "Override License"
