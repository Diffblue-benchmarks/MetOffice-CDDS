# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.request_file.command_line module.
"""
import pytest
from unittest.mock import Mock, patch
from argparse import Namespace, ArgumentParser
from cdds.prepare.request_file import command_line
from cdds.common.request.rose_suite.suite_info import RoseSuiteArguments


class TestReadUserArguments:
    """Tests for _read_user_arguments function."""

    def test_returns_argument_parser(self):
        """Test _read_user_arguments returns an ArgumentParser instance."""
        parser = command_line._read_user_arguments()
        assert isinstance(parser, ArgumentParser)

    def test_parser_has_required_positional_arguments(self):
        """Test parser has all required positional arguments."""
        parser = command_line._read_user_arguments()

        # Parse with all required arguments
        args = parser.parse_args([
            'u-ab123',  # suite
            'dev/branch',  # branch
            '12345',  # revision
            'package1',  # package
            'apm', 'onm'  # streams
        ])

        assert args.suite == 'u-ab123'
        assert args.branch == 'dev/branch'
        assert args.revision == 12345
        assert args.package == 'package1'
        assert args.streams == ['apm', 'onm']

    def test_parser_with_output_file_name_short_form(self):
        """Test parser accepts -f for output_file_name."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '-f', 'custom_request.cfg'
        ])

        assert args.output_file_name == 'custom_request.cfg'

    def test_parser_with_output_file_name_long_form(self):
        """Test parser accepts --output_file_name."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--output_file_name', 'my_request.cfg'
        ])

        assert args.output_file_name == 'my_request.cfg'

    def test_parser_with_output_dir_short_form(self):
        """Test parser accepts -o for output_dir."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '-o', '/path/to/output'
        ])

        assert args.output_dir == '/path/to/output'

    def test_parser_with_output_dir_long_form(self):
        """Test parser accepts --output_dir."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--output_dir', '/custom/output'
        ])

        assert args.output_dir == '/custom/output'

    def test_parser_with_start_date(self):
        """Test parser accepts --start_date."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--start_date', '2020-01-01'
        ])

        assert args.start_date == '2020-01-01'

    def test_parser_with_end_date(self):
        """Test parser accepts --end_date."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--end_date', '2021-12-31'
        ])

        assert args.end_date == '2021-12-31'

    def test_parser_with_mass_data_class(self):
        """Test parser accepts --mass_data_class with default value."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        assert args.mass_data_class == 'crum'

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--mass_data_class', 'ens'
        ])

        assert args.mass_data_class == 'ens'

    def test_parser_with_mass_ensemble_member(self):
        """Test parser accepts --mass_ensemble_member."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--mass_ensemble_member', 'r1i1p1f1'
        ])

        assert args.mass_ensemble_member == 'r1i1p1f1'

    def test_parser_with_external_plugin(self):
        """Test parser accepts --external_plugin."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--external_plugin', 'my_plugin'
        ])

        assert args.external_plugin == 'my_plugin'

    def test_parser_with_external_plugin_location(self):
        """Test parser accepts --external_plugin_location."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--external_plugin_location', '/path/to/plugin'
        ])

        assert args.external_plugin_location == '/path/to/plugin'

    def test_parser_with_root_proc_dir_short_form(self):
        """Test parser accepts -c for root_proc_dir."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '-c', '/path/to/proc'
        ])

        assert args.root_proc_dir == '/path/to/proc'

    def test_parser_with_root_proc_dir_long_form(self):
        """Test parser accepts --root_proc_dir."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--root_proc_dir', '/custom/proc'
        ])

        assert args.root_proc_dir == '/custom/proc'

    def test_parser_with_root_data_dir_short_form(self):
        """Test parser accepts -t for root_data_dir."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '-t', '/path/to/data'
        ])

        assert args.root_data_dir == '/path/to/data'

    def test_parser_with_root_data_dir_long_form(self):
        """Test parser accepts --root_data_dir."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '--root_data_dir', '/custom/data'
        ])

        assert args.root_data_dir == '/custom/data'

    def test_parser_with_multiple_streams(self):
        """Test parser accepts multiple streams."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1',
            'apm', 'apu', 'apt', 'ap4', 'onm'
        ])

        assert args.streams == ['apm', 'apu', 'apt', 'ap4', 'onm']

    def test_parser_with_single_stream(self):
        """Test parser accepts a single stream."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'inm'
        ])

        assert args.streams == ['inm']

    def test_parser_streams_restricted_to_known_streams(self):
        """Test parser only accepts streams from KNOWN_STREAMS list."""
        parser = command_line._read_user_arguments()

        # Valid stream should work
        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])
        assert args.streams == ['apm']

        # Invalid stream should fail
        with pytest.raises(SystemExit):
            parser.parse_args([
                'u-ab123', 'dev/branch', '12345', 'package1', 'invalid_stream'
            ])

    def test_parser_with_all_known_streams(self):
        """Test parser accepts all known streams."""
        parser = command_line._read_user_arguments()

        all_streams = ['apm', 'apu', 'apt', 'ap4', 'ap5', 'ap6',
                       'ap7', 'ap8', 'ap9', 'inm', 'ond', 'onm']

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1'
        ] + all_streams)

        assert args.streams == all_streams

    def test_parser_with_all_optional_arguments(self):
        """Test parser with all optional arguments combined."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm', 'onm',
            '-f', 'my_request.cfg',
            '-o', '/output/dir',
            '--start_date', '2020-01-01',
            '--end_date', '2021-12-31',
            '--mass_data_class', 'ens',
            '--mass_ensemble_member', 'r1i1p1f1',
            '--external_plugin', 'test_plugin',
            '--external_plugin_location', '/plugin/path',
            '-c', '/proc/dir',
            '-t', '/data/dir'
        ])

        assert args.suite == 'u-ab123'
        assert args.branch == 'dev/branch'
        assert args.revision == 12345
        assert args.package == 'package1'
        assert args.streams == ['apm', 'onm']
        assert args.output_file_name == 'my_request.cfg'
        assert args.output_dir == '/output/dir'
        assert args.start_date == '2020-01-01'
        assert args.end_date == '2021-12-31'
        assert args.mass_data_class == 'ens'
        assert args.mass_ensemble_member == 'r1i1p1f1'
        assert args.external_plugin == 'test_plugin'
        assert args.external_plugin_location == '/plugin/path'
        assert args.root_proc_dir == '/proc/dir'
        assert args.root_data_dir == '/data/dir'

    def test_parser_defaults(self):
        """Test parser provides correct default values."""
        parser = command_line._read_user_arguments()

        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        assert args.output_file_name == 'request.cfg'
        assert args.output_dir == '.'
        assert args.start_date is None
        assert args.end_date is None
        assert args.mass_data_class == 'crum'
        assert args.mass_ensemble_member is None
        assert args.external_plugin == ''
        assert args.external_plugin_location == ''
        assert args.root_proc_dir == ''
        assert args.root_data_dir == ''

    def test_parser_revision_must_be_integer(self):
        """Test parser requires revision to be an integer."""
        parser = command_line._read_user_arguments()

        # Valid integer should work
        args = parser.parse_args([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])
        assert args.revision == 12345
        assert isinstance(args.revision, int)

        # Non-integer should fail
        with pytest.raises(SystemExit):
            parser.parse_args([
                'u-ab123', 'dev/branch', 'not_an_int', 'package1', 'apm'
            ])

    def test_parser_missing_required_arguments_fails(self):
        """Test parser fails when required arguments are missing."""
        parser = command_line._read_user_arguments()

        # Missing suite
        with pytest.raises(SystemExit):
            parser.parse_args([])

        # Missing branch
        with pytest.raises(SystemExit):
            parser.parse_args(['u-ab123'])

        # Missing revision
        with pytest.raises(SystemExit):
            parser.parse_args(['u-ab123', 'dev/branch'])

        # Missing package
        with pytest.raises(SystemExit):
            parser.parse_args(['u-ab123', 'dev/branch', '12345'])

        # Missing streams
        with pytest.raises(SystemExit):
            parser.parse_args(['u-ab123', 'dev/branch', '12345', 'package1'])


class TestParseWriteRequestJsonArgs:
    """Tests for _parse_write_request_json_args function."""

    @patch('cdds.prepare.request_file.command_line.RoseSuiteArguments.from_user_args')
    def test_parse_with_required_arguments(self, mock_from_user_args):
        """Test _parse_write_request_json_args with required arguments."""
        mock_rose_suite_args = Mock(spec=RoseSuiteArguments)
        mock_from_user_args.return_value = mock_rose_suite_args

        arguments = [
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ]

        result = command_line._parse_write_request_json_args(arguments)

        assert result == mock_rose_suite_args
        mock_from_user_args.assert_called_once()

        # Verify the args passed to from_user_args
        call_args = mock_from_user_args.call_args[0][0]
        assert isinstance(call_args, Namespace)
        assert call_args.suite == 'u-ab123'
        assert call_args.branch == 'dev/branch'
        assert call_args.revision == 12345
        assert call_args.package == 'package1'
        assert call_args.streams == ['apm']

    @patch('cdds.prepare.request_file.command_line.RoseSuiteArguments.from_user_args')
    def test_parse_with_multiple_streams(self, mock_from_user_args):
        """Test _parse_write_request_json_args with multiple streams."""
        mock_rose_suite_args = Mock(spec=RoseSuiteArguments)
        mock_from_user_args.return_value = mock_rose_suite_args

        arguments = [
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm', 'onm', 'inm'
        ]

        result = command_line._parse_write_request_json_args(arguments)

        call_args = mock_from_user_args.call_args[0][0]
        assert call_args.streams == ['apm', 'onm', 'inm']

    @patch('cdds.prepare.request_file.command_line.RoseSuiteArguments.from_user_args')
    def test_parse_with_optional_arguments(self, mock_from_user_args):
        """Test _parse_write_request_json_args with optional arguments."""
        mock_rose_suite_args = Mock(spec=RoseSuiteArguments)
        mock_from_user_args.return_value = mock_rose_suite_args

        arguments = [
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '-f', 'custom.cfg',
            '-o', '/output',
            '--start_date', '2020-01-01',
            '--end_date', '2021-12-31',
            '--mass_data_class', 'ens',
            '--external_plugin', 'test_plugin'
        ]

        result = command_line._parse_write_request_json_args(arguments)

        call_args = mock_from_user_args.call_args[0][0]
        assert call_args.output_file_name == 'custom.cfg'
        assert call_args.output_dir == '/output'
        assert call_args.start_date == '2020-01-01'
        assert call_args.end_date == '2021-12-31'
        assert call_args.mass_data_class == 'ens'
        assert call_args.external_plugin == 'test_plugin'

    @patch('cdds.prepare.request_file.command_line.RoseSuiteArguments.from_user_args')
    def test_parse_returns_rose_suite_arguments(self, mock_from_user_args):
        """Test _parse_write_request_json_args returns RoseSuiteArguments object."""
        mock_rose_suite_args = Mock(spec=RoseSuiteArguments)
        mock_from_user_args.return_value = mock_rose_suite_args

        arguments = [
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ]

        result = command_line._parse_write_request_json_args(arguments)

        assert result == mock_rose_suite_args

    def test_parse_with_invalid_stream_raises_system_exit(self):
        """Test _parse_write_request_json_args with invalid stream raises SystemExit."""
        arguments = [
            'u-ab123', 'dev/branch', '12345', 'package1', 'invalid_stream'
        ]

        with pytest.raises(SystemExit):
            command_line._parse_write_request_json_args(arguments)

    def test_parse_with_missing_required_arguments_raises_system_exit(self):
        """Test _parse_write_request_json_args with missing arguments raises SystemExit."""
        # Missing streams
        with pytest.raises(SystemExit):
            command_line._parse_write_request_json_args([
                'u-ab123', 'dev/branch', '12345', 'package1'
            ])

        # Missing all arguments
        with pytest.raises(SystemExit):
            command_line._parse_write_request_json_args([])

    def test_parse_with_empty_list_raises_system_exit(self):
        """Test _parse_write_request_json_args with empty list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line._parse_write_request_json_args([])

    @patch('cdds.prepare.request_file.command_line.RoseSuiteArguments.from_user_args')
    def test_parse_with_all_arguments(self, mock_from_user_args):
        """Test _parse_write_request_json_args with all possible arguments."""
        mock_rose_suite_args = Mock(spec=RoseSuiteArguments)
        mock_from_user_args.return_value = mock_rose_suite_args

        arguments = [
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm', 'onm',
            '-f', 'full_request.cfg',
            '-o', '/full/output',
            '--start_date', '2020-01-01',
            '--end_date', '2021-12-31',
            '--mass_data_class', 'ens',
            '--mass_ensemble_member', 'r1i1p1f1',
            '--external_plugin', 'full_plugin',
            '--external_plugin_location', '/plugin/location',
            '-c', '/proc/path',
            '-t', '/data/path'
        ]

        result = command_line._parse_write_request_json_args(arguments)

        assert result == mock_rose_suite_args
        call_args = mock_from_user_args.call_args[0][0]
        assert call_args.suite == 'u-ab123'
        assert call_args.branch == 'dev/branch'
        assert call_args.revision == 12345
        assert call_args.package == 'package1'
        assert call_args.streams == ['apm', 'onm']


class TestMainWriteRequest:
    """Tests for main_write_request function."""

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_success_returns_zero(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request returns 0 on successful execution."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        assert exit_code == 0
        mock_configure_logger.assert_called_once_with('write_request', 'INFO', True)
        mock_write_request.assert_called_once()
        assert mock_logger.info.called

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_with_exception_returns_one(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request returns 1 when an exception occurs."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_write_request.side_effect = RuntimeError('Test error')

        exit_code = command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_logs_version(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request logs the CDDS version."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        # Verify that info was called with version
        assert any('version' in str(call).lower()
                   for call in mock_logger.info.call_args_list)

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_with_io_error_returns_one(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request returns 1 when IOError occurs."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_write_request.side_effect = IOError('File write error')

        exit_code = command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_with_keyboard_interrupt_returns_one(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request returns 1 when KeyboardInterrupt occurs."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_write_request.side_effect = KeyboardInterrupt()

        exit_code = command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_configures_logger_correctly(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request configures logger with correct parameters."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        mock_configure_logger.assert_called_once_with('write_request', 'INFO', True)

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_with_multiple_streams(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request with multiple streams."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm', 'onm', 'inm'
        ])

        assert exit_code == 0
        mock_write_request.assert_called_once()

        # Verify the arguments passed to write_request_from_rose_suite_info
        call_args = mock_write_request.call_args[0][0]
        assert isinstance(call_args, RoseSuiteArguments)

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_with_optional_arguments(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request with optional arguments."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm',
            '-f', 'custom.cfg',
            '-o', '/output',
            '--start_date', '2020-01-01',
            '--end_date', '2021-12-31'
        ])

        assert exit_code == 0
        mock_write_request.assert_called_once()

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_exception_is_logged_with_details(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request logs exception details."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        test_exception = ValueError("Invalid configuration")
        mock_write_request.side_effect = test_exception

        exit_code = command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm'
        ])

        assert exit_code == 1
        mock_logger.exception.assert_called_once()
        # Verify the actual exception was passed to logger
        call_args = mock_logger.exception.call_args
        assert call_args[0][0] == test_exception

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_with_none_arguments(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request with None arguments defaults to sys.argv."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        with patch('sys.argv', ['script.py', 'u-ab123', 'dev/branch', '12345', 'package1', 'apm']):
            exit_code = command_line.main_write_request(None)

        assert exit_code == 0
        mock_write_request.assert_called_once()

    @patch('cdds.prepare.request_file.command_line.write_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.command_line.logging.getLogger')
    @patch('cdds.prepare.request_file.command_line.configure_logger')
    def test_main_with_all_arguments(
        self, mock_configure_logger, mock_get_logger, mock_write_request
    ):
        """Test main_write_request with all possible arguments."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_write_request([
            'u-ab123', 'dev/branch', '12345', 'package1', 'apm', 'onm',
            '-f', 'full_request.cfg',
            '-o', '/full/output',
            '--start_date', '2020-01-01',
            '--end_date', '2021-12-31',
            '--mass_data_class', 'ens',
            '--mass_ensemble_member', 'r1i1p1f1',
            '--external_plugin', 'full_plugin',
            '--external_plugin_location', '/plugin/location',
            '-c', '/proc/path',
            '-t', '/data/path'
        ])

        assert exit_code == 0
        mock_write_request.assert_called_once()
        mock_configure_logger.assert_called_once_with('write_request', 'INFO', True)
