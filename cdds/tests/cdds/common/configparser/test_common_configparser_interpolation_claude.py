# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.configparser.interpolation module.
"""
import os
from configparser import ConfigParser
from unittest.mock import Mock

import pytest

from cdds.common.configparser.interpolation import EnvInterpolation


class TestEnvInterpolation:
    """Tests for EnvInterpolation class."""

    def test_before_read_without_dollar_sign(self):
        """Test that before_read returns value unchanged when no $ is present."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"
        value = "simple_value_without_env_vars"

        result = interpolation.before_read(parser, section, option, value)

        assert result == "simple_value_without_env_vars"

    def test_before_read_with_environment_variable(self):
        """Test that before_read expands environment variables."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"

        # Set a test environment variable
        os.environ['TEST_VAR_INTERPOLATION'] = 'test_value'
        try:
            value = "prefix_$TEST_VAR_INTERPOLATION/suffix"
            result = interpolation.before_read(parser, section, option, value)
            assert result == "prefix_test_value/suffix"
        finally:
            # Clean up environment variable
            del os.environ['TEST_VAR_INTERPOLATION']

    def test_before_read_with_curly_brace_syntax(self):
        """Test that before_read expands environment variables with ${VAR} syntax."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"

        # Set a test environment variable
        os.environ['TEST_VAR_CURLY'] = 'curly_value'
        try:
            value = "prefix_${TEST_VAR_CURLY}_suffix"
            result = interpolation.before_read(parser, section, option, value)
            assert result == "prefix_curly_value_suffix"
        finally:
            # Clean up environment variable
            del os.environ['TEST_VAR_CURLY']

    def test_before_read_with_multiple_environment_variables(self):
        """Test that before_read expands multiple environment variables."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"

        # Set test environment variables
        os.environ['TEST_VAR_1'] = 'value1'
        os.environ['TEST_VAR_2'] = 'value2'
        try:
            value = "$TEST_VAR_1/path/$TEST_VAR_2"
            result = interpolation.before_read(parser, section, option, value)
            assert result == "value1/path/value2"
        finally:
            # Clean up environment variables
            del os.environ['TEST_VAR_1']
            del os.environ['TEST_VAR_2']

    def test_before_read_with_undefined_environment_variable(self):
        """Test that before_read leaves undefined variables as is."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"

        # Ensure the variable is not set
        if 'UNDEFINED_TEST_VAR_XYZ' in os.environ:
            del os.environ['UNDEFINED_TEST_VAR_XYZ']

        value = "prefix_$UNDEFINED_TEST_VAR_XYZ_suffix"
        result = interpolation.before_read(parser, section, option, value)
        # os.path.expandvars leaves undefined variables unchanged
        assert result == "prefix_$UNDEFINED_TEST_VAR_XYZ_suffix"

    def test_before_read_with_dollar_sign_but_no_variable(self):
        """Test that before_read handles literal dollar signs."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"

        value = "price: $10.99"
        result = interpolation.before_read(parser, section, option, value)
        # os.path.expandvars treats $1 as a positional parameter (undefined)
        # so it stays as is
        assert result == "price: $10.99"

    def test_before_read_empty_string(self):
        """Test that before_read handles empty strings."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"

        value = ""
        result = interpolation.before_read(parser, section, option, value)
        assert result == ""

    def test_before_read_only_dollar_sign(self):
        """Test that before_read handles a value with only a dollar sign."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"

        value = "$"
        result = interpolation.before_read(parser, section, option, value)
        assert result == "$"

    def test_before_read_with_home_directory_expansion(self):
        """Test that before_read expands HOME environment variable."""
        interpolation = EnvInterpolation()
        parser = Mock(spec=ConfigParser)
        section = "section1"
        option = "option1"

        # HOME should be set in most environments
        if 'HOME' in os.environ:
            value = "$HOME/config.ini"
            result = interpolation.before_read(parser, section, option, value)
            assert result == f"{os.environ['HOME']}/config.ini"
            assert "$HOME" not in result

    def test_before_read_integration_with_configparser(self):
        """Test that EnvInterpolation works with ConfigParser integration."""
        # Set a test environment variable
        os.environ['TEST_INTEGRATION_VAR'] = 'integrated_value'
        try:
            parser = ConfigParser(interpolation=EnvInterpolation())
            # Create a simple config string
            config_string = """
[section1]
option1 = $TEST_INTEGRATION_VAR
option2 = no_dollar_here
option3 = prefix_${TEST_INTEGRATION_VAR}_suffix
"""
            parser.read_string(config_string)

            # Verify the interpolation worked
            assert parser.get('section1', 'option1') == 'integrated_value'
            assert parser.get('section1', 'option2') == 'no_dollar_here'
            assert parser.get('section1', 'option3') == 'prefix_integrated_value_suffix'
        finally:
            # Clean up environment variable
            del os.environ['TEST_INTEGRATION_VAR']

    def test_before_read_inherits_from_extended_interpolation(self):
        """Test that EnvInterpolation still supports ExtendedInterpolation features."""
        parser = ConfigParser(interpolation=EnvInterpolation())
        config_string = """
[section1]
base_path = /home/user

[section2]
full_path = ${section1:base_path}/data
"""
        parser.read_string(config_string)

        # ExtendedInterpolation should allow cross-section references
        assert parser.get('section2', 'full_path') == '/home/user/data'

    def test_before_read_combines_extended_and_env_interpolation(self):
        """Test that both ExtendedInterpolation and env var expansion work together."""
        os.environ['TEST_COMBINED'] = 'env_value'
        try:
            parser = ConfigParser(interpolation=EnvInterpolation())
            config_string = """
[section1]
env_var = $TEST_COMBINED

[section2]
combined = ${section1:env_var}/path
"""
            parser.read_string(config_string)

            # Both types of interpolation should work
            assert parser.get('section1', 'env_var') == 'env_value'
            assert parser.get('section2', 'combined') == 'env_value/path'
        finally:
            del os.environ['TEST_COMBINED']
