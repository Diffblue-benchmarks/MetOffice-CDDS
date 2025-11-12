# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.pretty_print.csv_models module.
"""
import csv
import os
import tempfile
import pytest
from cdds.prepare.pretty_print.csv_models import CsvSheet, CsvRow, CsvValue


class TestCsvRow:
    """Tests for the CsvRow class."""

    def test_csv_row_init(self):
        """Test CsvRow initialization creates empty row."""
        row = CsvRow()
        assert row.get_content() == {}

    def test_add_entry_single_field(self):
        """Test adding a single entry to a CsvRow."""
        row = CsvRow()
        row.add_entry("field1", "value1")
        assert row.get_content() == {"field1": "value1"}

    def test_add_entry_multiple_fields(self):
        """Test adding multiple entries to a CsvRow."""
        row = CsvRow()
        row.add_entry("field1", "value1")
        row.add_entry("field2", "value2")
        row.add_entry("field3", "value3")
        assert row.get_content() == {
            "field1": "value1",
            "field2": "value2",
            "field3": "value3"
        }

    def test_add_entry_update_existing_field(self):
        """Test updating an existing field in a CsvRow."""
        row = CsvRow()
        row.add_entry("field1", "value1")
        row.add_entry("field1", "updated_value")
        assert row.get_content() == {"field1": "updated_value"}

    def test_read_adds_content_to_row(self):
        """Test that read method adds content to the row."""
        row = CsvRow()
        row.add_entry("field1", "value1")
        content = {"field2": "value2", "field3": "value3"}
        row.read(content)
        assert row.get_content() == {
            "field1": "value1",
            "field2": "value2",
            "field3": "value3"
        }

    def test_read_updates_existing_fields(self):
        """Test that read method updates existing fields."""
        row = CsvRow()
        row.add_entry("field1", "value1")
        row.add_entry("field2", "value2")
        content = {"field1": "updated_value", "field3": "value3"}
        row.read(content)
        assert row.get_content() == {
            "field1": "updated_value",
            "field2": "value2",
            "field3": "value3"
        }

    def test_read_empty_content(self):
        """Test reading empty content does not change the row."""
        row = CsvRow()
        row.add_entry("field1", "value1")
        row.read({})
        assert row.get_content() == {"field1": "value1"}

    def test_write_with_dict_writer(self):
        """Test writing a row using csv.DictWriter."""
        row = CsvRow()
        row.add_entry("field1", "value1")
        row.add_entry("field2", "value2")

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name
            writer = csv.DictWriter(tmp_file, fieldnames=["field1", "field2"])
            row.write(writer)

        try:
            with open(tmp_filename, 'r') as f:
                content = f.read()
                assert "value1" in content
                assert "value2" in content
        finally:
            os.unlink(tmp_filename)

    def test_get_content_returns_dict(self):
        """Test that get_content returns a dictionary."""
        row = CsvRow()
        row.add_entry("field1", "value1")
        content = row.get_content()
        assert isinstance(content, dict)
        assert content == {"field1": "value1"}

    def test_get_content_empty_row(self):
        """Test get_content on an empty row."""
        row = CsvRow()
        assert row.get_content() == {}


class TestCsvSheet:
    """Tests for the CsvSheet class."""

    def test_csv_sheet_init_default_delimiter(self):
        """Test CsvSheet initialization with default delimiter."""
        header_fields = ["field1", "field2", "field3"]
        sheet = CsvSheet(header_fields)
        # Test that the dialect was registered by trying to get it
        dialect = csv.get_dialect(CsvSheet.DIALECT)
        assert dialect.delimiter == csv.excel_tab.delimiter

    def test_csv_sheet_init_custom_delimiter(self):
        """Test CsvSheet initialization with custom delimiter."""
        header_fields = ["field1", "field2"]
        delimiter = ','
        sheet = CsvSheet(header_fields, delimiter=delimiter)
        dialect = csv.get_dialect(CsvSheet.DIALECT)
        assert dialect.delimiter == delimiter

    def test_add_row_single_row(self):
        """Test adding a single row to CsvSheet."""
        header_fields = ["field1", "field2"]
        sheet = CsvSheet(header_fields)
        row = CsvRow()
        row.add_entry("field1", "value1")
        row.add_entry("field2", "value2")
        sheet.add_row(row)
        # Verify by reading the rows back through the public interface
        assert len(sheet._rows) == 1

    def test_add_row_multiple_rows(self):
        """Test adding multiple rows to CsvSheet."""
        header_fields = ["field1", "field2"]
        sheet = CsvSheet(header_fields)

        row1 = CsvRow()
        row1.add_entry("field1", "value1")
        row1.add_entry("field2", "value2")
        sheet.add_row(row1)

        row2 = CsvRow()
        row2.add_entry("field1", "value3")
        row2.add_entry("field2", "value4")
        sheet.add_row(row2)

        assert len(sheet._rows) == 2

    def test_write_creates_file_with_header(self):
        """Test that write creates a CSV file with header."""
        header_fields = ["field1", "field2"]
        sheet = CsvSheet(header_fields, delimiter=',')

        row = CsvRow()
        row.add_entry("field1", "value1")
        row.add_entry("field2", "value2")
        sheet.add_row(row)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name

        try:
            sheet.write(tmp_filename)

            with open(tmp_filename, 'r') as f:
                lines = f.readlines()
                assert len(lines) == 2  # header + 1 data row
                assert "field1" in lines[0]
                assert "field2" in lines[0]
                assert "value1" in lines[1]
                assert "value2" in lines[1]
        finally:
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)

    def test_write_multiple_rows(self):
        """Test writing multiple rows to a CSV file."""
        header_fields = ["field1", "field2"]
        sheet = CsvSheet(header_fields, delimiter=',')

        row1 = CsvRow()
        row1.add_entry("field1", "value1")
        row1.add_entry("field2", "value2")
        sheet.add_row(row1)

        row2 = CsvRow()
        row2.add_entry("field1", "value3")
        row2.add_entry("field2", "value4")
        sheet.add_row(row2)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name

        try:
            sheet.write(tmp_filename)

            with open(tmp_filename, 'r') as f:
                lines = f.readlines()
                assert len(lines) == 3  # header + 2 data rows
        finally:
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)

    def test_write_empty_sheet(self):
        """Test writing a sheet with no rows (only header)."""
        header_fields = ["field1", "field2"]
        sheet = CsvSheet(header_fields, delimiter=',')

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name

        try:
            sheet.write(tmp_filename)

            with open(tmp_filename, 'r') as f:
                lines = f.readlines()
                assert len(lines) == 1  # only header
                assert "field1" in lines[0]
                assert "field2" in lines[0]
        finally:
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)

    def test_read_file_with_rows(self):
        """Test reading a CSV file with data rows."""
        header_fields = ["field1", "field2"]

        # First, create a CSV file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name
            writer = csv.DictWriter(tmp_file, fieldnames=header_fields, delimiter=',')
            writer.writeheader()
            writer.writerow({"field1": "value1", "field2": "value2"})
            writer.writerow({"field1": "value3", "field2": "value4"})

        try:
            # Create a sheet with the same delimiter
            sheet = CsvSheet(header_fields, delimiter=',')
            csv.register_dialect(sheet.DIALECT, delimiter=',')

            # Read the file
            returned_header, returned_rows = sheet.read(tmp_filename)

            assert returned_header == header_fields
            assert len(returned_rows) == 2
            assert returned_rows[0].get_content() == {"field1": "value1", "field2": "value2"}
            assert returned_rows[1].get_content() == {"field1": "value3", "field2": "value4"}
        finally:
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)

    def test_read_file_append_rows_true(self):
        """Test reading a CSV file with append_rows=True."""
        header_fields = ["field1", "field2"]

        # Create initial sheet with a row
        sheet = CsvSheet(header_fields, delimiter=',')
        row = CsvRow()
        row.add_entry("field1", "existing_value1")
        row.add_entry("field2", "existing_value2")
        sheet.add_row(row)

        # Create a CSV file to read
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name
            writer = csv.DictWriter(tmp_file, fieldnames=header_fields, delimiter=',')
            writer.writeheader()
            writer.writerow({"field1": "new_value1", "field2": "new_value2"})

        try:
            # Read with append_rows=True (default)
            _, returned_rows = sheet.read(tmp_filename, append_rows=True)

            assert len(returned_rows) == 2
            assert returned_rows[0].get_content() == {"field1": "existing_value1", "field2": "existing_value2"}
            assert returned_rows[1].get_content() == {"field1": "new_value1", "field2": "new_value2"}
        finally:
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)

    def test_read_file_append_rows_false(self):
        """Test reading a CSV file with append_rows=False."""
        header_fields = ["field1", "field2"]

        # Create initial sheet with a row
        sheet = CsvSheet(header_fields, delimiter=',')
        row = CsvRow()
        row.add_entry("field1", "existing_value1")
        row.add_entry("field2", "existing_value2")
        sheet.add_row(row)

        # Create a CSV file to read
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name
            writer = csv.DictWriter(tmp_file, fieldnames=header_fields, delimiter=',')
            writer.writeheader()
            writer.writerow({"field1": "new_value1", "field2": "new_value2"})

        try:
            # Read with append_rows=False
            _, returned_rows = sheet.read(tmp_filename, append_rows=False)

            assert len(returned_rows) == 1
            assert returned_rows[0].get_content() == {"field1": "new_value1", "field2": "new_value2"}
        finally:
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)

    def test_read_empty_file(self):
        """Test reading a CSV file with only a header."""
        header_fields = ["field1", "field2"]

        # Create a CSV file with only header
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name
            writer = csv.DictWriter(tmp_file, fieldnames=header_fields, delimiter=',')
            writer.writeheader()

        try:
            sheet = CsvSheet(header_fields, delimiter=',')
            returned_header, returned_rows = sheet.read(tmp_filename)

            assert returned_header == header_fields
            assert len(returned_rows) == 0
        finally:
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)

    def test_write_and_read_roundtrip(self):
        """Test writing and then reading a CSV file produces the same data."""
        header_fields = ["field1", "field2", "field3"]
        sheet1 = CsvSheet(header_fields, delimiter=',')

        row1 = CsvRow()
        row1.add_entry("field1", "value1")
        row1.add_entry("field2", "value2")
        row1.add_entry("field3", "value3")
        sheet1.add_row(row1)

        row2 = CsvRow()
        row2.add_entry("field1", "value4")
        row2.add_entry("field2", "value5")
        row2.add_entry("field3", "value6")
        sheet1.add_row(row2)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp_file:
            tmp_filename = tmp_file.name

        try:
            # Write the sheet
            sheet1.write(tmp_filename)

            # Read it back
            sheet2 = CsvSheet(header_fields, delimiter=',')
            _, rows = sheet2.read(tmp_filename)

            assert len(rows) == 2
            assert rows[0].get_content() == {"field1": "value1", "field2": "value2", "field3": "value3"}
            assert rows[1].get_content() == {"field1": "value4", "field2": "value5", "field3": "value6"}
        finally:
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)


class TestCsvValue:
    """Tests for the CsvValue class."""

    def test_from_list_returns_function(self):
        """Test that from_list returns a callable function."""
        converter = CsvValue.from_list()
        assert callable(converter)

    def test_from_list_joins_with_space(self):
        """Test that from_list joins list items with space."""
        converter = CsvValue.from_list()
        result = converter(["item1", "item2", "item3"])
        assert result == "item1 item2 item3"

    def test_from_list_empty_list(self):
        """Test from_list with an empty list."""
        converter = CsvValue.from_list()
        result = converter([])
        assert result == ""

    def test_from_list_single_item(self):
        """Test from_list with a single item list."""
        converter = CsvValue.from_list()
        result = converter(["item1"])
        assert result == "item1"

    def test_from_list_with_numbers(self):
        """Test from_list with list of numbers (as strings)."""
        converter = CsvValue.from_list()
        result = converter(["1", "2", "3"])
        assert result == "1 2 3"

    def test_from_value_returns_function(self):
        """Test that from_value returns a callable function."""
        converter = CsvValue.from_value()
        assert callable(converter)

    def test_from_value_converts_string(self):
        """Test that from_value converts string to string."""
        converter = CsvValue.from_value()
        result = converter("test_string")
        assert result == "test_string"

    def test_from_value_converts_int(self):
        """Test that from_value converts integer to string."""
        converter = CsvValue.from_value()
        result = converter(42)
        assert result == "42"

    def test_from_value_converts_float(self):
        """Test that from_value converts float to string."""
        converter = CsvValue.from_value()
        result = converter(3.14)
        assert result == "3.14"

    def test_from_value_converts_bool(self):
        """Test that from_value converts boolean to string."""
        converter = CsvValue.from_value()
        result_true = converter(True)
        result_false = converter(False)
        assert result_true == "True"
        assert result_false == "False"

    def test_from_value_converts_none(self):
        """Test that from_value converts None to string."""
        converter = CsvValue.from_value()
        result = converter(None)
        assert result == "None"

    def test_csv_value_joiner_is_space(self):
        """Test that the JOINER constant is a space."""
        assert CsvValue.JOINER == ' '
