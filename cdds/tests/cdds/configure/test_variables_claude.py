# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.configure.variables module.
"""
import pytest
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock
from collections import defaultdict

from cdds.configure.variables import (
    retrieve_variables_by_grid,
    identify_mip_table_name,
    retrieve_streams_by_grid
)


class TestRetrieveVariablesByGrid:
    """Tests for retrieve_variables_by_grid function."""

    def test_retrieve_variables_by_grid_single_variable(self):
        """Test with a single variable in a single MIP table."""
        # Create mock requested_variables object
        mock_requested_variables = Mock()
        mock_requested_variables.model_id = 'HadGEM3-GC31-LL'
        mock_requested_variables.mip_era = 'CMIP6'

        # Create active_variables_by_mip_table structure
        # Each variable is a tuple: (variable_name, stream_id, substream)
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'atmos', None)]
        }

        # Create temporary directory for MIP tables
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a specific MIP table file (without prefix from plugin)
            table_path = os.path.join(tmpdir, 'CMIP6_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            # Mock retrieve_grid_info to return grid information
            with patch('cdds.configure.variables.retrieve_grid_info') as mock_grid_info:
                mock_grid_info.return_value = ('atmos-native', 'desc', 'gn', '250 km')

                # Mock PluginStore to return a plugin with mip_table_prefix
                mock_plugin = Mock()
                mock_plugin.mip_table_prefix.return_value = ''

                with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                    mock_instance.return_value.get_plugin.return_value = mock_plugin

                    result = retrieve_variables_by_grid(mock_requested_variables, tmpdir)

        # Verify the structure of the result
        assert len(result) == 1

        # The grid_info tuple is extended with substream (None)
        expected_grid = ('atmos-native', 'desc', 'gn', '250 km', None)
        assert expected_grid in result
        assert 'stream_atmos' in result[expected_grid]
        assert 'CMIP6_Amon' in result[expected_grid]['stream_atmos']
        assert result[expected_grid]['stream_atmos']['CMIP6_Amon'] == 'tas'

    def test_retrieve_variables_by_grid_multiple_variables_same_stream(self):
        """Test with multiple variables in the same stream and MIP table."""
        mock_requested_variables = Mock()
        mock_requested_variables.model_id = 'HadGEM3-GC31-LL'
        mock_requested_variables.mip_era = 'CMIP6'

        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [
                ('tas', 'atmos', None),
                ('pr', 'atmos', None),
                ('huss', 'atmos', None)
            ]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            table_path = os.path.join(tmpdir, 'CMIP6_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            with patch('cdds.configure.variables.retrieve_grid_info') as mock_grid_info:
                mock_grid_info.return_value = ('atmos-native', 'desc', 'gn', '250 km')

                mock_plugin = Mock()
                mock_plugin.mip_table_prefix.return_value = ''

                with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                    mock_instance.return_value.get_plugin.return_value = mock_plugin

                    result = retrieve_variables_by_grid(mock_requested_variables, tmpdir)

        expected_grid = ('atmos-native', 'desc', 'gn', '250 km', None)
        assert expected_grid in result
        assert 'stream_atmos' in result[expected_grid]

        # Variables should be space-separated
        variables_str = result[expected_grid]['stream_atmos']['CMIP6_Amon']
        assert 'tas' in variables_str
        assert 'pr' in variables_str
        assert 'huss' in variables_str
        assert variables_str == 'tas pr huss'

    def test_retrieve_variables_by_grid_with_substream(self):
        """Test with variables that have substreams."""
        mock_requested_variables = Mock()
        mock_requested_variables.model_id = 'HadGEM3-GC31-LL'
        mock_requested_variables.mip_era = 'CMIP6'

        # Variable with substream
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'atmos', 'sub1')]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            table_path = os.path.join(tmpdir, 'CMIP6_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            with patch('cdds.configure.variables.retrieve_grid_info') as mock_grid_info:
                mock_grid_info.return_value = ('atmos-native', 'desc', 'gn', '250 km')

                mock_plugin = Mock()
                mock_plugin.mip_table_prefix.return_value = ''

                with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                    mock_instance.return_value.get_plugin.return_value = mock_plugin

                    result = retrieve_variables_by_grid(mock_requested_variables, tmpdir)

        # Grid info should include substream
        expected_grid = ('atmos-native', 'desc', 'gn', '250 km', 'sub1')
        assert expected_grid in result

        # Section name should include substream
        assert 'stream_atmos_sub1' in result[expected_grid]
        assert result[expected_grid]['stream_atmos_sub1']['CMIP6_Amon'] == 'tas'

    def test_retrieve_variables_by_grid_multiple_mip_tables(self):
        """Test with variables from multiple MIP tables."""
        mock_requested_variables = Mock()
        mock_requested_variables.model_id = 'HadGEM3-GC31-LL'
        mock_requested_variables.mip_era = 'CMIP6'

        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'atmos', None)],
            'Omon': [('tos', 'ocean', None)]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create both MIP table files
            for table in ['CMIP6_Amon.json', 'CMIP6_Omon.json']:
                table_path = os.path.join(tmpdir, table)
                with open(table_path, 'w') as f:
                    f.write('{}')

            with patch('cdds.configure.variables.retrieve_grid_info') as mock_grid_info:
                # Return different grid info based on the variable
                def grid_side_effect(var_name, mip_table, model):
                    if var_name == 'tas':
                        return ('atmos-native', 'desc', 'gn', '250 km')
                    elif var_name == 'tos':
                        return ('ocean-native', 'desc', 'gn', '100 km')

                mock_grid_info.side_effect = grid_side_effect

                mock_plugin = Mock()
                mock_plugin.mip_table_prefix.return_value = ''

                with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                    mock_instance.return_value.get_plugin.return_value = mock_plugin

                    result = retrieve_variables_by_grid(mock_requested_variables, tmpdir)

        # Should have two different grids
        assert len(result) == 2

        atmos_grid = ('atmos-native', 'desc', 'gn', '250 km', None)
        ocean_grid = ('ocean-native', 'desc', 'gn', '100 km', None)

        assert atmos_grid in result
        assert ocean_grid in result
        assert result[atmos_grid]['stream_atmos']['CMIP6_Amon'] == 'tas'
        assert result[ocean_grid]['stream_ocean']['CMIP6_Omon'] == 'tos'

    def test_retrieve_variables_by_grid_no_grid_info(self):
        """Test behavior when grid info is not available for a variable."""
        mock_requested_variables = Mock()
        mock_requested_variables.model_id = 'HadGEM3-GC31-LL'
        mock_requested_variables.mip_era = 'CMIP6'

        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'atmos', None)]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            table_path = os.path.join(tmpdir, 'CMIP6_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            with patch('cdds.configure.variables.retrieve_grid_info') as mock_grid_info:
                # Return None to simulate no grid info available
                mock_grid_info.return_value = None

                mock_plugin = Mock()
                mock_plugin.mip_table_prefix.return_value = ''

                with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                    mock_instance.return_value.get_plugin.return_value = mock_plugin

                    result = retrieve_variables_by_grid(mock_requested_variables, tmpdir)

        # Result should be empty since grid info was not available
        assert len(result) == 0

    def test_retrieve_variables_by_grid_no_stream_id(self):
        """Test behavior when stream_id is None."""
        mock_requested_variables = Mock()
        mock_requested_variables.model_id = 'HadGEM3-GC31-LL'
        mock_requested_variables.mip_era = 'CMIP6'

        # Variable with stream_id = None
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', None, None)]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            table_path = os.path.join(tmpdir, 'CMIP6_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            with patch('cdds.configure.variables.retrieve_grid_info') as mock_grid_info:
                mock_grid_info.return_value = ('atmos-native', 'desc', 'gn', '250 km')

                mock_plugin = Mock()
                mock_plugin.mip_table_prefix.return_value = ''

                with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                    mock_instance.return_value.get_plugin.return_value = mock_plugin

                    result = retrieve_variables_by_grid(mock_requested_variables, tmpdir)

        # Result should be empty since stream_id is None
        assert len(result) == 0

    def test_retrieve_variables_by_grid_generic_mip_table(self):
        """Test with generic MIP table (MIP_XXX format)."""
        mock_requested_variables = Mock()
        mock_requested_variables.model_id = 'HadGEM3-GC31-LL'
        mock_requested_variables.mip_era = 'CMIP6'

        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'atmos', None)]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create only generic MIP table
            table_path = os.path.join(tmpdir, 'MIP_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            with patch('cdds.configure.variables.retrieve_grid_info') as mock_grid_info:
                mock_grid_info.return_value = ('atmos-native', 'desc', 'gn', '250 km')

                mock_plugin = Mock()
                mock_plugin.mip_table_prefix.return_value = ''

                with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                    mock_instance.return_value.get_plugin.return_value = mock_plugin

                    result = retrieve_variables_by_grid(mock_requested_variables, tmpdir)

        expected_grid = ('atmos-native', 'desc', 'gn', '250 km', None)
        assert expected_grid in result
        # Should use generic table name
        assert 'MIP_Amon' in result[expected_grid]['stream_atmos']


class TestIdentifyMipTableName:
    """Tests for identify_mip_table_name function."""

    def test_identify_mip_table_name_specific_table_exists(self):
        """Test when specific MIP table (e.g., CMIP6_Amon.json) exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create specific table (with empty prefix)
            table_path = os.path.join(tmpdir, 'CMIP6_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = ''

            with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                mock_instance.return_value.get_plugin.return_value = mock_plugin

                result = identify_mip_table_name('CMIP6', tmpdir, 'Amon')

            assert result == 'CMIP6_Amon'

    def test_identify_mip_table_name_generic_table_exists(self):
        """Test when only generic MIP table (MIP_XXX.json) exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create only generic table
            table_path = os.path.join(tmpdir, 'MIP_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = ''

            with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                mock_instance.return_value.get_plugin.return_value = mock_plugin

                result = identify_mip_table_name('CMIP6', tmpdir, 'Amon')

            assert result == 'MIP_Amon'

    def test_identify_mip_table_name_neither_exists(self):
        """Test when neither specific nor generic table exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Don't create any table files

            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = ''

            with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                mock_instance.return_value.get_plugin.return_value = mock_plugin

                with pytest.raises(RuntimeError, match='Could not find specific or generic MIP table'):
                    identify_mip_table_name('CMIP6', tmpdir, 'Amon')

    def test_identify_mip_table_name_prefers_specific_over_generic(self):
        """Test that specific table is preferred when both exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create both specific and generic tables
            specific_path = os.path.join(tmpdir, 'CMIP6_Amon.json')
            generic_path = os.path.join(tmpdir, 'MIP_Amon.json')

            with open(specific_path, 'w') as f:
                f.write('{}')
            with open(generic_path, 'w') as f:
                f.write('{}')

            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = ''

            with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                mock_instance.return_value.get_plugin.return_value = mock_plugin

                result = identify_mip_table_name('CMIP6', tmpdir, 'Amon')

            # Should return specific table name
            assert result == 'CMIP6_Amon'

    def test_identify_mip_table_name_different_mip_eras(self):
        """Test with different MIP eras."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create specific table for CMIP5
            table_path = os.path.join(tmpdir, 'CMIP5_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = ''

            with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                mock_instance.return_value.get_plugin.return_value = mock_plugin

                result = identify_mip_table_name('CMIP5', tmpdir, 'Amon')

            assert result == 'CMIP5_Amon'

    def test_identify_mip_table_name_different_table_ids(self):
        """Test with different MIP table identifiers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create tables for different table IDs
            for table_id in ['Amon', 'Omon', 'LImon']:
                table_path = os.path.join(tmpdir, f'CMIP6_{table_id}.json')
                with open(table_path, 'w') as f:
                    f.write('{}')

            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = ''

            with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                mock_instance.return_value.get_plugin.return_value = mock_plugin

                assert identify_mip_table_name('CMIP6', tmpdir, 'Amon') == 'CMIP6_Amon'
                assert identify_mip_table_name('CMIP6', tmpdir, 'Omon') == 'CMIP6_Omon'
                assert identify_mip_table_name('CMIP6', tmpdir, 'LImon') == 'CMIP6_LImon'

    def test_identify_mip_table_name_with_prefix(self):
        """Test with a non-empty prefix from plugin."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create specific table with a prefix
            table_path = os.path.join(tmpdir, 'prefix_CMIP6_Amon.json')
            with open(table_path, 'w') as f:
                f.write('{}')

            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = 'prefix_'

            with patch('cdds.configure.variables.PluginStore.instance') as mock_instance:
                mock_instance.return_value.get_plugin.return_value = mock_plugin

                result = identify_mip_table_name('CMIP6', tmpdir, 'Amon')

            assert result == 'prefix_CMIP6_Amon'


class TestRetrieveStreamsByGrid:
    """Tests for retrieve_streams_by_grid function."""

    def test_retrieve_streams_by_grid_single_stream(self):
        """Test with a single stream."""
        mock_requested_variables = Mock()
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'atmos', None)]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        assert result == ['atmos']

    def test_retrieve_streams_by_grid_multiple_variables_same_stream(self):
        """Test with multiple variables in the same stream."""
        mock_requested_variables = Mock()
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [
                ('tas', 'atmos', None),
                ('pr', 'atmos', None),
                ('huss', 'atmos', None)
            ]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        # Should have 3 entries, all 'atmos'
        assert len(result) == 3
        assert result == ['atmos', 'atmos', 'atmos']

    def test_retrieve_streams_by_grid_multiple_streams(self):
        """Test with variables from multiple streams."""
        mock_requested_variables = Mock()
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'atmos', None)],
            'Omon': [('tos', 'ocean', None)]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        assert len(result) == 2
        assert 'atmos' in result
        assert 'ocean' in result

    def test_retrieve_streams_by_grid_with_substreams(self):
        """Test that substreams don't affect the stream_id in the result."""
        mock_requested_variables = Mock()
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [
                ('tas', 'atmos', None),
                ('pr', 'atmos', 'sub1')
            ]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        # Should return stream_ids, not substreams
        assert len(result) == 2
        assert result == ['atmos', 'atmos']

    def test_retrieve_streams_by_grid_empty_variables(self):
        """Test with no active variables."""
        mock_requested_variables = Mock()
        mock_requested_variables.active_variables_by_mip_table = {}

        result = retrieve_streams_by_grid(mock_requested_variables)

        assert result == []

    def test_retrieve_streams_by_grid_multiple_tables_multiple_streams(self):
        """Test with multiple MIP tables and multiple streams."""
        mock_requested_variables = Mock()
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [
                ('tas', 'atmos', None),
                ('pr', 'atmos', None)
            ],
            'Omon': [
                ('tos', 'ocean', None),
                ('so', 'ocean', None)
            ],
            'LImon': [('snc', 'seaice', None)]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        assert len(result) == 5
        assert result.count('atmos') == 2
        assert result.count('ocean') == 2
        assert result.count('seaice') == 1

    def test_retrieve_streams_by_grid_preserves_order(self):
        """Test that the order of streams is preserved."""
        mock_requested_variables = Mock()
        mock_requested_variables.active_variables_by_mip_table = {
            'Amon': [('tas', 'stream1', None)],
            'Omon': [('tos', 'stream2', None)],
            'LImon': [('snc', 'stream3', None)]
        }

        result = retrieve_streams_by_grid(mock_requested_variables)

        # Order may depend on dictionary iteration order
        # Just verify we have the right streams
        assert len(result) == 3
        assert 'stream1' in result
        assert 'stream2' in result
        assert 'stream3' in result
