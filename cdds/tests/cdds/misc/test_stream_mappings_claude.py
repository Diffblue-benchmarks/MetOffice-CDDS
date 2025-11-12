# (C) British Crown Copyright 2022-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import os
import tempfile
from unittest.mock import patch, MagicMock, mock_open
from cdds.misc.stream_mappings import (
    read_variables_file,
    check_mappings,
    save_mappings,
    main_stream_mappings
)


class TestReadVariablesFile:
    """Tests for read_variables_file function"""

    def test_read_variables_with_streams(self, tmp_path):
        """Test reading a variables file with stream mappings"""
        test_file = tmp_path / "variables.txt"
        test_file.write_text("Amon/tas:a.p.m\nOmon/tos:o.p.m/field1\n")

        result = read_variables_file(str(test_file))

        assert result == {
            ('Amon', 'tas'): 'a.p.m',
            ('Omon', 'tos'): 'o.p.m/field1'
        }

    def test_read_variables_without_streams(self, tmp_path):
        """Test reading a variables file without stream mappings"""
        test_file = tmp_path / "variables.txt"
        test_file.write_text("Amon/tas\nOmon/tos\n")

        result = read_variables_file(str(test_file))

        assert result == {
            ('Amon', 'tas'): None,
            ('Omon', 'tos'): None
        }

    def test_read_variables_mixed_format(self, tmp_path):
        """Test reading a variables file with mixed formats (with and without streams)"""
        test_file = tmp_path / "variables.txt"
        test_file.write_text("Amon/tas:a.p.m\nOmon/tos\nLmon/mrso:l.p.m\n")

        result = read_variables_file(str(test_file))

        assert result == {
            ('Amon', 'tas'): 'a.p.m',
            ('Omon', 'tos'): None,
            ('Lmon', 'mrso'): 'l.p.m'
        }

    def test_read_variables_empty_file(self, tmp_path):
        """Test reading an empty variables file"""
        test_file = tmp_path / "empty.txt"
        test_file.write_text("")

        result = read_variables_file(str(test_file))

        assert result == {}

    def test_read_variables_single_entry(self, tmp_path):
        """Test reading a variables file with a single entry"""
        test_file = tmp_path / "single.txt"
        test_file.write_text("Amon/tas:a.p.m")

        result = read_variables_file(str(test_file))

        assert result == {('Amon', 'tas'): 'a.p.m'}

    def test_read_variables_with_whitespace(self, tmp_path):
        """Test reading a variables file with extra whitespace (strip should handle it)"""
        test_file = tmp_path / "whitespace.txt"
        test_file.write_text("  Amon/tas:a.p.m  \n  Omon/tos  \n")

        result = read_variables_file(str(test_file))

        assert result == {
            ('Amon', 'tas'): 'a.p.m',
            ('Omon', 'tos'): None
        }

    def test_read_variables_with_complex_stream_format(self, tmp_path):
        """Test reading variables with complex stream format including forward slashes"""
        test_file = tmp_path / "complex.txt"
        test_file.write_text("Amon/tas:a.p.m/field123\nOmon/tos:o.p.m/field456/subfield\n")

        result = read_variables_file(str(test_file))

        assert result == {
            ('Amon', 'tas'): 'a.p.m/field123',
            ('Omon', 'tos'): 'o.p.m/field456/subfield'
        }

    def test_read_variables_file_not_found(self, tmp_path):
        """Test reading a non-existent file raises FileNotFoundError"""
        non_existent = tmp_path / "does_not_exist.txt"

        with pytest.raises(FileNotFoundError):
            read_variables_file(str(non_existent))

    def test_read_variables_multiple_entries(self, tmp_path):
        """Test reading multiple variable entries"""
        test_file = tmp_path / "multiple.txt"
        content = "\n".join([
            "Amon/tas:a.p.m",
            "Amon/pr:a.p.m",
            "Omon/tos:o.p.m",
            "Omon/sos:o.p.m",
            "Lmon/mrso:l.p.m"
        ])
        test_file.write_text(content)

        result = read_variables_file(str(test_file))

        assert len(result) == 5
        assert ('Amon', 'tas') in result
        assert ('Amon', 'pr') in result
        assert ('Omon', 'tos') in result
        assert ('Omon', 'sos') in result
        assert ('Lmon', 'mrso') in result


class TestCheckMappings:
    """Tests for check_mappings function"""

    @patch('cdds.misc.stream_mappings.load_plugin')
    @patch('cdds.misc.stream_mappings.PluginStore')
    def test_check_mappings_fills_none_streams(self, mock_plugin_store, mock_load_plugin):
        """Test that check_mappings fills in None stream values"""
        # Setup mock plugin
        mock_plugin = MagicMock()
        mock_streams = MagicMock()
        mock_plugin.stream_info.return_value = mock_streams
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Mock retrieve_stream_id to return stream info
        mock_streams.retrieve_stream_id.return_value = ('a.p.m', None)

        # Input variables with None stream
        variables = {('Amon', 'tas'): None}

        result = check_mappings(variables)

        # Verify load_plugin was called with 'CMIP6'
        mock_load_plugin.assert_called_once_with('CMIP6')
        # Verify retrieve_stream_id was called with correct parameters
        mock_streams.retrieve_stream_id.assert_called_once_with('tas', 'Amon')
        # Verify result
        assert result[('Amon', 'tas')] == 'a.p.m'

    @patch('cdds.misc.stream_mappings.load_plugin')
    @patch('cdds.misc.stream_mappings.PluginStore')
    def test_check_mappings_with_field(self, mock_plugin_store, mock_load_plugin):
        """Test check_mappings when retrieve_stream_id returns stream with field"""
        mock_plugin = MagicMock()
        mock_streams = MagicMock()
        mock_plugin.stream_info.return_value = mock_streams
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Mock retrieve_stream_id to return stream with field
        mock_streams.retrieve_stream_id.return_value = ('o.p.m', 'field123')

        variables = {('Omon', 'tos'): None}

        result = check_mappings(variables)

        # When field is not None, format is "stream/field"
        assert result[('Omon', 'tos')] == 'o.p.m/field123'

    @patch('cdds.misc.stream_mappings.load_plugin')
    @patch('cdds.misc.stream_mappings.PluginStore')
    def test_check_mappings_preserves_existing_streams(self, mock_plugin_store, mock_load_plugin):
        """Test that existing stream mappings are preserved"""
        mock_plugin = MagicMock()
        mock_streams = MagicMock()
        mock_plugin.stream_info.return_value = mock_streams
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Input variables with existing stream values
        variables = {
            ('Amon', 'tas'): 'a.p.m',
            ('Omon', 'tos'): 'o.p.m/field1'
        }

        result = check_mappings(variables)

        # Verify retrieve_stream_id was never called (no None values)
        mock_streams.retrieve_stream_id.assert_not_called()
        # Verify existing streams are preserved
        assert result[('Amon', 'tas')] == 'a.p.m'
        assert result[('Omon', 'tos')] == 'o.p.m/field1'

    @patch('cdds.misc.stream_mappings.load_plugin')
    @patch('cdds.misc.stream_mappings.PluginStore')
    def test_check_mappings_mixed_variables(self, mock_plugin_store, mock_load_plugin):
        """Test check_mappings with mixed None and non-None stream values"""
        mock_plugin = MagicMock()
        mock_streams = MagicMock()
        mock_plugin.stream_info.return_value = mock_streams
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Mock retrieve_stream_id to return different values based on variable
        def retrieve_side_effect(var, table):
            if var == 'tas':
                return ('a.p.m', None)
            elif var == 'mrso':
                return ('l.p.m', 'field789')
            return ('unknown', None)

        mock_streams.retrieve_stream_id.side_effect = retrieve_side_effect

        variables = {
            ('Amon', 'tas'): None,
            ('Omon', 'tos'): 'o.p.m/existing',
            ('Lmon', 'mrso'): None
        }

        result = check_mappings(variables)

        # Verify only None values were looked up
        assert mock_streams.retrieve_stream_id.call_count == 2
        # Verify results
        assert result[('Amon', 'tas')] == 'a.p.m'
        assert result[('Omon', 'tos')] == 'o.p.m/existing'
        assert result[('Lmon', 'mrso')] == 'l.p.m/field789'

    @patch('cdds.misc.stream_mappings.load_plugin')
    @patch('cdds.misc.stream_mappings.PluginStore')
    def test_check_mappings_empty_dict(self, mock_plugin_store, mock_load_plugin):
        """Test check_mappings with empty dictionary"""
        mock_plugin = MagicMock()
        mock_streams = MagicMock()
        mock_plugin.stream_info.return_value = mock_streams
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        variables = {}

        result = check_mappings(variables)

        assert result == {}
        mock_streams.retrieve_stream_id.assert_not_called()


class TestSaveMappings:
    """Tests for save_mappings function"""

    def test_save_mappings_basic(self, tmp_path):
        """Test saving basic variable mappings to file"""
        test_file = tmp_path / "output.txt"
        variables = {
            ('Amon', 'tas'): 'a.p.m',
            ('Omon', 'tos'): 'o.p.m'
        }

        save_mappings(str(test_file), variables)

        # Read back and verify
        content = test_file.read_text()
        lines = content.strip().split('\n')
        assert len(lines) == 2
        assert 'Amon/tas:a.p.m' in lines
        assert 'Omon/tos:o.p.m' in lines

    def test_save_mappings_with_fields(self, tmp_path):
        """Test saving mappings with field components"""
        test_file = tmp_path / "output.txt"
        variables = {
            ('Amon', 'tas'): 'a.p.m/field1',
            ('Omon', 'tos'): 'o.p.m/field2/subfield'
        }

        save_mappings(str(test_file), variables)

        content = test_file.read_text()
        assert 'Amon/tas:a.p.m/field1' in content
        assert 'Omon/tos:o.p.m/field2/subfield' in content

    def test_save_mappings_empty_dict(self, tmp_path):
        """Test saving an empty dictionary creates empty file"""
        test_file = tmp_path / "empty_output.txt"
        variables = {}

        save_mappings(str(test_file), variables)

        # File should exist but be empty
        assert test_file.exists()
        content = test_file.read_text()
        assert content == ''

    def test_save_mappings_single_entry(self, tmp_path):
        """Test saving a single variable mapping"""
        test_file = tmp_path / "single_output.txt"
        variables = {('Amon', 'tas'): 'a.p.m'}

        save_mappings(str(test_file), variables)

        content = test_file.read_text()
        assert content.strip() == 'Amon/tas:a.p.m'

    def test_save_mappings_overwrites_existing(self, tmp_path):
        """Test that saving overwrites existing file"""
        test_file = tmp_path / "overwrite.txt"
        test_file.write_text("old content\n")

        variables = {('Amon', 'tas'): 'a.p.m'}
        save_mappings(str(test_file), variables)

        content = test_file.read_text()
        assert 'old content' not in content
        assert 'Amon/tas:a.p.m' in content

    def test_save_mappings_multiple_entries(self, tmp_path):
        """Test saving multiple variable mappings"""
        test_file = tmp_path / "multiple_output.txt"
        variables = {
            ('Amon', 'tas'): 'a.p.m',
            ('Amon', 'pr'): 'a.p.m',
            ('Omon', 'tos'): 'o.p.m/field1',
            ('Lmon', 'mrso'): 'l.p.m'
        }

        save_mappings(str(test_file), variables)

        content = test_file.read_text()
        lines = content.strip().split('\n')
        assert len(lines) == 4
        assert 'Amon/tas:a.p.m' in lines
        assert 'Amon/pr:a.p.m' in lines
        assert 'Omon/tos:o.p.m/field1' in lines
        assert 'Lmon/mrso:l.p.m' in lines

    def test_save_mappings_format_consistency(self, tmp_path):
        """Test that saved format can be read back by read_variables_file"""
        test_file = tmp_path / "roundtrip.txt"
        original_variables = {
            ('Amon', 'tas'): 'a.p.m',
            ('Omon', 'tos'): 'o.p.m/field1'
        }

        # Save and read back
        save_mappings(str(test_file), original_variables)
        read_variables = read_variables_file(str(test_file))

        # Should be identical
        assert read_variables == original_variables


class TestMainStreamMappings:
    """Tests for main_stream_mappings function"""

    @patch('cdds.misc.stream_mappings.save_mappings')
    @patch('cdds.misc.stream_mappings.check_mappings')
    @patch('cdds.misc.stream_mappings.read_variables_file')
    @patch('argparse.ArgumentParser.parse_args')
    def test_main_with_default_outfile(self, mock_parse_args, mock_read, mock_check, mock_save):
        """Test main function when outfile is not provided (uses varfile)"""
        # Setup mocks
        mock_args = MagicMock()
        mock_args.varfile = '/path/to/input.txt'
        mock_args.outfile = None
        mock_parse_args.return_value = mock_args

        mock_read.return_value = {('Amon', 'tas'): None}
        mock_check.return_value = {('Amon', 'tas'): 'a.p.m'}

        # Run main
        main_stream_mappings()

        # Verify calls
        mock_read.assert_called_once_with('/path/to/input.txt')
        mock_check.assert_called_once_with({('Amon', 'tas'): None})
        mock_save.assert_called_once_with('/path/to/input.txt', {('Amon', 'tas'): 'a.p.m'})

    @patch('cdds.misc.stream_mappings.save_mappings')
    @patch('cdds.misc.stream_mappings.check_mappings')
    @patch('cdds.misc.stream_mappings.read_variables_file')
    @patch('argparse.ArgumentParser.parse_args')
    def test_main_with_custom_outfile(self, mock_parse_args, mock_read, mock_check, mock_save):
        """Test main function when custom outfile is provided"""
        # Setup mocks
        mock_args = MagicMock()
        mock_args.varfile = '/path/to/input.txt'
        mock_args.outfile = '/path/to/output.txt'
        mock_parse_args.return_value = mock_args

        mock_read.return_value = {('Omon', 'tos'): None}
        mock_check.return_value = {('Omon', 'tos'): 'o.p.m'}

        # Run main
        main_stream_mappings()

        # Verify calls
        mock_read.assert_called_once_with('/path/to/input.txt')
        mock_check.assert_called_once_with({('Omon', 'tos'): None})
        # Should use custom outfile
        mock_save.assert_called_once_with('/path/to/output.txt', {('Omon', 'tos'): 'o.p.m'})

    @patch('cdds.misc.stream_mappings.save_mappings')
    @patch('cdds.misc.stream_mappings.check_mappings')
    @patch('cdds.misc.stream_mappings.read_variables_file')
    @patch('argparse.ArgumentParser.parse_args')
    def test_main_with_multiple_variables(self, mock_parse_args, mock_read, mock_check, mock_save):
        """Test main function with multiple variables"""
        # Setup mocks
        mock_args = MagicMock()
        mock_args.varfile = '/path/to/vars.txt'
        mock_args.outfile = None
        mock_parse_args.return_value = mock_args

        input_vars = {
            ('Amon', 'tas'): None,
            ('Omon', 'tos'): 'o.p.m',
            ('Lmon', 'mrso'): None
        }
        updated_vars = {
            ('Amon', 'tas'): 'a.p.m',
            ('Omon', 'tos'): 'o.p.m',
            ('Lmon', 'mrso'): 'l.p.m'
        }
        mock_read.return_value = input_vars
        mock_check.return_value = updated_vars

        # Run main
        main_stream_mappings()

        # Verify all functions called correctly
        mock_read.assert_called_once_with('/path/to/vars.txt')
        mock_check.assert_called_once_with(input_vars)
        mock_save.assert_called_once_with('/path/to/vars.txt', updated_vars)

    @patch('cdds.misc.stream_mappings.save_mappings')
    @patch('cdds.misc.stream_mappings.check_mappings')
    @patch('cdds.misc.stream_mappings.read_variables_file')
    @patch('argparse.ArgumentParser.parse_args')
    def test_main_integration_with_empty_varfile(self, mock_parse_args, mock_read, mock_check, mock_save):
        """Test main function with empty variable file"""
        # Setup mocks
        mock_args = MagicMock()
        mock_args.varfile = '/path/to/empty.txt'
        mock_args.outfile = '/path/to/out.txt'
        mock_parse_args.return_value = mock_args

        mock_read.return_value = {}
        mock_check.return_value = {}

        # Run main
        main_stream_mappings()

        # Verify functions called with empty dict
        mock_read.assert_called_once_with('/path/to/empty.txt')
        mock_check.assert_called_once_with({})
        mock_save.assert_called_once_with('/path/to/out.txt', {})


class TestIntegration:
    """Integration tests combining multiple functions"""

    def test_read_check_save_roundtrip_without_plugin(self, tmp_path):
        """Test reading, and saving (skipping check_mappings which requires plugin)"""
        input_file = tmp_path / "input.txt"
        output_file = tmp_path / "output.txt"

        # Write initial file with no streams
        input_file.write_text("Amon/tas\nOmon/tos\n")

        # Read variables
        variables = read_variables_file(str(input_file))
        assert variables == {('Amon', 'tas'): None, ('Omon', 'tos'): None}

        # Manually update (simulating what check_mappings would do)
        variables[('Amon', 'tas')] = 'a.p.m'
        variables[('Omon', 'tos')] = 'o.p.m'

        # Save mappings
        save_mappings(str(output_file), variables)

        # Read back and verify
        result = read_variables_file(str(output_file))
        assert result == {('Amon', 'tas'): 'a.p.m', ('Omon', 'tos'): 'o.p.m'}

    def test_overwrite_input_file(self, tmp_path):
        """Test overwriting the input file (simulating main with no outfile)"""
        varfile = tmp_path / "variables.txt"

        # Initial content
        varfile.write_text("Amon/tas\nOmon/tos:o.p.m\n")

        # Read
        variables = read_variables_file(str(varfile))

        # Update
        if variables[('Amon', 'tas')] is None:
            variables[('Amon', 'tas')] = 'a.p.m'

        # Save to same file
        save_mappings(str(varfile), variables)

        # Verify file was updated
        result = read_variables_file(str(varfile))
        assert result[('Amon', 'tas')] == 'a.p.m'
        assert result[('Omon', 'tos')] == 'o.p.m'

    def test_complex_workflow_with_multiple_variables(self, tmp_path):
        """Test complex workflow with mixed variables"""
        input_file = tmp_path / "input.txt"
        output_file = tmp_path / "output.txt"

        # Create input with mixed format
        input_content = "Amon/tas\nAmon/pr:a.p.m\nOmon/tos\nLmon/mrso:l.p.m/field1\n"
        input_file.write_text(input_content)

        # Read
        variables = read_variables_file(str(input_file))
        assert len(variables) == 4

        # Manually fill None values
        for key in variables:
            if variables[key] is None:
                if key[0] == 'Amon':
                    variables[key] = 'a.p.m'
                elif key[0] == 'Omon':
                    variables[key] = 'o.p.m'

        # Save
        save_mappings(str(output_file), variables)

        # Verify all have stream mappings
        result = read_variables_file(str(output_file))
        for key, value in result.items():
            assert value is not None
        assert result[('Amon', 'tas')] == 'a.p.m'
        assert result[('Amon', 'pr')] == 'a.p.m'
        assert result[('Omon', 'tos')] == 'o.p.m'
        assert result[('Lmon', 'mrso')] == 'l.p.m/field1'
