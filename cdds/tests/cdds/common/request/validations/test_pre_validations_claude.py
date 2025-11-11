# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.common.request.validations.pre_validations module
"""
import pytest
from configparser import ConfigParser
from dataclasses import dataclass
from metomi.isodatetime.data import TimePoint
from typing import Dict, Any

from cdds.common.request.request_section import Section
from cdds.common.request.validations.pre_validations import (
    do_pre_validations,
    validate_time_point,
    validate_bool,
    validate_number,
    validate_float
)


# Test fixtures - create mock Section classes
@dataclass
class MockSection(Section):
    """Mock Section for testing"""
    time_field: TimePoint = None
    bool_field: bool = False
    int_field: int = 0
    float_field: float = 0.0
    str_field: str = ''

    @classmethod
    def name(cls) -> str:
        return 'mock_section'

    @property
    def items(self) -> Dict[str, Any]:
        return {}

    @staticmethod
    def from_config(config: ConfigParser) -> 'MockSection':
        pass

    @staticmethod
    def from_rose_suite_info(suite_info, arguments) -> 'MockSection':
        pass

    def add_to_config(self, config: ConfigParser, *args) -> None:
        pass


@dataclass
class EmptySection(Section):
    """Empty Section for testing edge cases"""

    @classmethod
    def name(cls) -> str:
        return 'empty_section'

    @property
    def items(self) -> Dict[str, Any]:
        return {}

    @staticmethod
    def from_config(config: ConfigParser) -> 'EmptySection':
        pass

    @staticmethod
    def from_rose_suite_info(suite_info, arguments) -> 'EmptySection':
        pass

    def add_to_config(self, config: ConfigParser, *args) -> None:
        pass


class TestValidateTimePoint:
    """Tests for validate_time_point function"""

    def test_validate_time_point_valid(self):
        """Test validate_time_point with valid ISO8601 format"""
        # Should not raise any exception
        validate_time_point('2024-01-01T00:00:00Z', 'test_key', 'test_section')
        validate_time_point('1850-01-01T00:00:00Z', 'test_key', 'test_section')
        validate_time_point('2025-12-31T23:59:59Z', 'test_key', 'test_section')

    def test_validate_time_point_without_z(self):
        """Test validate_time_point with valid format without Z"""
        # Should not raise exception - the parser is flexible
        validate_time_point('2024-01-01T00:00:00', 'test_key', 'test_section')

    def test_validate_time_point_invalid_format(self):
        """Test validate_time_point with invalid date format

        Note: The function only catches ISO8601SyntaxError, but TimePointParser
        can raise BadInputError for out-of-bounds values. This test documents
        the actual behavior where BadInputError is not caught and propagates.
        """
        from metomi.isodatetime.exceptions import BadInputError

        # This will raise BadInputError (not caught by validate_time_point)
        with pytest.raises(BadInputError):
            validate_time_point('2024-13-01T00:00:00Z', 'test_key', 'test_section')

    def test_validate_time_point_invalid_string(self):
        """Test validate_time_point with completely invalid string"""
        with pytest.raises(ValueError) as exc_info:
            validate_time_point('not-a-date', 'my_key', 'my_section')
        assert 'my_key' in str(exc_info.value)
        assert 'my_section' in str(exc_info.value)
        assert 'not-a-date' in str(exc_info.value)

    def test_validate_time_point_empty_string(self):
        """Test validate_time_point with empty string"""
        with pytest.raises(ValueError):
            validate_time_point('', 'test_key', 'test_section')


class TestValidateBool:
    """Tests for validate_bool function"""

    def test_validate_bool_true_lowercase(self):
        """Test validate_bool with 'true'"""
        # Should not raise any exception
        validate_bool('true', 'test_key', 'test_section')

    def test_validate_bool_false_lowercase(self):
        """Test validate_bool with 'false'"""
        # Should not raise any exception
        validate_bool('false', 'test_key', 'test_section')

    def test_validate_bool_true_uppercase(self):
        """Test validate_bool with 'True'"""
        # Should not raise any exception
        validate_bool('True', 'test_key', 'test_section')

    def test_validate_bool_false_uppercase(self):
        """Test validate_bool with 'False'"""
        # Should not raise any exception
        validate_bool('False', 'test_key', 'test_section')

    def test_validate_bool_mixed_case(self):
        """Test validate_bool with mixed case"""
        validate_bool('TrUe', 'test_key', 'test_section')
        validate_bool('FaLsE', 'test_key', 'test_section')

    def test_validate_bool_invalid_value(self):
        """Test validate_bool with invalid boolean string"""
        with pytest.raises(ValueError) as exc_info:
            validate_bool('yes', 'bool_key', 'bool_section')
        assert 'bool_key' in str(exc_info.value)
        assert 'bool_section' in str(exc_info.value)
        assert 'False or True' in str(exc_info.value)

    def test_validate_bool_numeric_string(self):
        """Test validate_bool with numeric string"""
        with pytest.raises(ValueError):
            validate_bool('1', 'test_key', 'test_section')
        with pytest.raises(ValueError):
            validate_bool('0', 'test_key', 'test_section')

    def test_validate_bool_empty_string(self):
        """Test validate_bool with empty string"""
        with pytest.raises(ValueError):
            validate_bool('', 'test_key', 'test_section')


class TestValidateNumber:
    """Tests for validate_number function"""

    def test_validate_number_valid_positive(self):
        """Test validate_number with valid positive integer"""
        # Should not raise any exception
        validate_number('123', 'test_key', 'test_section')
        validate_number('0', 'test_key', 'test_section')

    def test_validate_number_valid_zero(self):
        """Test validate_number with zero"""
        validate_number('0', 'test_key', 'test_section')

    def test_validate_number_large_number(self):
        """Test validate_number with large number"""
        validate_number('99999999999', 'test_key', 'test_section')

    def test_validate_number_negative(self):
        """Test validate_number with negative number (should fail due to isnumeric)"""
        with pytest.raises(ValueError) as exc_info:
            validate_number('-123', 'num_key', 'num_section')
        assert 'num_key' in str(exc_info.value)
        assert 'num_section' in str(exc_info.value)
        assert 'must be a number' in str(exc_info.value)

    def test_validate_number_float(self):
        """Test validate_number with float string (should fail)"""
        with pytest.raises(ValueError):
            validate_number('123.45', 'test_key', 'test_section')

    def test_validate_number_invalid_string(self):
        """Test validate_number with non-numeric string"""
        with pytest.raises(ValueError):
            validate_number('abc', 'test_key', 'test_section')

    def test_validate_number_empty_string(self):
        """Test validate_number with empty string"""
        with pytest.raises(ValueError):
            validate_number('', 'test_key', 'test_section')


class TestValidateFloat:
    """Tests for validate_float function"""

    def test_validate_float_valid_float(self):
        """Test validate_float with valid float"""
        # Should not raise any exception
        validate_float('123.45', 'test_key', 'test_section')
        validate_float('0.0', 'test_key', 'test_section')

    def test_validate_float_valid_integer(self):
        """Test validate_float with integer (should work as it can be cast to float)"""
        validate_float('123', 'test_key', 'test_section')

    def test_validate_float_negative(self):
        """Test validate_float with negative float"""
        validate_float('-123.45', 'test_key', 'test_section')

    def test_validate_float_scientific_notation(self):
        """Test validate_float with scientific notation"""
        validate_float('1.23e10', 'test_key', 'test_section')
        validate_float('1.23e-10', 'test_key', 'test_section')

    def test_validate_float_invalid_string(self):
        """Test validate_float with non-numeric string"""
        with pytest.raises(ValueError) as exc_info:
            validate_float('abc', 'float_key', 'float_section')
        assert 'float_key' in str(exc_info.value)
        assert 'float_section' in str(exc_info.value)
        assert 'must be a number' in str(exc_info.value)

    def test_validate_float_empty_string(self):
        """Test validate_float with empty string"""
        with pytest.raises(ValueError) as exc_info:
            validate_float('', 'float_key', 'float_section')
        assert 'float_key' in str(exc_info.value)
        assert 'float_section' in str(exc_info.value)
        assert 'must be a number' in str(exc_info.value)

    def test_validate_float_infinity(self):
        """Test validate_float with infinity"""
        validate_float('inf', 'test_key', 'test_section')
        validate_float('-inf', 'test_key', 'test_section')


class TestDoPreValidations:
    """Tests for do_pre_validations function"""

    def test_do_pre_validations_valid_time_point(self):
        """Test do_pre_validations with valid TimePoint field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'time_field', '2024-01-01T00:00:00Z')

        # Should not raise any exception
        do_pre_validations(config, MockSection)

    def test_do_pre_validations_valid_bool(self):
        """Test do_pre_validations with valid bool field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'bool_field', 'true')

        # Should not raise any exception
        do_pre_validations(config, MockSection)

    def test_do_pre_validations_valid_int(self):
        """Test do_pre_validations with valid int field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'int_field', '42')

        # Should not raise any exception
        do_pre_validations(config, MockSection)

    def test_do_pre_validations_valid_float(self):
        """Test do_pre_validations with valid float field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'float_field', '3.14')

        # Should not raise any exception
        do_pre_validations(config, MockSection)

    def test_do_pre_validations_valid_string(self):
        """Test do_pre_validations with string field (no validation)"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'str_field', 'some string value')

        # Should not raise any exception - strings don't have validation
        do_pre_validations(config, MockSection)

    def test_do_pre_validations_multiple_fields(self):
        """Test do_pre_validations with multiple valid fields"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'time_field', '2024-01-01T00:00:00Z')
        config.set('mock_section', 'bool_field', 'true')
        config.set('mock_section', 'int_field', '42')
        config.set('mock_section', 'float_field', '3.14')
        config.set('mock_section', 'str_field', 'test')

        # Should not raise any exception
        do_pre_validations(config, MockSection)

    def test_do_pre_validations_invalid_time_point(self):
        """Test do_pre_validations with invalid TimePoint field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'time_field', 'not-a-date')

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, MockSection)
        assert 'time_field' in str(exc_info.value)
        assert 'mock_section' in str(exc_info.value)

    def test_do_pre_validations_invalid_bool(self):
        """Test do_pre_validations with invalid bool field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'bool_field', 'yes')

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, MockSection)
        assert 'bool_field' in str(exc_info.value)
        assert 'mock_section' in str(exc_info.value)

    def test_do_pre_validations_invalid_int(self):
        """Test do_pre_validations with invalid int field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'int_field', 'not-a-number')

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, MockSection)
        assert 'int_field' in str(exc_info.value)
        assert 'mock_section' in str(exc_info.value)

    def test_do_pre_validations_invalid_float(self):
        """Test do_pre_validations with invalid float field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'float_field', 'not-a-float')

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, MockSection)
        assert 'float_field' in str(exc_info.value)
        assert 'mock_section' in str(exc_info.value)

    def test_do_pre_validations_unrecognised_key(self):
        """Test do_pre_validations with unrecognised field"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'unknown_field', 'value')

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, MockSection)
        assert 'unrecognised entry' in str(exc_info.value)
        assert 'unknown_field' in str(exc_info.value)
        assert 'mock_section' in str(exc_info.value)

    def test_do_pre_validations_empty_value(self):
        """Test do_pre_validations with empty value (should skip validation)"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'time_field', '')

        # Should not raise any exception - empty values are skipped
        do_pre_validations(config, MockSection)

    def test_do_pre_validations_empty_section(self):
        """Test do_pre_validations with empty section"""
        config = ConfigParser()
        config.add_section('empty_section')

        # Should not raise any exception - no fields to validate
        do_pre_validations(config, EmptySection)

    def test_do_pre_validations_not_dataclass(self):
        """Test do_pre_validations with non-dataclass section"""

        class NotADataclass(Section):
            @classmethod
            def name(cls) -> str:
                return 'not_dataclass'

            @property
            def items(self) -> Dict[str, Any]:
                return {}

            @staticmethod
            def from_config(config: ConfigParser) -> 'NotADataclass':
                pass

            @staticmethod
            def from_rose_suite_info(suite_info, arguments) -> 'NotADataclass':
                pass

            def add_to_config(self, config: ConfigParser, *args) -> None:
                pass

        config = ConfigParser()
        config.add_section('not_dataclass')

        with pytest.raises(TypeError) as exc_info:
            do_pre_validations(config, NotADataclass)
        assert 'not a dataclass type' in str(exc_info.value)

    def test_do_pre_validations_mixed_valid_and_invalid(self):
        """Test do_pre_validations with mix of valid and invalid fields"""
        config = ConfigParser()
        config.add_section('mock_section')
        config.set('mock_section', 'bool_field', 'true')  # Valid
        config.set('mock_section', 'int_field', 'not-a-number')  # Invalid

        # Should raise error for the first invalid field encountered
        with pytest.raises(ValueError):
            do_pre_validations(config, MockSection)
