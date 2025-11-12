# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.pretty_print.command_line module.
"""
import csv
import logging
import os
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace
from cdds.prepare.pretty_print import command_line
from cdds.prepare.pretty_print.constants import HEADER_FIELDS


class TestParseArguments:
    """Tests for _parse_arguments function."""

    def test_parse_arguments_with_minimal_required_arguments(self):
        """Test _parse_arguments with only required arguments."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')
            args = command_line._parse_arguments([
                'variables.json',
                output_file
            ])

            assert args.variables == 'variables.json'
            assert args.output_file == os.path.abspath(output_file)
            assert args.delimiter == csv.excel_tab.delimiter
            assert args.log_name == 'create_variables_table_file'
            assert args.log_level == logging.INFO
            assert args.append_log is False

    def test_parse_arguments_with_custom_delimiter(self):
        """Test _parse_arguments with custom delimiter."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')
            args = command_line._parse_arguments([
                'variables.json',
                output_file,
                '--delimiter', ','
            ])

            assert args.variables == 'variables.json'
            assert args.output_file == os.path.abspath(output_file)
            assert args.delimiter == ','

    def test_parse_arguments_with_custom_log_name(self):
        """Test _parse_arguments with custom log name."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')
            args = command_line._parse_arguments([
                'variables.json',
                output_file,
                '--log_name', 'my_custom_log'
            ])

            assert args.log_name == 'my_custom_log'

    def test_parse_arguments_with_verbose_flag(self):
        """Test _parse_arguments with verbose flag."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')
            args = command_line._parse_arguments([
                'variables.json',
                output_file,
                '--verbose'
            ])

            assert args.log_level == logging.DEBUG

    def test_parse_arguments_with_quiet_flag(self):
        """Test _parse_arguments with quiet flag."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')
            args = command_line._parse_arguments([
                'variables.json',
                output_file,
                '--quiet'
            ])

            assert args.log_level == logging.WARNING

    def test_parse_arguments_with_append_log_flag(self):
        """Test _parse_arguments with append log flag."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')
            args = command_line._parse_arguments([
                'variables.json',
                output_file,
                '--append_log'
            ])

            assert args.append_log is True

    def test_parse_arguments_with_short_form_flags(self):
        """Test _parse_arguments with short form argument names."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')
            args = command_line._parse_arguments([
                'variables.json',
                output_file,
                '-l', 'test_log',
                '-v',
                '-a'
            ])

            assert args.log_name == 'test_log'
            assert args.log_level == logging.DEBUG
            assert args.append_log is True

    def test_parse_arguments_converts_output_file_to_absolute_path(self):
        """Test _parse_arguments converts output file to absolute path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Use relative path in temp directory
            os.chdir(tmpdir)
            args = command_line._parse_arguments([
                'variables.json',
                'output.csv'
            ])

            assert os.path.isabs(args.output_file)
            assert args.output_file == os.path.abspath('output.csv')

    def test_parse_arguments_raises_error_for_nonexistent_output_directory(self):
        """Test _parse_arguments raises error when output directory doesn't exist."""
        with pytest.raises(OSError):
            command_line._parse_arguments([
                'variables.json',
                '/nonexistent/directory/output.csv'
            ])

    def test_parse_arguments_with_multiple_delimiters(self):
        """Test _parse_arguments with different delimiter characters."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Test semicolon delimiter
            args = command_line._parse_arguments([
                'variables.json',
                output_file,
                '--delimiter', ';'
            ])
            assert args.delimiter == ';'

            # Test pipe delimiter
            args = command_line._parse_arguments([
                'variables.json',
                output_file,
                '--delimiter', '|'
            ])
            assert args.delimiter == '|'

    def test_parse_arguments_with_all_options_combined(self):
        """Test _parse_arguments with all optional arguments together."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')
            args = command_line._parse_arguments([
                'input_vars.json',
                output_file,
                '--delimiter', ',',
                '--log_name', 'full_test_log',
                '--verbose',
                '--append_log'
            ])

            assert args.variables == 'input_vars.json'
            assert args.output_file == os.path.abspath(output_file)
            assert args.delimiter == ','
            assert args.log_name == 'full_test_log'
            assert args.log_level == logging.DEBUG
            assert args.append_log is True


class TestMainPrettyPrintVariables:
    """Tests for main_pretty_print_variables function."""

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_success(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables returns 0 on success."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file
            ])

            # Verify
            assert exit_code == 0
            mock_configure_logger.assert_called_once_with(
                'create_variables_table_file',
                logging.INFO,
                False
            )
            mock_csv_printer.assert_called_once_with(
                HEADER_FIELDS,
                csv.excel_tab.delimiter
            )
            mock_printer_instance.pretty_print_to_file.assert_called_once_with(
                'variables.json',
                os.path.abspath(output_file)
            )

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_logs_version(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables logs the CDDS version."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute
            command_line.main_pretty_print_variables([
                'variables.json',
                output_file
            ])

            # Verify logger.info was called with version
            assert any('version' in str(call).lower()
                       for call in mock_logger.info.call_args_list)

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_with_custom_delimiter(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables with custom delimiter."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute with comma delimiter
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file,
                '--delimiter', ','
            ])

            # Verify
            assert exit_code == 0
            mock_csv_printer.assert_called_once_with(HEADER_FIELDS, ',')

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_with_exception(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables returns 1 when exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance
        mock_printer_instance.pretty_print_to_file.side_effect = IOError("File error")

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file
            ])

            # Verify
            assert exit_code == 1
            mock_logger.exception.assert_called_once()

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_with_runtime_error(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables handles RuntimeError."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_csv_printer.side_effect = RuntimeError("Printer initialization failed")

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file
            ])

            # Verify
            assert exit_code == 1
            mock_logger.exception.assert_called_once()

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_with_keyboard_interrupt(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables handles KeyboardInterrupt."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance
        mock_printer_instance.pretty_print_to_file.side_effect = KeyboardInterrupt()

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file
            ])

            # Verify
            assert exit_code == 1
            mock_logger.exception.assert_called_once()

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_with_verbose_logging(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables with verbose logging."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute with verbose flag
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file,
                '--verbose'
            ])

            # Verify
            assert exit_code == 0
            mock_configure_logger.assert_called_once_with(
                'create_variables_table_file',
                logging.DEBUG,
                False
            )

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_with_append_log(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables with append log flag."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute with append log flag
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file,
                '--append_log'
            ])

            # Verify
            assert exit_code == 0
            mock_configure_logger.assert_called_once_with(
                'create_variables_table_file',
                logging.INFO,
                True
            )

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_with_custom_log_name(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables with custom log name."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute with custom log name
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file,
                '--log_name', 'my_custom_log'
            ])

            # Verify
            assert exit_code == 0
            mock_configure_logger.assert_called_once_with(
                'my_custom_log',
                logging.INFO,
                False
            )

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_with_all_options(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables with all options combined."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute with all options
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file,
                '--delimiter', ',',
                '--log_name', 'full_test',
                '--verbose',
                '--append_log'
            ])

            # Verify
            assert exit_code == 0
            mock_configure_logger.assert_called_once_with(
                'full_test',
                logging.DEBUG,
                True
            )
            mock_csv_printer.assert_called_once_with(HEADER_FIELDS, ',')

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_none_arguments(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables with None arguments defaults to sys.argv."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_printer_instance = Mock()
        mock_csv_printer.return_value = mock_printer_instance

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Mock sys.argv
            with patch('sys.argv', ['script.py', 'variables.json', output_file]):
                # Execute with None arguments
                exit_code = command_line.main_pretty_print_variables(None)

                # Verify
                assert exit_code == 0
                mock_csv_printer.assert_called_once()
                mock_printer_instance.pretty_print_to_file.assert_called_once()

    @patch('cdds.prepare.pretty_print.command_line.CsvPrinter')
    @patch('cdds.prepare.pretty_print.command_line.configure_logger')
    @patch('cdds.prepare.pretty_print.command_line.logging.getLogger')
    def test_main_pretty_print_variables_exception_is_logged_with_details(
        self, mock_get_logger, mock_configure_logger, mock_csv_printer
    ):
        """Test main_pretty_print_variables logs exception details."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        test_exception = ValueError("Invalid variable format")
        mock_csv_printer.side_effect = test_exception

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, 'output.csv')

            # Execute
            exit_code = command_line.main_pretty_print_variables([
                'variables.json',
                output_file
            ])

            # Verify
            assert exit_code == 1
            mock_logger.exception.assert_called_once()
            # Verify the actual exception was passed to logger
            call_args = mock_logger.exception.call_args
            assert call_args[0][0] == test_exception
