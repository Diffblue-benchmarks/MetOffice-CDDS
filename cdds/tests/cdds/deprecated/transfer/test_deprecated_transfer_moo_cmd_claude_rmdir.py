# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.rmdir function.
"""
import pytest
from unittest.mock import patch, call
from cdds.deprecated.transfer import moo_cmd, moo


class TestRmdir:
    """Tests for the rmdir function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_calls_run_moo_cmd_with_correct_arguments(self, mock_run_moo_cmd):
        """Test rmdir calls run_moo_cmd with correct command and arguments"""
        moose_dir = "moose://crum/test/directory"

        moo_cmd.rmdir(moose_dir, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "rmdir",
            [moose_dir],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_with_simulation_true(self, mock_run_moo_cmd):
        """Test rmdir with simulation=True passes simulation flag to run_moo_cmd"""
        moose_dir = "moose://crum/test/directory"

        moo_cmd.rmdir(moose_dir, simulation=True)

        mock_run_moo_cmd.assert_called_once_with(
            "rmdir",
            [moose_dir],
            simulation=True
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_with_different_directory_paths(self, mock_run_moo_cmd):
        """Test rmdir works with various directory path formats"""
        test_paths = [
            "moose://crum/simple/path",
            "moose://crum/path/with/multiple/levels",
            "moose://crum/path_with_underscores",
            "moose://crum/path-with-dashes",
            "moose://crum/path.with.dots",
        ]

        for path in test_paths:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.rmdir(path, simulation=False)

            mock_run_moo_cmd.assert_called_once_with(
                "rmdir",
                [path],
                simulation=False
            )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_returns_none(self, mock_run_moo_cmd):
        """Test rmdir returns None"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["command-id=12345"]

        result = moo_cmd.rmdir(moose_dir, simulation=False)

        assert result is None

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test rmdir propagates MassError when run_moo_cmd raises it"""
        moose_dir = "moose://crum/nonexistent/directory"
        mock_run_moo_cmd.side_effect = moo.MassError("Directory does not exist")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.rmdir(moose_dir, simulation=False)

        assert "Directory does not exist" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_raises_retryable_mass_error_when_run_moo_cmd_fails_retryably(self, mock_run_moo_cmd):
        """Test rmdir propagates RetryableMassError when run_moo_cmd raises it"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.rmdir(moose_dir, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test rmdir uses default simulation=False when not specified"""
        moose_dir = "moose://crum/test/directory"

        # Call without specifying simulation parameter
        moo_cmd.rmdir(moose_dir)

        mock_run_moo_cmd.assert_called_once_with(
            "rmdir",
            [moose_dir],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple rmdir calls are independent and correctly tracked"""
        dir1 = "moose://crum/test/directory1"
        dir2 = "moose://crum/test/directory2"
        dir3 = "moose://crum/test/directory3"

        moo_cmd.rmdir(dir1, simulation=False)
        moo_cmd.rmdir(dir2, simulation=True)
        moo_cmd.rmdir(dir3, simulation=False)

        assert mock_run_moo_cmd.call_count == 3
        calls = [
            call("rmdir", [dir1], simulation=False),
            call("rmdir", [dir2], simulation=True),
            call("rmdir", [dir3], simulation=False),
        ]
        mock_run_moo_cmd.assert_has_calls(calls)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_with_empty_directory_name(self, mock_run_moo_cmd):
        """Test rmdir with empty string directory name"""
        moose_dir = ""

        moo_cmd.rmdir(moose_dir, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "rmdir",
            [""],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_rmdir_does_not_pass_additional_arguments(self, mock_run_moo_cmd):
        """Test rmdir does not pass any additional flags beyond the directory path"""
        moose_dir = "moose://crum/test/directory"

        moo_cmd.rmdir(moose_dir, simulation=False)

        # Verify only one argument is passed (the directory itself, not -p or other flags)
        call_args = mock_run_moo_cmd.call_args
        assert call_args[0][0] == "rmdir"
        assert call_args[0][1] == [moose_dir]
        assert len(call_args[0][1]) == 1
