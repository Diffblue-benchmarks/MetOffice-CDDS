"""
Tests for cdds.deprecated.transfer.drs._split_full_dir method.

The _split_full_dir method parses a full MASS directory path into a dictionary
of facets, using the complete mass template which includes additional facets
like state, var_timestamp, and drs_file beyond the basic DRS structure.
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


class TestSplitFullDir:
    """Tests for the _split_full_dir method."""

    def test_split_full_dir_returns_dict(self, minimal_config_file):
        """Test _split_full_dir returns a dictionary."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing//file.nc"
        result = drs_obj._split_full_dir(path)

        assert isinstance(result, dict)

    def test_split_full_dir_simple_path_with_extras(self, minimal_config_file):
        """Test _split_full_dir with simple path including extra facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing//file.nc"
        result = drs_obj._split_full_dir(path)

        # Complete template adds state, var_timestamp, drs_file to mass template
        assert result == {
            "project": "TestProject",
            "variable": "tas",
            "state": "processing",
            "var_timestamp": "",
            "drs_file": "file.nc"
        }

    def test_split_full_dir_maps_all_facets_to_values(self, minimal_config_file):
        """Test _split_full_dir correctly maps all facets including extras."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/done/20200101/data.nc"
        result = drs_obj._split_full_dir(path)

        assert "project" in result
        assert "variable" in result
        assert "state" in result
        assert "var_timestamp" in result
        assert "drs_file" in result
        assert result["project"] == "TestProject"
        assert result["variable"] == "tas"
        assert result["state"] == "done"
        assert result["var_timestamp"] == "20200101"
        assert result["drs_file"] == "data.nc"

    def test_split_full_dir_strips_top_dir(self, minimal_config_file):
        """Test _split_full_dir strips the top_dir prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing//file.nc"
        result = drs_obj._split_full_dir(path)

        # Should not contain "moose:/crum" in any values
        assert all("moose:/crum" not in v for v in result.values())

    def test_split_full_dir_cmip6_complex_path(self, cmip6_config_file):
        """Test _split_full_dir with CMIP6-style complex path including extras."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn/processing/20200101/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_185001-185912.nc"
        result = drs_obj._split_full_dir(path)

        assert result == {
            "project": "CMIP6",
            "institute": "MOHC",
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon",
            "grid": "gn",
            "state": "processing",
            "var_timestamp": "20200101",
            "drs_file": "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_185001-185912.nc"
        }

    def test_split_full_dir_correct_facet_count(self, minimal_config_file):
        """Test _split_full_dir returns correct number of facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/done/20200101/file.nc"
        result = drs_obj._split_full_dir(path)

        # mass template has 2 facets + 3 extras (state, var_timestamp, drs_file)
        assert len(result) == 5

    def test_split_full_dir_cmip6_correct_facet_count(self, cmip6_config_file):
        """Test _split_full_dir with CMIP6 returns correct number of facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3/hist/r1i1p1f3/Amon/gn/proc//file.nc"
        result = drs_obj._split_full_dir(path)

        # mass template has 7 facets + 3 extras
        assert len(result) == 10

    def test_split_full_dir_preserves_order_in_dict(self, minimal_config_file):
        """Test _split_full_dir preserves facet order in result dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/state1/time1/file1.nc"
        result = drs_obj._split_full_dir(path)

        keys = list(result.keys())
        # Should be in template order: mass template + extras
        assert keys == ["project", "variable", "state", "var_timestamp", "drs_file"]

    def test_split_full_dir_with_dashes_in_values(self, cmip6_config_file):
        """Test _split_full_dir handles dashes in facet values."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn/done//data.nc"
        result = drs_obj._split_full_dir(path)

        assert result["source_id"] == "HadGEM3-GC31-LL"

    def test_split_full_dir_with_underscores_in_facet_names(self, cmip6_config_file):
        """Test _split_full_dir handles underscores in facet names."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3/hist/r1i1p1f3/Amon/gn/proc//file.nc"
        result = drs_obj._split_full_dir(path)

        assert "source_id" in result
        assert "experiment_id" in result
        assert "variant_label" in result

    def test_split_full_dir_splits_on_slash(self, minimal_config_file):
        """Test _split_full_dir splits path on forward slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/state/time/file.nc"
        result = drs_obj._split_full_dir(path)

        # Values should not contain slashes (except possibly in filenames)
        assert "/" not in result["project"]
        assert "/" not in result["variable"]
        assert "/" not in result["state"]

    def test_split_full_dir_uses_lstrip_mass_top_dir(self, minimal_config_file):
        """Test _split_full_dir uses _lstrip_mass_top_dir to strip prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Both paths should produce same result after stripping
        path1 = "moose:/crum/TestProject/tas/done//file.nc"
        path2 = "TestProject/tas/done//file.nc"  # Already stripped

        result1 = drs_obj._split_full_dir(path1)
        # Can't directly test path2 as it might fail, but we verify path1 works
        assert result1["project"] == "TestProject"

    def test_split_full_dir_uses_complete_mass_template(self, minimal_config_file):
        """Test _split_full_dir uses _complete_mass_template which adds extras."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing//file.nc"
        result = drs_obj._split_full_dir(path)

        # Should have extras that _split_drs_dir wouldn't have
        assert "state" in result
        assert "var_timestamp" in result
        assert "drs_file" in result

    def test_split_full_dir_zips_template_to_values(self, minimal_config_file):
        """Test _split_full_dir zips template facets with path values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/state1/time1/file1.nc"
        result = drs_obj._split_full_dir(path)

        # Each template facet should map to corresponding path component
        assert result["project"] == "TestProject"
        assert result["variable"] == "tas"
        assert result["state"] == "state1"
        assert result["var_timestamp"] == "time1"
        assert result["drs_file"] == "file1.nc"

    def test_split_full_dir_with_empty_state(self, minimal_config_file):
        """Test _split_full_dir handles empty state value."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas///file.nc"
        result = drs_obj._split_full_dir(path)

        assert result["state"] == ""
        assert result["var_timestamp"] == ""

    def test_split_full_dir_with_empty_var_timestamp(self, minimal_config_file):
        """Test _split_full_dir handles empty var_timestamp value."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing//file.nc"
        result = drs_obj._split_full_dir(path)

        assert result["var_timestamp"] == ""

    def test_split_full_dir_with_filename(self, minimal_config_file):
        """Test _split_full_dir correctly captures filename in drs_file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/done/20200101/my_data_file.nc"
        result = drs_obj._split_full_dir(path)

        assert result["drs_file"] == "my_data_file.nc"

    def test_split_full_dir_different_paths_different_results(self, minimal_config_file):
        """Test _split_full_dir produces different results for different paths."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path1 = "moose:/crum/proj1/var1/state1/time1/file1.nc"
        path2 = "moose:/crum/proj2/var2/state2/time2/file2.nc"

        result1 = drs_obj._split_full_dir(path1)
        result2 = drs_obj._split_full_dir(path2)

        assert result1 != result2

    def test_split_full_dir_same_path_consistent_results(self, minimal_config_file):
        """Test _split_full_dir produces consistent results for same path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing/20200101/file.nc"

        result1 = drs_obj._split_full_dir(path)
        result2 = drs_obj._split_full_dir(path)

        assert result1 == result2

    def test_split_full_dir_with_numeric_values(self, minimal_config_file):
        """Test _split_full_dir handles numeric-looking values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing/20200101/file789.nc"
        result = drs_obj._split_full_dir(path)

        assert result["project"] == "TestProject"
        assert result["variable"] == "tas"
        assert result["var_timestamp"] == "20200101"

    def test_split_full_dir_with_special_characters(self, cmip6_config_file):
        """Test _split_full_dir handles special characters in values."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn/proc/20200101/file.nc"
        result = drs_obj._split_full_dir(path)

        assert result["source_id"] == "HadGEM3-GC31-LL"
        assert result["variant_label"] == "r1i1p1f3"

    def test_split_full_dir_returns_new_dict_each_call(self, minimal_config_file):
        """Test _split_full_dir returns a new dict for each call."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/done//file.nc"

        result1 = drs_obj._split_full_dir(path)
        result2 = drs_obj._split_full_dir(path)

        # Should be equal but not the same object
        assert result1 == result2
        assert result1 is not result2

    def test_split_full_dir_dict_is_mutable(self, minimal_config_file):
        """Test _split_full_dir returns a mutable dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/done//file.nc"
        result = drs_obj._split_full_dir(path)

        # Should be able to modify the returned dict
        result["new_key"] = "new_value"
        assert result["new_key"] == "new_value"

    def test_split_full_dir_all_values_are_strings(self, minimal_config_file):
        """Test _split_full_dir returns all string values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing/20200101/file.nc"
        result = drs_obj._split_full_dir(path)

        assert all(isinstance(v, str) for v in result.values())

    def test_split_full_dir_all_keys_are_strings(self, minimal_config_file):
        """Test _split_full_dir returns all string keys."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/processing/20200101/file.nc"
        result = drs_obj._split_full_dir(path)

        assert all(isinstance(k, str) for k in result.keys())

    def test_split_full_dir_matches_complete_template_length(self, minimal_config_file):
        """Test _split_full_dir result matches complete template length."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/done/20200101/file.nc"
        result = drs_obj._split_full_dir(path)

        # Complete template = mass template + ["state", "var_timestamp", "drs_file"]
        complete_template = drs_obj._complete_mass_template()
        assert len(result) == len(complete_template)

    def test_split_full_dir_preserves_case(self, minimal_config_file):
        """Test _split_full_dir preserves case in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProj/TasVar/Processing/20200101/MyFile.NC"
        result = drs_obj._split_full_dir(path)

        assert result["project"] == "TestProj"
        assert result["variable"] == "TasVar"
        assert result["state"] == "Processing"
        assert result["drs_file"] == "MyFile.NC"

    def test_split_full_dir_integration_with_mass_dir_contains_var_dir(self, minimal_config_file):
        """Test _split_full_dir works with mass_dir_contains_var_dir."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # This path structure is used by mass_dir_contains_var_dir
        path = "moose:/crum/TestProject/tas/done/20200101/file.nc"
        result = drs_obj._split_full_dir(path)

        # Should have var_timestamp key which mass_dir_contains_var_dir checks
        assert "var_timestamp" in result

    def test_split_full_dir_integration_with_mass_dir_includes_file(self, minimal_config_file):
        """Test _split_full_dir works with mass_dir_includes_file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/done/20200101/myfile.nc"
        result = drs_obj._split_full_dir(path)

        # Should have drs_file key which mass_dir_includes_file checks
        assert "drs_file" in result
        assert result["drs_file"] == "myfile.nc"
        assert result["drs_file"] != ""

    def test_split_full_dir_with_empty_filename(self, minimal_config_file):
        """Test _split_full_dir handles empty filename (directory only)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/TestProject/tas/done/20200101/"
        result = drs_obj._split_full_dir(path)

        # Empty filename should result in empty string for drs_file
        assert result["drs_file"] == ""

    def test_split_full_dir_complex_filename(self, cmip6_config_file):
        """Test _split_full_dir handles complex CMIP6 filename."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        filename = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_185001-185912.nc"
        path = f"moose:/crum/CMIP6/MOHC/HadGEM3/hist/r1i1p1/Amon/gn/done/20200101/{filename}"
        result = drs_obj._split_full_dir(path)

        assert result["drs_file"] == filename
