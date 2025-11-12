# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.get function.
"""
import pytest
import logging
from unittest.mock import patch, call, Mock
from cdds.deprecated.transfer import moo_cmd, moo


class TestGet:
    """Tests for the get function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_calls_run_moo_cmd_with_correct_arguments(self, mock_run_moo_cmd):
        """Test get calls run_moo_cmd with correct command and arguments"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "get",
            ["-f", "-j", "4", remote, local],
            simulation=False,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_simulation_true(self, mock_run_moo_cmd):
        """Test get with simulation=True passes simulation flag to run_moo_cmd"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "8"

        moo_cmd.get(remote, local, transfer_threads, simulation=True)

        mock_run_moo_cmd.assert_called_once_with(
            "get",
            ["-f", "-j", "8", remote, local],
            simulation=True,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test get uses default simulation=False when not specified"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "2"

        moo_cmd.get(remote, local, transfer_threads)

        mock_run_moo_cmd.assert_called_once_with(
            "get",
            ["-f", "-j", "2", remote, local],
            simulation=False,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_logger(self, mock_run_moo_cmd):
        """Test get passes logger parameter to run_moo_cmd"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"
        test_logger = logging.getLogger("test_logger")

        moo_cmd.get(remote, local, transfer_threads, simulation=False, logger=test_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "get",
            ["-f", "-j", "4", remote, local],
            simulation=False,
            logger=test_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_default_logger_parameter(self, mock_run_moo_cmd):
        """Test get uses default logger=None when not specified"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "get",
            ["-f", "-j", "4", remote, local],
            simulation=False,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_returns_none(self, mock_run_moo_cmd):
        """Test get returns None"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"
        mock_run_moo_cmd.return_value = ["command-id=12345"]

        result = moo_cmd.get(remote, local, transfer_threads, simulation=False)

        assert result is None

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test get propagates MassError when run_moo_cmd raises it"""
        remote = "moose://crum/nonexistent/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"
        mock_run_moo_cmd.side_effect = moo.MassError("File does not exist")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.get(remote, local, transfer_threads, simulation=False)

        assert "File does not exist" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_raises_retryable_mass_error_when_run_moo_cmd_fails_retryably(self, mock_run_moo_cmd):
        """Test get propagates RetryableMassError when run_moo_cmd raises it"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.get(remote, local, transfer_threads, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_always_includes_force_overwrite_flag(self, mock_run_moo_cmd):
        """Test get always includes -f (force overwrite) flag"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert "-f" in call_args
        assert call_args[0] == "-f"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_always_includes_transfer_threads_flag(self, mock_run_moo_cmd):
        """Test get always includes -j flag for transfer threads"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "8"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert "-j" in call_args
        assert call_args[1] == "-j"
        assert call_args[2] == "8"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_different_transfer_thread_values(self, mock_run_moo_cmd):
        """Test get with various transfer thread values"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        test_threads = ["1", "2", "4", "8", "16", "32"]

        for threads in test_threads:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.get(remote, local, threads, simulation=False)

            call_args = mock_run_moo_cmd.call_args[0][1]
            assert call_args[2] == threads

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_wildcard_in_remote_path(self, mock_run_moo_cmd):
        """Test get with wildcard in remote file path"""
        remote = "moose://crum/test/*.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "get",
            ["-f", "-j", "4", remote, local],
            simulation=False,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_multiple_wildcards_in_remote_path(self, mock_run_moo_cmd):
        """Test get with multiple wildcards in remote path"""
        remote = "moose://crum/test/**/files_*.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert remote in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_preserves_argument_order(self, mock_run_moo_cmd):
        """Test get maintains correct argument order: -f, -j, threads, remote, local"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        expected = ["-f", "-j", "4", remote, local]
        assert call_args == expected

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple get calls are independent and correctly tracked"""
        remote1 = "moose://crum/test/file1.nc"
        remote2 = "moose://crum/test/file2.nc"
        local1 = "/local/dir1"
        local2 = "/local/dir2"

        moo_cmd.get(remote1, local1, "4", simulation=False)
        moo_cmd.get(remote2, local2, "8", simulation=True)

        assert mock_run_moo_cmd.call_count == 2
        calls = [
            call("get", ["-f", "-j", "4", remote1, local1], simulation=False, logger=None),
            call("get", ["-f", "-j", "8", remote2, local2], simulation=True, logger=None),
        ]
        mock_run_moo_cmd.assert_has_calls(calls)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_different_remote_paths(self, mock_run_moo_cmd):
        """Test get works with various remote path formats"""
        local = "/local/destination/dir"
        transfer_threads = "4"
        test_remotes = [
            "moose://crum/simple/file.nc",
            "moose://crum/path/with/multiple/levels/file.nc",
            "moose://crum/path_with_underscores/file.nc",
            "moose://crum/path-with-dashes/file.nc",
            "moose://crum/path.with.dots/file.nc",
        ]

        for remote in test_remotes:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.get(remote, local, transfer_threads, simulation=False)

            call_args = mock_run_moo_cmd.call_args[0][1]
            assert remote in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_relative_local_path(self, mock_run_moo_cmd):
        """Test get works with relative local destination path"""
        remote = "moose://crum/test/file.nc"
        local = "./relative/destination"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert local in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_local_path_containing_spaces(self, mock_run_moo_cmd):
        """Test get handles local paths with spaces"""
        remote = "moose://crum/test/file.nc"
        local = "/local/path with spaces/destination"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert local in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_transfer_threads_as_string(self, mock_run_moo_cmd):
        """Test get handles transfer_threads as string (as documented)"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "16"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify it's passed as-is (string)
        assert call_args[2] == "16"
        assert isinstance(call_args[2], str)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_both_simulation_and_logger(self, mock_run_moo_cmd):
        """Test get passes both simulation and logger parameters"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"
        test_logger = logging.getLogger("test_logger")

        moo_cmd.get(remote, local, transfer_threads, simulation=True, logger=test_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "get",
            ["-f", "-j", "4", remote, local],
            simulation=True,
            logger=test_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_mock_logger(self, mock_run_moo_cmd):
        """Test get correctly passes Mock logger object"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"
        mock_logger = Mock(spec=logging.Logger)

        moo_cmd.get(remote, local, transfer_threads, simulation=False, logger=mock_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "get",
            ["-f", "-j", "4", remote, local],
            simulation=False,
            logger=mock_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_arguments_count_is_correct(self, mock_run_moo_cmd):
        """Test get passes exactly 5 elements in args list"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Should be: -f, -j, threads, remote, local
        assert len(call_args) == 5

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_with_integer_transfer_threads(self, mock_run_moo_cmd):
        """Test get handles transfer_threads as integer (edge case)"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = 8  # Integer instead of string

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Should be passed as-is (moo.run_moo_cmd converts to string)
        assert call_args[2] == 8

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_get_flags_are_separate_from_values(self, mock_run_moo_cmd):
        """Test get keeps flags and their values as separate list elements"""
        remote = "moose://crum/test/file.nc"
        local = "/local/destination/dir"
        transfer_threads = "4"

        moo_cmd.get(remote, local, transfer_threads, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify -j and its value are separate elements
        assert call_args[1] == "-j"
        assert call_args[2] == "4"
        assert call_args[1] != "-j4"  # Not combined
