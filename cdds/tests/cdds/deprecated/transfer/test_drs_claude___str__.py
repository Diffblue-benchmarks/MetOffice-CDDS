"""
Tests for cdds.deprecated.transfer.drs.__str__ method.

The __str__ method returns a string representation of the DataRefSyntax object
showing its facets, state, and files in the format:
"facets: {facets_dict}, state: {state_obj}, files: {files_list}"
"""

import pytest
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


class TestStr:
    """Tests for the __str__ method."""

    def test_str_returns_string(self, minimal_config_file):
        """Test __str__ returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = str(drs_obj)

        assert isinstance(result, str)

    def test_str_contains_facets_keyword(self, minimal_config_file):
        """Test __str__ output contains 'facets:' keyword."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = str(drs_obj)

        assert "facets:" in result

    def test_str_contains_state_keyword(self, minimal_config_file):
        """Test __str__ output contains 'state:' keyword."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = str(drs_obj)

        assert "state:" in result

    def test_str_contains_files_keyword(self, minimal_config_file):
        """Test __str__ output contains 'files:' keyword."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = str(drs_obj)

        assert "files:" in result

    def test_str_empty_object(self, minimal_config_file):
        """Test __str__ with empty object (no facets, state, or files)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = str(drs_obj)

        # Should show empty dict, None state, empty list
        assert "facets: {}" in result
        assert "state: None" in result
        assert "files: []" in result

    def test_str_with_facets(self, minimal_config_file):
        """Test __str__ shows facets dictionary."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        result = str(drs_obj)

        # Should contain facets information
        assert "facets:" in result
        assert "project" in result or "TestProject" in result
        assert "variable" in result or "tas" in result

    def test_str_with_state(self, minimal_config_file):
        """Test __str__ shows state object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._state = state.make_state("available")

        result = str(drs_obj)

        # Should contain state information
        assert "state:" in result
        # State object's string representation will be shown
        assert "available" in result.lower() or "Available" in result

    def test_str_with_files(self, minimal_config_file):
        """Test __str__ shows files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._files = ["file1.nc", "file2.nc"]

        result = str(drs_obj)

        # Should contain files information
        assert "files:" in result
        assert "file1.nc" in result
        assert "file2.nc" in result

    def test_str_complete_object(self, minimal_config_file):
        """Test __str__ with all attributes populated."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["file1.nc"]

        result = str(drs_obj)

        # Should contain all three components
        assert "facets:" in result
        assert "state:" in result
        assert "files:" in result
        # Verify content appears
        assert "variable" in result or "tas" in result
        assert "file1.nc" in result

    def test_str_format_structure(self, minimal_config_file):
        """Test __str__ follows the expected format structure."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = str(drs_obj)

        # Format should be: "facets: ..., state: ..., files: ..."
        # Check order and commas
        facets_idx = result.find("facets:")
        state_idx = result.find("state:")
        files_idx = result.find("files:")

        assert facets_idx < state_idx < files_idx
        # Should have commas between components
        assert result[facets_idx:state_idx].count(",") >= 1
        assert result[state_idx:files_idx].count(",") >= 1

    def test_str_with_complex_facets(self, cmip6_config_file):
        """Test __str__ with complex CMIP6 facets."""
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

        result = str(drs_obj)

        # Should contain facets keyword
        assert "facets:" in result
        # Should contain some facet data
        assert "CMIP6" in result or "HadGEM3" in result or "historical" in result

    def test_str_with_multiple_files(self, minimal_config_file):
        """Test __str__ with multiple files in list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._files = ["file1.nc", "file2.nc", "file3.nc", "file4.nc"]

        result = str(drs_obj)

        # Should show all files
        assert "file1.nc" in result
        assert "file2.nc" in result
        assert "file3.nc" in result
        assert "file4.nc" in result

    def test_str_with_different_states(self, minimal_config_file):
        """Test __str__ with different state values."""
        cfg = config.Config(minimal_config_file)

        for state_name in ["available", "embargoed", "withdrawn", "superseded"]:
            drs_obj = drs.DataRefSyntax(cfg, "TestProject")
            drs_obj._state = state.make_state(state_name)

            result = str(drs_obj)

            # Should contain state keyword
            assert "state:" in result
            # Should show the state (representation may vary)
            assert state_name.lower() in result.lower() or state_name.capitalize() in result

    def test_str_uses_private_attributes(self, minimal_config_file):
        """Test __str__ uses private attributes (_facets, _state, _files)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Directly set private attributes
        drs_obj._facets = {"key": "value"}
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["test.nc"]

        result = str(drs_obj)

        # Should reflect the private attribute values
        assert "key" in result or "value" in result
        assert "test.nc" in result

    def test_str_consistent_results(self, minimal_config_file):
        """Test __str__ returns consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        result1 = str(drs_obj)
        result2 = str(drs_obj)

        assert result1 == result2

    def test_str_changes_after_modification(self, minimal_config_file):
        """Test __str__ output changes after modifying object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result_before = str(drs_obj)

        # Modify object
        drs_obj._files.append("new_file.nc")

        result_after = str(drs_obj)

        assert result_before != result_after
        assert "new_file.nc" in result_after
        assert "new_file.nc" not in result_before

    def test_str_with_special_characters_in_facets(self, minimal_config_file):
        """Test __str__ handles special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas-with-dashes"})

        result = str(drs_obj)

        # Should contain the special characters
        assert "tas-with-dashes" in result or "tas" in result

    def test_str_with_paths_in_files(self, minimal_config_file):
        """Test __str__ with full paths in files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._files = ["/tmp/test/data1.nc", "/tmp/test/data2.nc"]

        result = str(drs_obj)

        # Should show the full paths
        assert "/tmp/test/data1.nc" in result
        assert "/tmp/test/data2.nc" in result

    def test_str_callable_via_str_function(self, minimal_config_file):
        """Test __str__ is called by str() function."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        # Both should produce same result
        result1 = str(drs_obj)
        result2 = drs_obj.__str__()

        assert result1 == result2

    def test_str_not_same_as_repr(self, minimal_config_file):
        """Test __str__ output is for human-readable display."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        str_result = str(drs_obj)
        repr_result = repr(drs_obj)

        # __str__ should be human-readable format
        assert "facets:" in str_result
        # __repr__ (default) will show object memory address
        assert str_result != repr_result

    def test_str_with_empty_facets_dict(self, minimal_config_file):
        """Test __str__ explicitly shows empty facets dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = str(drs_obj)

        # Should explicitly show empty dict
        assert "{}" in result

    def test_str_with_none_state(self, minimal_config_file):
        """Test __str__ explicitly shows None for state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        # State is None by default

        result = str(drs_obj)

        # Should explicitly show None
        assert "None" in result

    def test_str_with_empty_files_list(self, minimal_config_file):
        """Test __str__ explicitly shows empty files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        # Files is empty list by default

        result = str(drs_obj)

        # Should explicitly show empty list
        assert "[]" in result

    def test_str_output_includes_all_facets(self, minimal_config_file):
        """Test __str__ includes all facets in the dictionary."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        result = str(drs_obj)

        # The entire facets dict should be in the string
        # Both keys and values should appear
        assert ("project" in result or "TestProject" in result)
        assert ("variable" in result or "tas" in result)

    def test_str_output_format_matches_specification(self, minimal_config_file):
        """Test __str__ output matches the format: 'facets: %s, state: %s, files: %s'."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["file1.nc"]

        result = str(drs_obj)

        # Should match pattern: "facets: ..., state: ..., files: ..."
        # Count commas and keywords
        assert result.count("facets:") == 1
        assert result.count("state:") == 1
        assert result.count("files:") == 1
        # Should have 2 commas separating the three components
        assert result.count(",") >= 2

    def test_str_different_objects_different_strings(self, minimal_config_file):
        """Test different objects produce different string representations."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})

        result1 = str(drs_obj1)
        result2 = str(drs_obj2)

        assert result1 != result2
        assert "tas" in result1
        assert "pr" in result2

    def test_str_same_objects_same_strings(self, minimal_config_file):
        """Test identical objects produce identical string representations."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        result1 = str(drs_obj1)
        result2 = str(drs_obj2)

        assert result1 == result2

    def test_str_useful_for_debugging(self, minimal_config_file):
        """Test __str__ provides useful debugging information."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["file1.nc"]

        result = str(drs_obj)

        # Should show the key information about the object's state
        # Good for debugging - all major attributes visible
        assert "facets:" in result
        assert "state:" in result
        assert "files:" in result
        # And actual data is visible
        assert len(result) > 50  # Not just empty placeholders

    def test_str_can_be_printed(self, minimal_config_file):
        """Test __str__ output is suitable for printing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        # Should not raise exception when printing
        result = str(drs_obj)
        assert result is not None
        assert len(result) > 0

    def test_str_with_numeric_looking_values(self, minimal_config_file):
        """Test __str__ handles numeric-looking string values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj._files = ["file123.nc", "456.nc"]

        result = str(drs_obj)

        assert "file123.nc" in result
        assert "456.nc" in result
