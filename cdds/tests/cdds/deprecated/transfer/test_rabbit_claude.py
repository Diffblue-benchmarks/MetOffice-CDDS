# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.rabbit module.
"""
import pytest
import ssl
import time
from unittest.mock import Mock, patch, MagicMock, call

import pika
import pika.exceptions
from cdds.deprecated.transfer import rabbit


class TestRabbitMqManager:
    """Tests for the RabbitMqManager class"""

    def test_init(self):
        """Test RabbitMqManager initialization"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        assert manager._config == mock_config
        assert manager._section == "rabbit"
        assert manager._exchange == "dds"
        assert manager._connection is None

    def test_start_successful_connection(self):
        """Test start method with successful connection"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        with patch.object(manager, '_start_connection') as mock_start:
            manager.start()
            mock_start.assert_called_once()

    def test_start_authentication_error(self):
        """Test start method with authentication error"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        with patch.object(manager, '_start_connection') as mock_start:
            mock_start.side_effect = pika.exceptions.ProbableAuthenticationError

            # Should not raise, but log warning
            manager.start()
            mock_start.assert_called_once()

    def test_start_connection_error_triggers_reconnect(self):
        """Test start method with connection error triggers reconnect"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        with patch.object(manager, '_start_connection') as mock_start, \
             patch.object(manager, '_polite_reconnect') as mock_reconnect:
            mock_start.side_effect = pika.exceptions.AMQPConnectionError

            manager.start()
            mock_start.assert_called_once()
            mock_reconnect.assert_called_once()

    def test_start_generic_exception(self):
        """Test start method with generic exception"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        with patch.object(manager, '_start_connection') as mock_start:
            mock_start.side_effect = Exception("Test error")

            # Should not raise, but log warning
            manager.start()
            mock_start.assert_called_once()

    def test_quick_start_successful(self):
        """Test quick_start method with successful connection"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        with patch.object(manager, '_start_connection') as mock_start:
            manager.quick_start()
            mock_start.assert_called_once()

    def test_quick_start_with_exception(self):
        """Test quick_start method with exception"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        with patch.object(manager, '_start_connection') as mock_start:
            mock_start.side_effect = Exception("Test error")

            # Should not raise, but log warning
            manager.quick_start()
            mock_start.assert_called_once()

    def test_call_no_connection(self):
        """Test call method when no connection is available"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        mock_callable = Mock()
        mock_callable.queue = Mock()

        result = manager.call(mock_callable)

        assert result is None
        mock_callable.call.assert_not_called()

    def test_call_no_valid_queue(self):
        """Test call method when no valid queue is provided"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        manager._connection = Mock()

        mock_callable = Mock()
        mock_callable.queue = None

        result = manager.call(mock_callable)

        assert result is None
        mock_callable.call.assert_not_called()

    def test_call_successful(self):
        """Test call method with successful execution"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        manager._connection = Mock()

        mock_queue = Mock()
        mock_callable = Mock()
        mock_callable.queue = mock_queue
        mock_callable.call.return_value = "success"

        mock_channel = Mock()

        with patch.object(manager, '_configured_channel', return_value=mock_channel) as mock_config_channel, \
             patch.object(manager, '_close_channel') as mock_close:
            result = manager.call(mock_callable)

            assert result == "success"
            mock_config_channel.assert_called_once_with(mock_queue)
            mock_callable.call.assert_called_once_with(mock_channel, "dds")
            mock_close.assert_called_once_with(mock_channel)

    def test_call_connection_closed_triggers_reconnect(self):
        """Test call method when connection closes during call"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        manager._connection = Mock()

        mock_queue = Mock()
        mock_callable = Mock()
        mock_callable.queue = mock_queue

        with patch.object(manager, '_configured_channel') as mock_config_channel, \
             patch.object(manager, '_polite_reconnect') as mock_reconnect:
            # ConnectionClosed requires reply_code and reply_text
            mock_config_channel.side_effect = pika.exceptions.ConnectionClosed(200, "Normal shutdown")

            result = manager.call(mock_callable)

            assert result is None
            mock_reconnect.assert_called_once()

    def test_call_generic_exception(self):
        """Test call method with generic exception"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        manager._connection = Mock()

        mock_queue = Mock()
        mock_callable = Mock()
        mock_callable.queue = mock_queue

        with patch.object(manager, '_configured_channel') as mock_config_channel:
            mock_config_channel.side_effect = Exception("Test error")

            result = manager.call(mock_callable)

            assert result is None

    def test_stop_with_connection(self):
        """Test stop method when connection exists"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        mock_connection = Mock()
        manager._connection = mock_connection

        manager.stop()

        mock_connection.close.assert_called_once()
        assert manager._connection is None

    def test_stop_without_connection(self):
        """Test stop method when no connection exists"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        manager._connection = None

        # Should not raise
        manager.stop()
        assert manager._connection is None

    def test_stop_with_exception(self):
        """Test stop method when exception occurs during close"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        mock_connection = Mock()
        mock_connection.close.side_effect = Exception("Test error")
        manager._connection = mock_connection

        # Should not raise
        manager.stop()
        assert manager._connection is None

    def test_start_connection_when_already_connected(self):
        """Test _start_connection when already connected"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)
        manager._connection = Mock()

        with patch('pika.BlockingConnection') as mock_pika:
            manager._start_connection()
            # Should not create a new connection
            mock_pika.assert_not_called()

    def test_start_connection_creates_new_connection(self):
        """Test _start_connection creates new connection"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        mock_params = Mock()
        mock_connection = Mock()

        with patch.object(manager, '_connection_parameters', return_value=mock_params), \
             patch('pika.BlockingConnection', return_value=mock_connection) as mock_pika:
            manager._start_connection()

            mock_pika.assert_called_once_with(mock_params)
            assert manager._connection == mock_connection

    def test_connection_parameters_plain(self):
        """Test _connection_parameters with plain connection"""
        mock_config = Mock()
        mock_config.optional_attr.return_value = True
        manager = rabbit.RabbitMqManager(mock_config)

        mock_params = Mock()
        with patch.object(manager, '_plain_connection_config', return_value=mock_params) as mock_plain:
            result = manager._connection_parameters()

            assert result == mock_params
            mock_plain.assert_called_once()

    def test_connection_parameters_secure(self):
        """Test _connection_parameters with secure connection"""
        mock_config = Mock()
        mock_config.optional_attr.return_value = False
        manager = rabbit.RabbitMqManager(mock_config)

        mock_params = Mock()
        with patch.object(manager, '_secure_connection_config', return_value=mock_params) as mock_secure:
            result = manager._connection_parameters()

            assert result == mock_params
            mock_secure.assert_called_once()

    def test_plain_connection_config(self):
        """Test _plain_connection_config creates correct parameters"""
        mock_config = Mock()
        mock_config.attr.side_effect = lambda section, key: {
            ("rabbit", "userid"): "testuser",
            ("rabbit", "password"): "testpass",
            ("rabbit", "host"): "localhost",
            ("rabbit", "port"): "5672",
            ("rabbit", "vhost"): "/"
        }[(section, key)]

        manager = rabbit.RabbitMqManager(mock_config)

        with patch('pika.credentials.PlainCredentials') as mock_creds, \
             patch('pika.ConnectionParameters') as mock_params:
            mock_creds_instance = Mock()
            mock_creds.return_value = mock_creds_instance

            manager._plain_connection_config()

            mock_creds.assert_called_once_with("testuser", "testpass")
            mock_params.assert_called_once_with(
                "localhost", 5672, "/", credentials=mock_creds_instance
            )

    def test_secure_connection_config(self):
        """Test _secure_connection_config creates correct parameters"""
        mock_config = Mock()
        mock_config.attr.side_effect = lambda section, key: {
            ("rabbit", "cacert"): "/path/to/ca.crt",
            ("rabbit", "client_cert"): "/path/to/client.crt",
            ("rabbit", "client_key"): "/path/to/client.key",
            ("rabbit", "host"): "localhost",
            ("rabbit", "port"): "5671",
            ("rabbit", "vhost"): "/"
        }[(section, key)]

        manager = rabbit.RabbitMqManager(mock_config)

        with patch('pika.credentials.ExternalCredentials') as mock_creds, \
             patch('pika.ConnectionParameters') as mock_params:
            mock_creds_instance = Mock()
            mock_creds.return_value = mock_creds_instance

            manager._secure_connection_config()

            mock_creds.assert_called_once_with()

            # Verify ssl_options structure
            call_args = mock_params.call_args
            assert call_args[0] == ("localhost", 5671, "/")
            assert call_args[1]["credentials"] == mock_creds_instance
            assert call_args[1]["ssl"] is True
            ssl_options = call_args[1]["ssl_options"]
            assert ssl_options["ca_certs"] == "/path/to/ca.crt"
            assert ssl_options["certfile"] == "/path/to/client.crt"
            assert ssl_options["keyfile"] == "/path/to/client.key"
            assert ssl_options["cert_reqs"] == ssl.CERT_REQUIRED
            assert ssl_options["server_side"] is False

    def test_common_connection_config(self):
        """Test _common_connection_config returns host, port, vhost"""
        mock_config = Mock()
        mock_config.attr.side_effect = lambda section, key: {
            ("rabbit", "host"): "testhost",
            ("rabbit", "port"): "1234",
            ("rabbit", "vhost"): "/testvhost"
        }[(section, key)]

        manager = rabbit.RabbitMqManager(mock_config)

        host, port, vhost = manager._common_connection_config()

        assert host == "testhost"
        assert port == 1234
        assert vhost == "/testvhost"

    def test_polite_reconnect_successful_on_first_try(self):
        """Test _polite_reconnect succeeds on first attempt"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        mock_params = Mock()
        mock_connection = Mock()

        with patch.object(manager, '_connection_parameters', return_value=mock_params), \
             patch('pika.BlockingConnection', return_value=mock_connection) as mock_pika:
            manager._polite_reconnect()

            mock_pika.assert_called_once_with(mock_params)
            assert manager._connection == mock_connection

    def test_polite_reconnect_succeeds_after_retries(self):
        """Test _polite_reconnect succeeds after multiple retries"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        mock_params = Mock()
        mock_connection = Mock()

        with patch.object(manager, '_connection_parameters', return_value=mock_params), \
             patch('pika.BlockingConnection') as mock_pika, \
             patch('time.sleep') as mock_sleep:
            # Fail twice, then succeed
            mock_pika.side_effect = [
                pika.exceptions.AMQPConnectionError,
                pika.exceptions.AMQPConnectionError,
                mock_connection
            ]

            manager._polite_reconnect()

            assert manager._connection == mock_connection
            assert mock_pika.call_count == 3
            assert mock_sleep.call_count == 2

    def test_polite_reconnect_fails_after_max_attempts(self):
        """Test _polite_reconnect gives up after 5 attempts"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        mock_params = Mock()

        with patch.object(manager, '_connection_parameters', return_value=mock_params), \
             patch('pika.BlockingConnection') as mock_pika, \
             patch('time.sleep') as mock_sleep:
            mock_pika.side_effect = pika.exceptions.AMQPConnectionError

            manager._polite_reconnect()

            assert manager._connection is None
            assert mock_pika.call_count == 5
            assert mock_sleep.call_count == 5

    def test_polite_reconnect_stops_on_non_connection_error(self):
        """Test _polite_reconnect stops on non-AMQPConnectionError exception"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        mock_params = Mock()

        with patch.object(manager, '_connection_parameters', return_value=mock_params), \
             patch('pika.BlockingConnection') as mock_pika, \
             patch('time.sleep') as mock_sleep:
            mock_pika.side_effect = Exception("Unexpected error")

            manager._polite_reconnect()

            assert manager._connection is None
            assert mock_pika.call_count == 1
            mock_sleep.assert_not_called()

    def test_configured_channel(self):
        """Test _configured_channel creates and configures channel"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        mock_connection = Mock()
        mock_channel = Mock()
        mock_connection.channel.return_value = mock_channel
        manager._connection = mock_connection

        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"

        result = manager._configured_channel(mock_queue)

        assert result == mock_channel
        mock_connection.channel.assert_called_once()
        mock_channel.exchange_declare.assert_called_once_with(
            exchange="dds", exchange_type="direct", durable=True
        )
        mock_channel.queue_declare.assert_called_once_with(
            queue="test.queue", durable=True
        )
        mock_channel.queue_bind.assert_called_once_with(
            exchange="dds", queue="test.queue", routing_key="test.queue"
        )

    def test_close_channel_successful(self):
        """Test _close_channel closes channel successfully"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        mock_channel = Mock()

        manager._close_channel(mock_channel)

        mock_channel.close.assert_called_once()

    def test_close_channel_with_exception(self):
        """Test _close_channel handles exception during close"""
        mock_config = Mock()
        manager = rabbit.RabbitMqManager(mock_config)

        mock_channel = Mock()
        mock_channel.close.side_effect = Exception("Close error")

        # Should not raise
        manager._close_channel(mock_channel)


class TestChannelCallable:
    """Tests for the ChannelCallable abstract base class"""

    def test_channel_callable_is_abstract(self):
        """Test that ChannelCallable cannot be instantiated directly"""
        # ChannelCallable is an abstract base class
        with pytest.raises(TypeError):
            rabbit.ChannelCallable()

    def test_channel_callable_call_not_implemented(self):
        """Test that call method must be implemented by subclasses"""
        # Create a minimal subclass that doesn't implement call
        class IncompleteCallable(rabbit.ChannelCallable):
            pass

        # Should not be able to instantiate
        with pytest.raises(TypeError):
            IncompleteCallable()


class TestGetFirst:
    """Tests for the GetFirst class"""

    def test_init(self):
        """Test GetFirst initialization"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"

        get_first = rabbit.GetFirst(mock_queue)

        assert get_first.queue == mock_queue
        assert get_first._queue_name == "test.queue"

    def test_call_with_message(self):
        """Test call method when message is available"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        get_first = rabbit.GetFirst(mock_queue)

        mock_channel = Mock()
        mock_method_frame = Mock()
        mock_properties = Mock()
        mock_body = b"test message"
        mock_channel.basic_get.return_value = (mock_method_frame, mock_properties, mock_body)

        result = get_first.call(mock_channel, "dds")

        assert result == (mock_method_frame, mock_body)
        mock_channel.basic_get.assert_called_once_with(queue="test.queue")

    def test_call_without_message(self):
        """Test call method when no message is available"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        get_first = rabbit.GetFirst(mock_queue)

        mock_channel = Mock()
        mock_channel.basic_get.return_value = (None, None, None)

        result = get_first.call(mock_channel, "dds")

        assert result is None
        mock_channel.basic_get.assert_called_once_with(queue="test.queue")


class TestGetAll:
    """Tests for the GetAll class"""

    def test_init(self):
        """Test GetAll initialization"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"

        get_all = rabbit.GetAll(mock_queue)

        assert get_all.queue == mock_queue
        assert get_all._queue_name == "test.queue"

    def test_call_with_multiple_messages(self):
        """Test call method with multiple messages available"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        get_all = rabbit.GetAll(mock_queue)

        mock_channel = Mock()
        mock_method_frame1 = Mock()
        mock_method_frame2 = Mock()
        mock_body1 = b"message 1"
        mock_body2 = b"message 2"

        # Return two messages, then None
        mock_channel.basic_get.side_effect = [
            (mock_method_frame1, Mock(), mock_body1),
            (mock_method_frame2, Mock(), mock_body2),
            (None, None, None)
        ]

        result = get_all.call(mock_channel, "dds")

        assert len(result) == 2
        assert result[0] == (mock_method_frame1, mock_body1)
        assert result[1] == (mock_method_frame2, mock_body2)
        assert mock_channel.basic_get.call_count == 3

    def test_call_with_no_messages(self):
        """Test call method when no messages are available"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        get_all = rabbit.GetAll(mock_queue)

        mock_channel = Mock()
        mock_channel.basic_get.return_value = (None, None, None)

        result = get_all.call(mock_channel, "dds")

        assert result == []
        mock_channel.basic_get.assert_called_once_with(queue="test.queue")


class TestPersistentPublish:
    """Tests for the PersistentPublish class"""

    def test_init(self):
        """Test PersistentPublish initialization"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        body = "test message body"

        publisher = rabbit.PersistentPublish(mock_queue, body)

        assert publisher.queue == mock_queue
        assert publisher._queue_name == "test.queue"
        assert publisher._body == body

    def test_call_successful_publish(self):
        """Test call method with successful publish"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        body = "test message body"
        publisher = rabbit.PersistentPublish(mock_queue, body)

        mock_channel = Mock()

        result = publisher.call(mock_channel, "dds")

        assert result is True
        mock_channel.confirm_delivery.assert_called_once()
        mock_channel.basic_publish.assert_called_once()

        # Check basic_publish arguments
        call_args = mock_channel.basic_publish.call_args
        assert call_args[1]["exchange"] == "dds"
        assert call_args[1]["routing_key"] == "test.queue"
        assert call_args[1]["body"] == body
        assert call_args[1]["mandatory"] is True
        assert call_args[1]["properties"].delivery_mode == 2

    def test_call_unroutable_error(self):
        """Test call method when message is unroutable"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        body = "test message body"
        publisher = rabbit.PersistentPublish(mock_queue, body)

        mock_channel = Mock()
        mock_channel.basic_publish.side_effect = pika.exceptions.UnroutableError([])

        result = publisher.call(mock_channel, "dds")

        assert result is False
        mock_channel.confirm_delivery.assert_called_once()


class TestAckMessage:
    """Tests for the AckMessage class"""

    def test_init(self):
        """Test AckMessage initialization"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        delivery_tag = 123

        ack_message = rabbit.AckMessage(mock_queue, delivery_tag)

        assert ack_message.queue == mock_queue
        assert ack_message._queue_name == "test.queue"
        assert ack_message._delivery_tag == 123

    def test_call_finds_and_acks_message(self):
        """Test call method finds and acknowledges matching message"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        delivery_tag = 456
        ack_message = rabbit.AckMessage(mock_queue, delivery_tag)

        mock_channel = Mock()
        mock_method_frame1 = Mock()
        mock_method_frame1.delivery_tag = 123
        mock_method_frame2 = Mock()
        mock_method_frame2.delivery_tag = 456  # This is the one we want

        # Return two messages, second one matches our delivery tag
        mock_channel.basic_get.side_effect = [
            (mock_method_frame1, Mock(), b"msg1"),
            (mock_method_frame2, Mock(), b"msg2")
        ]

        ack_message.call(mock_channel, "dds")

        assert mock_channel.basic_get.call_count == 2
        mock_channel.basic_ack.assert_called_once_with(delivery_tag=456)

    def test_call_message_not_found(self):
        """Test call method when message is not found in queue"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        delivery_tag = 999
        ack_message = rabbit.AckMessage(mock_queue, delivery_tag)

        mock_channel = Mock()
        mock_method_frame = Mock()
        mock_method_frame.delivery_tag = 123

        # Return one message that doesn't match, then None
        mock_channel.basic_get.side_effect = [
            (mock_method_frame, Mock(), b"msg1"),
            (None, None, None)
        ]

        ack_message.call(mock_channel, "dds")

        assert mock_channel.basic_get.call_count == 2
        mock_channel.basic_ack.assert_not_called()

    def test_call_empty_queue(self):
        """Test call method when queue is empty"""
        mock_queue = Mock()
        mock_queue.queue_name = "test.queue"
        delivery_tag = 123
        ack_message = rabbit.AckMessage(mock_queue, delivery_tag)

        mock_channel = Mock()
        mock_channel.basic_get.return_value = (None, None, None)

        ack_message.call(mock_channel, "dds")

        mock_channel.basic_get.assert_called_once_with(queue="test.queue")
        mock_channel.basic_ack.assert_not_called()
