# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.configure.command_line module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace
from cdds.configure import command_line
from cdds.common.request.request import Request
from cdds.common.request.common_section import CommonSection


class TestParseArgs:
    """Tests for parse_args function."""

    def test_parse_args_with_only_required_argument(self):
        """Test parse_args with only the required request argument."""
        args = command_line.parse_args(['/path/to/request.conf'])
        assert args.request == '/path/to/request.conf'
        assert args.requested_variables_list_file is None
        assert args.output_dir is None

    def test_parse_args_with_requested_variables_list_short_form(self):
        """Test parse_args with -r short form for requested_variables_list_file."""
        args = command_line.parse_args([
            '/path/to/request.conf',
            '-r', '/path/to/variables.txt'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.requested_variables_list_file == '/path/to/variables.txt'
        assert args.output_dir is None

    def test_parse_args_with_requested_variables_list_long_form(self):
        """Test parse_args with --requested_variables_list_file long form."""
        args = command_line.parse_args([
            '/path/to/request.conf',
            '--requested_variables_list_file', '/path/to/vars_list.csv'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.requested_variables_list_file == '/path/to/vars_list.csv'
        assert args.output_dir is None

    def test_parse_args_with_output_dir_short_form(self):
        """Test parse_args with -o short form for output_dir."""
        args = command_line.parse_args([
            '/path/to/request.conf',
            '-o', '/output/directory'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.requested_variables_list_file is None
        assert args.output_dir == '/output/directory'

    def test_parse_args_with_output_dir_long_form(self):
        """Test parse_args with --output_dir long form."""
        args = command_line.parse_args([
            '/path/to/request.conf',
            '--output_dir', '/path/to/output'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.requested_variables_list_file is None
        assert args.output_dir == '/path/to/output'

    def test_parse_args_with_all_arguments(self):
        """Test parse_args with all optional arguments."""
        args = command_line.parse_args([
            '/path/to/request.conf',
            '-r', '/path/to/variables.txt',
            '-o', '/output/dir'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.requested_variables_list_file == '/path/to/variables.txt'
        assert args.output_dir == '/output/dir'

    def test_parse_args_with_all_arguments_long_form(self):
        """Test parse_args with all arguments in long form."""
        args = command_line.parse_args([
            '/path/to/request.conf',
            '--requested_variables_list_file', '/variables.list',
            '--output_dir', '/output'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.requested_variables_list_file == '/variables.list'
        assert args.output_dir == '/output'

    def test_parse_args_returns_namespace(self):
        """Test that parse_args returns a Namespace object."""
        args = command_line.parse_args(['/path/to/request.conf'])
        assert isinstance(args, Namespace)

    def test_parse_args_with_empty_list(self):
        """Test parse_args with empty argument list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_args([])

    def test_parse_args_with_none_uses_sys_argv(self):
        """Test parse_args with None argument uses sys.argv."""
        with patch('sys.argv', ['script.py', '/path/to/request.conf']):
            args = command_line.parse_args(None)
            assert args.request == '/path/to/request.conf'


class TestMain:
    """Tests for main function."""

    @patch('cdds.configure.command_line.produce_user_config_files')
    @patch('cdds.configure.command_line.logging.getLogger')
    @patch('cdds.configure.command_line.configure_logger')
    @patch('cdds.configure.command_line.update_log_dir')
    @patch('cdds.configure.command_line.read_request')
    def test_main_success_returns_zero(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_get_logger, mock_produce_config
    ):
        """Test main returns 0 on successful execution."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'test_log_name'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        exit_code = command_line.main(['/path/to/request.conf'])

        # Verify
        assert exit_code == 0
        mock_read_request.assert_called_once_with('/path/to/request.conf')
        mock_update_log_dir.assert_called_once_with(
            'produce_user_config_files',
            mock_request,
            'configure'
        )
        mock_configure_logger.assert_called_once_with(
            'test_log_name',
            'INFO',
            False
        )
        mock_produce_config.assert_called_once()

    @patch('cdds.configure.command_line.produce_user_config_files')
    @patch('cdds.configure.command_line.logging.getLogger')
    @patch('cdds.configure.command_line.configure_logger')
    @patch('cdds.configure.command_line.update_log_dir')
    @patch('cdds.configure.command_line.read_request')
    def test_main_with_exception_returns_one(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_get_logger, mock_produce_config
    ):
        """Test main returns 1 when an exception occurs."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'DEBUG'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'error_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_produce_config.side_effect = RuntimeError("Configuration error")

        # Execute
        exit_code = command_line.main(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()
        # Verify the exception was logged with exc_info
        call_args = mock_logger.critical.call_args
        assert call_args[1]['exc_info'] == 1

    @patch('cdds.configure.command_line.produce_user_config_files')
    @patch('cdds.configure.command_line.logging.getLogger')
    @patch('cdds.configure.command_line.configure_logger')
    @patch('cdds.configure.command_line.update_log_dir')
    @patch('cdds.configure.command_line.read_request')
    def test_main_with_keyboard_interrupt_returns_one(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_get_logger, mock_produce_config
    ):
        """Test main handles KeyboardInterrupt (BaseException) and returns 1."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_produce_config.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.main(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.configure.command_line.produce_user_config_files')
    @patch('cdds.configure.command_line.logging.getLogger')
    @patch('cdds.configure.command_line.configure_logger')
    @patch('cdds.configure.command_line.update_log_dir')
    @patch('cdds.configure.command_line.read_request')
    def test_main_logs_version(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_get_logger, mock_produce_config
    ):
        """Test main logs the CDDS version."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        command_line.main(['/path/to/request.conf'])

        # Verify logger.info was called with version
        assert any('version' in str(call).lower()
                   for call in mock_logger.info.call_args_list)

    @patch('cdds.configure.command_line.produce_user_config_files')
    @patch('cdds.configure.command_line.logging.getLogger')
    @patch('cdds.configure.command_line.configure_logger')
    @patch('cdds.configure.command_line.update_log_dir')
    @patch('cdds.configure.command_line.read_request')
    def test_main_passes_arguments_to_produce_config(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_get_logger, mock_produce_config
    ):
        """Test main passes correct arguments to produce_user_config_files."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'WARNING'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute with all arguments
        command_line.main([
            '/path/to/request.conf',
            '-r', '/path/to/variables.txt',
            '-o', '/output/dir'
        ])

        # Verify produce_user_config_files was called with correct args
        mock_produce_config.assert_called_once()
        call_args = mock_produce_config.call_args
        assert call_args[0][0] == mock_request
        parsed_args = call_args[0][1]
        assert parsed_args.request == '/path/to/request.conf'
        assert parsed_args.requested_variables_list_file == '/path/to/variables.txt'
        assert parsed_args.output_dir == '/output/dir'

    @patch('cdds.configure.command_line.produce_user_config_files')
    @patch('cdds.configure.command_line.logging.getLogger')
    @patch('cdds.configure.command_line.configure_logger')
    @patch('cdds.configure.command_line.update_log_dir')
    @patch('cdds.configure.command_line.read_request')
    def test_main_with_different_log_levels(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_get_logger, mock_produce_config
    ):
        """Test main respects different log levels from request."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'ERROR'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        command_line.main(['/path/to/request.conf'])

        # Verify configure_logger was called with ERROR log level
        mock_configure_logger.assert_called_once_with('log', 'ERROR', False)

    @patch('cdds.configure.command_line.produce_user_config_files')
    @patch('cdds.configure.command_line.logging.getLogger')
    @patch('cdds.configure.command_line.configure_logger')
    @patch('cdds.configure.command_line.update_log_dir')
    @patch('cdds.configure.command_line.read_request')
    def test_main_with_value_error_exception(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_get_logger, mock_produce_config
    ):
        """Test main handles ValueError exception."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_produce_config.side_effect = ValueError("Invalid value")

        # Execute
        exit_code = command_line.main(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.configure.command_line.produce_user_config_files')
    @patch('cdds.configure.command_line.logging.getLogger')
    @patch('cdds.configure.command_line.configure_logger')
    @patch('cdds.configure.command_line.update_log_dir')
    @patch('cdds.configure.command_line.read_request')
    def test_main_with_io_error_exception(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_get_logger, mock_produce_config
    ):
        """Test main handles IOError exception."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_produce_config.side_effect = IOError("File not found")

        # Execute
        exit_code = command_line.main(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()


class TestConstants:
    """Tests for module constants."""

    def test_component_constant(self):
        """Test COMPONENT constant is set correctly."""
        assert command_line.COMPONENT == 'configure'
