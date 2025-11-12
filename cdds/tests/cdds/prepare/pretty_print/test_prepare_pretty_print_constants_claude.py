# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.pretty_print.constants module.
"""
import pytest
from cdds.prepare.pretty_print.constants import (
    Field, JSONType, HEADER_FIELDS, MAPPING_FIELDS, NOT_DEFINED
)


class TestFieldEnum:
    """Tests for the Field enum class."""

    def test_field_enum_members_exist(self):
        """Test that all expected Field enum members exist."""
        expected_members = [
            'NAME', 'MIPTABLE', 'ACTIVE', 'PRODUCIBLE', 'METHOD',
            'DIMENSIONS', 'FREQUENCY', 'IN_MAPPINGS', 'IN_MODEL',
            'PRIORITY', 'ENSEMBLE_SIZE', 'COMMENTS', 'STREAM'
        ]
        for member_name in expected_members:
            assert hasattr(Field, member_name)

    def test_field_enum_values_are_unique(self):
        """Test that each Field enum member has a unique integer value."""
        values = [field.value for field in Field]
        assert len(values) == len(set(values))

    def test_field_enum_values_start_at_one(self):
        """Test that Field enum values start at 1 and increment sequentially."""
        values = sorted([field.value for field in Field])
        expected_values = list(range(1, len(Field) + 1))
        assert values == expected_values

    def test_field_enum_has_json_attribute(self):
        """Test that Field enum members have json attribute."""
        for field in Field:
            assert hasattr(field, 'json')
            assert isinstance(field.json, str)

    def test_field_enum_has_csv_attribute(self):
        """Test that Field enum members have csv attribute."""
        for field in Field:
            assert hasattr(field, 'csv')
            assert isinstance(field.csv, str)

    def test_field_name_has_correct_json_and_csv(self):
        """Test Field.NAME has correct json and csv values."""
        assert Field.NAME.json == 'label'
        assert Field.NAME.csv == 'variable_name'

    def test_field_miptable_has_correct_json_and_csv(self):
        """Test Field.MIPTABLE has correct json and csv values."""
        assert Field.MIPTABLE.json == 'miptable'
        assert Field.MIPTABLE.csv == 'miptable'

    def test_field_active_has_correct_json_and_csv(self):
        """Test Field.ACTIVE has correct json and csv values."""
        assert Field.ACTIVE.json == 'active'
        assert Field.ACTIVE.csv == 'active'

    def test_field_producible_has_correct_json_and_csv(self):
        """Test Field.PRODUCIBLE has correct json and csv values."""
        assert Field.PRODUCIBLE.json == 'producible'
        assert Field.PRODUCIBLE.csv == 'producible'

    def test_field_method_has_correct_json_and_csv(self):
        """Test Field.METHOD has correct json and csv values."""
        assert Field.METHOD.json == 'cell_methods'
        assert Field.METHOD.csv == 'cell_methods'

    def test_field_dimensions_has_correct_json_and_csv(self):
        """Test Field.DIMENSIONS has correct json and csv values."""
        assert Field.DIMENSIONS.json == 'dimensions'
        assert Field.DIMENSIONS.csv == 'dimensions'

    def test_field_frequency_has_correct_json_and_csv(self):
        """Test Field.FREQUENCY has correct json and csv values."""
        assert Field.FREQUENCY.json == 'frequency'
        assert Field.FREQUENCY.csv == 'frequency'

    def test_field_in_mappings_has_correct_json_and_csv(self):
        """Test Field.IN_MAPPINGS has correct json and csv values."""
        assert Field.IN_MAPPINGS.json == 'in_mappings'
        assert Field.IN_MAPPINGS.csv == 'in_mappings'

    def test_field_in_model_has_correct_json_and_csv(self):
        """Test Field.IN_MODEL has correct json and csv values."""
        assert Field.IN_MODEL.json == 'in_model'
        assert Field.IN_MODEL.csv == 'in_model'

    def test_field_priority_has_correct_json_and_csv(self):
        """Test Field.PRIORITY has correct json and csv values."""
        assert Field.PRIORITY.json == 'priority'
        assert Field.PRIORITY.csv == 'priority'

    def test_field_ensemble_size_has_correct_json_and_csv(self):
        """Test Field.ENSEMBLE_SIZE has correct json and csv values."""
        assert Field.ENSEMBLE_SIZE.json == 'ensemble_size'
        assert Field.ENSEMBLE_SIZE.csv == 'ensemble_size'

    def test_field_comments_has_correct_json_and_csv(self):
        """Test Field.COMMENTS has correct json and csv values."""
        assert Field.COMMENTS.json == 'comments'
        assert Field.COMMENTS.csv == 'comments'

    def test_field_stream_has_correct_json_and_csv(self):
        """Test Field.STREAM has correct json and csv values."""
        assert Field.STREAM.json == 'stream'
        assert Field.STREAM.csv == 'stream'

    def test_field_enum_is_iterable(self):
        """Test that Field enum is iterable."""
        fields = list(Field)
        assert len(fields) > 0
        assert all(isinstance(field, Field) for field in fields)

    def test_field_enum_members_are_comparable(self):
        """Test that Field enum members can be compared for equality."""
        assert Field.NAME == Field.NAME
        assert Field.NAME != Field.MIPTABLE


class TestJSONTypeEnum:
    """Tests for the JSONType enum class."""

    def test_jsontype_enum_members_exist(self):
        """Test that all expected JSONType enum members exist."""
        expected_members = ['VALUE', 'LIST']
        for member_name in expected_members:
            assert hasattr(JSONType, member_name)

    def test_jsontype_enum_values_are_unique(self):
        """Test that each JSONType enum member has a unique integer value."""
        values = [json_type.value for json_type in JSONType]
        assert len(values) == len(set(values))

    def test_jsontype_enum_values_start_at_one(self):
        """Test that JSONType enum values start at 1 and increment sequentially."""
        values = sorted([json_type.value for json_type in JSONType])
        expected_values = list(range(1, len(JSONType) + 1))
        assert values == expected_values

    def test_jsontype_enum_has_default_value_attribute(self):
        """Test that JSONType enum members have default_value attribute."""
        for json_type in JSONType:
            assert hasattr(json_type, 'default_value')

    def test_jsontype_value_has_correct_default_value(self):
        """Test JSONType.VALUE has correct default_value."""
        assert JSONType.VALUE.default_value == 'not defined'
        assert isinstance(JSONType.VALUE.default_value, str)

    def test_jsontype_list_has_correct_default_value(self):
        """Test JSONType.LIST has correct default_value."""
        assert JSONType.LIST.default_value == ['not defined']
        assert isinstance(JSONType.LIST.default_value, list)
        assert len(JSONType.LIST.default_value) == 1
        assert JSONType.LIST.default_value[0] == 'not defined'

    def test_jsontype_enum_is_iterable(self):
        """Test that JSONType enum is iterable."""
        json_types = list(JSONType)
        assert len(json_types) == 2
        assert all(isinstance(json_type, JSONType) for json_type in json_types)

    def test_jsontype_enum_members_are_comparable(self):
        """Test that JSONType enum members can be compared for equality."""
        assert JSONType.VALUE == JSONType.VALUE
        assert JSONType.VALUE != JSONType.LIST


class TestHeaderFields:
    """Tests for the HEADER_FIELDS constant."""

    def test_header_fields_is_list(self):
        """Test that HEADER_FIELDS is a list."""
        assert isinstance(HEADER_FIELDS, list)

    def test_header_fields_contains_all_csv_field_names(self):
        """Test that HEADER_FIELDS contains the expected CSV field names."""
        expected_fields = [
            'variable_name', 'miptable', 'active', 'producible',
            'cell_methods', 'dimensions', 'frequency', 'in_mappings',
            'in_model', 'priority', 'stream', 'ensemble_size', 'comments'
        ]
        assert len(HEADER_FIELDS) == len(expected_fields)
        assert HEADER_FIELDS == expected_fields

    def test_header_fields_has_correct_order(self):
        """Test that HEADER_FIELDS has fields in the expected order."""
        assert HEADER_FIELDS[0] == Field.NAME.csv
        assert HEADER_FIELDS[1] == Field.MIPTABLE.csv
        assert HEADER_FIELDS[2] == Field.ACTIVE.csv
        assert HEADER_FIELDS[3] == Field.PRODUCIBLE.csv
        assert HEADER_FIELDS[4] == Field.METHOD.csv
        assert HEADER_FIELDS[5] == Field.DIMENSIONS.csv
        assert HEADER_FIELDS[6] == Field.FREQUENCY.csv
        assert HEADER_FIELDS[7] == Field.IN_MAPPINGS.csv
        assert HEADER_FIELDS[8] == Field.IN_MODEL.csv
        assert HEADER_FIELDS[9] == Field.PRIORITY.csv
        assert HEADER_FIELDS[10] == Field.STREAM.csv
        assert HEADER_FIELDS[11] == Field.ENSEMBLE_SIZE.csv
        assert HEADER_FIELDS[12] == Field.COMMENTS.csv

    def test_header_fields_all_strings(self):
        """Test that all items in HEADER_FIELDS are strings."""
        assert all(isinstance(field, str) for field in HEADER_FIELDS)


class TestMappingFields:
    """Tests for the MAPPING_FIELDS constant."""

    def test_mapping_fields_is_dict(self):
        """Test that MAPPING_FIELDS is a dictionary."""
        assert isinstance(MAPPING_FIELDS, dict)

    def test_mapping_fields_has_all_field_mappings(self):
        """Test that MAPPING_FIELDS contains all expected field mappings."""
        expected_mappings = {
            'label': 'variable_name',
            'miptable': 'miptable',
            'active': 'active',
            'producible': 'producible',
            'cell_methods': 'cell_methods',
            'dimensions': 'dimensions',
            'frequency': 'frequency',
            'in_mappings': 'in_mappings',
            'in_model': 'in_model',
            'priority': 'priority',
            'stream': 'stream',
            'ensemble_size': 'ensemble_size',
            'comments': 'comments'
        }
        assert len(MAPPING_FIELDS) == len(expected_mappings)
        assert MAPPING_FIELDS == expected_mappings

    def test_mapping_fields_keys_are_json_field_names(self):
        """Test that MAPPING_FIELDS keys match Field.json values."""
        for field in Field:
            assert field.json in MAPPING_FIELDS

    def test_mapping_fields_values_are_csv_field_names(self):
        """Test that MAPPING_FIELDS values match Field.csv values."""
        for field in Field:
            assert MAPPING_FIELDS[field.json] == field.csv

    def test_mapping_fields_all_keys_strings(self):
        """Test that all keys in MAPPING_FIELDS are strings."""
        assert all(isinstance(key, str) for key in MAPPING_FIELDS.keys())

    def test_mapping_fields_all_values_strings(self):
        """Test that all values in MAPPING_FIELDS are strings."""
        assert all(isinstance(value, str) for value in MAPPING_FIELDS.values())


class TestNotDefined:
    """Tests for the NOT_DEFINED constant."""

    def test_not_defined_is_string(self):
        """Test that NOT_DEFINED is a string."""
        assert isinstance(NOT_DEFINED, str)

    def test_not_defined_has_correct_value(self):
        """Test that NOT_DEFINED has the expected value."""
        assert NOT_DEFINED == 'not defined'

    def test_not_defined_matches_jsontype_value_default(self):
        """Test that NOT_DEFINED matches JSONType.VALUE.default_value."""
        assert NOT_DEFINED == JSONType.VALUE.default_value

    def test_not_defined_matches_jsontype_list_default_element(self):
        """Test that NOT_DEFINED matches element in JSONType.LIST.default_value."""
        assert NOT_DEFINED == JSONType.LIST.default_value[0]
