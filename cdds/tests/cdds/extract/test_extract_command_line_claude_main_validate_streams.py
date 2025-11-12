# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.command_line.main_validate_streams
"""
import pytest
from unittest.mock import Mock, patch

from cdds.extract.command_line import main_validate_streams
from cdds.common.request.request import Request
from cdds.common.request.common_section import CommonSection
from cdds.common.request.conversion_section import ConversionSection


class TestMainValidateStreams:
    """Test main_validate_streams function."""

    @patch('cdds.extract.command_line.validate_streams')
    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_success_with_valid_stream(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger,
        mock_validate_streams
    ):
        """Test main_validate_streams returns 0 when validation succeeds."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
        mock_args.streams = ['onm']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'validate_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Mock validation result as valid
        mock_validation_result = Mock()
        mock_validation_result.valid = True
        mock_validate_streams.return_value = mock_validation_result

        # Execute
        result = main_validate_streams(['/path/to/request.json', '-s', 'onm'])

        # Verify
        assert result == 0
        mock_parse_args.assert_called_once_with(['/path/to/request.json', '-s', 'onm'])
        mock_read_request.assert_called_once_with('/path/to/request.json')
        mock_load_plugin.assert_called_once_with('plugin', None, None)
        mock_update_log_dir.assert_called_once_with('validate_onm', mock_request, 'extract')
        mock_configure_logger.assert_called_once_with('validate_log', 'INFO', False)
        mock_validate_streams.assert_called_once_with(['onm'], mock_args)

    @patch('cdds.extract.command_line.validate_streams')
    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_failure_with_invalid_stream(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger,
        mock_validate_streams
    ):
        """Test main_validate_streams returns 1 when validation fails."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
        mock_args.streams = ['onm']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'DEBUG'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'validate_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Mock validation result as invalid
        mock_validation_result = Mock()
        mock_validation_result.valid = False
        mock_validate_streams.return_value = mock_validation_result

        # Execute
        result = main_validate_streams(['/path/to/request.json', '-s', 'onm'])

        # Verify
        assert result == 1
        mock_validate_streams.assert_called_once_with(['onm'], mock_args)

    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_fails_with_no_streams(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger
    ):
        """Test main_validate_streams returns 1 when no streams are selected."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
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

        mock_update_log_dir.return_value = 'validate_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = main_validate_streams(['/path/to/request.json'])

        # Verify
        assert result == 1
        mock_logger.critical.assert_called_once_with("no streams selected")

    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_fails_with_empty_streams_list(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger
    ):
        """Test main_validate_streams returns 1 when streams list is empty."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
        mock_args.streams = []
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'validate_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = main_validate_streams(['/path/to/request.json', '-s'])

        # Verify
        assert result == 1
        mock_logger.critical.assert_called_once_with("no streams selected")

    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_fails_with_multiple_streams(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger
    ):
        """Test main_validate_streams returns 1 when multiple streams are provided."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
        mock_args.streams = ['onm', 'ond']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'validate_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = main_validate_streams(['/path/to/request.json', '-s', 'onm', 'ond'])

        # Verify
        assert result == 1
        mock_logger.critical.assert_called_once_with("can validate only one stream at the time")

    @patch('cdds.extract.command_line.validate_streams')
    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_handles_exception_from_validate_streams(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger,
        mock_validate_streams
    ):
        """Test main_validate_streams returns 1 when validate_streams raises exception."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
        mock_args.streams = ['onm']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'ERROR'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'validate_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Make validate_streams raise an exception
        test_exception = RuntimeError("Validation process failed")
        mock_validate_streams.side_effect = test_exception

        # Execute
        result = main_validate_streams(['/path/to/request.json', '-s', 'onm'])

        # Verify
        assert result == 1
        mock_logger.critical.assert_called_once_with(test_exception, exc_info=1)

    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_propagates_exception_from_read_request(
        self, mock_parse_args, mock_read_request
    ):
        """Test main_validate_streams propagates exception when read_request raises exception.

        The try-except block in main_validate_streams only wraps the validation logic,
        not the setup code, so exceptions from read_request should propagate.
        """
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/invalid/request.json'
        mock_args.streams = ['onm']
        mock_parse_args.return_value = mock_args

        # Make read_request raise an exception
        test_exception = FileNotFoundError("Request file not found")
        mock_read_request.side_effect = test_exception

        # Execute and verify exception is raised
        with pytest.raises(FileNotFoundError, match="Request file not found"):
            main_validate_streams(['/invalid/request.json', '-s', 'onm'])

    @patch('cdds.extract.command_line.validate_streams')
    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_with_external_plugin(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger,
        mock_validate_streams
    ):
        """Test main_validate_streams with external plugin configuration."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
        mock_args.streams = ['ap1']
        mock_parse_args.return_value = mock_args

        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'WARNING'
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'base_plugin'
        mock_request.conversion.mip_convert_external_plugin = 'external_plugin'
        mock_request.conversion.mip_convert_external_plugin_location = '/path/to/external'
        mock_read_request.return_value = mock_request

        mock_update_log_dir.return_value = 'validate_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_validation_result = Mock()
        mock_validation_result.valid = True
        mock_validate_streams.return_value = mock_validation_result

        # Execute
        result = main_validate_streams(['/path/to/request.json', '-s', 'ap1'])

        # Verify
        assert result == 0
        mock_load_plugin.assert_called_once_with('base_plugin', 'external_plugin', '/path/to/external')

    @patch('cdds.extract.command_line.validate_streams')
    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_log_name_without_streams(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger,
        mock_validate_streams
    ):
        """Test main_validate_streams uses default log name when no streams provided."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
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

        mock_update_log_dir.return_value = 'validate_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = main_validate_streams(['/path/to/request.json'])

        # Verify log name uses default LOG_NAME constant (cdds_extract)
        mock_update_log_dir.assert_called_once_with('cdds_extract', mock_request, 'extract')

    @patch('cdds.extract.command_line.validate_streams')
    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_with_no_arguments(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger,
        mock_validate_streams
    ):
        """Test main_validate_streams can be called with None arguments."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/default/request.json'
        mock_args.streams = ['onm']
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

        mock_validation_result = Mock()
        mock_validation_result.valid = True
        mock_validate_streams.return_value = mock_validation_result

        # Execute with None
        result = main_validate_streams(None)

        # Verify
        assert result == 0
        mock_parse_args.assert_called_once_with(None)

    @patch('cdds.extract.command_line.validate_streams')
    @patch('cdds.extract.command_line.logging.getLogger')
    @patch('cdds.extract.command_line.configure_logger')
    @patch('cdds.extract.command_line.update_log_dir')
    @patch('cdds.extract.command_line.load_mapping_plugin')
    @patch('cdds.extract.command_line.read_request')
    @patch('cdds.extract.command_line.parse_validate_streams_command_line')
    def test_main_validate_streams_handles_keyboard_interrupt(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_update_log_dir, mock_configure_logger, mock_get_logger,
        mock_validate_streams
    ):
        """Test main_validate_streams returns 1 when KeyboardInterrupt occurs."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'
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

        # Make validate_streams raise KeyboardInterrupt
        interrupt_exception = KeyboardInterrupt()
        mock_validate_streams.side_effect = interrupt_exception

        # Execute
        result = main_validate_streams(['/path/to/request.json', '-s', 'stream1'])

        # Verify
        assert result == 1
        mock_logger.critical.assert_called_once_with(interrupt_exception, exc_info=1)
