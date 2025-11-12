# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.ls function.
"""
import pytest
import logging
from unittest.mock import patch, call, Mock
from cdds.deprecated.transfer import moo_cmd, moo


class TestLs:
    """Tests for the ls function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_calls_run_moo_cmd_with_correct_arguments(self, mock_run_moo_cmd):
        """Test ls calls run_moo_cmd with correct command and arguments"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["file1.nc", "file2.nc"]

        result = moo_cmd.ls(moose_dir, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            simulation=False,
            logger=None
        )
        assert result == ["file1.nc", "file2.nc"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_simulation_true(self, mock_run_moo_cmd):
        """Test ls with simulation=True passes simulation flag"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls(moose_dir, simulation=True)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            simulation=True,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_simulation_false(self, mock_run_moo_cmd):
        """Test ls with simulation=False explicitly"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["output"]

        result = moo_cmd.ls(moose_dir, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            simulation=False,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_simulation_ls_only(self, mock_run_moo_cmd):
        """Test ls with simulation=LS_ONLY does not pass simulation parameter"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["file1.nc"]

        result = moo_cmd.ls(moose_dir, simulation=moo_cmd.LS_ONLY)

        # When simulation == LS_ONLY, simulation parameter is NOT passed
        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test ls uses default simulation=False when not specified"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls(moose_dir)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            simulation=False,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_logger(self, mock_run_moo_cmd):
        """Test ls passes logger parameter to run_moo_cmd"""
        moose_dir = "moose://crum/test/directory"
        test_logger = logging.getLogger("test_logger")
        mock_run_moo_cmd.return_value = ["output"]

        result = moo_cmd.ls(moose_dir, simulation=False, logger=test_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            simulation=False,
            logger=test_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_logger_and_ls_only(self, mock_run_moo_cmd):
        """Test ls with both logger and LS_ONLY simulation"""
        moose_dir = "moose://crum/test/directory"
        test_logger = logging.getLogger("test_logger")
        mock_run_moo_cmd.return_value = ["output"]

        result = moo_cmd.ls(moose_dir, simulation=moo_cmd.LS_ONLY, logger=test_logger)

        # When simulation == LS_ONLY, simulation parameter is NOT passed
        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            logger=test_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_default_logger_parameter(self, mock_run_moo_cmd):
        """Test ls uses default logger=None when not specified"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls(moose_dir, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            simulation=False,
            logger=None
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_returns_result_from_run_moo_cmd(self, mock_run_moo_cmd):
        """Test ls returns the result from run_moo_cmd"""
        moose_dir = "moose://crum/test/directory"
        expected_result = ["file1.nc", "file2.nc", "file3.nc"]
        mock_run_moo_cmd.return_value = expected_result

        result = moo_cmd.ls(moose_dir, simulation=False)

        assert result == expected_result

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_returns_empty_list(self, mock_run_moo_cmd):
        """Test ls returns empty list when directory is empty"""
        moose_dir = "moose://crum/test/empty_directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls(moose_dir, simulation=False)

        assert result == []
        assert isinstance(result, list)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test ls propagates MassError when run_moo_cmd raises it"""
        moose_dir = "moose://crum/nonexistent/directory"
        mock_run_moo_cmd.side_effect = moo.MassError("Directory does not exist")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.ls(moose_dir, simulation=False)

        assert "Directory does not exist" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_raises_retryable_mass_error_when_run_moo_cmd_fails_retryably(self, mock_run_moo_cmd):
        """Test ls propagates RetryableMassError when run_moo_cmd raises it"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.ls(moose_dir, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_always_includes_d_flag(self, mock_run_moo_cmd):
        """Test ls always includes -d flag"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert "-d" in call_args
        assert call_args[0] == "-d"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_d_flag_position(self, mock_run_moo_cmd):
        """Test ls places -d flag before directory path"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == ["-d", moose_dir]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_different_directory_paths(self, mock_run_moo_cmd):
        """Test ls works with various directory path formats"""
        mock_run_moo_cmd.return_value = []
        test_dirs = [
            "moose://crum/simple/path",
            "moose://crum/path/with/multiple/levels",
            "moose://crum/path_with_underscores",
            "moose://crum/path-with-dashes",
            "moose://crum/path.with.dots",
        ]

        for moose_dir in test_dirs:
            mock_run_moo_cmd.reset_mock()

            moo_cmd.ls(moose_dir, simulation=False)

            call_args = mock_run_moo_cmd.call_args[0][1]
            assert moose_dir in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple ls calls are independent and correctly tracked"""
        dir1 = "moose://crum/test/directory1"
        dir2 = "moose://crum/test/directory2"
        mock_run_moo_cmd.side_effect = [["file1.nc"], ["file2.nc", "file3.nc"]]

        result1 = moo_cmd.ls(dir1, simulation=False)
        result2 = moo_cmd.ls(dir2, simulation=True)

        assert mock_run_moo_cmd.call_count == 2
        assert result1 == ["file1.nc"]
        assert result2 == ["file2.nc", "file3.nc"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_returns_list_of_strings(self, mock_run_moo_cmd):
        """Test ls returns list of strings as documented"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["D moose://crum/test/directory/subdir",
                                           "F moose://crum/test/directory/file.nc"]

        result = moo_cmd.ls(moose_dir, simulation=False)

        assert isinstance(result, list)
        assert all(isinstance(item, str) for item in result)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_mock_logger(self, mock_run_moo_cmd):
        """Test ls correctly passes Mock logger object"""
        moose_dir = "moose://crum/test/directory"
        mock_logger = Mock(spec=logging.Logger)
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls(moose_dir, simulation=False, logger=mock_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            simulation=False,
            logger=mock_logger
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_only_constant_is_string(self, mock_run_moo_cmd):
        """Test LS_ONLY constant is a string"""
        assert isinstance(moo_cmd.LS_ONLY, str)
        assert moo_cmd.LS_ONLY == 'LS_ONLY'

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_simulation_parameter_behavior_difference(self, mock_run_moo_cmd):
        """Test ls has different behavior for LS_ONLY vs boolean simulation"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        # Test with False (simulation parameter is passed)
        moo_cmd.ls(moose_dir, simulation=False)
        call_kwargs_false = mock_run_moo_cmd.call_args[1]
        assert 'simulation' in call_kwargs_false

        mock_run_moo_cmd.reset_mock()

        # Test with LS_ONLY (simulation parameter is NOT passed)
        moo_cmd.ls(moose_dir, simulation=moo_cmd.LS_ONLY)
        call_kwargs_ls_only = mock_run_moo_cmd.call_args[1]
        assert 'simulation' not in call_kwargs_ls_only

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_with_all_parameters(self, mock_run_moo_cmd):
        """Test ls with all parameters specified"""
        moose_dir = "moose://crum/test/directory"
        test_logger = logging.getLogger("test_logger")
        mock_run_moo_cmd.return_value = ["output"]

        result = moo_cmd.ls(moose_dir, simulation=True, logger=test_logger)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-d", moose_dir],
            simulation=True,
            logger=test_logger
        )
        assert result == ["output"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_argument_concatenation(self, mock_run_moo_cmd):
        """Test ls correctly concatenates ['-d'] + [moose_dir]"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify the concatenation results in correct list
        assert call_args == ["-d", moose_dir]
        assert len(call_args) == 2

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_does_not_include_recursive_flag(self, mock_run_moo_cmd):
        """Test ls does not include -R flag (non-recursive as documented)"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert "-R" not in call_args
        assert "-r" not in call_args
