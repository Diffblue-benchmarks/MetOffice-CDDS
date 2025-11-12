"""
Tests for cdds.common.request.conversion_section module.

This module tests the ConversionSection class and conversion_defaults function,
which handle conversion configuration for the CDDS request system.
"""

import pytest
from configparser import ConfigParser
from unittest.mock import patch, MagicMock
import os

from cdds.common.request.conversion_section import (
    ConversionSection,
    conversion_defaults
)
from cdds.common.platforms import Facility
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, RoseSuiteArguments


class TestConversionDefaults:
    """Test suite for conversion_defaults() function."""

    @patch('cdds.common.request.conversion_section.whereami')
    def test_defaults_for_met_office_facility(self, mock_whereami):
        """Test that conversion_defaults returns correct values for Met Office."""
        mock_whereami.return_value = Facility.MET_OFFICE

        result = conversion_defaults()

        assert result['no_email_notifications'] is True
        assert result['skip_extract'] is False
        assert result['skip_extract_validation'] is False
        assert result['skip_configure'] is False
        assert result['skip_qc'] is False
        assert result['skip_archive'] is False
        assert result['continue_if_mip_convert_failed'] is False
        assert result['delete_preexisting_proc_dir'] is False
        assert result['delete_preexisting_data_dir'] is False

    @patch('cdds.common.request.conversion_section.whereami')
    def test_defaults_for_jasmin_facility(self, mock_whereami):
        """Test that conversion_defaults returns correct values for JASMIN."""
        mock_whereami.return_value = Facility.JASMIN

        result = conversion_defaults()

        assert result['no_email_notifications'] is True
        assert result['skip_extract'] is True  # JASMIN exception
        assert result['skip_extract_validation'] is False
        assert result['skip_configure'] is False
        assert result['skip_qc'] is False
        assert result['skip_archive'] is True  # JASMIN exception
        assert result['continue_if_mip_convert_failed'] is False
        assert result['delete_preexisting_proc_dir'] is False
        assert result['delete_preexisting_data_dir'] is False

    @patch('cdds.common.request.conversion_section.whereami')
    def test_defaults_returns_dict(self, mock_whereami):
        """Test that conversion_defaults returns a dictionary."""
        mock_whereami.return_value = Facility.MET_OFFICE

        result = conversion_defaults()

        assert isinstance(result, dict)
        assert len(result) == 9


class TestConversionSectionName:
    """Test suite for ConversionSection.name() classmethod."""

    def test_name_returns_conversion(self):
        """Test that name() returns 'conversion'."""
        result = ConversionSection.name()

        assert result == 'conversion'

    def test_name_callable_without_instance(self):
        """Test that name() is callable as classmethod."""
        result = ConversionSection.name()

        assert isinstance(result, str)


class TestConversionSectionItems:
    """Test suite for ConversionSection.items property."""

    def test_items_returns_dict_with_defaults(self):
        """Test that items property returns a dictionary with all fields."""
        section = ConversionSection()

        result = section.items

        assert isinstance(result, dict)
        assert 'skip_extract' in result
        assert 'skip_extract_validation' in result
        assert 'skip_configure' in result
        assert 'skip_qc' in result
        assert 'skip_archive' in result
        assert 'cylc_args' in result
        assert 'no_email_notifications' in result

    def test_items_returns_custom_values(self):
        """Test that items property returns custom values when set."""
        section = ConversionSection(
            skip_extract=True,
            skip_qc=True,
            cylc_args=['--debug'],
            model_params_dir='/test/path'
        )

        result = section.items

        assert result['skip_extract'] is True
        assert result['skip_qc'] is True
        assert result['cylc_args'] == ['--debug']
        assert result['model_params_dir'] == '/test/path'

    def test_items_includes_all_fields(self):
        """Test that items property includes all dataclass fields."""
        section = ConversionSection()

        result = section.items

        # Check for all expected fields from the dataclass
        expected_fields = [
            'skip_extract', 'skip_extract_validation', 'skip_configure',
            'skip_qc', 'skip_archive', 'cylc_args', 'no_email_notifications',
            'scale_memory_limits', 'override_cycling_frequency', 'slicing',
            'model_params_dir', 'continue_if_mip_convert_failed',
            'delete_preexisting_proc_dir', 'delete_preexisting_data_dir',
            'mip_convert_plugin', 'mip_convert_external_plugin',
            'mip_convert_external_plugin_location', 'jasmin_account'
        ]

        for field in expected_fields:
            assert field in result


class TestConversionSectionFromConfig:
    """Test suite for ConversionSection.from_config() staticmethod."""

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_config_without_section_uses_defaults(self, mock_whereami):
        """Test from_config returns defaults when section doesn't exist."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()

        result = ConversionSection.from_config(config)

        assert isinstance(result, ConversionSection)
        assert result.skip_extract is False
        assert result.skip_archive is False
        assert result.no_email_notifications is True
        assert result.cylc_args == []

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_config_with_boolean_values(self, mock_whereami):
        """Test from_config correctly parses boolean values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()
        config.add_section('conversion')
        config.set('conversion', 'skip_extract', 'true')
        config.set('conversion', 'skip_qc', 'false')
        config.set('conversion', 'no_email_notifications', 'false')

        result = ConversionSection.from_config(config)

        assert result.skip_extract is True
        assert result.skip_qc is False
        assert result.no_email_notifications is False

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_config_with_list_values(self, mock_whereami):
        """Test from_config correctly parses list values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()
        config.add_section('conversion')
        config.set('conversion', 'cylc_args', '--debug --verbose')
        config.set('conversion', 'override_cycling_frequency', 'stream1=freq1 stream2=freq2')
        config.set('conversion', 'slicing', 'stream1=P1Y stream2=P2Y')

        result = ConversionSection.from_config(config)

        assert result.cylc_args == ['--debug', '--verbose']
        assert result.override_cycling_frequency == ['stream1=freq1', 'stream2=freq2']
        assert result.slicing == ['stream1=P1Y', 'stream2=P2Y']

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_config_with_float_value(self, mock_whereami):
        """Test from_config correctly parses float values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()
        config.add_section('conversion')
        config.set('conversion', 'scale_memory_limits', '1.5')

        result = ConversionSection.from_config(config)

        assert result.scale_memory_limits == 1.5
        assert isinstance(result.scale_memory_limits, float)

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_config_with_string_values(self, mock_whereami):
        """Test from_config correctly handles string values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()
        config.add_section('conversion')
        config.set('conversion', 'mip_convert_plugin', 'my_plugin')
        config.set('conversion', 'jasmin_account', 'test_account')

        result = ConversionSection.from_config(config)

        assert result.mip_convert_plugin == 'my_plugin'
        assert result.jasmin_account == 'test_account'

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_config_expands_model_params_dir_path(self, mock_whereami):
        """Test from_config expands paths for model_params_dir."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()
        config.add_section('conversion')
        # Use a relative path that will be expanded
        config.set('conversion', 'model_params_dir', 'relative/path')

        result = ConversionSection.from_config(config)

        # The path should be absolute after expansion
        assert os.path.isabs(result.model_params_dir)
        assert 'relative/path' in result.model_params_dir

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_config_empty_list_values(self, mock_whereami):
        """Test from_config handles empty list values correctly."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()
        config.add_section('conversion')
        config.set('conversion', 'cylc_args', '')
        config.set('conversion', 'override_cycling_frequency', '')

        result = ConversionSection.from_config(config)

        assert result.cylc_args == []
        assert result.override_cycling_frequency == []

    @patch('cdds.common.request.conversion_section.whereami')
    @patch('cdds.common.request.conversion_section.do_pre_validations')
    def test_from_config_calls_pre_validations(self, mock_validations, mock_whereami):
        """Test from_config calls do_pre_validations when section exists."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()
        config.add_section('conversion')

        result = ConversionSection.from_config(config)

        mock_validations.assert_called_once_with(config, ConversionSection)

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_config_merges_with_defaults(self, mock_whereami):
        """Test from_config merges config values with defaults."""
        mock_whereami.return_value = Facility.MET_OFFICE
        config = ConfigParser()
        config.add_section('conversion')
        config.set('conversion', 'skip_extract', 'true')
        # Don't set other values, they should come from defaults

        result = ConversionSection.from_config(config)

        assert result.skip_extract is True  # From config
        assert result.skip_qc is False  # From defaults
        assert result.no_email_notifications is True  # From defaults


class TestConversionSectionFromRoseSuiteInfo:
    """Test suite for ConversionSection.from_rose_suite_info() staticmethod."""

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_rose_suite_info_returns_defaults(self, mock_whereami):
        """Test from_rose_suite_info returns section with defaults."""
        mock_whereami.return_value = Facility.MET_OFFICE
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = ConversionSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, ConversionSection)
        assert result.skip_extract is False
        assert result.no_email_notifications is True

    @patch('cdds.common.request.conversion_section.whereami')
    def test_from_rose_suite_info_with_jasmin_facility(self, mock_whereami):
        """Test from_rose_suite_info with JASMIN facility defaults."""
        mock_whereami.return_value = Facility.JASMIN
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = ConversionSection.from_rose_suite_info(suite_info, arguments)

        assert result.skip_extract is True
        assert result.skip_archive is True


class TestConversionSectionAddToConfig:
    """Test suite for ConversionSection.add_to_config() method."""

    @patch('cdds.common.request.conversion_section.whereami')
    def test_add_to_config_creates_section(self, mock_whereami):
        """Test add_to_config creates conversion section in config."""
        mock_whereami.return_value = Facility.MET_OFFICE
        section = ConversionSection()
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('conversion')

    @patch('cdds.common.request.conversion_section.whereami')
    def test_add_to_config_writes_boolean_values(self, mock_whereami):
        """Test add_to_config correctly writes boolean values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        section = ConversionSection(skip_extract=True, skip_qc=False)
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('conversion', 'skip_extract') == 'True'
        assert config.get('conversion', 'skip_qc') == 'False'

    @patch('cdds.common.request.conversion_section.whereami')
    def test_add_to_config_writes_list_values(self, mock_whereami):
        """Test add_to_config correctly writes list values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        section = ConversionSection(
            cylc_args=['--debug', '--verbose'],
            override_cycling_frequency=['stream1=freq1']
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('conversion', 'cylc_args') == '--debug --verbose'
        assert config.get('conversion', 'override_cycling_frequency') == 'stream1=freq1'

    @patch('cdds.common.request.conversion_section.whereami')
    def test_add_to_config_writes_empty_list_values(self, mock_whereami):
        """Test add_to_config correctly writes empty list values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        section = ConversionSection(cylc_args=[])
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('conversion', 'cylc_args') == ''

    @patch('cdds.common.request.conversion_section.whereami')
    def test_add_to_config_writes_string_values(self, mock_whereami):
        """Test add_to_config correctly writes string values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        section = ConversionSection(
            mip_convert_plugin='my_plugin',
            jasmin_account='test_account'
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('conversion', 'mip_convert_plugin') == 'my_plugin'
        assert config.get('conversion', 'jasmin_account') == 'test_account'

    @patch('cdds.common.request.conversion_section.whereami')
    def test_add_to_config_writes_float_value(self, mock_whereami):
        """Test add_to_config correctly writes float values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        section = ConversionSection(scale_memory_limits=1.5)
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('conversion', 'scale_memory_limits') == '1.5'

    @patch('cdds.common.request.conversion_section.whereami')
    def test_add_to_config_uses_defaults_for_empty_values(self, mock_whereami):
        """Test add_to_config uses defaults when values are empty."""
        mock_whereami.return_value = Facility.MET_OFFICE
        section = ConversionSection(model_params_dir='')
        config = ConfigParser()

        section.add_to_config(config)

        # Empty string should be written as empty string
        assert config.get('conversion', 'model_params_dir') == ''

    @patch('cdds.common.request.conversion_section.whereami')
    def test_add_to_config_roundtrip(self, mock_whereami):
        """Test that add_to_config -> from_config preserves values."""
        mock_whereami.return_value = Facility.MET_OFFICE
        original = ConversionSection(
            skip_extract=True,
            skip_qc=True,
            cylc_args=['--debug'],
            scale_memory_limits=2.0,
            mip_convert_plugin='test_plugin'
        )
        config = ConfigParser()

        original.add_to_config(config)
        loaded = ConversionSection.from_config(config)

        assert loaded.skip_extract == original.skip_extract
        assert loaded.skip_qc == original.skip_qc
        assert loaded.cylc_args == original.cylc_args
        assert loaded.scale_memory_limits == original.scale_memory_limits
        assert loaded.mip_convert_plugin == original.mip_convert_plugin


class TestConversionSectionIntegration:
    """Integration tests for ConversionSection."""

    @patch('cdds.common.request.conversion_section.whereami')
    def test_dataclass_initialization_with_defaults(self, mock_whereami):
        """Test that ConversionSection can be initialized with default values."""
        section = ConversionSection()

        assert section.skip_extract is False
        assert section.skip_extract_validation is False
        assert section.cylc_args == []
        assert section.no_email_notifications is True
        assert section.scale_memory_limits is None

    @patch('cdds.common.request.conversion_section.whereami')
    def test_dataclass_initialization_with_custom_values(self, mock_whereami):
        """Test that ConversionSection can be initialized with custom values."""
        section = ConversionSection(
            skip_extract=True,
            cylc_args=['--verbose'],
            scale_memory_limits=1.5,
            model_params_dir='/test'
        )

        assert section.skip_extract is True
        assert section.cylc_args == ['--verbose']
        assert section.scale_memory_limits == 1.5
        assert section.model_params_dir == '/test'

    @patch('cdds.common.request.conversion_section.whereami')
    def test_full_workflow_config_save_load(self, mock_whereami):
        """Test complete workflow: create section, save to config, load from config."""
        mock_whereami.return_value = Facility.MET_OFFICE

        # Create section with custom values
        original = ConversionSection(
            skip_extract=True,
            skip_configure=True,
            cylc_args=['--debug', '--verbose'],
            override_cycling_frequency=['stream1=P1Y'],
            scale_memory_limits=2.5,
            model_params_dir='test/path',
            mip_convert_plugin='custom_plugin',
            continue_if_mip_convert_failed=True
        )

        # Save to config
        config = ConfigParser()
        original.add_to_config(config)

        # Verify section exists
        assert config.has_section('conversion')

        # Load from config
        loaded = ConversionSection.from_config(config)

        # Verify all values match
        assert loaded.skip_extract == original.skip_extract
        assert loaded.skip_configure == original.skip_configure
        assert loaded.cylc_args == original.cylc_args
        assert loaded.override_cycling_frequency == original.override_cycling_frequency
        assert loaded.scale_memory_limits == original.scale_memory_limits
        assert loaded.mip_convert_plugin == original.mip_convert_plugin
        assert loaded.continue_if_mip_convert_failed == original.continue_if_mip_convert_failed
