# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.ls_file_sizes function.
"""
import pytest
import logging
from unittest.mock import patch, call, Mock
from cdds.deprecated.transfer import moo_cmd, moo


class TestLsFileSizes:
    """Tests for the ls_file_sizes function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_calls_run_moo_cmd_with_correct_arguments(self, mock_run_moo_cmd):
        """Test ls_file_sizes calls run_moo_cmd with correct command and arguments"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file1.nc",
            "F owner group 2024-01-01 2048 moose://crum/test/directory/file2.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-l", moose_dir],
            simulation=False,
            logger=None
        )
        assert result == {
            "moose://crum/test/directory/file1.nc": 1024,
            "moose://crum/test/directory/file2.nc": 2048
        }

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_simulation_true(self, mock_run_moo_cmd):
        """Test ls_file_sizes with simulation=True passes simulation flag"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=True)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-l", moose_dir],
            simulation=True,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_simulation_ls_only(self, mock_run_moo_cmd):
        """Test ls_file_sizes with simulation=LS_ONLY does not pass simulation parameter"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 512 moose://crum/test/directory/file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=moo_cmd.LS_ONLY)

        # When simulation == LS_ONLY, simulation parameter is NOT passed
        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-l", moose_dir],
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test ls_file_sizes uses default simulation=False when not specified"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls_file_sizes(moose_dir)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-l", moose_dir],
            simulation=False,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_logger(self, mock_run_moo_cmd):
        """Test ls_file_sizes passes logger parameter to run_moo_cmd"""
        moose_dir = "moose://crum/test/directory"
        test_logger = logging.getLogger("test_logger")
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False, logger=test_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-l", moose_dir],
            simulation=False,
            logger=test_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_returns_dictionary(self, mock_run_moo_cmd):
        """Test ls_file_sizes returns a dictionary as documented"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert isinstance(result, dict)
        assert len(result) == 1

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_returns_empty_dict_for_empty_directory(self, mock_run_moo_cmd):
        """Test ls_file_sizes returns empty dict when directory has no files"""
        moose_dir = "moose://crum/test/empty_directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert result == {}
        assert isinstance(result, dict)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_parses_file_sizes_correctly(self, mock_run_moo_cmd):
        """Test ls_file_sizes correctly extracts file sizes from index 4"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file1.nc",
            "F owner group 2024-01-01 2048 moose://crum/test/directory/file2.nc",
            "F owner group 2024-01-01 4096 moose://crum/test/directory/file3.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert result["moose://crum/test/directory/file1.nc"] == 1024
        assert result["moose://crum/test/directory/file2.nc"] == 2048
        assert result["moose://crum/test/directory/file3.nc"] == 4096

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_parses_file_uris_correctly(self, mock_run_moo_cmd):
        """Test ls_file_sizes correctly extracts file URIs from last index"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file_with_long_name.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert "moose://crum/test/directory/file_with_long_name.nc" in result

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_filters_out_directories(self, mock_run_moo_cmd):
        """Test ls_file_sizes only includes files (F), not directories (D)"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file.nc",
            "D owner group 2024-01-01 0 moose://crum/test/directory/subdir"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert len(result) == 1
        assert "moose://crum/test/directory/file.nc" in result
        assert "moose://crum/test/directory/subdir" not in result

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_filters_out_collections(self, mock_run_moo_cmd):
        """Test ls_file_sizes only includes files (F), not collections (C)"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file.nc",
            "C owner group 2024-01-01 0 moose://crum/test/directory/collection"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert len(result) == 1
        assert "moose://crum/test/directory/file.nc" in result
        assert "moose://crum/test/directory/collection" not in result

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_only_includes_files(self, mock_run_moo_cmd):
        """Test ls_file_sizes filters to only include entries where first field is 'F'"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file1.nc",
            "D owner group 2024-01-01 0 moose://crum/test/directory/dir1",
            "F owner group 2024-01-01 2048 moose://crum/test/directory/file2.nc",
            "C owner group 2024-01-01 0 moose://crum/test/directory/coll1",
            "F owner group 2024-01-01 3072 moose://crum/test/directory/file3.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert len(result) == 3
        assert all("file" in uri for uri in result.keys())

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_converts_size_to_integer(self, mock_run_moo_cmd):
        """Test ls_file_sizes converts file size strings to integers"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        file_uri = "moose://crum/test/directory/file.nc"
        assert isinstance(result[file_uri], int)
        assert result[file_uri] == 1024

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test ls_file_sizes propagates MassError when run_moo_cmd raises it"""
        moose_dir = "moose://crum/nonexistent/directory"
        mock_run_moo_cmd.side_effect = moo.MassError("Directory does not exist")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert "Directory does not exist" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_raises_retryable_mass_error(self, mock_run_moo_cmd):
        """Test ls_file_sizes propagates RetryableMassError when run_moo_cmd raises it"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_always_includes_l_flag(self, mock_run_moo_cmd):
        """Test ls_file_sizes always includes -l flag for long format"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert "-l" in call_args
        assert call_args[0] == "-l"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_large_file_sizes(self, mock_run_moo_cmd):
        """Test ls_file_sizes handles large file sizes correctly"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1073741824 moose://crum/test/directory/large_file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert result["moose://crum/test/directory/large_file.nc"] == 1073741824

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_zero_size_file(self, mock_run_moo_cmd):
        """Test ls_file_sizes handles zero-size files"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 0 moose://crum/test/directory/empty_file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert result["moose://crum/test/directory/empty_file.nc"] == 0

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_different_directory_paths(self, mock_run_moo_cmd):
        """Test ls_file_sizes works with various directory path formats"""
        mock_run_moo_cmd.return_value = []
        test_dirs = [
            "moose://crum/simple/path",
            "moose://crum/path/with/multiple/levels",
            "moose://crum/path_with_underscores",
            "moose://crum/path-with-dashes",
        ]

        for moose_dir in test_dirs:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.ls_file_sizes(moose_dir, simulation=False)

            call_args = mock_run_moo_cmd.call_args[0][1]
            assert moose_dir in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple ls_file_sizes calls are independent"""
        dir1 = "moose://crum/test/directory1"
        dir2 = "moose://crum/test/directory2"
        mock_run_moo_cmd.side_effect = [
            ["F owner group 2024-01-01 1024 moose://crum/test/directory1/file1.nc"],
            ["F owner group 2024-01-01 2048 moose://crum/test/directory2/file2.nc"]
        ]

        result1 = moo_cmd.ls_file_sizes(dir1, simulation=False)
        result2 = moo_cmd.ls_file_sizes(dir2, simulation=True)

        assert mock_run_moo_cmd.call_count == 2
        assert len(result1) == 1
        assert len(result2) == 1

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_mock_logger(self, mock_run_moo_cmd):
        """Test ls_file_sizes correctly passes Mock logger object"""
        moose_dir = "moose://crum/test/directory"
        mock_logger = Mock(spec=logging.Logger)
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_file_sizes(moose_dir, simulation=False, logger=mock_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-l", moose_dir],
            simulation=False,
            logger=mock_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_simulation_parameter_behavior_difference(self, mock_run_moo_cmd):
        """Test ls_file_sizes has different behavior for LS_ONLY vs boolean simulation"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        # Test with False (simulation parameter is passed)
        moo_cmd.ls_file_sizes(moose_dir, simulation=False)
        call_kwargs_false = mock_run_moo_cmd.call_args[1]
        assert 'simulation' in call_kwargs_false

        mock_run_moo_cmd.reset_mock()

        # Test with LS_ONLY (simulation parameter is NOT passed)
        moo_cmd.ls_file_sizes(moose_dir, simulation=moo_cmd.LS_ONLY)
        call_kwargs_ls_only = mock_run_moo_cmd.call_args[1]
        assert 'simulation' not in call_kwargs_ls_only

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_with_all_parameters(self, mock_run_moo_cmd):
        """Test ls_file_sizes with all parameters specified"""
        moose_dir = "moose://crum/test/directory"
        test_logger = logging.getLogger("test_logger")
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 512 moose://crum/test/directory/file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=True, logger=test_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-l", moose_dir],
            simulation=True,
            logger=test_logger
        )
        assert len(result) == 1

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_argument_concatenation(self, mock_run_moo_cmd):
        """Test ls_file_sizes correctly concatenates ['-l'] + [moose_dir]"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == ["-l", moose_dir]
        assert len(call_args) == 2

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_uses_ls_command(self, mock_run_moo_cmd):
        """Test ls_file_sizes uses 'ls' command with -l flag"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert mock_run_moo_cmd.call_args[0][0] == "ls"
        assert "-l" in mock_run_moo_cmd.call_args[0][1]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_file_size_index_is_four(self, mock_run_moo_cmd):
        """Test ls_file_sizes extracts size from index 4 of split line"""
        moose_dir = "moose://crum/test/directory"
        # Line format: type owner group date size uri
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 9999 moose://crum/test/directory/file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        # The size (9999) should be at index 4 when split
        assert result["moose://crum/test/directory/file.nc"] == 9999

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_uri_is_last_element(self, mock_run_moo_cmd):
        """Test ls_file_sizes extracts URI from last index (-1) of split line"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        # The URI should be the last element (index -1)
        expected_uri = "moose://crum/test/directory/file.nc"
        assert expected_uri in result

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_file_sizes_returns_dict_with_uri_keys_and_int_values(self, mock_run_moo_cmd):
        """Test ls_file_sizes returns dict mapping URI strings to integer sizes"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "F owner group 2024-01-01 1024 moose://crum/test/directory/file.nc"
        ]

        result = moo_cmd.ls_file_sizes(moose_dir, simulation=False)

        assert isinstance(result, dict)
        for uri, size in result.items():
            assert isinstance(uri, str)
            assert isinstance(size, int)
