# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.command_line module.
"""
import argparse
import logging
from unittest.mock import MagicMock, Mock, patch

import pytest

from cdds.archive.command_line import (
    CDDS_STORE_LOG_NAME,
    CDDS_STORE_SPICE_LOG_NAME,
    COMPONENT,
    main_publish,
    main_store,
    main_store_spice,
    parse_args_store,
)


class TestParseArgsStore:
    """Tests for parse_args_store function."""

    def test_parse_args_store_minimal_arguments(self):
        """Test parse_args_store with only required argument."""
        args = parse_args_store(['/path/to/request.yaml'], CDDS_STORE_LOG_NAME)

        assert args.request == '/path/to/request.yaml'
        assert args.log_name == CDDS_STORE_LOG_NAME
        assert args.mip_approved_variables_path == ''
        assert args.stream is None

    def test_parse_args_store_with_mip_approved_variables_path(self):
        """Test parse_args_store with mip_approved_variables_path argument."""
        args = parse_args_store(
            ['/path/to/request.yaml', '-m', '/path/to/variables.txt'],
            CDDS_STORE_LOG_NAME
        )

        assert args.request == '/path/to/request.yaml'
        assert args.mip_approved_variables_path == '/path/to/variables.txt'

    def test_parse_args_store_with_mip_approved_variables_path_long_form(self):
        """Test parse_args_store with --mip_approved_variables_path long form."""
        args = parse_args_store(
            ['/path/to/request.yaml', '--mip_approved_variables_path', '/path/to/vars.txt'],
            CDDS_STORE_LOG_NAME
        )

        assert args.request == '/path/to/request.yaml'
        assert args.mip_approved_variables_path == '/path/to/vars.txt'

    def test_parse_args_store_with_stream(self):
        """Test parse_args_store with stream argument."""
        args = parse_args_store(
            ['/path/to/request.yaml', '--stream', 'stream1'],
            CDDS_STORE_LOG_NAME
        )

        assert args.request == '/path/to/request.yaml'
        assert args.stream == 'stream1'

    def test_parse_args_store_with_custom_log_name(self):
        """Test parse_args_store with custom log name."""
        args = parse_args_store(
            ['/path/to/request.yaml', '-l', 'custom_log.log'],
            CDDS_STORE_LOG_NAME
        )

        assert args.request == '/path/to/request.yaml'
        assert args.log_name == 'custom_log.log'

    def test_parse_args_store_with_custom_log_name_long_form(self):
        """Test parse_args_store with --log_name long form."""
        args = parse_args_store(
            ['/path/to/request.yaml', '--log_name', 'custom.log'],
            CDDS_STORE_LOG_NAME
        )

        assert args.request == '/path/to/request.yaml'
        assert args.log_name == 'custom.log'

    def test_parse_args_store_with_all_arguments(self):
        """Test parse_args_store with all arguments specified."""
        args = parse_args_store(
            [
                '/path/to/request.yaml',
                '-m', '/path/to/variables.txt',
                '--stream', 'stream1',
                '-l', 'my_log.log'
            ],
            CDDS_STORE_LOG_NAME
        )

        assert args.request == '/path/to/request.yaml'
        assert args.mip_approved_variables_path == '/path/to/variables.txt'
        assert args.stream == 'stream1'
        assert args.log_name == 'my_log.log'

    def test_parse_args_store_uses_default_log_name(self):
        """Test that parse_args_store uses the provided default log name."""
        custom_default = 'custom_default_log'
        args = parse_args_store(['/path/to/request.yaml'], custom_default)

        assert args.log_name == custom_default

    def test_parse_args_store_returns_namespace(self):
        """Test that parse_args_store returns an argparse.Namespace."""
        args = parse_args_store(['/path/to/request.yaml'], CDDS_STORE_LOG_NAME)

        assert isinstance(args, argparse.Namespace)

    def test_parse_args_store_empty_mip_path_by_default(self):
        """Test that mip_approved_variables_path defaults to empty string."""
        args = parse_args_store(['/path/to/request.yaml'], CDDS_STORE_LOG_NAME)

        assert args.mip_approved_variables_path == ''
        assert isinstance(args.mip_approved_variables_path, str)

    def test_parse_args_store_with_empty_string_log_name(self):
        """Test parse_args_store with empty string log name."""
        args = parse_args_store(
            ['/path/to/request.yaml', '-l', ''],
            CDDS_STORE_LOG_NAME
        )

        assert args.log_name == ''


class TestMainStore:
    """Tests for main_store function."""

    def test_main_store_success_no_critical_issues(self):
        """Test main_store returns 0 when there are no critical issues."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=0):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            exit_code = main_store(['/path/to/request.yaml'])

            assert exit_code == 0

    def test_main_store_critical_issues_exit_code_1(self):
        """Test main_store returns 1 when there are critical issues."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=3):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            exit_code = main_store(['/path/to/request.yaml'])

            assert exit_code == 1

    def test_main_store_exception_exit_code_2(self):
        """Test main_store returns 2 when an exception is raised."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', side_effect=RuntimeError('Test error')):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            exit_code = main_store(['/path/to/request.yaml'])

            assert exit_code == 2

    def test_main_store_calls_parse_args_store(self):
        """Test main_store calls parse_args_store with correct arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=0):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            arguments = ['/path/to/request.yaml']
            main_store(arguments)

            mock_parse.assert_called_once_with(arguments, CDDS_STORE_LOG_NAME)

    def test_main_store_calls_read_request(self):
        """Test main_store calls read_request with correct path."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request) as mock_read, \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=0):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            main_store(['/path/to/request.yaml'])

            mock_read.assert_called_once_with('/path/to/request.yaml')

    def test_main_store_calls_update_log_dir(self):
        """Test main_store calls update_log_dir with correct arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path') as mock_update, \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=0):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            main_store(['/path/to/request.yaml'])

            mock_update.assert_called_once_with('test.log', mock_request, COMPONENT)

    def test_main_store_calls_configure_logger(self):
        """Test main_store calls configure_logger with correct arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'DEBUG'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/updated/log/path'), \
             patch('cdds.archive.command_line.configure_logger') as mock_config, \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=0):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = 'stream1'
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            main_store(['/path/to/request.yaml'])

            mock_config.assert_called_once_with('/updated/log/path', 'DEBUG', False, stream='stream1')

    def test_main_store_calls_store_mip_output_data(self):
        """Test main_store calls store_mip_output_data with correct arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=0) as mock_store:

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = 'stream2'
            mock_args.mip_approved_variables_path = '/path/to/vars.txt'
            mock_parse.return_value = mock_args

            main_store(['/path/to/request.yaml'])

            mock_store.assert_called_once_with(mock_request, 'stream2', '/path/to/vars.txt')

    def test_main_store_logs_version(self):
        """Test main_store logs the CDDS version."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=0), \
             patch('cdds.archive.command_line.__version__', '1.2.3'), \
             patch('cdds.archive.command_line.logging.getLogger') as mock_get_logger:

            mock_logger = Mock()
            mock_get_logger.return_value = mock_logger

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            main_store(['/path/to/request.yaml'])

            mock_logger.info.assert_called_with('Using CDDS Transfer version 1.2.3')

    def test_main_store_logs_exception(self):
        """Test main_store logs exceptions at critical level."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', side_effect=ValueError('Test error')), \
             patch('cdds.archive.command_line.logging.getLogger') as mock_get_logger:

            mock_logger = Mock()
            mock_get_logger.return_value = mock_logger

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            main_store(['/path/to/request.yaml'])

            # Check that critical was called with the exception
            assert mock_logger.critical.call_count == 1
            call_args = mock_logger.critical.call_args
            assert isinstance(call_args[0][0], ValueError)

    def test_main_store_with_none_arguments(self):
        """Test main_store with None arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.store_mip_output_data', return_value=0):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_args.mip_approved_variables_path = ''
            mock_parse.return_value = mock_args

            exit_code = main_store(None)

            mock_parse.assert_called_once_with(None, CDDS_STORE_LOG_NAME)
            assert exit_code == 0


class TestMainStoreSpice:
    """Tests for main_store_spice function."""

    def test_main_store_spice_success(self):
        """Test main_store_spice returns 0 on success."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job'):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            exit_code = main_store_spice(['/path/to/request.yaml'])

            assert exit_code == 0

    def test_main_store_spice_exception_exit_code_1(self):
        """Test main_store_spice returns 1 when an exception is raised."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job', side_effect=RuntimeError('Test error')):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            exit_code = main_store_spice(['/path/to/request.yaml'])

            assert exit_code == 1

    def test_main_store_spice_calls_parse_args_store(self):
        """Test main_store_spice calls parse_args_store with correct arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job'):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            arguments = ['/path/to/request.yaml']
            main_store_spice(arguments)

            mock_parse.assert_called_once_with(arguments, CDDS_STORE_SPICE_LOG_NAME)

    def test_main_store_spice_calls_read_request(self):
        """Test main_store_spice calls read_request with correct path."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request) as mock_read, \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job'):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            main_store_spice(['/path/to/request.yaml'])

            mock_read.assert_called_once_with('/path/to/request.yaml')

    def test_main_store_spice_calls_update_log_dir(self):
        """Test main_store_spice calls update_log_dir with correct arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path') as mock_update, \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job'):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            main_store_spice(['/path/to/request.yaml'])

            mock_update.assert_called_once_with('test.log', mock_request, COMPONENT)

    def test_main_store_spice_calls_configure_logger(self):
        """Test main_store_spice calls configure_logger with correct arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'WARNING'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/updated/log/path'), \
             patch('cdds.archive.command_line.configure_logger') as mock_config, \
             patch('cdds.archive.command_line.run_store_spice_job'):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = 'stream1'
            mock_parse.return_value = mock_args

            main_store_spice(['/path/to/request.yaml'])

            mock_config.assert_called_once_with('/updated/log/path', 'WARNING', False, stream='stream1')

    def test_main_store_spice_calls_run_store_spice_job(self):
        """Test main_store_spice calls run_store_spice_job with correct arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job') as mock_run:

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            main_store_spice(['/path/to/request.yaml'])

            mock_run.assert_called_once_with(mock_request)

    def test_main_store_spice_logs_version(self):
        """Test main_store_spice logs the CDDS version."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job'), \
             patch('cdds.archive.command_line.__version__', '2.3.4'), \
             patch('cdds.archive.command_line.logging.getLogger') as mock_get_logger:

            mock_logger = Mock()
            mock_get_logger.return_value = mock_logger

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            main_store_spice(['/path/to/request.yaml'])

            mock_logger.info.assert_called_with('Using CDDS Transfer version 2.3.4')

    def test_main_store_spice_logs_exception(self):
        """Test main_store_spice logs exceptions at critical level."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job', side_effect=IOError('IO error')), \
             patch('cdds.archive.command_line.logging.getLogger') as mock_get_logger:

            mock_logger = Mock()
            mock_get_logger.return_value = mock_logger

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            main_store_spice(['/path/to/request.yaml'])

            # Check that critical was called with the exception
            assert mock_logger.critical.call_count == 1
            call_args = mock_logger.critical.call_args
            assert isinstance(call_args[0][0], IOError)

    def test_main_store_spice_with_none_arguments(self):
        """Test main_store_spice with None arguments."""
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        with patch('cdds.archive.command_line.parse_args_store') as mock_parse, \
             patch('cdds.archive.command_line.read_request', return_value=mock_request), \
             patch('cdds.archive.command_line.update_log_dir', return_value='/log/path'), \
             patch('cdds.archive.command_line.configure_logger'), \
             patch('cdds.archive.command_line.run_store_spice_job'):

            mock_args = Mock()
            mock_args.request = '/path/to/request.yaml'
            mock_args.log_name = 'test.log'
            mock_args.stream = None
            mock_parse.return_value = mock_args

            exit_code = main_store_spice(None)

            mock_parse.assert_called_once_with(None, CDDS_STORE_SPICE_LOG_NAME)
            assert exit_code == 0


class TestMainPublish:
    """Tests for main_publish function."""

    def test_main_publish_raises_not_implemented_error(self):
        """Test main_publish raises NotImplementedError."""
        with pytest.raises(NotImplementedError):
            main_publish()

    def test_main_publish_raises_not_implemented_error_with_arguments(self):
        """Test main_publish raises NotImplementedError even with arguments."""
        with pytest.raises(NotImplementedError):
            main_publish(['/path/to/request.yaml'])

    def test_main_publish_raises_not_implemented_error_with_none(self):
        """Test main_publish raises NotImplementedError with None arguments."""
        with pytest.raises(NotImplementedError):
            main_publish(None)
