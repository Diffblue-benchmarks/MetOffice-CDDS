# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._lstrip_mass_top_dir method in cdds.deprecated.transfer.drs module.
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
def config_with_moose_prefix(tmp_path):
    """Create a configuration file with moose: prefix in mass top_dir."""
    config_file = tmp_path / "test_moose.cfg"
    config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/datacentre/archvol5/proj1

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_moo_prefix(tmp_path):
    """Create a configuration file with moo: prefix in mass top_dir."""
    config_file = tmp_path / "test_moo.cfg"
    config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moo:/archive/data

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


class TestLstripMassTopDir:
    """Tests for DataRefSyntax._lstrip_mass_top_dir method."""

    def test_lstrip_mass_top_dir_returns_string(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/path/to/data")

        assert isinstance(result, str)

    def test_lstrip_mass_top_dir_removes_top_dir_prefix(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir removes the mass top_dir prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mass top_dir = moose:/test
        result = drs_obj._lstrip_mass_top_dir("moose:/test/project/variable")

        assert result == "project/variable"

    def test_lstrip_mass_top_dir_with_single_level_path(self, minimal_config_file):
        """Test _lstrip_mass_top_dir with single directory after top_dir."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/data")

        assert result == "data"

    def test_lstrip_mass_top_dir_with_multiple_levels(self, minimal_config_file):
        """Test _lstrip_mass_top_dir with multiple directory levels."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/a/b/c/d/e/f")

        assert result == "a/b/c/d/e/f"

    def test_lstrip_mass_top_dir_without_top_dir_prefix(self, minimal_config_file):
        """Test _lstrip_mass_top_dir when path doesn't start with top_dir."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path doesn't start with moose:/test/
        result = drs_obj._lstrip_mass_top_dir("moose:/other/path/data")

        # Should return unchanged since it doesn't match the pattern
        assert result == "moose:/other/path/data"

    def test_lstrip_mass_top_dir_with_exact_top_dir(self, minimal_config_file):
        """Test _lstrip_mass_top_dir when path is exactly the top_dir (no trailing content)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test")

        # No trailing slash means no match, returns unchanged
        assert result == "moose:/test"

    def test_lstrip_mass_top_dir_with_trailing_slash_only(self, minimal_config_file):
        """Test _lstrip_mass_top_dir when path is top_dir with only trailing slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/")

        # Should strip and leave empty string
        assert result == ""

    def test_lstrip_mass_top_dir_moose_prefix_long_path(self, config_with_moose_prefix):
        """Test _lstrip_mass_top_dir with longer moose: prefixed top_dir."""
        cfg = config.Config(config_with_moose_prefix)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # top_dir = moose:/datacentre/archvol5/proj1
        result = drs_obj._lstrip_mass_top_dir(
            "moose:/datacentre/archvol5/proj1/TestProject/tas"
        )

        assert result == "TestProject/tas"

    def test_lstrip_mass_top_dir_moo_prefix(self, config_with_moo_prefix):
        """Test _lstrip_mass_top_dir with moo: prefix in top_dir."""
        cfg = config.Config(config_with_moo_prefix)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # top_dir = moo:/archive/data
        result = drs_obj._lstrip_mass_top_dir("moo:/archive/data/project/variable")

        assert result == "project/variable"

    def test_lstrip_mass_top_dir_cmip6_style(self, cmip6_config_file):
        """Test _lstrip_mass_top_dir with CMIP6-style configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # top_dir = moose:/crum
        result = drs_obj._lstrip_mass_top_dir(
            "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"
        )

        assert result == "CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/gn"

    def test_lstrip_mass_top_dir_preserves_slashes_in_result(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir preserves slashes in the remaining path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/a/b/c")

        # Should have slashes preserved
        assert "/" in result
        assert result.count("/") == 2

    def test_lstrip_mass_top_dir_no_trailing_slash_in_result(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir doesn't leave leading slash in result."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/data")

        # Should not start with a slash
        assert not result.startswith("/")

    def test_lstrip_mass_top_dir_with_special_characters(self, minimal_config_file):
        """Test _lstrip_mass_top_dir with special characters in path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/dir-with-dashes/file_with_underscores")

        assert result == "dir-with-dashes/file_with_underscores"

    def test_lstrip_mass_top_dir_with_numeric_components(self, minimal_config_file):
        """Test _lstrip_mass_top_dir with numeric path components."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/123/456/789")

        assert result == "123/456/789"

    def test_lstrip_mass_top_dir_case_sensitive(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir is case-sensitive."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # top_dir is moose:/test (lowercase), try with uppercase
        result = drs_obj._lstrip_mass_top_dir("MOOSE:/TEST/data")

        # Should not match and return unchanged
        assert result == "MOOSE:/TEST/data"

    def test_lstrip_mass_top_dir_partial_match_not_stripped(self, minimal_config_file):
        """Test that partial matches don't get stripped."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # top_dir is moose:/test, but this has moose:/testing
        result = drs_obj._lstrip_mass_top_dir("moose:/testing/data")

        # Should not match and return unchanged
        assert result == "moose:/testing/data"

    def test_lstrip_mass_top_dir_multiple_calls_consistent(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir returns consistent results across multiple calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        input_path = "moose:/test/project/variable"
        result1 = drs_obj._lstrip_mass_top_dir(input_path)
        result2 = drs_obj._lstrip_mass_top_dir(input_path)
        result3 = drs_obj._lstrip_mass_top_dir(input_path)

        assert result1 == result2
        assert result2 == result3

    def test_lstrip_mass_top_dir_different_inputs_different_outputs(self, minimal_config_file):
        """Test that different inputs produce different outputs."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._lstrip_mass_top_dir("moose:/test/path1")
        result2 = drs_obj._lstrip_mass_top_dir("moose:/test/path2")

        assert result1 != result2
        assert result1 == "path1"
        assert result2 == "path2"

    def test_lstrip_mass_top_dir_empty_string_input(self, minimal_config_file):
        """Test _lstrip_mass_top_dir with empty string input."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("")

        # Empty string doesn't match pattern, returns empty
        assert result == ""

    def test_lstrip_mass_top_dir_only_strips_prefix_once(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir only strips the prefix once."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path that has the top_dir pattern repeated
        result = drs_obj._lstrip_mass_top_dir("moose:/test/moose:/test/data")

        # Should only strip the first occurrence
        assert result == "moose:/test/data"

    def test_lstrip_mass_top_dir_with_filename_at_end(self, minimal_config_file):
        """Test _lstrip_mass_top_dir with a filename at the end of the path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/project/variable/file.nc")

        assert result == "project/variable/file.nc"

    def test_lstrip_mass_top_dir_uses_regex_substitution(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir uses regex to strip prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # The method uses re.sub with ^top_dir/ pattern
        result = drs_obj._lstrip_mass_top_dir("moose:/test/data/file")

        # Should successfully strip using regex
        assert result == "data/file"
        assert not result.startswith("moose:/test/")

    def test_lstrip_mass_top_dir_integration_with_split_drs_dir(self, minimal_config_file):
        """Test _lstrip_mass_top_dir as used by _split_drs_dir method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _split_drs_dir calls _lstrip_mass_top_dir first
        stripped = drs_obj._lstrip_mass_top_dir("moose:/test/TestProject/tas")

        # Then splits on "/"
        parts = stripped.split("/")

        assert parts == ["TestProject", "tas"]

    def test_lstrip_mass_top_dir_with_dots_in_path(self, minimal_config_file):
        """Test _lstrip_mass_top_dir with dots in the path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test/v1.0/data.nc")

        assert result == "v1.0/data.nc"

    def test_lstrip_mass_top_dir_long_path(self, config_with_moose_prefix):
        """Test _lstrip_mass_top_dir with a very long path."""
        cfg = config.Config(config_with_moose_prefix)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Create a long path
        long_path = "moose:/datacentre/archvol5/proj1/" + "/".join([f"dir{i}" for i in range(20)])

        result = drs_obj._lstrip_mass_top_dir(long_path)

        # Should strip top_dir and keep the rest
        assert not result.startswith("moose:/datacentre/archvol5/proj1/")
        assert result == "/".join([f"dir{i}" for i in range(20)])

    def test_lstrip_mass_top_dir_with_spaces_in_path(self, tmp_path):
        """Test _lstrip_mass_top_dir with spaces in path (edge case)."""
        config_file = tmp_path / "test_spaces.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test dir

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._lstrip_mass_top_dir("moose:/test dir/data")

        assert result == "data"

    def test_lstrip_mass_top_dir_requires_trailing_slash_in_pattern(self, minimal_config_file):
        """Test that _lstrip_mass_top_dir requires a trailing slash to match."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path without trailing slash after top_dir
        result = drs_obj._lstrip_mass_top_dir("moose:/test")

        # Should not match because the regex requires ^top_dir/
        assert result == "moose:/test"
