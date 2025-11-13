# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.validate.command_line module.
"""
import pytest
from unittest.mock import Mock, patch
from argparse import Namespace
from cdds.validate import command_line


class TestParseRequestValidationsArguments:
    """Tests for parse_request_validations_arguments function."""

    def test_parse_request_validations_arguments_with_required_argument_only(self):
        """Test parse_request_validations_arguments with only the required request argument."""
        args = command_line.parse_request_validations_arguments(['/path/to/request.conf'])
        assert args.request == '/path/to/request.conf'

    def test_parse_request_validations_arguments_with_different_path(self):
        """Test parse_request_validations_arguments with a different path."""
        args = command_line.parse_request_validations_arguments(['/another/path/config.json'])
        assert args.request == '/another/path/config.json'

    def test_parse_request_validations_arguments_returns_namespace(self):
        """Test that parse_request_validations_arguments returns a Namespace object."""
        args = command_line.parse_request_validations_arguments(['/path/to/request.conf'])
        assert isinstance(args, Namespace)

    def test_parse_request_validations_arguments_with_none_uses_sys_argv(self):
        """Test parse_request_validations_arguments with None argument uses sys.argv."""
        with patch('sys.argv', ['prog', '/test/path.conf']):
            args = command_line.parse_request_validations_arguments(None)
            assert args.request == '/test/path.conf'

    def test_parse_request_validations_arguments_empty_list_raises_error(self):
        """Test parse_request_validations_arguments with empty list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_request_validations_arguments([])

    def test_parse_request_validations_arguments_with_relative_path(self):
        """Test parse_request_validations_arguments accepts relative paths."""
        args = command_line.parse_request_validations_arguments(['./config.conf'])
        assert args.request == './config.conf'

    def test_parse_request_validations_arguments_with_special_characters_in_path(self):
        """Test parse_request_validations_arguments with special characters in path."""
        args = command_line.parse_request_validations_arguments(['/path/to/config-file_v1.2.conf'])
        assert args.request == '/path/to/config-file_v1.2.conf'


class TestRunRequestValidations:
    """Tests for run_request_validations function."""

    @patch('cdds.validate.command_line.do_request_validations')
    @patch('cdds.validate.command_line.configure_logger')
    def test_run_request_validations_success(
        self, mock_configure_logger, mock_do_request_validations
    ):
        """Test run_request_validations returns 0 on success."""
        # Setup mocks - do_request_validations doesn't raise an exception

        # Execute
        exit_code = command_line.run_request_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 0
        mock_do_request_validations.assert_called_once_with('/path/to/request.conf')
        mock_configure_logger.assert_called_once_with(
            command_line.CDDS_REQUEST_VALIDATE_LOG,
            pytest.approx(20),  # logging.INFO = 20
            False,
            show_stacktrace=False
        )

    @patch('cdds.validate.command_line.do_request_validations')
    @patch('cdds.validate.command_line.configure_logger')
    @patch('cdds.validate.command_line.logging.getLogger')
    def test_run_request_validations_with_exception_returns_1(
        self, mock_get_logger, mock_configure_logger, mock_do_request_validations
    ):
        """Test run_request_validations returns 1 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_do_request_validations.side_effect = RuntimeError("Test error")

        # Execute
        exit_code = command_line.run_request_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.validate.command_line.do_request_validations')
    @patch('cdds.validate.command_line.configure_logger')
    @patch('cdds.validate.command_line.logging.getLogger')
    def test_run_request_validations_with_keyboard_interrupt_returns_1(
        self, mock_get_logger, mock_configure_logger, mock_do_request_validations
    ):
        """Test run_request_validations returns 1 when KeyboardInterrupt occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_do_request_validations.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.run_request_validations(['/path/to/request.conf'])

        # Verify - KeyboardInterrupt is a BaseException so should be caught
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.validate.command_line.do_request_validations')
    @patch('cdds.validate.command_line.configure_logger')
    @patch('cdds.validate.command_line.logging.getLogger')
    def test_run_request_validations_with_value_error_returns_1(
        self, mock_get_logger, mock_configure_logger, mock_do_request_validations
    ):
        """Test run_request_validations returns 1 when ValueError is raised."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_do_request_validations.side_effect = ValueError("Invalid request")

        # Execute
        exit_code = command_line.run_request_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.validate.command_line.do_request_validations')
    @patch('cdds.validate.command_line.configure_logger')
    def test_run_request_validations_with_none_arguments(
        self, mock_configure_logger, mock_do_request_validations
    ):
        """Test run_request_validations with None arguments uses sys.argv."""
        with patch('sys.argv', ['prog', '/test/path.conf']):
            # Execute
            exit_code = command_line.run_request_validations(None)

            # Verify
            assert exit_code == 0
            mock_do_request_validations.assert_called_once_with('/test/path.conf')

    @patch('cdds.validate.command_line.do_request_validations')
    @patch('cdds.validate.command_line.configure_logger')
    @patch('cdds.validate.command_line.logging.getLogger')
    def test_run_request_validations_exception_info_with_print_stack_trace(
        self, mock_get_logger, mock_configure_logger, mock_do_request_validations
    ):
        """Test run_request_validations passes PRINT_STACK_TRACE to logger.exception."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        test_exception = RuntimeError("Test error")
        mock_do_request_validations.side_effect = test_exception

        # Execute
        exit_code = command_line.run_request_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        # Check that logger.exception was called with the exception and exc_info parameter
        mock_logger.exception.assert_called_once_with(
            test_exception,
            exc_info=command_line.PRINT_STACK_TRACE
        )

    @patch('cdds.validate.command_line.do_request_validations')
    @patch('cdds.validate.command_line.configure_logger')
    def test_run_request_validations_calls_configure_logger_with_correct_log_name(
        self, mock_configure_logger, mock_do_request_validations
    ):
        """Test run_request_validations calls configure_logger with CDDS_REQUEST_VALIDATE_LOG."""
        # Execute
        command_line.run_request_validations(['/path/to/request.conf'])

        # Verify the log name matches the constant
        assert mock_configure_logger.call_args[0][0] == 'cdds_request_validations'


class TestParseModelParamsArguments:
    """Tests for parse_model_params_arguments function."""

    def test_parse_model_params_arguments_with_required_argument_only(self):
        """Test parse_model_params_arguments with only the required request argument."""
        args = command_line.parse_model_params_arguments(['/path/to/request.conf'])
        assert args.request == '/path/to/request.conf'

    def test_parse_model_params_arguments_with_different_path(self):
        """Test parse_model_params_arguments with a different path."""
        args = command_line.parse_model_params_arguments(['/another/path/config.json'])
        assert args.request == '/another/path/config.json'

    def test_parse_model_params_arguments_returns_namespace(self):
        """Test that parse_model_params_arguments returns a Namespace object."""
        args = command_line.parse_model_params_arguments(['/path/to/request.conf'])
        assert isinstance(args, Namespace)

    def test_parse_model_params_arguments_with_none_uses_sys_argv(self):
        """Test parse_model_params_arguments with None argument uses sys.argv."""
        with patch('sys.argv', ['prog', '/test/path.conf']):
            args = command_line.parse_model_params_arguments(None)
            assert args.request == '/test/path.conf'

    def test_parse_model_params_arguments_empty_list_raises_error(self):
        """Test parse_model_params_arguments with empty list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_model_params_arguments([])

    def test_parse_model_params_arguments_with_relative_path(self):
        """Test parse_model_params_arguments accepts relative paths."""
        args = command_line.parse_model_params_arguments(['./config.conf'])
        assert args.request == './config.conf'

    def test_parse_model_params_arguments_with_special_characters_in_path(self):
        """Test parse_model_params_arguments with special characters in path."""
        args = command_line.parse_model_params_arguments(['/path/to/config-file_v1.2.conf'])
        assert args.request == '/path/to/config-file_v1.2.conf'


class TestRunModelParamsValidations:
    """Tests for run_model_params_validations function."""

    @patch('cdds.validate.command_line.do_model_params_validations')
    @patch('cdds.validate.command_line.configure_logger')
    def test_run_model_params_validations_success_returns_0(
        self, mock_configure_logger, mock_do_model_params_validations
    ):
        """Test run_model_params_validations returns 0 when validation succeeds."""
        # Setup mocks - do_model_params_validations returns True
        mock_do_model_params_validations.return_value = True

        # Execute
        exit_code = command_line.run_model_params_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 0
        mock_do_model_params_validations.assert_called_once_with('/path/to/request.conf')
        mock_configure_logger.assert_called_once_with(
            command_line.CDDS_MODEL_PARAMS_VALIDATE_LOG,
            pytest.approx(20),  # logging.INFO = 20
            False,
            show_stacktrace=False
        )

    @patch('cdds.validate.command_line.do_model_params_validations')
    @patch('cdds.validate.command_line.configure_logger')
    def test_run_model_params_validations_failure_returns_1(
        self, mock_configure_logger, mock_do_model_params_validations
    ):
        """Test run_model_params_validations returns 1 when validation fails."""
        # Setup mocks - do_model_params_validations returns False
        mock_do_model_params_validations.return_value = False

        # Execute
        exit_code = command_line.run_model_params_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_do_model_params_validations.assert_called_once_with('/path/to/request.conf')

    @patch('cdds.validate.command_line.do_model_params_validations')
    @patch('cdds.validate.command_line.configure_logger')
    @patch('cdds.validate.command_line.logging.getLogger')
    def test_run_model_params_validations_with_exception_returns_1(
        self, mock_get_logger, mock_configure_logger, mock_do_model_params_validations
    ):
        """Test run_model_params_validations returns 1 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_do_model_params_validations.side_effect = RuntimeError("Test error")

        # Execute
        exit_code = command_line.run_model_params_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.validate.command_line.do_model_params_validations')
    @patch('cdds.validate.command_line.configure_logger')
    @patch('cdds.validate.command_line.logging.getLogger')
    def test_run_model_params_validations_with_keyboard_interrupt_returns_1(
        self, mock_get_logger, mock_configure_logger, mock_do_model_params_validations
    ):
        """Test run_model_params_validations returns 1 when KeyboardInterrupt occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_do_model_params_validations.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.run_model_params_validations(['/path/to/request.conf'])

        # Verify - KeyboardInterrupt is a BaseException so should be caught
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.validate.command_line.do_model_params_validations')
    @patch('cdds.validate.command_line.configure_logger')
    @patch('cdds.validate.command_line.logging.getLogger')
    def test_run_model_params_validations_with_value_error_returns_1(
        self, mock_get_logger, mock_configure_logger, mock_do_model_params_validations
    ):
        """Test run_model_params_validations returns 1 when ValueError is raised."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_do_model_params_validations.side_effect = ValueError("Invalid model params")

        # Execute
        exit_code = command_line.run_model_params_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.validate.command_line.do_model_params_validations')
    @patch('cdds.validate.command_line.configure_logger')
    def test_run_model_params_validations_with_none_arguments(
        self, mock_configure_logger, mock_do_model_params_validations
    ):
        """Test run_model_params_validations with None arguments uses sys.argv."""
        # Setup mocks
        mock_do_model_params_validations.return_value = True

        with patch('sys.argv', ['prog', '/test/path.conf']):
            # Execute
            exit_code = command_line.run_model_params_validations(None)

            # Verify
            assert exit_code == 0
            mock_do_model_params_validations.assert_called_once_with('/test/path.conf')

    @patch('cdds.validate.command_line.do_model_params_validations')
    @patch('cdds.validate.command_line.configure_logger')
    @patch('cdds.validate.command_line.logging.getLogger')
    def test_run_model_params_validations_exception_info_with_print_stack_trace(
        self, mock_get_logger, mock_configure_logger, mock_do_model_params_validations
    ):
        """Test run_model_params_validations passes PRINT_STACK_TRACE to logger.exception."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        test_exception = RuntimeError("Test error")
        mock_do_model_params_validations.side_effect = test_exception

        # Execute
        exit_code = command_line.run_model_params_validations(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        # Check that logger.exception was called with the exception and exc_info parameter
        mock_logger.exception.assert_called_once_with(
            test_exception,
            exc_info=command_line.PRINT_STACK_TRACE
        )

    @patch('cdds.validate.command_line.do_model_params_validations')
    @patch('cdds.validate.command_line.configure_logger')
    def test_run_model_params_validations_calls_configure_logger_with_correct_log_name(
        self, mock_configure_logger, mock_do_model_params_validations
    ):
        """Test run_model_params_validations calls configure_logger with CDDS_MODEL_PARAMS_VALIDATE_LOG."""
        # Setup mocks
        mock_do_model_params_validations.return_value = True

        # Execute
        command_line.run_model_params_validations(['/path/to/request.conf'])

        # Verify the log name matches the constant
        assert mock_configure_logger.call_args[0][0] == 'cdds_model_params_validations'


class TestConstants:
    """Tests for module constants."""

    def test_cdds_request_validate_log_constant(self):
        """Test CDDS_REQUEST_VALIDATE_LOG constant is set correctly."""
        assert command_line.CDDS_REQUEST_VALIDATE_LOG == 'cdds_request_validations'

    def test_cdds_model_params_validate_log_constant(self):
        """Test CDDS_MODEL_PARAMS_VALIDATE_LOG constant is set correctly."""
        assert command_line.CDDS_MODEL_PARAMS_VALIDATE_LOG == 'cdds_model_params_validations'
