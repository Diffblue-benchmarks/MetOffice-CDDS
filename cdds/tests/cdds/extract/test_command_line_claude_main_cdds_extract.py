# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.command_line.main_cdds_extract
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace

from cdds.extract.command_line import main_cdds_extract
from cdds.common.request.request import Request
from cdds.common.request.common_section import CommonSection
from cdds.common.request.conversion_section import ConversionSection


class TestMainCddsExtract:
    """Test main_cdds_extract function."""

    @patch('cdds.extract.command_line.ExtractRunner')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_success_no_streams(
        self, mock_set_language, mock_parse_args, mock_read_request,
        mock_load_plugin, mock_update_log_dir, mock_configure_logger,
        mock_extract_runner
    ):
        """Test main_cdds_extract returns 0 on successful execution without streams."""
        # Setup mocks
        mock_lang = {'key': 'value'}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.streams = None
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'default_plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'updated_log'

        mock_runner_instance = Mock()
        mock_runner_instance.run_extract.return_value = None
        mock_extract_runner.return_value = mock_runner_instance

        # Execute
        result = main_cdds_extract(['/path/to/request.cfg'])

        # Verify
        assert result == 0
        mock_set_language.assert_called_once()
        mock_parse_args.assert_called_once_with(['/path/to/request.cfg'])
        mock_read_request.assert_called_once_with('/path/to/request.cfg')
        mock_load_plugin.assert_called_once_with('default_plugin', None, None)
        mock_update_log_dir.assert_called_once_with('cdds_extract', mock_request, 'extract')
        mock_configure_logger.assert_called_once_with('updated_log', 'INFO', False)
        mock_extract_runner.assert_called_once_with(mock_args, mock_lang)
        mock_runner_instance.run_extract.assert_called_once()

    @patch('cdds.extract.command_line.ExtractRunner')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_success_with_single_stream(
        self, mock_set_language, mock_parse_args, mock_read_request,
        mock_load_plugin, mock_update_log_dir, mock_configure_logger,
        mock_extract_runner
    ):
        """Test main_cdds_extract returns 0 with a single stream specified."""
        # Setup mocks
        mock_lang = {}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.streams = ['onm']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'DEBUG'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = 'external'
        mock_request.conversion.mip_convert_external_plugin_location = '/path/to/plugin'
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'log_with_stream'

        mock_runner_instance = Mock()
        mock_runner_instance.run_extract.return_value = None
        mock_extract_runner.return_value = mock_runner_instance

        # Execute
        result = main_cdds_extract(['/path/to/request.cfg', '-s', 'onm'])

        # Verify
        assert result == 0
        mock_load_plugin.assert_called_once_with('test_plugin', 'external', '/path/to/plugin')
        # Verify log name includes stream suffix
        mock_update_log_dir.assert_called_once_with('cdds_extract_onm', mock_request, 'extract')
        mock_configure_logger.assert_called_once_with('log_with_stream', 'DEBUG', False)

    @patch('cdds.extract.command_line.ExtractRunner')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_success_with_multiple_streams(
        self, mock_set_language, mock_parse_args, mock_read_request,
        mock_load_plugin, mock_update_log_dir, mock_configure_logger,
        mock_extract_runner
    ):
        """Test main_cdds_extract returns 0 with multiple streams specified."""
        # Setup mocks
        mock_lang = {}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.streams = ['onm', 'ond', 'ap1']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'WARNING'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'multi_stream_log'

        mock_runner_instance = Mock()
        mock_runner_instance.run_extract.return_value = None
        mock_extract_runner.return_value = mock_runner_instance

        # Execute
        result = main_cdds_extract(['/path/to/request.cfg', '-s', 'onm', 'ond', 'ap1'])

        # Verify
        assert result == 0
        # Verify log name includes all streams joined with underscore
        mock_update_log_dir.assert_called_once_with('cdds_extract_onm_ond_ap1', mock_request, 'extract')

    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.ExtractRunner')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_handles_exception_from_runner(
        self, mock_set_language, mock_parse_args, mock_read_request,
        mock_load_plugin, mock_update_log_dir, mock_configure_logger,
        mock_extract_runner, mock_get_logger
    ):
        """Test main_cdds_extract returns 1 when ExtractRunner raises exception."""
        # Setup mocks
        mock_lang = {}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.streams = None
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'ERROR'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'error_log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Make runner raise an exception
        mock_runner_instance = Mock()
        test_exception = RuntimeError("Extraction failed")
        mock_runner_instance.run_extract.side_effect = test_exception
        mock_extract_runner.return_value = mock_runner_instance

        # Execute
        result = main_cdds_extract(['/path/to/request.cfg'])

        # Verify
        assert result == 1
        mock_logger.critical.assert_called_once_with(test_exception, exc_info=1)

    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_propagates_exception_from_read_request(
        self, mock_set_language, mock_parse_args, mock_read_request
    ):
        """Test main_cdds_extract propagates exception when read_request raises exception.

        The try-except block in main_cdds_extract only wraps the ExtractRunner
        execution, not the setup code, so exceptions from read_request should propagate.
        """
        # Setup mocks
        mock_lang = {}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/invalid/request.cfg'
        mock_args.streams = None
        mock_parse_args.return_value = mock_args

        # Make read_request raise an exception
        test_exception = FileNotFoundError("Request file not found")
        mock_read_request.side_effect = test_exception

        # Execute and verify exception is raised
        with pytest.raises(FileNotFoundError, match="Request file not found"):
            main_cdds_extract(['/invalid/request.cfg'])

    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.ExtractRunner')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_handles_keyboard_interrupt(
        self, mock_set_language, mock_parse_args, mock_read_request,
        mock_load_plugin, mock_update_log_dir, mock_configure_logger,
        mock_extract_runner, mock_get_logger
    ):
        """Test main_cdds_extract returns 1 when KeyboardInterrupt occurs."""
        # Setup mocks
        mock_lang = {}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.streams = ['stream1']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'interrupt_log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Make runner raise KeyboardInterrupt
        mock_runner_instance = Mock()
        interrupt_exception = KeyboardInterrupt()
        mock_runner_instance.run_extract.side_effect = interrupt_exception
        mock_extract_runner.return_value = mock_runner_instance

        # Execute
        result = main_cdds_extract(['/path/to/request.cfg', '-s', 'stream1'])

        # Verify
        assert result == 1
        mock_logger.critical.assert_called_once_with(interrupt_exception, exc_info=1)

    @patch('cdds.extract.command_line.ExtractRunner')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_with_no_arguments(
        self, mock_set_language, mock_parse_args, mock_read_request,
        mock_load_plugin, mock_update_log_dir, mock_configure_logger,
        mock_extract_runner
    ):
        """Test main_cdds_extract can be called with None arguments."""
        # Setup mocks
        mock_lang = {}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/default/request.cfg'
        mock_args.streams = None
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'log'

        mock_runner_instance = Mock()
        mock_runner_instance.run_extract.return_value = None
        mock_extract_runner.return_value = mock_runner_instance

        # Execute with None
        result = main_cdds_extract(None)

        # Verify
        assert result == 0
        mock_parse_args.assert_called_once_with(None)

    @patch('cdds.extract.command_line.ExtractRunner')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_passes_correct_args_to_runner(
        self, mock_set_language, mock_parse_args, mock_read_request,
        mock_load_plugin, mock_update_log_dir, mock_configure_logger,
        mock_extract_runner
    ):
        """Test that ExtractRunner is initialized with correct args and language."""
        # Setup mocks
        mock_lang = {'message': 'test'}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.streams = ['test_stream']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'log'

        mock_runner_instance = Mock()
        mock_extract_runner.return_value = mock_runner_instance

        # Execute
        result = main_cdds_extract(['/path/to/request.cfg', '-s', 'test_stream'])

        # Verify runner was created with exact args and lang
        mock_extract_runner.assert_called_once()
        call_args = mock_extract_runner.call_args[0]
        assert call_args[0] is mock_args
        assert call_args[1] is mock_lang

    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.ExtractRunner')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_cdds_extract_command_line')
    @patch('cdds.extract.command_line.set_language')
    def test_main_cdds_extract_handles_system_exit(
        self, mock_set_language, mock_parse_args, mock_read_request,
        mock_load_plugin, mock_update_log_dir, mock_configure_logger,
        mock_extract_runner, mock_get_logger
    ):
        """Test main_cdds_extract returns 1 when SystemExit is raised."""
        # Setup mocks
        mock_lang = {}
        mock_set_language.return_value = mock_lang

        mock_args = Mock()
        mock_args.request = '/path/to/request.cfg'
        mock_args.streams = None
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Make runner raise SystemExit
        mock_runner_instance = Mock()
        exit_exception = SystemExit(2)
        mock_runner_instance.run_extract.side_effect = exit_exception
        mock_extract_runner.return_value = mock_runner_instance

        # Execute
        result = main_cdds_extract(['/path/to/request.cfg'])

        # Verify
        assert result == 1
        mock_logger.critical.assert_called_once_with(exit_exception, exc_info=1)
