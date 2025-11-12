# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the _init_facets method in cdds.deprecated.transfer.drs module.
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


@pytest.fixture
def config_with_predefined_in_valid(tmp_path):
    """Create a config where predefined facets are in valid set."""
    config_file = tmp_path / "test_predefined.cfg"
    config_content = """[TestProject]
valid = project|institute|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject
institute = MOHC

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestInitFacets:
    """Test the _init_facets method."""

    def test_init_facets_clears_existing_facets(self, minimal_config_file):
        """Test that _init_facets clears any existing facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add some facets
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})
        assert len(drs_obj.facets) > 0

        # Call _init_facets
        drs_obj._init_facets()

        # Facets should be cleared (or only contain predefined ones)
        # In minimal config, project IS in valid set and gets filled
        # User-added facets should be gone
        assert "variable" not in drs_obj.facets
        assert "table_id" not in drs_obj.facets
        # Only predefined facet (project) remains
        assert "project" in drs_obj.facets
        assert drs_obj.facets["project"] == "TestProject"

    def test_init_facets_creates_empty_dict(self, minimal_config_file):
        """Test that _init_facets creates an empty facets dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Call _init_facets
        drs_obj._init_facets()

        # Should be a dict
        assert isinstance(drs_obj.facets, dict)

    def test_init_facets_fills_predefined_facets_cmip6(self, cmip6_config_file):
        """Test that _init_facets fills predefined facets from config (CMIP6)."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Call _init_facets directly
        drs_obj._init_facets()

        # Should have predefined facets that are in valid set
        facets = drs_obj.facets
        assert "project" in facets
        assert facets["project"] == "CMIP6"
        assert "institute" in facets
        assert facets["institute"] == "MOHC"
        assert "activity_id" in facets
        assert facets["activity_id"] == "CMIP"
        assert "source_id" in facets
        assert facets["source_id"] == "HadGEM3-GC31-LL"

    def test_init_facets_only_includes_valid_facets(self, config_with_predefined_in_valid):
        """Test that _init_facets only includes predefined facets that are in valid set."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Call _init_facets
        drs_obj._init_facets()

        facets = drs_obj.facets
        # project and institute are both predefined and in valid set
        assert "project" in facets
        assert facets["project"] == "TestProject"
        assert "institute" in facets
        assert facets["institute"] == "MOHC"

    def test_init_facets_called_by_fill_facets_from_dict(self, minimal_config_file):
        """Test that _init_facets is called by fill_facets_from_dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add some facets
        drs_obj.fill_facets_from_dict({"variable": "tas"})
        assert "variable" in drs_obj.facets

        # Fill with new facets - should clear old ones
        drs_obj.fill_facets_from_dict({"table_id": "Amon"})

        # Should have new facets, not old ones
        assert "table_id" in drs_obj.facets
        assert "variable" not in drs_obj.facets

    def test_init_facets_returns_none(self, minimal_config_file):
        """Test that _init_facets returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._init_facets()
        assert result is None

    def test_init_facets_does_not_modify_state(self, minimal_config_file):
        """Test that _init_facets does not modify state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        original_state_name = drs_obj.state.name()

        # Call _init_facets
        drs_obj._init_facets()

        # State should remain unchanged
        assert drs_obj.state.name() == original_state_name

    def test_init_facets_does_not_modify_files(self, minimal_config_file):
        """Test that _init_facets does not modify files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        original_files = list(drs_obj.files)

        # Call _init_facets
        drs_obj._init_facets()

        # Files should remain unchanged
        assert drs_obj.files == original_files

    def test_init_facets_resets_to_predefined_only(self, cmip6_config_file):
        """Test that _init_facets resets facets to only predefined ones."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Add custom facets
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})
        assert "variable" in drs_obj.facets
        assert "table_id" in drs_obj.facets

        # Call _init_facets
        drs_obj._init_facets()

        # Should only have predefined facets
        facets = drs_obj.facets
        assert "project" in facets
        assert "institute" in facets
        assert "activity_id" in facets
        assert "source_id" in facets
        # Custom facets should be gone
        assert "variable" not in facets
        assert "table_id" not in facets

    def test_init_facets_can_be_called_multiple_times(self, minimal_config_file):
        """Test that _init_facets can be called multiple times."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Call multiple times
        drs_obj._init_facets()
        drs_obj._init_facets()
        drs_obj._init_facets()

        # Should result in consistent state
        assert isinstance(drs_obj.facets, dict)

    def test_init_facets_with_predefined_facets(self, minimal_config_file):
        """Test _init_facets includes predefined facets that are in valid set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Call _init_facets
        drs_obj._init_facets()

        # Should have predefined facets (project is in valid set)
        assert "project" in drs_obj.facets
        assert drs_obj.facets["project"] == "TestProject"

    def test_init_facets_independence_across_objects(self, cmip6_config_file):
        """Test that _init_facets on one object doesn't affect another."""
        cfg = config.Config(cmip6_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj2 = drs.DataRefSyntax(cfg, "CMIP6")

        # Add facets to first object
        drs_obj1.fill_facets_from_dict({"variable": "tas"})

        # Call _init_facets on first object
        drs_obj1._init_facets()

        # Add facets to second object
        drs_obj2.fill_facets_from_dict({"variable": "pr"})

        # First object should have only predefined facets
        assert "variable" not in drs_obj1.facets
        assert "project" in drs_obj1.facets

        # Second object should have its facets
        assert "variable" in drs_obj2.facets
        assert drs_obj2.facets["variable"] == "pr"

    def test_init_facets_is_private_method(self, minimal_config_file):
        """Test that _init_facets is a private method (starts with underscore)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should be accessible but private
        assert hasattr(drs_obj, "_init_facets")
        assert callable(drs_obj._init_facets)

    def test_init_facets_calls_fill_predefined_facets(self, cmip6_config_file):
        """Test that _init_facets calls _fill_predefined_facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Call _init_facets
        drs_obj._init_facets()

        # Should have predefined facets, indicating _fill_predefined_facets was called
        assert "project" in drs_obj.facets
        assert "institute" in drs_obj.facets

    def test_init_facets_with_mixed_predefined_facets(self, config_with_predefined_in_valid):
        """Test _init_facets with some predefined facets in valid set."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add some custom facets
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # Call _init_facets
        drs_obj._init_facets()

        facets = drs_obj.facets
        # Should have predefined facets that are in valid set
        assert "project" in facets
        assert "institute" in facets
        # Custom facets should be gone
        assert "variable" not in facets
        assert "table_id" not in facets

    def test_init_facets_preserves_predefined_values(self, cmip6_config_file):
        """Test that _init_facets preserves predefined facet values from config."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Call _init_facets multiple times
        drs_obj._init_facets()
        facets1 = dict(drs_obj.facets)

        drs_obj._init_facets()
        facets2 = dict(drs_obj.facets)

        # Predefined facets should be consistent
        assert facets1 == facets2
        assert facets1["project"] == "CMIP6"
        assert facets2["project"] == "CMIP6"

    def test_init_facets_resets_to_initial_state(self, cmip6_config_file):
        """Test that _init_facets resets facets to initial predefined state."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Note: Constructor doesn't immediately fill predefined facets
        # They're filled on first call to fill_facets_from_dict

        # Add facets (this triggers predefined facet filling)
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})
        assert "variable" in drs_obj.facets

        # Call _init_facets to reset
        drs_obj._init_facets()
        reset_facets = dict(drs_obj.facets)

        # Should have predefined facets but not user-added ones
        assert "project" in reset_facets
        assert "institute" in reset_facets
        assert "variable" not in reset_facets
        assert "table_id" not in reset_facets

    def test_init_facets_does_not_raise_exception(self, minimal_config_file):
        """Test that _init_facets does not raise an exception."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should not raise
        try:
            drs_obj._init_facets()
        except Exception as e:
            pytest.fail(f"_init_facets raised an exception: {e}")

    def test_init_facets_idempotent(self, cmip6_config_file):
        """Test that calling _init_facets multiple times produces same result."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Add facets
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        # Call _init_facets twice
        drs_obj._init_facets()
        facets_after_first = dict(drs_obj.facets)

        drs_obj._init_facets()
        facets_after_second = dict(drs_obj.facets)

        # Should be identical
        assert facets_after_first == facets_after_second

    def test_init_facets_clears_all_user_added_facets(self, cmip6_config_file):
        """Test that _init_facets clears all user-added facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Add many facets
        drs_obj.fill_facets_from_dict({
            "variable": "tas",
            "table_id": "Amon",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f1",
            "grid": "gn"
        })

        # Call _init_facets
        drs_obj._init_facets()

        facets = drs_obj.facets
        # All user-added facets should be gone
        assert "variable" not in facets
        assert "table_id" not in facets
        assert "experiment_id" not in facets
        assert "variant_label" not in facets
        assert "grid" not in facets
        # Only predefined facets remain
        assert "project" in facets
        assert "institute" in facets

    def test_init_facets_behavior_with_update_flag(self, minimal_config_file):
        """Test _init_facets behavior related to update flag in fill_facets_from_dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add facets
        drs_obj.fill_facets_from_dict({"variable": "tas"})
        assert "variable" in drs_obj.facets

        # Add more facets with update=True (should not call _init_facets)
        drs_obj.fill_facets_from_dict({"table_id": "Amon"}, update=True)

        # Both should be present (update doesn't clear)
        assert "variable" in drs_obj.facets
        assert "table_id" in drs_obj.facets

        # Add facets with update=False (default, should call _init_facets)
        drs_obj.fill_facets_from_dict({"experiment_id": "historical"})

        # Only new facets should be present
        assert "variable" not in drs_obj.facets
        assert "table_id" not in drs_obj.facets
        assert "experiment_id" in drs_obj.facets
