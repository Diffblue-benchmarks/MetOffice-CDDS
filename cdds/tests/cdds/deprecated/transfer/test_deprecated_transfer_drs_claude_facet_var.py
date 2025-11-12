# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the facet_var property in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal configuration file for testing."""
    config_file = tmp_path / "test_minimal.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def cmip6_config_file(tmp_path):
    """Create a CMIP6-style configuration file for testing."""
    config_file = tmp_path / "test_cmip6.cfg"
    config_content = """[CMIP6]
valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label|sub_experiment_id
atomic = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
name = variable|table_id|source_id|experiment_id|variant_label|grid
dataset_id = project|institute|source_id|experiment_id|table_id|variant_label
mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
pattern = variable|table_id
local = activity_id|source_id|experiment_id|variant_label
sublocal = table_id

activity_id = CMIP
institute = MOHC
project = CMIP6
source_id = HadGEM3-GC31-LL

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/cmip6
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestFacetVar:
    """Test the facet_var property."""

    def test_facet_var_returns_variable_value(self, minimal_config_file):
        """Test that facet_var returns the value of the variable facet."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        assert drs_obj.facet_var == "tas"

    def test_facet_var_with_different_variable(self, minimal_config_file):
        """Test facet_var with different variable names."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({"variable": "pr"})
        assert drs_obj.facet_var == "pr"

        drs_obj.fill_facets_from_dict({"variable": "huss"})
        assert drs_obj.facet_var == "huss"

    def test_facet_var_raises_key_error_when_not_set(self, minimal_config_file):
        """Test that facet_var raises KeyError when variable is not set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Variable not set yet
        with pytest.raises(KeyError):
            _ = drs_obj.facet_var

    def test_facet_var_is_property_not_method(self, minimal_config_file):
        """Test that facet_var is accessed as a property, not a method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        # Access without parentheses
        result = drs_obj.facet_var
        assert result == "tas"

        # Verify it's a property
        assert isinstance(type(drs_obj).facet_var, property)

    def test_facet_var_with_cmip6_variable(self, cmip6_config_file):
        """Test facet_var with CMIP6 configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj.fill_facets_from_dict({
            "variable": "tas",
            "table_id": "Amon",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f1"
        })

        assert drs_obj.facet_var == "tas"

    def test_facet_var_returns_string(self, minimal_config_file):
        """Test that facet_var returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        result = drs_obj.facet_var
        assert isinstance(result, str)

    def test_facet_var_with_numeric_variable_name(self, minimal_config_file):
        """Test facet_var with numeric characters in variable name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "var2d"})

        assert drs_obj.facet_var == "var2d"

    def test_facet_var_with_underscore_variable_name(self, minimal_config_file):
        """Test facet_var with underscores in variable name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "sea_ice_thickness"})

        assert drs_obj.facet_var == "sea_ice_thickness"

    def test_facet_var_changes_when_facets_updated(self, minimal_config_file):
        """Test that facet_var reflects changes to the variable facet."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({"variable": "tas"})
        assert drs_obj.facet_var == "tas"

        # Update the variable
        drs_obj.fill_facets_from_dict({"variable": "pr"})
        assert drs_obj.facet_var == "pr"

    def test_facet_var_is_read_only(self, minimal_config_file):
        """Test that facet_var is read-only (cannot be assigned to)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        # Attempting to set the property should raise AttributeError
        with pytest.raises(AttributeError):
            drs_obj.facet_var = "pr"

    def test_facet_var_with_multiple_facets(self, minimal_config_file):
        """Test facet_var when multiple facets are set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({
            "variable": "tas",
            "table_id": "Amon",
            "experiment_id": "historical"
        })

        # facet_var should only return the variable facet
        assert drs_obj.facet_var == "tas"

    def test_facet_var_after_serialization(self, minimal_config_file):
        """Test that facet_var works after serialization/deserialization."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # Serialize and deserialize
        serialized = drs_obj.serialisable_form()
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_serialisable(serialized)

        assert drs_obj2.facet_var == "tas"

    def test_facet_var_with_common_climate_variables(self, minimal_config_file):
        """Test facet_var with common climate variable names."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        common_vars = ["tas", "pr", "psl", "tos", "ua", "va", "ta", "hus", "zg", "uas", "vas"]

        for var in common_vars:
            drs_obj.fill_facets_from_dict({"variable": var})
            assert drs_obj.facet_var == var

    def test_facet_var_consistent_with_facets_dict(self, minimal_config_file):
        """Test that facet_var is consistent with the facets dictionary."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # facet_var should return the same value as facets["variable"]
        assert drs_obj.facet_var == drs_obj.facets["variable"]

    def test_facet_var_does_not_modify_object_state(self, minimal_config_file):
        """Test that accessing facet_var does not modify object state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        original_facets = drs_obj.facets.copy()
        original_files = list(drs_obj.files)
        original_state = drs_obj.state

        # Access facet_var multiple times
        _ = drs_obj.facet_var
        _ = drs_obj.facet_var
        _ = drs_obj.facet_var

        assert drs_obj.facets == original_facets
        assert drs_obj.files == original_files
        assert drs_obj.state == original_state

    def test_facet_var_returns_same_reference(self, minimal_config_file):
        """Test that facet_var returns consistent value on multiple accesses."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        result1 = drs_obj.facet_var
        result2 = drs_obj.facet_var
        result3 = drs_obj.facet_var

        assert result1 == result2 == result3 == "tas"

    def test_facet_var_independence_across_objects(self, minimal_config_file):
        """Test that facet_var is independent across different DRS objects."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"variable": "tas"})
        drs_obj2.fill_facets_from_dict({"variable": "pr"})

        assert drs_obj1.facet_var == "tas"
        assert drs_obj2.facet_var == "pr"
        assert drs_obj1.facet_var != drs_obj2.facet_var

    def test_facet_var_with_empty_string_variable(self, minimal_config_file):
        """Test facet_var with empty string as variable value."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": ""})

        # Should return empty string, not raise error
        assert drs_obj.facet_var == ""

    def test_facet_var_with_long_variable_name(self, minimal_config_file):
        """Test facet_var with long variable name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        long_var = "very_long_variable_name_with_many_underscores_and_descriptive_text"
        drs_obj.fill_facets_from_dict({"variable": long_var})

        assert drs_obj.facet_var == long_var

    def test_facet_var_with_special_characters(self, minimal_config_file):
        """Test facet_var with special characters in variable name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "var-name.v2"})

        assert drs_obj.facet_var == "var-name.v2"

    def test_facet_var_with_uppercase_variable(self, minimal_config_file):
        """Test facet_var with uppercase variable name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "TAS"})

        assert drs_obj.facet_var == "TAS"

    def test_facet_var_with_mixed_case_variable(self, minimal_config_file):
        """Test facet_var with mixed case variable name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "TempAtSurface"})

        assert drs_obj.facet_var == "TempAtSurface"

    def test_facet_var_after_adding_files(self, minimal_config_file):
        """Test that facet_var is unaffected by adding files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        assert drs_obj.facet_var == "tas"

        # Add some files
        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        # facet_var should still return the same value
        assert drs_obj.facet_var == "tas"

    def test_facet_var_provides_direct_access_to_variable(self, minimal_config_file):
        """Test that facet_var provides convenient access to variable facet."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # These two should be equivalent
        via_property = drs_obj.facet_var
        via_dict = drs_obj.facets["variable"]

        assert via_property == via_dict == "tas"
