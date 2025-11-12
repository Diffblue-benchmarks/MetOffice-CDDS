# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.msg module.
"""
import pytest
import json
import os
import tempfile
import shutil
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock, call

from cdds.deprecated.transfer import msg


class TestMessage:
    """Tests for the Message class"""

    def test_sort_messages_single_list(self):
        """Test sort_messages with a single list of messages"""
        # Create messages with different published timestamps
        content1 = {"data": "test1", "published": "20250101T120000Z"}
        content2 = {"data": "test2", "published": "20250101T100000Z"}
        content3 = {"data": "test3", "published": "20250101T140000Z"}

        msg1 = msg.MooseMessage(content=content1)
        msg2 = msg.MooseMessage(content=content2)
        msg3 = msg.MooseMessage(content=content3)

        unsorted = [msg1, msg2, msg3]
        sorted_msgs = msg.Message.sort_messages(unsorted)

        # Should be sorted by published date (oldest first)
        assert sorted_msgs[0] == msg2  # 10:00
        assert sorted_msgs[1] == msg1  # 12:00
        assert sorted_msgs[2] == msg3  # 14:00

    def test_sort_messages_multiple_lists(self):
        """Test sort_messages with multiple lists of messages"""
        content1 = {"data": "test1", "published": "20250101T120000Z"}
        content2 = {"data": "test2", "published": "20250101T100000Z"}
        content3 = {"data": "test3", "published": "20250101T140000Z"}

        msg1 = msg.MooseMessage(content=content1)
        msg2 = msg.MooseMessage(content=content2)
        msg3 = msg.MooseMessage(content=content3)

        list1 = [msg1]
        list2 = [msg3]
        list3 = [msg2]

        sorted_msgs = msg.Message.sort_messages(list1, list2, list3)

        assert sorted_msgs[0] == msg2
        assert sorted_msgs[1] == msg1
        assert sorted_msgs[2] == msg3

    def test_sort_messages_without_published_date_raises_error(self):
        """Test sort_messages raises ValueError if message lacks published date"""
        content = {"data": "test"}
        msg1 = msg.MooseMessage(content=content)

        with pytest.raises(ValueError, match="Message must have been published"):
            msg.Message.sort_messages([msg1])

    def test_sortable_with_published_date(self):
        """Test sortable returns published date when available"""
        content = {"data": "test", "published": "20250101T120000Z"}
        message = msg.MooseMessage(content=content)

        key = msg.Message.sortable(message)
        assert isinstance(key, datetime)
        assert key == datetime.strptime("20250101T120000Z", msg.Message.TS_FMT)

    def test_sortable_without_published_date_raises_error(self):
        """Test sortable raises ValueError if message lacks published date"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        with pytest.raises(ValueError, match="Message must have been published"):
            msg.Message.sortable(message)

    def test_init_with_content(self):
        """Test Message initialization with content dict"""
        content = {"data": "test", "value": 42}
        message = msg.MooseMessage(content=content)

        assert message.content == content
        assert message.body == json.dumps(content)
        assert message.delivery_tag is None

    def test_init_with_body(self):
        """Test Message initialization with JSON body"""
        content = {"data": "test", "value": 42}
        body = json.dumps(content)
        message = msg.MooseMessage(body=body)

        assert message.body == body
        assert message.content == content
        assert message.delivery_tag is None

    def test_init_with_both_content_and_body_raises_error(self):
        """Test Message initialization with both content and body raises ValueError"""
        content = {"data": "test"}
        body = json.dumps(content)

        with pytest.raises(ValueError, match="Need only one of content or body"):
            msg.MooseMessage(content=content, body=body)

    def test_init_with_neither_content_nor_body_raises_error(self):
        """Test Message initialization without content or body raises ValueError"""
        with pytest.raises(ValueError, match="Need content or body"):
            msg.MooseMessage()

    def test_queue_prefix_raises_not_implemented(self):
        """Test queue_prefix raises NotImplementedError for base Message class"""
        # Need to create a concrete subclass for testing
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)
        # Base Message would raise NotImplementedError, but MooseMessage implements it
        # Let's create a minimal Message subclass for this test

        class TestMessage(msg.Message):
            TYPE = "test"

        test_msg = TestMessage(content=content)
        with pytest.raises(NotImplementedError):
            test_msg.queue_prefix()

    def test_queue_suffix_raises_not_implemented(self):
        """Test queue_suffix raises NotImplementedError for base Message class"""
        class TestMessage(msg.Message):
            TYPE = "test"

        content = {"data": "test"}
        test_msg = TestMessage(content=content)
        with pytest.raises(NotImplementedError):
            test_msg.queue_suffix()

    def test_queue_returns_queue_object(self):
        """Test queue returns a Queue object"""
        content = {"mip_era": "CMIP6", "state": "available"}
        message = msg.MooseMessage(content=content)

        queue = message.queue()
        assert isinstance(queue, msg.Queue)
        assert queue.prefix == "moose"
        assert queue.suffix == "CMIP6_available"

    def test_add_published_ts(self):
        """Test add_published_ts adds a timestamp to the message"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        assert "published" not in message.content

        message.add_published_ts()

        assert "published" in message.content
        # Verify the timestamp format
        ts = message.content["published"]
        # Should be parseable as a timestamp
        parsed = datetime.strptime(ts, msg.Message.TS_FMT)
        assert isinstance(parsed, datetime)

    def test_timeless_content(self):
        """Test timeless_content returns content without published timestamp"""
        content = {"data": "test", "value": 42, "published": "20250101T120000Z"}
        message = msg.MooseMessage(content=content)

        timeless = message.timeless_content()

        assert "published" not in timeless
        assert timeless["data"] == "test"
        assert timeless["value"] == 42
        assert timeless["type"] == "moose"

    def test_timeless_content_without_published_date(self):
        """Test timeless_content works when no published date exists"""
        content = {"data": "test", "value": 42}
        message = msg.MooseMessage(content=content)

        timeless = message.timeless_content()

        assert "published" not in timeless
        assert timeless["data"] == "test"
        assert timeless["value"] == 42

    def test_type_property(self):
        """Test type property returns the message TYPE"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        assert message.type == "moose"

    def test_published_property_with_published_date(self):
        """Test published property returns datetime when published date exists"""
        content = {"data": "test", "published": "20250101T120000Z"}
        message = msg.MooseMessage(content=content)

        published = message.published
        assert isinstance(published, datetime)
        assert published == datetime.strptime("20250101T120000Z", msg.Message.TS_FMT)

    def test_published_property_without_published_date(self):
        """Test published property returns None when no published date"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        assert message.published is None

    def test_eq_same_content(self):
        """Test __eq__ returns True for messages with same timeless content"""
        content1 = {"data": "test", "published": "20250101T120000Z"}
        content2 = {"data": "test", "published": "20250101T140000Z"}

        msg1 = msg.MooseMessage(content=content1)
        msg2 = msg.MooseMessage(content=content2)

        # Should be equal because timeless content is the same
        assert msg1 == msg2

    def test_eq_different_content(self):
        """Test __eq__ returns False for messages with different content"""
        content1 = {"data": "test1"}
        content2 = {"data": "test2"}

        msg1 = msg.MooseMessage(content=content1)
        msg2 = msg.MooseMessage(content=content2)

        assert not (msg1 == msg2)

    def test_eq_different_types(self):
        """Test __eq__ returns False when comparing with non-Message object"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        assert not (message == "not a message")
        assert not (message == 42)
        assert not (message == None)

    def test_ne(self):
        """Test __ne__ returns opposite of __eq__"""
        content1 = {"data": "test"}
        content2 = {"data": "test"}
        content3 = {"data": "different"}

        msg1 = msg.MooseMessage(content=content1)
        msg2 = msg.MooseMessage(content=content2)
        msg3 = msg.MooseMessage(content=content3)

        assert not (msg1 != msg2)
        assert msg1 != msg3

    def test_str(self):
        """Test __str__ returns string representation of message"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)
        message.delivery_tag = "tag123"

        result = str(message)
        assert "content:" in result
        assert "delivery_tag:" in result
        assert "tag123" in result


class TestMooseMessage:
    """Tests for the MooseMessage class"""

    def test_init_with_content(self):
        """Test MooseMessage initialization with content"""
        content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
        message = msg.MooseMessage(content=content)

        assert message.content == content
        assert message.dataset_id == "test.dataset"

    def test_init_with_content_without_dataset_id(self):
        """Test MooseMessage initialization with content lacking dataset_id"""
        content = {"mip_era": "CMIP6", "state": "available"}
        message = msg.MooseMessage(content=content)

        assert message.dataset_id is None

    def test_init_with_body(self):
        """Test MooseMessage initialization with body"""
        content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
        body = json.dumps(content)
        message = msg.MooseMessage(body=body)

        assert message.dataset_id == "test.dataset"

    def test_type_property(self):
        """Test MooseMessage TYPE is 'moose'"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        assert message.TYPE == "moose"
        assert message.type == "moose"

    def test_queue_prefix(self):
        """Test queue_prefix returns 'moose'"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        assert message.queue_prefix() == "moose"

    def test_queue_suffix(self):
        """Test queue_suffix returns mip_era_state format"""
        content = {"mip_era": "CMIP6", "state": "available"}
        message = msg.MooseMessage(content=content)

        assert message.queue_suffix() == "CMIP6_available"

    def test_queue_suffix_withdrawn(self):
        """Test queue_suffix with withdrawn state"""
        content = {"mip_era": "CMIP6", "state": "withdrawn"}
        message = msg.MooseMessage(content=content)

        assert message.queue_suffix() == "CMIP6_withdrawn"

    def test_facets_property(self):
        """Test facets property returns facets dict"""
        facets = {"mip": "CMIP", "experiment": "historical"}
        content = {"facets": facets}
        message = msg.MooseMessage(content=content)

        assert message.facets == facets

    def test_facets_property_missing(self):
        """Test facets property returns None when facets not in content"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        assert message.facets is None

    def test_moose_dir_property(self):
        """Test moose_dir property returns mass_dir"""
        content = {"mass_dir": "/mass/path/to/data"}
        message = msg.MooseMessage(content=content)

        assert message.moose_dir == "/mass/path/to/data"

    def test_moose_dir_property_missing(self):
        """Test moose_dir property returns None when mass_dir not in content"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        assert message.moose_dir is None

    def test_mip_property(self):
        """Test mip property returns mip from facets"""
        facets = {"mip": "CMIP", "experiment": "historical"}
        content = {"facets": facets}
        message = msg.MooseMessage(content=content)

        assert message.mip == "CMIP"

    def test_mip_property_missing_from_facets(self):
        """Test mip property returns None when mip not in facets"""
        facets = {"experiment": "historical"}
        content = {"facets": facets}
        message = msg.MooseMessage(content=content)

        assert message.mip is None

    def test_mip_property_no_facets(self):
        """Test mip property raises TypeError when facets not in content"""
        content = {"data": "test"}
        message = msg.MooseMessage(content=content)

        # The actual implementation has a bug - it doesn't check if facets is None
        # before trying to access it with ["mip"]
        with pytest.raises(TypeError):
            _ = message.mip


class TestAdminMessage:
    """Tests for the AdminMessage class"""

    def test_critical_factory_method(self):
        """Test critical factory method creates critical admin message"""
        message = msg.AdminMessage.critical("System error", "Restart service")

        assert isinstance(message, msg.AdminMessage)
        assert message.description == "System error"
        assert message.action == "Restart service"
        assert message.level == "critical"

    def test_info_factory_method(self):
        """Test info factory method creates info admin message"""
        message = msg.AdminMessage.info("Notification", "Review logs")

        assert isinstance(message, msg.AdminMessage)
        assert message.description == "Notification"
        assert message.action == "Review logs"
        assert message.level == "info"

    def test_queue_prefix(self):
        """Test queue_prefix returns 'admin'"""
        message = msg.AdminMessage.critical("Test", "Action")

        # Note: queue_prefix has 'self' parameter but is decorated with @staticmethod
        # This is a bug in the code, but we test as-is
        assert message.queue_prefix(None) == "admin"

    def test_init_with_content(self):
        """Test AdminMessage initialization with content"""
        content = {"description": "Test", "action": "Do something", "level": "critical"}
        message = msg.AdminMessage(content=content)

        assert message.content == content
        assert message.description == "Test"
        assert message.action == "Do something"
        assert message.level == "critical"

    def test_init_with_body(self):
        """Test AdminMessage initialization with body"""
        content = {"description": "Test", "action": "Do something", "level": "info"}
        body = json.dumps(content)
        message = msg.AdminMessage(body=body)

        assert message.description == "Test"
        assert message.action == "Do something"
        assert message.level == "info"

    def test_type_property(self):
        """Test AdminMessage TYPE is 'admin'"""
        message = msg.AdminMessage.critical("Test", "Action")

        assert message.TYPE == "admin"
        assert message.type == "admin"

    def test_queue_suffix_critical(self):
        """Test queue_suffix returns level for critical message"""
        message = msg.AdminMessage.critical("Test", "Action")

        assert message.queue_suffix() == "critical"

    def test_queue_suffix_info(self):
        """Test queue_suffix returns level for info message"""
        message = msg.AdminMessage.info("Test", "Action")

        assert message.queue_suffix() == "info"

    def test_is_critical_true(self):
        """Test is_critical returns True for critical messages"""
        message = msg.AdminMessage.critical("Test", "Action")

        assert message.is_critical() is True

    def test_is_critical_false(self):
        """Test is_critical returns False for non-critical messages"""
        message = msg.AdminMessage.info("Test", "Action")

        assert message.is_critical() is False

    def test_is_info_true(self):
        """Test is_info returns True for info messages"""
        message = msg.AdminMessage.info("Test", "Action")

        assert message.is_info() is True

    def test_is_info_false(self):
        """Test is_info returns False for non-info messages"""
        message = msg.AdminMessage.critical("Test", "Action")

        assert message.is_info() is False

    def test_description_property(self):
        """Test description property returns description"""
        message = msg.AdminMessage.critical("Error occurred", "Fix it")

        assert message.description == "Error occurred"

    def test_action_property(self):
        """Test action property returns action"""
        message = msg.AdminMessage.critical("Error occurred", "Fix it")

        assert message.action == "Fix it"

    def test_level_property(self):
        """Test level property returns level"""
        message = msg.AdminMessage.critical("Test", "Action")
        assert message.level == "critical"

        message = msg.AdminMessage.info("Test", "Action")
        assert message.level == "info"


class TestQueue:
    """Tests for the Queue class"""

    def test_known_with_valid_moose_queue(self):
        """Test known returns True for valid moose queue"""
        assert msg.Queue.known("moose", "CMIP6_available") is True
        assert msg.Queue.known("moose", "CMIP6_withdrawn") is True

    def test_known_with_valid_admin_queue(self):
        """Test known returns True for valid admin queue"""
        assert msg.Queue.known("admin", "critical") is True
        assert msg.Queue.known("admin", "info") is True

    def test_known_with_invalid_prefix(self):
        """Test known returns False for invalid prefix"""
        assert msg.Queue.known("invalid", "available") is False

    def test_known_with_invalid_suffix(self):
        """Test known returns False for invalid suffix"""
        assert msg.Queue.known("moose", "invalid_suffix") is False

    def test_known_with_both_invalid(self):
        """Test known returns False when both prefix and suffix are invalid"""
        assert msg.Queue.known("invalid", "invalid") is False

    def test_known_type_with_valid_prefix(self):
        """Test known_type returns True for valid prefix"""
        assert msg.Queue.known_type("moose") is True
        assert msg.Queue.known_type("admin") is True

    def test_known_type_with_invalid_prefix(self):
        """Test known_type returns False for invalid prefix"""
        assert msg.Queue.known_type("invalid") is False

    def test_msg_type_for_moose(self):
        """Test msg_type returns MooseMessage class for moose prefix"""
        result = msg.Queue.msg_type("moose")
        assert result == msg.MooseMessage

    def test_msg_type_for_admin(self):
        """Test msg_type returns AdminMessage class for admin prefix"""
        result = msg.Queue.msg_type("admin")
        assert result == msg.AdminMessage

    def test_msg_type_for_invalid(self):
        """Test msg_type returns None for invalid prefix"""
        result = msg.Queue.msg_type("invalid")
        assert result is None

    def test_is_valid_with_valid_queue_name(self):
        """Test is_valid returns True for valid queue name"""
        assert msg.Queue.is_valid("moose.CMIP6_available") is True
        assert msg.Queue.is_valid("admin.critical") is True

    def test_is_valid_with_invalid_queue_name(self):
        """Test is_valid returns False for invalid queue name"""
        assert msg.Queue.is_valid("invalid.suffix") is False
        assert msg.Queue.is_valid("moose.invalid") is False

    def test_is_valid_with_malformed_queue_name(self):
        """Test is_valid returns False for malformed queue name"""
        assert msg.Queue.is_valid("no_separator") is False
        assert msg.Queue.is_valid("too.many.separators") is False
        assert msg.Queue.is_valid("") is False

    def test_init(self):
        """Test Queue initialization"""
        queue = msg.Queue("moose", "CMIP6_available")

        assert queue.prefix == "moose"
        assert queue.suffix == "CMIP6_available"

    def test_queue_name_with_valid_queue(self):
        """Test queue_name property returns valid queue name"""
        queue = msg.Queue("moose", "CMIP6_available")

        assert queue.queue_name == "moose.CMIP6_available"

    def test_queue_name_with_invalid_queue(self):
        """Test queue_name property returns None for invalid queue"""
        queue = msg.Queue("invalid", "suffix")

        assert queue.queue_name is None

    def test_message_class_for_moose_queue(self):
        """Test message_class returns MooseMessage for moose queue"""
        queue = msg.Queue("moose", "CMIP6_available")

        assert queue.message_class() == msg.MooseMessage

    def test_message_class_for_admin_queue(self):
        """Test message_class returns AdminMessage for admin queue"""
        queue = msg.Queue("admin", "critical")

        assert queue.message_class() == msg.AdminMessage

    def test_message_class_for_invalid_queue(self):
        """Test message_class returns None for invalid queue"""
        queue = msg.Queue("invalid", "suffix")

        assert queue.message_class() is None


class TestCommunication:
    """Tests for the Communication class"""

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    def test_init(self, mock_rabbit_mgr_class):
        """Test Communication initialization"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        mock_rabbit_mgr_class.assert_called_once_with(mock_config)
        mock_rabbit_mgr.start.assert_called_once()
        assert comm._config == mock_config
        assert comm._rabbit_mgr == mock_rabbit_mgr

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.rabbit.PersistentPublish')
    def test_publish_message_success(self, mock_persistent_publish_class, mock_rabbit_mgr_class):
        """Test publish_message successfully publishes message"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr.call.return_value = True
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
        message = msg.MooseMessage(content=content)

        result = comm.publish_message(message)

        # Message should have been published
        assert result == message
        assert "published" in message.content
        mock_rabbit_mgr.call.assert_called_once()

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.rabbit.PersistentPublish')
    def test_publish_message_with_custom_queue(self, mock_persistent_publish_class, mock_rabbit_mgr_class):
        """Test publish_message with custom queue"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr.call.return_value = True
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
        message = msg.MooseMessage(content=content)
        custom_queue = msg.Queue("moose", "CMIP6_withdrawn")

        result = comm.publish_message(message, queue=custom_queue)

        assert result == message
        mock_rabbit_mgr.call.assert_called_once()

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    def test_publish_message_without_dataset_id_raises_error(self, mock_rabbit_mgr_class):
        """Test publish_message raises error for MooseMessage without dataset_id"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        content = {"mip_era": "CMIP6", "state": "available"}
        message = msg.MooseMessage(content=content)

        with pytest.raises(RuntimeError, match="Cannot send message about data without a dataset_id"):
            comm.publish_message(message)

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.MessageStore')
    def test_publish_message_failure_stores_message(self, mock_message_store_class, mock_rabbit_mgr_class):
        """Test publish_message stores message locally when publication fails"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr.call.return_value = False  # Simulate failure
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        mock_message_store = Mock()
        mock_message_store_class.return_value = mock_message_store

        comm = msg.Communication(mock_config)

        content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
        message = msg.MooseMessage(content=content)

        result = comm.publish_message(message)

        # Message should have been stored locally
        assert result == message
        mock_message_store_class.assert_called_once_with(mock_config)
        mock_message_store.store_message.assert_called_once_with(message)

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.rabbit.GetFirst')
    def test_get_first_matching_message_success(self, mock_get_first_class, mock_rabbit_mgr_class):
        """Test get_first_matching_message returns first message from queue"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()

        # Simulate message retrieval
        mock_method_frame = Mock()
        mock_method_frame.delivery_tag = "tag123"
        content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
        body = json.dumps(content)
        mock_rabbit_mgr.call.return_value = (mock_method_frame, body)

        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        queue = msg.Queue("moose", "CMIP6_available")
        result = comm.get_first_matching_message(queue)

        assert isinstance(result, msg.MooseMessage)
        assert result.delivery_tag == "tag123"
        assert result.content["mip_era"] == "CMIP6"

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.rabbit.GetFirst')
    def test_get_first_matching_message_no_messages(self, mock_get_first_class, mock_rabbit_mgr_class):
        """Test get_first_matching_message returns None when no messages"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr.call.return_value = None  # No messages
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        queue = msg.Queue("moose", "CMIP6_available")
        result = comm.get_first_matching_message(queue)

        assert result is None

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.rabbit.GetAll')
    def test_get_all_messages_success(self, mock_get_all_class, mock_rabbit_mgr_class):
        """Test get_all_messages returns all messages from queue"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()

        # Simulate multiple messages
        mock_method_frame1 = Mock()
        mock_method_frame1.delivery_tag = "tag1"
        content1 = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset1"}
        body1 = json.dumps(content1)

        mock_method_frame2 = Mock()
        mock_method_frame2.delivery_tag = "tag2"
        content2 = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset2"}
        body2 = json.dumps(content2)

        mock_rabbit_mgr.call.return_value = [
            (mock_method_frame1, body1),
            (mock_method_frame2, body2)
        ]

        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        queue = msg.Queue("moose", "CMIP6_available")
        result = comm.get_all_messages(queue)

        assert len(result) == 2
        assert all(isinstance(m, msg.MooseMessage) for m in result)
        assert result[0].delivery_tag == "tag1"
        assert result[1].delivery_tag == "tag2"

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.rabbit.GetAll')
    def test_get_all_messages_empty(self, mock_get_all_class, mock_rabbit_mgr_class):
        """Test get_all_messages returns empty list when no messages"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr.call.return_value = None  # No messages
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        queue = msg.Queue("moose", "CMIP6_available")
        result = comm.get_all_messages(queue)

        assert result == []

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.rabbit.AckMessage')
    def test_remove_message(self, mock_ack_message_class, mock_rabbit_mgr_class):
        """Test remove_message removes message from queue"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr.call.return_value = True
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        comm = msg.Communication(mock_config)

        content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
        message = msg.MooseMessage(content=content)
        message.delivery_tag = "tag123"

        queue = msg.Queue("moose", "CMIP6_available")
        result = comm.remove_message(queue, message)

        assert result is True
        mock_rabbit_mgr.call.assert_called_once()

    @patch('cdds.deprecated.transfer.msg.rabbit.RabbitMqManager')
    @patch('cdds.deprecated.transfer.msg.MessageStore')
    def test_store_message(self, mock_message_store_class, mock_rabbit_mgr_class):
        """Test store_message saves message to message store"""
        mock_config = Mock()
        mock_rabbit_mgr = Mock()
        mock_rabbit_mgr_class.return_value = mock_rabbit_mgr

        mock_message_store = Mock()
        mock_message_store_class.return_value = mock_message_store

        comm = msg.Communication(mock_config)

        content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
        message = msg.MooseMessage(content=content)

        comm.store_message(message)

        mock_message_store_class.assert_called_once_with(mock_config)
        mock_message_store.store_message.assert_called_once_with(message)


class TestMessageStore:
    """Tests for the MessageStore class"""

    def test_init(self):
        """Test MessageStore initialization"""
        mock_config = Mock()
        mock_config.attr.return_value = "/tmp/msg_store"

        store = msg.MessageStore(mock_config)

        mock_config.attr.assert_called_once_with("msg_store", "top_dir")
        assert store._msg_dir == "/tmp/msg_store"

    def test_store_message(self):
        """Test store_message saves message to disk"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
            message = msg.MooseMessage(content=content)

            store.store_message(message)

            # Check that a file was created
            files = os.listdir(tmpdir)
            assert len(files) == 1

            # Verify the file contains the message
            with open(os.path.join(tmpdir, files[0])) as f:
                saved_content = json.load(f)
                # Should not have published timestamp
                assert "published" not in saved_content
                assert saved_content["mip_era"] == "CMIP6"
                assert saved_content["type"] == "moose"

    def test_store_message_removes_published_timestamp(self):
        """Test store_message removes published timestamp from saved message"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            content = {"mip_era": "CMIP6", "state": "available",
                      "published": "20250101T120000Z", "dataset_id": "test.dataset"}
            message = msg.MooseMessage(content=content)

            store.store_message(message)

            files = os.listdir(tmpdir)
            with open(os.path.join(tmpdir, files[0])) as f:
                saved_content = json.load(f)
                assert "published" not in saved_content

    def test_store_message_duplicate_raises_error(self):
        """Test store_message raises IOError if message file already exists"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
            message = msg.MooseMessage(content=content)

            # Mock _msg_file to return the same filename
            with patch.object(store, '_msg_file', return_value='20250101120000_00'):
                store.store_message(message)

                # Try to save again with same filename
                with pytest.raises(IOError, match="already exists"):
                    store.store_message(message)

    def test_saved_messages(self):
        """Test saved_messages returns list of saved message files"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            # Create some message files
            content1 = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset1"}
            content2 = {"mip_era": "CMIP6", "state": "withdrawn", "dataset_id": "test.dataset2"}
            message1 = msg.MooseMessage(content=content1)
            message2 = msg.MooseMessage(content=content2)

            store.store_message(message1)
            store.store_message(message2)

            # Get saved messages
            saved = store.saved_messages()

            assert len(saved) == 2
            # Should be basenames, not full paths
            assert all(not os.path.sep in name for name in saved)

    def test_saved_messages_empty(self):
        """Test saved_messages returns empty list when no messages"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            saved = store.saved_messages()

            assert saved == []

    def test_load_message(self):
        """Test load_message loads message from disk"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
            message = msg.MooseMessage(content=content)

            store.store_message(message)

            # Load the message
            saved = store.saved_messages()
            loaded = store.load_message(saved[0])

            assert isinstance(loaded, msg.MooseMessage)
            assert loaded.content["mip_era"] == "CMIP6"
            assert loaded.content["dataset_id"] == "test.dataset"

    def test_load_message_admin(self):
        """Test load_message loads AdminMessage correctly"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            message = msg.AdminMessage.critical("Error", "Fix it")

            store.store_message(message)

            # Load the message
            saved = store.saved_messages()
            loaded = store.load_message(saved[0])

            assert isinstance(loaded, msg.AdminMessage)
            assert loaded.description == "Error"
            assert loaded.action == "Fix it"

    def test_load_message_missing_type_returns_none(self):
        """Test load_message returns None for message without type"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            # Create a message file without type
            msg_file = os.path.join(tmpdir, "20250101120000_00")
            with open(msg_file, 'w') as f:
                json.dump({"data": "test"}, f)

            loaded = store.load_message("20250101120000_00")

            assert loaded is None

    def test_load_message_invalid_type_returns_none(self):
        """Test load_message returns None for message with invalid type"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            # Create a message file with invalid type
            msg_file = os.path.join(tmpdir, "20250101120000_00")
            with open(msg_file, 'w') as f:
                json.dump({"type": "invalid", "data": "test"}, f)

            loaded = store.load_message("20250101120000_00")

            assert loaded is None

    def test_load_message_nonexistent_raises_error(self):
        """Test load_message raises IOError for nonexistent file"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            with pytest.raises(IOError, match="No message file"):
                store.load_message("nonexistent_file")

    def test_remove_saved_message(self):
        """Test remove_saved_message deletes message file"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            content = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset"}
            message = msg.MooseMessage(content=content)

            store.store_message(message)

            saved = store.saved_messages()
            assert len(saved) == 1

            # Remove the message
            store.remove_saved_message(saved[0])

            # Verify it's gone
            saved = store.saved_messages()
            assert len(saved) == 0

    def test_remove_saved_message_nonexistent_raises_error(self):
        """Test remove_saved_message raises error for nonexistent file"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            with pytest.raises(FileNotFoundError):
                store.remove_saved_message("nonexistent_file")

    def test_msg_file_generates_unique_names(self):
        """Test _msg_file generates unique names for messages stored at same time"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_config = Mock()
            mock_config.attr.return_value = tmpdir

            store = msg.MessageStore(mock_config)

            # Store multiple messages quickly
            content1 = {"mip_era": "CMIP6", "state": "available", "dataset_id": "test.dataset1"}
            content2 = {"mip_era": "CMIP6", "state": "withdrawn", "dataset_id": "test.dataset2"}
            message1 = msg.MooseMessage(content=content1)
            message2 = msg.MooseMessage(content=content2)

            store.store_message(message1)
            store.store_message(message2)

            saved = store.saved_messages()

            # Should have unique filenames
            assert len(saved) == 2
            assert saved[0] != saved[1]
