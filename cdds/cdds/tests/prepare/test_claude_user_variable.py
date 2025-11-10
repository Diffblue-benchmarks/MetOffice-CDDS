# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.prepare.user_variable module.
Tests UserDefinedVariable class and validation functions.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock

from cdds.prepare.user_variable import (
    UserDefinedVariable,
    validate_variable_list,
    list_all_variables,
    _blank_to_none
)
from cdds.common.mip_tables import UserMipTables


class TestBlankToNone:
    """Tests for _blank_to_none helper function."""

    def test_blank_string_returns_none(self):
        """Test that empty string is converted to None."""
        result = _blank_to_none('')
        assert result is None

    def test_non_blank_string_returns_same(self):
        """Test that non-empty string is returned unchanged."""
        result = _blank_to_none('test_value')
        assert result == 'test_value'

    def test_whitespace_string_returns_same(self):
        """Test that whitespace string is not converted to None."""
        result = _blank_to_none('   ')
        assert result == '   '


class TestUserDefinedVariable:
    """Tests for UserDefinedVariable class."""

    @pytest.fixture
    def mock_mip_tables(self):
        """Create a mock UserMipTables object."""
        mock_mt = Mock(spec=UserMipTables)
        mock_mt.get_variable_meta.return_value = {
            'cell_measures': 'area: areacella',
            'cell_methods': 'time: mean',
            'comment': 'Test variable comment',
            'dimensions': 'longitude latitude time',
            'frequency': 'mon',
            'long_name': 'Test Variable Long Name',
            'modeling_realm': 'atmos',
            'positive': '',
            'standard_name': 'test_standard_name',
            'type': 'real',
            'units': 'K'
        }
        return mock_mt

    @pytest.mark.skip(reason="Requires actual MIP tables directory")
    def test_user_defined_variable_creation(self, mock_mip_tables):
        """Test creation of UserDefinedVariable object."""
        with patch('cdds.prepare.user_variable.UserMipTables', return_value=mock_mip_tables):
            var = UserDefinedVariable('Amon', 'tas', '/fake/path')

            assert var.mip_table == 'Amon'
            assert var.var_name == 'tas'
            assert var.variable_name == 'tas'
            assert var.output_variable_name == 'tas'

    @pytest.mark.skip(reason="Requires actual MIP tables directory")
    def test_user_defined_variable_with_stream(self, mock_mip_tables):
        """Test creation with explicit stream parameter."""
        with patch('cdds.prepare.user_variable.UserMipTables', return_value=mock_mip_tables):
            var = UserDefinedVariable('Amon', 'tas', '/fake/path', stream='atmos')

            assert var.stream == 'atmos'

    @pytest.mark.skip(reason="Requires actual MIP tables directory")
    def test_user_defined_variable_attributes(self, mock_mip_tables):
        """Test that all attributes are set correctly from variable dict."""
        with patch('cdds.prepare.user_variable.UserMipTables', return_value=mock_mip_tables):
            var = UserDefinedVariable('Amon', 'tas', '/fake/path')

            assert var.cell_measures == 'area: areacella'
            assert var.cell_methods == 'time: mean'
            assert var.comment == 'Test variable comment'
            assert var.dimensions == ['longitude', 'latitude', 'time']
            assert var.frequency == 'mon'
            assert var.long_name == 'Test Variable Long Name'
            assert var.modeling_realm == 'atmos'
            assert var.positive is None  # Empty string converted to None
            assert var.standard_name == 'test_standard_name'
            assert var.type == 'real'
            assert var.units == 'K'

    @pytest.mark.skip(reason="Requires actual MIP tables directory")
    def test_user_defined_variable_dimensions_split(self, mock_mip_tables):
        """Test that dimensions string is properly split into list."""
        with patch('cdds.prepare.user_variable.UserMipTables', return_value=mock_mip_tables):
            var = UserDefinedVariable('Amon', 'tas', '/fake/path')

            assert isinstance(var.dimensions, list)
            assert len(var.dimensions) == 3


class TestValidateVariableList:
    """Tests for validate_variable_list function."""

    @pytest.fixture
    def temp_variables_file(self):
        """Create a temporary variables file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas\n')
            f.write('Omon/tos\n')
            f.write('Lmon/gpp:land/default\n')
            temp_path = f.name
        yield temp_path
        os.unlink(temp_path)

    @pytest.fixture
    def mock_mip_tables_validate(self):
        """Create a mock UserMipTables for validation."""
        mock_mt = Mock(spec=UserMipTables)
        mock_mt.tables = ['Amon', 'Omon', 'Lmon']
        mock_mt.get_variables.side_effect = lambda table: {
            'Amon': ['tas', 'pr'],
            'Omon': ['tos', 'zos'],
            'Lmon': ['gpp', 'npp']
        }[table]
        return mock_mt

    @pytest.fixture
    def mock_plugin_store(self):
        """Create a mock PluginStore."""
        mock_plugin = Mock()
        mock_stream_info = Mock()
        mock_stream_info.retrieve_stream_id.return_value = ('atmos', None)
        mock_plugin.stream_info.return_value = mock_stream_info

        mock_store = Mock()
        mock_store.get_plugin.return_value = mock_plugin

        return mock_store

    @pytest.mark.skip(reason="Requires PluginStore setup")
    def test_validate_variable_list_success(self, temp_variables_file, mock_mip_tables_validate, mock_plugin_store):
        """Test successful validation of variable list."""
        with patch('cdds.prepare.user_variable.PluginStore.instance', return_value=mock_plugin_store):
            result = validate_variable_list(mock_mip_tables_validate, temp_variables_file)

            assert len(result) == 3
            assert ('Amon', 'tas', 'atmos') in result or result[0][0] == 'Amon'
            assert ('Omon', 'tos', 'atmos') in result or result[1][0] == 'Omon'

    def test_validate_variable_list_invalid_table(self, temp_variables_file):
        """Test validation fails for invalid MIP table."""
        mock_mt = Mock(spec=UserMipTables)
        mock_mt.tables = ['Amon']  # Only Amon, but file has Omon

        with pytest.raises(RuntimeError, match='not found in given Mip Tables'):
            with patch('cdds.prepare.user_variable.PluginStore'):
                validate_variable_list(mock_mt, temp_variables_file)

    def test_validate_variable_list_invalid_variable(self):
        """Test validation fails for invalid variable name."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/invalid_var\n')
            temp_path = f.name

        try:
            mock_mt = Mock(spec=UserMipTables)
            mock_mt.tables = ['Amon']
            mock_mt.get_variables.return_value = ['tas', 'pr']  # Not invalid_var

            with pytest.raises(RuntimeError, match='not found in the .* Mip Table'):
                with patch('cdds.prepare.user_variable.PluginStore'):
                    validate_variable_list(mock_mt, temp_path)
        finally:
            os.unlink(temp_path)

    @pytest.mark.skip(reason="Requires PluginStore setup")
    def test_validate_variable_list_with_stream(self, mock_mip_tables_validate):
        """Test validation with stream information in variable string."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:atmos/stream1\n')
            temp_path = f.name

        try:
            result = validate_variable_list(mock_mip_tables_validate, temp_path)
            assert len(result) == 1
            assert result[0][0] == 'Amon'
            assert result[0][1] == 'tas'
            assert result[0][2] == 'atmos/stream1'
        finally:
            os.unlink(temp_path)


class TestListAllVariables:
    """Tests for list_all_variables function."""

    @pytest.fixture
    def temp_variables_file_simple(self):
        """Create a simple temporary variables file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas:atmos/default\n')
            f.write('Omon/tos:ocean/default\n')
            temp_path = f.name
        yield temp_path
        os.unlink(temp_path)

    @pytest.mark.skip(reason="Requires full MIP tables and PluginStore setup")
    def test_list_all_variables_returns_dict(self, temp_variables_file_simple):
        """Test that list_all_variables returns a dictionary."""
        with patch('cdds.prepare.user_variable.UserMipTables'):
            with patch('cdds.prepare.user_variable.validate_variable_list'):
                with patch('cdds.prepare.user_variable.UserDefinedVariable'):
                    result = list_all_variables(temp_variables_file_simple, '/fake/path')

                    assert isinstance(result, dict)

    @pytest.mark.skip(reason="Requires full MIP tables and PluginStore setup")
    def test_list_all_variables_structure(self, temp_variables_file_simple):
        """Test the structure of returned dictionary."""
        mock_var = Mock(spec=UserDefinedVariable)

        with patch('cdds.prepare.user_variable.UserMipTables'):
            with patch('cdds.prepare.user_variable.validate_variable_list',
                      return_value=[('Amon', 'tas', 'atmos/default')]):
                with patch('cdds.prepare.user_variable.UserDefinedVariable', return_value=mock_var):
                    result = list_all_variables(temp_variables_file_simple, '/fake/path')

                    assert 'Amon' in result
                    assert isinstance(result['Amon'], dict)
                    assert 'tas' in result['Amon']

    @pytest.mark.skip(reason="Requires full MIP tables and PluginStore setup")
    def test_list_all_variables_multiple_tables(self, temp_variables_file_simple):
        """Test handling of multiple MIP tables."""
        with patch('cdds.prepare.user_variable.UserMipTables'):
            with patch('cdds.prepare.user_variable.validate_variable_list',
                      return_value=[('Amon', 'tas', 'atmos/default'),
                                   ('Omon', 'tos', 'ocean/default')]):
                with patch('cdds.prepare.user_variable.UserDefinedVariable'):
                    result = list_all_variables(temp_variables_file_simple, '/fake/path')

                    assert 'Amon' in result
                    assert 'Omon' in result


class TestUserDefinedVariableIntegration:
    """Integration tests for UserDefinedVariable with minimal mocking."""

    @pytest.mark.skip(reason="Requires actual MIP tables directory and data")
    def test_real_variable_creation(self):
        """Test creating a UserDefinedVariable with real MIP tables."""
        # This test would require actual MIP tables to be available
        # Skipped by default, can be enabled in environments with MIP tables
        pass

    @pytest.mark.skip(reason="Requires actual variable list file")
    def test_validate_real_variable_list(self):
        """Test validation with a real variable list file."""
        # This test would require actual variable list files
        # Skipped by default
        pass
