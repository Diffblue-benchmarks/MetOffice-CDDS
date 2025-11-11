"""
Tests for cdds.common.plugins.cmip6_plus.cmip6_plus_streams module.

This module tests:
- Cmip6PlusStreamInfo class
- Cmip6PlusStreamStore class
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.cmip6_plus.cmip6_plus_streams import (
    Cmip6PlusStreamInfo,
    Cmip6PlusStreamStore,
)
from cdds.common.plugins.base.base_streams import BaseStreamInfo, BaseStreamStore


class TestCmip6PlusStreamInfo:
    """Test suite for Cmip6PlusStreamInfo class."""

    def test_cmip6_plus_stream_info_inherits_from_base_stream_info(self):
        """Test that Cmip6PlusStreamInfo inherits from BaseStreamInfo."""
        # This will use the default config path which exists
        stream_info = Cmip6PlusStreamInfo()

        assert isinstance(stream_info, BaseStreamInfo)

    def test_cmip6_plus_stream_info_with_default_config_path(self):
        """Test Cmip6PlusStreamInfo uses default config path when none provided."""
        stream_info = Cmip6PlusStreamInfo()

        # Verify it loaded successfully by testing retrieve_stream_id method
        # This should not raise an exception and should return a valid tuple
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        # Empty config means all variables will return 'unknown'
        assert stream == "unknown"

    def test_cmip6_plus_stream_info_with_empty_string_config_path(self):
        """Test Cmip6PlusStreamInfo uses default config path when empty string provided."""
        stream_info = Cmip6PlusStreamInfo('')

        # Should behave the same as default (no argument)
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        assert stream == "unknown"

    def test_cmip6_plus_stream_info_with_custom_config_path(self):
        """Test Cmip6PlusStreamInfo can use custom config path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "custom_streams.json")
            config_data = {
                "default": {
                    "Amon": "custom_stream"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = Cmip6PlusStreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

            assert stream == "custom_stream"

    def test_cmip6_plus_stream_info_with_nonexistent_custom_path(self):
        """Test Cmip6PlusStreamInfo raises exception for nonexistent custom path."""
        with pytest.raises(BaseException) as exc_info:
            Cmip6PlusStreamInfo("/nonexistent/path/config.json")

        assert "No stream config json file at path" in str(exc_info.value)
        assert "/nonexistent/path/config.json" in str(exc_info.value)

    def test_cmip6_plus_stream_info_default_config_exists(self):
        """Test that the default CMIP6Plus streams config file exists."""
        # Get the module directory
        import cdds.common.plugins.cmip6_plus.cmip6_plus_streams as cmip6_plus_streams_module
        local_dir = os.path.dirname(os.path.abspath(cmip6_plus_streams_module.__file__))
        default_path = os.path.join(local_dir, 'data/streams/streams_config.json')

        assert os.path.exists(default_path), f"Default config should exist at {default_path}"

    def test_cmip6_plus_stream_info_loads_empty_config_data(self):
        """Test Cmip6PlusStreamInfo handles empty configuration file."""
        stream_info = Cmip6PlusStreamInfo()

        # Test that it can retrieve streams for various MIP tables
        # Empty config means all variables will return 'unknown'
        stream, _ = stream_info.retrieve_stream_id("tas", "Amon")

        # Should return 'unknown' since config is empty
        assert stream == "unknown"

    def test_cmip6_plus_stream_info_retrieve_stream_id_functionality(self):
        """Test that retrieve_stream_id works correctly through inheritance."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "test_streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5"
                },
                "overrides": {
                    "Amon": {
                        "tasmax": "ap6/subdaily"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = Cmip6PlusStreamInfo(config_path)

            # Test default stream
            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")
            assert stream == "ap5"
            assert substream is None

            # Test override with substream
            stream, substream = stream_info.retrieve_stream_id("tasmax", "Amon")
            assert stream == "ap6"
            assert substream == "subdaily"


class TestCmip6PlusStreamStore:
    """Test suite for Cmip6PlusStreamStore class."""

    def test_cmip6_plus_stream_store_inherits_from_base_stream_store(self):
        """Test that Cmip6PlusStreamStore inherits from BaseStreamStore."""
        store = Cmip6PlusStreamStore()

        assert isinstance(store, BaseStreamStore)

    def test_cmip6_plus_stream_store_initialization(self):
        """Test Cmip6PlusStreamStore initializes successfully."""
        store = Cmip6PlusStreamStore()

        # Should not raise an exception
        assert store is not None

    def test_cmip6_plus_stream_store_creates_cmip6_plus_stream_info(self):
        """Test Cmip6PlusStreamStore creates Cmip6PlusStreamInfo internally."""
        store = Cmip6PlusStreamStore()

        # Get the stream info from the store
        stream_info = store.get()

        assert isinstance(stream_info, Cmip6PlusStreamInfo)
        assert isinstance(stream_info, BaseStreamInfo)

    def test_cmip6_plus_stream_store_get_returns_stream_info(self):
        """Test get() method returns a valid StreamInfo object."""
        store = Cmip6PlusStreamStore()

        stream_info = store.get()

        assert stream_info is not None
        assert hasattr(stream_info, 'retrieve_stream_id')

    def test_cmip6_plus_stream_store_get_returns_functional_stream_info(self):
        """Test that the StreamInfo returned by get() is functional."""
        store = Cmip6PlusStreamStore()

        stream_info = store.get()

        # Test that it can retrieve streams
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        # Empty config means 'unknown'
        assert stream == "unknown"

    def test_cmip6_plus_stream_store_create_instance_class_method(self):
        """Test create_instance() class method creates new instance."""
        store = Cmip6PlusStreamStore.create_instance()

        assert isinstance(store, Cmip6PlusStreamStore)
        assert isinstance(store, BaseStreamStore)

    def test_cmip6_plus_stream_store_create_instance_returns_new_instance(self):
        """Test create_instance() returns a new Cmip6PlusStreamStore instance."""
        store1 = Cmip6PlusStreamStore.create_instance()
        store2 = Cmip6PlusStreamStore.create_instance()

        # Both should be valid instances
        assert isinstance(store1, Cmip6PlusStreamStore)
        assert isinstance(store2, Cmip6PlusStreamStore)

        # They should be different objects (not singleton behavior at this level)
        assert store1 is not store2

    def test_cmip6_plus_stream_store_create_instance_has_functional_stream_info(self):
        """Test instance created by create_instance() has functional stream info."""
        store = Cmip6PlusStreamStore.create_instance()

        stream_info = store.get()
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        # Empty config means 'unknown'
        assert stream == "unknown"


class TestIntegration:
    """Integration tests for cmip6_plus_streams module."""

    def test_complete_workflow_with_default_config(self):
        """Test complete workflow using default configuration."""
        # Create stream store
        store = Cmip6PlusStreamStore()

        # Get stream info
        stream_info = store.get()

        # Retrieve stream for a common variable
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        # Should return valid stream information
        assert isinstance(stream, str)
        # Empty config means 'unknown'
        assert stream == "unknown"

    def test_create_instance_workflow(self):
        """Test workflow using create_instance() method."""
        # Create store using class method
        store = Cmip6PlusStreamStore.create_instance()

        # Get stream info
        stream_info = store.get()

        # Use stream info
        stream, substream = stream_info.retrieve_stream_id("pr", "Amon")

        assert isinstance(stream, str)
        # Empty config means 'unknown'
        assert stream == "unknown"

    def test_multiple_stores_independent(self):
        """Test that multiple stores maintain independent state."""
        # Create two stores
        store1 = Cmip6PlusStreamStore()
        store2 = Cmip6PlusStreamStore.create_instance()

        # Get stream info from both
        info1 = store1.get()
        info2 = store2.get()

        # Both should work independently
        stream1, _ = info1.retrieve_stream_id("tas", "Amon")
        stream2, _ = info2.retrieve_stream_id("tas", "Amon")

        # Should return the same result (same default config)
        assert stream1 == stream2
        assert stream1 == "unknown"

    def test_stream_info_direct_usage(self):
        """Test using Cmip6PlusStreamInfo directly without store."""
        # Create stream info directly
        stream_info = Cmip6PlusStreamInfo()

        # Use it to retrieve streams
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        # Empty config means 'unknown'
        assert stream == "unknown"

    def test_custom_config_with_store(self):
        """Test using custom configuration file with full workflow."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "custom_config.json")
            config_data = {
                "default": {
                    "Amon": "test_stream",
                    "AERmon": "aer_stream"
                },
                "overrides": {
                    "Amon": {
                        "tasmax": "max_stream/hourly",
                        "tasmin": "min_stream"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            # Create stream info with custom config
            stream_info = Cmip6PlusStreamInfo(config_path)

            # Test default stream
            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")
            assert stream == "test_stream"
            assert substream is None

            # Test override with substream
            stream, substream = stream_info.retrieve_stream_id("tasmax", "Amon")
            assert stream == "max_stream"
            assert substream == "hourly"

            # Test override without substream
            stream, substream = stream_info.retrieve_stream_id("tasmin", "Amon")
            assert stream == "min_stream"
            assert substream is None

            # Test different MIP table
            stream, substream = stream_info.retrieve_stream_id("ccn", "AERmon")
            assert stream == "aer_stream"
            assert substream is None

            # Test unknown MIP table
            stream, substream = stream_info.retrieve_stream_id("var", "Unknown")
            assert stream == "unknown"
            assert substream is None
