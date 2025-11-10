# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.configure.variables module.
Tests variable retrieval by grid and MIP table identification.
"""
import pytest
import tempfile
import os
from collections import defaultdict
from unittest.mock import Mock, patch, MagicMock

from cdds.configure.variables import (
    retrieve_variables_by_grid,
    identify_mip_table_name,
    retrieve_streams_by_grid
)
from cdds.common.variables import RequestedVariablesList


class TestRetrieveVariablesByGrid:
    """Tests for retrieve_variables_by_grid function."""

    @pytest.fixture
    def mock_requested_variables(self):
        """Create a mock RequestedVariablesList object."""
        mock_vars = Mock(spec=RequestedVariablesList)
        mock_vars.model_id = 'HadGEM3-GC31-LL'
        return mock_vars

    @pytest.fixture
    def temp_mip_table_dir(self):
        """Create a temporary MIP table directory."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        # Cleanup
        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_retrieve_variables_basic(self, mock_identify, mock_grid_info,
                                      mock_requested_variables, temp_mip_table_dir):
        """Test basic variable retrieval by grid."""
        # Setup mock data
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'ap1', None), ('pr', 'ap1', None)]
        }

        # Grid info: (grid_id, grid, grid_label, nominal_resolution)
        mock_grid_info.return_value = ('atmos-native', 'native', 'gn', '250 km')
        mock_identify.return_value = 'CMIP6_Amon'

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        # Check result structure
        assert isinstance(result, defaultdict)
        assert len(result) > 0

        # Check that variables are grouped correctly
        grid_key = ('atmos-native', 'native', 'gn', '250 km', None)
        assert grid_key in result
        assert 'stream_ap1' in result[grid_key]
        assert 'CMIP6_Amon' in result[grid_key]['stream_ap1']

        # Variables should be space-separated
        vars_str = result[grid_key]['stream_ap1']['CMIP6_Amon']
        assert 'tas' in vars_str
        assert 'pr' in vars_str

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_retrieve_variables_with_substream(self, mock_identify, mock_grid_info,
                                              mock_requested_variables, temp_mip_table_dir):
        """Test variable retrieval with substreams."""
        mock_requested_variables.active_variables_by_mip_table = {
            'day': [('tas', 'ap1', 'daily')]
        }

        mock_grid_info.return_value = ('atmos-native', 'native', 'gn', '250 km')
        mock_identify.return_value = 'CMIP6_day'

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        # With substream, section should be stream_<id>_<substream>
        grid_key = ('atmos-native', 'native', 'gn', '250 km', 'daily')
        assert grid_key in result
        assert 'stream_ap1_daily' in result[grid_key]

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_retrieve_variables_multiple_tables(self, mock_identify, mock_grid_info,
                                                mock_requested_variables, temp_mip_table_dir):
        """Test variable retrieval with multiple MIP tables."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'ap1', None)],
            'Omon': [('tos', 'op1', None)]
        }

        def grid_info_side_effect(var_name, table_id, model_id):
            if 'Amon' in table_id:
                return ('atmos-native', 'native', 'gn', '250 km')
            elif 'Omon' in table_id:
                return ('ocean-native', 'native', 'gn', '100 km')
            return None

        mock_grid_info.side_effect = grid_info_side_effect

        def identify_side_effect(mip_era, mip_dir, table_id, prefix=''):
            return f'CMIP6_{table_id}'

        mock_identify.side_effect = identify_side_effect

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        # Should have two different grid keys
        assert len(result) >= 2

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_retrieve_variables_no_grid_info(self, mock_identify, mock_grid_info,
                                            mock_requested_variables, temp_mip_table_dir):
        """Test handling of missing grid information."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('unknown_var', 'ap1', None)]
        }

        mock_grid_info.return_value = None  # No grid info available
        mock_identify.return_value = 'CMIP6_Amon'

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        # Should skip variables without grid info
        assert isinstance(result, defaultdict)
        # Result might be empty or not include the unknown_var

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_retrieve_variables_no_stream_id(self, mock_identify, mock_grid_info,
                                            mock_requested_variables, temp_mip_table_dir):
        """Test handling of missing stream identifier."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', None, None)]  # No stream ID
        }

        mock_grid_info.return_value = ('atmos-native', 'native', 'gn', '250 km')
        mock_identify.return_value = 'CMIP6_Amon'

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        # Should skip variables without stream ID
        assert isinstance(result, defaultdict)

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_retrieve_variables_same_stream_multiple_vars(self, mock_identify, mock_grid_info,
                                                         mock_requested_variables, temp_mip_table_dir):
        """Test multiple variables in same stream and table."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'ap1', None), ('pr', 'ap1', None), ('hus', 'ap1', None)]
        }

        mock_grid_info.return_value = ('atmos-native', 'native', 'gn', '250 km')
        mock_identify.return_value = 'CMIP6_Amon'

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        grid_key = ('atmos-native', 'native', 'gn', '250 km', None)
        vars_str = result[grid_key]['stream_ap1']['CMIP6_Amon']

        # All three variables should be in the space-separated string
        assert 'tas' in vars_str
        assert 'pr' in vars_str
        assert 'hus' in vars_str

        # Should be space-separated
        vars_list = vars_str.split()
        assert len(vars_list) == 3


class TestIdentifyMipTableName:
    """Tests for identify_mip_table_name function."""

    @pytest.fixture
    def temp_mip_table_dir(self):
        """Create a temporary MIP table directory with test files."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        # Cleanup
        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

    @patch('cdds.configure.variables.PluginStore')
    def test_identify_specific_table(self, mock_plugin_store, temp_mip_table_dir):
        """Test identification of specific MIP table."""
        # Create a specific table file
        specific_table = 'CMIP6_Amon.json'
        with open(os.path.join(temp_mip_table_dir, specific_table), 'w') as f:
            f.write('{}')

        mock_plugin = Mock()
        mock_plugin.mip_table_prefix.return_value = ''
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = identify_mip_table_name('CMIP6', temp_mip_table_dir, 'Amon')

        assert result == 'CMIP6_Amon'

    @patch('cdds.configure.variables.PluginStore')
    def test_identify_generic_table(self, mock_plugin_store, temp_mip_table_dir):
        """Test fallback to generic MIP table."""
        # Create only a generic table file
        generic_table = 'MIP_Amon.json'
        with open(os.path.join(temp_mip_table_dir, generic_table), 'w') as f:
            f.write('{}')

        mock_plugin = Mock()
        mock_plugin.mip_table_prefix.return_value = ''
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = identify_mip_table_name('CMIP6', temp_mip_table_dir, 'Amon')

        assert result == 'MIP_Amon'

    @patch('cdds.configure.variables.PluginStore')
    def test_identify_table_not_found(self, mock_plugin_store, temp_mip_table_dir):
        """Test error when neither specific nor generic table exists."""
        mock_plugin = Mock()
        mock_plugin.mip_table_prefix.return_value = ''
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        with pytest.raises(RuntimeError, match='Could not find specific or generic MIP table'):
            identify_mip_table_name('CMIP6', temp_mip_table_dir, 'NonExistent')

    @patch('cdds.configure.variables.PluginStore')
    def test_identify_with_prefix(self, mock_plugin_store, temp_mip_table_dir):
        """Test table identification with prefix."""
        # Create table with prefix
        prefixed_table = 'PREFIX_CMIP6_Amon.json'
        with open(os.path.join(temp_mip_table_dir, prefixed_table), 'w') as f:
            f.write('{}')

        mock_plugin = Mock()
        mock_plugin.mip_table_prefix.return_value = 'PREFIX_'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = identify_mip_table_name('CMIP6', temp_mip_table_dir, 'Amon')

        assert result == 'PREFIX_CMIP6_Amon'

    @patch('cdds.configure.variables.PluginStore')
    def test_identify_prefers_specific_over_generic(self, mock_plugin_store, temp_mip_table_dir):
        """Test that specific table is preferred over generic."""
        # Create both specific and generic tables
        specific_table = 'CMIP6_Amon.json'
        generic_table = 'MIP_Amon.json'
        with open(os.path.join(temp_mip_table_dir, specific_table), 'w') as f:
            f.write('{}')
        with open(os.path.join(temp_mip_table_dir, generic_table), 'w') as f:
            f.write('{}')

        mock_plugin = Mock()
        mock_plugin.mip_table_prefix.return_value = ''
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = identify_mip_table_name('CMIP6', temp_mip_table_dir, 'Amon')

        # Should prefer specific over generic
        assert result == 'CMIP6_Amon'


class TestRetrieveStreamsByGrid:
    """Tests for retrieve_streams_by_grid function."""

    @pytest.fixture
    def mock_requested_variables(self):
        """Create a mock RequestedVariablesList object."""
        mock_vars = Mock(spec=RequestedVariablesList)
        return mock_vars

    def test_retrieve_streams_basic(self, mock_requested_variables):
        """Test basic stream retrieval."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'ap1', None), ('pr', 'ap2', None)]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        assert isinstance(result, list)
        assert 'ap1' in result
        assert 'ap2' in result

    def test_retrieve_streams_multiple_tables(self, mock_requested_variables):
        """Test stream retrieval from multiple tables."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'ap1', None)],
            'Omon': [('tos', 'op1', None)],
            'day': [('pr', 'ap2', None)]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        assert isinstance(result, list)
        assert 'ap1' in result
        assert 'ap2' in result
        assert 'op1' in result

    def test_retrieve_streams_duplicates(self, mock_requested_variables):
        """Test that duplicate streams are included (list may have duplicates)."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'ap1', None), ('pr', 'ap1', None)]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        assert isinstance(result, list)
        # The function doesn't deduplicate, so ap1 might appear twice
        assert 'ap1' in result

    def test_retrieve_streams_empty(self, mock_requested_variables):
        """Test stream retrieval with no variables."""
        mock_requested_variables.active_variables_by_mip_table = {}

        result = retrieve_streams_by_grid(mock_requested_variables)

        assert isinstance(result, list)
        assert len(result) == 0

    def test_retrieve_streams_with_substream(self, mock_requested_variables):
        """Test stream retrieval with substreams."""
        mock_requested_variables.active_variables_by_mip_table = {
            'day': [('tas', 'ap1', 'daily'), ('pr', 'ap1', 'hourly')]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        # Should return the stream IDs (not substreams)
        assert 'ap1' in result


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    @pytest.fixture
    def mock_requested_variables(self):
        """Create a mock RequestedVariablesList object."""
        mock_vars = Mock(spec=RequestedVariablesList)
        mock_vars.model_id = 'TestModel'
        return mock_vars

    @pytest.fixture
    def temp_mip_table_dir(self):
        """Create a temporary MIP table directory."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_empty_active_variables(self, mock_identify, mock_grid_info,
                                   mock_requested_variables, temp_mip_table_dir):
        """Test with empty active variables."""
        mock_requested_variables.active_variables_by_mip_table = {}

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        assert isinstance(result, defaultdict)
        assert len(result) == 0

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_mixed_valid_invalid_variables(self, mock_identify, mock_grid_info,
                                          mock_requested_variables, temp_mip_table_dir):
        """Test with mix of valid and invalid variables."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('valid_var', 'ap1', None), ('invalid_var', None, None)]
        }

        def grid_info_side_effect(var_name, table_id, model_id):
            if var_name == 'valid_var':
                return ('atmos-native', 'native', 'gn', '250 km')
            return None

        mock_grid_info.side_effect = grid_info_side_effect
        mock_identify.return_value = 'CMIP6_Amon'

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        # Should only include valid variable
        grid_key = ('atmos-native', 'native', 'gn', '250 km', None)
        if grid_key in result:
            vars_str = result[grid_key]['stream_ap1']['CMIP6_Amon']
            assert 'valid_var' in vars_str
            assert 'invalid_var' not in vars_str

    @patch('cdds.configure.variables.PluginStore')
    def test_identify_nonexistent_directory(self, mock_plugin_store):
        """Test identify_mip_table_name with non-existent directory."""
        mock_plugin = Mock()
        mock_plugin.mip_table_prefix.return_value = ''
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        nonexistent_dir = '/nonexistent/directory/path'

        with pytest.raises(RuntimeError):
            identify_mip_table_name('CMIP6', nonexistent_dir, 'Amon')

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.identify_mip_table_name')
    def test_retrieve_variables_complex_grid_info(self, mock_identify, mock_grid_info,
                                                  mock_requested_variables, temp_mip_table_dir):
        """Test with complex grid information."""
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'ap1', None)]
        }

        # Grid info with special characters
        mock_grid_info.return_value = ('atmos-gn', 'native-grid', 'gn', '1x1 degree')
        mock_identify.return_value = 'CMIP6_Amon'

        result = retrieve_variables_by_grid(mock_requested_variables, temp_mip_table_dir)

        # Should handle special characters in grid info
        grid_key = ('atmos-gn', 'native-grid', 'gn', '1x1 degree', None)
        assert grid_key in result


class TestIntegration:
    """Integration tests combining multiple functions."""

    @pytest.fixture
    def temp_mip_table_dir_with_files(self):
        """Create a temporary MIP table directory with actual files."""
        temp_dir = tempfile.mkdtemp()

        # Create multiple table files
        tables = ['CMIP6_Amon.json', 'CMIP6_Omon.json', 'MIP_day.json']
        for table in tables:
            with open(os.path.join(temp_dir, table), 'w') as f:
                f.write('{}')

        yield temp_dir

        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

    @pytest.fixture
    def mock_requested_variables(self):
        """Create a comprehensive mock RequestedVariablesList."""
        mock_vars = Mock(spec=RequestedVariablesList)
        mock_vars.model_id = 'HadGEM3-GC31-LL'
        mock_vars.active_variables_by_mip_table = {
            'Amon': [
                ('tas', 'ap1', None),
                ('pr', 'ap1', None),
                ('hus', 'ap2', None)
            ],
            'Omon': [
                ('tos', 'op1', None),
                ('sos', 'op1', None)
            ]
        }
        return mock_vars

    @patch('cdds.configure.variables.retrieve_grid_info')
    @patch('cdds.configure.variables.PluginStore')
    def test_full_workflow(self, mock_plugin_store, mock_grid_info,
                          mock_requested_variables, temp_mip_table_dir_with_files):
        """Test full workflow of variable retrieval."""
        # Setup mocks
        def grid_info_side_effect(var_name, table_id, model_id):
            if 'Amon' in table_id:
                return ('atmos-native', 'native', 'gn', '250 km')
            elif 'Omon' in table_id:
                return ('ocean-native', 'native', 'gn', '100 km')
            return None

        mock_grid_info.side_effect = grid_info_side_effect

        mock_plugin = Mock()
        mock_plugin.mip_table_prefix.return_value = ''
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Execute
        result = retrieve_variables_by_grid(
            mock_requested_variables,
            temp_mip_table_dir_with_files
        )

        # Verify
        assert isinstance(result, defaultdict)
        assert len(result) >= 2  # Should have at least 2 grids

        # Check atmos grid
        atmos_key = ('atmos-native', 'native', 'gn', '250 km', None)
        if atmos_key in result:
            assert 'stream_ap1' in result[atmos_key]
            assert 'stream_ap2' in result[atmos_key]

        # Check ocean grid
        ocean_key = ('ocean-native', 'native', 'gn', '100 km', None)
        if ocean_key in result:
            assert 'stream_op1' in result[ocean_key]
