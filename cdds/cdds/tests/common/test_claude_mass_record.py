# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.mass_record module.
"""
import pytest

from cdds.common.mass_record import (
    MassRecord,
    get_records_from_stdout,
    filter_records_by_paths,
    set_is_empty_flag
)


class TestMassRecord:
    """Tests for MassRecord class."""

    def test_mass_record_creation_directory(self):
        """Test creating a MassRecord for a directory."""
        record = MassRecord('moose:/crum/path/to/dir', 'D')

        assert record.path == 'moose:/crum/path/to/dir'
        assert record.parent == 'moose:/crum/path/to'
        assert record.is_dir is True
        assert record.is_not_dir is False
        assert record.is_empty is True

    def test_mass_record_creation_file(self):
        """Test creating a MassRecord for a file."""
        record = MassRecord('moose:/crum/path/to/file.nc', 'F')

        assert record.path == 'moose:/crum/path/to/file.nc'
        assert record.parent == 'moose:/crum/path/to'
        assert record.is_dir is False
        assert record.is_not_dir is True
        assert record.is_empty is True  # Default until set_is_empty_flag is called

    def test_mass_record_creation_collection(self):
        """Test creating a MassRecord for a collection."""
        record = MassRecord('moose:/crum/collection/data', 'C')

        assert record.path == 'moose:/crum/collection/data'
        assert record.is_dir is False
        assert record.is_not_dir is True

    def test_mass_record_creation_dataset(self):
        """Test creating a MassRecord for a dataset."""
        record = MassRecord('moose:/crum/dataset/item', 'S')

        assert record.path == 'moose:/crum/dataset/item'
        assert record.is_dir is False
        assert record.is_not_dir is True

    def test_mass_record_parent_root_level(self):
        """Test parent calculation for root-level path."""
        record = MassRecord('moose:/crum', 'D')

        assert record.path == 'moose:/crum'
        assert record.parent == 'moose:'

    def test_mass_record_parent_deep_path(self):
        """Test parent calculation for deeply nested path."""
        record = MassRecord('moose:/crum/a/b/c/d/e/f', 'D')

        assert record.parent == 'moose:/crum/a/b/c/d/e'

    def test_mass_record_path_property(self):
        """Test path property getter."""
        path = 'moose:/crum/test/path'
        record = MassRecord(path, 'D')

        assert record.path == path

    def test_mass_record_parent_property(self):
        """Test parent property getter."""
        record = MassRecord('moose:/crum/parent/child', 'D')

        assert record.parent == 'moose:/crum/parent'

    def test_mass_record_is_empty_property(self):
        """Test is_empty property getter."""
        record = MassRecord('moose:/crum/path', 'D')

        assert record.is_empty is True

    def test_mass_record_not_empty_property(self):
        """Test not_empty property getter."""
        record = MassRecord('moose:/crum/path', 'D')

        assert record.not_empty is False

    def test_mass_record_set_empty_true(self):
        """Test setting empty flag to True."""
        record = MassRecord('moose:/crum/path', 'D')
        record.set_empty(True)

        assert record.is_empty is True
        assert record.not_empty is False

    def test_mass_record_set_empty_false(self):
        """Test setting empty flag to False."""
        record = MassRecord('moose:/crum/path', 'D')
        record.set_empty(False)

        assert record.is_empty is False
        assert record.not_empty is True

    def test_mass_record_is_dir_property(self):
        """Test is_dir property for directory."""
        dir_record = MassRecord('moose:/crum/dir', 'D')
        file_record = MassRecord('moose:/crum/file', 'F')

        assert dir_record.is_dir is True
        assert file_record.is_dir is False

    def test_mass_record_is_not_dir_property(self):
        """Test is_not_dir property."""
        dir_record = MassRecord('moose:/crum/dir', 'D')
        file_record = MassRecord('moose:/crum/file', 'F')

        assert dir_record.is_not_dir is False
        assert file_record.is_not_dir is True

    def test_mass_record_path_contains_exact_match(self):
        """Test path_contains with exact match."""
        record = MassRecord('moose:/crum/path/to/data', 'D')

        assert record.path_contains('moose:/crum/path/to/data') is True

    def test_mass_record_path_contains_partial_match(self):
        """Test path_contains with partial match."""
        record = MassRecord('moose:/crum/path/to/data', 'D')

        assert record.path_contains('path/to') is True
        assert record.path_contains('moose:/crum') is True
        assert record.path_contains('data') is True

    def test_mass_record_path_contains_no_match(self):
        """Test path_contains with no match."""
        record = MassRecord('moose:/crum/path/to/data', 'D')

        assert record.path_contains('other') is False
        assert record.path_contains('moose:/other') is False

    def test_mass_record_path_contains_case_sensitive(self):
        """Test path_contains is case-sensitive."""
        record = MassRecord('moose:/crum/Path/To/Data', 'D')

        assert record.path_contains('Path') is True
        assert record.path_contains('path') is False


class TestGetRecordsFromStdout:
    """Tests for get_records_from_stdout function."""

    def test_get_records_from_stdout_empty(self):
        """Test with empty stdout."""
        result = get_records_from_stdout('')

        assert result == {}

    def test_get_records_from_stdout_single_directory(self):
        """Test parsing stdout with a single directory."""
        stdout = 'D 0 0 0 moose:/crum/test/dir'
        result = get_records_from_stdout(stdout)

        assert len(result) == 1
        assert 'moose:/crum/test/dir' in result
        assert result['moose:/crum/test/dir'].is_dir is True
        assert result['moose:/crum/test/dir'].is_empty is True

    def test_get_records_from_stdout_single_file(self):
        """Test parsing stdout with a single file."""
        stdout = 'F 1024 0 0 moose:/crum/test/file.nc'
        result = get_records_from_stdout(stdout)

        assert len(result) == 1
        assert 'moose:/crum/test/file.nc' in result
        assert result['moose:/crum/test/file.nc'].is_dir is False
        assert result['moose:/crum/test/file.nc'].is_empty is False

    def test_get_records_from_stdout_multiple_records(self):
        """Test parsing stdout with multiple records."""
        stdout = """D 0 0 0 moose:/crum/test/dir1
D 0 0 0 moose:/crum/test/dir2
F 2048 0 0 moose:/crum/test/file.nc"""
        result = get_records_from_stdout(stdout)

        assert len(result) == 3
        assert 'moose:/crum/test/dir1' in result
        assert 'moose:/crum/test/dir2' in result
        assert 'moose:/crum/test/file.nc' in result

    def test_get_records_from_stdout_with_empty_lines(self):
        """Test parsing stdout with empty lines."""
        stdout = """D 0 0 0 moose:/crum/test/dir1

F 1024 0 0 moose:/crum/test/file.nc

"""
        result = get_records_from_stdout(stdout)

        assert len(result) == 2

    def test_get_records_from_stdout_sets_empty_flag(self):
        """Test that empty flag is correctly set for nested directories."""
        stdout = """D 0 0 0 moose:/crum/test
D 0 0 0 moose:/crum/test/empty_dir
D 0 0 0 moose:/crum/test/nonempty_dir
F 1024 0 0 moose:/crum/test/nonempty_dir/file.nc"""
        result = get_records_from_stdout(stdout)

        assert result['moose:/crum/test/empty_dir'].is_empty is True
        assert result['moose:/crum/test/nonempty_dir'].is_empty is False
        assert result['moose:/crum/test'].is_empty is False

    def test_get_records_from_stdout_with_search_paths(self):
        """Test filtering records by search paths."""
        stdout = """D 0 0 0 moose:/crum/test/dir1
D 0 0 0 moose:/crum/test/dir2
D 0 0 0 moose:/crum/other/dir3"""
        result = get_records_from_stdout(stdout, searched_paths=['test'])

        assert len(result) == 2
        assert 'moose:/crum/test/dir1' in result
        assert 'moose:/crum/test/dir2' in result
        assert 'moose:/crum/other/dir3' not in result

    def test_get_records_from_stdout_with_multiple_search_paths(self):
        """Test filtering records by multiple search paths."""
        stdout = """D 0 0 0 moose:/crum/test/dir1
D 0 0 0 moose:/crum/prod/dir2
D 0 0 0 moose:/crum/other/dir3"""
        result = get_records_from_stdout(stdout, searched_paths=['test', 'prod'])

        assert len(result) == 2
        assert 'moose:/crum/test/dir1' in result
        assert 'moose:/crum/prod/dir2' in result
        assert 'moose:/crum/other/dir3' not in result

    def test_get_records_from_stdout_complex_hierarchy(self):
        """Test parsing a complex directory hierarchy."""
        stdout = """D 0 0 0 moose:/crum/root
D 0 0 0 moose:/crum/root/level1
D 0 0 0 moose:/crum/root/level1/level2
F 1024 0 0 moose:/crum/root/level1/level2/file.nc"""
        result = get_records_from_stdout(stdout)

        assert len(result) == 4
        assert result['moose:/crum/root'].is_empty is False
        assert result['moose:/crum/root/level1'].is_empty is False
        assert result['moose:/crum/root/level1/level2'].is_empty is False

    def test_get_records_from_stdout_with_collection(self):
        """Test parsing stdout with collection entries."""
        stdout = """D 0 0 0 moose:/crum/test
C 0 0 0 moose:/crum/test/collection"""
        result = get_records_from_stdout(stdout)

        assert len(result) == 2
        assert result['moose:/crum/test/collection'].is_dir is False
        assert result['moose:/crum/test/collection'].is_not_dir is True


class TestFilterRecordsByPaths:
    """Tests for filter_records_by_paths function."""

    def test_filter_records_by_paths_empty_records(self):
        """Test filtering with empty record map."""
        result = filter_records_by_paths({}, ['test'])

        assert result == {}

    def test_filter_records_by_paths_empty_search_paths(self):
        """Test filtering with empty search paths."""
        records = {
            'moose:/crum/test/dir': MassRecord('moose:/crum/test/dir', 'D')
        }
        result = filter_records_by_paths(records, [])

        assert result == {}

    def test_filter_records_by_paths_single_match(self):
        """Test filtering with single matching path."""
        records = {
            'moose:/crum/test/dir1': MassRecord('moose:/crum/test/dir1', 'D'),
            'moose:/crum/other/dir2': MassRecord('moose:/crum/other/dir2', 'D')
        }
        result = filter_records_by_paths(records, ['test'])

        assert len(result) == 1
        assert 'moose:/crum/test/dir1' in result
        assert 'moose:/crum/other/dir2' not in result

    def test_filter_records_by_paths_multiple_matches(self):
        """Test filtering with multiple matching paths."""
        records = {
            'moose:/crum/test/dir1': MassRecord('moose:/crum/test/dir1', 'D'),
            'moose:/crum/test/dir2': MassRecord('moose:/crum/test/dir2', 'D'),
            'moose:/crum/other/dir3': MassRecord('moose:/crum/other/dir3', 'D')
        }
        result = filter_records_by_paths(records, ['test'])

        assert len(result) == 2
        assert 'moose:/crum/test/dir1' in result
        assert 'moose:/crum/test/dir2' in result

    def test_filter_records_by_paths_multiple_search_paths(self):
        """Test filtering with multiple search paths."""
        records = {
            'moose:/crum/test/dir1': MassRecord('moose:/crum/test/dir1', 'D'),
            'moose:/crum/prod/dir2': MassRecord('moose:/crum/prod/dir2', 'D'),
            'moose:/crum/other/dir3': MassRecord('moose:/crum/other/dir3', 'D')
        }
        result = filter_records_by_paths(records, ['test', 'prod'])

        assert len(result) == 2
        assert 'moose:/crum/test/dir1' in result
        assert 'moose:/crum/prod/dir2' in result
        assert 'moose:/crum/other/dir3' not in result

    def test_filter_records_by_paths_no_matches(self):
        """Test filtering with no matches."""
        records = {
            'moose:/crum/test/dir1': MassRecord('moose:/crum/test/dir1', 'D'),
            'moose:/crum/test/dir2': MassRecord('moose:/crum/test/dir2', 'D')
        }
        result = filter_records_by_paths(records, ['nonexistent'])

        assert result == {}

    def test_filter_records_by_paths_partial_match(self):
        """Test filtering with partial path matches."""
        records = {
            'moose:/crum/path/to/data': MassRecord('moose:/crum/path/to/data', 'D'),
            'moose:/crum/other/location': MassRecord('moose:/crum/other/location', 'D')
        }
        result = filter_records_by_paths(records, ['path/to'])

        assert len(result) == 1
        assert 'moose:/crum/path/to/data' in result


class TestSetIsEmptyFlag:
    """Tests for set_is_empty_flag function."""

    def test_set_is_empty_flag_empty_map(self):
        """Test with empty record map."""
        result = set_is_empty_flag({})

        assert result == {}

    def test_set_is_empty_flag_single_file(self):
        """Test with single file record."""
        records = {
            'moose:/crum/test/file.nc': MassRecord('moose:/crum/test/file.nc', 'F')
        }
        result = set_is_empty_flag(records)

        assert result['moose:/crum/test/file.nc'].is_empty is False

    def test_set_is_empty_flag_single_empty_directory(self):
        """Test with single empty directory."""
        records = {
            'moose:/crum/test/empty': MassRecord('moose:/crum/test/empty', 'D')
        }
        result = set_is_empty_flag(records)

        assert result['moose:/crum/test/empty'].is_empty is True

    def test_set_is_empty_flag_directory_with_file(self):
        """Test directory containing a file."""
        records = {
            'moose:/crum/test': MassRecord('moose:/crum/test', 'D'),
            'moose:/crum/test/file.nc': MassRecord('moose:/crum/test/file.nc', 'F')
        }
        result = set_is_empty_flag(records)

        assert result['moose:/crum/test'].is_empty is False
        assert result['moose:/crum/test/file.nc'].is_empty is False

    def test_set_is_empty_flag_directory_with_subdirectory(self):
        """Test directory containing a subdirectory with file."""
        records = {
            'moose:/crum/test': MassRecord('moose:/crum/test', 'D'),
            'moose:/crum/test/subdir': MassRecord('moose:/crum/test/subdir', 'D'),
            'moose:/crum/test/subdir/file.nc': MassRecord('moose:/crum/test/subdir/file.nc', 'F')
        }
        result = set_is_empty_flag(records)

        assert result['moose:/crum/test'].is_empty is False
        assert result['moose:/crum/test/subdir'].is_empty is False
        assert result['moose:/crum/test/subdir/file.nc'].is_empty is False

    def test_set_is_empty_flag_mixed_empty_and_nonempty(self):
        """Test with mix of empty and non-empty directories."""
        records = {
            'moose:/crum/test': MassRecord('moose:/crum/test', 'D'),
            'moose:/crum/test/empty': MassRecord('moose:/crum/test/empty', 'D'),
            'moose:/crum/test/nonempty': MassRecord('moose:/crum/test/nonempty', 'D'),
            'moose:/crum/test/nonempty/file.nc': MassRecord('moose:/crum/test/nonempty/file.nc', 'F')
        }
        result = set_is_empty_flag(records)

        assert result['moose:/crum/test'].is_empty is False
        assert result['moose:/crum/test/empty'].is_empty is True
        assert result['moose:/crum/test/nonempty'].is_empty is False

    def test_set_is_empty_flag_deep_hierarchy(self):
        """Test with deeply nested hierarchy."""
        records = {
            'moose:/crum/a': MassRecord('moose:/crum/a', 'D'),
            'moose:/crum/a/b': MassRecord('moose:/crum/a/b', 'D'),
            'moose:/crum/a/b/c': MassRecord('moose:/crum/a/b/c', 'D'),
            'moose:/crum/a/b/c/file.nc': MassRecord('moose:/crum/a/b/c/file.nc', 'F')
        }
        result = set_is_empty_flag(records)

        assert result['moose:/crum/a'].is_empty is False
        assert result['moose:/crum/a/b'].is_empty is False
        assert result['moose:/crum/a/b/c'].is_empty is False

    def test_set_is_empty_flag_collection_marks_parent_nonempty(self):
        """Test that collections mark parent directory as non-empty."""
        records = {
            'moose:/crum/test': MassRecord('moose:/crum/test', 'D'),
            'moose:/crum/test/collection': MassRecord('moose:/crum/test/collection', 'C')
        }
        result = set_is_empty_flag(records)

        assert result['moose:/crum/test'].is_empty is False
        assert result['moose:/crum/test/collection'].is_empty is False

    def test_set_is_empty_flag_dataset_marks_parent_nonempty(self):
        """Test that datasets mark parent directory as non-empty."""
        records = {
            'moose:/crum/test': MassRecord('moose:/crum/test', 'D'),
            'moose:/crum/test/dataset': MassRecord('moose:/crum/test/dataset', 'S')
        }
        result = set_is_empty_flag(records)

        assert result['moose:/crum/test'].is_empty is False
        assert result['moose:/crum/test/dataset'].is_empty is False
