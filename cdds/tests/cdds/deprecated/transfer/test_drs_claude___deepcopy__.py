"""
Tests for cdds.deprecated.transfer.drs.__deepcopy__ method.

The __deepcopy__ method creates a deep copy of a DataRefSyntax object,
preserving its config, project, facets, state, and files. This is used
by Python's copy.deepcopy() function.
"""

import pytest
import copy
from cdds.deprecated.transfer import drs, config, state


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal valid config file."""
    config_file = tmp_path / "minimal_config.ini"
    config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def cmip6_config_file(tmp_path):
    """Create a CMIP6-style config file."""
    config_file = tmp_path / "cmip6_config.ini"
    config_content = """[CMIP6]
valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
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

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestDeepCopy:
    """Tests for the __deepcopy__ method."""

    def test_deepcopy_returns_drs_object(self, minimal_config_file):
        """Test deepcopy returns a DataRefSyntax object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        copied = copy.deepcopy(drs_obj)

        assert isinstance(copied, drs.DataRefSyntax)

    def test_deepcopy_creates_different_object(self, minimal_config_file):
        """Test deepcopy creates a new object (not the same reference)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        copied = copy.deepcopy(drs_obj)

        assert copied is not drs_obj

    def test_deepcopy_preserves_config(self, minimal_config_file):
        """Test deepcopy preserves the config reference."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        copied = copy.deepcopy(drs_obj)

        # Config should be the same reference (shallow copy)
        assert copied._cfg is drs_obj._cfg

    def test_deepcopy_preserves_project(self, minimal_config_file):
        """Test deepcopy preserves the project name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        copied = copy.deepcopy(drs_obj)

        assert copied._project == drs_obj._project
        assert copied._project == "TestProject"

    def test_deepcopy_copies_facets(self, minimal_config_file):
        """Test deepcopy copies facets dictionary."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        copied = copy.deepcopy(drs_obj)

        # Facets should have same content
        assert copied.facets == drs_obj.facets
        # But be different objects
        assert copied._facets is not drs_obj._facets

    def test_deepcopy_with_empty_facets(self, minimal_config_file):
        """Test deepcopy works with minimal facets.

        Note: deepcopy calls fill_facets_from_dict which initializes facets
        and adds predefined facets from config, even if original has none.
        """
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        # Clear facets after init
        drs_obj._facets = {}

        copied = copy.deepcopy(drs_obj)

        # Copied object will have predefined facets from config
        # because __deepcopy__ calls fill_facets_from_dict
        assert "project" in copied.facets
        assert copied.facets["project"] == "TestProject"

    def test_deepcopy_with_complex_facets(self, cmip6_config_file):
        """Test deepcopy with complex CMIP6 facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")
        facets = {
            "project": "CMIP6",
            "institute": "MOHC",
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon",
            "grid": "gn",
            "variable": "tas"
        }
        drs_obj.fill_facets_from_dict(facets)

        copied = copy.deepcopy(drs_obj)

        assert copied.facets == drs_obj.facets
        # Verify all facets are present
        for key, value in facets.items():
            assert copied.facets[key] == value

    def test_deepcopy_modifying_copy_doesnt_affect_original_facets(self, minimal_config_file):
        """Test modifying copied object's facets doesn't affect original."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        copied = copy.deepcopy(drs_obj)
        copied.fill_facets_from_dict({"variable": "pr"}, update=True)

        # Original should be unchanged
        assert drs_obj.facets["variable"] == "tas"
        # Copy should be modified
        assert copied.facets["variable"] == "pr"

    def test_deepcopy_with_no_state(self, minimal_config_file):
        """Test deepcopy works when state is None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        copied = copy.deepcopy(drs_obj)

        assert copied.state is None
        assert drs_obj.state is None

    def test_deepcopy_copies_state(self, minimal_config_file):
        """Test deepcopy creates a new state object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._state = state.make_state("available")

        copied = copy.deepcopy(drs_obj)

        # State should have same name
        assert copied.state.name() == drs_obj.state.name()
        assert copied.state.name() == "available"
        # But be different objects
        assert copied._state is not drs_obj._state

    def test_deepcopy_with_different_states(self, minimal_config_file):
        """Test deepcopy with different state values."""
        cfg = config.Config(minimal_config_file)

        for state_name in ["available", "embargoed", "withdrawn", "superseded"]:
            drs_obj = drs.DataRefSyntax(cfg, "TestProject")
            drs_obj._state = state.make_state(state_name)

            copied = copy.deepcopy(drs_obj)

            assert copied.state.name() == state_name
            assert copied._state is not drs_obj._state

    def test_deepcopy_modifying_copy_state_doesnt_affect_original(self, minimal_config_file):
        """Test modifying copied object's state doesn't affect original."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._state = state.make_state("available")

        copied = copy.deepcopy(drs_obj)
        copied._state = state.make_state("withdrawn")

        # Original should be unchanged
        assert drs_obj.state.name() == "available"
        # Copy should be modified
        assert copied.state.name() == "withdrawn"

    def test_deepcopy_copies_files_list(self, minimal_config_file):
        """Test deepcopy creates a new files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._files = ["file1.nc", "file2.nc", "file3.nc"]

        copied = copy.deepcopy(drs_obj)

        # Files should have same content
        assert copied.files == drs_obj.files
        # But be different list objects
        assert copied._files is not drs_obj._files

    def test_deepcopy_with_empty_files(self, minimal_config_file):
        """Test deepcopy works with empty files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        copied = copy.deepcopy(drs_obj)

        assert copied.files == []
        assert drs_obj.files == []
        # Should be different list objects
        assert copied._files is not drs_obj._files

    def test_deepcopy_modifying_copy_files_doesnt_affect_original(self, minimal_config_file):
        """Test modifying copied object's files doesn't affect original."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._files = ["file1.nc", "file2.nc"]

        copied = copy.deepcopy(drs_obj)
        copied._files.append("file3.nc")

        # Original should be unchanged
        assert len(drs_obj.files) == 2
        assert "file3.nc" not in drs_obj.files
        # Copy should be modified
        assert len(copied.files) == 3
        assert "file3.nc" in copied.files

    def test_deepcopy_complete_object(self, cmip6_config_file):
        """Test deepcopy with a fully populated object."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Populate all attributes
        facets = {
            "project": "CMIP6",
            "institute": "MOHC",
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon",
            "grid": "gn",
            "variable": "tas"
        }
        drs_obj.fill_facets_from_dict(facets)
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["tas_Amon_HadGEM3_r1i1p1.nc"]

        copied = copy.deepcopy(drs_obj)

        # Verify all attributes copied correctly
        assert copied.facets == drs_obj.facets
        assert copied.state.name() == drs_obj.state.name()
        assert copied.files == drs_obj.files
        assert copied._project == drs_obj._project
        # Verify independence
        assert copied._facets is not drs_obj._facets
        assert copied._state is not drs_obj._state
        assert copied._files is not drs_obj._files

    def test_deepcopy_equality_check(self, minimal_config_file):
        """Test deepcopy creates an equal object according to __eq__."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["file1.nc"]

        copied = copy.deepcopy(drs_obj)

        # Should be equal according to __eq__
        assert copied == drs_obj

    def test_deepcopy_multiple_times(self, minimal_config_file):
        """Test deepcopy can be called multiple times."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        copied1 = copy.deepcopy(drs_obj)
        copied2 = copy.deepcopy(drs_obj)
        copied3 = copy.deepcopy(copied1)

        # All should be equal
        assert copied1 == drs_obj
        assert copied2 == drs_obj
        assert copied3 == drs_obj
        # But all different objects
        assert copied1 is not drs_obj
        assert copied2 is not drs_obj
        assert copied3 is not drs_obj
        assert copied1 is not copied2
        assert copied1 is not copied3

    def test_deepcopy_preserves_project_config(self, minimal_config_file):
        """Test deepcopy preserves project_config attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        copied = copy.deepcopy(drs_obj)

        # project_config should be equal
        assert copied._project_config == drs_obj._project_config

    def test_deepcopy_independent_modifications(self, minimal_config_file):
        """Test original and copy can be modified independently."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["file1.nc"]

        copied = copy.deepcopy(drs_obj)

        # Modify original
        drs_obj.fill_facets_from_dict({"variable": "pr"}, update=True)
        drs_obj._state = state.make_state("withdrawn")
        drs_obj._files.append("file2.nc")

        # Copy should be unchanged
        assert copied.facets["variable"] == "tas"
        assert copied.state.name() == "available"
        assert copied.files == ["file1.nc"]

        # Original should be modified
        assert drs_obj.facets["variable"] == "pr"
        assert drs_obj.state.name() == "withdrawn"
        assert drs_obj.files == ["file1.nc", "file2.nc"]

    def test_deepcopy_with_memo_parameter(self, minimal_config_file):
        """Test deepcopy works with the memo parameter."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # deepcopy uses memo to track copied objects
        memo = {}
        copied = copy.deepcopy(drs_obj, memo)

        assert isinstance(copied, drs.DataRefSyntax)
        assert copied is not drs_obj

    def test_deepcopy_nested_structures(self, minimal_config_file):
        """Test deepcopy handles nested structures correctly."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Create a list containing the drs object
        container = [drs_obj, {"nested": drs_obj}]

        copied_container = copy.deepcopy(container)

        # Verify copies are independent
        assert copied_container[0] is not container[0]
        assert copied_container[1]["nested"] is not container[1]["nested"]
        # But within the copy, should reference same object
        assert copied_container[0] is copied_container[1]["nested"]

    def test_deepcopy_facets_with_special_values(self, minimal_config_file):
        """Test deepcopy handles facets with special string values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({
            "project": "TestProject",
            "variable": "tas-with-dashes"
        })

        copied = copy.deepcopy(drs_obj)

        assert copied.facets["variable"] == "tas-with-dashes"
        assert copied.facets == drs_obj.facets

    def test_deepcopy_preserves_handlers(self, minimal_config_file):
        """Test deepcopy preserves handlers attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        copied = copy.deepcopy(drs_obj)

        # handlers should be equal
        assert copied._handlers == drs_obj._handlers

    def test_deepcopy_files_with_paths(self, minimal_config_file):
        """Test deepcopy handles files list with full paths."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._files = [
            "/tmp/test/data1.nc",
            "/tmp/test/data2.nc",
            "relative/path/data3.nc"
        ]

        copied = copy.deepcopy(drs_obj)

        assert copied.files == drs_obj.files
        assert copied._files is not drs_obj._files
        # Verify strings are preserved
        assert copied.files[0] == "/tmp/test/data1.nc"
        assert copied.files[2] == "relative/path/data3.nc"

    def test_deepcopy_consistent_across_calls(self, minimal_config_file):
        """Test deepcopy produces consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        copied1 = copy.deepcopy(drs_obj)
        copied2 = copy.deepcopy(drs_obj)

        # Both copies should be equal to original
        assert copied1 == drs_obj
        assert copied2 == drs_obj
        # And to each other
        assert copied1 == copied2

    def test_deepcopy_minimal_object(self, minimal_config_file):
        """Test deepcopy of a minimal object with no facets.

        Note: Original object has empty facets after init, but copied object
        will have predefined facets because __deepcopy__ calls fill_facets_from_dict
        which initializes and fills predefined facets from config.
        """
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        # Don't add any facets - object has empty facets after init

        copied = copy.deepcopy(drs_obj)

        # Should have same basic attributes
        assert copied._project == "TestProject"
        assert copied.state is None
        assert copied.files == []
        # Original has empty facets
        assert drs_obj.facets == {}
        # Copied object has predefined facets from config
        assert "project" in copied.facets
        assert copied.facets["project"] == "TestProject"
        # They won't be equal because facets differ
        assert copied != drs_obj
