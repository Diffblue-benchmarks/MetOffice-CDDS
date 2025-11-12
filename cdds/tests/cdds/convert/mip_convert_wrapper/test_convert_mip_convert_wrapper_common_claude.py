# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.common module.
"""
import os
import pytest

from cdds.convert.mip_convert_wrapper.common import print_env


class TestPrintEnv:
    """Tests for print_env function."""

    def test_print_env_returns_string(self, monkeypatch):
        """Test that print_env returns a string."""
        # Set up a minimal environment
        monkeypatch.setattr(os, 'environ', {'TEST_VAR': 'test_value'})

        # Execute
        result = print_env()

        # Verify
        assert isinstance(result, str)

    def test_print_env_includes_header(self, monkeypatch):
        """Test that print_env output starts with 'environment:' header."""
        monkeypatch.setattr(os, 'environ', {'TEST_VAR': 'test_value'})

        # Execute
        result = print_env()

        # Verify
        assert result.startswith('environment:\n')

    def test_print_env_with_single_variable(self, monkeypatch):
        """Test print_env with a single environment variable."""
        monkeypatch.setattr(os, 'environ', {'TEST_VAR': 'test_value'})

        # Execute
        result = print_env()

        # Verify
        assert 'environment:\n' in result
        assert '"TEST_VAR"' in result
        assert '"test_value"' in result

    def test_print_env_with_multiple_variables(self, monkeypatch):
        """Test print_env with multiple environment variables."""
        test_env = {
            'VAR_A': 'value_a',
            'VAR_B': 'value_b',
            'VAR_C': 'value_c'
        }
        monkeypatch.setattr(os, 'environ', test_env)

        # Execute
        result = print_env()

        # Verify all variables are present
        for key, value in test_env.items():
            assert f'"{key}"' in result
            assert f'"{value}"' in result

    def test_print_env_sorts_alphabetically(self, monkeypatch):
        """Test that print_env sorts environment variables alphabetically."""
        test_env = {
            'ZEBRA': 'last',
            'ALPHA': 'first',
            'MIKE': 'middle'
        }
        monkeypatch.setattr(os, 'environ', test_env)

        # Execute
        result = print_env()

        # Verify sorting order
        alpha_pos = result.find('"ALPHA"')
        mike_pos = result.find('"MIKE"')
        zebra_pos = result.find('"ZEBRA"')

        assert alpha_pos < mike_pos < zebra_pos

    def test_print_env_with_empty_environment(self, monkeypatch):
        """Test print_env with no environment variables."""
        monkeypatch.setattr(os, 'environ', {})

        # Execute
        result = print_env()

        # Verify - should only have the header
        assert result == 'environment:\n'

    def test_print_env_format_structure(self, monkeypatch):
        """Test that print_env uses the correct format structure."""
        monkeypatch.setattr(os, 'environ', {'KEY': 'VALUE'})

        # Execute
        result = print_env()

        # Verify format: should be 'environment:\n    "KEY" : "VALUE"\n'
        expected = 'environment:\n    "KEY" : "VALUE"\n'
        assert result == expected

    def test_print_env_with_special_characters(self, monkeypatch):
        """Test print_env with environment variables containing special characters."""
        test_env = {
            'PATH': '/usr/bin:/usr/local/bin',
            'VAR_WITH_SPACES': 'value with spaces',
            'VAR_WITH_QUOTES': 'value"with"quotes',
            'VAR_WITH_NEWLINE': 'value\nwith\nnewlines'
        }
        monkeypatch.setattr(os, 'environ', test_env)

        # Execute
        result = print_env()

        # Verify all variables are present (exact format may vary with special chars)
        assert '"PATH"' in result
        assert '/usr/bin:/usr/local/bin' in result
        assert '"VAR_WITH_SPACES"' in result
        assert 'value with spaces' in result
        assert '"VAR_WITH_QUOTES"' in result
        assert '"VAR_WITH_NEWLINE"' in result

    def test_print_env_with_empty_value(self, monkeypatch):
        """Test print_env with environment variable having empty value."""
        monkeypatch.setattr(os, 'environ', {'EMPTY_VAR': ''})

        # Execute
        result = print_env()

        # Verify
        expected = 'environment:\n    "EMPTY_VAR" : ""\n'
        assert result == expected

    def test_print_env_preserves_value_content(self, monkeypatch):
        """Test that print_env preserves the exact content of variable values."""
        test_env = {
            'VAR1': '  leading spaces',
            'VAR2': 'trailing spaces  ',
            'VAR3': '   both   '
        }
        monkeypatch.setattr(os, 'environ', test_env)

        # Execute
        result = print_env()

        # Verify exact values are preserved
        assert '"  leading spaces"' in result
        assert '"trailing spaces  "' in result
        assert '"   both   "' in result

    def test_print_env_indentation(self, monkeypatch):
        """Test that print_env uses correct indentation for variable lines."""
        monkeypatch.setattr(os, 'environ', {'VAR': 'value'})

        # Execute
        result = print_env()

        # Verify indentation - should have 4 spaces before each variable line
        lines = result.split('\n')
        for line in lines[1:]:  # Skip header line
            if line:  # Skip empty lines
                assert line.startswith('    ')
