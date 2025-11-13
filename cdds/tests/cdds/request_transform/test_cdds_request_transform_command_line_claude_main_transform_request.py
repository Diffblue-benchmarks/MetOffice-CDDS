# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.request_transform.command_line.main_transform_request function.
"""
import pytest
from unittest.mock import Mock, patch, call
from argparse import Namespace
from cdds.request_transform import command_line


class TestMainTransformRequest:
    """Tests for main_transform_request function."""

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    def test_main_transform_request_success(
        self, mock_parse_arguments, mock_configure_logger, mock_transform_request
    ):
        """Test main_transform_request returns 0 on success."""
        # Setup mocks
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args

        # Execute
        exit_code = command_line.main_transform_request()

        # Verify
        assert exit_code == 0
        mock_parse_arguments.assert_called_once()
        mock_configure_logger.assert_called_once_with(
            'transform_request',
            'INFO',
            True
        )
        mock_transform_request.assert_called_once_with(
            '/path/to/input.json',
            '/path/to/output.cfg'
        )

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    @patch('cdds.request_transform.command_line.logging.getLogger')
    def test_main_transform_request_with_exception_returns_1(
        self, mock_get_logger, mock_parse_arguments,
        mock_configure_logger, mock_transform_request
    ):
        """Test main_transform_request returns 1 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args
        test_exception = RuntimeError("Transform failed")
        mock_transform_request.side_effect = test_exception

        # Execute
        exit_code = command_line.main_transform_request()

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once_with(test_exception)

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    @patch('cdds.request_transform.command_line.logging.getLogger')
    def test_main_transform_request_with_keyboard_interrupt_returns_1(
        self, mock_get_logger, mock_parse_arguments,
        mock_configure_logger, mock_transform_request
    ):
        """Test main_transform_request returns 1 when KeyboardInterrupt occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args
        test_exception = KeyboardInterrupt()
        mock_transform_request.side_effect = test_exception

        # Execute - KeyboardInterrupt is a BaseException so should be caught
        exit_code = command_line.main_transform_request()

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once_with(test_exception)

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    @patch('cdds.request_transform.command_line.logging.getLogger')
    def test_main_transform_request_with_value_error_returns_1(
        self, mock_get_logger, mock_parse_arguments,
        mock_configure_logger, mock_transform_request
    ):
        """Test main_transform_request returns 1 when ValueError is raised."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args
        test_exception = ValueError("Invalid input format")
        mock_transform_request.side_effect = test_exception

        # Execute
        exit_code = command_line.main_transform_request()

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once_with(test_exception)

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    def test_main_transform_request_with_different_paths(
        self, mock_parse_arguments, mock_configure_logger, mock_transform_request
    ):
        """Test main_transform_request with different file paths."""
        # Setup mocks
        mock_args = Namespace(
            input_json='/another/path/request.json',
            output_cfg='/another/path/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args

        # Execute
        exit_code = command_line.main_transform_request()

        # Verify
        assert exit_code == 0
        mock_transform_request.assert_called_once_with(
            '/another/path/request.json',
            '/another/path/output.cfg'
        )

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    @patch('cdds.request_transform.command_line.logging.getLogger')
    def test_main_transform_request_with_io_error_returns_1(
        self, mock_get_logger, mock_parse_arguments,
        mock_configure_logger, mock_transform_request
    ):
        """Test main_transform_request returns 1 when IOError occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args
        test_exception = IOError("File not found")
        mock_transform_request.side_effect = test_exception

        # Execute
        exit_code = command_line.main_transform_request()

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once_with(test_exception)

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    def test_main_transform_request_calls_configure_logger_correctly(
        self, mock_parse_arguments, mock_configure_logger, mock_transform_request
    ):
        """Test main_transform_request calls configure_logger with correct parameters."""
        # Setup mocks
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args

        # Execute
        command_line.main_transform_request()

        # Verify logger configuration
        mock_configure_logger.assert_called_once_with(
            'transform_request',
            'INFO',
            True
        )

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    @patch('cdds.request_transform.command_line.logging.getLogger')
    def test_main_transform_request_with_key_error_returns_1(
        self, mock_get_logger, mock_parse_arguments,
        mock_configure_logger, mock_transform_request
    ):
        """Test main_transform_request returns 1 when KeyError occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args
        test_exception = KeyError("missing_key")
        mock_transform_request.side_effect = test_exception

        # Execute
        exit_code = command_line.main_transform_request()

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once_with(test_exception)

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    def test_main_transform_request_parse_arguments_called_once(
        self, mock_parse_arguments, mock_configure_logger, mock_transform_request
    ):
        """Test that parse_arguments is called exactly once."""
        # Setup mocks
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args

        # Execute
        command_line.main_transform_request()

        # Verify parse_arguments is called exactly once
        mock_parse_arguments.assert_called_once_with()

    @patch('cdds.request_transform.command_line.transform_request')
    @patch('cdds.request_transform.command_line.configure_logger')
    @patch('cdds.request_transform.command_line.parse_arguments')
    @patch('cdds.request_transform.command_line.logging.getLogger')
    def test_main_transform_request_exception_logged_before_return(
        self, mock_get_logger, mock_parse_arguments,
        mock_configure_logger, mock_transform_request
    ):
        """Test that exception is logged before returning exit code."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            input_json='/path/to/input.json',
            output_cfg='/path/to/output.cfg'
        )
        mock_parse_arguments.return_value = mock_args
        test_exception = Exception("Generic error")
        mock_transform_request.side_effect = test_exception

        # Execute
        exit_code = command_line.main_transform_request()

        # Verify exception was logged
        assert exit_code == 1
        mock_logger.exception.assert_called_once()
        # Verify the exception passed to logger
        assert mock_logger.exception.call_args[0][0] == test_exception
