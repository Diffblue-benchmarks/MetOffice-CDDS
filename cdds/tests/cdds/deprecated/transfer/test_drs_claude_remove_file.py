# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the remove_file method in cdds.deprecated.transfer.drs module.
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


class TestRemoveFile:
    """Test the remove_file method."""

    def test_remove_file_removes_existing_file(self, minimal_config_file):
        """Test that remove_file removes an existing file from the list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")
        assert "data.nc" in drs_obj.files

        drs_obj.remove_file("data.nc")
        assert "data.nc" not in drs_obj.files
        assert len(drs_obj.files) == 0

    def test_remove_file_with_full_local_path(self, minimal_config_file):
        """Test remove_file with full local path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")

        # Remove using full path - should extract basename and remove
        drs_obj.remove_file("/tmp/test/tas/data.nc")
        assert "data.nc" not in drs_obj.files

    def test_remove_file_with_full_mass_path(self, minimal_config_file):
        """Test remove_file with full MASS path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("moose:/test/TestProject/tas/data.nc")

        # Remove using full MASS path
        drs_obj.remove_file("moose:/test/TestProject/tas/data.nc")
        assert "data.nc" not in drs_obj.files

    def test_remove_file_with_different_path_than_added(self, minimal_config_file):
        """Test that remove_file works when path differs from add_file path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add with local path
        drs_obj.add_file("/tmp/test/tas/data.nc")

        # Remove with MASS path - basename should match
        drs_obj.remove_file("moose:/test/different/path/data.nc")
        assert "data.nc" not in drs_obj.files

    def test_remove_file_nonexistent_file_no_error(self, minimal_config_file):
        """Test that remove_file does not raise error for nonexistent file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should not raise an error
        drs_obj.remove_file("nonexistent.nc")

        # Files list should still be empty
        assert len(drs_obj.files) == 0

    def test_remove_file_from_multiple_files(self, minimal_config_file):
        """Test removing one file from multiple files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.add_file("/tmp/test/tas/file3.nc")

        drs_obj.remove_file("file2.nc")

        assert len(drs_obj.files) == 2
        assert "file1.nc" in drs_obj.files
        assert "file2.nc" not in drs_obj.files
        assert "file3.nc" in drs_obj.files

    def test_remove_file_removes_only_first_occurrence(self, minimal_config_file):
        """Test that remove_file only removes the first occurrence of a duplicate."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add the same file three times
        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.nc")

        assert len(drs_obj.files) == 3

        # Remove once - should remove only first occurrence
        drs_obj.remove_file("data.nc")

        assert len(drs_obj.files) == 2
        assert drs_obj.files.count("data.nc") == 2

    def test_remove_file_all_duplicates_sequentially(self, minimal_config_file):
        """Test removing all duplicates by calling remove_file multiple times."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.nc")

        # Remove three times
        drs_obj.remove_file("data.nc")
        drs_obj.remove_file("data.nc")
        drs_obj.remove_file("data.nc")

        assert len(drs_obj.files) == 0
        assert "data.nc" not in drs_obj.files

    def test_remove_file_returns_none(self, minimal_config_file):
        """Test that remove_file returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")
        result = drs_obj.remove_file("data.nc")

        assert result is None

    def test_remove_file_does_not_modify_facets(self, minimal_config_file):
        """Test that remove_file does not modify the facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})
        drs_obj.add_file("/tmp/test/tas/data.nc")

        original_facets = drs_obj.facets.copy()

        drs_obj.remove_file("data.nc")

        assert drs_obj.facets == original_facets

    def test_remove_file_does_not_modify_state(self, minimal_config_file):
        """Test that remove_file does not modify the state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.add_file("/tmp/test/tas/data.nc")

        original_state = drs_obj.state

        drs_obj.remove_file("data.nc")

        assert drs_obj.state == original_state

    def test_remove_file_preserves_order(self, minimal_config_file):
        """Test that remove_file preserves the order of remaining files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file_a.nc")
        drs_obj.add_file("/tmp/test/tas/file_b.nc")
        drs_obj.add_file("/tmp/test/tas/file_c.nc")
        drs_obj.add_file("/tmp/test/tas/file_d.nc")

        # Remove file in the middle
        drs_obj.remove_file("file_b.nc")

        assert drs_obj.files == ["file_a.nc", "file_c.nc", "file_d.nc"]

    def test_remove_file_with_long_cmip6_filename(self, cmip6_config_file):
        """Test remove_file with long CMIP6-style filename."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        long_filename = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc"
        drs_obj.add_file(f"/tmp/cmip6/tas/{long_filename}")

        drs_obj.remove_file(long_filename)

        assert long_filename not in drs_obj.files

    def test_remove_file_with_special_characters(self, minimal_config_file):
        """Test remove_file with special characters in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data-file_v2.1.nc")
        drs_obj.remove_file("data-file_v2.1.nc")

        assert "data-file_v2.1.nc" not in drs_obj.files

    def test_remove_file_with_moo_prefix(self, minimal_config_file):
        """Test remove_file with moo: prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("moo:/test/TestProject/tas/data.nc")
        drs_obj.remove_file("moo:/test/TestProject/tas/data.nc")

        assert "data.nc" not in drs_obj.files

    def test_remove_file_with_relative_path(self, minimal_config_file):
        """Test remove_file with relative path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("tas/data.nc")
        drs_obj.remove_file("tas/data.nc")

        assert "data.nc" not in drs_obj.files

    def test_remove_file_multiple_times_same_file(self, minimal_config_file):
        """Test calling remove_file multiple times on the same file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")

        # First removal - should work
        drs_obj.remove_file("data.nc")
        assert "data.nc" not in drs_obj.files

        # Second removal - should not raise error even though file not in list
        drs_obj.remove_file("data.nc")
        assert len(drs_obj.files) == 0

    def test_remove_file_empty_list(self, minimal_config_file):
        """Test remove_file on empty list does not raise error."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Files list is empty
        assert len(drs_obj.files) == 0

        # Should not raise error
        drs_obj.remove_file("nonexistent.nc")

        assert len(drs_obj.files) == 0

    def test_remove_file_with_nc_extension(self, minimal_config_file):
        """Test remove_file with .nc extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.remove_file("data.nc")

        assert "data.nc" not in drs_obj.files

    def test_remove_file_with_pp_extension(self, minimal_config_file):
        """Test remove_file with .pp extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.pp")
        drs_obj.remove_file("data.pp")

        assert "data.pp" not in drs_obj.files

    def test_remove_file_without_extension(self, minimal_config_file):
        """Test remove_file with filename without extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/datafile")
        drs_obj.remove_file("datafile")

        assert "datafile" not in drs_obj.files

    def test_remove_file_with_multiple_extensions(self, minimal_config_file):
        """Test remove_file with filename having multiple extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.tar.gz")
        drs_obj.remove_file("data.tar.gz")

        assert "data.tar.gz" not in drs_obj.files

    def test_remove_file_with_numeric_filename(self, minimal_config_file):
        """Test remove_file with numeric filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/12345.nc")
        drs_obj.remove_file("12345.nc")

        assert "12345.nc" not in drs_obj.files

    def test_remove_file_with_spaces_in_filename(self, minimal_config_file):
        """Test remove_file with spaces in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data file.nc")
        drs_obj.remove_file("data file.nc")

        assert "data file.nc" not in drs_obj.files

    def test_remove_file_with_unicode_characters(self, minimal_config_file):
        """Test remove_file with unicode characters in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/données_α.nc")
        drs_obj.remove_file("données_α.nc")

        assert "données_α.nc" not in drs_obj.files

    def test_remove_file_case_sensitive(self, minimal_config_file):
        """Test that remove_file is case-sensitive."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/Data.nc")

        # Try to remove with different case - should not remove
        drs_obj.remove_file("data.nc")

        # Original file should still be there (case didn't match)
        assert "Data.nc" in drs_obj.files
        assert len(drs_obj.files) == 1

    def test_remove_file_with_just_basename(self, minimal_config_file):
        """Test remove_file with just basename (no path)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("data.nc")
        drs_obj.remove_file("data.nc")

        assert "data.nc" not in drs_obj.files

    def test_remove_file_independence_across_objects(self, minimal_config_file):
        """Test that remove_file on one object doesn't affect another."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.add_file("/tmp/test/tas/file1.nc")
        drs_obj2.add_file("/tmp/test/tas/file1.nc")

        # Remove from first object only
        drs_obj1.remove_file("file1.nc")

        assert "file1.nc" not in drs_obj1.files
        assert "file1.nc" in drs_obj2.files

    def test_remove_file_after_serialization(self, minimal_config_file):
        """Test that remove_file works after serialization/deserialization."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        # Serialize and deserialize
        serialized = drs_obj.serialisable_form()
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_serialisable(serialized)

        # Remove a file from the deserialized object
        drs_obj2.remove_file("file1.nc")

        assert len(drs_obj2.files) == 1
        assert "file1.nc" not in drs_obj2.files
        assert "file2.nc" in drs_obj2.files

    def test_remove_file_mixed_add_remove_operations(self, minimal_config_file):
        """Test mixed add and remove operations."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.remove_file("file1.nc")
        drs_obj.add_file("/tmp/test/tas/file3.nc")
        drs_obj.remove_file("file2.nc")
        drs_obj.add_file("/tmp/test/tas/file4.nc")

        assert len(drs_obj.files) == 2
        assert drs_obj.files == ["file3.nc", "file4.nc"]

    def test_remove_file_does_not_affect_physical_files(self, minimal_config_file):
        """Test that remove_file only modifies internal list (documentation check)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add a file to the internal list
        drs_obj.add_file("/tmp/test/tas/data.nc")

        # Remove it from the internal list
        # According to documentation: "does not physically remove the file from local disk or MASS"
        drs_obj.remove_file("data.nc")

        # This test just verifies the method works - it's a metadata operation only
        assert "data.nc" not in drs_obj.files
