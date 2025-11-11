"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteInfo.license method.

This module tests the license method which:
- Returns the license from data if it exists and is not empty
- Falls back to the plugin's license if not defined in data
- Requires a plugin to be loaded for fallback case
"""

import pytest

from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo
from cdds.common.plugins.plugins import PluginStore
from cdds.common.plugins.plugin_loader import load_plugin


class TestRoseSuiteInfoLicense:
    """Tests for the RoseSuiteInfo.license method."""

    def setup_method(self):
        """Set up for each test - clean the plugin store."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up after each test - clean the plugin store."""
        PluginStore.clean_instance()

    def test_license_from_data_when_present(self):
        """Test that license returns value from data when present."""
        # Load a plugin (required for RoseSuiteInfo to work)
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={
            'license': 'Custom License Text'
        })

        result = rose_suite_info.license()

        assert result == 'Custom License Text'

    def test_license_from_data_with_long_text(self):
        """Test license with long license text in data."""
        load_plugin('CMIP6')

        long_license = (
            'This is a very long license text that spans multiple lines. '
            'It contains detailed terms and conditions about the usage of '
            'the data, including attribution requirements, limitations, '
            'and warranty disclaimers.'
        )

        rose_suite_info = RoseSuiteInfo(data={
            'license': long_license
        })

        result = rose_suite_info.license()

        assert result == long_license

    def test_license_from_plugin_when_not_in_data(self):
        """Test that license falls back to plugin when not in data."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'mip-era': 'CMIP6'
        })

        result = rose_suite_info.license()

        # Should return the CMIP6 plugin license
        assert isinstance(result, str)
        assert len(result) > 0
        # Verify it's the CMIP6 license (contains characteristic text)
        assert 'CMIP6' in result
        assert 'Creative Commons' in result

    def test_license_from_plugin_when_empty_string(self):
        """Test that license falls back to plugin when data has empty string."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={
            'license': ''
        })

        result = rose_suite_info.license()

        # Should return the plugin license when data license is empty string
        assert isinstance(result, str)
        assert len(result) > 0
        assert 'CMIP6' in result

    def test_license_from_data_with_special_characters(self):
        """Test license with special characters in data."""
        load_plugin('CMIP6')

        special_license = 'License © 2025 with special chars: é, ñ, ü, and URLs: https://example.com'

        rose_suite_info = RoseSuiteInfo(data={
            'license': special_license
        })

        result = rose_suite_info.license()

        assert result == special_license

    def test_license_from_data_with_newlines(self):
        """Test license with newlines in data."""
        load_plugin('CMIP6')

        multiline_license = 'Line 1\nLine 2\nLine 3'

        rose_suite_info = RoseSuiteInfo(data={
            'license': multiline_license
        })

        result = rose_suite_info.license()

        assert result == multiline_license
        assert '\n' in result

    def test_license_returns_string(self):
        """Test that license always returns a string."""
        load_plugin('CMIP6')

        # Test with data license
        rose_suite_info1 = RoseSuiteInfo(data={'license': 'Test License'})
        result1 = rose_suite_info1.license()
        assert isinstance(result1, str)

        # Test with plugin fallback
        rose_suite_info2 = RoseSuiteInfo(data={})
        result2 = rose_suite_info2.license()
        assert isinstance(result2, str)

    def test_license_with_cmip6_plus_plugin(self):
        """Test license with CMIP6Plus plugin."""
        load_plugin('CMIP6Plus')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.license()

        # Should return CMIP6Plus plugin license
        assert isinstance(result, str)
        assert len(result) > 0

    def test_license_with_gcmodeldev_plugin(self):
        """Test license with GCModelDev plugin."""
        load_plugin('GCModelDev')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.license()

        # Should return GCModelDev plugin license
        assert isinstance(result, str)
        assert len(result) > 0

    def test_license_with_cordex_plugin(self):
        """Test license with CORDEX plugin."""
        load_plugin('CORDEX')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.license()

        # Should return CORDEX plugin license
        assert isinstance(result, str)
        assert len(result) > 0

    def test_license_data_overrides_plugin(self):
        """Test that data license always takes precedence over plugin license."""
        load_plugin('CMIP6')

        custom_license = 'My Custom License'
        rose_suite_info = RoseSuiteInfo(data={'license': custom_license})

        result = rose_suite_info.license()

        # Should be custom license, not CMIP6 plugin license
        assert result == custom_license
        assert 'CMIP6' not in result
        assert 'Creative Commons' not in result

    def test_license_with_whitespace_in_data(self):
        """Test license with whitespace-only string is treated as empty."""
        load_plugin('CMIP6')

        # Note: The condition checks if data['license'] is truthy
        # An all-whitespace string is truthy in Python
        rose_suite_info = RoseSuiteInfo(data={'license': '   '})

        result = rose_suite_info.license()

        # Whitespace-only string is truthy, so it should return the whitespace
        assert result == '   '

    def test_license_key_not_in_data(self):
        """Test license when 'license' key is not in data at all."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'mip-era': 'CMIP6'
        })

        result = rose_suite_info.license()

        # Should fall back to plugin
        assert isinstance(result, str)
        assert 'CMIP6' in result

    def test_license_with_empty_data_dict(self):
        """Test license with completely empty data dictionary."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.license()

        # Should fall back to plugin
        assert isinstance(result, str)
        assert len(result) > 0

    def test_license_with_none_value_falls_back_to_plugin(self):
        """Test that None value in data causes fallback to plugin."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={'license': None})

        result = rose_suite_info.license()

        # None is falsy, so should fall back to plugin
        assert isinstance(result, str)
        assert 'CMIP6' in result

    def test_license_case_sensitive_key(self):
        """Test that 'license' key is case-sensitive."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={
            'License': 'Should Not Match',  # Capital L
            'LICENSE': 'Should Also Not Match'
        })

        result = rose_suite_info.license()

        # Should fall back to plugin because 'license' (lowercase) is not present
        assert 'CMIP6' in result
        assert 'Should Not Match' not in result

    def test_license_with_different_data_keys(self):
        """Test license with various other keys in data but no license."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'start-date': '1850-01-01',
            'end-date': '1950-01-01',
            'mip-era': 'CMIP6',
            'institution': 'Met Office'
        })

        result = rose_suite_info.license()

        # Should fall back to plugin
        assert 'CMIP6' in result

    def test_license_consistency_multiple_calls(self):
        """Test that calling license multiple times returns same result."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={'license': 'Test License'})

        result1 = rose_suite_info.license()
        result2 = rose_suite_info.license()
        result3 = rose_suite_info.license()

        assert result1 == result2 == result3

    def test_license_plugin_fallback_consistency(self):
        """Test that plugin fallback is consistent across calls."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result1 = rose_suite_info.license()
        result2 = rose_suite_info.license()

        assert result1 == result2
        assert 'CMIP6' in result1

    def test_license_with_numeric_string(self):
        """Test license with numeric string value."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={'license': '12345'})

        result = rose_suite_info.license()

        assert result == '12345'
