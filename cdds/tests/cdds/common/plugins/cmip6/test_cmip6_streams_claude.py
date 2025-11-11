"""
Tests for cdds.common.plugins.cmip6.cmip6_streams module.

This module tests:
- Cmip6StreamInfo class
- Cmip6StreamStore class
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.cmip6.cmip6_streams import (
    Cmip6StreamInfo,
    Cmip6StreamStore,
)
from cdds.common.plugins.base.base_streams import BaseStreamInfo, BaseStreamStore


class TestCmip6StreamInfo:
    """Test suite for Cmip6StreamInfo class."""

    def test_cmip6_stream_info_inherits_from_base_stream_info(self):
        """Test that Cmip6StreamInfo inherits from BaseStreamInfo."""
        # This will use the default config path which exists
        stream_info = Cmip6StreamInfo()

        assert isinstance(stream_info, BaseStreamInfo)

    def test_cmip6_stream_info_with_default_config_path(self):
        """Test Cmip6StreamInfo uses default config path when none provided."""
        stream_info = Cmip6StreamInfo()

        # Verify it loaded successfully by testing retrieve_stream_id method
        # This should not raise an exception and should return a valid tuple
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        assert stream != ""  # Should have loaded some stream

    def test_cmip6_stream_info_with_empty_string_config_path(self):
        """Test Cmip6StreamInfo uses default config path when empty string provided."""
        stream_info = Cmip6StreamInfo('')

        # Should behave the same as default (no argument)
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        assert stream != ""

    def test_cmip6_stream_info_with_custom_config_path(self):
        """Test Cmip6StreamInfo can use custom config path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "custom_streams.json")
            config_data = {
                "default": {
                    "Amon": "custom_stream"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = Cmip6StreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

            assert stream == "custom_stream"

    def test_cmip6_stream_info_with_nonexistent_custom_path(self):
        """Test Cmip6StreamInfo raises exception for nonexistent custom path."""
        with pytest.raises(BaseException) as exc_info:
            Cmip6StreamInfo("/nonexistent/path/config.json")

        assert "No stream config json file at path" in str(exc_info.value)
        assert "/nonexistent/path/config.json" in str(exc_info.value)

    def test_cmip6_stream_info_default_config_exists(self):
        """Test that the default CMIP6 streams config file exists."""
        # Get the module directory
        import cdds.common.plugins.cmip6.cmip6_streams as cmip6_streams_module
        local_dir = os.path.dirname(os.path.abspath(cmip6_streams_module.__file__))
        default_path = os.path.join(local_dir, 'data/streams/streams_config.json')

        assert os.path.exists(default_path), f"Default config should exist at {default_path}"

    def test_cmip6_stream_info_loads_actual_config_data(self):
        """Test Cmip6StreamInfo loads actual configuration data from default file."""
        stream_info = Cmip6StreamInfo()

        # Test that it can retrieve streams for various MIP tables
        # We don't assert specific values since config may change, but we verify
        # it returns non-empty strings and not 'unknown' for common tables
        stream, _ = stream_info.retrieve_stream_id("tas", "Amon")

        # Should return a valid stream name (not empty, not 'unknown' for Amon)
        assert stream != ""
        assert stream != "unknown"

    def test_cmip6_stream_info_retrieve_stream_id_functionality(self):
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

            stream_info = Cmip6StreamInfo(config_path)

            # Test default stream
            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")
            assert stream == "ap5"
            assert substream is None

            # Test override with substream
            stream, substream = stream_info.retrieve_stream_id("tasmax", "Amon")
            assert stream == "ap6"
            assert substream == "subdaily"


class TestCmip6StreamStore:
    """Test suite for Cmip6StreamStore class."""

    def test_cmip6_stream_store_inherits_from_base_stream_store(self):
        """Test that Cmip6StreamStore inherits from BaseStreamStore."""
        store = Cmip6StreamStore()

        assert isinstance(store, BaseStreamStore)

    def test_cmip6_stream_store_initialization(self):
        """Test Cmip6StreamStore initializes successfully."""
        store = Cmip6StreamStore()

        # Should not raise an exception
        assert store is not None

    def test_cmip6_stream_store_creates_cmip6_stream_info(self):
        """Test Cmip6StreamStore creates Cmip6StreamInfo internally."""
        store = Cmip6StreamStore()

        # Get the stream info from the store
        stream_info = store.get()

        assert isinstance(stream_info, Cmip6StreamInfo)
        assert isinstance(stream_info, BaseStreamInfo)

    def test_cmip6_stream_store_get_returns_stream_info(self):
        """Test get() method returns a valid StreamInfo object."""
        store = Cmip6StreamStore()

        stream_info = store.get()

        assert stream_info is not None
        assert hasattr(stream_info, 'retrieve_stream_id')

    def test_cmip6_stream_store_get_returns_functional_stream_info(self):
        """Test that the StreamInfo returned by get() is functional."""
        store = Cmip6StreamStore()

        stream_info = store.get()

        # Test that it can retrieve streams
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        assert stream != ""

    def test_cmip6_stream_store_create_instance_class_method(self):
        """Test create_instance() class method creates new instance."""
        store = Cmip6StreamStore.create_instance()

        assert isinstance(store, Cmip6StreamStore)
        assert isinstance(store, BaseStreamStore)

    def test_cmip6_stream_store_create_instance_returns_new_instance(self):
        """Test create_instance() returns a new Cmip6StreamStore instance."""
        store1 = Cmip6StreamStore.create_instance()
        store2 = Cmip6StreamStore.create_instance()

        # Both should be valid instances
        assert isinstance(store1, Cmip6StreamStore)
        assert isinstance(store2, Cmip6StreamStore)

        # They should be different objects (not singleton behavior at this level)
        assert store1 is not store2

    def test_cmip6_stream_store_create_instance_has_functional_stream_info(self):
        """Test instance created by create_instance() has functional stream info."""
        store = Cmip6StreamStore.create_instance()

        stream_info = store.get()
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        assert stream != ""


class TestIntegration:
    """Integration tests for cmip6_streams module."""

    def test_complete_workflow_with_default_config(self):
        """Test complete workflow using default configuration."""
        # Create stream store
        store = Cmip6StreamStore()

        # Get stream info
        stream_info = store.get()

        # Retrieve stream for a common variable
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        # Should return valid stream information
        assert isinstance(stream, str)
        assert stream != ""
        # Note: we don't check for 'unknown' as default config should handle Amon

    def test_create_instance_workflow(self):
        """Test workflow using create_instance() method."""
        # Create store using class method
        store = Cmip6StreamStore.create_instance()

        # Get stream info
        stream_info = store.get()

        # Use stream info
        stream, substream = stream_info.retrieve_stream_id("pr", "Amon")

        assert isinstance(stream, str)
        assert stream != ""

    def test_multiple_stores_independent(self):
        """Test that multiple stores maintain independent state."""
        # Create two stores
        store1 = Cmip6StreamStore()
        store2 = Cmip6StreamStore.create_instance()

        # Get stream info from both
        info1 = store1.get()
        info2 = store2.get()

        # Both should work independently
        stream1, _ = info1.retrieve_stream_id("tas", "Amon")
        stream2, _ = info2.retrieve_stream_id("tas", "Amon")

        # Should return the same result (same default config)
        assert stream1 == stream2
        assert stream1 != ""

    def test_stream_info_direct_usage(self):
        """Test using Cmip6StreamInfo directly without store."""
        # Create stream info directly
        stream_info = Cmip6StreamInfo()

        # Use it to retrieve streams
        stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

        assert isinstance(stream, str)
        assert stream != ""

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
            stream_info = Cmip6StreamInfo(config_path)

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
