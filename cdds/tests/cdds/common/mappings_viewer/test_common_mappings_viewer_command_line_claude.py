# (C) British Crown Copyright 2022-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.mappings_viewer.command_line module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock, call
from argparse import Namespace
from cdds.common.mappings_viewer import command_line


class TestParseArgs:
    """Tests for parse_args function."""

    def test_parse_args_with_required_arguments_only(self):
        """Test parse_args with only the required model_name argument."""
        with patch('sys.argv', ['script_name', '-m', 'test_model']):
            args = command_line.parse_args()
            assert args.model_name == 'test_model'
            assert args.stash_meta_filepath is None
            assert args.output_directory is None
            assert args.plugin_location is None
            assert args.plugin_module_path is None

    def test_parse_args_with_all_arguments_short_form(self):
        """Test parse_args with all arguments using short form."""
        with patch('sys.argv', [
            'script_name',
            '-m', 'ukesm',
            '-s', '/path/to/stash.conf',
            '-o', '/output/dir',
            '-l', '/plugin/location',
            '-p', 'plugin.module.path'
        ]):
            args = command_line.parse_args()
            assert args.model_name == 'ukesm'
            assert args.stash_meta_filepath == '/path/to/stash.conf'
            assert args.output_directory == '/output/dir'
            assert args.plugin_location == '/plugin/location'
            assert args.plugin_module_path == 'plugin.module.path'

    def test_parse_args_with_all_arguments_long_form(self):
        """Test parse_args with all arguments using long form."""
        with patch('sys.argv', [
            'script_name',
            '--model_name', 'hadgem3',
            '--stash_meta_filepath', '/stash/meta.conf',
            '--output_directory', '/html/output',
            '--plugin_location', '/external/plugin',
            '--plugin_module_path', 'my.plugin.path'
        ]):
            args = command_line.parse_args()
            assert args.model_name == 'hadgem3'
            assert args.stash_meta_filepath == '/stash/meta.conf'
            assert args.output_directory == '/html/output'
            assert args.plugin_location == '/external/plugin'
            assert args.plugin_module_path == 'my.plugin.path'

    def test_parse_args_with_stash_meta_filepath_only(self):
        """Test parse_args with only stash_meta_filepath as optional argument."""
        with patch('sys.argv', [
            'script_name',
            '-m', 'model1',
            '-s', '/stash.conf'
        ]):
            args = command_line.parse_args()
            assert args.model_name == 'model1'
            assert args.stash_meta_filepath == '/stash.conf'
            assert args.output_directory is None

    def test_parse_args_with_output_directory_only(self):
        """Test parse_args with only output_directory as optional argument."""
        with patch('sys.argv', [
            'script_name',
            '-m', 'model2',
            '-o', '/custom/output'
        ]):
            args = command_line.parse_args()
            assert args.model_name == 'model2'
            assert args.output_directory == '/custom/output'
            assert args.stash_meta_filepath is None

    def test_parse_args_with_plugin_location_only(self):
        """Test parse_args with only plugin_location as optional argument."""
        with patch('sys.argv', [
            'script_name',
            '-m', 'model3',
            '-l', '/plugin/dir'
        ]):
            args = command_line.parse_args()
            assert args.model_name == 'model3'
            assert args.plugin_location == '/plugin/dir'
            assert args.plugin_module_path is None

    def test_parse_args_with_plugin_module_path_only(self):
        """Test parse_args with only plugin_module_path as optional argument."""
        with patch('sys.argv', [
            'script_name',
            '-m', 'model4',
            '-p', 'module.path'
        ]):
            args = command_line.parse_args()
            assert args.model_name == 'model4'
            assert args.plugin_module_path == 'module.path'
            assert args.plugin_location is None

    def test_parse_args_missing_required_argument(self):
        """Test parse_args raises SystemExit when required model_name is missing."""
        with patch('sys.argv', ['script_name']):
            with pytest.raises(SystemExit):
                command_line.parse_args()

    def test_parse_args_output_directory_default_none(self):
        """Test that output_directory defaults to None."""
        with patch('sys.argv', ['script_name', '-m', 'model5']):
            args = command_line.parse_args()
            assert args.output_directory is None

    def test_parse_args_returns_namespace(self):
        """Test that parse_args returns an argparse.Namespace object."""
        with patch('sys.argv', ['script_name', '-m', 'test']):
            args = command_line.parse_args()
            assert isinstance(args, Namespace)


class TestMain:
    """Tests for main function."""

    @patch('cdds.common.mappings_viewer.command_line.generate_html')
    @patch('cdds.common.mappings_viewer.command_line.build_table')
    @patch('cdds.common.mappings_viewer.command_line.get_mappings')
    @patch('cdds.common.mappings_viewer.command_line.find_internal_plugin')
    @patch('cdds.common.mappings_viewer.command_line.load_mapping_plugin')
    @patch('cdds.common.mappings_viewer.command_line.parse_args')
    def test_main_with_internal_plugin(
        self, mock_parse_args, mock_load_plugin, mock_find_internal,
        mock_get_mappings, mock_build_table, mock_generate_html
    ):
        """Test main function with internal plugin (no plugin_location)."""
        # Setup mocks
        mock_args = Mock()
        mock_args.model_name = 'ukesm'
        mock_args.plugin_module_path = None
        mock_args.plugin_location = None
        mock_args.stash_meta_filepath = '/stash.conf'
        mock_parse_args.return_value = mock_args

        mock_plugin = Mock()
        mock_plugin.mapping_data_dir = '/internal/mappings'
        mock_find_internal.return_value = mock_plugin

        mock_mappings = [['var1', 'table1', 'expr1']]
        mock_get_mappings.return_value = mock_mappings

        mock_table = '<table>...</table>'
        mock_build_table.return_value = mock_table

        # Execute
        command_line.main()

        # Verify
        mock_parse_args.assert_called_once()
        mock_load_plugin.assert_called_once_with('ukesm', None, None)
        mock_find_internal.assert_called_once_with('ukesm')
        mock_get_mappings.assert_called_once_with('/internal/mappings')
        mock_build_table.assert_called_once_with(
            mock_mappings, '/internal/mappings', '/stash.conf'
        )
        mock_generate_html.assert_called_once_with(
            mock_table, 'ukesm', '/internal/mappings', mock_args
        )

    @patch('cdds.common.mappings_viewer.command_line.generate_html')
    @patch('cdds.common.mappings_viewer.command_line.build_table')
    @patch('cdds.common.mappings_viewer.command_line.get_mappings')
    @patch('cdds.common.mappings_viewer.command_line.find_external_plugin')
    @patch('cdds.common.mappings_viewer.command_line.load_mapping_plugin')
    @patch('cdds.common.mappings_viewer.command_line.parse_args')
    def test_main_with_external_plugin(
        self, mock_parse_args, mock_load_plugin, mock_find_external,
        mock_get_mappings, mock_build_table, mock_generate_html
    ):
        """Test main function with external plugin (plugin_location provided)."""
        # Setup mocks
        mock_args = Mock()
        mock_args.model_name = 'custom_model'
        mock_args.plugin_module_path = 'custom.plugin.module'
        mock_args.plugin_location = '/external/plugin/dir'
        mock_args.stash_meta_filepath = '/custom/stash.conf'
        mock_parse_args.return_value = mock_args

        mock_plugin = Mock()
        mock_plugin.mapping_data_dir = '/external/mappings'
        mock_find_external.return_value = mock_plugin

        mock_mappings = [['var2', 'table2', 'expr2']]
        mock_get_mappings.return_value = mock_mappings

        mock_table = '<table>external</table>'
        mock_build_table.return_value = mock_table

        # Execute
        command_line.main()

        # Verify
        mock_parse_args.assert_called_once()
        mock_load_plugin.assert_called_once_with(
            'custom_model', 'custom.plugin.module', '/external/plugin/dir'
        )
        mock_find_external.assert_called_once_with(
            'custom_model', 'custom.plugin.module'
        )
        mock_get_mappings.assert_called_once_with('/external/mappings')
        mock_build_table.assert_called_once_with(
            mock_mappings, '/external/mappings', '/custom/stash.conf'
        )
        mock_generate_html.assert_called_once_with(
            mock_table, 'custom_model', '/external/mappings', mock_args
        )

    @patch('cdds.common.mappings_viewer.command_line.generate_html')
    @patch('cdds.common.mappings_viewer.command_line.build_table')
    @patch('cdds.common.mappings_viewer.command_line.get_mappings')
    @patch('cdds.common.mappings_viewer.command_line.find_internal_plugin')
    @patch('cdds.common.mappings_viewer.command_line.load_mapping_plugin')
    @patch('cdds.common.mappings_viewer.command_line.parse_args')
    def test_main_without_stash_meta_filepath(
        self, mock_parse_args, mock_load_plugin, mock_find_internal,
        mock_get_mappings, mock_build_table, mock_generate_html
    ):
        """Test main function when stash_meta_filepath is None."""
        # Setup mocks
        mock_args = Mock()
        mock_args.model_name = 'hadgem'
        mock_args.plugin_module_path = None
        mock_args.plugin_location = None
        mock_args.stash_meta_filepath = None
        mock_parse_args.return_value = mock_args

        mock_plugin = Mock()
        mock_plugin.mapping_data_dir = '/hadgem/mappings'
        mock_find_internal.return_value = mock_plugin

        mock_mappings = []
        mock_get_mappings.return_value = mock_mappings

        mock_table = '<table></table>'
        mock_build_table.return_value = mock_table

        # Execute
        command_line.main()

        # Verify
        mock_build_table.assert_called_once_with(
            mock_mappings, '/hadgem/mappings', None
        )

    @patch('cdds.common.mappings_viewer.command_line.generate_html')
    @patch('cdds.common.mappings_viewer.command_line.build_table')
    @patch('cdds.common.mappings_viewer.command_line.get_mappings')
    @patch('cdds.common.mappings_viewer.command_line.find_internal_plugin')
    @patch('cdds.common.mappings_viewer.command_line.load_mapping_plugin')
    @patch('cdds.common.mappings_viewer.command_line.parse_args')
    def test_main_with_plugin_module_path_no_location(
        self, mock_parse_args, mock_load_plugin, mock_find_internal,
        mock_get_mappings, mock_build_table, mock_generate_html
    ):
        """Test main with plugin_module_path but no plugin_location uses internal plugin."""
        # Setup mocks
        mock_args = Mock()
        mock_args.model_name = 'model_x'
        mock_args.plugin_module_path = 'some.module'
        mock_args.plugin_location = None
        mock_args.stash_meta_filepath = '/stash.conf'
        mock_parse_args.return_value = mock_args

        mock_plugin = Mock()
        mock_plugin.mapping_data_dir = '/module/mappings'
        mock_find_internal.return_value = mock_plugin

        mock_mappings = [['data']]
        mock_get_mappings.return_value = mock_mappings

        mock_table = '<table>data</table>'
        mock_build_table.return_value = mock_table

        # Execute
        command_line.main()

        # Verify - should use find_internal_plugin since plugin_location is None
        mock_load_plugin.assert_called_once_with('model_x', 'some.module', None)
        mock_find_internal.assert_called_once_with('model_x')

    @patch('cdds.common.mappings_viewer.command_line.generate_html')
    @patch('cdds.common.mappings_viewer.command_line.build_table')
    @patch('cdds.common.mappings_viewer.command_line.get_mappings')
    @patch('cdds.common.mappings_viewer.command_line.find_external_plugin')
    @patch('cdds.common.mappings_viewer.command_line.load_mapping_plugin')
    @patch('cdds.common.mappings_viewer.command_line.parse_args')
    def test_main_with_plugin_location_no_module_path(
        self, mock_parse_args, mock_load_plugin, mock_find_external,
        mock_get_mappings, mock_build_table, mock_generate_html
    ):
        """Test main with plugin_location but no plugin_module_path uses external plugin."""
        # Setup mocks
        mock_args = Mock()
        mock_args.model_name = 'model_y'
        mock_args.plugin_module_path = None
        mock_args.plugin_location = '/some/location'
        mock_args.stash_meta_filepath = None
        mock_parse_args.return_value = mock_args

        mock_plugin = Mock()
        mock_plugin.mapping_data_dir = '/location/mappings'
        mock_find_external.return_value = mock_plugin

        mock_mappings = []
        mock_get_mappings.return_value = mock_mappings

        mock_table = '<table>empty</table>'
        mock_build_table.return_value = mock_table

        # Execute
        command_line.main()

        # Verify - should use find_external_plugin since plugin_location is provided
        mock_load_plugin.assert_called_once_with('model_y', None, '/some/location')
        mock_find_external.assert_called_once_with('model_y', None)

    @patch('cdds.common.mappings_viewer.command_line.generate_html')
    @patch('cdds.common.mappings_viewer.command_line.build_table')
    @patch('cdds.common.mappings_viewer.command_line.get_mappings')
    @patch('cdds.common.mappings_viewer.command_line.find_internal_plugin')
    @patch('cdds.common.mappings_viewer.command_line.load_mapping_plugin')
    @patch('cdds.common.mappings_viewer.command_line.parse_args')
    def test_main_passes_all_args_to_generate_html(
        self, mock_parse_args, mock_load_plugin, mock_find_internal,
        mock_get_mappings, mock_build_table, mock_generate_html
    ):
        """Test that main passes the complete arguments object to generate_html."""
        # Setup mocks
        mock_args = Mock()
        mock_args.model_name = 'test_model'
        mock_args.plugin_module_path = 'path'
        mock_args.plugin_location = None
        mock_args.stash_meta_filepath = 'stash.conf'
        mock_args.output_directory = '/output'
        mock_parse_args.return_value = mock_args

        mock_plugin = Mock()
        mock_plugin.mapping_data_dir = '/mappings'
        mock_find_internal.return_value = mock_plugin

        mock_mappings = []
        mock_get_mappings.return_value = mock_mappings

        mock_table = '<table></table>'
        mock_build_table.return_value = mock_table

        # Execute
        command_line.main()

        # Verify that the exact same arguments object is passed
        mock_generate_html.assert_called_once_with(
            mock_table, 'test_model', '/mappings', mock_args
        )
        # Verify it's the same object, not a copy
        assert mock_generate_html.call_args[0][3] is mock_args
