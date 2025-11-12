# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.process.workflow_interface module.
"""
import json
import pytest
import tempfile
import os

from cdds.convert.process.workflow_interface import update_suite_conf_file
from cdds.convert.exceptions import SuiteConfigMissingValueError


class TestUpdateSuiteConfFile:
    """Tests for update_suite_conf_file function."""

    def test_update_single_field_with_json_formatting(self):
        """Test updating a single field with json formatting enabled."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=old_value\n")
            f.write("field2=another_value\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "new_value"},
                raw_value=False
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "old_value"
            assert changes[0][2] == '"new_value"'

            # Verify the file was updated
            with open(temp_file, 'r') as f:
                content = f.read()
                assert '"new_value"' in content
        finally:
            os.unlink(temp_file)

    def test_update_single_field_without_json_formatting(self):
        """Test updating a single field with raw_value=True."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=old_value\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "new_value"},
                raw_value=True
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "old_value"
            assert changes[0][2] == "new_value"

            # Verify the file was updated without JSON quotes
            with open(temp_file, 'r') as f:
                content = f.read()
                assert "field1 = new_value" in content or "field1=new_value" in content
        finally:
            os.unlink(temp_file)

    def test_update_multiple_fields(self):
        """Test updating multiple fields at once."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=value1\n")
            f.write("field2=value2\n")
            f.write("field3=value3\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "new1", "field2": "new2"},
                raw_value=False
            )

            assert len(changes) == 2
            # Changes can be in any order
            changed_fields = {c[0] for c in changes}
            assert changed_fields == {"field1", "field2"}

            # Verify both fields were updated
            with open(temp_file, 'r') as f:
                content = f.read()
                assert '"new1"' in content
                assert '"new2"' in content
        finally:
            os.unlink(temp_file)

    def test_no_change_when_value_already_set(self):
        """Test that no change is recorded when value is already set."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write('field1="existing_value"\n')
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "existing_value"},
                raw_value=False
            )

            assert len(changes) == 0
        finally:
            os.unlink(temp_file)

    def test_missing_field_raises_error(self):
        """Test that SuiteConfigMissingValueError is raised for missing field."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=value1\n")
            temp_file = f.name

        try:
            with pytest.raises(SuiteConfigMissingValueError) as exc_info:
                update_suite_conf_file(
                    temp_file,
                    "section1",
                    {"nonexistent_field": "value"},
                    raw_value=False
                )

            assert "nonexistent_field" in str(exc_info.value)
            assert temp_file in str(exc_info.value)
        finally:
            os.unlink(temp_file)

    def test_custom_delimiter(self):
        """Test using a custom delimiter."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1:old_value\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "new_value"},
                raw_value=True,
                delimiter=":"
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "old_value"
            assert changes[0][2] == "new_value"
        finally:
            os.unlink(temp_file)

    def test_update_with_integer_value(self):
        """Test updating a field with an integer value."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=100\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": 200},
                raw_value=False
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "100"
            assert changes[0][2] == "200"

            # Verify the file was updated
            with open(temp_file, 'r') as f:
                content = f.read()
                assert "200" in content
        finally:
            os.unlink(temp_file)

    def test_update_with_boolean_value(self):
        """Test updating a field with a boolean value."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=false\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": True},
                raw_value=False
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "false"
            assert changes[0][2] == "true"

            # JSON boolean should be lowercase "true"
            with open(temp_file, 'r') as f:
                content = f.read()
                assert "true" in content
        finally:
            os.unlink(temp_file)

    def test_update_with_list_value(self):
        """Test updating a field with a list value."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=[]\n")
            temp_file = f.name

        try:
            new_list = ["item1", "item2", "item3"]
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": new_list},
                raw_value=False
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "[]"
            # json.dumps converts Python list to JSON array
            expected_json = json.dumps(new_list)
            assert changes[0][2] == expected_json
        finally:
            os.unlink(temp_file)

    def test_update_with_dict_value(self):
        """Test updating a field with a dictionary value."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1={}\n")
            temp_file = f.name

        try:
            new_dict = {"key1": "value1", "key2": "value2"}
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": new_dict},
                raw_value=False
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "{}"
            # json.dumps converts Python dict to JSON object
            expected_json = json.dumps(new_dict)
            assert changes[0][2] == expected_json
        finally:
            os.unlink(temp_file)

    def test_update_with_none_value(self):
        """Test updating a field with None value (becomes JSON null)."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=something\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": None},
                raw_value=False
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "something"
            assert changes[0][2] == "null"
        finally:
            os.unlink(temp_file)

    def test_update_preserves_other_sections(self):
        """Test that updating one section doesn't affect other sections."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=value1\n")
            f.write("\n")
            f.write("[section2]\n")
            f.write("field2=value2\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "new_value1"},
                raw_value=False
            )

            assert len(changes) == 1

            # Verify section2 is unchanged
            with open(temp_file, 'r') as f:
                content = f.read()
                assert "section2" in content
                assert "field2" in content
                assert "value2" in content
        finally:
            os.unlink(temp_file)

    def test_update_preserves_unchanged_fields_in_same_section(self):
        """Test that unchanged fields in the same section remain unmodified."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=value1\n")
            f.write("field2=value2\n")
            f.write("field3=value3\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "new_value1"},
                raw_value=False
            )

            assert len(changes) == 1

            # Verify other fields remain unchanged
            with open(temp_file, 'r') as f:
                content = f.read()
                assert "field2" in content
                assert "value2" in content
                assert "field3" in content
                assert "value3" in content
        finally:
            os.unlink(temp_file)

    def test_empty_changes_dict(self):
        """Test calling with an empty changes dictionary."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=value1\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {},
                raw_value=False
            )

            assert len(changes) == 0
        finally:
            os.unlink(temp_file)

    def test_update_with_special_characters_in_value(self):
        """Test updating with values containing special characters."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=old\n")
            temp_file = f.name

        try:
            special_value = "value with spaces, commas, and/slashes"
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": special_value},
                raw_value=False
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            # JSON formatting should handle special characters
            expected_json = json.dumps(special_value)
            assert changes[0][2] == expected_json
        finally:
            os.unlink(temp_file)

    def test_update_with_float_value(self):
        """Test updating a field with a float value."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=1.0\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": 3.14159},
                raw_value=False
            )

            assert len(changes) == 1
            assert changes[0][0] == "field1"
            assert changes[0][1] == "1.0"
            assert changes[0][2] == "3.14159"
        finally:
            os.unlink(temp_file)

    def test_changes_tuple_format(self):
        """Test that changes are returned as 3-tuples with correct format."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=old1\n")
            f.write("field2=old2\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "new1", "field2": "new2"},
                raw_value=False
            )

            assert len(changes) == 2
            for change in changes:
                # Each change should be a 3-tuple
                assert isinstance(change, tuple)
                assert len(change) == 3
                # Elements should be strings
                assert all(isinstance(elem, str) for elem in change)
        finally:
            os.unlink(temp_file)

    def test_raw_value_with_integer_raises_type_error(self):
        """Test raw_value=True with non-string type raises TypeError."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write("field1=100\n")
            temp_file = f.name

        try:
            # ConfigParser requires string values, so passing an integer
            # with raw_value=True should raise TypeError
            with pytest.raises(TypeError) as exc_info:
                update_suite_conf_file(
                    temp_file,
                    "section1",
                    {"field1": 200},
                    raw_value=True
                )

            # The error message should mention the field name and value
            assert "field1" in str(exc_info.value)
            assert "200" in str(exc_info.value)
        finally:
            os.unlink(temp_file)

    def test_mixed_changes_some_already_set(self):
        """Test updating multiple fields where some are already set correctly."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write("[section1]\n")
            f.write('field1="existing"\n')
            f.write("field2=old\n")
            f.write("field3=also_old\n")
            temp_file = f.name

        try:
            changes = update_suite_conf_file(
                temp_file,
                "section1",
                {"field1": "existing", "field2": "new", "field3": "also_new"},
                raw_value=False
            )

            # Only field2 and field3 should have changes
            assert len(changes) == 2
            changed_fields = {c[0] for c in changes}
            assert changed_fields == {"field2", "field3"}
        finally:
            os.unlink(temp_file)
