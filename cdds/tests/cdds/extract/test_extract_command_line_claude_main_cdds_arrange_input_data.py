# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.command_line.main_cdds_arrange_input_data
"""
import pytest
from unittest.mock import Mock, patch, MagicMock

from cdds.extract.command_line import main_cdds_arrange_input_data
from cdds.common.request.request import Request


class TestMainCddsArrangeInputData:
    """Test main_cdds_arrange_input_data function."""

    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    @patch('builtins.print')
    def test_main_cdds_arrange_input_data_basic_execution(
        self, mock_print, mock_parse_args, mock_read_request,
        mock_plugin_store, mock_identify_files, mock_symlink_files
    ):
        """Test main_cdds_arrange_input_data executes successfully with basic inputs."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/path/to/search'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = 'workflow12345'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/path/to/data'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        mock_links = [
            ('12345', 'onm', '/source/dir', 'file1.nc'),
            ('12345', 'ond', '/source/dir', 'file2.nc')
        ]
        mock_identify_files.return_value = mock_links

        # Execute
        result = main_cdds_arrange_input_data()

        # Verify
        assert result is None
        mock_parse_args.assert_called_once()
        mock_read_request.assert_called_once_with('/path/to/request.cfg')
        mock_plugin_store.instance.assert_called_once()
        mock_plugin_store_instance.get_plugin.assert_called_once()
        mock_identify_files.assert_called_once_with('/path/to/search', '12345')
        mock_symlink_files.assert_called_once_with(mock_links, '/path/to/data/input')
        mock_print.assert_called_once_with('Complete')

    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    @patch('builtins.print')
    def test_main_cdds_arrange_input_data_extracts_last_5_chars_of_workflow_id(
        self, mock_print, mock_parse_args, mock_read_request,
        mock_plugin_store, mock_identify_files, mock_symlink_files
    ):
        """Test that only last 5 characters of workflow_id are used."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/search/dir'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = 'prefix_abcde'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/data'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        mock_identify_files.return_value = []

        # Execute
        main_cdds_arrange_input_data()

        # Verify that identify_files was called with last 5 chars
        mock_identify_files.assert_called_once_with('/search/dir', 'abcde')

    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    @patch('builtins.print')
    def test_main_cdds_arrange_input_data_with_no_files_identified(
        self, mock_print, mock_parse_args, mock_read_request,
        mock_plugin_store, mock_identify_files, mock_symlink_files
    ):
        """Test main_cdds_arrange_input_data with no files found."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/empty/dir'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = 'xyz99'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/data'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        # No files identified
        mock_identify_files.return_value = []

        # Execute
        result = main_cdds_arrange_input_data()

        # Verify
        assert result is None
        mock_symlink_files.assert_called_once_with([], '/data/input')
        mock_print.assert_called_once_with('Complete')

    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    @patch('builtins.print')
    def test_main_cdds_arrange_input_data_with_many_files(
        self, mock_print, mock_parse_args, mock_read_request,
        mock_plugin_store, mock_identify_files, mock_symlink_files
    ):
        """Test main_cdds_arrange_input_data with multiple files identified."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/search'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = 'suite_id_67890'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/base/data'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        mock_links = [
            ('67890', 'onm', '/src1', 'nemo_1m.nc'),
            ('67890', 'ond', '/src1', 'nemo_1d.nc'),
            ('67890', 'inm', '/src2', 'cice_1m.nc'),
            ('67890', 'ind', '/src2', 'cice_1d.nc'),
            ('67890', 'ap1', '/src3', 'atmos_p1.pp'),
        ]
        mock_identify_files.return_value = mock_links

        # Execute
        main_cdds_arrange_input_data()

        # Verify
        mock_identify_files.assert_called_once_with('/search', '67890')
        mock_symlink_files.assert_called_once_with(mock_links, '/base/data/input')

    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    @patch('builtins.print')
    def test_main_cdds_arrange_input_data_calls_data_directory_twice(
        self, mock_print, mock_parse_args, mock_read_request,
        mock_plugin_store, mock_identify_files, mock_symlink_files
    ):
        """Test that data_directory is called twice (once for workflow_id, once for input_dir)."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/search'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = 'test_12345'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/data_dir'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        mock_identify_files.return_value = []

        # Execute
        main_cdds_arrange_input_data()

        # Verify data_directory is called twice with same request
        assert mock_plugin.data_directory.call_count == 2
        mock_plugin.data_directory.assert_called_with(mock_request)

    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    def test_main_cdds_arrange_input_data_propagates_exception_from_read_request(
        self, mock_parse_args, mock_read_request, mock_plugin_store,
        mock_identify_files
    ):
        """Test that exceptions from read_request propagate (no exception handling)."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/invalid/request.cfg'
        mock_args.search_dir = '/search'
        mock_parse_args.return_value = mock_args

        # Make read_request raise an exception
        test_exception = FileNotFoundError("Request file not found")
        mock_read_request.side_effect = test_exception

        # Execute and verify exception is raised
        with pytest.raises(FileNotFoundError, match="Request file not found"):
            main_cdds_arrange_input_data()

        # Verify subsequent functions not called
        mock_plugin_store.instance.assert_not_called()
        mock_identify_files.assert_not_called()

    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    def test_main_cdds_arrange_input_data_propagates_exception_from_identify_files(
        self, mock_parse_args, mock_read_request, mock_plugin_store,
        mock_identify_files, mock_symlink_files
    ):
        """Test that exceptions from identify_files propagate."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/bad/search/dir'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = '12345'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/data'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        # Make identify_files raise an exception
        test_exception = OSError("Directory not accessible")
        mock_identify_files.side_effect = test_exception

        # Execute and verify exception is raised
        with pytest.raises(OSError, match="Directory not accessible"):
            main_cdds_arrange_input_data()

        # Verify symlink_files not called
        mock_symlink_files.assert_not_called()

    @patch('builtins.print')
    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    def test_main_cdds_arrange_input_data_propagates_exception_from_symlink_files(
        self, mock_parse_args, mock_read_request, mock_plugin_store,
        mock_identify_files, mock_symlink_files, mock_print
    ):
        """Test that exceptions from symlink_files propagate."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/search'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = '12345'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/data'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        mock_identify_files.return_value = [('12345', 'onm', '/src', 'file.nc')]

        # Make symlink_files raise an exception
        test_exception = PermissionError("Cannot create symlink")
        mock_symlink_files.side_effect = test_exception

        # Execute and verify exception is raised
        with pytest.raises(PermissionError, match="Cannot create symlink"):
            main_cdds_arrange_input_data()

        # Verify print not called since function failed before that
        mock_print.assert_not_called()

    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    @patch('builtins.print')
    def test_main_cdds_arrange_input_data_with_short_workflow_id(
        self, mock_print, mock_parse_args, mock_read_request,
        mock_plugin_store, mock_identify_files, mock_symlink_files
    ):
        """Test with workflow_id that is exactly 5 characters."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/search'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = 'abcde'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/data'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        mock_identify_files.return_value = []

        # Execute
        main_cdds_arrange_input_data()

        # Verify that all 5 characters are used
        mock_identify_files.assert_called_once_with('/search', 'abcde')

    @patch('cdds.extract.command_line.symlink_files')
    @patch('cdds.extract.command_line.identify_files')
    @patch('cdds.extract.command_line.PluginStore')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_arguments')
    @patch('builtins.print')
    def test_main_cdds_arrange_input_data_constructs_correct_input_dir_path(
        self, mock_print, mock_parse_args, mock_read_request,
        mock_plugin_store, mock_identify_files, mock_symlink_files
    ):
        """Test that input directory path is correctly constructed."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.search_dir = '/search'
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.data = Mock()
        mock_request.data.model_workflow_id = 'workflow_xyz99'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/base/data/directory'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        mock_identify_files.return_value = []

        # Execute
        main_cdds_arrange_input_data()

        # Verify input directory path construction
        mock_symlink_files.assert_called_once()
        call_args = mock_symlink_files.call_args[0]
        assert call_args[1] == '/base/data/directory/input'
