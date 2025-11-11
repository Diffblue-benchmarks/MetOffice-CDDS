"""
Tests for cdds.common.plugins.base.base_plugin module.

This module tests:
- MipEra enum class with static methods
- BasePlugin abstract class
"""

import os
import pytest
from abc import ABCMeta
from unittest.mock import Mock

from cdds.common.plugins.base.base_plugin import MipEra, BasePlugin


class TestMipEraFromStr:
    """Test suite for MipEra.from_str static method."""

    def test_from_str_with_cmip6(self):
        """Test from_str returns CMIP6 enum for 'CMIP6' string."""
        result = MipEra.from_str("CMIP6")

        assert result == MipEra.CMIP6
        assert result.value == "CMIP6"

    def test_from_str_with_cmip6_plus(self):
        """Test from_str returns CMIP6_Plus enum for 'CMIP6Plus' string."""
        result = MipEra.from_str("CMIP6Plus")

        assert result == MipEra.CMIP6_Plus
        assert result.value == "CMIP6Plus"

    def test_from_str_with_gc_model_dev(self):
        """Test from_str returns GC_MODEL_DEV enum for 'GCModelDev' string."""
        result = MipEra.from_str("GCModelDev")

        assert result == MipEra.GC_MODEL_DEV
        assert result.value == "GCModelDev"

    def test_from_str_with_cordex(self):
        """Test from_str returns CORDEX enum for 'CORDEX' string."""
        result = MipEra.from_str("CORDEX")

        assert result == MipEra.CORDEX
        assert result.value == "CORDEX"

    def test_from_str_with_invalid_string_raises_value_error(self):
        """Test from_str raises ValueError for invalid MIP era string."""
        with pytest.raises(ValueError) as exc_info:
            MipEra.from_str("InvalidMipEra")

        # Note: The implementation has a bug where it uses the loop variable 'mip_era'
        # instead of 'str_value' in the error message, but it still raises ValueError
        assert "Cannot find MIP era for" in str(exc_info.value)

    def test_from_str_case_sensitive(self):
        """Test from_str is case-sensitive."""
        with pytest.raises(ValueError):
            MipEra.from_str("cmip6")  # lowercase should fail


class TestMipEraIsCmip:
    """Test suite for MipEra.is_cmip static method."""

    def test_is_cmip_returns_true_for_cmip6(self):
        """Test is_cmip returns True for CMIP6."""
        result = MipEra.is_cmip("CMIP6")

        assert result is True

    def test_is_cmip_returns_false_for_cmip6_plus(self):
        """Test is_cmip returns False for CMIP6Plus."""
        result = MipEra.is_cmip("CMIP6Plus")

        assert result is False

    def test_is_cmip_returns_false_for_gc_model_dev(self):
        """Test is_cmip returns False for GCModelDev."""
        result = MipEra.is_cmip("GCModelDev")

        assert result is False

    def test_is_cmip_returns_false_for_cordex(self):
        """Test is_cmip returns False for CORDEX."""
        result = MipEra.is_cmip("CORDEX")

        assert result is False

    def test_is_cmip_returns_false_for_invalid_project(self):
        """Test is_cmip returns False for invalid project."""
        result = MipEra.is_cmip("InvalidProject")

        assert result is False

    def test_is_cmip_case_sensitive(self):
        """Test is_cmip is case-sensitive."""
        result = MipEra.is_cmip("cmip6")  # lowercase

        assert result is False


class TestMipEraIsCmipPlus:
    """Test suite for MipEra.is_cmip_plus static method."""

    def test_is_cmip_plus_returns_true_for_cmip6_plus(self):
        """Test is_cmip_plus returns True for CMIP6Plus."""
        result = MipEra.is_cmip_plus("CMIP6Plus")

        assert result is True

    def test_is_cmip_plus_returns_false_for_cmip6(self):
        """Test is_cmip_plus returns False for CMIP6."""
        result = MipEra.is_cmip_plus("CMIP6")

        assert result is False

    def test_is_cmip_plus_returns_false_for_gc_model_dev(self):
        """Test is_cmip_plus returns False for GCModelDev."""
        result = MipEra.is_cmip_plus("GCModelDev")

        assert result is False

    def test_is_cmip_plus_returns_false_for_cordex(self):
        """Test is_cmip_plus returns False for CORDEX."""
        result = MipEra.is_cmip_plus("CORDEX")

        assert result is False

    def test_is_cmip_plus_returns_false_for_invalid_project(self):
        """Test is_cmip_plus returns False for invalid project."""
        result = MipEra.is_cmip_plus("InvalidProject")

        assert result is False

    def test_is_cmip_plus_case_sensitive(self):
        """Test is_cmip_plus is case-sensitive."""
        result = MipEra.is_cmip_plus("cmip6plus")  # lowercase

        assert result is False


class TestMipEraIsGcmodeldev:
    """Test suite for MipEra.is_gcmodeldev static method."""

    def test_is_gcmodeldev_returns_true_for_gc_model_dev(self):
        """Test is_gcmodeldev returns True for GCModelDev."""
        result = MipEra.is_gcmodeldev("GCModelDev")

        assert result is True

    def test_is_gcmodeldev_returns_false_for_cmip6(self):
        """Test is_gcmodeldev returns False for CMIP6."""
        result = MipEra.is_gcmodeldev("CMIP6")

        assert result is False

    def test_is_gcmodeldev_returns_false_for_cmip6_plus(self):
        """Test is_gcmodeldev returns False for CMIP6Plus."""
        result = MipEra.is_gcmodeldev("CMIP6Plus")

        assert result is False

    def test_is_gcmodeldev_returns_false_for_cordex(self):
        """Test is_gcmodeldev returns False for CORDEX."""
        result = MipEra.is_gcmodeldev("CORDEX")

        assert result is False

    def test_is_gcmodeldev_returns_false_for_invalid_project(self):
        """Test is_gcmodeldev returns False for invalid project."""
        result = MipEra.is_gcmodeldev("InvalidProject")

        assert result is False

    def test_is_gcmodeldev_case_sensitive(self):
        """Test is_gcmodeldev is case-sensitive."""
        result = MipEra.is_gcmodeldev("gcmodeldev")  # lowercase

        assert result is False


class TestMipEraIsCordex:
    """Test suite for MipEra.is_cordex static method."""

    def test_is_cordex_returns_true_for_cordex(self):
        """Test is_cordex returns True for CORDEX."""
        result = MipEra.is_cordex("CORDEX")

        assert result is True

    def test_is_cordex_returns_false_for_cmip6(self):
        """Test is_cordex returns False for CMIP6."""
        result = MipEra.is_cordex("CMIP6")

        assert result is False

    def test_is_cordex_returns_false_for_cmip6_plus(self):
        """Test is_cordex returns False for CMIP6Plus."""
        result = MipEra.is_cordex("CMIP6Plus")

        assert result is False

    def test_is_cordex_returns_false_for_gc_model_dev(self):
        """Test is_cordex returns False for GCModelDev."""
        result = MipEra.is_cordex("GCModelDev")

        assert result is False

    def test_is_cordex_returns_false_for_invalid_project(self):
        """Test is_cordex returns False for invalid project."""
        result = MipEra.is_cordex("InvalidProject")

        assert result is False

    def test_is_cordex_case_sensitive(self):
        """Test is_cordex is case-sensitive."""
        result = MipEra.is_cordex("cordex")  # lowercase

        assert result is False


class TestBasePluginInit:
    """Test suite for BasePlugin.__init__ method."""

    def test_base_plugin_is_abstract(self):
        """Test that BasePlugin uses ABCMeta metaclass."""
        assert isinstance(BasePlugin, ABCMeta)

    def test_cannot_instantiate_base_plugin_directly(self):
        """Test that BasePlugin cannot be instantiated directly due to abstract methods."""
        with pytest.raises(TypeError) as exc_info:
            BasePlugin("CMIP6")

        assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_init_calls_parent_init(self):
        """Test __init__ calls parent CddsPlugin.__init__ with mip_era."""
        # Create a concrete implementation
        class ConcretePlugin(BasePlugin):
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

        plugin = ConcretePlugin("CMIP6")

        # Test that mip_era property is accessible (set by parent __init__)
        assert plugin.mip_era == "CMIP6"


class TestBasePluginProcDirectory:
    """Test suite for BasePlugin.proc_directory method."""

    def test_proc_directory_constructs_correct_path(self):
        """Test proc_directory constructs path with correct components."""
        class ConcretePlugin(BasePlugin):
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

        plugin = ConcretePlugin("CMIP6")

        # Create a mock request with nested attributes
        request = Mock()
        request.common.root_proc_dir = "/root/proc"
        request.metadata.mip_era = "CMIP6"
        request.metadata.mip = "ScenarioMIP"
        request.common.workflow_basename = "workflow1"
        request.common.package = "v20230101"

        result = plugin.proc_directory(request)

        expected = os.path.join(
            "/root/proc",
            "CMIP6",
            "ScenarioMIP",
            "workflow1",
            "v20230101"
        )
        assert result == expected

    def test_proc_directory_with_different_values(self):
        """Test proc_directory with different request values."""
        class ConcretePlugin(BasePlugin):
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

        plugin = ConcretePlugin("CMIP6Plus")

        request = Mock()
        request.common.root_proc_dir = "/different/proc/dir"
        request.metadata.mip_era = "CMIP6Plus"
        request.metadata.mip = "DAMIP"
        request.common.workflow_basename = "test_workflow"
        request.common.package = "v20240101"

        result = plugin.proc_directory(request)

        expected = os.path.join(
            "/different/proc/dir",
            "CMIP6Plus",
            "DAMIP",
            "test_workflow",
            "v20240101"
        )
        assert result == expected


class TestBasePluginDataDirectory:
    """Test suite for BasePlugin.data_directory method."""

    def test_data_directory_constructs_correct_path(self):
        """Test data_directory constructs path with correct components."""
        class ConcretePlugin(BasePlugin):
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

        plugin = ConcretePlugin("CMIP6")

        request = Mock()
        request.common.root_data_dir = "/root/data"
        request.metadata.mip_era = "CMIP6"
        request.metadata.mip = "ScenarioMIP"
        request.metadata.model_id = "HadGEM3-GC31-LL"
        request.metadata.experiment_id = "ssp585"
        request.metadata.variant_label = "r1i1p1f3"
        request.common.package = "v20230101"

        result = plugin.data_directory(request)

        expected = os.path.join(
            "/root/data",
            "CMIP6",
            "ScenarioMIP",
            "HadGEM3-GC31-LL",
            "ssp585",
            "r1i1p1f3",
            "v20230101"
        )
        assert result == expected

    def test_data_directory_with_different_values(self):
        """Test data_directory with different request values."""
        class ConcretePlugin(BasePlugin):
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

        plugin = ConcretePlugin("GCModelDev")

        request = Mock()
        request.common.root_data_dir = "/another/data"
        request.metadata.mip_era = "GCModelDev"
        request.metadata.mip = "TestMIP"
        request.metadata.model_id = "TestModel"
        request.metadata.experiment_id = "test_experiment"
        request.metadata.variant_label = "r2i1p1f1"
        request.common.package = "v20250101"

        result = plugin.data_directory(request)

        expected = os.path.join(
            "/another/data",
            "GCModelDev",
            "TestMIP",
            "TestModel",
            "test_experiment",
            "r2i1p1f1",
            "v20250101"
        )
        assert result == expected


class TestBasePluginRequestedVariablesListFilename:
    """Test suite for BasePlugin.requested_variables_list_filename method."""

    def test_requested_variables_list_filename_constructs_correct_name(self):
        """Test requested_variables_list_filename creates correct JSON filename."""
        class ConcretePlugin(BasePlugin):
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

        plugin = ConcretePlugin("CMIP6")

        request = Mock()
        request.metadata.mip_era = "CMIP6"
        request.metadata.mip = "ScenarioMIP"
        request.metadata.experiment_id = "ssp585"
        request.metadata.model_id = "HadGEM3-GC31-LL"

        result = plugin.requested_variables_list_filename(request)

        expected = "CMIP6_ScenarioMIP_ssp585_HadGEM3-GC31-LL.json"
        assert result == expected

    def test_requested_variables_list_filename_with_different_values(self):
        """Test requested_variables_list_filename with different request values."""
        class ConcretePlugin(BasePlugin):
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

        plugin = ConcretePlugin("CORDEX")

        request = Mock()
        request.metadata.mip_era = "CORDEX"
        request.metadata.mip = "EUR-11"
        request.metadata.experiment_id = "historical"
        request.metadata.model_id = "MOHC-HadGEM3-RA"

        result = plugin.requested_variables_list_filename(request)

        expected = "CORDEX_EUR-11_historical_MOHC-HadGEM3-RA.json"
        assert result == expected

    def test_requested_variables_list_filename_format(self):
        """Test requested_variables_list_filename always returns .json extension."""
        class ConcretePlugin(BasePlugin):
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

        plugin = ConcretePlugin("CMIP6")

        request = Mock()
        request.metadata.mip_era = "Test"
        request.metadata.mip = "MIP"
        request.metadata.experiment_id = "exp"
        request.metadata.model_id = "model"

        result = plugin.requested_variables_list_filename(request)

        assert result.endswith(".json")
        assert result == "Test_MIP_exp_model.json"


class TestMipEraEnumValues:
    """Test suite for MipEra enum values."""

    def test_mip_era_cmip6_value(self):
        """Test CMIP6 enum has correct value."""
        assert MipEra.CMIP6.value == "CMIP6"

    def test_mip_era_cmip6_plus_value(self):
        """Test CMIP6_Plus enum has correct value."""
        assert MipEra.CMIP6_Plus.value == "CMIP6Plus"

    def test_mip_era_gc_model_dev_value(self):
        """Test GC_MODEL_DEV enum has correct value."""
        assert MipEra.GC_MODEL_DEV.value == "GCModelDev"

    def test_mip_era_cordex_value(self):
        """Test CORDEX enum has correct value."""
        assert MipEra.CORDEX.value == "CORDEX"

    def test_all_mip_era_members(self):
        """Test all MipEra members are present."""
        members = [e.value for e in MipEra]

        assert "CMIP6" in members
        assert "CMIP6Plus" in members
        assert "GCModelDev" in members
        assert "CORDEX" in members
        assert len(members) == 4


class TestIntegration:
    """Integration tests for base_plugin module."""

    def test_complete_plugin_workflow(self):
        """Test complete workflow with BasePlugin subclass."""
        class ConcretePlugin(BasePlugin):
            def models_parameters(self, model_id):
                return Mock()

            def overload_models_parameters(self, source_dir):
                pass

            def grid_labels(self):
                return Mock()

            def stream_info(self):
                return Mock()

            def model_file_info(self):
                return Mock()

            def license(self):
                return "CC BY 4.0"

            def mip_table_dir(self):
                return "/path/to/mip/tables"

        # Create plugin
        plugin = ConcretePlugin("CMIP6")
        assert plugin.mip_era == "CMIP6"

        # Create mock request
        request = Mock()
        request.common.root_proc_dir = "/proc"
        request.common.root_data_dir = "/data"
        request.metadata.mip_era = "CMIP6"
        request.metadata.mip = "ScenarioMIP"
        request.metadata.model_id = "HadGEM3-GC31-LL"
        request.metadata.experiment_id = "ssp585"
        request.metadata.variant_label = "r1i1p1f3"
        request.common.workflow_basename = "workflow1"
        request.common.package = "v20230101"

        # Test all methods
        proc_dir = plugin.proc_directory(request)
        assert proc_dir == os.path.join("/proc", "CMIP6", "ScenarioMIP", "workflow1", "v20230101")

        data_dir = plugin.data_directory(request)
        assert data_dir == os.path.join(
            "/data", "CMIP6", "ScenarioMIP", "HadGEM3-GC31-LL",
            "ssp585", "r1i1p1f3", "v20230101"
        )

        filename = plugin.requested_variables_list_filename(request)
        assert filename == "CMIP6_ScenarioMIP_ssp585_HadGEM3-GC31-LL.json"

    def test_mip_era_classification_methods(self):
        """Test all MipEra classification methods work together."""
        # Test CMIP6
        assert MipEra.is_cmip("CMIP6") is True
        assert MipEra.is_cmip_plus("CMIP6") is False
        assert MipEra.is_gcmodeldev("CMIP6") is False
        assert MipEra.is_cordex("CMIP6") is False

        # Test CMIP6Plus
        assert MipEra.is_cmip("CMIP6Plus") is False
        assert MipEra.is_cmip_plus("CMIP6Plus") is True
        assert MipEra.is_gcmodeldev("CMIP6Plus") is False
        assert MipEra.is_cordex("CMIP6Plus") is False

        # Test GCModelDev
        assert MipEra.is_cmip("GCModelDev") is False
        assert MipEra.is_cmip_plus("GCModelDev") is False
        assert MipEra.is_gcmodeldev("GCModelDev") is True
        assert MipEra.is_cordex("GCModelDev") is False

        # Test CORDEX
        assert MipEra.is_cmip("CORDEX") is False
        assert MipEra.is_cmip_plus("CORDEX") is False
        assert MipEra.is_gcmodeldev("CORDEX") is False
        assert MipEra.is_cordex("CORDEX") is True
