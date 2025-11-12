# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
from cdds.common.mass_record import (
    MassRecord,
    filter_records_by_paths,
    get_records_from_stdout,
    set_is_empty_flag
)


class TestMassRecord:
    """Tests for MassRecord class"""

    def test_init_with_directory_media_type(self):
        """Test MassRecord initialization with directory media type"""
        record = MassRecord("/path/to/dir", "D")

        assert record.path == "/path/to/dir"
        assert record.parent == "/path/to"
        assert record.is_dir is True
        assert record.is_not_dir is False
        assert record.is_empty is True
        assert record.not_empty is False

    def test_init_with_file_media_type(self):
        """Test MassRecord initialization with file media type"""
        record = MassRecord("/path/to/file.txt", "F")

        assert record.path == "/path/to/file.txt"
        assert record.parent == "/path/to"
        assert record.is_dir is False
        assert record.is_not_dir is True
        assert record.is_empty is True
        assert record.not_empty is False

    def test_init_with_root_path(self):
        """Test MassRecord initialization with root path"""
        record = MassRecord("/root", "D")

        assert record.path == "/root"
        assert record.parent == ""
        assert record.is_dir is True

    def test_init_with_nested_path(self):
        """Test MassRecord initialization with deeply nested path"""
        record = MassRecord("/a/b/c/d/e/file.txt", "F")

        assert record.path == "/a/b/c/d/e/file.txt"
        assert record.parent == "/a/b/c/d/e"

    def test_path_property(self):
        """Test path property returns correct value"""
        record = MassRecord("/some/path", "D")
        assert record.path == "/some/path"

    def test_parent_property(self):
        """Test parent property returns correct value"""
        record = MassRecord("/some/path/file", "F")
        assert record.parent == "/some/path"

    def test_is_empty_property_default_true(self):
        """Test is_empty property is True by default"""
        record = MassRecord("/path", "D")
        assert record.is_empty is True

    def test_not_empty_property_default_false(self):
        """Test not_empty property is False by default"""
        record = MassRecord("/path", "D")
        assert record.not_empty is False

    def test_set_empty_to_false(self):
        """Test setting empty flag to False"""
        record = MassRecord("/path", "D")
        record.set_empty(False)

        assert record.is_empty is False
        assert record.not_empty is True

    def test_set_empty_to_true(self):
        """Test setting empty flag to True after it was False"""
        record = MassRecord("/path", "D")
        record.set_empty(False)
        record.set_empty(True)

        assert record.is_empty is True
        assert record.not_empty is False

    def test_is_dir_property_for_directory(self):
        """Test is_dir property returns True for directory"""
        record = MassRecord("/dir", "D")
        assert record.is_dir is True

    def test_is_dir_property_for_file(self):
        """Test is_dir property returns False for file"""
        record = MassRecord("/file", "F")
        assert record.is_dir is False

    def test_is_not_dir_property_for_directory(self):
        """Test is_not_dir property returns False for directory"""
        record = MassRecord("/dir", "D")
        assert record.is_not_dir is False

    def test_is_not_dir_property_for_file(self):
        """Test is_not_dir property returns True for file"""
        record = MassRecord("/file", "F")
        assert record.is_not_dir is True

    def test_path_contains_returns_true_when_substring_present(self):
        """Test path_contains returns True when search path is substring"""
        record = MassRecord("/path/to/directory", "D")
        assert record.path_contains("/path/to") is True

    def test_path_contains_returns_true_for_exact_match(self):
        """Test path_contains returns True for exact match"""
        record = MassRecord("/path/to/directory", "D")
        assert record.path_contains("/path/to/directory") is True

    def test_path_contains_returns_false_when_substring_not_present(self):
        """Test path_contains returns False when search path is not substring"""
        record = MassRecord("/path/to/directory", "D")
        assert record.path_contains("/other/path") is False

    def test_path_contains_returns_true_for_partial_match(self):
        """Test path_contains returns True for partial string match"""
        record = MassRecord("/path/to/directory", "D")
        assert record.path_contains("to/dir") is True


class TestFilterRecordsByPaths:
    """Tests for filter_records_by_paths function"""

    def test_filter_with_single_matching_path(self):
        """Test filtering with single search path that matches one record"""
        record1 = MassRecord("/path/to/file1", "F")
        record2 = MassRecord("/other/file2", "F")
        record_map = {
            "/path/to/file1": record1,
            "/other/file2": record2
        }
        search_paths = ["/path/to"]

        result = filter_records_by_paths(record_map, search_paths)

        assert len(result) == 1
        assert "/path/to/file1" in result
        assert "/other/file2" not in result

    def test_filter_with_multiple_matching_paths(self):
        """Test filtering with multiple search paths"""
        record1 = MassRecord("/path/to/file1", "F")
        record2 = MassRecord("/other/file2", "F")
        record3 = MassRecord("/another/file3", "F")
        record_map = {
            "/path/to/file1": record1,
            "/other/file2": record2,
            "/another/file3": record3
        }
        search_paths = ["/path/to", "/other"]

        result = filter_records_by_paths(record_map, search_paths)

        assert len(result) == 2
        assert "/path/to/file1" in result
        assert "/other/file2" in result
        assert "/another/file3" not in result

    def test_filter_with_no_matching_paths(self):
        """Test filtering when no records match search paths"""
        record1 = MassRecord("/path/to/file1", "F")
        record2 = MassRecord("/other/file2", "F")
        record_map = {
            "/path/to/file1": record1,
            "/other/file2": record2
        }
        search_paths = ["/nonexistent"]

        result = filter_records_by_paths(record_map, search_paths)

        assert len(result) == 0

    def test_filter_with_empty_search_paths(self):
        """Test filtering with empty search paths list"""
        record1 = MassRecord("/path/to/file1", "F")
        record_map = {"/path/to/file1": record1}
        search_paths = []

        result = filter_records_by_paths(record_map, search_paths)

        assert len(result) == 0

    def test_filter_with_empty_record_map(self):
        """Test filtering with empty record map"""
        record_map = {}
        search_paths = ["/path/to"]

        result = filter_records_by_paths(record_map, search_paths)

        assert len(result) == 0

    def test_filter_with_overlapping_search_paths(self):
        """Test filtering when multiple search paths match same record"""
        record1 = MassRecord("/path/to/file1", "F")
        record_map = {"/path/to/file1": record1}
        search_paths = ["/path", "/path/to"]

        result = filter_records_by_paths(record_map, search_paths)

        # Should still have only one entry (no duplicates)
        assert len(result) == 1
        assert "/path/to/file1" in result


class TestGetRecordsFromStdout:
    """Tests for get_records_from_stdout function"""

    def test_single_directory_record(self):
        """Test parsing single directory record from stdout"""
        stdout = "D /path/to/dir"

        result = get_records_from_stdout(stdout)

        assert len(result) == 1
        assert "/path/to/dir" in result
        assert result["/path/to/dir"].is_dir is True
        assert result["/path/to/dir"].path == "/path/to/dir"

    def test_single_file_record(self):
        """Test parsing single file record from stdout"""
        stdout = "F /path/to/file.txt"

        result = get_records_from_stdout(stdout)

        assert len(result) == 1
        assert "/path/to/file.txt" in result
        assert result["/path/to/file.txt"].is_not_dir is True
        assert result["/path/to/file.txt"].is_empty is False

    def test_multiple_records(self):
        """Test parsing multiple records from stdout"""
        stdout = "D /path/to/dir\nF /path/to/file1.txt\nF /path/to/file2.txt"

        result = get_records_from_stdout(stdout)

        assert len(result) == 3
        assert "/path/to/dir" in result
        assert "/path/to/file1.txt" in result
        assert "/path/to/file2.txt" in result

    def test_empty_stdout(self):
        """Test parsing empty stdout"""
        stdout = ""

        result = get_records_from_stdout(stdout)

        assert len(result) == 0

    def test_stdout_with_empty_lines(self):
        """Test parsing stdout with empty lines"""
        stdout = "D /path/to/dir\n\nF /path/to/file.txt\n\n"

        result = get_records_from_stdout(stdout)

        assert len(result) == 2
        assert "/path/to/dir" in result
        assert "/path/to/file.txt" in result

    def test_stdout_with_multiple_spaces_between_fields(self):
        """Test parsing stdout with multiple spaces between fields"""
        stdout = "D    /path/to/dir\nF     /path/to/file.txt"

        result = get_records_from_stdout(stdout)

        assert len(result) == 2
        assert "/path/to/dir" in result
        assert "/path/to/file.txt" in result

    def test_with_searched_paths_filter(self):
        """Test parsing with searched_paths filter"""
        stdout = "D /path/to/dir\nF /path/to/file.txt\nF /other/file.txt"

        result = get_records_from_stdout(stdout, searched_paths=["/path/to"])

        assert len(result) == 2
        assert "/path/to/dir" in result
        assert "/path/to/file.txt" in result
        assert "/other/file.txt" not in result

    def test_with_searched_paths_none(self):
        """Test parsing with searched_paths as None"""
        stdout = "D /path/to/dir\nF /path/to/file.txt"

        result = get_records_from_stdout(stdout, searched_paths=None)

        assert len(result) == 2

    def test_nested_directory_structure_empty_flags(self):
        """Test that empty flags are correctly set for nested directory structure"""
        stdout = "D /root\nD /root/empty_dir\nD /root/non_empty_dir\nF /root/non_empty_dir/file.txt"

        result = get_records_from_stdout(stdout)

        # Root should not be empty (contains non_empty_dir with file)
        assert result["/root"].is_empty is False
        # empty_dir should be empty
        assert result["/root/empty_dir"].is_empty is True
        # non_empty_dir should not be empty (contains file)
        assert result["/root/non_empty_dir"].is_empty is False
        # file should not be empty
        assert result["/root/non_empty_dir/file.txt"].is_empty is False


class TestSetIsEmptyFlag:
    """Tests for set_is_empty_flag function"""

    def test_single_file_marks_as_not_empty(self):
        """Test that single file is marked as not empty"""
        record_map = {
            "/file.txt": MassRecord("/file.txt", "F")
        }

        set_is_empty_flag(record_map)

        assert record_map["/file.txt"].is_empty is False

    def test_empty_directory_stays_empty(self):
        """Test that directory with no children stays empty"""
        record_map = {
            "/empty_dir": MassRecord("/empty_dir", "D")
        }

        set_is_empty_flag(record_map)

        assert record_map["/empty_dir"].is_empty is True

    def test_directory_with_file_marked_not_empty(self):
        """Test that directory with file is marked not empty"""
        record_map = {
            "/dir": MassRecord("/dir", "D"),
            "/dir/file.txt": MassRecord("/dir/file.txt", "F")
        }

        set_is_empty_flag(record_map)

        assert record_map["/dir"].is_empty is False
        assert record_map["/dir/file.txt"].is_empty is False

    def test_directory_with_only_empty_subdirectories_stays_empty(self):
        """Test that directory with only empty subdirectories stays empty"""
        record_map = {
            "/parent": MassRecord("/parent", "D"),
            "/parent/empty_child": MassRecord("/parent/empty_child", "D")
        }

        set_is_empty_flag(record_map)

        assert record_map["/parent"].is_empty is True
        assert record_map["/parent/empty_child"].is_empty is True

    def test_nested_directory_with_file_marks_all_parents_not_empty(self):
        """Test that nested directory with file marks all parents not empty"""
        record_map = {
            "/root": MassRecord("/root", "D"),
            "/root/level1": MassRecord("/root/level1", "D"),
            "/root/level1/level2": MassRecord("/root/level1/level2", "D"),
            "/root/level1/level2/file.txt": MassRecord("/root/level1/level2/file.txt", "F")
        }

        set_is_empty_flag(record_map)

        assert record_map["/root"].is_empty is False
        assert record_map["/root/level1"].is_empty is False
        assert record_map["/root/level1/level2"].is_empty is False
        assert record_map["/root/level1/level2/file.txt"].is_empty is False

    def test_directory_with_non_empty_subdirectory_marked_not_empty(self):
        """Test that directory with non-empty subdirectory is marked not empty"""
        record_map = {
            "/parent": MassRecord("/parent", "D"),
            "/parent/child": MassRecord("/parent/child", "D"),
            "/parent/child/file.txt": MassRecord("/parent/child/file.txt", "F")
        }

        set_is_empty_flag(record_map)

        assert record_map["/parent"].is_empty is False
        assert record_map["/parent/child"].is_empty is False

    def test_mixed_empty_and_non_empty_siblings(self):
        """Test mixed empty and non-empty sibling directories"""
        record_map = {
            "/root": MassRecord("/root", "D"),
            "/root/empty_dir": MassRecord("/root/empty_dir", "D"),
            "/root/non_empty_dir": MassRecord("/root/non_empty_dir", "D"),
            "/root/non_empty_dir/file.txt": MassRecord("/root/non_empty_dir/file.txt", "F")
        }

        set_is_empty_flag(record_map)

        assert record_map["/root"].is_empty is False
        assert record_map["/root/empty_dir"].is_empty is True
        assert record_map["/root/non_empty_dir"].is_empty is False

    def test_file_without_parent_in_map(self):
        """Test file without parent in record map"""
        record_map = {
            "/some/deep/path/file.txt": MassRecord("/some/deep/path/file.txt", "F")
        }

        set_is_empty_flag(record_map)

        # Should not raise error, file should be marked not empty
        assert record_map["/some/deep/path/file.txt"].is_empty is False

    def test_non_empty_directory_without_parent_in_map(self):
        """Test non-empty directory without parent in record map"""
        record_map = {
            "/some/deep/path": MassRecord("/some/deep/path", "D"),
            "/some/deep/path/file.txt": MassRecord("/some/deep/path/file.txt", "F")
        }

        set_is_empty_flag(record_map)

        # Should not raise error
        assert record_map["/some/deep/path"].is_empty is False

    def test_empty_record_map(self):
        """Test set_is_empty_flag with empty record map"""
        record_map = {}

        result = set_is_empty_flag(record_map)

        assert result == {}

    def test_collection_type_marked_not_empty(self):
        """Test that collection type (C) is marked not empty"""
        record_map = {
            "/parent": MassRecord("/parent", "D"),
            "/parent/collection": MassRecord("/parent/collection", "C")
        }

        set_is_empty_flag(record_map)

        assert record_map["/parent/collection"].is_empty is False
        assert record_map["/parent"].is_empty is False

    def test_dataset_type_marked_not_empty(self):
        """Test that dataset type (S) is marked not empty"""
        record_map = {
            "/parent": MassRecord("/parent", "D"),
            "/parent/dataset": MassRecord("/parent/dataset", "S")
        }

        set_is_empty_flag(record_map)

        assert record_map["/parent/dataset"].is_empty is False
        assert record_map["/parent"].is_empty is False

    def test_complex_hierarchy_with_multiple_branches(self):
        """Test complex directory hierarchy with multiple branches"""
        record_map = {
            "/root": MassRecord("/root", "D"),
            "/root/branch1": MassRecord("/root/branch1", "D"),
            "/root/branch1/empty": MassRecord("/root/branch1/empty", "D"),
            "/root/branch1/nonempty": MassRecord("/root/branch1/nonempty", "D"),
            "/root/branch1/nonempty/file.txt": MassRecord("/root/branch1/nonempty/file.txt", "F"),
            "/root/branch2": MassRecord("/root/branch2", "D"),
            "/root/branch2/empty": MassRecord("/root/branch2/empty", "D")
        }

        set_is_empty_flag(record_map)

        assert record_map["/root"].is_empty is False
        assert record_map["/root/branch1"].is_empty is False
        assert record_map["/root/branch1/empty"].is_empty is True
        assert record_map["/root/branch1/nonempty"].is_empty is False
        assert record_map["/root/branch2"].is_empty is True
        assert record_map["/root/branch2/empty"].is_empty is True
