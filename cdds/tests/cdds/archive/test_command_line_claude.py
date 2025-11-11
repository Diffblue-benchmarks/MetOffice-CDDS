# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.archive.command_line module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace
from cdds.archive import command_line
from cdds.common.request.request import Request
from cdds.common.request.common_section import CommonSection


class TestParseArgsStore:
    """Tests for parse_args_store function."""

    def test_parse_args_store_with_minimal_arguments(self):
        """Test parse_args_store with only required arguments."""
        args = command_line.parse_args_store(
            ['/path/to/request.conf'],
            'default_log'
        )
        assert args.request == '/path/to/request.conf'
        assert args.mip_approved_variables_path == ''
        assert args.stream is None
        assert args.log_name == 'default_log'

    def test_parse_args_store_with_all_arguments(self):
        """Test parse_args_store with all optional arguments."""
        args = command_line.parse_args_store(
            ['/path/to/request.conf',
             '-m', '/path/to/approved_vars.txt',
             '--stream', 'stream1',
             '-l', 'custom_log'],
            'default_log'
        )
        assert args.request == '/path/to/request.conf'
        assert args.mip_approved_variables_path == '/path/to/approved_vars.txt'
        assert args.stream == 'stream1'
        assert args.log_name == 'custom_log'

    def test_parse_args_store_with_long_form_arguments(self):
        """Test parse_args_store with long form argument names."""
        args = command_line.parse_args_store(
            ['/path/to/request.conf',
             '--mip_approved_variables_path', '/path/to/vars.txt',
             '--stream', 'stream2',
             '--log_name', 'my_log'],
            'default_log'
        )
        assert args.request == '/path/to/request.conf'
        assert args.mip_approved_variables_path == '/path/to/vars.txt'
        assert args.stream == 'stream2'
        assert args.log_name == 'my_log'

    def test_parse_args_store_default_log_name_applied(self):
        """Test that default log name is properly used."""
        args = command_line.parse_args_store(
            ['/path/to/request.conf'],
            'special_log_name'
        )
        assert args.log_name == 'special_log_name'

    def test_parse_args_store_empty_mip_approved_variables_path(self):
        """Test that mip_approved_variables_path defaults to empty string."""
        args = command_line.parse_args_store(
            ['/path/to/request.conf'],
            'log'
        )
        assert args.mip_approved_variables_path == ''

    def test_parse_args_store_with_stream_only(self):
        """Test parse_args_store with only stream argument."""
        args = command_line.parse_args_store(
            ['/path/to/request.conf', '--stream', 'test_stream'],
            'default_log'
        )
        assert args.stream == 'test_stream'
        assert args.mip_approved_variables_path == ''


class TestMainStore:
    """Tests for main_store function."""

    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    def test_main_store_success_no_critical_issues(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_store_mip
    ):
        """Test main_store returns 0 when no critical issues occur."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'updated_log'
        mock_store_mip.return_value = 0

        # Execute
        exit_code = command_line.main_store(['/path/to/request.conf'])

        # Verify
        assert exit_code == 0
        mock_read_request.assert_called_once_with('/path/to/request.conf')
        mock_update_log_dir.assert_called_once_with(
            command_line.CDDS_STORE_LOG_NAME,
            mock_request,
            'archive'
        )
        mock_configure_logger.assert_called_once_with(
            'updated_log',
            'INFO',
            False,
            stream=None
        )
        mock_store_mip.assert_called_once_with(mock_request, None, '')

    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    def test_main_store_with_critical_issues(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_store_mip
    ):
        """Test main_store returns 1 when critical issues are found."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'DEBUG'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log_name'
        mock_store_mip.return_value = 5  # 5 critical issues

        # Execute
        exit_code = command_line.main_store(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_store_mip.assert_called_once()

    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.logging.getLogger')
    def test_main_store_with_exception(
        self, mock_get_logger, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_store_mip
    ):
        """Test main_store returns 2 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'ERROR'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log_name'
        mock_store_mip.side_effect = RuntimeError("Test error")

        # Execute
        exit_code = command_line.main_store(['/path/to/request.conf'])

        # Verify
        assert exit_code == 2
        mock_logger.critical.assert_called_once()

    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.logging.getLogger')
    def test_main_store_with_keyboard_interrupt(
        self, mock_get_logger, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_store_mip
    ):
        """Test main_store handles KeyboardInterrupt (BaseException)."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log_name'
        mock_store_mip.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.main_store(['/path/to/request.conf'])

        # Verify
        assert exit_code == 2
        mock_logger.critical.assert_called_once()

    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    def test_main_store_with_stream_and_approved_vars(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_store_mip
    ):
        """Test main_store with stream and approved variables path."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log_name'
        mock_store_mip.return_value = 0

        # Execute
        exit_code = command_line.main_store([
            '/path/to/request.conf',
            '--stream', 'mystream',
            '-m', '/path/to/vars.txt'
        ])

        # Verify
        assert exit_code == 0
        mock_store_mip.assert_called_once_with(
            mock_request,
            'mystream',
            '/path/to/vars.txt'
        )

    @patch('cdds.archive.command_line.store_mip_output_data')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.logging.getLogger')
    def test_main_store_logs_version(
        self, mock_get_logger, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_store_mip
    ):
        """Test main_store logs the CDDS version."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log_name'
        mock_store_mip.return_value = 0

        # Execute
        command_line.main_store(['/path/to/request.conf'])

        # Verify logger.info was called with version
        assert any('version' in str(call).lower()
                   for call in mock_logger.info.call_args_list)


class TestMainStoreSpice:
    """Tests for main_store_spice function."""

    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    def test_main_store_spice_success(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_run_spice
    ):
        """Test main_store_spice returns 0 on success."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'spice_log'

        # Execute
        exit_code = command_line.main_store_spice(['/path/to/request.conf'])

        # Verify
        assert exit_code == 0
        mock_read_request.assert_called_once_with('/path/to/request.conf')
        mock_update_log_dir.assert_called_once_with(
            command_line.CDDS_STORE_SPICE_LOG_NAME,
            mock_request,
            'archive'
        )
        mock_configure_logger.assert_called_once_with(
            'spice_log',
            'INFO',
            False,
            stream=None
        )
        mock_run_spice.assert_called_once_with(mock_request)

    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.logging.getLogger')
    def test_main_store_spice_with_exception(
        self, mock_get_logger, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_run_spice
    ):
        """Test main_store_spice returns 1 when exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'ERROR'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log_name'
        mock_run_spice.side_effect = IOError("SPICE job failed")

        # Execute
        exit_code = command_line.main_store_spice(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    @patch('cdds.archive.command_line.logging.getLogger')
    def test_main_store_spice_logs_version(
        self, mock_get_logger, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_run_spice
    ):
        """Test main_store_spice logs the CDDS version."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'DEBUG'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log_name'

        # Execute
        command_line.main_store_spice(['/path/to/request.conf'])

        # Verify logger.info was called with version
        assert any('version' in str(call).lower()
                   for call in mock_logger.info.call_args_list)

    @patch('cdds.archive.command_line.run_store_spice_job')
    @patch('cdds.archive.command_line.configure_logger')
    @patch('cdds.archive.command_line.update_log_dir')
    @patch('cdds.archive.command_line.read_request')
    def test_main_store_spice_with_stream_argument(
        self, mock_read_request, mock_update_log_dir,
        mock_configure_logger, mock_run_spice
    ):
        """Test main_store_spice with stream argument."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 'INFO'
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'log_name'

        # Execute with stream argument
        exit_code = command_line.main_store_spice([
            '/path/to/request.conf',
            '--stream', 'test_stream'
        ])

        # Verify
        assert exit_code == 0
        mock_run_spice.assert_called_once_with(mock_request)


class TestMainPublish:
    """Tests for main_publish function."""

    def test_main_publish_not_implemented(self):
        """Test main_publish raises NotImplementedError."""
        with pytest.raises(NotImplementedError):
            command_line.main_publish()

    def test_main_publish_not_implemented_with_args(self):
        """Test main_publish raises NotImplementedError with arguments."""
        with pytest.raises(NotImplementedError):
            command_line.main_publish(['/path/to/request.conf'])


class TestConstants:
    """Tests for module constants."""

    def test_component_constant(self):
        """Test COMPONENT constant is set correctly."""
        assert command_line.COMPONENT == 'archive'

    def test_cdds_store_log_name_constant(self):
        """Test CDDS_STORE_LOG_NAME constant is set correctly."""
        assert command_line.CDDS_STORE_LOG_NAME == 'cdds_store'

    def test_cdds_store_spice_log_name_constant(self):
        """Test CDDS_STORE_SPICE_LOG_NAME constant is set correctly."""
        assert command_line.CDDS_STORE_SPICE_LOG_NAME == 'cdds_store_spice'
