# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.put function.
"""
import pytest
from unittest.mock import patch, call
from cdds.deprecated.transfer import moo_cmd, moo


class TestPut:
    """Tests for the put function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_calls_run_moo_cmd_with_single_file(self, mock_run_moo_cmd):
        """Test put calls run_moo_cmd with correct command and arguments for single file"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["/path/to/file.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_calls_run_moo_cmd_with_multiple_files(self, mock_run_moo_cmd):
        """Test put calls run_moo_cmd with multiple local files"""
        local = ["/path/to/file1.nc", "/path/to/file2.nc", "/path/to/file3.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote, simulation=False)

        expected_args = ["/path/to/file1.nc", "/path/to/file2.nc", "/path/to/file3.nc", remote]
        mock_run_moo_cmd.assert_called_once_with(
            "put",
            expected_args,
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_with_wildcard_path(self, mock_run_moo_cmd):
        """Test put with wildcard in local file path"""
        local = ["/path/to/files/*.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["/path/to/files/*.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_with_simulation_true(self, mock_run_moo_cmd):
        """Test put with simulation=True passes simulation flag to run_moo_cmd"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote, simulation=True)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["/path/to/file.nc", remote],
            simulation=True
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test put uses default simulation=False when not specified"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["/path/to/file.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_returns_none(self, mock_run_moo_cmd):
        """Test put returns None"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"
        mock_run_moo_cmd.return_value = ["command-id=12345"]

        result = moo_cmd.put(local, remote, simulation=False)

        assert result is None

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test put propagates MassError when run_moo_cmd raises it"""
        local = ["/path/to/nonexistent.nc"]
        remote = "moose://crum/test/destination"
        mock_run_moo_cmd.side_effect = moo.MassError("File does not exist")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.put(local, remote, simulation=False)

        assert "File does not exist" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_raises_retryable_mass_error_when_run_moo_cmd_fails_retryably(self, mock_run_moo_cmd):
        """Test put propagates RetryableMassError when run_moo_cmd raises it"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.put(local, remote, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_with_different_remote_destinations(self, mock_run_moo_cmd):
        """Test put works with various remote destination formats"""
        local = ["/path/to/file.nc"]
        test_remotes = [
            "moose://crum/simple/path",
            "moose://crum/path/with/multiple/levels",
            "moose://crum/path_with_underscores",
            "moose://crum/path-with-dashes",
            "moose://crum/path.with.dots",
        ]

        for remote in test_remotes:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.put(local, remote, simulation=False)

            mock_run_moo_cmd.assert_called_once_with(
                "put",
                ["/path/to/file.nc", remote],
                simulation=False
            )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_preserves_order_of_local_files(self, mock_run_moo_cmd):
        """Test put maintains the order of local files in arguments"""
        local = ["/path/file1.nc", "/path/file2.nc", "/path/file3.nc"]
        remote = "moose://crum/dest"

        moo_cmd.put(local, remote, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == ["/path/file1.nc", "/path/file2.nc", "/path/file3.nc", remote]
        # Verify remote is always at the end
        assert call_args[-1] == remote

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple put calls are independent and correctly tracked"""
        local1 = ["/path/file1.nc"]
        local2 = ["/path/file2.nc", "/path/file3.nc"]
        remote1 = "moose://crum/dest1"
        remote2 = "moose://crum/dest2"

        moo_cmd.put(local1, remote1, simulation=False)
        moo_cmd.put(local2, remote2, simulation=True)

        assert mock_run_moo_cmd.call_count == 2
        calls = [
            call("put", ["/path/file1.nc", remote1], simulation=False),
            call("put", ["/path/file2.nc", "/path/file3.nc", remote2], simulation=True),
        ]
        mock_run_moo_cmd.assert_has_calls(calls)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_with_empty_local_list(self, mock_run_moo_cmd):
        """Test put with empty local file list"""
        local = []
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote, simulation=False)

        # Should still call with just the remote as the only argument
        mock_run_moo_cmd.assert_called_once_with(
            "put",
            [remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_does_not_pass_additional_flags(self, mock_run_moo_cmd):
        """Test put does not pass additional flags like -F (safe overwrite)"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify no flags are present, only file paths and remote destination
        assert call_args == ["/path/to/file.nc", remote]
        assert "-F" not in call_args
        assert "-f" not in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_with_relative_paths(self, mock_run_moo_cmd):
        """Test put works with relative local file paths"""
        local = ["./relative/path/file.nc", "../another/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["./relative/path/file.nc", "../another/file.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_with_files_containing_spaces(self, mock_run_moo_cmd):
        """Test put handles file paths with spaces"""
        local = ["/path/to/file with spaces.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put(local, remote, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["/path/to/file with spaces.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_concatenates_local_and_remote_correctly(self, mock_run_moo_cmd):
        """Test put correctly concatenates local list with remote"""
        local = ["/file1.nc", "/file2.nc"]
        remote = "moose://dest"

        moo_cmd.put(local, remote, simulation=False)

        # Verify the concatenation: local + [remote]
        expected = ["/file1.nc", "/file2.nc", "moose://dest"]
        actual = mock_run_moo_cmd.call_args[0][1]
        assert actual == expected
