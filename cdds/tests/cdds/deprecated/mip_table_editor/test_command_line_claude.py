# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.mip_table_editor.command_line module.
"""
import pytest
import logging
from unittest.mock import Mock, patch, MagicMock
from cdds.deprecated.mip_table_editor import command_line


class TestParseArgs:
    """Tests for parse_args function."""

    def test_parse_args_with_domain_add(self):
        """Test parse_args with add action and domain argument."""
        args = command_line.parse_args([
            '/path/to/tables',
            'add',
            '-d', 'experiment_id',
            '-n', 'hist-bgc-ext'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'add'
        assert args.domain == 'experiment_id'
        assert args.name == 'hist-bgc-ext'
        assert args.table is None
        assert args.variable is None
        assert args.key is False

    def test_parse_args_with_domain_clone(self):
        """Test parse_args with clone action and source_id domain."""
        args = command_line.parse_args([
            '/path/to/tables',
            'clone',
            '-d', 'source_id',
            '-n', 'INM-CM5-H'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'clone'
        assert args.domain == 'source_id'
        assert args.name == 'INM-CM5-H'

    def test_parse_args_with_domain_modify(self):
        """Test parse_args with modify action and institution_id domain."""
        args = command_line.parse_args([
            '/path/to/tables',
            'modify',
            '-d', 'institution_id',
            '-n', 'MOHC'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'modify'
        assert args.domain == 'institution_id'
        assert args.name == 'MOHC'

    def test_parse_args_with_domain_remove(self):
        """Test parse_args with remove action and source_id domain."""
        args = command_line.parse_args([
            '/path/to/tables',
            'remove',
            '-d', 'source_id',
            '-n', 'INM-CM5-H-New'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'remove'
        assert args.domain == 'source_id'
        assert args.name == 'INM-CM5-H-New'

    def test_parse_args_with_domain_view(self):
        """Test parse_args with view action and experiment_id domain."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-d', 'experiment_id',
            '-n', 'hist-bgc'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'view'
        assert args.domain == 'experiment_id'
        assert args.name == 'hist-bgc'

    def test_parse_args_with_table_and_variable_add(self):
        """Test parse_args with add action for table variable."""
        args = command_line.parse_args([
            '/path/to/tables',
            'add',
            '-T', 'Emon',
            '-V', 'foo'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'add'
        assert args.table == 'Emon'
        assert args.variable == 'foo'
        assert args.domain is None

    def test_parse_args_with_table_and_variable_clone(self):
        """Test parse_args with clone action for table variable."""
        args = command_line.parse_args([
            '/path/to/tables',
            'clone',
            '-T', 'Amon',
            '-V', 'tas'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'clone'
        assert args.table == 'Amon'
        assert args.variable == 'tas'

    def test_parse_args_with_table_and_variable_modify(self):
        """Test parse_args with modify action for table variable."""
        args = command_line.parse_args([
            '/path/to/tables',
            'modify',
            '-T', 'Omon',
            '-V', 'aragos'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'modify'
        assert args.table == 'Omon'
        assert args.variable == 'aragos'

    def test_parse_args_with_table_and_variable_remove(self):
        """Test parse_args with remove action for table variable."""
        args = command_line.parse_args([
            '/path/to/tables',
            'remove',
            '-T', 'CFday',
            '-V', 'ccb'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'remove'
        assert args.table == 'CFday'
        assert args.variable == 'ccb'

    def test_parse_args_with_table_and_variable_view(self):
        """Test parse_args with view action for table variable."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', '6hrLev',
            '-V', 'hus'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'view'
        assert args.table == '6hrLev'
        assert args.variable == 'hus'

    def test_parse_args_with_table_only_add(self):
        """Test parse_args with add action for table only."""
        args = command_line.parse_args([
            '/path/to/tables',
            'add',
            '-T', 'Foo'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'add'
        assert args.table == 'Foo'
        assert args.variable is None
        assert args.domain is None

    def test_parse_args_with_table_only_clone(self):
        """Test parse_args with clone action for table with new name."""
        args = command_line.parse_args([
            '/path/to/tables',
            'clone',
            '-T', 'Amon',
            '-n', 'foobar'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'clone'
        assert args.table == 'Amon'
        assert args.name == 'foobar'

    def test_parse_args_with_table_only_modify(self):
        """Test parse_args with modify action for table."""
        args = command_line.parse_args([
            '/path/to/tables',
            'modify',
            '-T', 'Foo'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'modify'
        assert args.table == 'Foo'

    def test_parse_args_with_table_only_remove(self):
        """Test parse_args with remove action for table."""
        args = command_line.parse_args([
            '/path/to/tables',
            'remove',
            '-T', 'foobar'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'remove'
        assert args.table == 'foobar'

    def test_parse_args_with_table_only_view(self):
        """Test parse_args with view action for table."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon'
        ])
        assert args.path == '/path/to/tables'
        assert args.action == 'view'
        assert args.table == 'Amon'

    def test_parse_args_with_key_flag(self):
        """Test parse_args with key flag for viewing only keys."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-d', 'experiment_id',
            '-k'
        ])
        assert args.key is True
        assert args.action == 'view'
        assert args.domain == 'experiment_id'

    def test_parse_args_with_editor_flag(self):
        """Test parse_args with custom editor specification."""
        args = command_line.parse_args([
            '/path/to/tables',
            'modify',
            '-T', 'Amon',
            '-e', 'vim'
        ])
        assert args.editor == 'vim'
        assert args.action == 'modify'

    def test_parse_args_with_log_name(self):
        """Test parse_args with custom log name."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon',
            '-l', 'custom_log'
        ])
        assert args.log_name == 'custom_log'

    def test_parse_args_with_append_log(self):
        """Test parse_args with append log flag."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon',
            '-a'
        ])
        assert args.append_log is True

    def test_parse_args_with_verbose_flag(self):
        """Test parse_args with verbose (debug) logging."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon',
            '-v'
        ])
        assert args.log_level == logging.DEBUG

    def test_parse_args_with_quiet_flag(self):
        """Test parse_args with quiet (warning) logging."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon',
            '-q'
        ])
        assert args.log_level == logging.WARNING

    def test_parse_args_default_log_level(self):
        """Test parse_args has default log level of INFO."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon'
        ])
        assert args.log_level == logging.INFO

    def test_parse_args_default_log_name(self):
        """Test parse_args has default log name of mip_table_editor."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon'
        ])
        assert args.log_name == 'mip_table_editor'

    def test_parse_args_default_append_log(self):
        """Test parse_args defaults to not appending to log."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon'
        ])
        assert args.append_log is False

    def test_parse_args_default_key_flag(self):
        """Test parse_args defaults to key flag being False."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon'
        ])
        assert args.key is False

    def test_parse_args_default_editor(self):
        """Test parse_args defaults to editor being None."""
        args = command_line.parse_args([
            '/path/to/tables',
            'view',
            '-T', 'Amon'
        ])
        assert args.editor is None

    def test_parse_args_long_form_arguments(self):
        """Test parse_args with long form argument names."""
        args = command_line.parse_args([
            '/path/to/tables',
            'add',
            '--domain', 'experiment_id',
            '--name', 'test-exp',
            '--table', 'Emon',
            '--variable', 'testvar',
            '--key',
            '--editor', 'nano',
            '--log_name', 'test_log',
            '--append_log',
            '--verbose'
        ])
        assert args.domain == 'experiment_id'
        assert args.name == 'test-exp'
        assert args.table == 'Emon'
        assert args.variable == 'testvar'
        assert args.key is True
        assert args.editor == 'nano'
        assert args.log_name == 'test_log'
        assert args.append_log is True
        assert args.log_level == logging.DEBUG

    def test_parse_args_all_actions(self):
        """Test parse_args accepts all valid actions."""
        for action in ['add', 'clone', 'modify', 'remove', 'view']:
            args = command_line.parse_args([
                '/path/to/tables',
                action,
                '-T', 'Amon'
            ])
            assert args.action == action

    def test_parse_args_all_domains(self):
        """Test parse_args accepts all valid domains."""
        for domain in ['source_id', 'experiment_id', 'institution_id']:
            args = command_line.parse_args([
                '/path/to/tables',
                'view',
                '-d', domain
            ])
            assert args.domain == domain


class TestMainTableEditor:
    """Tests for main_table_editor function."""

    @patch('cdds.deprecated.mip_table_editor.command_line.ControlledVocabulary')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    @patch('cdds.deprecated.mip_table_editor.command_line.logging.getLogger')
    def test_main_table_editor_with_domain_success(
        self, mock_get_logger, mock_configure_logger, mock_cv
    ):
        """Test main_table_editor with domain argument succeeds."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_cv_instance = Mock()
        mock_cv.return_value = mock_cv_instance

        # Execute
        exit_code = command_line.main_table_editor([
            '/path/to/tables',
            'add',
            '-d', 'experiment_id',
            '-n', 'hist-bgc'
        ])

        # Verify
        assert exit_code == 0
        mock_configure_logger.assert_called_once()
        mock_cv.assert_called_once()
        assert any('version' in str(call).lower()
                   for call in mock_logger.info.call_args_list)

    @patch('cdds.deprecated.mip_table_editor.command_line.MipTableVariable')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    @patch('cdds.deprecated.mip_table_editor.command_line.logging.getLogger')
    def test_main_table_editor_with_variable_success(
        self, mock_get_logger, mock_configure_logger, mock_mip_var
    ):
        """Test main_table_editor with variable argument succeeds."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_mip_var_instance = Mock()
        mock_mip_var.return_value = mock_mip_var_instance

        # Execute
        exit_code = command_line.main_table_editor([
            '/path/to/tables',
            'add',
            '-T', 'Emon',
            '-V', 'foo'
        ])

        # Verify
        assert exit_code == 0
        mock_configure_logger.assert_called_once()
        mock_mip_var.assert_called_once()
        assert any('version' in str(call).lower()
                   for call in mock_logger.info.call_args_list)

    @patch('cdds.deprecated.mip_table_editor.command_line.MipTable')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    @patch('cdds.deprecated.mip_table_editor.command_line.logging.getLogger')
    def test_main_table_editor_with_table_only_success(
        self, mock_get_logger, mock_configure_logger, mock_mip_table
    ):
        """Test main_table_editor with table only argument succeeds."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_mip_table_instance = Mock()
        mock_mip_table.return_value = mock_mip_table_instance

        # Execute
        exit_code = command_line.main_table_editor([
            '/path/to/tables',
            'add',
            '-T', 'Foo'
        ])

        # Verify
        assert exit_code == 0
        mock_configure_logger.assert_called_once()
        mock_mip_table.assert_called_once()
        assert any('version' in str(call).lower()
                   for call in mock_logger.info.call_args_list)

    @patch('cdds.deprecated.mip_table_editor.command_line.ControlledVocabulary')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    @patch('cdds.deprecated.mip_table_editor.command_line.logging.getLogger')
    def test_main_table_editor_with_exception(
        self, mock_get_logger, mock_configure_logger, mock_cv
    ):
        """Test main_table_editor returns 1 when exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_cv.side_effect = RuntimeError("Test error")

        # Execute
        exit_code = command_line.main_table_editor([
            '/path/to/tables',
            'add',
            '-d', 'experiment_id',
            '-n', 'test-exp'
        ])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.deprecated.mip_table_editor.command_line.MipTableVariable')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    @patch('cdds.deprecated.mip_table_editor.command_line.logging.getLogger')
    def test_main_table_editor_with_io_error(
        self, mock_get_logger, mock_configure_logger, mock_mip_var
    ):
        """Test main_table_editor returns 1 when IOError occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_mip_var.side_effect = IOError("File not found")

        # Execute
        exit_code = command_line.main_table_editor([
            '/path/to/tables',
            'add',
            '-T', 'Emon',
            '-V', 'foo'
        ])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.deprecated.mip_table_editor.command_line.MipTable')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    @patch('cdds.deprecated.mip_table_editor.command_line.logging.getLogger')
    def test_main_table_editor_with_keyboard_interrupt(
        self, mock_get_logger, mock_configure_logger, mock_mip_table
    ):
        """Test main_table_editor handles KeyboardInterrupt."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_mip_table.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.main_table_editor([
            '/path/to/tables',
            'add',
            '-T', 'Foo'
        ])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.deprecated.mip_table_editor.command_line.ControlledVocabulary')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    def test_main_table_editor_configures_logger_correctly(
        self, mock_configure_logger, mock_cv
    ):
        """Test main_table_editor configures logger with correct parameters."""
        # Execute
        command_line.main_table_editor([
            '/path/to/tables',
            'view',
            '-d', 'experiment_id',
            '-l', 'test_log',
            '-v',
            '-a'
        ])

        # Verify logger was configured with correct arguments
        mock_configure_logger.assert_called_once_with(
            'test_log',
            logging.DEBUG,
            True
        )

    @patch('cdds.deprecated.mip_table_editor.command_line.MipTableVariable')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    def test_main_table_editor_configures_logger_default_values(
        self, mock_configure_logger, mock_mip_var
    ):
        """Test main_table_editor configures logger with default values."""
        # Execute
        command_line.main_table_editor([
            '/path/to/tables',
            'view',
            '-T', 'Amon',
            '-V', 'tas'
        ])

        # Verify logger was configured with defaults
        mock_configure_logger.assert_called_once_with(
            'mip_table_editor',
            logging.INFO,
            False
        )

    @patch('cdds.deprecated.mip_table_editor.command_line.ControlledVocabulary')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    def test_main_table_editor_without_arguments(
        self, mock_configure_logger, mock_cv
    ):
        """Test main_table_editor with no arguments uses sys.argv."""
        # Execute with None to trigger sys.argv parsing
        with patch('sys.argv', ['mip_table_editor', '/path/to/tables', 'view', '-d', 'experiment_id']):
            exit_code = command_line.main_table_editor(None)

        # Verify
        assert exit_code == 0
        mock_cv.assert_called_once()

    @patch('cdds.deprecated.mip_table_editor.command_line.ControlledVocabulary')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    def test_main_table_editor_passes_arguments_to_cv(
        self, mock_configure_logger, mock_cv
    ):
        """Test main_table_editor passes parsed arguments to ControlledVocabulary."""
        # Execute
        command_line.main_table_editor([
            '/path/to/tables',
            'add',
            '-d', 'experiment_id',
            '-n', 'test-exp'
        ])

        # Verify ControlledVocabulary was called with parsed arguments
        mock_cv.assert_called_once()
        call_args = mock_cv.call_args[0][0]
        assert call_args.path == '/path/to/tables'
        assert call_args.action == 'add'
        assert call_args.domain == 'experiment_id'
        assert call_args.name == 'test-exp'

    @patch('cdds.deprecated.mip_table_editor.command_line.MipTableVariable')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    def test_main_table_editor_passes_arguments_to_mip_variable(
        self, mock_configure_logger, mock_mip_var
    ):
        """Test main_table_editor passes parsed arguments to MipTableVariable."""
        # Execute
        command_line.main_table_editor([
            '/path/to/tables',
            'clone',
            '-T', 'Amon',
            '-V', 'tas'
        ])

        # Verify MipTableVariable was called with parsed arguments
        mock_mip_var.assert_called_once()
        call_args = mock_mip_var.call_args[0][0]
        assert call_args.path == '/path/to/tables'
        assert call_args.action == 'clone'
        assert call_args.table == 'Amon'
        assert call_args.variable == 'tas'

    @patch('cdds.deprecated.mip_table_editor.command_line.MipTable')
    @patch('cdds.deprecated.mip_table_editor.command_line.configure_logger')
    def test_main_table_editor_passes_arguments_to_mip_table(
        self, mock_configure_logger, mock_mip_table
    ):
        """Test main_table_editor passes parsed arguments to MipTable."""
        # Execute
        command_line.main_table_editor([
            '/path/to/tables',
            'modify',
            '-T', 'Foo'
        ])

        # Verify MipTable was called with parsed arguments
        mock_mip_table.assert_called_once()
        call_args = mock_mip_table.call_args[0][0]
        assert call_args.path == '/path/to/tables'
        assert call_args.action == 'modify'
        assert call_args.table == 'Foo'
