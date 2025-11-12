# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.mv function.
"""
import pytest
from unittest.mock import patch, call
from cdds.deprecated.transfer import moo_cmd, moo


class TestMv:
    """Tests for the mv function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_calls_run_moo_cmd_with_correct_arguments(self, mock_run_moo_cmd):
        """Test mv calls run_moo_cmd with correct command and arguments"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"

        moo_cmd.mv(old, new, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "mv",
            [old, new],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_simulation_true(self, mock_run_moo_cmd):
        """Test mv with simulation=True passes simulation flag to run_moo_cmd"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"

        moo_cmd.mv(old, new, simulation=True)

        mock_run_moo_cmd.assert_called_once_with(
            "mv",
            [old, new],
            simulation=True
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test mv uses default simulation=False when not specified"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"

        # Call without specifying simulation parameter
        moo_cmd.mv(old, new)

        mock_run_moo_cmd.assert_called_once_with(
            "mv",
            [old, new],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_returns_none(self, mock_run_moo_cmd):
        """Test mv returns None"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"
        mock_run_moo_cmd.return_value = ["command-id=12345"]

        result = moo_cmd.mv(old, new, simulation=False)

        assert result is None

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test mv propagates MassError when run_moo_cmd raises it"""
        old = "moose://crum/test/nonexistent_directory"
        new = "moose://crum/test/new_directory"
        mock_run_moo_cmd.side_effect = moo.MassError("Directory does not exist")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.mv(old, new, simulation=False)

        assert "Directory does not exist" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_raises_retryable_mass_error_when_run_moo_cmd_fails_retryably(self, mock_run_moo_cmd):
        """Test mv propagates RetryableMassError when run_moo_cmd raises it"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.mv(old, new, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_different_path_formats(self, mock_run_moo_cmd):
        """Test mv works with various path formats"""
        test_cases = [
            ("moose://crum/simple/old", "moose://crum/simple/new"),
            ("moose://crum/path/with/multiple/levels/old", "moose://crum/path/with/multiple/levels/new"),
            ("moose://crum/path_with_underscores", "moose://crum/path_with_underscores_new"),
            ("moose://crum/path-with-dashes", "moose://crum/path-with-dashes-new"),
            ("moose://crum/path.with.dots", "moose://crum/path.with.dots.new"),
        ]

        for old, new in test_cases:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.mv(old, new, simulation=False)

            mock_run_moo_cmd.assert_called_once_with(
                "mv",
                [old, new],
                simulation=False
            )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_preserves_argument_order(self, mock_run_moo_cmd):
        """Test mv maintains correct argument order: old, new"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"

        moo_cmd.mv(old, new, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == [old, new]
        assert call_args[0] == old
        assert call_args[1] == new

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple mv calls are independent and correctly tracked"""
        old1 = "moose://crum/test/directory1"
        new1 = "moose://crum/test/directory1_renamed"
        old2 = "moose://crum/test/directory2"
        new2 = "moose://crum/test/directory2_renamed"
        old3 = "moose://crum/test/directory3"
        new3 = "moose://crum/test/directory3_renamed"

        moo_cmd.mv(old1, new1, simulation=False)
        moo_cmd.mv(old2, new2, simulation=True)
        moo_cmd.mv(old3, new3, simulation=False)

        assert mock_run_moo_cmd.call_count == 3
        calls = [
            call("mv", [old1, new1], simulation=False),
            call("mv", [old2, new2], simulation=True),
            call("mv", [old3, new3], simulation=False),
        ]
        mock_run_moo_cmd.assert_has_calls(calls)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_empty_old_path(self, mock_run_moo_cmd):
        """Test mv with empty string as old path"""
        old = ""
        new = "moose://crum/test/new_directory"

        moo_cmd.mv(old, new, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "mv",
            ["", new],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_empty_new_path(self, mock_run_moo_cmd):
        """Test mv with empty string as new path"""
        old = "moose://crum/test/old_directory"
        new = ""

        moo_cmd.mv(old, new, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "mv",
            [old, ""],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_does_not_pass_additional_flags(self, mock_run_moo_cmd):
        """Test mv does not pass any additional flags"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"

        moo_cmd.mv(old, new, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify only two arguments are passed (old and new), no flags
        assert call_args == [old, new]
        assert len(call_args) == 2

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_rename_within_same_parent_directory(self, mock_run_moo_cmd):
        """Test mv renaming within the same parent directory"""
        old = "moose://crum/test/parent/old_name"
        new = "moose://crum/test/parent/new_name"

        moo_cmd.mv(old, new, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == [old, new]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_move_to_different_parent_directory(self, mock_run_moo_cmd):
        """Test mv moving to a different parent directory"""
        old = "moose://crum/test/parent1/directory"
        new = "moose://crum/test/parent2/directory"

        moo_cmd.mv(old, new, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == [old, new]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_same_old_and_new_paths(self, mock_run_moo_cmd):
        """Test mv when old and new paths are the same"""
        path = "moose://crum/test/directory"

        moo_cmd.mv(path, path, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "mv",
            [path, path],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_for_renaming_file(self, mock_run_moo_cmd):
        """Test mv can be used for renaming files (not just directories)"""
        old = "moose://crum/test/directory/old_file.nc"
        new = "moose://crum/test/directory/new_file.nc"

        moo_cmd.mv(old, new, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "mv",
            [old, new],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_paths_containing_spaces(self, mock_run_moo_cmd):
        """Test mv handles paths with spaces"""
        old = "moose://crum/test/path with spaces/old"
        new = "moose://crum/test/path with spaces/new"

        moo_cmd.mv(old, new, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert old in call_args
        assert new in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_special_characters_in_paths(self, mock_run_moo_cmd):
        """Test mv handles paths with special characters"""
        old = "moose://crum/test/path_with-special.chars/old"
        new = "moose://crum/test/path_with-special.chars/new"

        moo_cmd.mv(old, new, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == [old, new]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_arguments_count_is_exactly_two(self, mock_run_moo_cmd):
        """Test mv passes exactly 2 arguments (old and new)"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"

        moo_cmd.mv(old, new, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert len(call_args) == 2

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_uses_mv_command(self, mock_run_moo_cmd):
        """Test mv uses 'mv' command"""
        old = "moose://crum/test/old_directory"
        new = "moose://crum/test/new_directory"

        moo_cmd.mv(old, new, simulation=False)

        assert mock_run_moo_cmd.call_args[0][0] == "mv"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_docstring_describes_rename_operation(self, mock_run_moo_cmd):
        """Test mv function docstring describes it as rename operation"""
        # Verify docstring mentions rename
        assert "rename" in moo_cmd.mv.__doc__.lower()

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_mv_with_nested_directory_paths(self, mock_run_moo_cmd):
        """Test mv with deeply nested directory paths"""
        old = "moose://crum/level1/level2/level3/level4/old_directory"
        new = "moose://crum/level1/level2/level3/level4/new_directory"

        moo_cmd.mv(old, new, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == [old, new]
