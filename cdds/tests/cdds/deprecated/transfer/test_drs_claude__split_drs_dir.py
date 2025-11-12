# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._split_drs_dir method in cdds.deprecated.transfer.drs module.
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


class TestSplitDrsDir:
    """Tests for DataRefSyntax._split_drs_dir method."""

    def test_split_drs_dir_returns_dict(self, minimal_config_file):
        """Test that _split_drs_dir returns a dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_drs_dir("moose:/test/TestProject/tas")

        assert isinstance(result, dict)

    def test_split_drs_dir_simple_path(self, minimal_config_file):
        """Test _split_drs_dir with simple two-level path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mass = project|variable
        result = drs_obj._split_drs_dir("moose:/test/TestProject/tas")

        assert result == {"project": "TestProject", "variable": "tas"}

    def test_split_drs_dir_maps_facets_to_values(self, minimal_config_file):
        """Test that _split_drs_dir correctly maps facet names to path values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_drs_dir("moose:/test/MyProject/pr")

        # mass template = project|variable
        assert "project" in result
        assert "variable" in result
        assert result["project"] == "MyProject"
        assert result["variable"] == "pr"

    def test_split_drs_dir_strips_top_dir(self, minimal_config_file):
        """Test that _split_drs_dir strips the mass top_dir prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should strip moose:/test/ prefix
        result = drs_obj._split_drs_dir("moose:/test/TestProject/huss")

        assert result == {"project": "TestProject", "variable": "huss"}

    def test_split_drs_dir_cmip6_complex_path(self, cmip6_config_file):
        """Test _split_drs_dir with CMIP6-style complex path."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"
        result = drs_obj._split_drs_dir(path)

        assert result == {
            "project": "CMIP6",
            "institute": "MOHC",
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon",
            "grid": "gn"
        }

    def test_split_drs_dir_correct_facet_count(self, cmip6_config_file):
        """Test that _split_drs_dir returns the correct number of facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"
        result = drs_obj._split_drs_dir(path)

        # mass template has 7 facets
        assert len(result) == 7

    def test_split_drs_dir_preserves_order_in_dict(self, minimal_config_file):
        """Test that _split_drs_dir creates dict with all expected keys."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_drs_dir("moose:/test/TestProject/tas")

        # Should have exactly the keys from the mass template
        assert set(result.keys()) == {"project", "variable"}

    def test_split_drs_dir_with_dashes_in_values(self, cmip6_config_file):
        """Test _split_drs_dir handles values with dashes."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"
        result = drs_obj._split_drs_dir(path)

        # HadGEM3-GC31-LL has dashes
        assert result["source_id"] == "HadGEM3-GC31-LL"

    def test_split_drs_dir_with_underscores_in_facet_names(self, cmip6_config_file):
        """Test _split_drs_dir handles facet names with underscores."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"
        result = drs_obj._split_drs_dir(path)

        # Facet names with underscores should be keys
        assert "source_id" in result
        assert "experiment_id" in result
        assert "variant_label" in result
        assert "table_id" in result

    def test_split_drs_dir_splits_on_slash(self, minimal_config_file):
        """Test that _split_drs_dir splits path on forward slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path components separated by /
        result = drs_obj._split_drs_dir("moose:/test/FirstPart/SecondPart")

        assert result["project"] == "FirstPart"
        assert result["variable"] == "SecondPart"

    def test_split_drs_dir_uses_lstrip_mass_top_dir(self, minimal_config_file):
        """Test that _split_drs_dir uses _lstrip_mass_top_dir internally."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # With top_dir
        result1 = drs_obj._split_drs_dir("moose:/test/TestProject/tas")

        # The method should strip the top_dir automatically
        assert result1 == {"project": "TestProject", "variable": "tas"}

    def test_split_drs_dir_uses_split_template(self, minimal_config_file):
        """Test that _split_drs_dir uses _split_template("mass") internally."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Get template facets
        template_facets = drs_obj._split_template("mass")

        # Split a path
        result = drs_obj._split_drs_dir("moose:/test/TestProject/tas")

        # Result keys should match template facets
        assert set(result.keys()) == set(template_facets)

    def test_split_drs_dir_zips_template_to_values(self, minimal_config_file):
        """Test that _split_drs_dir zips template facets to path values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mass = project|variable
        result = drs_obj._split_drs_dir("moose:/test/Value1/Value2")

        # First template facet (project) should map to first path value (Value1)
        # Second template facet (variable) should map to second path value (Value2)
        assert result["project"] == "Value1"
        assert result["variable"] == "Value2"

    def test_split_drs_dir_integration_with_fill_facets_from_mass_dir(self, minimal_config_file):
        """Test _split_drs_dir integration with fill_facets_from_mass_dir."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # fill_facets_from_mass_dir uses _split_drs_dir
        path = "moose:/test/TestProject/tas"
        split_result = drs_obj._split_drs_dir(path)

        # Should be able to use the result with fill_facets_from_dict
        drs_obj.fill_facets_from_dict(split_result)

        assert drs_obj._facets["project"] == "TestProject"
        assert drs_obj._facets["variable"] == "tas"

    def test_split_drs_dir_different_paths_different_results(self, minimal_config_file):
        """Test that different paths produce different results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._split_drs_dir("moose:/test/Project1/var1")
        result2 = drs_obj._split_drs_dir("moose:/test/Project2/var2")

        assert result1 != result2
        assert result1["project"] == "Project1"
        assert result2["project"] == "Project2"

    def test_split_drs_dir_same_path_consistent_results(self, minimal_config_file):
        """Test that same path produces consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/test/TestProject/tas"
        result1 = drs_obj._split_drs_dir(path)
        result2 = drs_obj._split_drs_dir(path)

        assert result1 == result2

    def test_split_drs_dir_with_numeric_values(self, minimal_config_file):
        """Test _split_drs_dir handles numeric values in path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_drs_dir("moose:/test/123/456")

        assert result["project"] == "123"
        assert result["variable"] == "456"

    def test_split_drs_dir_with_special_characters(self, cmip6_config_file):
        """Test _split_drs_dir handles special characters in values."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/Model-v1.2/exp_test/r1i1p1f3/Table_01/g-n"
        result = drs_obj._split_drs_dir(path)

        assert result["source_id"] == "Model-v1.2"
        assert result["experiment_id"] == "exp_test"
        assert result["table_id"] == "Table_01"
        assert result["grid"] == "g-n"

    def test_split_drs_dir_returns_new_dict_each_call(self, minimal_config_file):
        """Test that _split_drs_dir returns a new dict object on each call."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/test/TestProject/tas"
        result1 = drs_obj._split_drs_dir(path)
        result2 = drs_obj._split_drs_dir(path)

        # Dicts should be equal but not the same object
        assert result1 == result2
        assert result1 is not result2

    def test_split_drs_dir_dict_is_mutable(self, minimal_config_file):
        """Test that modifying returned dict doesn't affect subsequent calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/test/TestProject/tas"
        result1 = drs_obj._split_drs_dir(path)
        original_result = dict(result1)

        # Modify the result
        result1["extra_key"] = "extra_value"

        # Get the path again
        result2 = drs_obj._split_drs_dir(path)

        # Second call should return the original, unmodified dict
        assert result2 == original_result
        assert "extra_key" not in result2

    def test_split_drs_dir_all_values_are_strings(self, cmip6_config_file):
        """Test that all values in returned dict are strings."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"
        result = drs_obj._split_drs_dir(path)

        for key, value in result.items():
            assert isinstance(value, str)

    def test_split_drs_dir_all_keys_are_strings(self, cmip6_config_file):
        """Test that all keys in returned dict are strings."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"
        result = drs_obj._split_drs_dir(path)

        for key in result.keys():
            assert isinstance(key, str)

    def test_split_drs_dir_without_top_dir_prefix(self, minimal_config_file):
        """Test _split_drs_dir with path that doesn't start with top_dir."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path doesn't start with moose:/test/
        result = drs_obj._split_drs_dir("moose:/other/TestProject/tas")

        # Should still split, just not strip anything
        # The path "moose:/other/TestProject/tas" won't be stripped, so will try to split
        # and assign to template positions
        assert isinstance(result, dict)

    def test_split_drs_dir_matches_mass_template_length(self, cmip6_config_file):
        """Test that result has same number of keys as mass template facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"
        result = drs_obj._split_drs_dir(path)

        # mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
        mass_template = drs_obj._split_template("mass")

        assert len(result) == len(mass_template)

    def test_split_drs_dir_handles_empty_path_components(self, minimal_config_file):
        """Test _split_drs_dir with empty components (double slashes)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path with double slash creates empty component
        result = drs_obj._split_drs_dir("moose:/test/TestProject//tas")

        # One component will be empty string
        # Depends on position of double slash
        assert isinstance(result, dict)

    def test_split_drs_dir_preserves_case(self, minimal_config_file):
        """Test that _split_drs_dir preserves case of path values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_drs_dir("moose:/test/MixedCase/UPPERCASE")

        assert result["project"] == "MixedCase"
        assert result["variable"] == "UPPERCASE"
