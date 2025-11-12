# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.command_line module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace
from cdds.deprecated.transfer import command_line


class TestParseArgumentsMoveInMass:
    """Tests for parse_arguments_move_in_mass function."""

    def test_parse_arguments_with_all_required_arguments(self):
        """Test parse_arguments_move_in_mass with all required arguments."""
        args = command_line.parse_arguments_move_in_mass([
            '/path/to/request.conf',
            '--original_state', 'embargoed',
            '--new_state', 'available',
            '--approved_variables_path', '/path/to/vars.txt'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.original_state == 'embargoed'
        assert args.new_state == 'available'
        assert args.approved_variables_path == '/path/to/vars.txt'
        assert args.output_dir is None

    def test_parse_arguments_with_output_dir(self):
        """Test parse_arguments_move_in_mass with output_dir option."""
        with patch('cdds.deprecated.transfer.command_line.check_directory') as mock_check:
            mock_check.return_value = '/checked/output/dir/'
            args = command_line.parse_arguments_move_in_mass([
                '/path/to/request.conf',
                '--original_state', 'embargoed',
                '--new_state', 'available',
                '--approved_variables_path', '/path/to/vars.txt',
                '--output_dir', '/output/dir'
            ])
            assert args.output_dir == '/checked/output/dir/'
            mock_check.assert_called_once_with('/output/dir')

    def test_parse_arguments_with_different_states(self):
        """Test parse_arguments_move_in_mass with different state combinations."""
        args = command_line.parse_arguments_move_in_mass([
            '/path/to/request.conf',
            '--original_state', 'available',
            '--new_state', 'withdrawn',
            '--approved_variables_path', '/path/to/vars.txt'
        ])
        assert args.original_state == 'available'
        assert args.new_state == 'withdrawn'

    def test_parse_arguments_with_superseded_state(self):
        """Test parse_arguments_move_in_mass with superseded state."""
        args = command_line.parse_arguments_move_in_mass([
            '/path/to/request.conf',
            '--original_state', 'available',
            '--new_state', 'superseded',
            '--approved_variables_path', '/path/to/vars.txt'
        ])
        assert args.original_state == 'available'
        assert args.new_state == 'superseded'

    def test_parse_arguments_returns_namespace(self):
        """Test that parse_arguments_move_in_mass returns a Namespace object."""
        args = command_line.parse_arguments_move_in_mass([
            '/path/to/request.conf',
            '--original_state', 'embargoed',
            '--new_state', 'available',
            '--approved_variables_path', '/path/to/vars.txt'
        ])
        assert isinstance(args, Namespace)

    def test_parse_arguments_missing_original_state_raises_error(self):
        """Test parse_arguments_move_in_mass without original_state raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_arguments_move_in_mass([
                '/path/to/request.conf',
                '--new_state', 'available',
                '--approved_variables_path', '/path/to/vars.txt'
            ])

    def test_parse_arguments_missing_new_state_raises_error(self):
        """Test parse_arguments_move_in_mass without new_state raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_arguments_move_in_mass([
                '/path/to/request.conf',
                '--original_state', 'embargoed',
                '--approved_variables_path', '/path/to/vars.txt'
            ])

    def test_parse_arguments_missing_approved_variables_path_raises_error(self):
        """Test parse_arguments_move_in_mass without approved_variables_path raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_arguments_move_in_mass([
                '/path/to/request.conf',
                '--original_state', 'embargoed',
                '--new_state', 'available'
            ])

    def test_parse_arguments_missing_request_raises_error(self):
        """Test parse_arguments_move_in_mass without request raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_arguments_move_in_mass([
                '--original_state', 'embargoed',
                '--new_state', 'available',
                '--approved_variables_path', '/path/to/vars.txt'
            ])

    def test_parse_arguments_invalid_original_state_raises_error(self):
        """Test parse_arguments_move_in_mass with invalid original_state raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_arguments_move_in_mass([
                '/path/to/request.conf',
                '--original_state', 'invalid_state',
                '--new_state', 'available',
                '--approved_variables_path', '/path/to/vars.txt'
            ])

    def test_parse_arguments_invalid_new_state_raises_error(self):
        """Test parse_arguments_move_in_mass with invalid new_state raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_arguments_move_in_mass([
                '/path/to/request.conf',
                '--original_state', 'embargoed',
                '--new_state', 'invalid_state',
                '--approved_variables_path', '/path/to/vars.txt'
            ])

    def test_parse_arguments_with_none_uses_sys_argv(self):
        """Test parse_arguments_move_in_mass with None argument uses sys.argv."""
        with patch('sys.argv', [
            'prog',
            '/test/path.conf',
            '--original_state', 'embargoed',
            '--new_state', 'available',
            '--approved_variables_path', '/path/to/vars.txt'
        ]):
            args = command_line.parse_arguments_move_in_mass(None)
            assert args.request == '/test/path.conf'

    def test_parse_arguments_output_dir_none_when_not_provided(self):
        """Test that output_dir is None when not provided."""
        args = command_line.parse_arguments_move_in_mass([
            '/path/to/request.conf',
            '--original_state', 'embargoed',
            '--new_state', 'available',
            '--approved_variables_path', '/path/to/vars.txt'
        ])
        assert args.output_dir is None


class TestMainMoveInMass:
    """Tests for main_move_in_mass function."""

    @patch('cdds.deprecated.transfer.command_line.run_move_in_mass')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    @patch('cdds.deprecated.transfer.command_line.read_request')
    @patch('cdds.deprecated.transfer.command_line.parse_arguments_move_in_mass')
    def test_main_move_in_mass_success(
        self, mock_parse_args, mock_read_request,
        mock_configure_logger, mock_run_move_in_mass
    ):
        """Test main_move_in_mass returns 0 on success."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.conf'
        mock_parse_args.return_value = mock_args
        mock_request = Mock()
        mock_request.common.log_level = 20
        mock_read_request.return_value = mock_request

        # Execute
        exit_code = command_line.main_move_in_mass([
            '/path/to/request.conf',
            '--original_state', 'embargoed',
            '--new_state', 'available',
            '--approved_variables_path', '/path/to/vars.txt'
        ])

        # Verify
        assert exit_code == 0
        mock_parse_args.assert_called_once()
        mock_read_request.assert_called_once_with('/path/to/request.conf')
        mock_configure_logger.assert_called_once_with(
            command_line.LOG_NAME_MOVE_IN_MASS, 20, False
        )
        mock_run_move_in_mass.assert_called_once_with(mock_request, mock_args)

    @patch('cdds.deprecated.transfer.command_line.logging.getLogger')
    @patch('cdds.deprecated.transfer.command_line.run_move_in_mass')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    @patch('cdds.deprecated.transfer.command_line.read_request')
    @patch('cdds.deprecated.transfer.command_line.parse_arguments_move_in_mass')
    def test_main_move_in_mass_with_exception_returns_1(
        self, mock_parse_args, mock_read_request, mock_configure_logger,
        mock_run_move_in_mass, mock_get_logger
    ):
        """Test main_move_in_mass returns 1 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Mock()
        mock_args.request = '/path/to/request.conf'
        mock_parse_args.return_value = mock_args
        mock_request = Mock()
        mock_request.common.log_level = 20
        mock_read_request.return_value = mock_request
        mock_run_move_in_mass.side_effect = RuntimeError("Test error")

        # Execute
        exit_code = command_line.main_move_in_mass(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.deprecated.transfer.command_line.logging.getLogger')
    @patch('cdds.deprecated.transfer.command_line.run_move_in_mass')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    @patch('cdds.deprecated.transfer.command_line.read_request')
    @patch('cdds.deprecated.transfer.command_line.parse_arguments_move_in_mass')
    def test_main_move_in_mass_with_keyboard_interrupt_returns_1(
        self, mock_parse_args, mock_read_request, mock_configure_logger,
        mock_run_move_in_mass, mock_get_logger
    ):
        """Test main_move_in_mass returns 1 when KeyboardInterrupt occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Mock()
        mock_args.request = '/path/to/request.conf'
        mock_parse_args.return_value = mock_args
        mock_request = Mock()
        mock_request.common.log_level = 20
        mock_read_request.return_value = mock_request
        mock_run_move_in_mass.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.main_move_in_mass(['/path/to/request.conf'])

        # Verify - KeyboardInterrupt is a BaseException so should be caught
        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.deprecated.transfer.command_line.run_move_in_mass')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    @patch('cdds.deprecated.transfer.command_line.read_request')
    @patch('cdds.deprecated.transfer.command_line.parse_arguments_move_in_mass')
    def test_main_move_in_mass_with_none_arguments(
        self, mock_parse_args, mock_read_request,
        mock_configure_logger, mock_run_move_in_mass
    ):
        """Test main_move_in_mass with None arguments."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.conf'
        mock_parse_args.return_value = mock_args
        mock_request = Mock()
        mock_request.common.log_level = 20
        mock_read_request.return_value = mock_request

        # Execute
        exit_code = command_line.main_move_in_mass(None)

        # Verify
        assert exit_code == 0
        mock_parse_args.assert_called_once_with(None)


class TestParseSimReviewArgs:
    """Tests for parse_sim_review_args function."""

    @patch('cdds.deprecated.transfer.command_line.common_command_line_args')
    def test_parse_sim_review_args_with_request(self, mock_common_args):
        """Test parse_sim_review_args with request argument."""
        with patch('sys.argv', ['prog', '/test/request.conf']):
            args = command_line.parse_sim_review_args()
            # The mock confirms common_command_line_args was called with correct parameters
            mock_common_args.assert_called_once()
            call_args = mock_common_args.call_args
            assert call_args[0][1] == 'sim_review'  # log_name
            assert call_args[0][2] == 20  # logging.INFO

    def test_parse_sim_review_args_with_sys_argv(self):
        """Test parse_sim_review_args uses sys.argv."""
        with patch('sys.argv', ['prog', '/test/request.conf']):
            args = command_line.parse_sim_review_args()
            assert args.request == '/test/request.conf'

    def test_parse_sim_review_args_missing_request_raises_error(self):
        """Test parse_sim_review_args without request raises SystemExit."""
        with patch('sys.argv', ['prog']):
            with pytest.raises(SystemExit):
                command_line.parse_sim_review_args()

    def test_parse_sim_review_args_returns_namespace(self):
        """Test that parse_sim_review_args returns a Namespace object."""
        with patch('sys.argv', ['prog', '/test/request.conf']):
            args = command_line.parse_sim_review_args()
            assert isinstance(args, Namespace)


class TestMainSimReview:
    """Tests for main_sim_review function."""

    @patch('cdds.deprecated.transfer.command_line.do_sim_review')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    @patch('cdds.deprecated.transfer.command_line.load_plugin')
    @patch('cdds.deprecated.transfer.command_line.read_request')
    @patch('cdds.deprecated.transfer.command_line.parse_sim_review_args')
    def test_main_sim_review_success(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_configure_logger, mock_do_sim_review
    ):
        """Test main_sim_review returns 0 on success."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.conf'
        mock_parse_args.return_value = mock_args
        mock_request = Mock()
        mock_request.common.log_level = 20
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = 'test_plugin'
        mock_request.common.external_plugin_location = '/path/to/plugin'
        mock_read_request.return_value = mock_request

        # Execute
        exit_code = command_line.main_sim_review()

        # Verify
        assert exit_code == 0
        mock_parse_args.assert_called_once()
        mock_read_request.assert_called_once_with('/path/to/request.conf')
        mock_load_plugin.assert_called_once_with(
            'CMIP6', 'test_plugin', '/path/to/plugin'
        )
        mock_configure_logger.assert_called_once_with('sim_review', 20, False)
        mock_do_sim_review.assert_called_once_with(mock_request, '/path/to/request.conf')

    @patch('cdds.deprecated.transfer.command_line.logging.getLogger')
    @patch('cdds.deprecated.transfer.command_line.do_sim_review')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    @patch('cdds.deprecated.transfer.command_line.load_plugin')
    @patch('cdds.deprecated.transfer.command_line.read_request')
    @patch('cdds.deprecated.transfer.command_line.parse_sim_review_args')
    def test_main_sim_review_with_exception_returns_1(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_configure_logger, mock_do_sim_review, mock_get_logger
    ):
        """Test main_sim_review returns 1 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Mock()
        mock_args.request = '/path/to/request.conf'
        mock_parse_args.return_value = mock_args
        mock_request = Mock()
        mock_request.common.log_level = 20
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = 'test_plugin'
        mock_request.common.external_plugin_location = '/path/to/plugin'
        mock_read_request.return_value = mock_request
        mock_do_sim_review.side_effect = RuntimeError("Test error")

        # Execute
        exit_code = command_line.main_sim_review()

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.deprecated.transfer.command_line.logging.getLogger')
    @patch('cdds.deprecated.transfer.command_line.do_sim_review')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    @patch('cdds.deprecated.transfer.command_line.load_plugin')
    @patch('cdds.deprecated.transfer.command_line.read_request')
    @patch('cdds.deprecated.transfer.command_line.parse_sim_review_args')
    def test_main_sim_review_with_value_error_returns_1(
        self, mock_parse_args, mock_read_request, mock_load_plugin,
        mock_configure_logger, mock_do_sim_review, mock_get_logger
    ):
        """Test main_sim_review returns 1 when ValueError is raised."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Mock()
        mock_args.request = '/path/to/request.conf'
        mock_parse_args.return_value = mock_args
        mock_request = Mock()
        mock_request.common.log_level = 20
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = 'test_plugin'
        mock_request.common.external_plugin_location = '/path/to/plugin'
        mock_read_request.return_value = mock_request
        mock_do_sim_review.side_effect = ValueError("Invalid value")

        # Execute
        exit_code = command_line.main_sim_review()

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()


class TestMainListQueue:
    """Tests for main_list_queue function."""

    @patch('cdds.deprecated.transfer.command_line.print_queue')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_list_queue_success(self, mock_configure_logger, mock_print_queue):
        """Test main_list_queue returns 0 on success."""
        with patch('sys.argv', ['prog', 'CMIP6_available']):
            exit_code = command_line.main_list_queue()

            assert exit_code == 0
            mock_configure_logger.assert_called_once_with('list_queue', 20, False)
            mock_print_queue.assert_called_once_with('CMIP6_available', False)

    @patch('cdds.deprecated.transfer.command_line.print_queue')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_list_queue_with_full_flag(
        self, mock_configure_logger, mock_print_queue
    ):
        """Test main_list_queue with --full flag."""
        with patch('sys.argv', ['prog', 'CMIP6_withdrawn', '--full']):
            exit_code = command_line.main_list_queue()

            assert exit_code == 0
            mock_print_queue.assert_called_once_with('CMIP6_withdrawn', True)

    @patch('cdds.deprecated.transfer.command_line.print_queue')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_list_queue_with_cmip6plus_available(
        self, mock_configure_logger, mock_print_queue
    ):
        """Test main_list_queue with CMIP6Plus_available queue."""
        with patch('sys.argv', ['prog', 'CMIP6Plus_available']):
            exit_code = command_line.main_list_queue()

            assert exit_code == 0
            mock_print_queue.assert_called_once_with('CMIP6Plus_available', False)

    @patch('cdds.deprecated.transfer.command_line.print_queue')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_list_queue_with_cmip6plus_withdrawn(
        self, mock_configure_logger, mock_print_queue
    ):
        """Test main_list_queue with CMIP6Plus_withdrawn queue."""
        with patch('sys.argv', ['prog', 'CMIP6Plus_withdrawn']):
            exit_code = command_line.main_list_queue()

            assert exit_code == 0
            mock_print_queue.assert_called_once_with('CMIP6Plus_withdrawn', False)

    @patch('cdds.deprecated.transfer.command_line.logging.getLogger')
    @patch('cdds.deprecated.transfer.command_line.print_queue')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_list_queue_with_exception_returns_1(
        self, mock_configure_logger, mock_print_queue, mock_get_logger
    ):
        """Test main_list_queue returns 1 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_print_queue.side_effect = RuntimeError("Test error")

        with patch('sys.argv', ['prog', 'CMIP6_available']):
            exit_code = command_line.main_list_queue()

            assert exit_code == 1
            mock_logger.critical.assert_called_once()

    def test_main_list_queue_with_invalid_queue_raises_error(self):
        """Test main_list_queue with invalid queue name raises SystemExit."""
        with patch('sys.argv', ['prog', 'invalid_queue']):
            with pytest.raises(SystemExit):
                command_line.main_list_queue()

    def test_main_list_queue_missing_queue_raises_error(self):
        """Test main_list_queue without queue argument raises SystemExit."""
        with patch('sys.argv', ['prog']):
            with pytest.raises(SystemExit):
                command_line.main_list_queue()


class TestMainResendFailedMsg:
    """Tests for main_resend_failed_msg function."""

    @patch('cdds.deprecated.transfer.command_line.resend_failed_msgs')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_resend_failed_msg_success(
        self, mock_configure_logger, mock_resend_failed_msgs
    ):
        """Test main_resend_failed_msg returns 0 on success."""
        with patch('sys.argv', ['prog']):
            exit_code = command_line.main_resend_failed_msg()

            assert exit_code == 0
            mock_configure_logger.assert_called_once_with(
                'resend_failed_msgs', 20, False
            )
            mock_resend_failed_msgs.assert_called_once_with(False)

    @patch('cdds.deprecated.transfer.command_line.resend_failed_msgs')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_resend_failed_msg_with_delete_msgs_flag(
        self, mock_configure_logger, mock_resend_failed_msgs
    ):
        """Test main_resend_failed_msg with --delete_msgs flag."""
        with patch('sys.argv', ['prog', '--delete_msgs']):
            exit_code = command_line.main_resend_failed_msg()

            assert exit_code == 0
            mock_resend_failed_msgs.assert_called_once_with(True)

    @patch('cdds.deprecated.transfer.command_line.logging.getLogger')
    @patch('cdds.deprecated.transfer.command_line.resend_failed_msgs')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_resend_failed_msg_with_exception_returns_1(
        self, mock_configure_logger, mock_resend_failed_msgs, mock_get_logger
    ):
        """Test main_resend_failed_msg returns 1 when an exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_resend_failed_msgs.side_effect = RuntimeError("Test error")

        with patch('sys.argv', ['prog']):
            exit_code = command_line.main_resend_failed_msg()

            assert exit_code == 1
            mock_logger.critical.assert_called_once()

    @patch('cdds.deprecated.transfer.command_line.logging.getLogger')
    @patch('cdds.deprecated.transfer.command_line.resend_failed_msgs')
    @patch('cdds.deprecated.transfer.command_line.configure_logger')
    def test_main_resend_failed_msg_with_io_error_returns_1(
        self, mock_configure_logger, mock_resend_failed_msgs, mock_get_logger
    ):
        """Test main_resend_failed_msg returns 1 when IOError is raised."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_resend_failed_msgs.side_effect = IOError("File not found")

        with patch('sys.argv', ['prog']):
            exit_code = command_line.main_resend_failed_msg()

            assert exit_code == 1
            mock_logger.critical.assert_called_once()
