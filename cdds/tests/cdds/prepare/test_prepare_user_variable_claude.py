# (C) British Crown Copyright 2022-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.user_variable module.
"""
import json
import os
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock
from collections import defaultdict

from cdds.prepare.user_variable import (
    _blank_to_none,
    validate_variable_list,
    list_all_variables,
    UserDefinedVariable
)
from cdds.common.mip_tables import UserMipTables


class TestBlankToNone:
    """Tests for _blank_to_none function."""

    def test_blank_to_none_empty_string_returns_none(self):
        """Test that empty string returns None."""
        result = _blank_to_none('')
        assert result is None

    def test_blank_to_none_non_empty_string_returns_string(self):
        """Test that non-empty string returns the same string."""
        result = _blank_to_none('up')
        assert result == 'up'

    def test_blank_to_none_whitespace_only_returns_whitespace(self):
        """Test that whitespace-only string returns the same string (not None)."""
        result = _blank_to_none('   ')
        assert result == '   '

    def test_blank_to_none_with_none_input(self):
        """Test behavior when None is passed."""
        # The function expects a string, but let's verify behavior if None is passed
        result = _blank_to_none(None)
        assert result is None


class TestValidateVariableList:
    """Tests for validate_variable_list function."""

    @pytest.fixture
    def temp_mip_dir(self):
        """Create a temporary directory with sample MIP table JSON files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a valid MIP table file
            amon_table = {
                "Header": {
                    "table_id": "Table Amon",
                    "data_specs_version": "01.00.33"
                },
                "variable_entry": {
                    "tas": {
                        "long_name": "Near-Surface Air Temperature",
                        "standard_name": "air_temperature",
                        "units": "K",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean time: point",
                        "out_name": "tas",
                        "type": "real",
                        "comment": "Test comment",
                        "dimensions": "time lat lon",
                        "frequency": "mon",
                        "modeling_realm": "atmos",
                        "positive": ""
                    },
                    "pr": {
                        "long_name": "Precipitation",
                        "standard_name": "precipitation_flux",
                        "units": "kg m-2 s-1",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean time: mean",
                        "out_name": "pr",
                        "type": "real",
                        "comment": "Precipitation comment",
                        "dimensions": "time lat lon",
                        "frequency": "mon",
                        "modeling_realm": "atmos",
                        "positive": "down"
                    }
                }
            }

            omon_table = {
                "Header": {
                    "table_id": "Table Omon",
                    "data_specs_version": "01.00.33"
                },
                "variable_entry": {
                    "tos": {
                        "long_name": "Sea Surface Temperature",
                        "standard_name": "sea_surface_temperature",
                        "units": "K",
                        "cell_measures": "area: areacello",
                        "cell_methods": "area: mean where sea time: mean",
                        "out_name": "tos",
                        "type": "real",
                        "comment": "SST comment",
                        "dimensions": "time lat lon",
                        "frequency": "mon",
                        "modeling_realm": "ocean",
                        "positive": ""
                    }
                }
            }

            with open(os.path.join(tmpdir, "CMIP6_Amon.json"), "w") as f:
                json.dump(amon_table, f)

            with open(os.path.join(tmpdir, "CMIP6_Omon.json"), "w") as f:
                json.dump(omon_table, f)

            yield tmpdir

    @pytest.fixture
    def user_mip_tables(self, temp_mip_dir):
        """Fixture that provides a UserMipTables instance."""
        return UserMipTables(temp_mip_dir)

    def test_validate_variable_list_single_variable_with_stream(self, user_mip_tables):
        """Test validation of a single variable with explicit stream."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:stream1/substream1\n')
            temp_file = f.name

        try:
            result = validate_variable_list(user_mip_tables, temp_file)

            assert len(result) == 1
            assert result[0] == ('Amon', 'tas', 'stream1/substream1')
        finally:
            os.unlink(temp_file)

    def test_validate_variable_list_multiple_variables_with_streams(self, user_mip_tables):
        """Test validation of multiple variables with explicit streams."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:stream1/substream1\n')
            f.write('Amon/pr:stream2/substream2\n')
            f.write('Omon/tos:stream3/substream3\n')
            temp_file = f.name

        try:
            result = validate_variable_list(user_mip_tables, temp_file)

            assert len(result) == 3
            assert ('Amon', 'tas', 'stream1/substream1') in result
            assert ('Amon', 'pr', 'stream2/substream2') in result
            assert ('Omon', 'tos', 'stream3/substream3') in result
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.user_variable.PluginStore')
    def test_validate_variable_list_variable_without_stream(self, mock_plugin_store, user_mip_tables):
        """Test validation of a variable without explicit stream (uses plugin to get stream info)."""
        # Setup mock plugin and stream info
        mock_plugin = Mock()
        mock_stream_info = Mock()
        mock_stream_info.retrieve_stream_id.return_value = ('stream1', 'substream1')
        mock_plugin.stream_info.return_value = mock_stream_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            temp_file = f.name

        try:
            result = validate_variable_list(user_mip_tables, temp_file)

            assert len(result) == 1
            assert result[0] == ('Amon', 'tas', 'stream1/substream1')
            mock_stream_info.retrieve_stream_id.assert_called_once_with('tas', 'Amon')
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.user_variable.PluginStore')
    def test_validate_variable_list_variable_without_stream_and_no_substream(
        self, mock_plugin_store, user_mip_tables
    ):
        """Test validation when stream_info returns no substream."""
        # Setup mock plugin and stream info
        mock_plugin = Mock()
        mock_stream_info = Mock()
        mock_stream_info.retrieve_stream_id.return_value = ('stream1', None)
        mock_plugin.stream_info.return_value = mock_stream_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/pr\n')
            temp_file = f.name

        try:
            result = validate_variable_list(user_mip_tables, temp_file)

            assert len(result) == 1
            assert result[0] == ('Amon', 'pr', 'stream1')
            mock_stream_info.retrieve_stream_id.assert_called_once_with('pr', 'Amon')
        finally:
            os.unlink(temp_file)

    def test_validate_variable_list_invalid_mip_table_raises_error(self, user_mip_tables):
        """Test that requesting an invalid MIP table raises RuntimeError."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('InvalidTable/tas:stream1\n')
            temp_file = f.name

        try:
            with pytest.raises(RuntimeError, match='Requested Mip Table "InvalidTable" not found'):
                validate_variable_list(user_mip_tables, temp_file)
        finally:
            os.unlink(temp_file)

    def test_validate_variable_list_invalid_variable_raises_error(self, user_mip_tables):
        """Test that requesting an invalid variable raises RuntimeError."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/nonexistent:stream1\n')
            temp_file = f.name

        try:
            with pytest.raises(RuntimeError, match='Requested variable "nonexistent" not found'):
                validate_variable_list(user_mip_tables, temp_file)
        finally:
            os.unlink(temp_file)

    def test_validate_variable_list_empty_file(self, user_mip_tables):
        """Test validation with an empty file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_file = f.name

        try:
            result = validate_variable_list(user_mip_tables, temp_file)
            assert result == []
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.user_variable.PluginStore')
    def test_validate_variable_list_with_whitespace_lines(self, mock_plugin_store, user_mip_tables):
        """Test validation handles lines with only whitespace."""
        # Setup mock plugin for the whitespace line (which becomes empty after strip)
        mock_plugin = Mock()
        mock_stream_info = Mock()
        mock_stream_info.retrieve_stream_id.return_value = ('stream', None)
        mock_plugin.stream_info.return_value = mock_stream_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:stream1\n')
            f.write('   \n')
            f.write('Amon/pr:stream2\n')
            temp_file = f.name

        try:
            # The whitespace line will be stripped and fail parsing
            # This tests that the function handles this appropriately
            with pytest.raises((RuntimeError, ValueError, IndexError)):
                validate_variable_list(user_mip_tables, temp_file)
        finally:
            os.unlink(temp_file)

    @patch('cdds.prepare.user_variable.PluginStore')
    def test_validate_variable_list_mixed_with_and_without_streams(
        self, mock_plugin_store, user_mip_tables
    ):
        """Test validation with a mix of variables with and without explicit streams."""
        # Setup mock plugin and stream info
        mock_plugin = Mock()
        mock_stream_info = Mock()
        mock_stream_info.retrieve_stream_id.return_value = ('auto_stream', 'auto_substream')
        mock_plugin.stream_info.return_value = mock_stream_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:explicit_stream\n')
            f.write('Amon/pr\n')
            temp_file = f.name

        try:
            result = validate_variable_list(user_mip_tables, temp_file)

            assert len(result) == 2
            assert ('Amon', 'tas', 'explicit_stream') in result
            assert ('Amon', 'pr', 'auto_stream/auto_substream') in result
        finally:
            os.unlink(temp_file)


class TestListAllVariables:
    """Tests for list_all_variables function."""

    @pytest.fixture
    def temp_mip_dir(self):
        """Create a temporary directory with sample MIP table JSON files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            amon_table = {
                "Header": {
                    "table_id": "Table Amon",
                    "data_specs_version": "01.00.33"
                },
                "variable_entry": {
                    "tas": {
                        "long_name": "Near-Surface Air Temperature",
                        "standard_name": "air_temperature",
                        "units": "K",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean time: point",
                        "out_name": "tas",
                        "type": "real",
                        "comment": "Test comment",
                        "dimensions": "time lat lon",
                        "frequency": "mon",
                        "modeling_realm": "atmos",
                        "positive": ""
                    },
                    "pr": {
                        "long_name": "Precipitation",
                        "standard_name": "precipitation_flux",
                        "units": "kg m-2 s-1",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean time: mean",
                        "out_name": "pr",
                        "type": "real",
                        "comment": "Precipitation comment",
                        "dimensions": "time lat lon",
                        "frequency": "mon",
                        "modeling_realm": "atmos",
                        "positive": "down"
                    }
                }
            }

            omon_table = {
                "Header": {
                    "table_id": "Table Omon",
                    "data_specs_version": "01.00.33"
                },
                "variable_entry": {
                    "tos": {
                        "long_name": "Sea Surface Temperature",
                        "standard_name": "sea_surface_temperature",
                        "units": "K",
                        "cell_measures": "area: areacello",
                        "cell_methods": "area: mean where sea time: mean",
                        "out_name": "tos",
                        "type": "real",
                        "comment": "SST comment",
                        "dimensions": "time lat lon",
                        "frequency": "mon",
                        "modeling_realm": "ocean",
                        "positive": ""
                    }
                }
            }

            with open(os.path.join(tmpdir, "CMIP6_Amon.json"), "w") as f:
                json.dump(amon_table, f)

            with open(os.path.join(tmpdir, "CMIP6_Omon.json"), "w") as f:
                json.dump(omon_table, f)

            yield tmpdir

    def test_list_all_variables_returns_dict_structure(self, temp_mip_dir):
        """Test that list_all_variables returns a nested dict structure."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:stream1\n')
            temp_file = f.name

        try:
            result = list_all_variables(temp_file, temp_mip_dir)

            assert isinstance(result, dict)
            assert 'Amon' in result
            assert isinstance(result['Amon'], dict)
            assert 'tas' in result['Amon']
        finally:
            os.unlink(temp_file)

    def test_list_all_variables_creates_user_defined_variable_objects(self, temp_mip_dir):
        """Test that list_all_variables creates UserDefinedVariable objects."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:stream1\n')
            temp_file = f.name

        try:
            result = list_all_variables(temp_file, temp_mip_dir)

            assert isinstance(result['Amon']['tas'], UserDefinedVariable)
            assert result['Amon']['tas'].mip_table == 'Amon'
            assert result['Amon']['tas'].var_name == 'tas'
            assert result['Amon']['tas'].stream == 'stream1'
        finally:
            os.unlink(temp_file)

    def test_list_all_variables_multiple_tables_multiple_variables(self, temp_mip_dir):
        """Test list_all_variables with multiple tables and multiple variables."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:stream1\n')
            f.write('Amon/pr:stream2\n')
            f.write('Omon/tos:stream3\n')
            temp_file = f.name

        try:
            result = list_all_variables(temp_file, temp_mip_dir)

            assert 'Amon' in result
            assert 'Omon' in result
            assert 'tas' in result['Amon']
            assert 'pr' in result['Amon']
            assert 'tos' in result['Omon']

            assert isinstance(result['Amon']['tas'], UserDefinedVariable)
            assert isinstance(result['Amon']['pr'], UserDefinedVariable)
            assert isinstance(result['Omon']['tos'], UserDefinedVariable)
        finally:
            os.unlink(temp_file)

    def test_list_all_variables_empty_file(self, temp_mip_dir):
        """Test list_all_variables with an empty file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_file = f.name

        try:
            result = list_all_variables(temp_file, temp_mip_dir)
            assert result == {}
        finally:
            os.unlink(temp_file)

    def test_list_all_variables_invalid_table_raises_error(self, temp_mip_dir):
        """Test that invalid table in variables file raises RuntimeError."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('InvalidTable/tas:stream1\n')
            temp_file = f.name

        try:
            with pytest.raises(RuntimeError, match='Requested Mip Table'):
                list_all_variables(temp_file, temp_mip_dir)
        finally:
            os.unlink(temp_file)


class TestUserDefinedVariable:
    """Tests for UserDefinedVariable class."""

    @pytest.fixture
    def temp_mip_dir(self):
        """Create a temporary directory with sample MIP table JSON files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            amon_table = {
                "Header": {
                    "table_id": "Table Amon",
                    "data_specs_version": "01.00.33"
                },
                "variable_entry": {
                    "tas": {
                        "long_name": "Near-Surface Air Temperature",
                        "standard_name": "air_temperature",
                        "units": "K",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean time: point",
                        "out_name": "tas",
                        "type": "real",
                        "comment": "Test comment for tas",
                        "dimensions": "time lat lon",
                        "frequency": "mon",
                        "modeling_realm": "atmos",
                        "positive": ""
                    },
                    "wap": {
                        "long_name": "Omega (=dp/dt)",
                        "standard_name": "lagrangian_tendency_of_air_pressure",
                        "units": "Pa s-1",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean time: mean",
                        "out_name": "wap",
                        "type": "real",
                        "comment": "Vertical velocity comment",
                        "dimensions": "time plev lat lon",
                        "frequency": "mon",
                        "modeling_realm": "atmos",
                        "positive": "down"
                    }
                }
            }

            with open(os.path.join(tmpdir, "CMIP6_Amon.json"), "w") as f:
                json.dump(amon_table, f)

            yield tmpdir

    def test_user_defined_variable_init_sets_basic_attributes(self, temp_mip_dir):
        """Test that __init__ sets basic attributes correctly."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir, 'stream1')

        assert var.mip_table == 'Amon'
        assert var.var_name == 'tas'
        assert var.stream == 'stream1'

    def test_user_defined_variable_init_without_stream(self, temp_mip_dir):
        """Test that __init__ works without stream parameter."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir)

        assert var.mip_table == 'Amon'
        assert var.var_name == 'tas'
        assert var.stream is None

    def test_user_defined_variable_loads_mip_tables(self, temp_mip_dir):
        """Test that __init__ loads MIP tables."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir)

        assert hasattr(var, 'mt')
        assert isinstance(var.mt, UserMipTables)

    def test_user_defined_variable_loads_variable_metadata(self, temp_mip_dir):
        """Test that __init__ loads variable metadata from MIP tables."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir)

        assert hasattr(var, 'var_dict')
        assert isinstance(var.var_dict, dict)
        assert var.var_dict['long_name'] == 'Near-Surface Air Temperature'
        assert var.var_dict['standard_name'] == 'air_temperature'
        assert var.var_dict['units'] == 'K'

    def test_user_defined_variable_adds_mip_table_to_var_dict(self, temp_mip_dir):
        """Test that __init__ adds mip_table to var_dict."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir)

        assert 'mip_table' in var.var_dict
        assert var.var_dict['mip_table'] == 'Amon'

    def test_user_defined_variable_set_attributes_from_variable(self, temp_mip_dir):
        """Test that _set_attributes_from_variable sets all expected attributes."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir)

        # Check all attributes set by _set_attributes_from_variable
        assert var.cell_measures == 'area: areacella'
        assert var.cell_methods == 'area: mean time: point'
        assert var.comment == 'Test comment for tas'
        assert var.description == 'Test comment for tas'
        assert var.dimensions == ['time', 'lat', 'lon']
        assert var.frequency == 'mon'
        assert var.long_name == 'Near-Surface Air Temperature'
        assert var.modeling_realm == 'atmos'
        assert var.output_variable_name == 'tas'
        assert var.positive is None  # Empty string should be converted to None
        assert var.standard_name == 'air_temperature'
        assert var.type == 'real'
        assert var.units == 'K'
        assert var.variable_name == 'tas'

    def test_user_defined_variable_dimensions_split_correctly(self, temp_mip_dir):
        """Test that dimensions string is split into a list."""
        var = UserDefinedVariable('Amon', 'wap', temp_mip_dir)

        assert isinstance(var.dimensions, list)
        assert var.dimensions == ['time', 'plev', 'lat', 'lon']

    def test_user_defined_variable_positive_blank_to_none_conversion(self, temp_mip_dir):
        """Test that empty positive field is converted to None."""
        var_empty_positive = UserDefinedVariable('Amon', 'tas', temp_mip_dir)
        assert var_empty_positive.positive is None

        var_with_positive = UserDefinedVariable('Amon', 'wap', temp_mip_dir)
        assert var_with_positive.positive == 'down'

    def test_user_defined_variable_description_equals_comment(self, temp_mip_dir):
        """Test that description is set to the same value as comment."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir)

        assert var.description == var.comment
        assert var.description == 'Test comment for tas'

    def test_user_defined_variable_output_variable_name_equals_var_name(self, temp_mip_dir):
        """Test that output_variable_name is set to var_name."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir)

        assert var.output_variable_name == var.var_name
        assert var.output_variable_name == 'tas'

    def test_user_defined_variable_variable_name_equals_var_name(self, temp_mip_dir):
        """Test that variable_name is set to var_name."""
        var = UserDefinedVariable('Amon', 'wap', temp_mip_dir)

        assert var.variable_name == var.var_name
        assert var.variable_name == 'wap'

    def test_user_defined_variable_modeling_realm_from_dict(self, temp_mip_dir):
        """Test that modeling_realm is retrieved from var_dict."""
        var = UserDefinedVariable('Amon', 'tas', temp_mip_dir)

        assert var.modeling_realm == 'atmos'

    def test_user_defined_variable_modeling_realm_missing_returns_none(self, temp_mip_dir):
        """Test that missing modeling_realm returns None."""
        # Create a table without modeling_realm
        with tempfile.TemporaryDirectory() as tmpdir:
            table_no_realm = {
                "Header": {
                    "table_id": "Table TestTable",
                    "data_specs_version": "01.00.00"
                },
                "variable_entry": {
                    "test_var": {
                        "long_name": "Test Variable",
                        "standard_name": "test_standard_name",
                        "units": "1",
                        "cell_measures": "",
                        "cell_methods": "",
                        "out_name": "test_var",
                        "type": "real",
                        "comment": "Test",
                        "dimensions": "time",
                        "frequency": "mon",
                        "positive": ""
                    }
                }
            }

            with open(os.path.join(tmpdir, "TestTable.json"), "w") as f:
                json.dump(table_no_realm, f)

            var = UserDefinedVariable('TestTable', 'test_var', tmpdir)
            assert var.modeling_realm is None

    def test_user_defined_variable_invalid_mip_table_raises_error(self, temp_mip_dir):
        """Test that invalid MIP table raises an error."""
        with pytest.raises(AssertionError, match="Could not find MIP Table"):
            UserDefinedVariable('InvalidTable', 'tas', temp_mip_dir)

    def test_user_defined_variable_invalid_variable_raises_error(self, temp_mip_dir):
        """Test that invalid variable raises an error."""
        with pytest.raises(AssertionError, match="Variable .* missing"):
            UserDefinedVariable('Amon', 'nonexistent_var', temp_mip_dir)
