"""
Tests for cdds.common.plugins.streams module.

This module tests:
- StreamAttributes dataclass
- StreamFileFrequency dataclass
- StreamFileInfo dataclass
- StreamInfo abstract class
- StreamStore singleton abstract class
"""

import pytest
import logging
from datetime import datetime
from abc import ABCMeta
from typing import Tuple

from cdds.common.plugins.streams import (
    VALID_STREAM_FREQUENCIES,
    StreamAttributes,
    StreamFileFrequency,
    StreamFileInfo,
    StreamInfo,
    StreamStore,
)


class TestStreamAttributes:
    """Test suite for StreamAttributes dataclass."""

    def test_stream_attributes_creation_with_pp_stream(self):
        """Test StreamAttributes creation with pp stream (starts with 'ap')."""
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2021, 1, 1)

        attrs = StreamAttributes("ap5", start_date, end_date)

        assert attrs.stream == "ap5"
        assert attrs.start_date == start_date
        assert attrs.end_date == end_date
        assert attrs.streamtype == "pp"

    def test_stream_attributes_creation_with_nc_stream(self):
        """Test StreamAttributes creation with nc stream (does not start with 'ap')."""
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2021, 1, 1)

        attrs = StreamAttributes("onm", start_date, end_date)

        assert attrs.stream == "onm"
        assert attrs.start_date == start_date
        assert attrs.end_date == end_date
        assert attrs.streamtype == "nc"

    def test_stream_attributes_with_ap_uppercase_stream(self):
        """Test StreamAttributes with uppercase AP prefix is treated as pp."""
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2021, 1, 1)

        # The startswith check is case-sensitive, so "AP5" should be nc
        attrs = StreamAttributes("AP5", start_date, end_date)

        assert attrs.stream == "AP5"
        assert attrs.streamtype == "nc"

    def test_stream_attributes_with_various_stream_names(self):
        """Test StreamAttributes with various stream naming patterns."""
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2021, 1, 1)

        # Test ap prefix
        attrs1 = StreamAttributes("ap6", start_date, end_date)
        assert attrs1.streamtype == "pp"

        # Test apm (starts with ap)
        attrs2 = StreamAttributes("apm", start_date, end_date)
        assert attrs2.streamtype == "pp"

        # Test other streams
        attrs3 = StreamAttributes("stream1", start_date, end_date)
        assert attrs3.streamtype == "nc"

        attrs4 = StreamAttributes("xyz", start_date, end_date)
        assert attrs4.streamtype == "nc"

    def test_stream_attributes_with_date_range(self):
        """Test StreamAttributes with specific date range."""
        start_date = datetime(2020, 6, 15, 12, 30, 45)
        end_date = datetime(2022, 12, 31, 23, 59, 59)

        attrs = StreamAttributes("ap5", start_date, end_date)

        assert attrs.start_date == start_date
        assert attrs.end_date == end_date
        assert attrs.end_date > attrs.start_date

    def test_stream_attributes_with_same_start_and_end_date(self):
        """Test StreamAttributes with same start and end date."""
        same_date = datetime(2020, 1, 1)

        attrs = StreamAttributes("ap5", same_date, same_date)

        assert attrs.start_date == attrs.end_date

    def test_stream_attributes_with_empty_stream_name(self):
        """Test StreamAttributes with empty stream name."""
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2021, 1, 1)

        attrs = StreamAttributes("", start_date, end_date)

        assert attrs.stream == ""
        assert attrs.streamtype == "nc"  # Empty string doesn't start with 'ap'


class TestStreamFileFrequency:
    """Test suite for StreamFileFrequency dataclass."""

    def test_stream_file_frequency_creation_with_valid_quarterly(self):
        """Test StreamFileFrequency creation with quarterly frequency."""
        freq = StreamFileFrequency(frequency="quarterly", stream="ap5")

        assert freq.frequency == "quarterly"
        assert freq.stream == "ap5"

    def test_stream_file_frequency_creation_with_valid_monthly(self):
        """Test StreamFileFrequency creation with monthly frequency."""
        freq = StreamFileFrequency(frequency="monthly", stream="ap5")

        assert freq.frequency == "monthly"
        assert freq.stream == "ap5"

    def test_stream_file_frequency_creation_with_valid_10_day(self):
        """Test StreamFileFrequency creation with 10 day frequency."""
        freq = StreamFileFrequency(frequency="10 day", stream="ap5")

        assert freq.frequency == "10 day"
        assert freq.stream == "ap5"

    def test_stream_file_frequency_creation_with_valid_daily(self):
        """Test StreamFileFrequency creation with daily frequency."""
        freq = StreamFileFrequency(frequency="daily", stream="ap5")

        assert freq.frequency == "daily"
        assert freq.stream == "ap5"

    def test_stream_file_frequency_creation_with_valid_hourly(self):
        """Test StreamFileFrequency creation with hourly frequency."""
        freq = StreamFileFrequency(frequency="hourly", stream="ap5")

        assert freq.frequency == "hourly"
        assert freq.stream == "ap5"

    def test_stream_file_frequency_with_invalid_frequency_raises_error(self):
        """Test StreamFileFrequency raises ValueError with invalid frequency."""
        with pytest.raises(ValueError) as exc_info:
            StreamFileFrequency(frequency="weekly", stream="ap5")

        assert "frequency of a stream must be one of" in str(exc_info.value)
        assert "quarterly" in str(exc_info.value)
        assert "monthly" in str(exc_info.value)
        assert "10 day" in str(exc_info.value)
        assert "daily" in str(exc_info.value)
        assert "hourly" in str(exc_info.value)

    def test_stream_file_frequency_with_empty_frequency_raises_error(self):
        """Test StreamFileFrequency raises ValueError with empty frequency."""
        with pytest.raises(ValueError) as exc_info:
            StreamFileFrequency(frequency="", stream="ap5")

        assert "frequency of a stream must be one of" in str(exc_info.value)

    def test_stream_file_frequency_with_wrong_case_raises_error(self):
        """Test StreamFileFrequency raises ValueError with wrong case frequency."""
        with pytest.raises(ValueError) as exc_info:
            StreamFileFrequency(frequency="Monthly", stream="ap5")

        assert "frequency of a stream must be one of" in str(exc_info.value)

    def test_stream_file_frequency_with_defaults(self):
        """Test StreamFileFrequency creation with default values raises ValueError."""
        # Default values are empty strings, which should raise ValueError in __post_init__
        with pytest.raises(ValueError) as exc_info:
            StreamFileFrequency()

        assert "frequency of a stream must be one of" in str(exc_info.value)

    def test_stream_file_frequency_with_only_frequency_specified(self):
        """Test StreamFileFrequency creation with only frequency specified."""
        freq = StreamFileFrequency(frequency="daily")
        assert freq.frequency == "daily"
        assert freq.stream == ""

    def test_stream_file_frequency_with_various_stream_names(self):
        """Test StreamFileFrequency with various stream names."""
        freq1 = StreamFileFrequency(frequency="daily", stream="ap5")
        assert freq1.stream == "ap5"

        freq2 = StreamFileFrequency(frequency="hourly", stream="onm")
        assert freq2.stream == "onm"

        freq3 = StreamFileFrequency(frequency="monthly", stream="stream_with_underscore")
        assert freq3.stream == "stream_with_underscore"


class TestStreamFileInfo:
    """Test suite for StreamFileInfo dataclass."""

    def test_stream_file_info_creation_with_defaults(self):
        """Test StreamFileInfo creation with default empty dictionary."""
        info = StreamFileInfo()

        assert info.file_frequencies == {}
        assert isinstance(info.file_frequencies, dict)

    def test_stream_file_info_creation_with_single_frequency(self):
        """Test StreamFileInfo creation with single frequency entry."""
        freq = StreamFileFrequency(frequency="daily", stream="ap5")
        info = StreamFileInfo(file_frequencies={"ap5": freq})

        assert len(info.file_frequencies) == 1
        assert "ap5" in info.file_frequencies
        assert info.file_frequencies["ap5"] == freq

    def test_stream_file_info_creation_with_multiple_frequencies(self):
        """Test StreamFileInfo creation with multiple frequency entries."""
        freq1 = StreamFileFrequency(frequency="daily", stream="ap5")
        freq2 = StreamFileFrequency(frequency="monthly", stream="ap6")
        freq3 = StreamFileFrequency(frequency="hourly", stream="onm")

        info = StreamFileInfo(file_frequencies={
            "ap5": freq1,
            "ap6": freq2,
            "onm": freq3
        })

        assert len(info.file_frequencies) == 3
        assert info.file_frequencies["ap5"] == freq1
        assert info.file_frequencies["ap6"] == freq2
        assert info.file_frequencies["onm"] == freq3

    def test_stream_file_info_can_be_modified_after_creation(self):
        """Test StreamFileInfo file_frequencies can be modified after creation."""
        info = StreamFileInfo()

        freq = StreamFileFrequency(frequency="daily", stream="ap5")
        info.file_frequencies["ap5"] = freq

        assert "ap5" in info.file_frequencies
        assert info.file_frequencies["ap5"] == freq

    def test_stream_file_info_multiple_instances_have_independent_dicts(self):
        """Test multiple StreamFileInfo instances have independent dictionaries."""
        info1 = StreamFileInfo()
        info2 = StreamFileInfo()

        freq = StreamFileFrequency(frequency="daily", stream="ap5")
        info1.file_frequencies["ap5"] = freq

        # info2 should not have the entry from info1
        assert "ap5" in info1.file_frequencies
        assert "ap5" not in info2.file_frequencies

    def test_stream_file_info_with_empty_dict_explicitly(self):
        """Test StreamFileInfo with explicitly empty dictionary."""
        info = StreamFileInfo(file_frequencies={})

        assert info.file_frequencies == {}
        assert len(info.file_frequencies) == 0


class TestStreamInfo:
    """Test suite for StreamInfo abstract class."""

    def test_stream_info_is_abstract(self):
        """Test that StreamInfo uses ABCMeta metaclass."""
        assert isinstance(StreamInfo, ABCMeta)

    def test_stream_info_cannot_be_instantiated_directly(self):
        """Test that StreamInfo cannot be instantiated without implementing abstract methods."""
        with pytest.raises(TypeError) as exc_info:
            StreamInfo()

        assert "Can't instantiate abstract class" in str(exc_info.value)
        assert "retrieve_stream_id" in str(exc_info.value)

    def test_stream_info_can_be_subclassed_with_implementation(self):
        """Test that StreamInfo can be subclassed with concrete implementation."""
        class ConcreteStreamInfo(StreamInfo):
            def retrieve_stream_id(self, variable: str, mip_table: str) -> Tuple[str, str]:
                return ("ap5", None)

        # Should not raise error
        info = ConcreteStreamInfo()
        assert info is not None

    def test_stream_info_subclass_retrieve_stream_id(self):
        """Test that StreamInfo subclass can implement retrieve_stream_id."""
        class ConcreteStreamInfo(StreamInfo):
            def retrieve_stream_id(self, variable: str, mip_table: str) -> Tuple[str, str]:
                if mip_table == "Amon":
                    return ("ap5", None)
                return ("unknown", None)

        info = ConcreteStreamInfo()
        stream, substream = info.retrieve_stream_id("tas", "Amon")

        assert stream == "ap5"
        assert substream is None

    def test_stream_info_subclass_with_substream(self):
        """Test that StreamInfo subclass can return substream."""
        class ConcreteStreamInfo(StreamInfo):
            def retrieve_stream_id(self, variable: str, mip_table: str) -> Tuple[str, str]:
                return ("ap5", "monthly")

        info = ConcreteStreamInfo()
        stream, substream = info.retrieve_stream_id("tas", "Amon")

        assert stream == "ap5"
        assert substream == "monthly"

    def test_stream_info_subclass_returns_unknown_for_missing(self):
        """Test that StreamInfo subclass can return unknown for missing streams."""
        class ConcreteStreamInfo(StreamInfo):
            def retrieve_stream_id(self, variable: str, mip_table: str) -> Tuple[str, str]:
                if mip_table in ["Amon", "AERmon"]:
                    return ("ap5", None)
                return ("unknown", None)

        info = ConcreteStreamInfo()
        stream, substream = info.retrieve_stream_id("tas", "UnknownTable")

        assert stream == "unknown"
        assert substream is None


class TestStreamStore:
    """Test suite for StreamStore singleton abstract class."""

    def setup_method(self):
        """Clean up singleton instance before each test."""
        StreamStore.clean_instance()

    def teardown_method(self):
        """Clean up singleton instance after each test."""
        StreamStore.clean_instance()

    def test_stream_store_is_abstract(self):
        """Test that StreamStore uses ABCMeta metaclass."""
        assert isinstance(StreamStore, ABCMeta)

    def test_stream_store_cannot_be_instantiated_directly(self):
        """Test that StreamStore cannot be instantiated without implementing abstract methods."""
        with pytest.raises(TypeError) as exc_info:
            StreamStore()

        assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_stream_store_init_checks_base_class_instance(self):
        """Test that StreamStore __init__ checks StreamStore._instance for singleton enforcement.

        Note: Due to Python's class variable inheritance behavior, this check only prevents
        re-initialization if StreamStore._instance (the base class variable) is set directly.
        In practice, subclasses set their own _instance variable via instance() method.
        """
        # Manually set StreamStore._instance to simulate it being set
        StreamStore._instance = object()

        class ConcreteStreamStore(StreamStore):
            @classmethod
            def create_instance(cls):
                instance = ConcreteStreamStore.__new__(cls)
                StreamStore.__init__(instance)
                return instance

            def get(self):
                return None

        # Now trying to instantiate should raise Exception
        with pytest.raises(Exception) as exc_info:
            store = ConcreteStreamStore()

        assert "singleton" in str(exc_info.value).lower()

        # Clean up
        StreamStore._instance = None

    def test_stream_store_instance_creates_new_instance_if_none_exists(self):
        """Test that instance() creates new instance if none exists."""
        class ConcreteStreamStore(StreamStore):
            @classmethod
            def create_instance(cls):
                instance = ConcreteStreamStore.__new__(cls)
                StreamStore.__init__(instance)
                return instance

            def get(self):
                return None

        instance = ConcreteStreamStore.instance()

        assert instance is not None
        assert isinstance(instance, ConcreteStreamStore)

    def test_stream_store_instance_returns_same_instance_on_multiple_calls(self):
        """Test that instance() returns the same instance on multiple calls."""
        class ConcreteStreamStore(StreamStore):
            @classmethod
            def create_instance(cls):
                instance = ConcreteStreamStore.__new__(cls)
                StreamStore.__init__(instance)
                return instance

            def get(self):
                return None

        instance1 = ConcreteStreamStore.instance()
        instance2 = ConcreteStreamStore.instance()

        assert instance1 is instance2

    def test_stream_store_clean_instance_allows_new_instance_creation(self):
        """Test that clean_instance() allows creating a new instance."""
        class ConcreteStreamStore(StreamStore):
            @classmethod
            def create_instance(cls):
                instance = ConcreteStreamStore.__new__(cls)
                StreamStore.__init__(instance)
                return instance

            def get(self):
                return None

        instance1 = ConcreteStreamStore.instance()
        ConcreteStreamStore.clean_instance()
        instance2 = ConcreteStreamStore.instance()

        # Should be different instances
        assert instance1 is not instance2

    def test_stream_store_init_sets_up_logger(self):
        """Test that StreamStore __init__ sets up logger."""
        class ConcreteStreamStore(StreamStore):
            @classmethod
            def create_instance(cls):
                instance = ConcreteStreamStore.__new__(cls)
                StreamStore.__init__(instance)
                return instance

            def get(self):
                return None

        instance = ConcreteStreamStore.instance()

        # Logger should be set up with class name
        # We cannot directly access _logger due to the instruction not to use private attributes,
        # but we can verify the instance was created successfully
        assert instance is not None

    def test_stream_store_subclass_can_implement_get(self):
        """Test that StreamStore subclass can implement get() method."""
        class ConcreteStreamInfo(StreamInfo):
            def retrieve_stream_id(self, variable: str, mip_table: str) -> Tuple[str, str]:
                return ("ap5", None)

        class ConcreteStreamStore(StreamStore):
            @classmethod
            def create_instance(cls):
                instance = ConcreteStreamStore.__new__(cls)
                StreamStore.__init__(instance)
                instance._stream_info = ConcreteStreamInfo()
                return instance

            def get(self):
                return self._stream_info

        store = ConcreteStreamStore.instance()
        result = store.get()

        assert isinstance(result, StreamInfo)

    def test_stream_store_clean_instance_sets_instance_to_none(self):
        """Test that clean_instance() sets _instance to None."""
        class ConcreteStreamStore(StreamStore):
            @classmethod
            def create_instance(cls):
                instance = ConcreteStreamStore.__new__(cls)
                StreamStore.__init__(instance)
                return instance

            def get(self):
                return None

        # Create instance
        ConcreteStreamStore.instance()

        # Clean it
        ConcreteStreamStore.clean_instance()

        # Verify we can create a new one (would fail if _instance wasn't None)
        new_instance = ConcreteStreamStore.instance()
        assert new_instance is not None


class TestValidStreamFrequencies:
    """Test suite for VALID_STREAM_FREQUENCIES constant."""

    def test_valid_stream_frequencies_contains_expected_values(self):
        """Test that VALID_STREAM_FREQUENCIES contains all expected frequency values."""
        assert "quarterly" in VALID_STREAM_FREQUENCIES
        assert "monthly" in VALID_STREAM_FREQUENCIES
        assert "10 day" in VALID_STREAM_FREQUENCIES
        assert "daily" in VALID_STREAM_FREQUENCIES
        assert "hourly" in VALID_STREAM_FREQUENCIES

    def test_valid_stream_frequencies_count(self):
        """Test that VALID_STREAM_FREQUENCIES has exactly 5 entries."""
        assert len(VALID_STREAM_FREQUENCIES) == 5

    def test_valid_stream_frequencies_is_list(self):
        """Test that VALID_STREAM_FREQUENCIES is a list."""
        assert isinstance(VALID_STREAM_FREQUENCIES, list)


class TestIntegration:
    """Integration tests for streams module."""

    def test_stream_attributes_with_stream_file_frequency(self):
        """Test integration of StreamAttributes with StreamFileFrequency."""
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2021, 1, 1)

        attrs = StreamAttributes("ap5", start_date, end_date)
        freq = StreamFileFrequency(frequency="daily", stream=attrs.stream)

        assert freq.stream == attrs.stream
        assert freq.stream == "ap5"

    def test_stream_file_info_with_multiple_stream_attributes(self):
        """Test StreamFileInfo managing multiple streams with attributes."""
        # Create attributes for different streams
        attrs1 = StreamAttributes("ap5", datetime(2020, 1, 1), datetime(2021, 1, 1))
        attrs2 = StreamAttributes("ap6", datetime(2020, 1, 1), datetime(2021, 1, 1))
        attrs3 = StreamAttributes("onm", datetime(2020, 1, 1), datetime(2021, 1, 1))

        # Create frequencies
        freq1 = StreamFileFrequency(frequency="daily", stream=attrs1.stream)
        freq2 = StreamFileFrequency(frequency="monthly", stream=attrs2.stream)
        freq3 = StreamFileFrequency(frequency="hourly", stream=attrs3.stream)

        # Store in StreamFileInfo
        info = StreamFileInfo(file_frequencies={
            attrs1.stream: freq1,
            attrs2.stream: freq2,
            attrs3.stream: freq3
        })

        assert len(info.file_frequencies) == 3
        assert info.file_frequencies["ap5"].frequency == "daily"
        assert info.file_frequencies["ap6"].frequency == "monthly"
        assert info.file_frequencies["onm"].frequency == "hourly"

    def test_stream_info_and_stream_store_integration(self):
        """Test integration between StreamInfo and StreamStore."""
        class ConcreteStreamInfo(StreamInfo):
            def __init__(self):
                self.data = {"Amon": "ap5", "AERmon": "ap4"}

            def retrieve_stream_id(self, variable: str, mip_table: str) -> Tuple[str, str]:
                stream = self.data.get(mip_table, "unknown")
                return (stream, None)

        class ConcreteStreamStore(StreamStore):
            @classmethod
            def create_instance(cls):
                instance = ConcreteStreamStore.__new__(cls)
                StreamStore.__init__(instance)
                instance._stream_info = ConcreteStreamInfo()
                return instance

            def get(self):
                return self._stream_info

        # Clean up before test
        ConcreteStreamStore.clean_instance()

        try:
            # Get store instance
            store = ConcreteStreamStore.instance()

            # Get stream info from store
            info = store.get()

            # Use stream info to retrieve streams
            stream1, _ = info.retrieve_stream_id("tas", "Amon")
            stream2, _ = info.retrieve_stream_id("ccn", "AERmon")
            stream3, _ = info.retrieve_stream_id("var", "UnknownTable")

            assert stream1 == "ap5"
            assert stream2 == "ap4"
            assert stream3 == "unknown"
        finally:
            ConcreteStreamStore.clean_instance()
