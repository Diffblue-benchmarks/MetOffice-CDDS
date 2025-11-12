# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.moo_cmd.ls_tree function.
"""
import pytest
from unittest.mock import patch, call
from cdds.deprecated.transfer import moo_cmd, moo


class TestLsTree:
    """Tests for the ls_tree function"""

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_calls_run_moo_cmd_with_correct_arguments(self, mock_run_moo_cmd):
        """Test ls_tree calls run_moo_cmd with correct command and arguments"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["<xml>", "</xml>"]

        result = moo_cmd.ls_tree(moose_dir, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-xR", "-p1-1000:25000", moose_dir],
            simulation=False
        )
        assert result == ["<xml>", "</xml>"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_with_simulation_true(self, mock_run_moo_cmd):
        """Test ls_tree with simulation=True passes simulation flag"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls_tree(moose_dir, simulation=True)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-xR", "-p1-1000:25000", moose_dir],
            simulation=True
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_with_simulation_false(self, mock_run_moo_cmd):
        """Test ls_tree with simulation=False explicitly"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls_tree(moose_dir, simulation=False)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-xR", "-p1-1000:25000", moose_dir],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_with_simulation_ls_only(self, mock_run_moo_cmd):
        """Test ls_tree with simulation=LS_ONLY does not pass simulation parameter"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = ["<xml>"]

        result = moo_cmd.ls_tree(moose_dir, simulation=moo_cmd.LS_ONLY)

        # When simulation == LS_ONLY, simulation parameter is NOT passed
        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-xR", "-p1-1000:25000", moose_dir]
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_with_default_simulation_parameter(self, mock_run_moo_cmd):
        """Test ls_tree uses default simulation=False when not specified"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls_tree(moose_dir)

        mock_run_moo_cmd.assert_called_once_with(
            "ls",
            ["-xR", "-p1-1000:25000", moose_dir],
            simulation=False
        )

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_returns_result_from_run_moo_cmd(self, mock_run_moo_cmd):
        """Test ls_tree returns the result from run_moo_cmd"""
        moose_dir = "moose://crum/test/directory"
        expected_result = ["<xml>", "<file>test.nc</file>", "</xml>"]
        mock_run_moo_cmd.return_value = expected_result

        result = moo_cmd.ls_tree(moose_dir, simulation=False)

        assert result == expected_result

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_returns_empty_list(self, mock_run_moo_cmd):
        """Test ls_tree returns empty list when directory is empty"""
        moose_dir = "moose://crum/test/empty_directory"
        mock_run_moo_cmd.return_value = []

        result = moo_cmd.ls_tree(moose_dir, simulation=False)

        assert result == []
        assert isinstance(result, list)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_raises_mass_error_when_run_moo_cmd_fails(self, mock_run_moo_cmd):
        """Test ls_tree propagates MassError when run_moo_cmd raises it"""
        moose_dir = "moose://crum/nonexistent/directory"
        mock_run_moo_cmd.side_effect = moo.MassError("Directory does not exist")

        with pytest.raises(moo.MassError) as exc_info:
            moo_cmd.ls_tree(moose_dir, simulation=False)

        assert "Directory does not exist" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_raises_retryable_mass_error_when_run_moo_cmd_fails_retryably(self, mock_run_moo_cmd):
        """Test ls_tree propagates RetryableMassError when run_moo_cmd raises it"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.side_effect = moo.RetryableMassError("System error")

        with pytest.raises(moo.RetryableMassError) as exc_info:
            moo_cmd.ls_tree(moose_dir, simulation=False)

        assert "System error" in str(exc_info.value)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_always_includes_xr_flag(self, mock_run_moo_cmd):
        """Test ls_tree always includes -xR flag for XML recursive listing"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert "-xR" in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_always_includes_paging_option(self, mock_run_moo_cmd):
        """Test ls_tree always includes paging option -p1-1000:25000"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert "-p1-1000:25000" in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_argument_order(self, mock_run_moo_cmd):
        """Test ls_tree maintains correct argument order: -xR, -p1-1000:25000, dir"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert call_args == ["-xR", "-p1-1000:25000", moose_dir]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_with_different_directory_paths(self, mock_run_moo_cmd):
        """Test ls_tree works with various directory path formats"""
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

            moo_cmd.ls_tree(moose_dir, simulation=False)

            call_args = mock_run_moo_cmd.call_args[0][1]
            assert moose_dir in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_multiple_calls_are_independent(self, mock_run_moo_cmd):
        """Test multiple ls_tree calls are independent and correctly tracked"""
        dir1 = "moose://crum/test/directory1"
        dir2 = "moose://crum/test/directory2"
        mock_run_moo_cmd.side_effect = [["<xml1>"], ["<xml2>"]]

        result1 = moo_cmd.ls_tree(dir1, simulation=False)
        result2 = moo_cmd.ls_tree(dir2, simulation=True)

        assert mock_run_moo_cmd.call_count == 2
        assert result1 == ["<xml1>"]
        assert result2 == ["<xml2>"]

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_returns_list_of_strings(self, mock_run_moo_cmd):
        """Test ls_tree returns list of strings in XML format as documented"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = [
            "<?xml version='1.0'?>",
            "<listing>",
            "<file>test.nc</file>",
            "</listing>"
        ]

        result = moo_cmd.ls_tree(moose_dir, simulation=False)

        assert isinstance(result, list)
        assert all(isinstance(item, str) for item in result)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_simulation_parameter_behavior_difference(self, mock_run_moo_cmd):
        """Test ls_tree has different behavior for LS_ONLY vs boolean simulation"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        # Test with False (simulation parameter is passed)
        moo_cmd.ls_tree(moose_dir, simulation=False)
        call_kwargs_false = mock_run_moo_cmd.call_args[1]
        assert 'simulation' in call_kwargs_false

        mock_run_moo_cmd.reset_mock()

        # Test with LS_ONLY (simulation parameter is NOT passed)
        moo_cmd.ls_tree(moose_dir, simulation=moo_cmd.LS_ONLY)
        call_kwargs_ls_only = mock_run_moo_cmd.call_args[1]
        assert 'simulation' not in call_kwargs_ls_only

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_does_not_accept_logger_parameter(self, mock_run_moo_cmd):
        """Test ls_tree does not have a logger parameter (unlike ls and ls_file_sizes)"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        # ls_tree only takes moose_dir and simulation, no logger
        moo_cmd.ls_tree(moose_dir, simulation=False)

        # Verify logger was not passed to run_moo_cmd
        call_kwargs = mock_run_moo_cmd.call_args[1]
        assert 'logger' not in call_kwargs

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_uses_ls_command(self, mock_run_moo_cmd):
        """Test ls_tree uses 'ls' command with -xR and paging flags"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        assert mock_run_moo_cmd.call_args[0][0] == "ls"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_paging_option_format(self, mock_run_moo_cmd):
        """Test ls_tree uses specific paging format -p1-1000:25000"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify exact paging format
        assert "-p1-1000:25000" in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_recursive_flag_in_xr(self, mock_run_moo_cmd):
        """Test ls_tree uses -xR flag (combined XML and recursive)"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify it's -xR (combined), not separate -x and -R
        assert "-xR" in call_args
        # Make sure they're not separate
        assert call_args[0] == "-xR"

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_three_arguments_only(self, mock_run_moo_cmd):
        """Test ls_tree passes exactly three arguments: -xR, paging, dir"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        assert len(call_args) == 3

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_with_xml_output(self, mock_run_moo_cmd):
        """Test ls_tree returns XML formatted output"""
        moose_dir = "moose://crum/test/directory"
        xml_output = [
            "<?xml version='1.0' encoding='UTF-8'?>",
            "<list>",
            "  <entry type='directory'>",
            "    <name>moose://crum/test/directory/subdir</name>",
            "  </entry>",
            "  <entry type='file'>",
            "    <name>moose://crum/test/directory/file.nc</name>",
            "    <size>1024</size>",
            "  </entry>",
            "</list>"
        ]
        mock_run_moo_cmd.return_value = xml_output

        result = moo_cmd.ls_tree(moose_dir, simulation=False)

        assert result == xml_output
        # Verify it looks like XML
        assert any("<?xml" in line for line in result)

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_paging_starts_at_page_one(self, mock_run_moo_cmd):
        """Test ls_tree paging starts at page 1"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify paging starts at 1
        assert "-p1-1000:25000" in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_paging_goes_to_page_1000(self, mock_run_moo_cmd):
        """Test ls_tree paging goes up to page 1000"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify paging goes to 1000
        assert "-p1-1000:25000" in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_max_entries_per_page_is_25000(self, mock_run_moo_cmd):
        """Test ls_tree uses 25000 as max entries per page"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # Verify max entries is 25000
        assert "-p1-1000:25000" in call_args

    @patch('cdds.deprecated.transfer.moo.run_moo_cmd')
    def test_ls_tree_is_recursive(self, mock_run_moo_cmd):
        """Test ls_tree is recursive (as documented)"""
        moose_dir = "moose://crum/test/directory"
        mock_run_moo_cmd.return_value = []

        moo_cmd.ls_tree(moose_dir, simulation=False)

        call_args = mock_run_moo_cmd.call_args[0][1]
        # The 'R' in -xR means recursive
        assert "-xR" in call_args
