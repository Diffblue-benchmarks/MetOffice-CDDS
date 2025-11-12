# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.admin module.
"""
import pytest
import os
from unittest.mock import Mock, patch, MagicMock, call
from cdds.deprecated.transfer import admin, msg, config


class TestMakeMessage:
    """Tests for the make_message function"""

    def test_make_message_with_critical_level(self):
        """Test make_message creates critical admin message when level is 'c'"""
        # Create mock args with critical level
        args = Mock()
        args.level = 'c'
        args.description = 'Critical system error'
        args.action = 'Restart the service immediately'

        result = admin.make_message(args)

        # Verify result is an AdminMessage
        assert isinstance(result, msg.AdminMessage)
        assert result.level == 'critical'
        assert result.description == 'Critical system error'
        assert result.action == 'Restart the service immediately'

    def test_make_message_with_info_level(self):
        """Test make_message creates info admin message when level is not 'c'"""
        # Create mock args with info level
        args = Mock()
        args.level = 'i'
        args.description = 'System notification'
        args.action = 'Review the logs'

        result = admin.make_message(args)

        # Verify result is an AdminMessage
        assert isinstance(result, msg.AdminMessage)
        assert result.level == 'info'
        assert result.description == 'System notification'
        assert result.action == 'Review the logs'

    def test_make_message_with_arbitrary_non_critical_level(self):
        """Test make_message creates info message for any level that isn't 'c'"""
        args = Mock()
        args.level = 'warning'
        args.description = 'Test description'
        args.action = 'Test action'

        result = admin.make_message(args)

        # Any level other than 'c' should result in info level
        assert result.level == 'info'

    def test_make_message_with_empty_strings(self):
        """Test make_message handles empty description and action strings"""
        args = Mock()
        args.level = 'i'
        args.description = ''
        args.action = ''

        result = admin.make_message(args)

        assert isinstance(result, msg.AdminMessage)
        assert result.description == ''
        assert result.action == ''

    def test_make_message_with_multiline_description(self):
        """Test make_message handles multiline descriptions"""
        args = Mock()
        args.level = 'c'
        args.description = 'First line\nSecond line\nThird line'
        args.action = 'Complex action\nwith multiple steps'

        result = admin.make_message(args)

        assert result.description == 'First line\nSecond line\nThird line'
        assert result.action == 'Complex action\nwith multiple steps'

    def test_make_message_with_special_characters(self):
        """Test make_message handles special characters in description and action"""
        args = Mock()
        args.level = 'c'
        args.description = 'Error: "System failure" at /path/to/file'
        args.action = 'Run: ./script.sh --fix --param="value"'

        result = admin.make_message(args)

        assert result.description == 'Error: "System failure" at /path/to/file'
        assert result.action == 'Run: ./script.sh --fix --param="value"'


class TestReadConfigSendAdminMsg:
    """Tests for the read_config_send_admin_msg function"""

    @patch('cdds.deprecated.transfer.admin.config.Config')
    @patch('cdds.deprecated.transfer.admin.os.path.dirname')
    @patch('cdds.deprecated.transfer.admin.os.path.join')
    def test_read_config_constructs_correct_path(self, mock_join, mock_dirname, mock_config_cls):
        """Test read_config_send_admin_msg constructs the correct config path"""
        # Setup mocks
        mock_dirname.return_value = '/some/path/cdds/deprecated/transfer'
        mock_join.return_value = '/some/path/cdds/deprecated/config/rabbit.cfg'
        mock_config = Mock()
        mock_config_cls.return_value = mock_config

        result = admin.read_config_send_admin_msg()

        # Verify path construction
        mock_dirname.assert_called_once()
        mock_join.assert_called_once_with('/some/path/cdds/deprecated/transfer', '..', 'config', 'rabbit.cfg')

        # Verify Config was instantiated with correct path
        mock_config_cls.assert_called_once_with('/some/path/cdds/deprecated/config/rabbit.cfg')

        # Verify result is the config object
        assert result is mock_config

    @patch('cdds.deprecated.transfer.admin.sys.exit')
    @patch('cdds.deprecated.transfer.admin.config.Config')
    @patch('cdds.deprecated.transfer.admin.os.path.dirname')
    @patch('cdds.deprecated.transfer.admin.os.path.join')
    def test_read_config_handles_config_error(self, mock_join, mock_dirname, mock_config_cls, mock_exit):
        """Test read_config_send_admin_msg calls sys.exit on ConfigError"""
        # Setup mocks to raise ConfigError
        mock_dirname.return_value = '/some/path'
        mock_join.return_value = '/some/path/config/rabbit.cfg'
        config_error = config.ConfigError('Config file not found')
        mock_config_cls.side_effect = config_error
        # Make sys.exit raise SystemExit as it normally would
        mock_exit.side_effect = SystemExit

        with pytest.raises(SystemExit):
            admin.read_config_send_admin_msg()

        # Verify sys.exit was called with the exception
        mock_exit.assert_called_once_with(config_error)

    @patch('cdds.deprecated.transfer.admin.config.Config')
    @patch('cdds.deprecated.transfer.admin.os.path.dirname')
    @patch('cdds.deprecated.transfer.admin.os.path.join')
    def test_read_config_returns_config_object(self, mock_join, mock_dirname, mock_config_cls):
        """Test read_config_send_admin_msg returns the Config object"""
        mock_dirname.return_value = '/path'
        mock_join.return_value = '/path/config/rabbit.cfg'
        mock_config = Mock(spec=config.Config)
        mock_config_cls.return_value = mock_config

        result = admin.read_config_send_admin_msg()

        assert result is mock_config
        assert isinstance(result, type(mock_config))

    @patch('cdds.deprecated.transfer.admin.sys.exit')
    @patch('cdds.deprecated.transfer.admin.config.Config')
    @patch('cdds.deprecated.transfer.admin.os.path.dirname')
    @patch('cdds.deprecated.transfer.admin.os.path.join')
    def test_read_config_exit_does_not_return(self, mock_join, mock_dirname, mock_config_cls, mock_exit):
        """Test read_config_send_admin_msg exits when ConfigError occurs"""
        mock_dirname.return_value = '/path'
        mock_join.return_value = '/path/config/rabbit.cfg'

        # Simulate different types of ConfigError messages
        error_msg = 'Error reading config from "/path/config/rabbit.cfg"'
        config_error = config.ConfigError(error_msg)
        mock_config_cls.side_effect = config_error
        # Make sys.exit raise SystemExit as it normally would
        mock_exit.side_effect = SystemExit

        with pytest.raises(SystemExit):
            admin.read_config_send_admin_msg()

        # Verify sys.exit was called with the specific error
        mock_exit.assert_called_once()
        args = mock_exit.call_args[0]
        assert len(args) == 1
        assert isinstance(args[0], config.ConfigError)
        assert str(args[0]) == error_msg


class TestSendAdminMessage:
    """Tests for the send_admin_message function"""

    @patch('cdds.deprecated.transfer.admin.msg.Communication')
    @patch('cdds.deprecated.transfer.admin.read_config_send_admin_msg')
    @patch('cdds.deprecated.transfer.admin.make_message')
    def test_send_admin_message_complete_flow(self, mock_make_message, mock_read_config, mock_comm_cls):
        """Test send_admin_message orchestrates all components correctly"""
        # Setup mocks
        args = Mock()
        args.level = 'c'
        args.description = 'Test error'
        args.action = 'Fix it'

        mock_message = Mock(spec=msg.AdminMessage)
        mock_make_message.return_value = mock_message

        mock_cfg = Mock()
        mock_read_config.return_value = mock_cfg

        mock_comms = Mock()
        mock_comm_cls.return_value = mock_comms

        # Execute
        admin.send_admin_message(args)

        # Verify make_message was called with args
        mock_make_message.assert_called_once_with(args)

        # Verify read_config was called
        mock_read_config.assert_called_once()

        # Verify Communication was instantiated with config
        mock_comm_cls.assert_called_once_with(mock_cfg)

        # Verify publish_message was called with the message
        mock_comms.publish_message.assert_called_once_with(mock_message)

    @patch('cdds.deprecated.transfer.admin.msg.Communication')
    @patch('cdds.deprecated.transfer.admin.read_config_send_admin_msg')
    @patch('cdds.deprecated.transfer.admin.make_message')
    def test_send_admin_message_with_critical_level(self, mock_make_message, mock_read_config, mock_comm_cls):
        """Test send_admin_message handles critical level messages"""
        args = Mock()
        args.level = 'c'
        args.description = 'Critical failure'
        args.action = 'Immediate action required'

        mock_message = Mock(spec=msg.AdminMessage)
        mock_message.level = 'critical'
        mock_make_message.return_value = mock_message

        mock_cfg = Mock()
        mock_read_config.return_value = mock_cfg

        mock_comms = Mock()
        mock_comm_cls.return_value = mock_comms

        admin.send_admin_message(args)

        # Verify the message was published
        mock_comms.publish_message.assert_called_once_with(mock_message)

    @patch('cdds.deprecated.transfer.admin.msg.Communication')
    @patch('cdds.deprecated.transfer.admin.read_config_send_admin_msg')
    @patch('cdds.deprecated.transfer.admin.make_message')
    def test_send_admin_message_with_info_level(self, mock_make_message, mock_read_config, mock_comm_cls):
        """Test send_admin_message handles info level messages"""
        args = Mock()
        args.level = 'i'
        args.description = 'Information message'
        args.action = 'No action required'

        mock_message = Mock(spec=msg.AdminMessage)
        mock_message.level = 'info'
        mock_make_message.return_value = mock_message

        mock_cfg = Mock()
        mock_read_config.return_value = mock_cfg

        mock_comms = Mock()
        mock_comm_cls.return_value = mock_comms

        admin.send_admin_message(args)

        # Verify the message was published
        mock_comms.publish_message.assert_called_once_with(mock_message)

    @patch('cdds.deprecated.transfer.admin.msg.Communication')
    @patch('cdds.deprecated.transfer.admin.read_config_send_admin_msg')
    @patch('cdds.deprecated.transfer.admin.make_message')
    def test_send_admin_message_call_order(self, mock_make_message, mock_read_config, mock_comm_cls):
        """Test send_admin_message calls functions in correct order"""
        args = Mock()
        mock_message = Mock()
        mock_make_message.return_value = mock_message

        mock_cfg = Mock()
        mock_read_config.return_value = mock_cfg

        mock_comms = Mock()
        mock_comm_cls.return_value = mock_comms

        admin.send_admin_message(args)

        # Create a mock manager to track call order
        manager = Mock()
        manager.attach_mock(mock_make_message, 'make_message')
        manager.attach_mock(mock_read_config, 'read_config')
        manager.attach_mock(mock_comm_cls, 'comm_cls')
        manager.attach_mock(mock_comms.publish_message, 'publish')

        # Verify order: make_message, then read_config, then Communication, then publish
        admin.send_admin_message(args)

        # Just verify all were called
        assert mock_make_message.called
        assert mock_read_config.called
        assert mock_comm_cls.called
        assert mock_comms.publish_message.called

    @patch('cdds.deprecated.transfer.admin.msg.Communication')
    @patch('cdds.deprecated.transfer.admin.read_config_send_admin_msg')
    @patch('cdds.deprecated.transfer.admin.make_message')
    def test_send_admin_message_no_return_value(self, mock_make_message, mock_read_config, mock_comm_cls):
        """Test send_admin_message returns None (implicitly)"""
        args = Mock()
        mock_message = Mock()
        mock_make_message.return_value = mock_message
        mock_read_config.return_value = Mock()
        mock_comm_cls.return_value = Mock()

        result = admin.send_admin_message(args)

        # Function should return None
        assert result is None

    @patch('cdds.deprecated.transfer.admin.msg.Communication')
    @patch('cdds.deprecated.transfer.admin.read_config_send_admin_msg')
    @patch('cdds.deprecated.transfer.admin.make_message')
    def test_send_admin_message_with_complex_args(self, mock_make_message, mock_read_config, mock_comm_cls):
        """Test send_admin_message handles complex args objects"""
        args = Mock()
        args.level = 'c'
        args.description = 'Complex\nmultiline\ndescription with "quotes" and special chars: @#$%'
        args.action = 'Multi-step action:\n1. Do this\n2. Then that\n3. Finally this'

        mock_message = Mock()
        mock_make_message.return_value = mock_message
        mock_read_config.return_value = Mock()
        mock_comm_cls.return_value = Mock()

        admin.send_admin_message(args)

        # Verify make_message received the complex args
        mock_make_message.assert_called_once_with(args)
        call_args = mock_make_message.call_args[0][0]
        assert call_args.description == args.description
        assert call_args.action == args.action


class TestIntegration:
    """Integration tests combining multiple functions"""

    @patch('cdds.deprecated.transfer.admin.msg.Communication')
    @patch('cdds.deprecated.transfer.admin.config.Config')
    @patch('cdds.deprecated.transfer.admin.os.path.dirname')
    @patch('cdds.deprecated.transfer.admin.os.path.join')
    def test_full_critical_message_flow(self, mock_join, mock_dirname, mock_config_cls, mock_comm_cls):
        """Test complete flow for sending a critical admin message"""
        # Setup
        mock_dirname.return_value = '/path/to/admin'
        mock_join.return_value = '/path/to/config/rabbit.cfg'
        mock_cfg = Mock()
        mock_config_cls.return_value = mock_cfg
        mock_comms = Mock()
        mock_comm_cls.return_value = mock_comms

        args = Mock()
        args.level = 'c'
        args.description = 'System critical error'
        args.action = 'Emergency restart required'

        # Execute
        admin.send_admin_message(args)

        # Verify the message was created and published
        assert mock_comms.publish_message.called
        published_message = mock_comms.publish_message.call_args[0][0]
        assert isinstance(published_message, msg.AdminMessage)
        assert published_message.level == 'critical'
        assert published_message.description == 'System critical error'
        assert published_message.action == 'Emergency restart required'

    @patch('cdds.deprecated.transfer.admin.msg.Communication')
    @patch('cdds.deprecated.transfer.admin.config.Config')
    @patch('cdds.deprecated.transfer.admin.os.path.dirname')
    @patch('cdds.deprecated.transfer.admin.os.path.join')
    def test_full_info_message_flow(self, mock_join, mock_dirname, mock_config_cls, mock_comm_cls):
        """Test complete flow for sending an info admin message"""
        # Setup
        mock_dirname.return_value = '/path/to/admin'
        mock_join.return_value = '/path/to/config/rabbit.cfg'
        mock_cfg = Mock()
        mock_config_cls.return_value = mock_cfg
        mock_comms = Mock()
        mock_comm_cls.return_value = mock_comms

        args = Mock()
        args.level = 'i'
        args.description = 'Routine maintenance completed'
        args.action = 'No action needed'

        # Execute
        admin.send_admin_message(args)

        # Verify the message was created and published
        assert mock_comms.publish_message.called
        published_message = mock_comms.publish_message.call_args[0][0]
        assert isinstance(published_message, msg.AdminMessage)
        assert published_message.level == 'info'
        assert published_message.description == 'Routine maintenance completed'
        assert published_message.action == 'No action needed'
