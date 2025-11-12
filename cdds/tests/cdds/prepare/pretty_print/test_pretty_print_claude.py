# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.pretty_print.pretty_print module.
"""
import csv
import json
import os
import tempfile
import pytest
from cdds.prepare.pretty_print.pretty_print import CsvPrinter
from cdds.prepare.pretty_print.csv_models import CsvValue
from cdds.prepare.pretty_print.constants import Field, JSONType, HEADER_FIELDS


class TestCsvPrinterInit:
    """Tests for the CsvPrinter.__init__ method."""

    def test_init_with_header_and_default_delimiter(self):
        """Test CsvPrinter initialization with header and default delimiter."""
        header = ['field1', 'field2', 'field3']
        printer = CsvPrinter(header, csv.excel_tab.delimiter)
        # Test that the object is created successfully (no exceptions)
        assert printer is not None

    def test_init_with_header_and_custom_delimiter(self):
        """Test CsvPrinter initialization with header and custom delimiter."""
        header = ['field1', 'field2']
        printer = CsvPrinter(header, ',')
        assert printer is not None

    def test_init_with_empty_header(self):
        """Test CsvPrinter initialization with empty header."""
        header = []
        printer = CsvPrinter(header, csv.excel_tab.delimiter)
        assert printer is not None


class TestCsvPrinterPrettyPrintToFile:
    """Tests for the CsvPrinter.pretty_print_to_file method."""

    def test_pretty_print_to_file_with_single_variable(self):
        """Test pretty printing a single requested variable to file."""
        # Create input JSON file
        input_data = {
            'requested_variables': [
                {
                    'label': 'test_var',
                    'miptable': 'Amon',
                    'active': 'yes',
                    'producible': 'yes',
                    'cell_methods': 'time: mean',
                    'dimensions': ['time', 'lat', 'lon'],
                    'frequency': 'mon',
                    'in_mappings': 'yes',
                    'in_model': 'yes',
                    'priority': '1',
                    'stream': 'ap5',
                    'ensemble_size': '10',
                    'comments': ['test comment']
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as input_file:
            json.dump(input_data, input_file)
            input_filename = input_file.name

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
            printer.pretty_print_to_file(input_filename, output_filename)

            # Verify output file exists and contains expected data
            assert os.path.exists(output_filename)
            with open(output_filename, 'r') as f:
                content = f.read()
                assert 'test_var' in content
                assert 'Amon' in content
                assert 'time: mean' in content
        finally:
            os.unlink(input_filename)
            os.unlink(output_filename)

    def test_pretty_print_to_file_with_multiple_variables(self):
        """Test pretty printing multiple requested variables to file."""
        input_data = {
            'requested_variables': [
                {
                    'label': 'var1',
                    'miptable': 'Amon',
                    'active': 'yes'
                },
                {
                    'label': 'var2',
                    'miptable': 'Lmon',
                    'active': 'no'
                },
                {
                    'label': 'var3',
                    'miptable': 'Omon',
                    'active': 'yes'
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as input_file:
            json.dump(input_data, input_file)
            input_filename = input_file.name

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
            printer.pretty_print_to_file(input_filename, output_filename)

            # Verify all three variables are in the output
            with open(output_filename, 'r') as f:
                content = f.read()
                assert 'var1' in content
                assert 'var2' in content
                assert 'var3' in content
        finally:
            os.unlink(input_filename)
            os.unlink(output_filename)

    def test_pretty_print_to_file_with_missing_fields_uses_defaults(self):
        """Test that missing fields in input use default values."""
        input_data = {
            'requested_variables': [
                {
                    'label': 'minimal_var'
                    # All other fields are missing
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as input_file:
            json.dump(input_data, input_file)
            input_filename = input_file.name

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
            printer.pretty_print_to_file(input_filename, output_filename)

            # Verify output file exists and contains the variable name
            assert os.path.exists(output_filename)
            with open(output_filename, 'r') as f:
                content = f.read()
                assert 'minimal_var' in content
                # Default values should appear
                assert 'not defined' in content
        finally:
            os.unlink(input_filename)
            os.unlink(output_filename)

    def test_pretty_print_to_file_with_empty_requested_variables(self):
        """Test pretty printing with empty requested_variables list."""
        input_data = {
            'requested_variables': []
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as input_file:
            json.dump(input_data, input_file)
            input_filename = input_file.name

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
            printer.pretty_print_to_file(input_filename, output_filename)

            # Verify output file exists with just header
            assert os.path.exists(output_filename)
            with open(output_filename, 'r') as f:
                lines = f.readlines()
                # Should have header line only
                assert len(lines) == 1
        finally:
            os.unlink(input_filename)
            os.unlink(output_filename)

    def test_pretty_print_to_file_with_list_fields(self):
        """Test pretty printing with list-type fields (dimensions, comments)."""
        input_data = {
            'requested_variables': [
                {
                    'label': 'test_var',
                    'dimensions': ['time', 'lat', 'lon', 'plev'],
                    'comments': ['comment1', 'comment2', 'comment3']
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as input_file:
            json.dump(input_data, input_file)
            input_filename = input_file.name

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
            printer.pretty_print_to_file(input_filename, output_filename)

            # Verify list fields are joined with spaces
            with open(output_filename, 'r') as f:
                content = f.read()
                assert 'time lat lon plev' in content
                assert 'comment1 comment2 comment3' in content
        finally:
            os.unlink(input_filename)
            os.unlink(output_filename)


class TestCsvPrinterGetInputValue:
    """Tests for the CsvPrinter._get_input_value method."""

    def test_get_input_value_when_key_exists(self):
        """Test getting input value when key exists in input data."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_data = {'label': 'test_variable', 'miptable': 'Amon'}

        result = printer._get_input_value(input_data, 'label')
        assert result == 'test_variable'

        result = printer._get_input_value(input_data, 'miptable')
        assert result == 'Amon'

    def test_get_input_value_when_key_does_not_exist_returns_value_default(self):
        """Test getting input value when key doesn't exist returns VALUE default."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_data = {'label': 'test_variable'}

        # 'miptable' key doesn't exist, should return default for VALUE type
        result = printer._get_input_value(input_data, 'miptable')
        assert result == 'not defined'

    def test_get_input_value_when_key_does_not_exist_returns_list_default(self):
        """Test getting input value when key doesn't exist returns LIST default."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_data = {'label': 'test_variable'}

        # 'dimensions' key doesn't exist, should return default for LIST type
        result = printer._get_input_value(input_data, 'dimensions')
        assert result == ['not defined']

    def test_get_input_value_with_empty_input_data(self):
        """Test getting input value from empty input data."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_data = {}

        result = printer._get_input_value(input_data, 'label')
        assert result == 'not defined'

        result = printer._get_input_value(input_data, 'dimensions')
        assert result == ['not defined']

    def test_get_input_value_all_field_keys(self):
        """Test getting input values for all defined field keys."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_data = {
            'label': 'var1',
            'miptable': 'Amon',
            'active': 'yes',
            'producible': 'yes',
            'cell_methods': 'time: mean',
            'dimensions': ['time', 'lat', 'lon'],
            'frequency': 'mon',
            'in_mappings': 'yes',
            'in_model': 'yes',
            'priority': '1',
            'stream': 'ap5',
            'ensemble_size': '10',
            'comments': ['test']
        }

        # Test all field keys
        assert printer._get_input_value(input_data, 'label') == 'var1'
        assert printer._get_input_value(input_data, 'miptable') == 'Amon'
        assert printer._get_input_value(input_data, 'active') == 'yes'
        assert printer._get_input_value(input_data, 'producible') == 'yes'
        assert printer._get_input_value(input_data, 'cell_methods') == 'time: mean'
        assert printer._get_input_value(input_data, 'dimensions') == ['time', 'lat', 'lon']
        assert printer._get_input_value(input_data, 'frequency') == 'mon'
        assert printer._get_input_value(input_data, 'in_mappings') == 'yes'
        assert printer._get_input_value(input_data, 'in_model') == 'yes'
        assert printer._get_input_value(input_data, 'priority') == '1'
        assert printer._get_input_value(input_data, 'stream') == 'ap5'
        assert printer._get_input_value(input_data, 'ensemble_size') == '10'
        assert printer._get_input_value(input_data, 'comments') == ['test']


class TestCsvPrinterMappingFunctions:
    """Tests for the CsvPrinter._mapping_functions method."""

    def test_mapping_functions_returns_dict(self):
        """Test that _mapping_functions returns a dictionary."""
        result = CsvPrinter._mapping_functions()
        assert isinstance(result, dict)

    def test_mapping_functions_contains_all_fields(self):
        """Test that _mapping_functions contains all expected fields."""
        result = CsvPrinter._mapping_functions()

        expected_keys = [
            Field.NAME.csv,
            Field.MIPTABLE.csv,
            Field.ACTIVE.csv,
            Field.PRODUCIBLE.csv,
            Field.METHOD.csv,
            Field.DIMENSIONS.csv,
            Field.FREQUENCY.csv,
            Field.IN_MAPPINGS.csv,
            Field.IN_MODEL.csv,
            Field.PRIORITY.csv,
            Field.STREAM.csv,
            Field.ENSEMBLE_SIZE.csv,
            Field.COMMENTS.csv
        ]

        for key in expected_keys:
            assert key in result

    def test_mapping_functions_value_converters_work(self):
        """Test that the value converter functions work correctly."""
        result = CsvPrinter._mapping_functions()

        # Test value converter (should convert to string)
        value_converter = result[Field.NAME.csv]
        assert value_converter('test') == 'test'
        assert value_converter(123) == '123'

        # Test list converter (should join with space)
        list_converter = result[Field.DIMENSIONS.csv]
        assert list_converter(['time', 'lat', 'lon']) == 'time lat lon'
        assert list_converter(['single']) == 'single'
        assert list_converter([]) == ''

    def test_mapping_functions_list_fields_use_list_converter(self):
        """Test that list-type fields use the list converter."""
        result = CsvPrinter._mapping_functions()

        # Dimensions and comments should use list converter
        dimensions_converter = result[Field.DIMENSIONS.csv]
        comments_converter = result[Field.COMMENTS.csv]

        # Test they behave like list converters
        assert dimensions_converter(['a', 'b', 'c']) == 'a b c'
        assert comments_converter(['x', 'y', 'z']) == 'x y z'

    def test_mapping_functions_value_fields_use_value_converter(self):
        """Test that value-type fields use the value converter."""
        result = CsvPrinter._mapping_functions()

        # All non-list fields should use value converter
        value_fields = [
            Field.NAME.csv,
            Field.MIPTABLE.csv,
            Field.ACTIVE.csv,
            Field.PRODUCIBLE.csv,
            Field.METHOD.csv,
            Field.FREQUENCY.csv,
            Field.IN_MAPPINGS.csv,
            Field.IN_MODEL.csv,
            Field.PRIORITY.csv,
            Field.STREAM.csv,
            Field.ENSEMBLE_SIZE.csv
        ]

        for field in value_fields:
            converter = result[field]
            # Test they behave like value converters (convert to string)
            assert converter('test') == 'test'
            assert converter(42) == '42'


class TestCsvPrinterMappingJsonTypes:
    """Tests for the CsvPrinter._mapping_json_types method."""

    def test_mapping_json_types_returns_dict(self):
        """Test that _mapping_json_types returns a dictionary."""
        result = CsvPrinter._mapping_json_types()
        assert isinstance(result, dict)

    def test_mapping_json_types_contains_all_fields(self):
        """Test that _mapping_json_types contains all expected fields."""
        result = CsvPrinter._mapping_json_types()

        expected_keys = [
            Field.NAME.json,
            Field.MIPTABLE.json,
            Field.ACTIVE.json,
            Field.PRODUCIBLE.json,
            Field.METHOD.json,
            Field.DIMENSIONS.json,
            Field.FREQUENCY.json,
            Field.IN_MAPPINGS.json,
            Field.IN_MODEL.json,
            Field.PRIORITY.json,
            Field.STREAM.json,
            Field.ENSEMBLE_SIZE.json,
            Field.COMMENTS.json
        ]

        for key in expected_keys:
            assert key in result

    def test_mapping_json_types_value_type_fields(self):
        """Test that value-type fields map to JSONType.VALUE."""
        result = CsvPrinter._mapping_json_types()

        value_fields = [
            Field.NAME.json,
            Field.MIPTABLE.json,
            Field.ACTIVE.json,
            Field.PRODUCIBLE.json,
            Field.METHOD.json,
            Field.FREQUENCY.json,
            Field.IN_MAPPINGS.json,
            Field.IN_MODEL.json,
            Field.PRIORITY.json,
            Field.STREAM.json,
            Field.ENSEMBLE_SIZE.json
        ]

        for field in value_fields:
            assert result[field] == JSONType.VALUE

    def test_mapping_json_types_list_type_fields(self):
        """Test that list-type fields map to JSONType.LIST."""
        result = CsvPrinter._mapping_json_types()

        list_fields = [Field.DIMENSIONS.json, Field.COMMENTS.json]

        for field in list_fields:
            assert result[field] == JSONType.LIST

    def test_mapping_json_types_default_values(self):
        """Test that JSON types have correct default values."""
        result = CsvPrinter._mapping_json_types()

        # VALUE type should have string default
        value_type = result[Field.NAME.json]
        assert value_type.default_value == 'not defined'

        # LIST type should have list default
        list_type = result[Field.DIMENSIONS.json]
        assert list_type.default_value == ['not defined']


class TestCsvPrinterPrettyPrint:
    """Tests for the CsvPrinter._pretty_print method."""

    def test_pretty_print_with_single_input(self):
        """Test _pretty_print with a single input record."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_list = [
            {
                'label': 'test_var',
                'miptable': 'Amon',
                'active': 'yes'
            }
        ]

        printer._pretty_print(input_list)

        # Verify that one row was added to the sheet
        # We can verify by writing to a file and checking
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer._sheet.write(output_filename)

            with open(output_filename, 'r') as f:
                lines = f.readlines()
                # Should have header + 1 data row
                assert len(lines) == 2
                # Check that data is present
                content = ''.join(lines)
                assert 'test_var' in content
        finally:
            os.unlink(output_filename)

    def test_pretty_print_with_multiple_inputs(self):
        """Test _pretty_print with multiple input records."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_list = [
            {'label': 'var1', 'miptable': 'Amon'},
            {'label': 'var2', 'miptable': 'Lmon'},
            {'label': 'var3', 'miptable': 'Omon'}
        ]

        printer._pretty_print(input_list)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer._sheet.write(output_filename)

            with open(output_filename, 'r') as f:
                lines = f.readlines()
                # Should have header + 3 data rows
                assert len(lines) == 4
        finally:
            os.unlink(output_filename)

    def test_pretty_print_with_empty_input_list(self):
        """Test _pretty_print with empty input list."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_list = []

        printer._pretty_print(input_list)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer._sheet.write(output_filename)

            with open(output_filename, 'r') as f:
                lines = f.readlines()
                # Should have header only
                assert len(lines) == 1
        finally:
            os.unlink(output_filename)

    def test_pretty_print_with_all_fields_populated(self):
        """Test _pretty_print with all fields populated."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_list = [
            {
                'label': 'complete_var',
                'miptable': 'Amon',
                'active': 'yes',
                'producible': 'yes',
                'cell_methods': 'time: mean',
                'dimensions': ['time', 'lat', 'lon'],
                'frequency': 'mon',
                'in_mappings': 'yes',
                'in_model': 'yes',
                'priority': '1',
                'stream': 'ap5',
                'ensemble_size': '10',
                'comments': ['test comment']
            }
        ]

        printer._pretty_print(input_list)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer._sheet.write(output_filename)

            with open(output_filename, 'r') as f:
                content = f.read()
                # Verify all fields are present
                assert 'complete_var' in content
                assert 'Amon' in content
                assert 'yes' in content
                assert 'time: mean' in content
                assert 'time lat lon' in content
                assert 'mon' in content
                assert 'ap5' in content
                assert '10' in content
                assert 'test comment' in content
        finally:
            os.unlink(output_filename)

    def test_pretty_print_with_missing_fields_uses_defaults(self):
        """Test _pretty_print with missing fields uses default values."""
        printer = CsvPrinter(HEADER_FIELDS, csv.excel_tab.delimiter)
        input_list = [
            {'label': 'minimal_var'}  # Only label is provided
        ]

        printer._pretty_print(input_list)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name

        try:
            printer._sheet.write(output_filename)

            with open(output_filename, 'r') as f:
                content = f.read()
                # Should have variable name and default values
                assert 'minimal_var' in content
                assert 'not defined' in content
        finally:
            os.unlink(output_filename)
