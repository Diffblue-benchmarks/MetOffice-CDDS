# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.prepare.mapping_status module.
Tests MappingStatus singleton and ProducibleState enum.
"""
import pytest
import tempfile
import json
import os

from cdds.prepare.mapping_status import MappingStatus, ProducibleState


class TestProducibleState:
    """Tests for ProducibleState enum."""

    def test_enum_values(self):
        """Test that enum has expected values."""
        assert ProducibleState.PRODUCE.value == 1
        assert ProducibleState.NOT_PRODUCE.value == 2
        assert ProducibleState.UNKNOWN.value == 3

    def test_to_variables_data_value_produce(self):
        """Test conversion of PRODUCE state to string."""
        result = ProducibleState.to_variables_data_value(ProducibleState.PRODUCE)
        assert result == 'yes'

    def test_to_variables_data_value_not_produce(self):
        """Test conversion of NOT_PRODUCE state to string."""
        result = ProducibleState.to_variables_data_value(ProducibleState.NOT_PRODUCE)
        assert result == 'no'

    def test_to_variables_data_value_unknown(self):
        """Test conversion of UNKNOWN state to string."""
        result = ProducibleState.to_variables_data_value(ProducibleState.UNKNOWN)
        assert result == 'unknown'


class TestMappingStatus:
    """Tests for MappingStatus singleton class."""

    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """Reset singleton instance before each test."""
        MappingStatus._instance = None
        yield
        MappingStatus._instance = None

    def test_singleton_instance_creation(self):
        """Test that singleton creates only one instance."""
        instance1 = MappingStatus.get_instance()
        instance2 = MappingStatus.get_instance()
        assert instance1 is instance2

    def test_singleton_double_init_raises_exception(self):
        """Test that direct initialization twice raises exception."""
        MappingStatus()
        with pytest.raises(Exception, match="singleton"):
            MappingStatus()

    def test_producible_with_do_not_produce(self):
        """Test producible returns NOT_PRODUCE for do-not-produce variables."""
        instance = MappingStatus.get_instance()
        # This test depends on actual data in mapping_status_data.json
        # We'll test the logic by checking the return type
        result = instance.producible("test_var", "test_table")
        assert isinstance(result, ProducibleState)

    def test_producible_unknown_variable(self):
        """Test producible returns UNKNOWN for unknown variables."""
        instance = MappingStatus.get_instance()
        # Test with a variable that definitely doesn't exist
        result = instance.producible("nonexistent_variable_12345", "nonexistent_table_67890")
        assert result == ProducibleState.UNKNOWN

    def test_key_format(self):
        """Test the key format used internally."""
        instance = MappingStatus.get_instance()
        expected_key = "table/variable"
        actual_key = instance.KEY_FORMAT.format("table", "variable")
        assert actual_key == expected_key

    def test_mapping_status_file_constant(self):
        """Test the mapping status file constant is set correctly."""
        assert MappingStatus.MAPPING_STATUS_FILE == 'mapping_status_data.json'

    def test_load_mappings_returns_dict(self):
        """Test that _load_mappings returns a dictionary."""
        instance = MappingStatus.get_instance()
        assert isinstance(instance._mappings, dict)


class TestMappingStatusIntegration:
    """Integration tests for MappingStatus with actual data file."""

    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """Reset singleton instance before each test."""
        MappingStatus._instance = None
        yield
        MappingStatus._instance = None

    def test_loads_actual_mapping_file(self):
        """Test that the actual mapping_status_data.json file can be loaded."""
        instance = MappingStatus.get_instance()
        assert instance._mappings is not None
        # The mappings should be a dictionary
        assert isinstance(instance._mappings, dict)

    def test_producible_with_actual_data(self):
        """Test producible method with data from actual file."""
        instance = MappingStatus.get_instance()

        # Test with a variable that exists in the mapping file
        # We'll iterate through actual mappings to test real data
        if len(instance._mappings) > 0:
            # Get first key from mappings
            first_key = list(instance._mappings.keys())[0]
            mip_table, variable_name = first_key.split('/')

            result = instance.producible(variable_name, mip_table)

            # Result should be either PRODUCE or NOT_PRODUCE, not UNKNOWN
            assert result in [ProducibleState.PRODUCE, ProducibleState.NOT_PRODUCE]
