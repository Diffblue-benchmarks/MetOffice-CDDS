# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.general_config module.
"""
import pytest
import os

from cdds.deprecated.general_config import root_config


class TestRootConfig:
    """Tests for root_config function"""

    def test_root_config_returns_string(self):
        """Test that root_config returns a string"""
        result = root_config()
        assert isinstance(result, str)

    def test_root_config_returns_absolute_path(self):
        """Test that root_config returns an absolute path"""
        result = root_config()
        assert os.path.isabs(result)

    def test_root_config_returns_existing_directory(self):
        """Test that root_config returns a path to an existing directory"""
        result = root_config()
        assert os.path.exists(result)
        assert os.path.isdir(result)

    def test_root_config_returns_general_config_module_directory(self):
        """Test that root_config returns the directory of the general_config module"""
        result = root_config()
        # The result should point to the general_config package directory
        assert result.endswith('general_config') or result.endswith('general_config/')

    def test_root_config_directory_contains_init_file(self):
        """Test that the returned directory contains __init__.py file"""
        result = root_config()
        init_file = os.path.join(result, '__init__.py')
        assert os.path.exists(init_file)
        assert os.path.isfile(init_file)

    def test_root_config_returns_consistent_value(self):
        """Test that root_config returns the same value on multiple calls"""
        result1 = root_config()
        result2 = root_config()
        assert result1 == result2

    def test_root_config_path_is_in_deprecated_directory(self):
        """Test that root_config returns a path within the deprecated directory"""
        result = root_config()
        assert 'deprecated' in result

    def test_root_config_path_structure(self):
        """Test that root_config returns a properly structured path"""
        result = root_config()
        # Check that the path structure makes sense
        path_parts = result.split(os.sep)
        assert 'cdds' in path_parts
        assert 'deprecated' in path_parts
        assert 'general_config' in path_parts
