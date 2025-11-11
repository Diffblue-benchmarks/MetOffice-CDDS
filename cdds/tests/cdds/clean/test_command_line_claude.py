# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.clean.command_line module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace
from cdds.clean import command_line


class TestParseArguments:
    """Tests for parse_arguments function."""

    def test_parse_arguments_with_required_argument_only(self):
        """Test parse_arguments with only the required request argument."""
        args = command_line.parse_arguments(['/path/to/request.conf'])
        assert args.request == '/path/to/request.conf'

    def test_parse_arguments_with_different_path(self):
        """Test parse_arguments with a different path."""
        args = command_line.parse_arguments(['/another/path/config.json'])
        assert args.request == '/another/path/config.json'

    def test_parse_arguments_returns_namespace(self):
        """Test that parse_arguments returns an Namespace object."""
        args = command_line.parse_arguments(['/path/to/request.conf'])
        assert isinstance(args, Namespace)

    def test_parse_arguments_with_none_uses_sys_argv(self):
        """Test parse_arguments with None argument uses sys.argv."""
        # When None is passed, argparse will use sys.argv
        # We test this by passing None and expecting it not to raise an error
        # when there are valid sys.argv values
        with patch('sys.argv', ['prog', '/test/path.conf']):
            args = command_line.parse_arguments(None)
            assert args.request == '/test/path.conf'

    def test_parse_arguments_empty_list_raises_error(self):
        """Test parse_arguments with empty list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_arguments([])

    def test_parse_arguments_with_relative_path(self):
        """Test parse_arguments accepts relative paths."""
        args = command_line.parse_arguments(['./config.conf'])
        assert args.request == './config.conf'

    def test_parse_arguments_with_special_characters_in_path(self):
        """Test parse_arguments with special characters in path."""
        args = command_line.parse_arguments(['/path/to/config-file_v1.2.conf'])
        assert args.request == '/path/to/config-file_v1.2.conf'


class TestRunCddsClean:
    """Tests for run_cdds_clean function."""

    @patch('cdds.clean.command_line.clean_workflows')
    @patch('cdds.clean.command_line.read_request')
    @patch('cdds.clean.command_line.configure_logger')
    def test_run_cdds_clean_success(
        self, mock_configure_logger, mock_read_request, mock_clean_workflows
    ):
        """Test run_cdds_clean returns 0 on success."""
        # Setup mocks
        mock_request = Mock()
        mock_read_request.return_value = mock_request

        # Execute
        exit_code = command_line.run_cdds_clean(['/path/to/request.conf'])

        # Verify
        assert exit_code == 0
        mock_read_request.assert_called_once_with('/path/to/request.conf')
        mock_configure_logger.assert_called_once_with(
            command_line.CDDS_CLEAN_LOG,
            pytest.approx(20),  # logging.INFO = 20
            False
        )
        mock_clean_workflows.assert_called_once_with(mock_request)

    @patch('cdds.clean.command_line.clean_workflows')
    @patch('cdds.clean.command_line.read_request')
    @patch('cdds.clean.command_line.configure_logger')
    @patch('cdds.clean.command_line.logging.getLogger')
    def test_run_cdds_clean_with_exception_returns_1(
        self, mock_get_logger, mock_configure_logger,
        mock_read_request, mock_clean_workflows
    ):
        """Test run_cdds_clean returns 1 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock()
        mock_read_request.return_value = mock_request
        mock_clean_workflows.side_effect = RuntimeError("Test error")

        # Execute
        exit_code = command_line.run_cdds_clean(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.clean.command_line.clean_workflows')
    @patch('cdds.clean.command_line.read_request')
    @patch('cdds.clean.command_line.configure_logger')
    @patch('cdds.clean.command_line.logging.getLogger')
    def test_run_cdds_clean_with_keyboard_interrupt_returns_1(
        self, mock_get_logger, mock_configure_logger,
        mock_read_request, mock_clean_workflows
    ):
        """Test run_cdds_clean returns 1 when KeyboardInterrupt occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock()
        mock_read_request.return_value = mock_request
        mock_clean_workflows.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.run_cdds_clean(['/path/to/request.conf'])

        # Verify - KeyboardInterrupt is a BaseException so should be caught
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.clean.command_line.clean_workflows')
    @patch('cdds.clean.command_line.read_request')
    @patch('cdds.clean.command_line.configure_logger')
    @patch('cdds.clean.command_line.logging.getLogger')
    def test_run_cdds_clean_with_value_error_returns_1(
        self, mock_get_logger, mock_configure_logger,
        mock_read_request, mock_clean_workflows
    ):
        """Test run_cdds_clean returns 1 when ValueError is raised."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock()
        mock_read_request.return_value = mock_request
        mock_clean_workflows.side_effect = ValueError("Invalid workflow")

        # Execute
        exit_code = command_line.run_cdds_clean(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.clean.command_line.clean_workflows')
    @patch('cdds.clean.command_line.read_request')
    @patch('cdds.clean.command_line.configure_logger')
    def test_run_cdds_clean_with_none_arguments(
        self, mock_configure_logger, mock_read_request, mock_clean_workflows
    ):
        """Test run_cdds_clean with None arguments uses sys.argv."""
        # Setup mocks
        mock_request = Mock()
        mock_read_request.return_value = mock_request

        # Mock sys.argv
        with patch('sys.argv', ['prog', '/test/path.conf']):
            # Execute
            exit_code = command_line.run_cdds_clean(None)

            # Verify
            assert exit_code == 0
            mock_read_request.assert_called_once_with('/test/path.conf')

    @patch('cdds.clean.command_line.clean_workflows')
    @patch('cdds.clean.command_line.read_request')
    @patch('cdds.clean.command_line.configure_logger')
    @patch('cdds.clean.command_line.logging.getLogger')
    def test_run_cdds_clean_exception_info_with_print_stack_trace(
        self, mock_get_logger, mock_configure_logger,
        mock_read_request, mock_clean_workflows
    ):
        """Test run_cdds_clean passes PRINT_STACK_TRACE to logger.exception."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock()
        mock_read_request.return_value = mock_request
        test_exception = RuntimeError("Test error")
        mock_clean_workflows.side_effect = test_exception

        # Execute
        exit_code = command_line.run_cdds_clean(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        # Check that logger.exception was called with the exception and exc_info parameter
        mock_logger.exception.assert_called_once_with(
            test_exception,
            exc_info=command_line.PRINT_STACK_TRACE
        )

    @patch('cdds.clean.command_line.clean_workflows')
    @patch('cdds.clean.command_line.read_request')
    @patch('cdds.clean.command_line.configure_logger')
    def test_run_cdds_clean_calls_configure_logger_with_correct_log_name(
        self, mock_configure_logger, mock_read_request, mock_clean_workflows
    ):
        """Test run_cdds_clean calls configure_logger with CDDS_CLEAN_LOG."""
        # Setup mocks
        mock_request = Mock()
        mock_read_request.return_value = mock_request

        # Execute
        command_line.run_cdds_clean(['/path/to/request.conf'])

        # Verify the log name matches the constant
        assert mock_configure_logger.call_args[0][0] == 'cdds_clean'

class TestConstants:
    """Tests for module constants."""

    def test_cdds_clean_log_constant(self):
        """Test CDDS_CLEAN_LOG constant is set correctly."""
        assert command_line.CDDS_CLEAN_LOG == 'cdds_clean'
