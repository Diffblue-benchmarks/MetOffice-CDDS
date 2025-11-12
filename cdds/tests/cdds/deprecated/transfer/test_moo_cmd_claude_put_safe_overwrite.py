# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.put_safe_overwrite function.
"""
import pytest
from unittest.mock import patch, call
from cdds.deprecated.transfer import moo_cmd, moo


class TestPutSafeOverwrite:
    """Tests for the put_safe_overwrite function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_calls_run_moo_cmd_with_single_file(self, mock_run_moo_cmd):
        """Test put_safe_overwrite calls run_moo_cmd with -F flag and single file"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["-F", "/path/to/file.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_calls_run_moo_cmd_with_multiple_files(self, mock_run_moo_cmd):
        """Test put_safe_overwrite calls run_moo_cmd with -F flag and multiple files"""
        local = ["/path/to/file1.nc", "/path/to/file2.nc", "/path/to/file3.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        expected_args = ["-F", "/path/to/file1.nc", "/path/to/file2.nc", "/path/to/file3.nc", remote]
        mock_run_moo_cmd.assert_called_once_with(
            "put",
            expected_args,
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_with_wildcard_path(self, mock_run_moo_cmd):
        """Test put_safe_overwrite with wildcard in local file path"""
        local = ["/path/to/files/*.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["-F", "/path/to/files/*.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_with_simulation_true(self, mock_run_moo_cmd):
        """Test put_safe_overwrite with simulation=True passes simulation flag"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote, simulation=True)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["-F", "/path/to/file.nc", remote],
            simulation=True
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test put_safe_overwrite uses default simulation=False when not specified"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["-F", "/path/to/file.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_returns_none(self, mock_run_moo_cmd):
        """Test put_safe_overwrite returns None"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"
        mock_run_moo_cmd.return_value = ["command-id=12345"]

        result = moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        assert result is None

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test put_safe_overwrite propagates MassError when run_moo_cmd raises it"""
        local = ["/path/to/nonexistent.nc"]
        remote = "moose://crum/test/destination"
        mock_run_moo_cmd.side_effect = moo.MassError("File does not exist")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        assert "File does not exist" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_raises_retryable_mass_error(self, mock_run_moo_cmd):
        """Test put_safe_overwrite propagates RetryableMassError when run_moo_cmd raises it"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_flag_is_first_argument(self, mock_run_moo_cmd):
        """Test put_safe_overwrite places -F flag as first argument before files"""
        local = ["/file1.nc", "/file2.nc"]
        remote = "moose://dest"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify -F is first, followed by local files, then remote
        assert call_args[0] == "-F"
        assert call_args[1] == "/file1.nc"
        assert call_args[2] == "/file2.nc"
        assert call_args[3] == remote

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_with_different_remote_destinations(self, mock_run_moo_cmd):
        """Test put_safe_overwrite works with various remote destination formats"""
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

            moo_cmd.put_safe_overwrite(local, remote, simulation=False)

            mock_run_moo_cmd.assert_called_once_with(
                "put",
                ["-F", "/path/to/file.nc", remote],
                simulation=False
            )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_preserves_order_of_local_files(self, mock_run_moo_cmd):
        """Test put_safe_overwrite maintains order: -F, then files, then remote"""
        local = ["/path/file1.nc", "/path/file2.nc", "/path/file3.nc"]
        remote = "moose://crum/dest"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        expected = ["-F", "/path/file1.nc", "/path/file2.nc", "/path/file3.nc", remote]
        assert call_args == expected
        # Verify remote is always at the end
        assert call_args[-1] == remote
        # Verify -F is always first
        assert call_args[0] == "-F"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple put_safe_overwrite calls are independent"""
        local1 = ["/path/file1.nc"]
        local2 = ["/path/file2.nc", "/path/file3.nc"]
        remote1 = "moose://crum/dest1"
        remote2 = "moose://crum/dest2"

        moo_cmd.put_safe_overwrite(local1, remote1, simulation=False)
        moo_cmd.put_safe_overwrite(local2, remote2, simulation=True)

        assert mock_run_moo_cmd.call_count == 2
        calls = [
            call("put", ["-F", "/path/file1.nc", remote1], simulation=False),
            call("put", ["-F", "/path/file2.nc", "/path/file3.nc", remote2], simulation=True),
        ]
        mock_run_moo_cmd.assert_has_calls(calls)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_with_empty_local_list(self, mock_run_moo_cmd):
        """Test put_safe_overwrite with empty local file list"""
        local = []
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        # Should call with -F and remote only
        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["-F", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_always_includes_f_flag(self, mock_run_moo_cmd):
        """Test put_safe_overwrite always includes -F flag regardless of inputs"""
        test_cases = [
            (["/file.nc"], "moose://dest"),
            (["/a.nc", "/b.nc"], "moose://dest2"),
            ([], "moose://dest3"),
        ]

        for local, remote in test_cases:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.put_safe_overwrite(local, remote, simulation=False)

            call_args = mock_run_moo_cmd.call_args[0][1]
            assert call_args[0] == "-F", f"Expected -F flag for local={local}, remote={remote}"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_with_relative_paths(self, mock_run_moo_cmd):
        """Test put_safe_overwrite works with relative local file paths"""
        local = ["./relative/path/file.nc", "../another/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["-F", "./relative/path/file.nc", "../another/file.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_with_files_containing_spaces(self, mock_run_moo_cmd):
        """Test put_safe_overwrite handles file paths with spaces"""
        local = ["/path/to/file with spaces.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "put",
            ["-F", "/path/to/file with spaces.nc", remote],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_concatenates_correctly(self, mock_run_moo_cmd):
        """Test put_safe_overwrite correctly concatenates: ['-F'] + local + [remote]"""
        local = ["/file1.nc", "/file2.nc"]
        remote = "moose://dest"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        # Verify the concatenation: ["-F"] + local + [remote]
        expected = ["-F", "/file1.nc", "/file2.nc", "moose://dest"]
        actual = mock_run_moo_cmd.call_args[0][1]
        assert actual == expected

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_uses_put_command_not_separate_command(self, mock_run_moo_cmd):
        """Test put_safe_overwrite uses 'put' command with -F flag, not a separate command"""
        local = ["/path/to/file.nc"]
        remote = "moose://crum/test/destination"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        # Verify it calls "put" command (not "put_safe" or similar)
        assert mock_run_moo_cmd.call_args[0][0] == "put"
        # And that -F is in the arguments
        assert "-F" in mock_run_moo_cmd.call_args[0][1]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_put_safe_overwrite_single_f_flag(self, mock_run_moo_cmd):
        """Test put_safe_overwrite adds exactly one -F flag"""
        local = ["/file1.nc", "/file2.nc"]
        remote = "moose://dest"

        moo_cmd.put_safe_overwrite(local, remote, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Count occurrences of -F
        f_flag_count = call_args.count("-F")
        assert f_flag_count == 1, "Expected exactly one -F flag"
