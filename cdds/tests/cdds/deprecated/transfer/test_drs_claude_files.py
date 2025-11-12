# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the files property in cdds.deprecated.transfer.drs module.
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


class TestFiles:
    """Test the files property."""

    def test_files_initially_empty_list(self, minimal_config_file):
        """Test that files is initially an empty list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj.files == []
        assert isinstance(drs_obj.files, list)

    def test_files_is_property_not_method(self, minimal_config_file):
        """Test that files is accessed as a property, not a method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Access without parentheses
        result = drs_obj.files

        # Verify it's a property
        assert isinstance(type(drs_obj).files, property)

    def test_files_returns_list(self, minimal_config_file):
        """Test that files returns a list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj.files
        assert isinstance(result, list)

    def test_files_after_adding_one_file(self, minimal_config_file):
        """Test files after adding one file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")

        assert len(drs_obj.files) == 1
        assert "data.nc" in drs_obj.files

    def test_files_after_adding_multiple_files(self, minimal_config_file):
        """Test files after adding multiple files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.add_file("/tmp/test/tas/file3.nc")

        assert len(drs_obj.files) == 3
        assert "file1.nc" in drs_obj.files
        assert "file2.nc" in drs_obj.files
        assert "file3.nc" in drs_obj.files

    def test_files_after_removing_file(self, minimal_config_file):
        """Test files after removing a file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.remove_file("file1.nc")

        assert len(drs_obj.files) == 1
        assert "file1.nc" not in drs_obj.files
        assert "file2.nc" in drs_obj.files

    def test_files_is_read_only_property(self, minimal_config_file):
        """Test that files property itself cannot be assigned to."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Attempting to set the property should raise AttributeError
        with pytest.raises(AttributeError):
            drs_obj.files = ["file1.nc", "file2.nc"]

    def test_files_preserves_order(self, minimal_config_file):
        """Test that files preserves the order files were added."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file_a.nc")
        drs_obj.add_file("/tmp/test/tas/file_b.nc")
        drs_obj.add_file("/tmp/test/tas/file_c.nc")

        assert drs_obj.files == ["file_a.nc", "file_b.nc", "file_c.nc"]

    def test_files_does_not_modify_other_properties(self, minimal_config_file):
        """Test that accessing files does not modify other properties."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        original_facets = dict(drs_obj.facets)
        original_state = drs_obj.state

        # Access files multiple times
        _ = drs_obj.files
        _ = drs_obj.files
        _ = drs_obj.files

        assert drs_obj.facets == original_facets
        assert drs_obj.state == original_state

    def test_files_returns_consistent_reference(self, minimal_config_file):
        """Test that files returns consistent value on multiple accesses."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.add_file("/tmp/test/tas/data.nc")

        files1 = drs_obj.files
        files2 = drs_obj.files
        files3 = drs_obj.files

        assert files1 == files2 == files3

    def test_files_independence_across_objects(self, minimal_config_file):
        """Test that files are independent across different DRS objects."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.add_file("/tmp/test/tas/file1.nc")
        drs_obj2.add_file("/tmp/test/tas/file2.nc")

        assert drs_obj1.files == ["file1.nc"]
        assert drs_obj2.files == ["file2.nc"]
        assert drs_obj1.files != drs_obj2.files

    def test_files_after_serialization_roundtrip(self, minimal_config_file):
        """Test that files are preserved after serialization/deserialization."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})
        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        # Serialize and deserialize
        serialised_form = drs_obj.serialisable_form()
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_serialisable(serialised_form)

        assert drs_obj2.files == ["file1.nc", "file2.nc"]

    def test_files_with_cmip6_configuration(self, cmip6_config_file):
        """Test files with CMIP6 configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.add_file("/tmp/cmip6/tas/data.nc")

        assert "data.nc" in drs_obj.files

    def test_files_from_serialisable_with_files(self, minimal_config_file):
        """Test files when loading from serialisable with files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "files": ["file1.nc", "file2.nc", "file3.nc"]
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert len(drs_obj.files) == 3
        assert drs_obj.files == ["file1.nc", "file2.nc", "file3.nc"]

    def test_files_from_serialisable_without_files(self, minimal_config_file):
        """Test files when serialisable doesn't contain files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"}
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        # Files should remain empty list
        assert drs_obj.files == []

    def test_files_can_be_iterated(self, minimal_config_file):
        """Test that files list can be iterated."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.add_file("/tmp/test/tas/file3.nc")

        files_list = []
        for file in drs_obj.files:
            files_list.append(file)

        assert files_list == ["file1.nc", "file2.nc", "file3.nc"]

    def test_files_supports_list_methods(self, minimal_config_file):
        """Test that files list supports standard list methods."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        files = drs_obj.files

        # Test list methods
        assert len(files) == 2
        assert files[0] == "file1.nc"
        assert files[1] == "file2.nc"
        assert "file1.nc" in files
        assert "file3.nc" not in files
        assert files.count("file1.nc") == 1
        assert files.index("file2.nc") == 1

    def test_files_with_duplicates(self, minimal_config_file):
        """Test files when duplicates are added."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.nc")

        assert len(drs_obj.files) == 3
        assert drs_obj.files.count("data.nc") == 3

    def test_files_after_removing_all(self, minimal_config_file):
        """Test files after removing all files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.remove_file("file1.nc")
        drs_obj.remove_file("file2.nc")

        assert drs_obj.files == []

    def test_files_with_different_extensions(self, minimal_config_file):
        """Test files with different file extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")
        drs_obj.add_file("/tmp/test/tas/data.pp")
        drs_obj.add_file("/tmp/test/tas/data.tar.gz")

        assert len(drs_obj.files) == 3
        assert "data.nc" in drs_obj.files
        assert "data.pp" in drs_obj.files
        assert "data.tar.gz" in drs_obj.files

    def test_files_contains_basenames_only(self, minimal_config_file):
        """Test that files contains only basenames, not full paths."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/very/long/path/to/file/data.nc")

        assert drs_obj.files == ["data.nc"]
        assert "/very/long/path/to/file/data.nc" not in drs_obj.files

    def test_files_empty_is_falsy(self, minimal_config_file):
        """Test that empty files list is falsy."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert not drs_obj.files  # Empty list is falsy

    def test_files_non_empty_is_truthy(self, minimal_config_file):
        """Test that non-empty files list is truthy."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data.nc")

        assert drs_obj.files  # Non-empty list is truthy

    def test_files_with_long_cmip6_filenames(self, cmip6_config_file):
        """Test files with long CMIP6-style filenames."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        long_filename1 = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc"
        long_filename2 = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_195001-201412.nc"

        drs_obj.add_file(f"/tmp/cmip6/tas/{long_filename1}")
        drs_obj.add_file(f"/tmp/cmip6/tas/{long_filename2}")

        assert len(drs_obj.files) == 2
        assert long_filename1 in drs_obj.files
        assert long_filename2 in drs_obj.files

    def test_files_with_special_characters(self, minimal_config_file):
        """Test files with special characters in filenames."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/data-file_v2.1.nc")
        drs_obj.add_file("/tmp/test/tas/file with spaces.nc")

        assert "data-file_v2.1.nc" in drs_obj.files
        assert "file with spaces.nc" in drs_obj.files

    def test_files_returns_internal_list_reference(self, minimal_config_file):
        """Test that files returns reference to internal list (not a copy)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.add_file("/tmp/test/tas/data.nc")

        files1 = drs_obj.files
        files2 = drs_obj.files

        # They should be the same object (same id)
        assert files1 is files2

    def test_files_provides_list_interface(self, minimal_config_file):
        """Test that files provides full list interface."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        files = drs_obj.files

        # Test list interface
        assert len(files) == 2
        assert bool(files) is True  # Non-empty list is truthy
        assert str(files)  # Should have string representation
        assert repr(files)  # Should have repr

    def test_files_can_be_sliced(self, minimal_config_file):
        """Test that files list can be sliced."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.add_file("/tmp/test/tas/file3.nc")

        files = drs_obj.files

        assert files[0:2] == ["file1.nc", "file2.nc"]
        assert files[1:] == ["file2.nc", "file3.nc"]
        assert files[-1] == "file3.nc"

    def test_files_mixed_add_remove_operations(self, minimal_config_file):
        """Test files with mixed add and remove operations."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        drs_obj.remove_file("file1.nc")
        drs_obj.add_file("/tmp/test/tas/file3.nc")
        drs_obj.remove_file("file2.nc")
        drs_obj.add_file("/tmp/test/tas/file4.nc")

        assert drs_obj.files == ["file3.nc", "file4.nc"]

    def test_files_accessible_in_various_contexts(self, minimal_config_file):
        """Test that files is accessible in various usage contexts."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        # Direct access
        files1 = drs_obj.files

        # Access in condition
        if drs_obj.files:
            files2 = drs_obj.files

        # Access in iteration
        for file in drs_obj.files:
            pass

        # All should work and return same list
        assert files1 == files2
        assert "file1.nc" in files1

    def test_files_reflects_state_changes(self, minimal_config_file):
        """Test that files property reflects changes to the file list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Initially empty
        assert drs_obj.files == []

        # Add a file
        drs_obj.add_file("/tmp/test/tas/file1.nc")
        assert drs_obj.files == ["file1.nc"]

        # Add another file
        drs_obj.add_file("/tmp/test/tas/file2.nc")
        assert drs_obj.files == ["file1.nc", "file2.nc"]

        # Remove a file
        drs_obj.remove_file("file1.nc")
        assert drs_obj.files == ["file2.nc"]
