# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.io module.
"""
import json
import os
import tempfile
import pytest

from cdds.common.io import read_json, write_json, delete_file, write_into_temp_file


class TestReadJson:
    """Tests for read_json function."""

    def test_read_json_simple_dict(self, tmp_path):
        """Test reading a simple JSON dictionary."""
        test_file = tmp_path / "test.json"
        test_data = {"key": "value", "number": 42}

        with open(test_file, 'w') as f:
            json.dump(test_data, f)

        result = read_json(str(test_file))
        assert result == test_data

    def test_read_json_nested_dict(self, tmp_path):
        """Test reading nested JSON structures."""
        test_file = tmp_path / "nested.json"
        test_data = {
            "level1": {
                "level2": {
                    "level3": "deep_value"
                },
                "list": [1, 2, 3]
            }
        }

        with open(test_file, 'w') as f:
            json.dump(test_data, f)

        result = read_json(str(test_file))
        assert result == test_data
        assert result["level1"]["level2"]["level3"] == "deep_value"

    def test_read_json_with_various_types(self, tmp_path):
        """Test reading JSON with various data types."""
        test_file = tmp_path / "types.json"
        test_data = {
            "string": "text",
            "integer": 123,
            "float": 45.67,
            "boolean": True,
            "null": None,
            "array": [1, 2, 3],
            "object": {"nested": "value"}
        }

        with open(test_file, 'w') as f:
            json.dump(test_data, f)

        result = read_json(str(test_file))
        assert result == test_data

    def test_read_json_empty_dict(self, tmp_path):
        """Test reading an empty JSON dictionary."""
        test_file = tmp_path / "empty.json"

        with open(test_file, 'w') as f:
            json.dump({}, f)

        result = read_json(str(test_file))
        assert result == {}

    def test_read_json_file_not_found(self):
        """Test that FileNotFoundError is raised for non-existent file."""
        with pytest.raises(FileNotFoundError):
            read_json("/nonexistent/path/file.json")

    def test_read_json_invalid_json(self, tmp_path):
        """Test that JSONDecodeError is raised for invalid JSON."""
        test_file = tmp_path / "invalid.json"

        with open(test_file, 'w') as f:
            f.write("This is not valid JSON {")

        with pytest.raises(json.JSONDecodeError):
            read_json(str(test_file))


class TestWriteJson:
    """Tests for write_json function."""

    def test_write_json_simple_dict(self, tmp_path):
        """Test writing a simple JSON dictionary."""
        test_file = tmp_path / "output.json"
        test_data = {"key": "value", "number": 42}

        write_json(str(test_file), test_data)

        # Verify file was created and content is correct
        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == test_data

    def test_write_json_default_formatting(self, tmp_path):
        """Test default formatting (indent=2, sort_keys=True)."""
        test_file = tmp_path / "formatted.json"
        test_data = {"z_key": "last", "a_key": "first", "m_key": "middle"}

        write_json(str(test_file), test_data)

        # Read raw content to check formatting
        with open(test_file, 'r') as f:
            content = f.read()

        # Check that keys are sorted (a before m before z)
        assert content.index("a_key") < content.index("m_key") < content.index("z_key")
        # Check indentation exists
        assert "  " in content

    def test_write_json_custom_indent(self, tmp_path):
        """Test custom indentation."""
        test_file = tmp_path / "indent.json"
        test_data = {"key": {"nested": "value"}}

        write_json(str(test_file), test_data, indent=4)

        with open(test_file, 'r') as f:
            content = f.read()

        # Check for 4-space indentation
        assert "    " in content

    def test_write_json_no_sort_keys(self, tmp_path):
        """Test writing without sorting keys."""
        test_file = tmp_path / "unsorted.json"
        # Use a list of tuples to maintain order
        test_data = {"z": 1, "a": 2, "m": 3}

        write_json(str(test_file), test_data, sort_keys=False)

        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == test_data

    def test_write_json_custom_separators(self, tmp_path):
        """Test custom separators."""
        test_file = tmp_path / "separators.json"
        test_data = {"key1": "value1", "key2": "value2"}

        write_json(str(test_file), test_data, separators=(', ', ': '))

        with open(test_file, 'r') as f:
            content = f.read()

        # Check for space after colon and comma
        assert ': ' in content
        assert ', ' in content

    def test_write_json_nested_structures(self, tmp_path):
        """Test writing nested structures."""
        test_file = tmp_path / "nested.json"
        test_data = {
            "level1": {
                "level2": {
                    "level3": [1, 2, 3]
                }
            }
        }

        write_json(str(test_file), test_data)

        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == test_data

    def test_write_json_overwrites_existing(self, tmp_path):
        """Test that write_json overwrites existing files."""
        test_file = tmp_path / "overwrite.json"

        # Write initial data
        write_json(str(test_file), {"old": "data"})

        # Overwrite with new data
        new_data = {"new": "data"}
        write_json(str(test_file), new_data)

        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == new_data
        assert "old" not in result


class TestDeleteFile:
    """Tests for delete_file function."""

    def test_delete_existing_file(self, tmp_path):
        """Test deleting an existing file."""
        test_file = tmp_path / "to_delete.txt"
        test_file.write_text("content")

        assert test_file.exists()
        delete_file(str(test_file))
        assert not test_file.exists()

    def test_delete_nonexistent_file(self, tmp_path):
        """Test deleting a file that doesn't exist (should not raise error)."""
        test_file = tmp_path / "nonexistent.txt"

        # Should not raise an error
        delete_file(str(test_file))
        assert not test_file.exists()

    def test_delete_file_with_content(self, tmp_path):
        """Test deleting a file with content."""
        test_file = tmp_path / "with_content.txt"
        test_file.write_text("Some content to delete")

        assert test_file.exists()
        delete_file(str(test_file))
        assert not test_file.exists()


class TestWriteIntoTempFile:
    """Tests for write_into_temp_file function."""

    def test_write_string_to_temp_file(self):
        """Test writing a string to a temporary file."""
        test_data = "This is test data"

        file_path = write_into_temp_file(test_data)

        try:
            assert os.path.exists(file_path)
            with open(file_path, 'r') as f:
                content = f.read()
            assert content == test_data
        finally:
            # Clean up
            if os.path.exists(file_path):
                os.remove(file_path)

    def test_write_number_to_temp_file(self):
        """Test writing a number to a temporary file (converted to string)."""
        test_data = 12345

        file_path = write_into_temp_file(test_data)

        try:
            assert os.path.exists(file_path)
            with open(file_path, 'r') as f:
                content = f.read()
            assert content == str(test_data)
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

    def test_write_multiline_to_temp_file(self):
        """Test writing multiline content to a temporary file."""
        test_data = "Line 1\nLine 2\nLine 3"

        file_path = write_into_temp_file(test_data)

        try:
            assert os.path.exists(file_path)
            with open(file_path, 'r') as f:
                content = f.read()
            assert content == test_data
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

    def test_write_empty_string_to_temp_file(self):
        """Test writing an empty string to a temporary file."""
        test_data = ""

        file_path = write_into_temp_file(test_data)

        try:
            assert os.path.exists(file_path)
            with open(file_path, 'r') as f:
                content = f.read()
            assert content == test_data
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

    def test_temp_file_path_is_string(self):
        """Test that the returned path is a string."""
        file_path = write_into_temp_file("data")

        try:
            assert isinstance(file_path, str)
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

    def test_multiple_temp_files_unique(self):
        """Test that multiple calls create different files."""
        file_path1 = write_into_temp_file("data1")
        file_path2 = write_into_temp_file("data2")

        try:
            assert file_path1 != file_path2
            assert os.path.exists(file_path1)
            assert os.path.exists(file_path2)
        finally:
            for path in [file_path1, file_path2]:
                if os.path.exists(path):
                    os.remove(path)
