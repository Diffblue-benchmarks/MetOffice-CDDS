# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the facets property in cdds.deprecated.transfer.drs module.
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


class TestFacets:
    """Test the facets property."""

    def test_facets_returns_dict(self, minimal_config_file):
        """Test that facets returns a dictionary."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj.facets
        assert isinstance(result, dict)

    def test_facets_returns_filled_facets(self, minimal_config_file):
        """Test that facets returns all filled facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets = drs_obj.facets
        assert "variable" in facets
        assert "table_id" in facets
        assert facets["variable"] == "tas"
        assert facets["table_id"] == "Amon"

    def test_facets_initially_empty_when_no_facets_filled(self, minimal_config_file):
        """Test that facets is initially empty when no facets have been filled."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        facets = drs_obj.facets
        # Facets dict is empty initially
        assert isinstance(facets, dict)
        assert len(facets) == 0

    def test_facets_is_property_not_method(self, minimal_config_file):
        """Test that facets is accessed as a property, not a method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Access without parentheses
        result = drs_obj.facets
        assert isinstance(result, dict)

        # Verify it's a property
        assert isinstance(type(drs_obj).facets, property)

    def test_facets_with_cmip6_configuration(self, cmip6_config_file):
        """Test facets with CMIP6 configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj.fill_facets_from_dict({
            "variable": "tas",
            "table_id": "Amon",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f1",
            "grid": "gn"
        })

        facets = drs_obj.facets
        assert facets["variable"] == "tas"
        assert facets["table_id"] == "Amon"
        assert facets["experiment_id"] == "historical"
        assert facets["variant_label"] == "r1i1p1f1"
        assert facets["grid"] == "gn"
        # Predefined facets
        assert facets["project"] == "CMIP6"
        assert facets["institute"] == "MOHC"

    def test_facets_reflects_changes(self, minimal_config_file):
        """Test that facets reflects changes to the DRS object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({"variable": "tas"})
        facets1 = drs_obj.facets
        assert facets1["variable"] == "tas"

        # Update facets
        drs_obj.fill_facets_from_dict({"variable": "pr", "table_id": "Amon"})
        facets2 = drs_obj.facets
        assert facets2["variable"] == "pr"
        assert facets2["table_id"] == "Amon"

    def test_facets_is_read_only_property(self, minimal_config_file):
        """Test that facets property itself cannot be assigned to."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Attempting to set the property should raise AttributeError
        with pytest.raises(AttributeError):
            drs_obj.facets = {"variable": "tas"}

    def test_facets_dict_can_be_read(self, minimal_config_file):
        """Test that values can be read from the facets dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets = drs_obj.facets
        variable = facets["variable"]
        table_id = facets["table_id"]

        assert variable == "tas"
        assert table_id == "Amon"

    def test_facets_includes_all_filled_facets(self, minimal_config_file):
        """Test that facets includes all facets that have been filled."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({
            "variable": "tas",
            "table_id": "Amon",
            "experiment_id": "historical"
        })

        facets = drs_obj.facets
        # Includes filled facets plus predefined "project"
        assert "variable" in facets
        assert "table_id" in facets
        assert "experiment_id" in facets
        assert "project" in facets
        assert facets["project"] == "TestProject"

    def test_facets_does_not_modify_object_state(self, minimal_config_file):
        """Test that accessing facets does not modify object state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        original_files = list(drs_obj.files)
        original_state = drs_obj.state

        # Access facets multiple times
        _ = drs_obj.facets
        _ = drs_obj.facets
        _ = drs_obj.facets

        assert drs_obj.files == original_files
        assert drs_obj.state == original_state

    def test_facets_returns_consistent_reference(self, minimal_config_file):
        """Test that facets returns consistent values on multiple accesses."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets1 = drs_obj.facets
        facets2 = drs_obj.facets
        facets3 = drs_obj.facets

        assert facets1 == facets2 == facets3

    def test_facets_independence_across_objects(self, minimal_config_file):
        """Test that facets are independent across different DRS objects."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})
        drs_obj2.fill_facets_from_dict({"variable": "pr", "table_id": "day"})

        facets1 = drs_obj1.facets
        facets2 = drs_obj2.facets

        assert facets1["variable"] == "tas"
        assert facets2["variable"] == "pr"
        assert facets1["table_id"] == "Amon"
        assert facets2["table_id"] == "day"

    def test_facets_after_serialization(self, minimal_config_file):
        """Test that facets works correctly after serialization/deserialization."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # Serialize and deserialize
        serialized = drs_obj.serialisable_form()
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_serialisable(serialized)

        facets = drs_obj2.facets
        assert facets["variable"] == "tas"
        assert facets["table_id"] == "Amon"

    def test_facets_with_predefined_facets_in_cmip6(self, cmip6_config_file):
        """Test facets when predefined facets are filled (CMIP6 config)."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Predefined facets are filled when fill_facets_from_dict is called
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        facets = drs_obj.facets
        # CMIP6 config has predefined facets that are in valid set
        assert "project" in facets
        assert facets["project"] == "CMIP6"
        assert "institute" in facets
        assert facets["institute"] == "MOHC"
        assert "activity_id" in facets
        assert facets["activity_id"] == "CMIP"
        assert "source_id" in facets
        assert facets["source_id"] == "HadGEM3-GC31-LL"

    def test_facets_can_iterate_over_keys(self, minimal_config_file):
        """Test that we can iterate over facets keys."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets = drs_obj.facets
        keys = list(facets.keys())

        assert "variable" in keys
        assert "table_id" in keys

    def test_facets_can_iterate_over_values(self, minimal_config_file):
        """Test that we can iterate over facets values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets = drs_obj.facets
        values = list(facets.values())

        assert "tas" in values
        assert "Amon" in values

    def test_facets_can_iterate_over_items(self, minimal_config_file):
        """Test that we can iterate over facets items."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets = drs_obj.facets
        items = list(facets.items())

        assert ("variable", "tas") in items
        assert ("table_id", "Amon") in items

    def test_facets_supports_dict_methods(self, minimal_config_file):
        """Test that facets dict supports standard dict methods."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets = drs_obj.facets

        # Test get method
        assert facets.get("variable") == "tas"
        assert facets.get("nonexistent") is None
        assert facets.get("nonexistent", "default") == "default"

        # Test 'in' operator
        assert "variable" in facets
        assert "nonexistent" not in facets

    def test_facets_with_numeric_values(self, minimal_config_file):
        """Test facets with numeric values (stored as strings)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "experiment_id": "123"})

        facets = drs_obj.facets
        assert facets["experiment_id"] == "123"
        assert isinstance(facets["experiment_id"], str)

    def test_facets_with_special_characters_in_values(self, minimal_config_file):
        """Test facets with special characters in values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "experiment_id": "hist-nat"})

        facets = drs_obj.facets
        assert facets["experiment_id"] == "hist-nat"

    def test_facets_after_adding_files(self, minimal_config_file):
        """Test that facets is unaffected by adding files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets_before = dict(drs_obj.facets)

        # Add some files
        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        facets_after = drs_obj.facets

        assert facets_before == facets_after

    def test_facets_provides_dict_interface(self, minimal_config_file):
        """Test that facets provides full dict interface."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        facets = drs_obj.facets

        # Test dict interface
        assert len(facets) >= 2  # At least variable + table_id (may include project)
        assert bool(facets) is True  # Non-empty dict is truthy
        assert str(facets)  # Should have string representation

    def test_facets_starts_empty_minimal_config(self, minimal_config_file):
        """Test facets starts empty with minimal config (no predefined facets in valid set)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        facets = drs_obj.facets

        # Minimal config has no predefined facets in valid set, so starts empty
        assert len(facets) == 0
        assert isinstance(facets, dict)

    def test_facets_with_all_cmip6_facets(self, cmip6_config_file):
        """Test facets with all CMIP6 facets filled."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj.fill_facets_from_dict({
            "variable": "tas",
            "table_id": "Amon",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f1",
            "grid": "gn",
            "sub_experiment_id": "none"
        })

        facets = drs_obj.facets

        # Check all facets are present
        assert "variable" in facets
        assert "table_id" in facets
        assert "experiment_id" in facets
        assert "variant_label" in facets
        assert "grid" in facets
        assert "sub_experiment_id" in facets
        # Predefined
        assert "project" in facets
        assert "institute" in facets
        assert "activity_id" in facets
        assert "source_id" in facets

    def test_facets_returns_internal_dict_reference(self, minimal_config_file):
        """Test that facets returns reference to internal dict (not a copy)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        facets1 = drs_obj.facets
        facets2 = drs_obj.facets

        # They should be the same object (same id)
        assert facets1 is facets2

    def test_facets_accessible_in_various_contexts(self, minimal_config_file):
        """Test that facets is accessible in various usage contexts."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # Direct access
        facets1 = drs_obj.facets

        # Access in condition
        if drs_obj.facets:
            facets2 = drs_obj.facets

        # Access in iteration
        for key in drs_obj.facets:
            pass

        # All should work and return same dict
        assert facets1 == facets2
        assert "variable" in facets1
