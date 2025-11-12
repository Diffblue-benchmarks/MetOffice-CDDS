# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.dir_exists function.
"""
import pytest
import logging
from unittest.mock import patch, call, Mock
from cdds.deprecated.transfer import moo_cmd, moo


class TestDirExists:
    """Tests for the dir_exists function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_returns_true_when_directory_exists(self, mock_run_moo_cmd):
        """Test dir_exists returns True when directory exists"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true"]

        result = moo_cmd.dir_exists(moose_path, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "test",
            ["-d", moose_path],
            simulation=False
        )
        assert result is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_returns_false_when_directory_does_not_exist(self, mock_run_moo_cmd):
        """Test dir_exists returns False when directory does not exist"""
        moose_path = "moose://crum/test/nonexistent"
        mock_run_moo_cmd.return_value = ["false"]

        result = moo_cmd.dir_exists(moose_path, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "test",
            ["-d", moose_path],
            simulation=False
        )
        assert result is False

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_with_simulation_true_always_returns_true(self, mock_run_moo_cmd):
        """Test dir_exists with simulation=True always returns True"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.dir_exists(moose_path, simulation=True)

        assert result is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_with_simulation_true_does_not_check_output(self, mock_run_moo_cmd):
        """Test dir_exists with simulation=True returns True even if output is 'false'"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["false"]

        result = moo_cmd.dir_exists(moose_path, simulation=True)

        # Should return True regardless of output
        assert result is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test dir_exists uses default simulation=False when not specified"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true"]

        result = moo_cmd.dir_exists(moose_path)

        mock_run_moo_cmd.assert_called_once_with(
            "test",
            ["-d", moose_path],
            simulation=False
        )
        assert result is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_checks_first_element_of_output(self, mock_run_moo_cmd):
        """Test dir_exists checks first element (index 0) of output list"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true", "extra", "lines"]

        result = moo_cmd.dir_exists(moose_path, simulation=False)

        # Should check only first element
        assert result is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_returns_false_for_non_true_output(self, mock_run_moo_cmd):
        """Test dir_exists returns False for any output that is not 'true'"""
        moose_path = "moose://crum/test/directory"
        test_outputs = [
            ["false"],
            ["False"],
            ["TRUE"],
            ["1"],
            ["yes"],
            [""],
            ["other"]
        ]

        for output in test_outputs:
            mock_run_moo_cmd.reset_mock()
            mock_run_moo_cmd.return_value = output

            result = moo_cmd.dir_exists(moose_path, simulation=False)

            assert result is False, f"Expected False for output {output}"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_case_sensitive_check(self, mock_run_moo_cmd):
        """Test dir_exists performs case-sensitive check for 'true'"""
        moose_path = "moose://crum/test/directory"

        # Test exact match "true" returns True
        mock_run_moo_cmd.return_value = ["true"]
        result = moo_cmd.dir_exists(moose_path, simulation=False)
        assert result is True

        # Test "True" returns False (case-sensitive)
        mock_run_moo_cmd.return_value = ["True"]
        result = moo_cmd.dir_exists(moose_path, simulation=False)
        assert result is False

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test dir_exists propagates MassError when run_moo_cmd raises it"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.side_effect = moo.MassError("Command failed")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.dir_exists(moose_path, simulation=False)

        assert "Command failed" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_raises_retryable_mass_error_when_run_moo_cmd_fails_retryably(self, mock_run_moo_cmd):
        """Test dir_exists propagates RetryableMassError when run_moo_cmd raises it"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.dir_exists(moose_path, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_always_includes_d_flag(self, mock_run_moo_cmd):
        """Test dir_exists always includes -d flag for directory check"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true"]

        moo_cmd.dir_exists(moose_path, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert "-d" in call_args
        assert call_args[0] == "-d"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_uses_test_command(self, mock_run_moo_cmd):
        """Test dir_exists uses 'test' command"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true"]

        moo_cmd.dir_exists(moose_path, simulation=False)

        assert mock_run_moo_cmd.call_args[0][0] == "test"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_argument_order(self, mock_run_moo_cmd):
        """Test dir_exists maintains correct argument order: -d, path"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true"]

        moo_cmd.dir_exists(moose_path, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == ["-d", moose_path]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_with_different_path_formats(self, mock_run_moo_cmd):
        """Test dir_exists works with various path formats"""
        test_paths = [
            "moose://crum/simple/path",
            "moose://crum/path/with/multiple/levels",
            "moose://crum/path_with_underscores",
            "moose://crum/path-with-dashes",
            "moose://crum/path.with.dots",
        ]

        for moose_path in test_paths:
            mock_run_moo_cmd.reset_mock()
            mock_run_moo_cmd.return_value = ["true"]

            result = moo_cmd.dir_exists(moose_path, simulation=False)

            call_args = mock_run_moo_cmd.call_args[0][1]
            assert moose_path in call_args
            assert result is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple dir_exists calls are independent"""
        path1 = "moose://crum/test/directory1"
        path2 = "moose://crum/test/directory2"
        path3 = "moose://crum/test/directory3"
        mock_run_moo_cmd.side_effect = [["true"], ["false"], ["true"]]

        result1 = moo_cmd.dir_exists(path1, simulation=False)
        result2 = moo_cmd.dir_exists(path2, simulation=False)
        result3 = moo_cmd.dir_exists(path3, simulation=False)

        assert mock_run_moo_cmd.call_count == 3
        assert result1 is True
        assert result2 is False
        assert result3 is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    @patch('cdds.deprecated.transfer.moo_cmd.logging.getLogger')
    def test_dir_exists_logs_debug_message(self, mock_get_logger, mock_run_moo_cmd):
        """Test dir_exists logs debug message about what it's checking"""
        moose_path = "moose://crum/test/directory"
        mock_logger = Mock(spec=logging.Logger)
        mock_get_logger.return_value = mock_logger
        mock_run_moo_cmd.return_value = ["true"]

        moo_cmd.dir_exists(moose_path, simulation=False)

        # Verify logger was obtained
        mock_get_logger.assert_called_once()
        # Verify debug was called with message containing the path
        mock_logger.debug.assert_called_once()
        debug_message = mock_logger.debug.call_args[0][0]
        assert moose_path in debug_message
        assert "Checking MASS" in debug_message

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_returns_boolean_not_string(self, mock_run_moo_cmd):
        """Test dir_exists returns actual boolean, not string"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true"]

        result = moo_cmd.dir_exists(moose_path, simulation=False)

        assert isinstance(result, bool)
        assert result is True
        assert result is not "true"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_with_empty_path(self, mock_run_moo_cmd):
        """Test dir_exists with empty string path"""
        moose_path = ""
        mock_run_moo_cmd.return_value = ["false"]

        result = moo_cmd.dir_exists(moose_path, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "test",
            ["-d", ""],
            simulation=False
        )
        assert result is False

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_two_arguments_passed(self, mock_run_moo_cmd):
        """Test dir_exists passes exactly two arguments: -d and path"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true"]

        moo_cmd.dir_exists(moose_path, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert len(call_args) == 2

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_simulation_true_short_circuits(self, mock_run_moo_cmd):
        """Test dir_exists with simulation=True returns True before checking output"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []  # Empty output

        result = moo_cmd.dir_exists(moose_path, simulation=True)

        # Should return True without checking output (short-circuit)
        assert result is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_with_path_containing_spaces(self, mock_run_moo_cmd):
        """Test dir_exists handles paths with spaces"""
        moose_path = "moose://crum/test/path with spaces/directory"
        mock_run_moo_cmd.return_value = ["true"]

        result = moo_cmd.dir_exists(moose_path, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert moose_path in call_args
        assert result is True

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_explicit_true_string_comparison(self, mock_run_moo_cmd):
        """Test dir_exists compares output to exact string 'true'"""
        moose_path = "moose://crum/test/directory"

        # Only exact "true" should return True
        mock_run_moo_cmd.return_value = ["true"]
        assert moo_cmd.dir_exists(moose_path, simulation=False) is True

        # Any whitespace or modification should return False
        mock_run_moo_cmd.return_value = [" true"]
        assert moo_cmd.dir_exists(moose_path, simulation=False) is False

        mock_run_moo_cmd.return_value = ["true "]
        assert moo_cmd.dir_exists(moose_path, simulation=False) is False

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_return_value_is_pure_boolean(self, mock_run_moo_cmd):
        """Test dir_exists return values are True/False (not truthy/falsy)"""
        moose_path = "moose://crum/test/directory"

        mock_run_moo_cmd.return_value = ["true"]
        result_true = moo_cmd.dir_exists(moose_path, simulation=False)
        assert result_true is True
        assert type(result_true) is bool

        mock_run_moo_cmd.return_value = ["false"]
        result_false = moo_cmd.dir_exists(moose_path, simulation=False)
        assert result_false is False
        assert type(result_false) is bool

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_dir_exists_does_not_accept_logger_parameter(self, mock_run_moo_cmd):
        """Test dir_exists creates its own logger (doesn't take logger parameter)"""
        moose_path = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["true"]

        # dir_exists only takes moose_path and simulation, no logger
        moo_cmd.dir_exists(moose_path, simulation=False)

        # Verify logger was not passed to run_moo_cmd
        call_kwargs = mock_run_moo_cmd.call_args[1]
        assert 'logger' not in call_kwargs
