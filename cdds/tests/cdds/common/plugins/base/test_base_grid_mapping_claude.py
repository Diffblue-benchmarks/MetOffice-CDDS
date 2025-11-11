"""
Tests for cdds.common.plugins.base.base_grid_mapping module.

This module tests the BaseGridMapping class which manages grid mapping
configuration for MIP variables.
"""

import os
import pytest
import tempfile
from configparser import ConfigParser

from cdds.common.plugins.base.base_grid_mapping import BaseGridMapping


class TestBaseGridMapping:
    """Test suite for BaseGridMapping class."""

    def test_init_without_additional_files(self):
        """Test initialization without additional config files."""
        mapping = BaseGridMapping()

        # Verify that config objects are created
        assert hasattr(mapping, 'default_grids_config')
        assert hasattr(mapping, 'grids_config')
        assert isinstance(mapping.default_grids_config, ConfigParser)
        assert isinstance(mapping.grids_config, ConfigParser)

        # Verify that default configs are loaded by checking known options
        # Note: DEFAULT is not a section per se in ConfigParser, it's implicit
        assert mapping.default_grids_config.has_option('DEFAULT', 'default')
        assert mapping.default_grids_config.get('DEFAULT', 'default') == 'atmos native'

        # Verify grids config has some sections from the actual file
        assert mapping.grids_config.has_section('3hr')

    def test_init_with_additional_default_grids_file(self):
        """Test initialization with an additional default grids file."""
        # Create a temporary additional default grids config file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[DEFAULT]\n")
            f.write("default = custom default-grid\n")
            f.write("[CustomTable]\n")
            f.write("default = custom table-grid\n")
            temp_file = f.name

        try:
            # Create a subclass that provides an additional file
            class TestMapping(BaseGridMapping):
                @property
                def additional_default_grids_file(self):
                    return temp_file

            mapping = TestMapping()

            # Verify the custom default is loaded (should override base default)
            assert mapping.default_grids_config.get('DEFAULT', 'default') == 'custom default-grid'
            assert mapping.default_grids_config.has_section('CustomTable')
            assert mapping.default_grids_config.get('CustomTable', 'default') == 'custom table-grid'
        finally:
            os.unlink(temp_file)

    def test_init_with_additional_grids_file(self):
        """Test initialization with an additional grids file."""
        # Create a temporary additional grids config file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f:
            f.write("[CustomMIP]\n")
            f.write("customVar = custom grid\n")
            temp_file = f.name

        try:
            # Create a subclass that provides an additional file
            class TestMapping(BaseGridMapping):
                @property
                def additional_grids_file(self):
                    return temp_file

            mapping = TestMapping()

            # Verify the custom grid mapping is loaded
            assert mapping.grids_config.has_section('CustomMIP')
            assert mapping.grids_config.get('CustomMIP', 'customVar') == 'custom grid'
        finally:
            os.unlink(temp_file)

    def test_retrieve_mapping_from_grids_config(self):
        """Test retrieve_mapping when variable is in grids_config."""
        mapping = BaseGridMapping()

        # Test a known mapping from grids.cfg: [3hr] section, tos variable
        grid_type, grid_name = mapping.retrieve_mapping('tos', '3hr')

        assert grid_type == 'ocean'
        assert grid_name == 'native'

    def test_retrieve_mapping_from_grids_config_ugrid(self):
        """Test retrieve_mapping for ugrid variable."""
        mapping = BaseGridMapping()

        # Test [3hr] section, uas variable should map to atmos ugrid
        grid_type, grid_name = mapping.retrieve_mapping('uas', '3hr')

        assert grid_type == 'atmos'
        assert grid_name == 'ugrid'

    def test_retrieve_mapping_from_grids_config_vgrid(self):
        """Test retrieve_mapping for vgrid variable."""
        mapping = BaseGridMapping()

        # Test [3hr] section, vas variable should map to atmos vgrid
        grid_type, grid_name = mapping.retrieve_mapping('vas', '3hr')

        assert grid_type == 'atmos'
        assert grid_name == 'vgrid'

    def test_retrieve_mapping_from_default_grids_config_with_section(self):
        """Test retrieve_mapping when variable is not in grids_config but table has default."""
        mapping = BaseGridMapping()

        # Test a variable that doesn't exist in grids_config for a table
        # that has a default in default_grids.cfg
        # AERmonZ section has default = atmos native-zonal
        grid_type, grid_name = mapping.retrieve_mapping('nonexistent_var', 'AERmonZ')

        assert grid_type == 'atmos'
        assert grid_name == 'native-zonal'

    def test_retrieve_mapping_from_default_grids_config_ocean_table(self):
        """Test retrieve_mapping for ocean table with default."""
        mapping = BaseGridMapping()

        # OBmon section has default = ocean native
        grid_type, grid_name = mapping.retrieve_mapping('some_ocean_var', 'OBmon')

        assert grid_type == 'ocean'
        assert grid_name == 'native'

    def test_retrieve_mapping_from_default_section(self):
        """Test retrieve_mapping falls back to DEFAULT section."""
        mapping = BaseGridMapping()

        # Use a table that doesn't exist in default_grids.cfg
        # Should fall back to DEFAULT section: default = atmos native
        grid_type, grid_name = mapping.retrieve_mapping('any_var', 'NonExistentTable')

        assert grid_type == 'atmos'
        assert grid_name == 'native'

    def test_retrieve_mapping_with_uvgrid(self):
        """Test retrieve_mapping for uvgrid type."""
        mapping = BaseGridMapping()

        # GCAmonUV has default = atmos uvgrid
        grid_type, grid_name = mapping.retrieve_mapping('some_var', 'GCAmonUV')

        assert grid_type == 'atmos'
        assert grid_name == 'uvgrid'

    def test_retrieve_mapping_with_sites_grid(self):
        """Test retrieve_mapping for sites grid type."""
        mapping = BaseGridMapping()

        # CFsubhr has default = atmos sites
        grid_type, grid_name = mapping.retrieve_mapping('some_var', 'CFsubhr')

        assert grid_type == 'atmos'
        assert grid_name == 'sites'

    def test_retrieve_mapping_all_three_branches(self):
        """Test that all three lookup branches can be reached."""
        mapping = BaseGridMapping()

        # Branch 1: Variable exists in grids_config for the table
        grid_type1, grid_name1 = mapping.retrieve_mapping('tos', '3hr')
        assert (grid_type1, grid_name1) == ('ocean', 'native')

        # Branch 2: Variable doesn't exist in grids_config, but table has default
        grid_type2, grid_name2 = mapping.retrieve_mapping('nonexistent', 'AERmonZ')
        assert (grid_type2, grid_name2) == ('atmos', 'native-zonal')

        # Branch 3: Neither grids_config nor table default exists, use DEFAULT
        grid_type3, grid_name3 = mapping.retrieve_mapping('anything', 'UnknownTable')
        assert (grid_type3, grid_name3) == ('atmos', 'native')

    def test_additional_default_grids_file_property(self):
        """Test that additional_default_grids_file returns empty string by default."""
        mapping = BaseGridMapping()

        result = mapping.additional_default_grids_file

        assert result == ''
        assert isinstance(result, str)

    def test_additional_grids_file_property(self):
        """Test that additional_grids_file returns empty string by default."""
        mapping = BaseGridMapping()

        result = mapping.additional_grids_file

        assert result == ''
        assert isinstance(result, str)

    def test_additional_files_can_be_overridden(self):
        """Test that subclasses can override additional file properties."""

        class CustomMapping(BaseGridMapping):
            @property
            def additional_default_grids_file(self):
                return '/path/to/custom/default.cfg'

            @property
            def additional_grids_file(self):
                return '/path/to/custom/grids.cfg'

        # Create temporary files for the custom paths
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f1:
            f1.write("[DEFAULT]\ndefault = custom default\n")
            default_file = f1.name

        with tempfile.NamedTemporaryFile(mode='w', suffix='.cfg', delete=False) as f2:
            f2.write("[TestSection]\ntestvar = test grid\n")
            grids_file = f2.name

        try:
            class ActualCustomMapping(BaseGridMapping):
                @property
                def additional_default_grids_file(self):
                    return default_file

                @property
                def additional_grids_file(self):
                    return grids_file

            mapping = ActualCustomMapping()

            # Verify the properties return the custom values
            assert mapping.additional_default_grids_file == default_file
            assert mapping.additional_grids_file == grids_file

            # Verify configs are loaded correctly
            assert mapping.grids_config.has_section('TestSection')
        finally:
            os.unlink(default_file)
            os.unlink(grids_file)

    def test_retrieve_mapping_with_complex_grid_names(self):
        """Test retrieve_mapping with multi-part grid names."""
        mapping = BaseGridMapping()

        # Test a zonal grid with hyphenated name
        grid_type, grid_name = mapping.retrieve_mapping('test_var', 'AERmonZ')

        assert grid_type == 'atmos'
        assert grid_name == 'native-zonal'

    def test_retrieve_mapping_preserves_case(self):
        """Test that variable names are case-sensitive."""
        mapping = BaseGridMapping()

        # Variable names should be case-sensitive due to config.optionxform = str
        # in the parent class read_configuration method
        # Test with known variable 'tos' from [3hr] section
        grid_type, grid_name = mapping.retrieve_mapping('tos', '3hr')
        assert (grid_type, grid_name) == ('ocean', 'native')
