# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.inventory_search.search.get_mass_file_paths function.
"""
import pytest
import argparse
from unittest.mock import patch, MagicMock
from cdds.inventory.inventory_search.search import get_mass_file_paths


class TestGetMassFilePaths:
    """Tests for get_mass_file_paths function."""

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_constructs_path_correctly(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths constructs the correct path from fields."""
        mock_mass_list_dir.return_value = ['moose:/path/file1.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3-GC31-LL', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        # Verify mass_list_dir was called with correct path
        expected_path = 'moose:/archive/CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f3/Amon/tas/gn/available/20210101'
        mock_mass_list_dir.assert_called_once_with(expected_path, False)

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_prints_path(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths prints the constructed path."""
        mock_mass_list_dir.return_value = ['moose:/path/file1.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        expected_path = 'moose:/archive/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f3/Amon/tas/gn/available/20210101'
        assert expected_path in output

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_prints_files_when_directories_only_false(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths prints files when directories_only is False."""
        mock_mass_list_dir.return_value = [
            'moose:/path/file1.nc',
            'moose:/path/file2.nc',
            'moose:/path/file3.nc'
        ]

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # All files should be printed
        assert 'moose:/path/file1.nc' in output
        assert 'moose:/path/file2.nc' in output
        assert 'moose:/path/file3.nc' in output

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_does_not_print_files_when_directories_only_true(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths does not print files when directories_only is True."""
        mock_mass_list_dir.return_value = [
            'moose:/path/file1.nc',
            'moose:/path/file2.nc'
        ]

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=True
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Path should be printed
        assert 'moose:/archive/' in output

        # Files should NOT be printed
        assert 'file1.nc' not in output
        assert 'file2.nc' not in output

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_raises_error_when_no_files_found(self, mock_mass_list_dir):
        """Test get_mass_file_paths raises RuntimeError when no files found."""
        mock_mass_list_dir.return_value = []

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        with pytest.raises(RuntimeError) as exc_info:
            get_mass_file_paths(fields, arguments)

        assert 'Exists in inventory but cannot be found in MASS.' in str(exc_info.value)

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_ends_with_blank_line(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths ends with a blank line."""
        mock_mass_list_dir.return_value = ['moose:/path/file1.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Should end with blank line
        assert output.endswith('\n\n') or output.split('\n')[-2] == ''

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_with_single_file(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths with a single file."""
        mock_mass_list_dir.return_value = ['moose:/archive/file.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/test/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        assert 'moose:/archive/file.nc' in output

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_with_multiple_files(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths with multiple files."""
        mock_mass_list_dir.return_value = [
            'file1.nc',
            'file2.nc',
            'file3.nc',
            'file4.nc',
            'file5.nc'
        ]

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/test/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # All files should be printed
        for i in range(1, 6):
            assert f'file{i}.nc' in output

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_passes_false_to_mass_list_dir(self, mock_mass_list_dir):
        """Test get_mass_file_paths passes False as simulation parameter to mass_list_dir."""
        mock_mass_list_dir.return_value = ['file.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/test/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        # Verify second argument is False (simulation parameter)
        assert mock_mass_list_dir.call_args[0][1] is False

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_with_different_mass_suffix(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths with different mass_suffix values."""
        mock_mass_list_dir.return_value = ['file.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']

        # Test with different suffixes
        for suffix in ['moose:/archive/', 'moose:/test/', 'moose:/custom/path/']:
            arguments = argparse.Namespace(
                mass_suffix=suffix,
                directories_only=False
            )

            get_mass_file_paths(fields, arguments)

            captured = capsys.readouterr()
            output = captured.out

            assert suffix in output

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_with_shorter_fields_list(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths with fewer fields."""
        mock_mass_list_dir.return_value = ['file.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        # Should construct path from fewer fields
        expected_path = 'moose:/archive/CMIP6/CMIP/MOHC'
        mock_mass_list_dir.assert_called_once_with(expected_path, False)

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_joins_fields_with_slash(self, mock_mass_list_dir):
        """Test get_mass_file_paths joins fields with forward slash."""
        mock_mass_list_dir.return_value = ['file.nc']

        fields = ['a', 'b', 'c', 'd']
        arguments = argparse.Namespace(
            mass_suffix='prefix/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        expected_path = 'prefix/a/b/c/d'
        mock_mass_list_dir.assert_called_once_with(expected_path, False)

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_with_empty_files_list_raises_error(self, mock_mass_list_dir):
        """Test get_mass_file_paths raises error when mass_list_dir returns empty list."""
        mock_mass_list_dir.return_value = []

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        with pytest.raises(RuntimeError) as exc_info:
            get_mass_file_paths(fields, arguments)

        assert 'cannot be found in MASS' in str(exc_info.value)

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_prints_path_before_files(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths prints path before files."""
        mock_mass_list_dir.return_value = ['file1.nc', 'file2.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out
        lines = output.split('\n')

        # Find indices
        path_line_idx = None
        file1_line_idx = None
        for i, line in enumerate(lines):
            if 'moose:/archive/' in line and 'file' not in line:
                path_line_idx = i
            if 'file1.nc' in line:
                file1_line_idx = i

        # Path should come before files
        assert path_line_idx is not None
        assert file1_line_idx is not None
        assert path_line_idx < file1_line_idx

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_directories_only_prints_only_path(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths with directories_only=True prints only path."""
        mock_mass_list_dir.return_value = ['file1.nc', 'file2.nc', 'file3.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=True
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Path should be printed
        expected_path = 'moose:/archive/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f3/Amon/tas/gn/available/20210101'
        assert expected_path in output

        # No individual files should be printed
        assert 'file1.nc' not in output
        assert 'file2.nc' not in output
        assert 'file3.nc' not in output

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_with_special_characters_in_fields(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths handles fields with special characters."""
        mock_mass_list_dir.return_value = ['file.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3-GC31-LL', 'ssp585',
                  'r1i1p1f3', 'Amon', 'tas_mean', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        # Verify path includes special characters
        expected_path = 'moose:/archive/CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/ssp585/r1i1p1f3/Amon/tas_mean/gn/available/20210101'
        mock_mass_list_dir.assert_called_once_with(expected_path, False)

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_with_none_in_mass_suffix(self, mock_mass_list_dir):
        """Test get_mass_file_paths constructs path when mass_suffix might be unusual."""
        mock_mass_list_dir.return_value = ['file.nc']

        fields = ['CMIP6', 'CMIP']
        arguments = argparse.Namespace(
            mass_suffix='',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        # With empty mass_suffix, path should just be the fields joined
        expected_path = 'CMIP6/CMIP'
        mock_mass_list_dir.assert_called_once_with(expected_path, False)

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_output_format(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths output format structure."""
        mock_mass_list_dir.return_value = ['file1.nc', 'file2.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Output should have: path, file1, file2, blank line
        lines = [line for line in output.split('\n')]

        # Should have at least path + 2 files + blank line
        assert len(lines) >= 4

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_calls_mass_list_dir_once(self, mock_mass_list_dir):
        """Test get_mass_file_paths calls mass_list_dir exactly once."""
        mock_mass_list_dir.return_value = ['file.nc']

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        mock_mass_list_dir.assert_called_once()

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_with_long_file_paths(self, mock_mass_list_dir, capsys):
        """Test get_mass_file_paths handles long file paths."""
        mock_mass_list_dir.return_value = [
            'moose:/very/long/path/to/file/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_185001-194912.nc',
            'moose:/very/long/path/to/file/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_195001-201412.nc'
        ]

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        get_mass_file_paths(fields, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Both long paths should be printed
        assert 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_185001-194912.nc' in output
        assert 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_195001-201412.nc' in output


class TestGetMassFilePathsErrorHandling:
    """Tests for error handling in get_mass_file_paths."""

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_error_message(self, mock_mass_list_dir):
        """Test get_mass_file_paths error message is descriptive."""
        mock_mass_list_dir.return_value = []

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        with pytest.raises(RuntimeError) as exc_info:
            get_mass_file_paths(fields, arguments)

        error_message = str(exc_info.value)
        assert 'Exists in inventory' in error_message
        assert 'cannot be found in MASS' in error_message

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_raises_runtime_error_not_other_exception(self, mock_mass_list_dir):
        """Test get_mass_file_paths raises RuntimeError specifically."""
        mock_mass_list_dir.return_value = []

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        with pytest.raises(RuntimeError):
            get_mass_file_paths(fields, arguments)

    @patch('cdds.inventory.inventory_search.search.mass_list_dir')
    def test_get_mass_file_paths_propagates_mass_list_dir_exceptions(self, mock_mass_list_dir):
        """Test get_mass_file_paths propagates exceptions from mass_list_dir."""
        mock_mass_list_dir.side_effect = Exception("MASS connection error")

        fields = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3', 'historical',
                  'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', '20210101']
        arguments = argparse.Namespace(
            mass_suffix='moose:/archive/',
            directories_only=False
        )

        with pytest.raises(Exception) as exc_info:
            get_mass_file_paths(fields, arguments)

        assert "MASS connection error" in str(exc_info.value)
