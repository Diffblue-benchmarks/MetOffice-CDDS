# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import json
import os
import tempfile
from unittest.mock import patch, mock_open
from cdds.common.io import read_json, write_json, delete_file, write_into_temp_file


class TestReadJson:
    """Tests for read_json function"""

    def test_read_simple_json(self, tmp_path):
        """Test reading a simple JSON file"""
        # Create a test JSON file
        test_file = tmp_path / "test.json"
        test_data = {"key": "value", "number": 42}
        test_file.write_text(json.dumps(test_data))

        # Read the JSON file
        result = read_json(str(test_file))

        # Verify the data
        assert result == test_data

    def test_read_nested_json(self, tmp_path):
        """Test reading a nested JSON structure"""
        # Create a test JSON file with nested data
        test_file = tmp_path / "nested.json"
        test_data = {
            "level1": {
                "level2": {
                    "level3": "deep value"
                },
                "array": [1, 2, 3]
            }
        }
        test_file.write_text(json.dumps(test_data))

        # Read the JSON file
        result = read_json(str(test_file))

        # Verify the nested structure
        assert result == test_data
        assert result["level1"]["level2"]["level3"] == "deep value"
        assert result["level1"]["array"] == [1, 2, 3]

    def test_read_empty_json_object(self, tmp_path):
        """Test reading an empty JSON object"""
        # Create an empty JSON file
        test_file = tmp_path / "empty.json"
        test_file.write_text("{}")

        # Read the JSON file
        result = read_json(str(test_file))

        # Verify it's an empty dict
        assert result == {}

    def test_read_json_with_various_types(self, tmp_path):
        """Test reading JSON with various data types"""
        # Create a JSON file with different types
        test_file = tmp_path / "types.json"
        test_data = {
            "string": "text",
            "integer": 123,
            "float": 45.67,
            "boolean": True,
            "null": None,
            "array": [1, "two", 3.0, False],
            "object": {"nested": "value"}
        }
        test_file.write_text(json.dumps(test_data))

        # Read the JSON file
        result = read_json(str(test_file))

        # Verify all types are preserved
        assert result == test_data
        assert isinstance(result["string"], str)
        assert isinstance(result["integer"], int)
        assert isinstance(result["float"], float)
        assert isinstance(result["boolean"], bool)
        assert result["null"] is None

    def test_read_json_file_not_found(self, tmp_path):
        """Test reading a non-existent JSON file raises error"""
        non_existent_file = tmp_path / "does_not_exist.json"

        # Attempt to read non-existent file
        with pytest.raises(FileNotFoundError):
            read_json(str(non_existent_file))

    def test_read_invalid_json(self, tmp_path):
        """Test reading an invalid JSON file raises error"""
        # Create a file with invalid JSON
        test_file = tmp_path / "invalid.json"
        test_file.write_text("{invalid json content")

        # Attempt to read invalid JSON
        with pytest.raises(json.JSONDecodeError):
            read_json(str(test_file))


class TestWriteJson:
    """Tests for write_json function"""

    def test_write_simple_json(self, tmp_path):
        """Test writing a simple JSON file"""
        test_file = tmp_path / "output.json"
        test_data = {"key": "value", "number": 42}

        # Write the JSON file
        write_json(str(test_file), test_data)

        # Verify the file exists and contains correct data
        assert test_file.exists()
        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == test_data

    def test_write_json_with_default_formatting(self, tmp_path):
        """Test write_json uses default formatting (indent=2, sort_keys=True)"""
        test_file = tmp_path / "formatted.json"
        test_data = {"zebra": "last", "apple": "first", "middle": "value"}

        # Write with default parameters
        write_json(str(test_file), test_data)

        # Read and verify formatting
        content = test_file.read_text()

        # Check that keys are sorted (apple should come before zebra)
        apple_pos = content.find('"apple"')
        zebra_pos = content.find('"zebra"')
        assert apple_pos < zebra_pos

        # Check indentation (should have 2 spaces)
        assert '  "apple"' in content

    def test_write_json_custom_indent(self, tmp_path):
        """Test writing JSON with custom indentation"""
        test_file = tmp_path / "custom_indent.json"
        test_data = {"key": "value"}

        # Write with indent=4
        write_json(str(test_file), test_data, indent=4)

        # Verify custom indentation
        content = test_file.read_text()
        assert '    "key"' in content

    def test_write_json_no_sort_keys(self, tmp_path):
        """Test writing JSON without sorting keys"""
        test_file = tmp_path / "unsorted.json"
        # Use a simple dict to test sort_keys parameter
        test_data = {"zebra": "last", "apple": "first"}

        # Write with sort_keys=False
        write_json(str(test_file), test_data, sort_keys=False)

        # Verify the file was written
        assert test_file.exists()
        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == test_data

    def test_write_json_custom_separators(self, tmp_path):
        """Test writing JSON with custom separators"""
        test_file = tmp_path / "custom_sep.json"
        test_data = {"key": "value", "num": 123}

        # Write with custom separators
        write_json(str(test_file), test_data, separators=(', ', ': '))

        # Verify the file contains spaces after separators
        content = test_file.read_text()
        assert ': ' in content
        assert ', ' in content or ',\n' in content  # May have newline instead of space

    def test_write_json_nested_structure(self, tmp_path):
        """Test writing nested JSON structure"""
        test_file = tmp_path / "nested_output.json"
        test_data = {
            "level1": {
                "level2": {
                    "level3": "deep"
                },
                "array": [1, 2, 3]
            }
        }

        # Write nested structure
        write_json(str(test_file), test_data)

        # Verify structure is preserved
        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == test_data

    def test_write_json_overwrite_existing(self, tmp_path):
        """Test that writing overwrites existing file"""
        test_file = tmp_path / "overwrite.json"

        # Write initial data
        initial_data = {"old": "data"}
        write_json(str(test_file), initial_data)

        # Overwrite with new data
        new_data = {"new": "data"}
        write_json(str(test_file), new_data)

        # Verify only new data exists
        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == new_data
        assert "old" not in result

    def test_write_json_empty_dict(self, tmp_path):
        """Test writing an empty dictionary"""
        test_file = tmp_path / "empty_output.json"
        test_data = {}

        # Write empty dict
        write_json(str(test_file), test_data)

        # Verify empty dict was written
        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == {}

    def test_write_json_with_kwargs(self, tmp_path):
        """Test writing JSON with additional kwargs passed to json.dump"""
        test_file = tmp_path / "kwargs.json"
        test_data = {"key": "value"}

        # Write with ensure_ascii=False as additional kwarg
        write_json(str(test_file), test_data, ensure_ascii=False)

        # Verify the file was written
        assert test_file.exists()
        with open(test_file, 'r') as f:
            result = json.load(f)
        assert result == test_data


class TestDeleteFile:
    """Tests for delete_file function"""

    def test_delete_existing_file(self, tmp_path):
        """Test deleting an existing file"""
        # Create a test file
        test_file = tmp_path / "to_delete.txt"
        test_file.write_text("content")
        assert test_file.exists()

        # Delete the file
        delete_file(str(test_file))

        # Verify the file no longer exists
        assert not test_file.exists()

    def test_delete_non_existent_file(self, tmp_path):
        """Test deleting a non-existent file does not raise error"""
        non_existent_file = tmp_path / "does_not_exist.txt"
        assert not non_existent_file.exists()

        # Should not raise an error
        delete_file(str(non_existent_file))

        # Still should not exist
        assert not non_existent_file.exists()

    def test_delete_file_multiple_times(self, tmp_path):
        """Test deleting the same file path multiple times"""
        test_file = tmp_path / "delete_multiple.txt"
        test_file.write_text("content")

        # Delete the file
        delete_file(str(test_file))
        assert not test_file.exists()

        # Delete again (should not raise error)
        delete_file(str(test_file))
        assert not test_file.exists()

    def test_delete_empty_file(self, tmp_path):
        """Test deleting an empty file"""
        test_file = tmp_path / "empty.txt"
        test_file.write_text("")
        assert test_file.exists()

        # Delete the empty file
        delete_file(str(test_file))

        # Verify deletion
        assert not test_file.exists()

    def test_delete_json_file(self, tmp_path):
        """Test deleting a JSON file"""
        test_file = tmp_path / "delete.json"
        test_file.write_text('{"key": "value"}')
        assert test_file.exists()

        # Delete the JSON file
        delete_file(str(test_file))

        # Verify deletion
        assert not test_file.exists()


class TestWriteIntoTempFile:
    """Tests for write_into_temp_file function"""

    def test_write_string_to_temp_file(self):
        """Test writing a string to a temporary file"""
        test_data = "test string content"

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify file exists
            assert os.path.exists(temp_path)

            # Verify content
            with open(temp_path, 'r') as f:
                content = f.read()
            assert content == test_data
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_write_integer_to_temp_file(self):
        """Test writing an integer to a temporary file (converts to string)"""
        test_data = 12345

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify file exists
            assert os.path.exists(temp_path)

            # Verify content is string representation
            with open(temp_path, 'r') as f:
                content = f.read()
            assert content == "12345"
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_write_float_to_temp_file(self):
        """Test writing a float to a temporary file"""
        test_data = 3.14159

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify content
            with open(temp_path, 'r') as f:
                content = f.read()
            assert content == "3.14159"
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_write_empty_string_to_temp_file(self):
        """Test writing an empty string to a temporary file"""
        test_data = ""

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify file exists and is empty
            assert os.path.exists(temp_path)
            with open(temp_path, 'r') as f:
                content = f.read()
            assert content == ""
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_write_multiline_string_to_temp_file(self):
        """Test writing a multiline string to a temporary file"""
        test_data = "line1\nline2\nline3"

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify content
            with open(temp_path, 'r') as f:
                content = f.read()
            assert content == test_data
            assert content.count('\n') == 2
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_write_special_characters_to_temp_file(self):
        """Test writing string with special characters to a temporary file"""
        test_data = "Special: !@#$%^&*()\nTab:\tEnd"

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify content
            with open(temp_path, 'r') as f:
                content = f.read()
            assert content == test_data
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_write_dict_to_temp_file(self):
        """Test writing a dictionary to a temporary file (string representation)"""
        test_data = {"key": "value", "number": 42}

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify content is string representation of dict
            with open(temp_path, 'r') as f:
                content = f.read()
            assert content == str(test_data)
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_write_list_to_temp_file(self):
        """Test writing a list to a temporary file (string representation)"""
        test_data = [1, 2, 3, "four"]

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify content is string representation of list
            with open(temp_path, 'r') as f:
                content = f.read()
            assert content == str(test_data)
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_temp_file_returns_valid_path(self):
        """Test that the function returns a valid file path"""
        test_data = "test"

        # Write to temp file
        temp_path = write_into_temp_file(test_data)

        try:
            # Verify path is a string
            assert isinstance(temp_path, str)
            # Verify path is not empty
            assert len(temp_path) > 0
            # Verify file exists at path
            assert os.path.exists(temp_path)
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_multiple_temp_files_have_unique_paths(self):
        """Test that multiple calls create different temporary files"""
        test_data = "test"

        # Create multiple temp files
        temp_path1 = write_into_temp_file(test_data)
        temp_path2 = write_into_temp_file(test_data)
        temp_path3 = write_into_temp_file(test_data)

        try:
            # Verify all paths are different
            assert temp_path1 != temp_path2
            assert temp_path2 != temp_path3
            assert temp_path1 != temp_path3

            # Verify all files exist
            assert os.path.exists(temp_path1)
            assert os.path.exists(temp_path2)
            assert os.path.exists(temp_path3)
        finally:
            # Cleanup
            for path in [temp_path1, temp_path2, temp_path3]:
                if os.path.exists(path):
                    os.remove(path)

    def test_write_into_temp_file_ioerror(self):
        """Test that IOError is raised when write fails"""
        test_data = "test data"

        # Mock open to raise IOError when writing
        # We need to mock the built-in open function used within write_into_temp_file
        with patch('builtins.open', side_effect=IOError("Simulated write error")):
            # This should catch the IOError and re-raise it with a custom message
            with pytest.raises(IOError) as exc_info:
                write_into_temp_file(test_data)

            # Verify the error message contains the expected format
            assert 'Could not write into temp file:' in str(exc_info.value)


class TestIntegration:
    """Integration tests combining multiple functions"""

    def test_write_and_read_json_roundtrip(self, tmp_path):
        """Test writing JSON and reading it back"""
        test_file = tmp_path / "roundtrip.json"
        original_data = {
            "name": "test",
            "values": [1, 2, 3],
            "nested": {"key": "value"}
        }

        # Write then read
        write_json(str(test_file), original_data)
        result_data = read_json(str(test_file))

        # Verify data is preserved
        assert result_data == original_data

    def test_write_json_then_delete(self, tmp_path):
        """Test writing a JSON file and then deleting it"""
        test_file = tmp_path / "to_delete.json"
        test_data = {"temporary": "data"}

        # Write the file
        write_json(str(test_file), test_data)
        assert test_file.exists()

        # Delete the file
        delete_file(str(test_file))
        assert not test_file.exists()

    def test_temp_file_can_be_read_as_text(self):
        """Test that temp file created can be read back"""
        original_text = "This is temporary content"

        # Write to temp file
        temp_path = write_into_temp_file(original_text)

        try:
            # Read it back
            with open(temp_path, 'r') as f:
                read_content = f.read()

            assert read_content == original_text
        finally:
            # Cleanup
            os.remove(temp_path)

    def test_temp_file_can_be_deleted(self):
        """Test that temp file can be deleted using delete_file"""
        test_data = "temp data"

        # Create temp file
        temp_path = write_into_temp_file(test_data)
        assert os.path.exists(temp_path)

        # Delete using delete_file function
        delete_file(temp_path)
        assert not os.path.exists(temp_path)
