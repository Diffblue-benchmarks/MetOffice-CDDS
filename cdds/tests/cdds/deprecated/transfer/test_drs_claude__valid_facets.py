# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._valid_facets method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal valid configuration file for testing."""
    config_file = tmp_path / "test_minimal.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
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
    """Create a CMIP6-style configuration file."""
    config_file = tmp_path / "test_cmip6.cfg"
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


class TestValidFacets:
    """Tests for DataRefSyntax._valid_facets method."""

    def test_valid_facets_returns_set(self, minimal_config_file):
        """Test that _valid_facets returns a set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        assert isinstance(result, set)

    def test_valid_facets_returns_correct_facets(self, minimal_config_file):
        """Test that _valid_facets returns the correct set of facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        # valid = project|variable|table_id
        assert result == {"project", "variable", "table_id"}

    def test_valid_facets_all_facets_present(self, minimal_config_file):
        """Test that all individual facets are in the returned set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        assert "project" in result
        assert "variable" in result
        assert "table_id" in result

    def test_valid_facets_correct_count(self, minimal_config_file):
        """Test that _valid_facets returns the correct number of facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        # valid = project|variable|table_id (3 facets)
        assert len(result) == 3

    def test_valid_facets_cmip6_many_facets(self, cmip6_config_file):
        """Test _valid_facets with CMIP6-style configuration with many facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._valid_facets()

        # valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
        assert len(result) == 9
        assert "activity_id" in result
        assert "experiment_id" in result
        assert "grid" in result
        assert "institute" in result
        assert "project" in result
        assert "source_id" in result
        assert "table_id" in result
        assert "variable" in result
        assert "variant_label" in result

    def test_valid_facets_cmip6_expected_set(self, cmip6_config_file):
        """Test that _valid_facets returns expected CMIP6 facet set."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._valid_facets()

        expected = {
            "activity_id", "experiment_id", "grid", "institute", "project",
            "source_id", "table_id", "variable", "variant_label"
        }
        assert result == expected

    def test_valid_facets_consistent_across_calls(self, minimal_config_file):
        """Test that _valid_facets returns consistent results across multiple calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._valid_facets()
        result2 = drs_obj._valid_facets()
        result3 = drs_obj._valid_facets()

        assert result1 == result2
        assert result2 == result3

    def test_valid_facets_returns_new_set_each_call(self, minimal_config_file):
        """Test that _valid_facets returns a new set object on each call."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._valid_facets()
        result2 = drs_obj._valid_facets()

        # Sets should be equal but not the same object
        assert result1 == result2
        assert result1 is not result2

    def test_valid_facets_set_is_mutable(self, minimal_config_file):
        """Test that modifying returned set doesn't affect subsequent calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._valid_facets()
        original_result = set(result1)

        # Modify the result
        result1.add("extra_facet")

        # Get the facets again
        result2 = drs_obj._valid_facets()

        # Second call should return the original, unmodified set
        assert result2 == original_result
        assert "extra_facet" not in result2

    def test_valid_facets_splits_on_pipe(self, minimal_config_file):
        """Test that _valid_facets splits on pipe character."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        # Should have multiple facets from pipe-separated string
        assert len(result) > 1

    def test_valid_facets_no_duplicates(self, minimal_config_file):
        """Test that _valid_facets returns a set with no duplicates."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        # Set should not have duplicates by nature
        # But verify by converting to list and comparing length
        result_list = list(result)
        assert len(result_list) == len(set(result_list))

    def test_valid_facets_with_underscores(self, cmip6_config_file):
        """Test _valid_facets handles facet names with underscores."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._valid_facets()

        # CMIP6 has facets with underscores
        assert "activity_id" in result
        assert "experiment_id" in result
        assert "source_id" in result
        assert "table_id" in result
        assert "variant_label" in result

    def test_valid_facets_single_facet(self, tmp_path):
        """Test _valid_facets with single facet in valid list."""
        config_file = tmp_path / "test_single.cfg"
        config_content = """[TestProject]
valid = variable
name = variable
dataset_id = variable
mass = variable
pattern = variable
local = variable

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        assert result == {"variable"}
        assert len(result) == 1

    def test_valid_facets_integration_with_fill_facets_from_dict(self, minimal_config_file):
        """Test _valid_facets integration with fill_facets_from_dict validation."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        valid_facets = drs_obj._valid_facets()

        # Should be able to set facets that are in valid_facets
        for facet in valid_facets:
            drs_obj.fill_facets_from_dict({facet: "test_value"})

    def test_valid_facets_integration_invalid_facet_raises(self, minimal_config_file):
        """Test that fill_facets_from_dict uses _valid_facets for validation."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        valid_facets = drs_obj._valid_facets()

        # Try to set a facet that's not in valid_facets
        invalid_facet = "definitely_not_valid_facet"
        assert invalid_facet not in valid_facets

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.fill_facets_from_dict({invalid_facet: "value"})

        assert "not in valid facet list" in str(exc_info.value)

    def test_valid_facets_uses_project_config(self, minimal_config_file):
        """Test that _valid_facets uses self._project_config["valid"]."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        # Should match what's in _project_config["valid"]
        expected_string = drs_obj._project_config["valid"]
        expected_set = set(expected_string.split("|"))

        assert result == expected_set

    def test_valid_facets_no_empty_strings(self, minimal_config_file):
        """Test that _valid_facets doesn't contain empty strings."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        # Should not have empty strings
        assert "" not in result
        for facet in result:
            assert len(facet) > 0

    def test_valid_facets_alphabetical_content_not_order(self, minimal_config_file):
        """Test that _valid_facets returns all facets regardless of order in config."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        # All three should be present, order doesn't matter for set
        assert "project" in result
        assert "variable" in result
        assert "table_id" in result

    def test_valid_facets_many_facets(self, tmp_path):
        """Test _valid_facets with many facets in valid list."""
        config_file = tmp_path / "test_many.cfg"
        many_facets = "|".join([f"facet{i}" for i in range(20)])
        config_content = f"""[TestProject]
valid = {many_facets}
name = facet0
dataset_id = facet0|facet1
mass = facet0|facet1
pattern = facet0
local = facet0

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        assert len(result) == 20
        for i in range(20):
            assert f"facet{i}" in result

    def test_valid_facets_different_projects_different_sets(self, tmp_path):
        """Test that different projects have different valid facet sets."""
        config_file = tmp_path / "test_two_projects.cfg"
        config_content = """[Project1]
valid = project|variable|table_id
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

[Project2]
valid = project|experiment|model
name = experiment
dataset_id = project|experiment
mass = project|experiment
pattern = experiment
local = experiment

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        drs_obj1 = drs.DataRefSyntax(cfg, "Project1")
        drs_obj2 = drs.DataRefSyntax(cfg, "Project2")

        result1 = drs_obj1._valid_facets()
        result2 = drs_obj2._valid_facets()

        # Should be different
        assert result1 != result2
        assert result1 == {"project", "variable", "table_id"}
        assert result2 == {"project", "experiment", "model"}

    def test_valid_facets_integration_with_check_config_consistency(self, minimal_config_file):
        """Test that _valid_facets is used by _check_config_consistency."""
        cfg = config.Config(minimal_config_file)

        # During __init__, _check_config_consistency uses _valid_facets
        # to verify all facets in templates are in the valid set
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        valid_facets = drs_obj._valid_facets()

        # All facets mentioned in templates should be in valid_facets
        # mass = project|variable
        assert "project" in valid_facets
        assert "variable" in valid_facets

    def test_valid_facets_case_preserved(self, tmp_path):
        """Test that _valid_facets preserves case of facet names."""
        config_file = tmp_path / "test_case.cfg"
        config_content = """[TestProject]
valid = Project|Variable|TABLE_ID
name = Variable
dataset_id = Project|Variable
mass = Project|Variable
pattern = Variable
local = Variable

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._valid_facets()

        # Case should be preserved
        assert "Project" in result
        assert "Variable" in result
        assert "TABLE_ID" in result
        # Lowercase versions should not be present
        assert "project" not in result
        assert "variable" not in result

    def test_valid_facets_from_valid_attribute(self, minimal_config_file):
        """Test that _valid_facets gets data from 'valid' attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Get valid string directly
        valid_string = drs_obj._project_config["valid"]

        # Get facets using method
        result = drs_obj._valid_facets()

        # Should match
        assert result == set(valid_string.split("|"))
