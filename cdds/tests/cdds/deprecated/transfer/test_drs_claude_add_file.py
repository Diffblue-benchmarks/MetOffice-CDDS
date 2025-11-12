# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the add_file method in cdds.deprecated.transfer.drs module.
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


class TestAddFile:
    """Test the add_file method."""

    def test_add_file_with_local_path(self, minimal_config_file):
        """Test that add_file adds a file from a local path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        local_path = "/tmp/test/tas/data_file.nc"
        drs_obj.add_file(local_path)

        assert "data_file.nc" in drs_obj.files
        assert len(drs_obj.files) == 1

    def test_add_file_with_mass_path(self, minimal_config_file):
        """Test that add_file adds a file from a MASS path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/data_file.nc"
        drs_obj.add_file(mass_path)

        assert "data_file.nc" in drs_obj.files
        assert len(drs_obj.files) == 1

    def test_add_file_with_moo_path(self, minimal_config_file):
        """Test that add_file adds a file from a moo: path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        moo_path = "moo:/test/TestProject/tas/available/v20200101/data_file.nc"
        drs_obj.add_file(moo_path)

        assert "data_file.nc" in drs_obj.files
        assert len(drs_obj.files) == 1

    def test_add_file_multiple_files(self, minimal_config_file):
        """Test that add_file can add multiple files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.add_file("/tmp/test/tas/file3.nc")

        assert len(drs_obj.files) == 3
        assert "file1.nc" in drs_obj.files
        assert "file2.nc" in drs_obj.files
        assert "file3.nc" in drs_obj.files

    def test_add_file_extracts_basename_only(self, minimal_config_file):
        """Test that add_file stores only the basename, not the full path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        full_path = "/very/long/path/to/some/directory/data.nc"
        drs_obj.add_file(full_path)

        assert drs_obj.files == ["data.nc"]
        assert full_path not in drs_obj.files

    def test_add_file_with_nc_extension(self, minimal_config_file):
        """Test add_file with .nc file extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")

        assert "data.nc" in drs_obj.files

    def test_add_file_with_pp_extension(self, minimal_config_file):
        """Test add_file with .pp file extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.pp")

        assert "data.pp" in drs_obj.files

    def test_add_file_without_extension(self, minimal_config_file):
        """Test add_file with filename without extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/datafile")

        assert "datafile" in drs_obj.files

    def test_add_file_allows_duplicates(self, minimal_config_file):
        """Test that add_file allows adding the same file multiple times."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.nc")

        assert len(drs_obj.files) == 3
        assert drs_obj.files.count("data.nc") == 3

    def test_add_file_returns_none(self, minimal_config_file):
        """Test that add_file returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj.add_file("/tmp/test/tas/data.nc")

        assert result is None

    def test_add_file_with_long_cmip6_filename(self, cmip6_config_file):
        """Test add_file with long CMIP6-style filename."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        long_filename = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc"
        full_path = f"moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/available/v20200101/{long_filename}"
        drs_obj.add_file(full_path)

        assert long_filename in drs_obj.files
        assert len(drs_obj.files) == 1

    def test_add_file_with_special_characters(self, minimal_config_file):
        """Test add_file with special characters in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data-file_v2.1.nc")

        assert "data-file_v2.1.nc" in drs_obj.files

    def test_add_file_does_not_modify_facets(self, minimal_config_file):
        """Test that add_file does not modify the facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        original_facets = drs_obj.facets.copy()

        drs_obj.add_file("/tmp/test/tas/data.nc")

        assert drs_obj.facets == original_facets

    def test_add_file_does_not_modify_state(self, minimal_config_file):
        """Test that add_file does not modify the state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        original_state = drs_obj.state

        drs_obj.add_file("/tmp/test/tas/data.nc")

        assert drs_obj.state == original_state

    def test_add_file_from_different_path_types(self, minimal_config_file):
        """Test add_file with mixed path types (local and MASS)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/local_file.nc")
        drs_obj.add_file("moose:/test/TestProject/tas/mass_file.nc")
        drs_obj.add_file("moo:/test/TestProject/tas/moo_file.nc")

        assert len(drs_obj.files) == 3
        assert "local_file.nc" in drs_obj.files
        assert "mass_file.nc" in drs_obj.files
        assert "moo_file.nc" in drs_obj.files

    def test_add_file_preserves_order(self, minimal_config_file):
        """Test that add_file preserves the order of added files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file_a.nc")
        drs_obj.add_file("/tmp/test/tas/file_b.nc")
        drs_obj.add_file("/tmp/test/tas/file_c.nc")

        assert drs_obj.files == ["file_a.nc", "file_b.nc", "file_c.nc"]

    def test_add_file_with_relative_path(self, minimal_config_file):
        """Test add_file with relative path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("tas/data.nc")

        assert "data.nc" in drs_obj.files

    def test_add_file_with_windows_style_path(self, minimal_config_file):
        """Test add_file with Windows-style path separators."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # os.path.basename should handle this correctly
        drs_obj.add_file("C:\\Users\\test\\tas\\data.nc")

        # The result depends on the platform, but basename should extract something
        assert len(drs_obj.files) == 1

    def test_add_file_with_multiple_extensions(self, minimal_config_file):
        """Test add_file with filename having multiple extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.tar.gz")

        assert "data.tar.gz" in drs_obj.files

    def test_add_file_with_numeric_filename(self, minimal_config_file):
        """Test add_file with numeric filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/12345.nc")

        assert "12345.nc" in drs_obj.files

    def test_add_file_with_dots_in_path(self, minimal_config_file):
        """Test add_file with dots in the directory path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/../test/./tas/data.nc")

        # os.path.basename should return "data.nc"
        assert "data.nc" in drs_obj.files

    def test_add_file_empty_list_initially(self, minimal_config_file):
        """Test that files list is empty initially."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj.files == []

    def test_add_file_with_trailing_slash(self, minimal_config_file):
        """Test add_file behavior with trailing slash (edge case)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # This is an edge case - adding a path with trailing slash
        # os.path.basename returns empty string for paths ending in /
        drs_obj.add_file("/tmp/test/tas/data.nc/")

        # Should add empty string or handle it gracefully
        assert len(drs_obj.files) == 1

    def test_add_file_with_spaces_in_filename(self, minimal_config_file):
        """Test add_file with spaces in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data file.nc")

        assert "data file.nc" in drs_obj.files

    def test_add_file_with_unicode_characters(self, minimal_config_file):
        """Test add_file with unicode characters in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/données_α.nc")

        assert "données_α.nc" in drs_obj.files

    def test_add_file_can_be_called_after_serialization(self, minimal_config_file):
        """Test that add_file works correctly after serialization/deserialization."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # Add a file
        drs_obj.add_file("/tmp/test/tas/file1.nc")

        # Serialize and deserialize
        serialized = drs_obj.serialisable_form()
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_serialisable(serialized)

        # Add another file to the deserialized object
        drs_obj2.add_file("/tmp/test/tas/file2.nc")

        assert len(drs_obj2.files) == 2
        assert "file1.nc" in drs_obj2.files
        assert "file2.nc" in drs_obj2.files

    def test_add_file_with_just_filename(self, minimal_config_file):
        """Test add_file with just a filename (no path)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("data.nc")

        assert "data.nc" in drs_obj.files
        assert len(drs_obj.files) == 1

    def test_add_file_independence_across_objects(self, minimal_config_file):
        """Test that add_file on one object doesn't affect another."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.add_file("/tmp/test/tas/file1.nc")
        drs_obj2.add_file("/tmp/test/tas/file2.nc")

        assert drs_obj1.files == ["file1.nc"]
        assert drs_obj2.files == ["file2.nc"]
        assert drs_obj1.files != drs_obj2.files
