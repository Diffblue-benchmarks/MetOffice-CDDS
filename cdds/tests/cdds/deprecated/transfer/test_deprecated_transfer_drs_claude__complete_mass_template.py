"""
Tests for cdds.deprecated.transfer.drs._complete_mass_template method.

The _complete_mass_template method returns the mass template with additional
facets added: state, var_timestamp, and drs_file. These extra facets are used
for parsing full MASS paths that include variable directories and files.
"""

import pytest
from cdds.deprecated.transfer import drs, config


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


class TestCompleteMassTemplate:
    """Tests for the _complete_mass_template method."""

    def test_complete_mass_template_returns_list(self, minimal_config_file):
        """Test _complete_mass_template returns a list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        assert isinstance(result, list)

    def test_complete_mass_template_includes_mass_template(self, minimal_config_file):
        """Test _complete_mass_template includes all facets from mass template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_template = drs_obj._split_template("mass")
        complete_template = drs_obj._complete_mass_template()

        # All mass template facets should be in complete template
        for facet in mass_template:
            assert facet in complete_template

    def test_complete_mass_template_adds_state(self, minimal_config_file):
        """Test _complete_mass_template adds 'state' facet."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        assert "state" in result

    def test_complete_mass_template_adds_var_timestamp(self, minimal_config_file):
        """Test _complete_mass_template adds 'var_timestamp' facet."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        assert "var_timestamp" in result

    def test_complete_mass_template_adds_drs_file(self, minimal_config_file):
        """Test _complete_mass_template adds 'drs_file' facet."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        assert "drs_file" in result

    def test_complete_mass_template_adds_three_extras(self, minimal_config_file):
        """Test _complete_mass_template adds exactly three extra facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_template = drs_obj._split_template("mass")
        complete_template = drs_obj._complete_mass_template()

        # Should be mass template length + 3 extras
        assert len(complete_template) == len(mass_template) + 3

    def test_complete_mass_template_minimal_correct_length(self, minimal_config_file):
        """Test _complete_mass_template with minimal config has correct length."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        # mass = project|variable (2 facets) + 3 extras = 5 total
        assert len(result) == 5

    def test_complete_mass_template_cmip6_correct_length(self, cmip6_config_file):
        """Test _complete_mass_template with CMIP6 config has correct length."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._complete_mass_template()

        # mass has 7 facets + 3 extras = 10 total
        assert len(result) == 10

    def test_complete_mass_template_preserves_order(self, minimal_config_file):
        """Test _complete_mass_template preserves mass template order."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_template = drs_obj._split_template("mass")
        complete_template = drs_obj._complete_mass_template()

        # First N elements should match mass template in order
        for i, facet in enumerate(mass_template):
            assert complete_template[i] == facet

    def test_complete_mass_template_extras_at_end(self, minimal_config_file):
        """Test _complete_mass_template adds extras at the end."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_template = drs_obj._split_template("mass")
        complete_template = drs_obj._complete_mass_template()

        # Last three elements should be the extras
        extras = complete_template[len(mass_template):]
        assert extras == ["state", "var_timestamp", "drs_file"]

    def test_complete_mass_template_extras_order(self, minimal_config_file):
        """Test _complete_mass_template adds extras in correct order."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        # Check the last three elements are in the right order
        assert result[-3] == "state"
        assert result[-2] == "var_timestamp"
        assert result[-1] == "drs_file"

    def test_complete_mass_template_minimal_all_facets(self, minimal_config_file):
        """Test _complete_mass_template with minimal config contains all expected facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        # Should have mass template facets plus extras
        assert result == ["project", "variable", "state", "var_timestamp", "drs_file"]

    def test_complete_mass_template_cmip6_all_facets(self, cmip6_config_file):
        """Test _complete_mass_template with CMIP6 config contains all expected facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._complete_mass_template()

        # Should have mass template facets plus extras
        expected = [
            "project", "institute", "source_id", "experiment_id",
            "variant_label", "table_id", "grid",
            "state", "var_timestamp", "drs_file"
        ]
        assert result == expected

    def test_complete_mass_template_consistent_results(self, minimal_config_file):
        """Test _complete_mass_template returns consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._complete_mass_template()
        result2 = drs_obj._complete_mass_template()

        assert result1 == result2

    def test_complete_mass_template_returns_new_list(self, minimal_config_file):
        """Test _complete_mass_template returns a new list each call."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._complete_mass_template()
        result2 = drs_obj._complete_mass_template()

        # Should be equal but not the same object
        assert result1 == result2
        assert result1 is not result2

    def test_complete_mass_template_list_is_mutable(self, minimal_config_file):
        """Test _complete_mass_template returns a mutable list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        # Should be able to modify the returned list
        original_length = len(result)
        result.append("new_facet")
        assert len(result) == original_length + 1

    def test_complete_mass_template_all_elements_are_strings(self, minimal_config_file):
        """Test _complete_mass_template returns all string elements."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        assert all(isinstance(facet, str) for facet in result)

    def test_complete_mass_template_no_duplicates(self, minimal_config_file):
        """Test _complete_mass_template doesn't contain duplicate facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        # No duplicates
        assert len(result) == len(set(result))

    def test_complete_mass_template_integration_with_split_full_dir(self, minimal_config_file):
        """Test _complete_mass_template works with _split_full_dir."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        complete_template = drs_obj._complete_mass_template()

        # _split_full_dir uses this template
        path = "moose:/crum/TestProject/tas/done/20200101/file.nc"
        facets = drs_obj._split_full_dir(path)

        # The keys of facets dict should match the complete template
        assert len(facets) == len(complete_template)
        assert set(facets.keys()) == set(complete_template)

    def test_complete_mass_template_state_position(self, minimal_config_file):
        """Test 'state' is at the expected position in complete template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()
        mass_len = len(drs_obj._split_template("mass"))

        # state should be first extra (at mass_len index)
        assert result[mass_len] == "state"

    def test_complete_mass_template_var_timestamp_position(self, minimal_config_file):
        """Test 'var_timestamp' is at the expected position in complete template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()
        mass_len = len(drs_obj._split_template("mass"))

        # var_timestamp should be second extra (at mass_len + 1 index)
        assert result[mass_len + 1] == "var_timestamp"

    def test_complete_mass_template_drs_file_position(self, minimal_config_file):
        """Test 'drs_file' is at the expected position in complete template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()
        mass_len = len(drs_obj._split_template("mass"))

        # drs_file should be third extra (at mass_len + 2 index)
        assert result[mass_len + 2] == "drs_file"

    def test_complete_mass_template_uses_split_template(self, minimal_config_file):
        """Test _complete_mass_template uses _split_template for mass."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_template = drs_obj._split_template("mass")
        complete_template = drs_obj._complete_mass_template()

        # First part should match _split_template("mass") exactly
        assert complete_template[:len(mass_template)] == mass_template

    def test_complete_mass_template_cmip6_preserves_order(self, cmip6_config_file):
        """Test _complete_mass_template with CMIP6 preserves facet order."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_template = drs_obj._split_template("mass")
        complete_template = drs_obj._complete_mass_template()

        # Check that all mass template facets appear in same order
        mass_facets_in_complete = [f for f in complete_template if f in mass_template]
        assert mass_facets_in_complete == mass_template

    def test_complete_mass_template_only_adds_three_specific_facets(self, minimal_config_file):
        """Test _complete_mass_template only adds state, var_timestamp, drs_file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_template = drs_obj._split_template("mass")
        complete_template = drs_obj._complete_mass_template()

        # Extra facets should be only these three
        extra_facets = [f for f in complete_template if f not in mass_template]
        assert extra_facets == ["state", "var_timestamp", "drs_file"]

    def test_complete_mass_template_doesnt_modify_original_mass_template(self, minimal_config_file):
        """Test _complete_mass_template doesn't modify the mass template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Get mass template before and after calling complete
        mass_before = drs_obj._split_template("mass")
        _ = drs_obj._complete_mass_template()
        mass_after = drs_obj._split_template("mass")

        # Mass template should be unchanged
        assert mass_before == mass_after

    def test_complete_mass_template_different_projects_different_results(self, minimal_config_file, cmip6_config_file):
        """Test _complete_mass_template returns different results for different projects."""
        cfg1 = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg1, "TestProject")

        cfg2 = config.Config(cmip6_config_file)
        drs_obj2 = drs.DataRefSyntax(cfg2, "CMIP6")

        result1 = drs_obj1._complete_mass_template()
        result2 = drs_obj2._complete_mass_template()

        # Different configs should produce different templates
        assert result1 != result2
        # But both should have the same three extras at the end
        assert result1[-3:] == ["state", "var_timestamp", "drs_file"]
        assert result2[-3:] == ["state", "var_timestamp", "drs_file"]

    def test_complete_mass_template_all_facets_non_empty(self, minimal_config_file):
        """Test _complete_mass_template returns no empty string facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._complete_mass_template()

        # All facets should be non-empty strings
        assert all(facet != "" for facet in result)

    def test_complete_mass_template_consistent_across_instances(self, minimal_config_file):
        """Test _complete_mass_template returns same result across different instances."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj1._complete_mass_template()
        result2 = drs_obj2._complete_mass_template()

        # Same config, same project -> same result
        assert result1 == result2
