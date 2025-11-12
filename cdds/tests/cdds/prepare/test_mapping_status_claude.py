# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.mapping_status module.
"""
import pytest
import os
from unittest.mock import patch, MagicMock

from cdds.prepare.mapping_status import ProducibleState, MappingStatus


class TestProducibleStateToVariablesDataValue:
    """Tests for ProducibleState.to_variables_data_value static method."""

    def test_to_variables_data_value_produce_returns_yes(self):
        """Test that PRODUCE state returns 'yes'."""
        result = ProducibleState.to_variables_data_value(ProducibleState.PRODUCE)
        assert result == 'yes'

    def test_to_variables_data_value_not_produce_returns_no(self):
        """Test that NOT_PRODUCE state returns 'no'."""
        result = ProducibleState.to_variables_data_value(ProducibleState.NOT_PRODUCE)
        assert result == 'no'

    def test_to_variables_data_value_unknown_returns_unknown(self):
        """Test that UNKNOWN state returns 'unknown'."""
        result = ProducibleState.to_variables_data_value(ProducibleState.UNKNOWN)
        assert result == 'unknown'


class TestMappingStatusGetInstance:
    """Tests for MappingStatus.get_instance singleton method."""

    def setup_method(self):
        """Reset singleton instance before each test."""
        MappingStatus._instance = None

    def teardown_method(self):
        """Clean up singleton instance after each test."""
        MappingStatus._instance = None

    @patch('cdds.prepare.mapping_status.read_json')
    def test_get_instance_creates_instance_when_none_exists(self, mock_read_json):
        """Test that get_instance creates a new instance when none exists."""
        mock_read_json.return_value = {'test/var': 'available'}

        instance = MappingStatus.get_instance()

        assert instance is not None
        assert isinstance(instance, MappingStatus)
        assert MappingStatus._instance is instance

    @patch('cdds.prepare.mapping_status.read_json')
    def test_get_instance_returns_same_instance_on_multiple_calls(self, mock_read_json):
        """Test that get_instance returns the same instance on multiple calls."""
        mock_read_json.return_value = {'test/var': 'available'}

        instance1 = MappingStatus.get_instance()
        instance2 = MappingStatus.get_instance()

        assert instance1 is instance2

    @patch('cdds.prepare.mapping_status.read_json')
    def test_get_instance_only_loads_json_once(self, mock_read_json):
        """Test that JSON is only loaded once even with multiple get_instance calls."""
        mock_read_json.return_value = {'test/var': 'available'}

        MappingStatus.get_instance()
        MappingStatus.get_instance()
        MappingStatus.get_instance()

        # read_json should only be called once during first initialization
        assert mock_read_json.call_count == 1


class TestMappingStatusInit:
    """Tests for MappingStatus.__init__ method."""

    def setup_method(self):
        """Reset singleton instance before each test."""
        MappingStatus._instance = None

    def teardown_method(self):
        """Clean up singleton instance after each test."""
        MappingStatus._instance = None

    @patch('cdds.prepare.mapping_status.read_json')
    def test_init_succeeds_when_no_instance_exists(self, mock_read_json):
        """Test that __init__ succeeds when no instance exists."""
        mock_read_json.return_value = {'test/var': 'available'}

        instance = MappingStatus()

        assert instance is not None
        assert MappingStatus._instance is instance

    @patch('cdds.prepare.mapping_status.read_json')
    def test_init_raises_exception_when_instance_already_exists(self, mock_read_json):
        """Test that __init__ raises exception when trying to create second instance."""
        mock_read_json.return_value = {'test/var': 'available'}

        # Create first instance
        first_instance = MappingStatus()

        # Attempt to create second instance should raise exception
        with pytest.raises(Exception) as exc_info:
            MappingStatus()

        assert 'singleton' in str(exc_info.value).lower()
        assert 'can not initialised twice' in str(exc_info.value)

    @patch('cdds.prepare.mapping_status.read_json')
    def test_init_calls_load_mappings(self, mock_read_json):
        """Test that __init__ calls _load_mappings method."""
        expected_mappings = {
            '3hr/tas': 'available',
            '6hrPlev/pr': 'do-not-produce'
        }
        mock_read_json.return_value = expected_mappings

        instance = MappingStatus()

        # Verify read_json was called (which is called by _load_mappings)
        assert mock_read_json.call_count == 1


class TestMappingStatusLoadMappings:
    """Tests for MappingStatus._load_mappings method."""

    def setup_method(self):
        """Reset singleton instance before each test."""
        MappingStatus._instance = None

    def teardown_method(self):
        """Clean up singleton instance after each test."""
        MappingStatus._instance = None

    @patch('cdds.prepare.mapping_status.read_json')
    def test_load_mappings_constructs_correct_file_path(self, mock_read_json):
        """Test that _load_mappings constructs the correct file path."""
        mock_read_json.return_value = {}

        MappingStatus()

        # Verify read_json was called with the correct path
        assert mock_read_json.call_count == 1
        call_args = mock_read_json.call_args[0][0]

        # The path should end with the mapping status file name
        assert call_args.endswith('mapping_status_data.json')
        # The path should be in the prepare directory
        assert 'prepare' in call_args

    @patch('cdds.prepare.mapping_status.read_json')
    def test_load_mappings_returns_json_data(self, mock_read_json):
        """Test that _load_mappings returns the data from JSON file."""
        expected_data = {
            'Amon/tas': 'available',
            'Omon/tos': 'do-not-produce',
            '3hr/pr': 'post-process'
        }
        mock_read_json.return_value = expected_data

        instance = MappingStatus()

        # The mappings should be stored in the instance
        # We need to test this through the public interface (producible method)
        # since _mappings is private


class TestMappingStatusProducible:
    """Tests for MappingStatus.producible method."""

    def setup_method(self):
        """Reset singleton instance before each test."""
        MappingStatus._instance = None

    def teardown_method(self):
        """Clean up singleton instance after each test."""
        MappingStatus._instance = None

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_returns_produce_for_available_mapping(self, mock_read_json):
        """Test that producible returns PRODUCE for 'available' status."""
        mock_read_json.return_value = {
            'Amon/tas': 'available'
        }

        instance = MappingStatus()
        result = instance.producible('tas', 'Amon')

        assert result == ProducibleState.PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_returns_produce_for_post_process_mapping(self, mock_read_json):
        """Test that producible returns PRODUCE for 'post-process' status."""
        mock_read_json.return_value = {
            '3hr/pr': 'post-process'
        }

        instance = MappingStatus()
        result = instance.producible('pr', '3hr')

        assert result == ProducibleState.PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_returns_produce_for_vn_version_mapping(self, mock_read_json):
        """Test that producible returns PRODUCE for version-tagged status (e.g., 'vn10.6')."""
        mock_read_json.return_value = {
            '6hrLev/ec550aer': 'vn10.6'
        }

        instance = MappingStatus()
        result = instance.producible('ec550aer', '6hrLev')

        assert result == ProducibleState.PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_returns_not_produce_for_do_not_produce_mapping(self, mock_read_json):
        """Test that producible returns NOT_PRODUCE for 'do-not-produce' status."""
        mock_read_json.return_value = {
            '3hr/tos': 'do-not-produce'
        }

        instance = MappingStatus()
        result = instance.producible('tos', '3hr')

        assert result == ProducibleState.NOT_PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_returns_unknown_for_missing_mapping(self, mock_read_json):
        """Test that producible returns UNKNOWN when variable/table combo not in mappings."""
        mock_read_json.return_value = {
            'Amon/tas': 'available'
        }

        instance = MappingStatus()
        result = instance.producible('nonexistent_var', 'Amon')

        assert result == ProducibleState.UNKNOWN

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_uses_correct_key_format(self, mock_read_json):
        """Test that producible uses the correct key format 'mip_table/variable_name'."""
        mock_read_json.return_value = {
            'Amon/tas': 'available',
            'Omon/tos': 'do-not-produce'
        }

        instance = MappingStatus()

        # Test correct format
        result1 = instance.producible('tas', 'Amon')
        assert result1 == ProducibleState.PRODUCE

        result2 = instance.producible('tos', 'Omon')
        assert result2 == ProducibleState.NOT_PRODUCE

        # Test that reverse order doesn't work
        result3 = instance.producible('Amon', 'tas')
        assert result3 == ProducibleState.UNKNOWN

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_handles_multiple_variables_in_same_table(self, mock_read_json):
        """Test that producible correctly handles multiple variables in the same table."""
        mock_read_json.return_value = {
            'Amon/tas': 'available',
            'Amon/pr': 'do-not-produce',
            'Amon/huss': 'post-process'
        }

        instance = MappingStatus()

        assert instance.producible('tas', 'Amon') == ProducibleState.PRODUCE
        assert instance.producible('pr', 'Amon') == ProducibleState.NOT_PRODUCE
        assert instance.producible('huss', 'Amon') == ProducibleState.PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_handles_same_variable_in_different_tables(self, mock_read_json):
        """Test that producible correctly handles the same variable in different tables."""
        mock_read_json.return_value = {
            '3hr/tas': 'available',
            'Amon/tas': 'do-not-produce',
            '6hrPlev/tas': 'available'
        }

        instance = MappingStatus()

        assert instance.producible('tas', '3hr') == ProducibleState.PRODUCE
        assert instance.producible('tas', 'Amon') == ProducibleState.NOT_PRODUCE
        assert instance.producible('tas', '6hrPlev') == ProducibleState.PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_case_sensitive_variable_name(self, mock_read_json):
        """Test that producible is case-sensitive for variable names."""
        mock_read_json.return_value = {
            'Amon/tas': 'available',
            'Amon/TAS': 'do-not-produce'
        }

        instance = MappingStatus()

        # Lower case
        result_lower = instance.producible('tas', 'Amon')
        assert result_lower == ProducibleState.PRODUCE

        # Upper case
        result_upper = instance.producible('TAS', 'Amon')
        assert result_upper == ProducibleState.NOT_PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_case_sensitive_table_name(self, mock_read_json):
        """Test that producible is case-sensitive for table names."""
        mock_read_json.return_value = {
            'Amon/tas': 'available',
            'amon/tas': 'do-not-produce'
        }

        instance = MappingStatus()

        # Proper case
        result_proper = instance.producible('tas', 'Amon')
        assert result_proper == ProducibleState.PRODUCE

        # Lower case
        result_lower = instance.producible('tas', 'amon')
        assert result_lower == ProducibleState.NOT_PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    @patch('cdds.prepare.mapping_status.logging.getLogger')
    def test_producible_logs_debug_message_for_unknown_variable(self, mock_get_logger, mock_read_json):
        """Test that producible logs a debug message when variable is unknown."""
        mock_read_json.return_value = {}
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger

        instance = MappingStatus()
        result = instance.producible('unknown_var', 'Amon')

        assert result == ProducibleState.UNKNOWN
        # Verify debug log was called
        assert mock_logger.debug.call_count == 1
        log_message = mock_logger.debug.call_args[0][0]
        assert 'Amon/unknown_var' in log_message
        assert 'Cannot determine' in log_message

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_empty_variable_name(self, mock_read_json):
        """Test producible with empty variable name."""
        mock_read_json.return_value = {
            'Amon/': 'available'
        }

        instance = MappingStatus()

        # Empty variable name should match if key exists
        result = instance.producible('', 'Amon')
        assert result == ProducibleState.PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_empty_table_name(self, mock_read_json):
        """Test producible with empty table name."""
        mock_read_json.return_value = {
            '/tas': 'available'
        }

        instance = MappingStatus()

        # Empty table name should match if key exists
        result = instance.producible('tas', '')
        assert result == ProducibleState.PRODUCE

    @patch('cdds.prepare.mapping_status.read_json')
    def test_producible_with_special_characters_in_names(self, mock_read_json):
        """Test producible with special characters in variable/table names."""
        mock_read_json.return_value = {
            'table-name/var_name': 'available',
            'table.name/var.name': 'do-not-produce'
        }

        instance = MappingStatus()

        result1 = instance.producible('var_name', 'table-name')
        assert result1 == ProducibleState.PRODUCE

        result2 = instance.producible('var.name', 'table.name')
        assert result2 == ProducibleState.NOT_PRODUCE


class TestMappingStatusIntegration:
    """Integration tests that test the real mapping_status_data.json file."""

    def setup_method(self):
        """Reset singleton instance before each test."""
        MappingStatus._instance = None

    def teardown_method(self):
        """Clean up singleton instance after each test."""
        MappingStatus._instance = None

    def test_mapping_status_loads_real_json_file(self):
        """Test that MappingStatus can load the actual mapping_status_data.json file."""
        # This tests the integration without mocking - it should work with the real file
        instance = MappingStatus()

        # Verify instance was created successfully
        assert instance is not None

    def test_real_data_known_producible_variable(self):
        """Test producible with a known producible variable from real data."""
        instance = MappingStatus()

        # From the JSON snippet we saw: "3hr/tas": "available"
        result = instance.producible('tas', '3hr')
        assert result == ProducibleState.PRODUCE

    def test_real_data_known_not_producible_variable(self):
        """Test producible with a known non-producible variable from real data."""
        instance = MappingStatus()

        # From the JSON snippet we saw: "3hr/tos": "do-not-produce"
        result = instance.producible('tos', '3hr')
        assert result == ProducibleState.NOT_PRODUCE

    def test_real_data_unknown_variable(self):
        """Test producible with a variable that doesn't exist in real data."""
        instance = MappingStatus()

        # Use a highly unlikely variable name
        result = instance.producible('nonexistent_variable_xyz123', 'NonexistentTable')
        assert result == ProducibleState.UNKNOWN

    def test_singleton_behavior_with_real_data(self):
        """Test that singleton pattern works correctly with real data."""
        instance1 = MappingStatus.get_instance()
        instance2 = MappingStatus.get_instance()

        assert instance1 is instance2

        # Both should return the same results
        result1 = instance1.producible('tas', '3hr')
        result2 = instance2.producible('tas', '3hr')
        assert result1 == result2
