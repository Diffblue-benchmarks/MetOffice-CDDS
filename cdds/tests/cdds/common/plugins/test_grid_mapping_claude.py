"""
Tests for cdds.common.plugins.grid_mapping module.

This module tests the GridMapping abstract base class, specifically:
- The read_configuration method
- The abstract nature of retrieve_mapping method
"""

import os
import pytest
import tempfile
from configparser import ConfigParser
from typing import Tuple

from cdds.common.plugins.grid_mapping import GridMapping


class ConcreteGridMapping(GridMapping):
    """Concrete implementation of GridMapping for testing purposes."""

    def retrieve_mapping(self, variable_name: str, mip_table_id: str) -> Tuple[str, str]:
        """Simple implementation for testing."""
        return ("test_type", "test_name")


class TestGridMapping:
    """Test suite for GridMapping abstract base class."""

    def test_cannot_instantiate_abstract_class(self):
        """Test that GridMapping cannot be instantiated directly."""
        with pytest.raises(TypeError) as exc_info:
            GridMapping()

        # Verify the error message mentions the abstract method
        assert "retrieve_mapping" in str(exc_info.value)

    def test_must_implement_retrieve_mapping(self):
        """Test that subclasses must implement retrieve_mapping."""
        # This class doesn't implement retrieve_mapping
        with pytest.raises(TypeError):
            class IncompleteMapping(GridMapping):
                pass

            IncompleteMapping()

    def test_can_instantiate_concrete_subclass(self):
        """Test that a concrete subclass can be instantiated."""
        mapping = ConcreteGridMapping()

        assert isinstance(mapping, GridMapping)
        assert hasattr(mapping, 'retrieve_mapping')
        assert hasattr(mapping, 'read_configuration')

    def test_concrete_subclass_retrieve_mapping_works(self):
        """Test that the concrete implementation's retrieve_mapping works."""
        mapping = ConcreteGridMapping()

        grid_type, grid_name = mapping.retrieve_mapping("test_var", "test_table")

        assert grid_type == "test_type"
        assert grid_name == "test_name"

    def test_read_configuration_single_file(self):
        """Test read_configuration with a single file."""
        # Create a temporary config file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[Section1]\n")
            f.write("option1 = value1\n")
            f.write("option2 = value2\n")
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration(temp_file)

            # Verify the config is a ConfigParser instance
            assert isinstance(config, ConfigParser)

            # Verify the content was read correctly
            assert config.has_section('Section1')
            assert config.get('Section1', 'option1') == 'value1'
            assert config.get('Section1', 'option2') == 'value2'
        finally:
            os.unlink(temp_file)

    def test_read_configuration_multiple_files(self):
        """Test read_configuration with multiple files (override behavior)."""
        # Create two temporary config files
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f1:
            f1.write("[Section1]\n")
            f1.write("option1 = value1\n")
            f1.write("option2 = value2\n")
            temp_file1 = f1.name

        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f2:
            f2.write("[Section1]\n")
            f2.write("option2 = overridden_value2\n")
            f2.write("option3 = value3\n")
            f2.write("[Section2]\n")
            f2.write("option4 = value4\n")
            temp_file2 = f2.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration([temp_file1, temp_file2])

            # Verify first file's unique option is present
            assert config.get('Section1', 'option1') == 'value1'

            # Verify second file overrides the first file's option2
            assert config.get('Section1', 'option2') == 'overridden_value2'

            # Verify second file's unique option is present
            assert config.get('Section1', 'option3') == 'value3'

            # Verify second file's section is present
            assert config.has_section('Section2')
            assert config.get('Section2', 'option4') == 'value4'
        finally:
            os.unlink(temp_file1)
            os.unlink(temp_file2)

    def test_read_configuration_preserves_case(self):
        """Test that read_configuration preserves option name case."""
        # Create a temporary config file with mixed-case option names
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[TestSection]\n")
            f.write("MixedCaseOption = value1\n")
            f.write("anotherMixedCase = value2\n")
            f.write("UPPERCASE = value3\n")
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration(temp_file)

            # Verify case is preserved
            assert config.has_option('TestSection', 'MixedCaseOption')
            assert config.has_option('TestSection', 'anotherMixedCase')
            assert config.has_option('TestSection', 'UPPERCASE')

            # Verify values
            assert config.get('TestSection', 'MixedCaseOption') == 'value1'
            assert config.get('TestSection', 'anotherMixedCase') == 'value2'
            assert config.get('TestSection', 'UPPERCASE') == 'value3'

            # Verify lowercase versions don't exist (case-sensitive)
            assert not config.has_option('TestSection', 'mixedcaseoption')
            assert not config.has_option('TestSection', 'uppercase')
        finally:
            os.unlink(temp_file)

    def test_read_configuration_with_interpolation(self):
        """Test that read_configuration supports ExtendedInterpolation."""
        # Create a config file that uses interpolation
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[Section1]\n")
            f.write("base_path = /home/user\n")
            f.write("data_path = ${base_path}/data\n")
            f.write("[Section2]\n")
            f.write("full_path = ${Section1:data_path}/files\n")
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration(temp_file)

            # Verify interpolation works
            assert config.get('Section1', 'base_path') == '/home/user'
            assert config.get('Section1', 'data_path') == '/home/user/data'
            assert config.get('Section2', 'full_path') == '/home/user/data/files'
        finally:
            os.unlink(temp_file)

    def test_read_configuration_with_inline_comments(self):
        """Test that read_configuration handles inline comments."""
        # Create a config file with inline comments
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[TestSection]\n")
            f.write("option1 = value1 # this is a comment\n")
            f.write("option2 = value2  # another comment\n")
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration(temp_file)

            # Verify values are read without comments
            assert config.get('TestSection', 'option1') == 'value1'
            assert config.get('TestSection', 'option2') == 'value2'
        finally:
            os.unlink(temp_file)

    def test_read_configuration_with_empty_file(self):
        """Test read_configuration with an empty file."""
        # Create an empty config file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration(temp_file)

            # Verify config is created but has no sections
            assert isinstance(config, ConfigParser)
            assert len(config.sections()) == 0
        finally:
            os.unlink(temp_file)

    def test_read_configuration_with_nonexistent_file(self):
        """Test read_configuration with a nonexistent file."""
        mapping = ConcreteGridMapping()

        # ConfigParser silently ignores nonexistent files
        config = mapping.read_configuration('/nonexistent/path/file.cfg')

        # Verify config is created but empty
        assert isinstance(config, ConfigParser)
        assert len(config.sections()) == 0

    def test_read_configuration_with_default_section(self):
        """Test read_configuration with DEFAULT section."""
        # Create a config file with DEFAULT section
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[DEFAULT]\n")
            f.write("default_option = default_value\n")
            f.write("[Section1]\n")
            f.write("option1 = value1\n")
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration(temp_file)

            # Verify DEFAULT section values are accessible
            assert config.has_option('DEFAULT', 'default_option')
            assert config.get('DEFAULT', 'default_option') == 'default_value'

            # Verify DEFAULT values are inherited by other sections
            assert config.has_option('Section1', 'default_option')
            assert config.get('Section1', 'default_option') == 'default_value'
        finally:
            os.unlink(temp_file)

    def test_read_configuration_with_multiline_values(self):
        """Test read_configuration with multiline values."""
        # Create a config file with multiline values
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[TestSection]\n")
            f.write("multiline = line1\n")
            f.write("    line2\n")
            f.write("    line3\n")
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration(temp_file)

            # Verify multiline value is read correctly
            value = config.get('TestSection', 'multiline')
            assert 'line1' in value
            assert 'line2' in value
            assert 'line3' in value
        finally:
            os.unlink(temp_file)

    def test_read_configuration_returns_new_instance(self):
        """Test that read_configuration returns a new ConfigParser instance each time."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[Section1]\n")
            f.write("option1 = value1\n")
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()

            config1 = mapping.read_configuration(temp_file)
            config2 = mapping.read_configuration(temp_file)

            # Verify each call returns a new instance
            assert config1 is not config2

            # Verify both have the same content
            assert config1.get('Section1', 'option1') == config2.get('Section1', 'option1')
        finally:
            os.unlink(temp_file)

    def test_read_configuration_with_special_characters_in_values(self):
        """Test read_configuration with special characters in values."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[TestSection]\n")
            f.write("path = /home/user/file with spaces.txt\n")
            f.write("special = value:with:colons\n")
            f.write("equals = value=with=equals\n")
            temp_file = f.name

        try:
            mapping = ConcreteGridMapping()
            config = mapping.read_configuration(temp_file)

            # Verify special characters are preserved
            assert config.get('TestSection', 'path') == '/home/user/file with spaces.txt'
            assert config.get('TestSection', 'special') == 'value:with:colons'
            assert config.get('TestSection', 'equals') == 'value=with=equals'
        finally:
            os.unlink(temp_file)
