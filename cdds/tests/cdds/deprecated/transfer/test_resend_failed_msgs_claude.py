# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.resend_failed_msgs module.
"""
import pytest
import os
from unittest.mock import Mock, patch, MagicMock, call

from cdds.deprecated.transfer import resend_failed_msgs


class TestResendFailedMsgs:
    """Tests for the resend_failed_msgs function"""

    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.MessageStore')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.Communication')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.config.Config')
    @patch('os.path.expandvars')
    def test_resend_failed_msgs_with_delete_true(
        self, mock_expandvars, mock_config_class, mock_comm_class, mock_store_class
    ):
        """Test resend_failed_msgs deletes messages when delete_msgs is True"""
        # Setup mocks
        mock_expandvars.return_value = '/home/user/.cdds_credentials'
        mock_config = Mock()
        mock_config_class.return_value = mock_config

        mock_comm = Mock()
        mock_comm_class.return_value = mock_comm

        mock_store = Mock()
        mock_store_class.return_value = mock_store

        # Create mock messages
        mock_msg1 = Mock()
        mock_msg2 = Mock()
        mock_store.saved_messages.return_value = ['msg1', 'msg2']
        mock_store.load_message.side_effect = [mock_msg1, mock_msg2]

        # Call function
        resend_failed_msgs.resend_failed_msgs(delete_msgs=True)

        # Verify Config was created with credentials file
        mock_expandvars.assert_called_once_with('$HOME/.cdds_credentials')
        mock_config_class.assert_called_once_with(['/home/user/.cdds_credentials'])

        # Verify Communication and MessageStore were created
        mock_comm_class.assert_called_once_with(mock_config)
        mock_store_class.assert_called_once_with(mock_config)

        # Verify saved_messages was called
        mock_store.saved_messages.assert_called_once()

        # Verify each message was loaded
        assert mock_store.load_message.call_count == 2
        mock_store.load_message.assert_any_call('msg1')
        mock_store.load_message.assert_any_call('msg2')

        # Verify each message was published
        assert mock_comm.publish_message.call_count == 2
        mock_comm.publish_message.assert_any_call(mock_msg1)
        mock_comm.publish_message.assert_any_call(mock_msg2)

        # Verify messages were deleted
        assert mock_store.remove_saved_message.call_count == 2
        mock_store.remove_saved_message.assert_any_call('msg1')
        mock_store.remove_saved_message.assert_any_call('msg2')

    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.MessageStore')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.Communication')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.config.Config')
    @patch('os.path.expandvars')
    def test_resend_failed_msgs_with_delete_false(
        self, mock_expandvars, mock_config_class, mock_comm_class, mock_store_class
    ):
        """Test resend_failed_msgs does not delete messages when delete_msgs is False"""
        # Setup mocks
        mock_expandvars.return_value = '/home/user/.cdds_credentials'
        mock_config = Mock()
        mock_config_class.return_value = mock_config

        mock_comm = Mock()
        mock_comm_class.return_value = mock_comm

        mock_store = Mock()
        mock_store_class.return_value = mock_store

        # Create mock messages
        mock_msg1 = Mock()
        mock_msg2 = Mock()
        mock_store.saved_messages.return_value = ['msg1', 'msg2']
        mock_store.load_message.side_effect = [mock_msg1, mock_msg2]

        # Call function
        resend_failed_msgs.resend_failed_msgs(delete_msgs=False)

        # Verify messages were loaded and published
        assert mock_store.load_message.call_count == 2
        assert mock_comm.publish_message.call_count == 2

        # Verify messages were NOT deleted
        mock_store.remove_saved_message.assert_not_called()

    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.MessageStore')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.Communication')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.config.Config')
    @patch('os.path.expandvars')
    def test_resend_failed_msgs_with_no_messages(
        self, mock_expandvars, mock_config_class, mock_comm_class, mock_store_class
    ):
        """Test resend_failed_msgs handles empty message store"""
        # Setup mocks
        mock_expandvars.return_value = '/home/user/.cdds_credentials'
        mock_config = Mock()
        mock_config_class.return_value = mock_config

        mock_comm = Mock()
        mock_comm_class.return_value = mock_comm

        mock_store = Mock()
        mock_store_class.return_value = mock_store

        # No saved messages
        mock_store.saved_messages.return_value = []

        # Call function
        resend_failed_msgs.resend_failed_msgs(delete_msgs=True)

        # Verify saved_messages was called
        mock_store.saved_messages.assert_called_once()

        # Verify no messages were loaded, published, or deleted
        mock_store.load_message.assert_not_called()
        mock_comm.publish_message.assert_not_called()
        mock_store.remove_saved_message.assert_not_called()

    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.MessageStore')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.Communication')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.config.Config')
    @patch('os.path.expandvars')
    def test_resend_failed_msgs_with_single_message(
        self, mock_expandvars, mock_config_class, mock_comm_class, mock_store_class
    ):
        """Test resend_failed_msgs with a single message"""
        # Setup mocks
        mock_expandvars.return_value = '/home/user/.cdds_credentials'
        mock_config = Mock()
        mock_config_class.return_value = mock_config

        mock_comm = Mock()
        mock_comm_class.return_value = mock_comm

        mock_store = Mock()
        mock_store_class.return_value = mock_store

        # Single message
        mock_msg = Mock()
        mock_store.saved_messages.return_value = ['single_msg']
        mock_store.load_message.return_value = mock_msg

        # Call function with delete
        resend_failed_msgs.resend_failed_msgs(delete_msgs=True)

        # Verify single message was processed
        mock_store.load_message.assert_called_once_with('single_msg')
        mock_comm.publish_message.assert_called_once_with(mock_msg)
        mock_store.remove_saved_message.assert_called_once_with('single_msg')

    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.MessageStore')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.Communication')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.config.Config')
    @patch('os.path.expandvars')
    def test_resend_failed_msgs_preserves_message_order(
        self, mock_expandvars, mock_config_class, mock_comm_class, mock_store_class
    ):
        """Test resend_failed_msgs processes messages in order returned by saved_messages"""
        # Setup mocks
        mock_expandvars.return_value = '/home/user/.cdds_credentials'
        mock_config = Mock()
        mock_config_class.return_value = mock_config

        mock_comm = Mock()
        mock_comm_class.return_value = mock_comm

        mock_store = Mock()
        mock_store_class.return_value = mock_store

        # Create mock messages
        mock_msg1 = Mock()
        mock_msg2 = Mock()
        mock_msg3 = Mock()
        mock_store.saved_messages.return_value = ['msg1', 'msg2', 'msg3']
        mock_store.load_message.side_effect = [mock_msg1, mock_msg2, mock_msg3]

        # Call function
        resend_failed_msgs.resend_failed_msgs(delete_msgs=False)

        # Verify messages were loaded in order
        expected_load_calls = [call('msg1'), call('msg2'), call('msg3')]
        mock_store.load_message.assert_has_calls(expected_load_calls, any_order=False)

        # Verify messages were published in order
        expected_publish_calls = [call(mock_msg1), call(mock_msg2), call(mock_msg3)]
        mock_comm.publish_message.assert_has_calls(expected_publish_calls, any_order=False)

    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.MessageStore')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.Communication')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.config.Config')
    @patch('os.path.expandvars')
    def test_resend_failed_msgs_expandvars_called_correctly(
        self, mock_expandvars, mock_config_class, mock_comm_class, mock_store_class
    ):
        """Test that expandvars is called with correct HOME variable pattern"""
        # Setup mocks
        mock_expandvars.return_value = '/custom/path/.cdds_credentials'
        mock_config = Mock()
        mock_config_class.return_value = mock_config

        mock_comm = Mock()
        mock_comm_class.return_value = mock_comm

        mock_store = Mock()
        mock_store_class.return_value = mock_store
        mock_store.saved_messages.return_value = []

        # Call function
        resend_failed_msgs.resend_failed_msgs(delete_msgs=False)

        # Verify expandvars was called with $HOME pattern
        mock_expandvars.assert_called_once_with('$HOME/.cdds_credentials')

    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.MessageStore')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.Communication')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.config.Config')
    @patch('os.path.expandvars')
    def test_resend_failed_msgs_creates_correct_objects(
        self, mock_expandvars, mock_config_class, mock_comm_class, mock_store_class
    ):
        """Test that Config, Communication, and MessageStore are instantiated correctly"""
        # Setup mocks
        mock_expandvars.return_value = '/home/user/.cdds_credentials'
        mock_config = Mock()
        mock_config_class.return_value = mock_config

        mock_comm = Mock()
        mock_comm_class.return_value = mock_comm

        mock_store = Mock()
        mock_store_class.return_value = mock_store
        mock_store.saved_messages.return_value = []

        # Call function
        resend_failed_msgs.resend_failed_msgs(delete_msgs=True)

        # Verify Config was created with list containing credentials file path
        mock_config_class.assert_called_once()
        call_args = mock_config_class.call_args[0][0]
        assert isinstance(call_args, list)
        assert len(call_args) == 1
        assert call_args[0] == '/home/user/.cdds_credentials'

        # Verify Communication was created with config
        mock_comm_class.assert_called_once_with(mock_config)

        # Verify MessageStore was created with config
        mock_store_class.assert_called_once_with(mock_config)

    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.MessageStore')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.msg.Communication')
    @patch('cdds.deprecated.transfer.resend_failed_msgs.config.Config')
    @patch('os.path.expandvars')
    def test_resend_failed_msgs_deletes_only_after_publish(
        self, mock_expandvars, mock_config_class, mock_comm_class, mock_store_class
    ):
        """Test that messages are deleted only after being published"""
        # Setup mocks
        mock_expandvars.return_value = '/home/user/.cdds_credentials'
        mock_config = Mock()
        mock_config_class.return_value = mock_config

        mock_comm = Mock()
        mock_comm_class.return_value = mock_comm

        mock_store = Mock()
        mock_store_class.return_value = mock_store

        # Track call order
        call_order = []

        def track_publish(msg):
            call_order.append(('publish', msg))

        def track_delete(msg_name):
            call_order.append(('delete', msg_name))

        mock_comm.publish_message.side_effect = track_publish
        mock_store.remove_saved_message.side_effect = track_delete

        # Create mock messages
        mock_msg1 = Mock()
        mock_msg2 = Mock()
        mock_store.saved_messages.return_value = ['msg1', 'msg2']
        mock_store.load_message.side_effect = [mock_msg1, mock_msg2]

        # Call function
        resend_failed_msgs.resend_failed_msgs(delete_msgs=True)

        # Verify order: publish msg1, delete msg1, publish msg2, delete msg2
        assert len(call_order) == 4
        assert call_order[0] == ('publish', mock_msg1)
        assert call_order[1] == ('delete', 'msg1')
        assert call_order[2] == ('publish', mock_msg2)
        assert call_order[3] == ('delete', 'msg2')
